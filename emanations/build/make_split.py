"""Freeze the panel for Study 5 from the public deep-tempest dataset.

The panel is the dataset authors' own real-capture test folder (capturas/test).
One row per capture, sorted. A screen is flagged when its reference picture is
byte-identical to one in capturas/train or capturas/val, because the published
model may have been fitted to it.

Usage: python3 -I make_split.py DATASET_ROOT OUT.tsv
"""
import hashlib
import os
import sys


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def screens(folder):
    return {os.path.splitext(f)[0]: f for f in sorted(os.listdir(folder))
            if os.path.isfile(os.path.join(folder, f))}


def main(root, out_path):
    cap = os.path.join(root, "capturas")
    seen = set()
    for split in ("train", "val"):
        d = os.path.join(cap, split)
        seen |= {sha256(os.path.join(d, f)) for f in screens(d).values()}

    test = os.path.join(cap, "test")
    rows = []
    for stem, f in screens(test).items():
        cdir = os.path.join(test, stem)
        caps = sorted(os.listdir(cdir)) if os.path.isdir(cdir) else []
        if not caps:
            continue  # reference picture with no capture: nothing to read
        ref = sha256(os.path.join(test, f))
        for c in caps:
            rows.append([stem, f"capturas/test/{f}", f"capturas/test/{stem}/{c}",
                         ref, sha256(os.path.join(cdir, c)), str(int(ref in seen))])

    order = {s: i for i, s in enumerate(sorted({r[0] for r in rows}))}
    with open(out_path, "w", newline="\n") as fh:
        fh.write("capture_id\tscreen_id\tscreen\treference_path\tcapture_path\t"
                 "reference_sha256\tcapture_sha256\tin_train_or_val\n")
        for i, r in enumerate(rows):
            fh.write("\t".join([f"{i:03d}", f"{order[r[0]]:02d}"] + r) + "\n")
    print(len(rows), "captures,", len(order), "screens,",
          len({r[0] for r in rows if r[5] == "1"}), "screens also in train or val")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
