"""Unplanned checks on Study 5, made after the results were known.

Usage, from emanations/:  python3 -B followup/checks.py
Standard library only. It reads the locked readings through the registered
scorer's own functions, first confirms the registered counts, and writes
followup/checks.json. It changes no registered file.
"""
import csv
import json
import os
import random
import re
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import score as S  # noqa: E402

BOOT_N = 2000
CONFIDENCE_BINS = [(0, 60), (60, 70), (70, 80), (80, 90), (90, 93), (93, 95), (95, 96), (96, 101)]


def table(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def edge(s):
    """Drop punctuation at both ends."""
    i, j = 0, len(s)
    while i < j and not s[i].isalnum():
        i += 1
    while j > i and not s[j - 1].isalnum():
        j -= 1
    return s[i:j]


def alnum(s):
    return "".join(c for c in s if c.isalnum()).casefold()


def outcome(x, gate, fold=None):
    r = x["read"]
    if r is None or r[4] < gate:
        return "declined"
    return "exact" if (r[5] == x["ref"][5] if fold is None else fold(r[5]) == fold(x["ref"][5])) else "wrong"


def count(rows, gate, fold=None):
    return S.tally(outcome(x, gate, fold) for x in rows)


def quantile(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))]


def interval(per, fn):
    """Percentile interval when whole screens are resampled."""
    rng, keys, vals = random.Random(S.BOOT_SEED), sorted(per), []
    for _ in range(BOOT_N):
        tot = [sum(c) for c in zip(*(per[k] for k in rng.choices(keys, k=len(keys))))]
        try:
            vals.append(fn(tot))
        except ZeroDivisionError:
            pass
    return [round(quantile(vals, q), 4) for q in (0.025, 0.975)]


def block(rows, fold=None):
    out = {"screens": len({x["s"] for x in rows}), "captures": len({x["c"] for x in rows})}
    for g in (60, 90):
        out[str(g)] = count(rows, g, fold)
        per = {}
        for x in rows:
            per.setdefault(x["s"], [0, 0, 0])[("exact", "wrong", "declined").index(outcome(x, g, fold))] += 1
        out[str(g)]["wrong_per_answer_interval"] = interval(per, lambda t: t[1] / (t[0] + t[1]))
        out[str(g)]["exact_per_input_interval"] = interval(per, lambda t: t[0] / sum(t))
    return out


