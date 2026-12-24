"""Run the registered scorer on a four-capture fixture with answers known by hand.

Usage: python3 -B test_score.py
The fixture was first used before the plan was committed and was added to the
repository afterwards. The scorer is copied to a temporary folder, so nothing
in this repository is rewritten.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
with tempfile.TemporaryDirectory() as d:
    for f in ("split.tsv", "responses.csv.gz", "LOCK.sha256"):
        shutil.copy(os.path.join(HERE, "fixture", f), d)
    shutil.copy(os.path.join(HERE, "..", "score.py"), d)
    subprocess.run([sys.executable, "-B", os.path.join(d, "score.py")], check=True, stdout=subprocess.DEVNULL)
    with open(os.path.join(d, "summary.json")) as fh:
        s = json.load(fh)

# Screen 00 (clean) shows Hello, 123.45 and World. Its two captures are read as
# Hello / 128.45 / nothing and (Hello at 55) / 128.45 / World.
want = {"exact": 2, "wrong": 2, "declined": 2}
got = s["clean_panel"]["by_gate"]["E"]["60"]
assert {k: got[k] for k in want} == want, got
assert s["clean_panel"]["by_gate"]["M"]["60"]["declined"] == 6
pairs = s["two_captures_clean_first_pair"]
assert (pairs["same_wrong"], pairs["incomplete"]) == (1, 2), pairs
assert s["unsupported_words"]["E"]["60"] == 1  # "ghost" touches no word on the screenshot
print("fixture passed")
