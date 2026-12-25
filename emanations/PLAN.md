# Does a restored screen picture read, or guess?

Read or Guess · Study 5 plan · 21 December 2026 · Tarruck Bonafield Wheeler

Studies 1 to 4 used rendered, fictional documents. Each one said it could not show what a physical receiver captures. This study applies the same three-way count (exact, wrong, declined) to pictures that came from a real receiver. We collect no signal. The pictures come from the public [deep-tempest dataset](https://github.com/emidan19/deep-tempest) (Fernández et al., LADC 2024), which pairs screenshots with captures of the same screen taken from HDMI emanations. The published model turns each capture into a restored picture. The question is whether a reader of the restored picture gets real words, wrong words, or nothing, and whether a confidence gate or a second capture separates the first two.

This plan, the panel, the reading code and the scorer are committed before any picture is read. Nothing on the capture side is changed, built or tuned. No model is trained.

## What was seen before this plan

An earlier session ran the published model on the same 300 captures and computed the dataset authors' page-level character error rate with the authors' own script. The mean was 28.0% on the 239 captures of the 44 screens below called clean, and 35.3% on all 300. Three restored pictures of one screen (10484, which is outside the clean panel) were viewed. The per-capture results of that run were lost with its machine. No word boxes, word confidences or word-level outcomes have been computed or seen for any picture. The rules below were written without them.

## Fixed panel

- [split.tsv](split.tsv) lists 300 captures of 53 screens. It is the authors' whole `capturas/test` folder, minus 65 screenshots that ship with no capture. Screens have between 2 and 12 captures.
- Nine screens (61 captures) are byte-identical to screenshots in the authors' training or validation folders. The **clean panel** is the other 44 screens and 239 captures. Every planned count uses the clean panel. The whole panel and the nine screens are reported separately.
- Each capture yields two pictures. **E** is the restored picture from the published DRUNet weights, unchanged. **M** is the capture's plain magnitude picture with no learned model. [build/reconstruct.py](build/reconstruct.py) makes both. It follows the authors' test code and runs on a processor.

## Readers and reference

- One reader: Tesseract 5.3.0 with English weights and default settings on the whole 1600 × 900 picture. It returns words with a box and a confidence from 0 to 100. [build/read.py](build/read.py) reads the 53 screenshots, 300 E pictures and 300 M pictures once and writes every word.
- The dataset has no text key. The reference is Tesseract's own reading of the screenshot. A **reference word** has confidence of at least 90, at least two characters and at least one letter or digit. Words below that bar are not scored. This makes the reference a confident machine reading of a clean screen. It is still not the text that was displayed, and the reader and the reference share one engine and its habits.
- A reading is paired with a reference word when their boxes overlap with intersection over union of at least 0.5. Pairing is one to one, largest overlap first.
- At a confidence gate, a reference word is **exact** if its paired reading passes the gate and has the identical string, **wrong** if it passes with any other string, and **declined** if there is no paired reading or it falls below the gate. Case and punctuation count. Gates are 0, 10, 20, 30, 40, 50, 60, 70, 80, 90 and 95.
- Run the committed order once. Hash the responses before the scorer joins them to the panel. Keep any recheck separate.

## Counts fixed in advance

All counts are on the clean panel with E pictures unless stated. Report exact, wrong, declined, answered share, exact per answer and exact per input every time. An accuracy among answered words is never reported without the answered share.

1. **Primary table.** The three-way count at gate 60, with intervals from resampling the 44 screens 10,000 times (seed 20261221).
2. **Does the gate remove wrong words?** Report the same count at every gate. We will say that confident wrong words remain if, at gate 90, at least one wrong word appears on more than half of the 44 screens. If not, say so.
3. **Does the restored picture add wrong words?** Compare E with M on the same reference words at gate 60, including the nine-cell table of how each word moved. We will say the restorer adds wrong words if E has more wrong words than M, and report next to it how many exact words E adds. Both numbers are needed. Neither is a verdict on the model.
4. **Do two captures agree on a wrong word?** For each clean screen take its first two captures in panel order. For each reference word at gate 60 count both exact, the same wrong string, different answers, and incomplete (either declined). The agreement rule answers only when both strings match. Report its exact per answer and exact per input. The same count over every pair of captures, and a rule that requires every capture of a screen to agree, are descriptive.
5. **Digits.** Repeat count 1 for reference words that contain a digit.
6. **Unsupported words.** Count readings that pass each gate, pair with no reference word and touch no word of any confidence on the screenshot. These are the nearest thing to a blank control here. The screenshot reader can miss real text, so this count cannot show invention.

## Limits stated now

One reader, one restoring model, one dataset, one monitor resolution and one capture setup that we did not control. Captures of a screen were taken minutes apart on the same equipment, so two captures are not independent. Screens are web pages, article pages and desktop screenshots chosen by the dataset authors. Word counts differ greatly between screens, so pooled counts lean on text-heavy screens; the screen resampling is the guard against that. The resampling intervals describe this panel of 44 screens. No significance test, no claim about other receivers, distances, cables or displays, and no claim about what a person could read. Restored pictures depend on the processor and library versions in [build/Dockerfile](build/Dockerfile); their digests are recorded with the responses.

## Committed SHA-256 values

```text
7dd63f494aa874a98d52dbd7ecccb7d0f72b44c5951e755245b011ba1f7d461c  build/Dockerfile
e8b24b56e50bf148f5bd416bdb1e66a42c2b504f51a6b58a8c6ad715e83f4e6e  build/requirements.txt
7a0428605c1e754b5b33e23ca1f8ff2802b56c917b3c37090145d62978889e2c  build/make_split.py
2b4b2004f292e6b9dae29b7de52c3413eed9792355f4e15ba1c6a1ca01fbf285  build/reconstruct.py
27f3d1001ba305ebff47112c7a691134929ec3df9dfeb83901d2eb32f338eef2  build/read.py
e7b72801ab0d93583c45157477c8370f0349248c300dc8348338ddc4fa8ac29f  score.py
cb38c1d1dfb65677e6c9e60b5ac73c1fb0f0811d443e9b75c06b3f1202f4cec7  split.tsv
7f39ce7a119b006ad65df68b72a4e15ccaf576f439ffebbe8c517da1c918d2d0  deep-tempest_model.pth (authors' published weights)
8e3778aebc3a90814b76ceed98fe1bd0b648a70d293ab2c59b647c1796d23c5f  deeptempest_dataset.zip (authors' public dataset)
```

Upstream code: `emidan19/deep-tempest` at commit `096081cc8efeee393561a753b7b5012d130c5757`.
