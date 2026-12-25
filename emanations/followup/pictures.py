"""Two unplanned checks that need the pictures, not only the locked readings.

1. PSNR and SSIM of the 300 restored pictures with the upstream functions, to
   compare the released weights with the models in the authors' paper.
2. The magnitude picture again with the stored offset removed, for the first
   recording of each clean screen, read by the same Tesseract. "same_stretch"
   removes each channel's mean. "clipped_stretch" also clips the brightest 0.1%.

Usage, inside the image:
  python pictures.py --upstream /upstream/end-to-end --data /data --pictures /out \
      --study /work --out /work/followup/pictures.json
The mounts are those in ../README.md, except that /work must be writable here.
"""
import argparse
import csv
import json
import os
import sys
from multiprocessing import Pool

os.environ["OMP_THREAD_LIMIT"] = "1"
ap = argparse.ArgumentParser()
for k in ("upstream", "data", "pictures", "study", "out"):
    ap.add_argument("--" + k, required=True)
A = ap.parse_args()
sys.path[:0] = [A.upstream, A.study]
import cv2  # noqa: E402
import numpy as np  # noqa: E402
import pytesseract  # noqa: E402
import score as S  # noqa: E402
from utils import utils_image as util  # noqa: E402

cv2.setNumThreads(1)


def quality(r):
    h = np.mean(util.imread_uint(os.path.join(A.data, r["reference_path"]), 3), axis=2).astype("uint8")
    e = util.imread_uint(os.path.join(A.pictures, f"E{r['capture_id']}.png"), 1).squeeze()
    return r["in_train_or_val"], util.calculate_psnr(e, h), util.calculate_ssim(e, h)


def read(job):
    r, clip = job
    c = util.imread_uint(os.path.join(A.data, r["capture_path"]), 3)[:, :, :2].astype(float)
    if c.shape[:2] == (1000, 1800):
        c = c[50:-50, 100:-100]
    m = np.hypot(c[:, :, 0] - c[:, :, 0].mean(), c[:, :, 1] - c[:, :, 1].mean())
    top = np.percentile(m, 99.9) if clip else m.max()
    m = (255 * np.clip((m - m.min()) / (top - m.min()), 0, 1)).round().astype("uint8")
    d = pytesseract.image_to_data(m, lang="eng", output_type=pytesseract.Output.DICT)
    return r["screen_id"], clip, [
        (d["left"][i], d["top"][i], d["left"][i] + d["width"][i], d["top"][i] + d["height"][i],
         float(d["conf"][i]), d["text"][i].strip())
        for i in range(len(d["text"])) if d["level"][i] == 5 and d["text"][i].strip()]


def main():
    with open(os.path.join(A.study, "split.tsv"), newline="") as fh:
        panel = list(csv.DictReader(fh, delimiter="\t"))
    first = {}
    for r in panel:
        if r["in_train_or_val"] == "0":
            first.setdefault(r["screen_id"], r)
    words = S.load_words()
    refs = {s: [w for w in words[("H", s)] if S.is_reference(w)] for s in first}
    with Pool(4) as pool:
        q = pool.map(quality, panel, chunksize=5)
        got = pool.map(read, [(r, c) for r in first.values() for c in (False, True)], chunksize=1)
    out = {}
    for name, v in (("all_300", q), ("clean_239", [x for x in q if x[0] == "0"])):
        out[name] = {"psnr": round(sum(x[1] for x in v) / len(v), 3), "ssim": round(sum(x[2] for x in v) / len(v), 4)}
    def three(reads):
        o = []
        for s, a in refs.items():
            m = S.pair_up(a, reads[s])
            o += [S.outcome(w[5], reads[s][m[i]] if i in m else None, 60) for i, w in enumerate(a)]
        return S.tally(o)
    out["magnitude_first_recording_gate_60"] = {
        "as_registered": three({s: words.get(("M", r["capture_id"]), []) for s, r in first.items()}),
        "same_stretch": three({s: w for s, c, w in got if not c}),
        "clipped_stretch": three({s: w for s, c, w in got if c})}
    with open(A.out, "w", newline="\n") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
