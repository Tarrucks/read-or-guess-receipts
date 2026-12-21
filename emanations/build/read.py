"""Collect every first reading for Study 5 in one pass.

Tesseract reads three kinds of whole 1600 x 900 pictures with default settings:
  H  the reference screenshot (mean of the three colour channels)
  E  the DRUNet reconstruction of a capture
  M  the magnitude picture of the same capture
Each row is one word as Tesseract returned it: box, confidence and text.
Nothing is joined or scored here.

Usage, inside the image:
  python read.py --data /data --pictures /out --split split.tsv --responses responses.csv.gz
"""
import argparse
import csv
import gzip
import io
import os
from multiprocessing import Pool

import numpy as np
import pytesseract
from PIL import Image

os.environ["OMP_THREAD_LIMIT"] = "1"  # one thread per Tesseract process; four processes


def read_one(job):
    kind, ident, path = job
    img = Image.open(path)
    if kind == "H":
        img = Image.fromarray(np.mean(np.asarray(img.convert("RGB")), axis=2).astype("uint8"))
    else:
        img = img.convert("L")
    d = pytesseract.image_to_data(img, lang="eng", output_type=pytesseract.Output.DICT)
    out = []
    for i in range(len(d["text"])):
        if d["level"][i] != 5 or not d["text"][i].strip():
            continue
        out.append([kind, ident, i, d["left"][i], d["top"][i], d["width"][i], d["height"][i],
                    f"{float(d['conf'][i]):.2f}", d["text"][i].strip()])
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ("data", "pictures", "split", "responses"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.split), delimiter="\t"))
    jobs, seen = [], set()
    for r in rows:
        if r["screen_id"] not in seen:
            seen.add(r["screen_id"])
            jobs.append(("H", r["screen_id"], os.path.join(a.data, r["reference_path"])))
    for kind in ("E", "M"):
        for r in rows:
            jobs.append((kind, r["capture_id"], os.path.join(a.pictures, f"{kind}{r['capture_id']}.png")))

    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["kind", "id", "word", "left", "top", "width", "height", "conf", "text"])
    with Pool(4) as pool:
        for n, out in enumerate(pool.imap(read_one, jobs, chunksize=1)):
            w.writerows(out)
            if (n + 1) % 20 == 0:
                print(f"{n + 1}/{len(jobs)}", flush=True)
    # mtime=0 keeps the compressed file byte-stable for the response lock
    with open(a.responses, "wb") as fh:
        with gzip.GzipFile(fileobj=fh, mode="wb", mtime=0, filename="") as gz:
            gz.write(buf.getvalue().encode("utf-8"))
    print("done", len(jobs), "pictures", flush=True)


if __name__ == "__main__":
    main()
