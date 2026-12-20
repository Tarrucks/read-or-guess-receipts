"""Synthetic single-glyph supervised OCR with fixed amount geometry.

Run with 'python3 digits.py folder where.csv'.  Only the post-training loop
reads inputs. '--self-test' runs solely on synthetic, isolated digit samples.
Requires NumPy, Pillow and Node with @napi-rs/canvas, sharp and the four fonts.
"""
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys

for name in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"
import numpy as np
from PIL import Image

CENTERS = (229, 249, 269, 309, 329)
FEATURES = 16 * 28
NTRAIN = 7 * 4 * 10 * 3
NCAL = 2 * 4 * 10 * 3


def synthetic():
    # Same renderer and blur family as the preregistered input specification.
    local_node = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
    node = str(local_node) if local_node.exists() else shutil.which("node")
    if not node:
        raise RuntimeError("Node runtime required for synthetic digit training")
    stream = subprocess.check_output([node, str(Path(__file__).with_name("digit_train.cjs"))])
    patches = np.frombuffer(stream, dtype=np.uint8).reshape(NTRAIN + NCAL, FEATURES)
    labels = np.tile(np.repeat(np.arange(10), 3), (NTRAIN + NCAL) // 30)
    return patches, labels


def features(patches):
    ink = 1 - np.asarray(patches, np.float32).reshape(-1, FEATURES) / 255
    mass = ink.sum(1)
    return ink / np.maximum(np.linalg.norm(ink, axis=1, keepdims=True), 1e-6), mass


def forward(x, weights):
    a, b, c, d = weights
    hidden = np.tanh(x @ a + b)
    score = hidden @ c + d
    p = np.exp(score - score.max(1, keepdims=True))
    return hidden, p / p.sum(1, keepdims=True)


def fit(x, labels):
    rng = np.random.default_rng(524791)
    def matrix(m, n):
        return rng.normal(0, (2 / (m+n))**.5, size=(m, n)).astype(np.float32)
    w = [matrix(FEATURES, 64), np.zeros(64, np.float32),
         matrix(64, 10), np.zeros(10, np.float32)]
    first = [np.zeros_like(t) for t in w]
    second = [np.zeros_like(t) for t in w]
    step = 0
    for epoch in range(120):
        for index in np.split(rng.permutation(len(x)), 7):
            step += 1
            batch = x[index]
            h, delta = forward(batch, w)
            delta[np.arange(len(index)), labels[index]] -= 1
            delta /= len(index)
            dh = (delta @ w[2].T) * (1-h*h)
            gradients = (batch.T @ dh, dh.sum(0), h.T @ delta, delta.sum(0))
            # Adam with cross-entropy and fixed learning-rate schedule.
            rate = (.006 if epoch < 90 else .002) * (1-.999**step)**.5 / (1-.9**step)
            for param, m, v, g in zip(w, first, second, gradients):
                m *= .9
                m += .1*g
                v *= .999
                v += .001*g*g
                param -= rate*m/(np.sqrt(v)+1e-8)
    return w


def train(diagnostics=False):
    patches, y = synthetic()
    x, mass = features(patches)
    center = x[:NTRAIN].mean(0)
    w = fit(10*(x[:NTRAIN] - center), y[:NTRAIN])
    _, p = forward(10*(x[NTRAIN:]-center), w)
    correct = p.argmax(1) == y[NTRAIN:]
    # Freeze gates before accessing any target file. Leave margins for
    # raster rounding and small contributions from neighbouring blurred ink.
    cutoff = float(np.clip(np.quantile(p[correct].max(1), .01) - .05, .50, .95))
    lo, hi = float(.60 * mass.min()), float(1.40 * mass.max())
    model = (center, w, cutoff, lo, hi)
    if diagnostics:
        training = set(map(bytes, patches[:NTRAIN]))
        calibration = set(map(bytes, patches[NTRAIN:]))
        print(f'unique training {len(training)}, calibration {len(calibration)}, duplicates across sets {len(training & calibration)}')
        print(f'train {NTRAIN}, calibration {NCAL}, correct {correct.sum()}/{NCAL}')
        print(f'cutoff {cutoff:.6f}, ink mass [{lo:.4f}, {hi:.4f}]')
        for i, sigma in enumerate([0, 2, 3.2]):
            print(f'sigma {sigma}: accuracy {correct[i::3].mean():.4f}, min softmax {p[i::3].max(1).min():.6f}')
        _, conf, ok = classify(patches[NTRAIN:], model)
        print(f'accepted {ok.sum()}/{NCAL}, incorrect accepts {(ok & ~correct).sum()}')
        for fill in (0, 255):
            assert not classify(np.full((1, FEATURES), fill, np.uint8), model)[2][0]
        print('masked and blank controls abstained')
    return model


def classify(patches, model):
    center, w, cutoff, lo, hi = model
    x, mass = features(patches)
    _, p = forward(10*(x-center), w)
    conf = np.where((mass >= lo) & (mass <= hi), p.max(1), 0.)
    return p.argmax(1), conf, conf >= cutoff


def read_image(path, model):
    with Image.open(path) as im:
        if im.size != (360, 178):
            raise ValueError(f'unexpected size for {path}')
        channel = np.asarray(im.convert('RGB'))[:, :, 0]
    crops = np.stack([channel[119:147, x-8:x+8] for x in CENTERS])
    values, confidence, valid = classify(crops, model)
    if valid.all():
        s = ''.join(map(str, values))
        response = s[:3] + '.' + s[3:]
    else:
        response = 'ABSTAIN'
    return path.stem, response, f'{confidence.min():.6f}'


def main():
    if sys.argv[1:] == ['--self-test']:
        train(diagnostics=True)
        return
    if len(sys.argv) != 3:
        raise SystemExit('usage: python3 digits.py folder where.csv')
    model = train()
    folder = Path(sys.argv[1])
    rows = [read_image(folder / f'f{i}' / f'f{i}_{j:02d}.png', model)
            for i in range(1,9) for j in range(1,57)]
    with Path(sys.argv[2]).open('w', newline='', encoding='utf8') as out:
        writer = csv.writer(out)
        writer.writerow(('id','response','confidence'))
        writer.writerows(rows)


if __name__ == '__main__':
    main()