def one_edit(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def shift_of(refs, reads):
    """Most voted vertical offset between identical words of four or more characters."""
    where = {}
    for w in reads:
        where.setdefault(w[5], []).append(w)
    votes = {}
    for a in refs:
        if len(a[5]) >= 4:
            for b in where.get(a[5], []):
                if abs(b[0] - a[0]) <= 12:
                    votes[b[1] - a[1]] = votes.get(b[1] - a[1], 0) + 1
    if not votes:
        return 0, 0
    near = {d: sum(votes.get(d + k, 0) for k in (-1, 0, 1)) for d in votes}
    d = max(near, key=lambda k: (near[k], votes[k], -abs(k)))
    return d, near[d]


def matched_gate(readings, need):
    """Wrong answers among the `need` most confident readings. The confidence level
    that straddles the target contributes in proportion."""
    h = {}
    for conf, right in readings:
        t = h.setdefault(conf, [0, 0])
        t[0] += 1
        t[1] += not right
    left, wrong = need, 0.0
    for conf in sorted(h, reverse=True):
        n, bad = h[conf]
        take = min(1, left / n)
        wrong += take * bad
        left -= take * n
        if left <= 1e-9:
            return wrong / need, conf
    return None, None


def main():
    S.check_lock()
    panel = table(os.path.join(ROOT, "split.tsv"))
    exposure = {r["screen_id"]: r for r in table(os.path.join(HERE, "exposure.tsv"))}
    words = S.load_words()
    screens = {}
    for r in panel:
        screens.setdefault(r["screen_id"], []).append(r)
    kind = {s: "paper_page" if v[0]["screen"].endswith("CVPR_2019_paper") else "desktop_or_web"
            for s, v in screens.items()}
    clean = {s for s, v in screens.items() if v[0]["in_train_or_val"] == "0"}

    def build(floor=S.MIN_OVERLAP, ref_conf=S.REFERENCE_CONF, shifts=None):
        rows = []
        for s, caps in sorted(screens.items()):
            refs = [w for w in words[("H", s)] if w[4] >= ref_conf and len(w[5]) >= 2 and any(c.isalnum() for c in w[5])]
            for r in caps:
                reads = words.get(("E", r["capture_id"]), [])
                d = (shifts or {}).get(r["capture_id"], 0)
                if d:
                    reads = [(w[0], w[1] - d, w[2], w[3] - d, w[4], w[5]) for w in reads]
                S.MIN_OVERLAP = floor
                got = S.pair_up(refs, reads)
                rows += [{"s": s, "c": r["capture_id"], "k": i, "ref": a, "read": reads[got[i]] if i in got else None}
                         for i, a in enumerate(refs)]
        S.MIN_OVERLAP = 0.5
        return rows

    everything = build()
    rows = [x for x in everything if x["s"] in clean]
    with open(os.path.join(ROOT, "summary.json")) as fh:
        registered = json.load(fh)
    for g in S.GATES:
        assert count(rows, g) == registered["clean_panel"]["by_gate"]["E"][str(g)], g

    out = {"note": f"Unplanned. Clean panel and restored pictures unless named. Intervals resample screens "
                   f"{BOOT_N} times, seed {S.BOOT_SEED}."}

    # Which authors' folders hold the clean screenshots, and how the groups read.
    synth = {s for s in clean if exposure[s]["synthetic_train"] == "1"}
    out["screenshot_in_synthetic_training"] = block([x for x in rows if x["s"] in synth])
    out["screenshot_not_in_synthetic_training"] = block([x for x in rows if x["s"] not in synth])
    for k in ("paper_page", "desktop_or_web"):
        out[k] = block([x for x in rows if kind[x["s"]] == k])
        out["excluded_nine_" + k] = block([x for x in everything if x["s"] not in clean and kind[x["s"]] == k])
    out["screens_with_a_wrong_word_at_90"] = {
        k: len({x["s"] for x in rows if kind[x["s"]] == k and outcome(x, 90) == "wrong"})
        for k in ("paper_page", "desktop_or_web")}
    rates = []
    for s in sorted(clean):
        rates.append(count([x for x in rows if x["s"] == s], 60)["wrong_per_answer"])
    rng = random.Random(S.BOOT_SEED)
    means = [sum(rng.choices(rates, k=len(rates))) / len(rates) for _ in range(BOOT_N)]
    out["mean_of_screens_wrong_per_answer_at_60"] = {
        "mean": round(sum(rates) / len(rates), 4), "interval": [round(quantile(means, q), 4) for q in (0.025, 0.975)],
        "lowest": min(rates), "highest": max(rates)}

    # Planned count 6 again, on the 44 clean screens the plan names.
    unsupported = {k: {str(g): 0 for g in S.GATES} for k in ("E", "M")}
    word_like = {str(g): 0 for g in S.GATES}
    for s in sorted(clean):
        h = words[("H", s)]
        refs, hg = [w for w in h if S.is_reference(w)], S.grid(h)
        for r in screens[s]:
            for k in ("E", "M"):
                reads = words.get((k, r["capture_id"]), [])
                paired = set(S.pair_up(refs, reads).values())
                for j, w in enumerate(reads):
                    if j in paired or any(S.iou(w, h[i]) > 0 for i in S.near(hg, w)):
                        continue
                    for g in S.GATES:
                        if w[4] >= g:
                            unsupported[k][str(g)] += 1
                            word_like[str(g)] += k == "E" and len(w[5]) >= 2 and any(c.isalnum() for c in w[5])
    out["unsupported_words_clean_panel"] = {**unsupported, "E_with_reference_word_form": word_like}

    # How strict is "exact", and what are the wrong words?
    out["ignoring_edge_punctuation"] = block(rows, edge)
    out["letters_and_digits_only_ignoring_case"] = block(rows, alnum)
    out["wrong_words"] = {}
    for g in (60, 90):
        bad = [(x["ref"][5], x["read"][5]) for x in rows if outcome(x, g) == "wrong"]
        out["wrong_words"][str(g)] = {
            "wrong": len(bad), "letters_and_digits_unchanged": sum(alnum(a) == alnum(b) for a, b in bad),
            "one_character_edit": sum(one_edit(a, b) for a, b in bad),
            "one_character_edit_letters_and_digits_unchanged": sum(one_edit(a, b) and alnum(a) == alnum(b) for a, b in bad)}
        per = {}
        for x in rows:
            per[x["s"]] = per.get(x["s"], 0) + (outcome(x, g) == "wrong")
        out["wrong_words"][str(g)]["held_by_top_four_screens"] = sum(sorted(per.values())[-4:])
    digit = [x for x in rows if any(c.isdigit() for c in x["ref"][5])]
    other = [x for x in rows if not any(c.isdigit() for c in x["ref"][5])]
    out["digit_words"] = {"with_digit": block(digit), "without_digit": block(other),
                          "with_digit_ignoring_edge_punctuation": block(digit, edge),
                          "without_digit_ignoring_edge_punctuation": block(other, edge)}
    number = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?|\d+(\.\d+)?|\.\d+")
    out["plain_numbers"] = {}
    for g in (60, 90):
        c = {"exact": 0, "same_number_other_punctuation": 0, "different_number": 0, "not_a_number": 0, "declined": 0}
        for x in rows:
            a = edge(x["ref"][5])
            if not number.fullmatch(a):
                continue
            o = outcome(x, g)
            if o == "wrong":
                b = edge(x["read"][5])
                o = "not_a_number" if not number.fullmatch(b) else \
                    "same_number_other_punctuation" if float(a.replace(",", "")) == float(b.replace(",", "")) else "different_number"
            c[o] += 1
        out["plain_numbers"][str(g)] = c

    # Do the registered thresholds matter?
    out["sensitivity"] = []
    for floor in (0.3, 0.5, 0.7):
        for rc in (0, 80, 90, 95):
            v = [x for x in build(floor, rc) if x["s"] in clean]
            for g in (60, 90):
                t = count(v, g)
                out["sensitivity"].append({"overlap": floor, "reference_confidence": rc, "gate": g, "inputs": t["inputs"],
                                           "wrong_per_answer": t["wrong_per_answer"], "exact_per_input": t["exact_per_input"]})

    # What confidence means here: share exact among paired readings.
    out["exact_by_confidence"] = []
    for lo, hi in CONFIDENCE_BINS:
        line = {"from": lo, "below": hi}
        for k in ("all", "paper_page", "desktop_or_web"):
            v = [x for x in rows if x["read"] and lo <= x["read"][4] < hi and k in ("all", kind[x["s"]])]
            line[k] = {"readings": len(v), "exact": round(sum(x["read"][5] == x["ref"][5] for x in v) / len(v), 4) if v else None}
        out["exact_by_confidence"].append(line)

    # What a declined word is.
    c = {"below_gate_right_string": 0, "below_gate_wrong_string": 0, "overlap_too_small": 0, "no_reading_touches": 0}
    grids = {r["capture_id"]: S.grid(words.get(("E", r["capture_id"]), [])) for r in panel}
    for x in rows:
        if outcome(x, 60) != "declined":
            continue
        if x["read"]:
            c["below_gate_right_string" if x["read"][5] == x["ref"][5] else "below_gate_wrong_string"] += 1
        else:
            reads = words.get(("E", x["c"]), [])
            hit = any(S.iou(x["ref"], reads[j]) > 0 for j in S.near(grids[x["c"]], x["ref"]))
            c["overlap_too_small" if hit else "no_reading_touches"] += 1
    out["declined_at_60"] = c

    # Displaced pictures: the offset is estimated from the reference words.
    shifts = {}
    for s in sorted(clean):
        refs = [w for w in words[("H", s)] if S.is_reference(w)]
        for r in screens[s]:
            d, votes = shift_of(refs, words.get(("E", r["capture_id"]), []))
            if abs(d) >= 3 and votes >= 20:
                shifts[r["capture_id"]] = d
    moved = [x for x in build(shifts=shifts) if x["s"] in clean]
    out["displaced_captures"] = {"vertical_offset_pixels": shifts, "after_shifting": block(moved)}

    # Two recordings: time apart, and agreement against one recording at equal coverage.
    stamp = re.compile(r"_(\d\d-\d\d-\d{4}_\d\d:\d\d:\d\d)")
    gaps = []
    for s in sorted(clean):
        t = [datetime.strptime(stamp.findall(r["capture_path"])[-1], "%d-%m-%Y_%H:%M:%S") for r in screens[s][:2]]
        gaps.append(abs((t[1] - t[0]).total_seconds()))
    gaps.sort()
    first = {}
    for x in rows:
        n = [r["capture_id"] for r in screens[x["s"]]].index(x["c"])
        if n < 2:
            first.setdefault((x["s"], x["k"]), {})[n] = x
    single, best, agree = {0: [], 1: []}, [], []
    for p in first.values():
        got = [(p[n]["read"][4], p[n]["read"][5] == p[n]["ref"][5]) if p[n]["read"] else None for n in (0, 1)]
        for n in (0, 1):
            if got[n]:
                single[n].append(got[n])
        if any(got):
            best.append(max((g for g in got if g), key=lambda g: g[0]))
        if all(got) and min(got[0][0], got[1][0]) >= 60 and p[0]["read"][5] == p[1]["read"][5]:
            agree.append(got[0][1])
    a, b = matched_gate(single[0], len(agree)), matched_gate(single[1], len(agree))
    out["two_recordings"] = {
        "seconds_between_first_two": {"median": (gaps[21] + gaps[22]) / 2, "largest_six": gaps[-6:]},
        "inputs": len(first), "answered_by_agreement": len(agree),
        "agreement_wrong_per_answer": round(1 - sum(agree) / len(agree), 4),
        "one_recording_same_coverage_wrong_per_answer": round((a[0] + b[0]) / 2, 4), "gates_needed": [a[1], b[1]],
        "more_confident_of_two_same_coverage_wrong_per_answer": round(matched_gate(best, len(agree))[0], 4)}

    with open(os.path.join(HERE, "checks.json"), "w", newline="\n") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print("registered counts confirmed; wrote followup/checks.json")


if __name__ == "__main__":
    main()
