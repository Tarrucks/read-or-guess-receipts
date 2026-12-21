"""Exploratory matched-size training ablation. Run from the replicated build/ tree.

Only the centered training translation changes. Two alternatives complete the
missing diagonals in the original 3 x 3 translation grid, one at a time.
Writes aggregate JSON only and leaves all locked responses unchanged.
"""
import json
from pathlib import Path
import shutil
import subprocess
from unittest.mock import patch

import digits
from digits import Image, np
from score import load, analyze, base


def render(shift):
    generator = Path(digits.__file__).with_name('digit_train.cjs')
    source = generator.read_text()
    pattern = 'const train = [[0,0]'
    if source.count(pattern) != 1:
        raise ValueError('Unexpected training generator version')
    source = source.replace(pattern, 'const train = [[' + shift + ']')
    local = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
    node = str(local) if local.exists() else shutil.which('node')
    if not node:
        raise RuntimeError('Node.js required')
    stream = subprocess.check_output([node, '-e', source], cwd=generator.parent)
    return np.frombuffer(stream, dtype=np.uint8).reshape(1080, 448)


def main():
    truth, _ = load()
    def path(r):
        return base / 'inputs' / ('f' + r['form']) / (r['id'] + '.png')
    visible = []
    for r in truth:
        if r['condition'][0] in 'CMS':
            with Image.open(path(r)) as image:
                red = np.asarray(image.convert('RGB'))[:, :, 0]
                visible.extend(red[119:147, x-8:x+8].tobytes() for x in digits.CENTERS)
    original, labels = digits.synthetic()
    if len(visible) != 1680 or set(visible) != set(map(bytes, original[:120])):
        raise ValueError('Recreated central crops differ from the reference bank')
    report = dict(visible_crops=len(visible), unique_crops=len(set(visible)), trials=[])
    for shift in ('-0.5,-1', '0.5,1'):
        pixels = render(shift)
        if not np.array_equal(pixels[120:], original[120:]):
            raise ValueError('Additional training or calibration patches changed')
        known = set(map(bytes, pixels))
        overlap = sum(x in known for x in visible)
        if overlap or len(known) != 1080:
            raise ValueError('Unexpected duplicate crops')
        with patch.object(digits, 'synthetic', return_value=(pixels, labels)):
            model = digits.train()
        readings = []
        for r in truth:
            item, response, _ = digits.read_image(path(r), model)
            readings.append(dict(id=item, response=response))
        check = analyze(truth, readings, 'NoCenter')
        report['trials'].append(dict(replacement=json.loads('['+shift+']'),
            train=840, calibration=240, matching_crops=overlap,
            gate=float(model[2]), images=check['images'], pair_totals=check['pair_totals']))
        print(shift, overlap, check['pair_totals'])
    (base/'summary/no_center.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
