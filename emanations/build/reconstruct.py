"""Turn each capture into the two pictures the readers will see.

E  the published deep-tempest DRUNet reconstruction (weights unchanged)
M  the capture's plain magnitude picture, with no learned model

Loading, cropping and the network settings follow the upstream test code
(end-to-end/main_test_drunet_captures.py and data/dataset_deeptempest_finetuning.py
at commit 096081c). The only change is that the device is not fixed to CUDA.
No text recognition happens here. Existing pictures are kept, so the run can resume.

Usage, inside the image:
  python reconstruct.py --upstream /upstream/end-to-end --data /data \
      --weights /weights/deep-tempest_model.pth --split split.tsv --out /out
"""
import argparse
import csv
import os
import random
import sys

import numpy as np
import torch

SEED = 0
NETG = dict(in_nc=2, out_nc=1, nc=[64, 128, 256, 512], nb=4, act_mode="R", bias=False)


def main():
    ap = argparse.ArgumentParser()
    for k in ("upstream", "data", "weights", "split", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    sys.path.insert(0, a.upstream)
    from models.network_unet import UNetRes
    from utils import utils_image as util

    random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    model = UNetRes(**NETG)
    model.load_state_dict(torch.load(a.weights, map_location="cpu", weights_only=True), strict=True)
    model.eval()

    os.makedirs(a.out, exist_ok=True)
    rows = list(csv.DictReader(open(a.split), delimiter="\t"))
    for n, r in enumerate(rows):
        e_path = os.path.join(a.out, f"E{r['capture_id']}.png")
        m_path = os.path.join(a.out, f"M{r['capture_id']}.png")
        if os.path.exists(e_path) and os.path.exists(m_path):
            continue
        # The capture PNG holds the complex baseband picture in two channels:
        # red is the real part and green is the imaginary part. Blue is empty.
        L = util.imread_uint(os.path.join(a.data, r["capture_path"]), 3)[:, :, :2]
        v, h = L.shape[:2]
        if v == 1000 and h == 1800:  # saved with blanking: keep the central 1600 x 900
            L = L[50:-50, 100:-100, :]

        # M: magnitude of the complex picture, stretched to 0..255 (upstream formula).
        mag = np.abs(L[:, :, 0].astype("float") + 1j * L[:, :, 1].astype("float"))
        mag = 255 * (mag - mag.min()) / (mag.max() - mag.min())
        util.imsave(mag.round().astype("uint8"), m_path + ".tmp.png")
        os.replace(m_path + ".tmp.png", m_path)

        with torch.no_grad():
            E = util.tensor2uint(model(util.uint2tensor3(L).unsqueeze(0)))
        util.imsave(E, e_path + ".tmp.png")
        os.replace(e_path + ".tmp.png", e_path)
        print(f"{n + 1}/{len(rows)} {r['capture_id']}", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
