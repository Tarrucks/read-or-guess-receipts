"""List every authors' folder that holds each test screenshot, by SHA-256.

The registered panel (split.tsv) was checked against capturas/train and
capturas/val only. This follow-up also checks the synthetic folders.

Usage: python3 -I exposure.py DATASET_ROOT SPLIT.tsv OUT.tsv
"""
import csv
import hashlib
import os
import sys

FOLDERS = [("real_train", "capturas/train"), ("real_val", "capturas/val"),
           ("synthetic_train", "sinteticas/trainsets/ground-truth"),
           ("synthetic_val", "sinteticas/valsets/ground-truth"),
           ("synthetic_test", "sinteticas/testsets/ground-truth")]


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main(root, split, out):
    held = {}
    for label, folder in FOLDERS:
        d = os.path.join(root, folder)
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if os.path.isfile(p):
                held.setdefault(sha256(p), set()).add(label)
    screens = {}
    with open(split, newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            screens[r["screen_id"]] = r
    with open(out, "w", newline="\n") as fh:
        fh.write("\t".join(["screen_id", "screen"] + [label for label, _ in FOLDERS]) + "\n")
        for s, r in sorted(screens.items()):
            got = held.get(r["reference_sha256"], set())
            fh.write("\t".join([s, r["screen"]] + [str(int(label in got)) for label, _ in FOLDERS]) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:4])
