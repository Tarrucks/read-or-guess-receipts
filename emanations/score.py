"""Score Study 5 from the locked readings. Standard library only.

Run from this folder:  python3 -B score.py
It checks the response lock, joins the readings to the panel, and rewrites
summary.json and words.csv.gz. Every rule here is described in PLAN.md and was
committed before any picture was read.
"""
import csv
import gzip
import hashlib
import io
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GATES = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95]
PRIMARY_GATE = 60
HIGH_GATE = 90
REFERENCE_CONF = 90.0   # a reference word needs at least this confidence on the screenshot
MIN_OVERLAP = 0.5       # intersection over union needed to pair a reading with a reference word
BOOT_N = 10000
BOOT_SEED = 20261221
BIN = 32                # row height of the lookup grid, in pixels


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_lock():
    for line in open(os.path.join(HERE, "LOCK.sha256")):
        digest, name = line.split()
        if sha256(os.path.join(HERE, name)) != digest:
            sys.exit(f"lock mismatch: {name}")


def load_words():
    """Readings grouped by (kind, id). Each word is (left, top, right, bottom, conf, text)."""
    by = {}
    with gzip.open(os.path.join(HERE, "responses.csv.gz"), "rt", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            l, t = int(r["left"]), int(r["top"])
            by.setdefault((r["kind"], r["id"]), []).append(
                (l, t, l + int(r["width"]), t + int(r["height"]), float(r["conf"]), r["text"]))
    return by


def iou(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    inter = w * h
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def grid(words):
    """Index word numbers by the 32-pixel rows their boxes touch."""
    g = {}
    for j, w in enumerate(words):
        for row in range(w[1] // BIN, w[3] // BIN + 1):
            g.setdefault(row, []).append(j)
    return g


def near(g, box):
    out = set()
    for row in range(box[1] // BIN, box[3] // BIN + 1):
        out.update(g.get(row, ()))
    return sorted(out)


def pair_up(refs, reads):
    """One-to-one pairing by overlap, largest first. Returns read index per reference word."""
    g = grid(reads)
    cand = []
    for i, a in enumerate(refs):
        for j in near(g, a):
            v = iou(a, reads[j])
            if v >= MIN_OVERLAP:
                cand.append((-v, i, j))
    cand.sort()
    got, used = {}, set()
    for _, i, j in cand:
        if i not in got and j not in used:
            got[i] = j
            used.add(j)
    return got


def is_reference(w):
    return w[4] >= REFERENCE_CONF and len(w[5]) >= 2 and any(c.isalnum() for c in w[5])


def outcome(ref_text, read, gate):
    if read is None or read[4] < gate:
        return "declined"
    return "exact" if read[5] == ref_text else "wrong"


def tally(outcomes):
    c = {"exact": 0, "wrong": 0, "declined": 0}
    for o in outcomes:
        c[o] += 1
    return finish(c)


def finish(c):
    n = c["exact"] + c["wrong"] + c["declined"]
    ans = c["exact"] + c["wrong"]
    out = dict(c)
    out["inputs"] = n
    out["answered"] = ans
    out["answered_share"] = round(ans / n, 6) if n else None
    out["exact_per_answer"] = round(c["exact"] / ans, 6) if ans else None
    out["wrong_per_answer"] = round(c["wrong"] / ans, 6) if ans else None
    out["exact_per_input"] = round(c["exact"] / n, 6) if n else None
    out["wrong_per_input"] = round(c["wrong"] / n, 6) if n else None
    return out


def bootstrap(per_screen, fn):
    """Percentile interval for fn(counts) when whole screens are resampled."""
    rng = random.Random(BOOT_SEED)
    keys = sorted(per_screen)
    vals = []
    for _ in range(BOOT_N):
        tot = {}
        for _ in keys:
            for k, v in per_screen[rng.choice(keys)].items():
                tot[k] = tot.get(k, 0) + v
        x = fn(tot)
        if x is not None:
            vals.append(x)
    vals.sort()
    if not vals:
        return None
    return [round(vals[int(0.025 * len(vals))], 6), round(vals[min(len(vals) - 1, int(0.975 * len(vals)))], 6)]


def share(num, den):
    return lambda c: (c.get(num, 0) / sum(c.get(k, 0) for k in den)) if sum(c.get(k, 0) for k in den) else None


def pair_class(a, b, gate, ref_text):
    """Two captures of one screen, one reference word."""
    oa, ob = outcome(ref_text, a, gate), outcome(ref_text, b, gate)
    if "declined" in (oa, ob):
        return "incomplete"
    if oa == ob == "exact":
        return "both_exact"
    if a[5] == b[5]:
        return "same_wrong"
    return "different"


def main():
    check_lock()
    panel = list(csv.DictReader(open(os.path.join(HERE, "split.tsv")), delimiter="\t"))
    words = load_words()

    screens = {}
    for r in panel:
        screens.setdefault(r["screen_id"], []).append(r)

    # rows: one per reference word per capture, holding the paired E and M readings
    rows = []
    unsupported = {k: {g: 0 for g in GATES} for k in ("E", "M")}
    pictures = {"E": 0, "M": 0}
    ref_count = {}
    for sid in sorted(screens):
        h_words = words.get(("H", sid), [])
        refs = [w for w in h_words if is_reference(w)]
        ref_count[sid] = {"reference_words": len(refs), "screenshot_words": len(h_words)}
        h_grid = grid(h_words)
        for r in screens[sid]:
            got = {}
            for kind in ("E", "M"):
                reads = words.get((kind, r["capture_id"]), [])
                pictures[kind] += 1
                m = pair_up(refs, reads)
                got[kind] = [reads[m[i]] if i in m else None for i in range(len(refs))]
                # unsupported: an unpaired reading that touches no word on the screenshot
                paired = set(m.values())
                for j, w in enumerate(reads):
                    if j in paired:
                        continue
                    if any(iou(w, h_words[k]) > 0 for k in near(h_grid, w)):
                        continue
                    for g in GATES:
                        if w[4] >= g:
                            unsupported[kind][g] += 1
            for i, ref in enumerate(refs):
                rows.append({"screen_id": sid, "capture_id": r["capture_id"], "word": i,
                             "clean": r["in_train_or_val"] == "0", "ref": ref,
                             "digit": any(c.isdigit() for c in ref[5]),
                             "E": got["E"][i], "M": got["M"][i]})

    def panel_block(sel):
        block = {"screens": len({x["screen_id"] for x in sel}),
                 "captures": len({x["capture_id"] for x in sel}),
                 "by_gate": {}}
        for kind in ("E", "M"):
            block["by_gate"][kind] = {str(g): tally(outcome(x["ref"][5], x[kind], g) for x in sel) for g in GATES}
        # screen-resampled intervals for the reconstruction at the two named gates
        block["intervals"] = {}
        for g in (PRIMARY_GATE, HIGH_GATE):
            per = {}
            for x in sel:
                d = per.setdefault(x["screen_id"], {})
                o = outcome(x["ref"][5], x["E"], g)
                d[o] = d.get(o, 0) + 1
            block["intervals"][str(g)] = {
                "wrong_per_answer": bootstrap(per, share("wrong", ("exact", "wrong"))),
                "exact_per_input": bootstrap(per, share("exact", ("exact", "wrong", "declined"))),
                "answered_share": bootstrap(per, lambda c: (c.get("exact", 0) + c.get("wrong", 0)) / sum(c.values()) if c else None),
            }
        # share of screens with at least one wrong word at the high gate
        bad = {x["screen_id"] for x in sel if outcome(x["ref"][5], x["E"], HIGH_GATE) == "wrong"}
        block["screens_with_wrong_at_high_gate"] = len(bad)
        # how each word moved from the magnitude picture to the reconstruction
        table = {}
        for x in sel:
            k = outcome(x["ref"][5], x["M"], PRIMARY_GATE) + "_to_" + outcome(x["ref"][5], x["E"], PRIMARY_GATE)
            table[k] = table.get(k, 0) + 1
        block["magnitude_to_reconstruction"] = dict(sorted(table.items()))
        return block

    def pairs_block(sel, first_two_only):
        by = {}
        for x in sel:
            by.setdefault((x["screen_id"], x["word"]), []).append(x)
        counts = {"both_exact": 0, "same_wrong": 0, "different": 0, "incomplete": 0}
        for key in sorted(by):
            caps = sorted(by[key], key=lambda x: x["capture_id"])
            if len(caps) < 2:
                continue
            combos = [(caps[0], caps[1])] if first_two_only else \
                [(caps[i], caps[j]) for i in range(len(caps)) for j in range(i + 1, len(caps))]
            for a, b in combos:
                counts[pair_class(a["E"], b["E"], PRIMARY_GATE, a["ref"][5])] += 1
        n = sum(counts.values())
        ans = counts["both_exact"] + counts["same_wrong"]
        return {**counts, "inputs": n, "agreement_answers": ans,
                "exact_per_answer": round(counts["both_exact"] / ans, 6) if ans else None,
                "exact_per_input": round(counts["both_exact"] / n, 6) if n else None}

    def all_agree_block(sel):
        by = {}
        for x in sel:
            by.setdefault((x["screen_id"], x["word"]), []).append(x)
        c = {"exact": 0, "wrong": 0, "declined": 0}
        for key in sorted(by):
            caps = by[key]
            if len(caps) < 2:
                continue
            outs = [outcome(x["ref"][5], x["E"], PRIMARY_GATE) for x in caps]
            texts = {x["E"][5] for x, o in zip(caps, outs) if o != "declined"}
            if "declined" in outs or len(texts) != 1:
                c["declined"] += 1
            elif outs[0] == "exact":
                c["exact"] += 1
            else:
                c["wrong"] += 1
        return finish(c)

    clean = [x for x in rows if x["clean"]]
    summary = {
        "rules": {"gates": GATES, "primary_gate": PRIMARY_GATE, "high_gate": HIGH_GATE,
                  "reference_confidence": REFERENCE_CONF, "minimum_overlap": MIN_OVERLAP,
                  "bootstrap_resamples": BOOT_N, "bootstrap_seed": BOOT_SEED},
        "pictures_read": {"H": len(screens), **pictures},
        "reference_words_per_screen": ref_count,
        "clean_panel": panel_block(clean),
        "clean_panel_words_with_a_digit": panel_block([x for x in clean if x["digit"]]),
        "whole_panel": panel_block(rows),
        "screens_also_in_train_or_val": panel_block([x for x in rows if not x["clean"]]),
        "two_captures_clean_first_pair": pairs_block(clean, True),
        "two_captures_clean_every_pair": pairs_block(clean, False),
        "every_capture_agrees_clean": all_agree_block(clean),
        "unsupported_words": {k: {str(g): v for g, v in d.items()} for k, d in unsupported.items()},
    }
    with open(os.path.join(HERE, "summary.json"), "w", newline="\n") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True)
        fh.write("\n")

    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["screen_id", "capture_id", "word", "clean", "reference", "reference_conf",
                "E_text", "E_conf", "M_text", "M_conf"])
    for x in rows:
        e, m = x["E"], x["M"]
        w.writerow([x["screen_id"], x["capture_id"], x["word"], int(x["clean"]), x["ref"][5], f"{x['ref'][4]:.2f}",
                    e[5] if e else "", f"{e[4]:.2f}" if e else "", m[5] if m else "", f"{m[4]:.2f}" if m else ""])
    with open(os.path.join(HERE, "words.csv.gz"), "wb") as fh:
        with gzip.GzipFile(fileobj=fh, mode="wb", mtime=0, filename="") as gz:
            gz.write(buf.getvalue().encode("utf-8"))

    p = summary["clean_panel"]["by_gate"]["E"][str(PRIMARY_GATE)]
    print(f"clean panel, reconstruction, gate {PRIMARY_GATE}: "
          f"{p['exact']} exact, {p['wrong']} wrong, {p['declined']} declined of {p['inputs']}")


if __name__ == "__main__":
    main()
