# Does a restored screen picture read, or guess?

**Read or Guess · Study 5 · Tarruck Bonafield Wheeler · 21 December 2026**

[Plan before reading](https://github.com/Tarrucks/read-or-guess-receipts/blob/929386c/emanations/PLAN.md) · [Response hashes before scoring](https://github.com/Tarrucks/read-or-guess-receipts/blob/a14e8ba/emanations/LOCK.sha256) · [All results](summary.json) · [Every word](words.csv.gz) · [Project](https://canairead.org/)

This is the first study in this series that uses a physical signal. The earlier four used rendered images only. Here the input is the public [deep-tempest](https://github.com/emidan19/deep-tempest) dataset: recordings of the radio emissions of an HDMI cable, each paired with the screenshot that was on the display. We collected nothing ourselves. We ran the authors' released restoration network on their 300 test recordings and asked one question of every word: was it read exactly, read wrongly, or not answered?

On the 44 screens that the network had not seen in training, Tesseract read **42,605 of 75,583** reference words exactly from the restored pictures at the registered confidence gate of 60. It read **12,727** wrongly and gave no answer for **20,251**. Of the words it did answer, 23.0% were wrong (interval 18.1% to 28.8%). Raising the gate to 90 left **5,272** wrong words, spread over **42 of the 44** screens.

![Answered share, exact share and wrong share against the confidence gate](gate_sweep.png)

**Summary.** A restored picture of a screen yields words that look confident and are wrong. At gate 60, 56.4% of reference words were exact, 16.8% were wrong and 26.8% were declined. A stricter gate trades coverage for accuracy and never reaches zero error on this panel: at gate 90 the wrong share of answers is 12.0% (9.4% to 15.1%) with 58.3% of words answered, and at gate 95 it is 3.5% with 36.9% answered. Words containing a digit do worse at every gate. Two recordings of the same screen sometimes agree on the same wrong word, so agreement lowers the error and does not remove it. Reader confidence alone does not separate what was on the screen from what the restoration and the reader produced.

## What was fixed first

The [plan](PLAN.md) fixed the panel, the reader, the reference words, the pairing rule, the gates and every count below before any restored picture was read by the scoring reader. It also records what had already been seen: page-level character error rates from an earlier run of the same network (28.0% on the 44 screens, 35.3% on all 53) and three restored pictures of one screen. No word-level result had been seen.

- **Panel.** The authors' test folder holds recordings for 53 screens, 300 recordings in all. Nine of those screens (61 recordings) are byte-identical to screens in the training or validation folders. All planned counts use the other 44 screens and 239 recordings. The nine are reported separately below.
- **Pictures.** Each recording gives two pictures. The restored picture is the output of the released network. The magnitude picture is the signal strength of the recording with no learned model.
- **Reader.** Tesseract 5.3.0, English, default settings, on the whole picture.
- **Reference word.** A word Tesseract reads on the clean screenshot with confidence of at least 90. This kept 12,933 of 15,258 screenshot words on the 44 screens. The reference is what the same reader sees on the original, which is the deep-tempest authors' own convention. It is not hand-checked text.
- **Outcome.** A reference word is paired with the word that overlaps its box most in the picture. At a gate, the outcome is exact, wrong, or declined. Declined covers no paired word and a paired word below the gate.

## Planned counts

**1. Outcomes at each gate, restored pictures, 44 screens.** Intervals resample screens.

| Gate | Exact | Wrong | Declined | Answered | Wrong per answer |
|---:|---:|---:|---:|---:|---:|
| 0 | 44,075 | 22,518 | 8,990 | 88.1% | 33.8% |
| 30 | 43,564 | 17,865 | 14,154 | 81.3% | 29.1% |
| **60** | **42,605** | **12,727** | **20,251** | **73.2%** (64.9 to 79.9) | **23.0%** (18.1 to 28.8) |
| 80 | 41,033 | 8,716 | 25,834 | 65.8% | 17.5% |
| 90 | 38,783 | 5,272 | 31,528 | 58.3% (48.9 to 66.6) | 12.0% (9.4 to 15.1) |
| 95 | 26,924 | 973 | 47,686 | 36.9% | 3.5% |

**2. Do confident wrong words remain?** Yes, by the registered rule. At gate 90, 42 of 44 screens had at least one wrong word. The rule required more than half.

**3. What does the restoration add?** The magnitude picture is close to unreadable for this reader. At gate 60 it gave 185 exact, 169 wrong and 75,229 declined. The restored picture gave 42,605 exact and 12,727 wrong. By the registered rule the restorer adds wrong words. It adds far more exact ones. Of the 75,229 words declined on the magnitude picture, 42,347 became exact, 12,663 became wrong and 20,219 stayed declined. Because the magnitude picture answers so little, this comparison says the readable text comes from the restoration step. It cannot say which wrong words the network invented and which the reader misread from a faithful but soft picture.

**4. Do two recordings agree on a wrong word?** Using the first two recordings of each screen, 12,933 reference words:

| Both exact | Same wrong word | Different answers | One or both declined |
|---:|---:|---:|---:|
| 5,470 | 194 | 1,860 | 5,409 |

Accepting a word only when both recordings give the same answer was right 96.6% of the time on 43.8% of words. Requiring every recording of a screen to agree (2 to 12 recordings) gave 3,060 exact and 13 wrong, with 9,860 of 12,933 words unanswered.

**5. Words containing a digit.** 4,412 reference words on 39 screens. At gate 60: 1,706 exact, 854 wrong, 1,852 declined. Wrong per answer was 33.4% (27.6% to 39.8%), against 23.0% for all words. At gate 90 it was 16.1% (242 wrong of 1,507 answered).

**6. Words where the screenshot has none.** Restored pictures produced 611 words at gate 60 that touch no word on the screenshot, 165 at gate 90 and 47 at gate 95. Magnitude pictures produced 11 at gate 60 and none at gate 90.

**The nine screens also in training or validation.** 61 recordings, 13,846 words. At gate 60: 3,205 exact, 834 wrong, 9,807 declined. These screens read worse than the clean ones, so including them does not flatter the network. With nine screens the intervals are too wide to say more.

## One look we did not plan

After scoring we read a sample of the 5,272 wrong words at gate 90. Of them, 4,096 differ from the reference by one character and 32 differ only in letter case. Examples: `than` read as `thari`, `Liu` as `Lin`, `2018.` as `2618.`, `3d` as `2d`, `2001.` as `200).`. Many are punctuation, such as `2014.` read as `2014`. This is description only. Nothing was fixed in advance and no count here supports a claim.

## Limits

- One network, one reader, one public dataset recorded by its authors with their equipment and display. Nothing here says what another receiver, monitor, distance or network would give.
- The reference is Tesseract on the screenshot. Screenshot words it read with low confidence are excluded, which removes harder text from the denominator.
- A wrong word may come from the network, from the reader, or from the pairing rule. The design does not separate them.
- The screens are mostly pages of research papers and web pages in small print. Larger text may read better.
- No person read any picture. Human reading is outside this study.
- No countermeasure was tested.

## Rebuild

The dataset and weights come from the links in the deep-tempest repository at commit `096081cc8efeee393561a753b7b5012d130c5757`. SHA-256 of the dataset zip: `8e3778aebc3a90814b76ceed98fe1bd0b648a70d293ab2c59b647c1796d23c5f`. SHA-256 of the weights: `7f39ce7a119b006ad65df68b72a4e15ccaf576f439ffebbe8c517da1c918d2d0`.

```bash
docker build -t rog-emanations:cpu build
```

```bash
docker run --rm -v "$PWD":/work:ro -v UPSTREAM:/upstream:ro -v DATASET:/data:ro -v WEIGHTS:/weights:ro -v PICTURES:/out rog-emanations:cpu python /work/build/reconstruct.py --upstream /upstream/end-to-end --data /data --weights /weights/deep-tempest_model.pth --split /work/split.tsv --out /out
```

```bash
docker run --rm -v "$PWD":/work -v DATASET:/data:ro -v PICTURES:/out:ro -w /work rog-emanations:cpu python build/read.py --data /data --pictures /out --split split.tsv --responses responses.csv.gz
```

```bash
python3 -B score.py
```

Restoration took about 28 seconds per recording on four CPU threads with seed 0. [pictures.sha256](pictures.sha256) lists the digest of each of the 600 pictures and [LOCK.sha256](LOCK.sha256) fixes the readings. The scorer uses the standard library only, checks the lock, and rewrites [summary.json](summary.json) and [words.csv.gz](words.csv.gz). `plot.py` redraws the figure from summary.json. The pictures themselves are not stored here because they are derived from the authors' dataset.

## Source

Dataset, network and weights are the work of the deep-tempest authors: *Deep-TEMPEST: Using Deep Learning to Eavesdrop on HDMI from its Unintended Electromagnetic Emanations*, [emidan19/deep-tempest](https://github.com/emidan19/deep-tempest).
