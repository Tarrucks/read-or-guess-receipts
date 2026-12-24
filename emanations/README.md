# Does a restored screen picture read, or guess?

**Read or Guess · Study 5 · Tarruck Bonafield Wheeler · 21 December 2026, corrected 24 December 2026**

[Plan before reading](https://github.com/Tarrucks/read-or-guess-receipts/blob/929386cfbafeac5fa3e7973207c336cd61e6d4a1/emanations/PLAN.md) · [Response hashes before scoring](https://github.com/Tarrucks/read-or-guess-receipts/blob/a14e8ba8b56a68ee0f601a8149dfc47b40e2f508/emanations/LOCK.sha256) · [Scorer output](summary.json) · [Every word](words.csv.gz) · [Later checks](followup/checks.json) · [What was corrected](#corrections-after-the-first-version) · [Project](https://canairead.org/)

The earlier four studies used rendered images. This one starts from a recorded signal. The public [deep-tempest](https://github.com/emidan19/deep-tempest) dataset pairs screenshots with recordings of the unintended electromagnetic emissions of the HDMI cable that carried them. Its authors made the recordings. We collected nothing ourselves. We ran their released restoration network on their 300 test recordings and asked one question of every word: was it read exactly, read wrongly, or not answered?

The main panel is 44 screens, recorded 239 times. It holds 12,933 distinct reference words. Counting each word once per recording gives **75,583 word readings**. At the registered confidence gate of 60, Tesseract read **42,605** exactly from the restored pictures, read **12,727** wrongly and gave no answer for **20,251**. Of the words it answered, 23.0% were wrong (interval 18.1% to 28.8%). At gate 90 there were still **5,272** wrong readings, on **42 of the 44** screens.

![Answered share, exact share and wrong share against the confidence gate](gate_sweep.png)

**Summary.** A restored picture can yield words that look confident and are wrong. Raising the gate from 0 to 90 removed 77% of the wrong readings and 12% of the exact ones. Of the answers left, 12.0% were still wrong (9.4% to 15.1%), with 58.3% of readings answered. At gate 95 the wrong share was 3.5%, with 36.9% answered. The result depends heavily on what was on the screen. Pages of conference papers gave 99% of all exact readings. On ordinary desktop and web screens at gate 60, only 15% of readings were answered, about two in three of those answers were wrong, and 5% of all readings were exact.

## What a confident wrong word looks like

| On the screen | Read from the restored picture | Confidence |
|---|---|---:|
| `0.25` | `0.26` | 96 |
| `Deep` | `Deen` | 96 |
| `Martin,` | `Manin,` | 93 |
| `8,` | `3,` | 91 |

These four were chosen, not sampled. The first was not a single slip: three of the five recordings of that screen gave `0.26` at confidence 96, and the other two gave no answer. We show text and not pictures because we found no licence stated for the dataset.

## What was fixed first

The [plan](PLAN.md) fixed the panel, the reader, the reference words, the pairing rule, the gates and the planned counts before any word-level reading of a restored picture was made. An earlier run had already put the same pictures through Tesseract with the authors' script to get page-level character error rates (28.0% on the 44 screens, 35.3% on all 53), and three restored pictures of one screen had been viewed. No word-level result had been seen.

- **Panel.** The authors' test folder holds recordings of 53 screens, 300 in all. The screenshots of nine are byte-identical to files in the authors' real-capture folders, one in training and eight in validation. The planned counts use the other 44. See [Limits](#limits) for the synthetic training folder, which the plan did not check.
- **Pictures.** The restored picture is the output of the released network. The magnitude picture uses no learned model. It is the upstream code's absolute-value formula applied to the stored 0 to 255 channels. Those carry an offset, so it is not a true signal strength.
- **Reader.** Tesseract 5.3.0, English, default settings, on the whole picture.
- **Reference word.** A word Tesseract reads on the clean screenshot with confidence of at least 90, at least two characters and at least one letter or digit. This kept 12,933 of 15,258 screenshot words. The reference is what the same reader sees on the original, which is the dataset authors' own convention. It is not hand-checked text.
- **Outcome.** A reading is paired with a reference word when their boxes overlap by at least half (intersection over union), one to one, largest overlap first. At a gate, the outcome is exact, wrong, or declined. Declined covers no paired reading and a paired reading below the gate.

## Planned counts

**1 and 2. Outcomes at every gate, restored pictures, 44 screens.** Intervals resample screens. Exact per answer is 100% minus wrong per answer.

| Gate | Exact | Wrong | Declined | Answered | Exact per input | Wrong per answer |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 44,075 | 22,518 | 8,990 | 88.1% | 58.3% | 33.8% |
| 10 | 43,877 | 20,244 | 11,462 | 84.8% | 58.1% | 31.6% |
| 20 | 43,755 | 19,220 | 12,608 | 83.3% | 57.9% | 30.5% |
| 30 | 43,564 | 17,865 | 14,154 | 81.3% | 57.6% | 29.1% |
| 40 | 43,325 | 16,258 | 16,000 | 78.8% | 57.3% | 27.3% |
| 50 | 43,015 | 14,486 | 18,082 | 76.1% | 56.9% | 25.2% |
| **60** | 42,605 | 12,727 | 20,251 | 73.2% (64.9 to 79.9) | 56.4% (47.0 to 64.7) | 23.0% (18.1 to 28.8) |
| 70 | 42,025 | 10,883 | 22,675 | 70.0% | 55.6% | 20.6% |
| 80 | 41,033 | 8,716 | 25,834 | 65.8% | 54.3% | 17.5% |
| 90 | 38,783 | 5,272 | 31,528 | 58.3% (48.9 to 66.6) | 51.3% (41.9 to 60.0) | 12.0% (9.4 to 15.1) |
| 95 | 26,924 | 973 | 47,686 | 36.9% | 35.6% | 3.5% |

By the registered rule, confident wrong words remain: at gate 90 they appear on 42 of 44 screens, and the rule required more than half. The other two screens had almost no answers at that gate (0 and 2). Added after the results: four screens hold a third of the wrong readings at gate 90.

**3. What does the restoration add?** Each reading at gate 60, by its outcome on the two pictures:

| On the magnitude picture | Restored: exact | Restored: wrong | Restored: declined |
|---|---:|---:|---:|
| Exact (185) | 150 | 22 | 13 |
| Wrong (169) | 108 | 42 | 19 |
| Declined (75,229) | 42,347 | 12,663 | 20,219 |

By the registered rule the restorer adds wrong words. It adds far more exact ones. The magnitude picture is close to unreadable for this reader, so the comparison says the readable text comes from the restoration step. It does not say how a wrong word arose.

**4. Do two recordings agree on a wrong word?** The first two recordings of each screen, 12,933 words, gate 60:

| Both exact | Same wrong word | Different answers | One or both declined |
|---:|---:|---:|---:|
| 5,470 | 194 | 1,860 | 5,409 |

Accepting a word only when both recordings agree answered 43.8% of words. Of those answers 96.6% were right, which is 42.3% of all words. Over every pair of recordings (232,304 comparisons, descriptive), agreement answered 48.0%. Of those 97.2% were right, which is 46.6% of all comparisons. Requiring every recording of a screen to agree gave 3,060 exact and 13 wrong, with 9,860 of 12,933 words unanswered. Added after the results: the plan said recordings of a screen were minutes apart, but the file names show the first two are a median of 6.5 seconds apart, so this measures repeatability in one setting. It is not independent confirmation.

**5. Words containing a digit.** 4,412 readings on 39 screens. At gate 60: 1,706 exact, 854 wrong, 1,852 declined, so 58.0% were answered and 38.7% were exact. Wrong per answer was 33.4% (27.6% to 39.8%), against 22.5% for words with no digit (74.1% answered). At gate 90 it was 16.1% with 34.2% answered. Added after the results: most of the gap is punctuation. Ignoring marks at the ends of words, the wrong shares at gate 60 are 21.7% and 20.3%. Digit words are still recovered less often: 45.4% exact against 59.1%.

**6. Words where the screenshot has none.** These figures are from [followup/checks.json](followup/checks.json), because the scorer's own count covers all 53 screens. On the 44 screens, restored pictures gave 511 readings at gate 60 that touch no word on the screenshot, 152 at gate 90 and 43 at gate 95. Magnitude pictures gave 11, 0 and 0. Added after the results: fewer than half of the 511 (227) have the form of a reference word. The screenshot reader can miss real text, so this count cannot show invention.

**Outside the main panel.** All 53 screens at gate 60: 45,810 exact, 13,561 wrong and 30,058 declined of 89,429. The nine excluded screens: 3,205 exact, 834 wrong, 9,807 declined of 13,846. Two of the nine are paper pages and give 3,147 of those exact readings. The other seven are desktop or web screens and were almost entirely declined. The group's result reflects its content and cannot show whether earlier exposure helped.

## Checks made after seeing the results

None of these were planned. They describe this panel. [followup/checks.py](followup/checks.py) recomputes them from the locked readings unless another file is named.

**What was on the screen mattered most.** The screens were split by file name after scoring.

| Gate 60 | Readings | Exact | Wrong | Declined | Answered | Exact per input | Wrong per answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 31 conference-paper pages | 67,273 | 42,187 | 11,925 | 13,161 | 80.4% | 62.7% (54.7 to 70.8) | 22.0% (17.2 to 27.6) |
| 13 desktop or web screens | 8,310 | 418 | 802 | 7,090 | 14.7% | 5.0% (2.4 to 9.0) | 65.7% (60.2 to 70.2) |

The pooled 23.0% therefore describes paper pages. Giving every screen equal weight, the mean wrong share is 38.6% (30.9% to 46.4%). The authors' training set includes other pages from the same conference, so paper pages are probably the favourable case. Text size, font, colour, layout and language also differ between the groups, and this design cannot separate them.

**The wrong share is not a punctuation artefact.** Comparing letters and digits only and ignoring case, 20.1% of answers at gate 60 and 10.0% at gate 90 are still wrong. The answered shares do not change (73.2% and 58.3%). That rule also forgives a lost decimal point. Of the 5,272 wrong readings at gate 90, 4,096 differ from the reference by one character, and in 834 of those the change is only punctuation or case. Changing the overlap rule (0.3 to 0.7) and the reference confidence (0 to 95) moves the wrong share between 20.2% and 25.3% at gate 60, and between 10.9% and 12.8% at gate 90.

**A wrong number still looks like a number.** Of 2,145 answered plain numbers at gate 60, 265 were a different valid number and 173 were no longer a number. At gate 90 it was 60 and 30 of 1,270.

**Confidence is a ranking, not a probability.** Share of paired readings that were exact:

| Confidence | 60 to 69 | 70 to 79 | 80 to 89 | 90 to 92 | 93 to 94 | 95 | 96 and above |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact | 23.9% | 31.4% | 39.5% | 58.8% | 88.6% | 90.2% | 97.2% |

**Agreement beats a stricter gate by a small margin.** One recording, with its gate raised until it answered the same 43.8% of words, was wrong 4.9% of the time. Two agreeing recordings were wrong 3.4% of the time. Taking the more confident of the two readings gave 4.4%.

**What declined means.** Of the 20,251 declined readings at gate 60, 56% were rejected by the gate, 27% had a reading that overlapped too little to pair and 17% had none. At least six recordings are displaced vertically, three of them by 100 pixels or more, so some readable words were counted as declined. Undoing those shifts, estimated from the reference words, raises exact per input from 56.4% to 57.3% and leaves the wrong share at 23.0%.

**Did the network or the reader make the error?** The planned counts cannot say. In a sample of 60 wrong readings at gate 90, at most three per screen, an AI model wrote down what each enlarged crop of the restored picture showed before seeing either word. In 32 it wrote the same wrong word as Tesseract. In 5 it wrote the word on the screenshot. In 23 it wrote something else or was unsure. This suggests that many confident errors were already drawn in the restored picture. The sample is small and capped, and no person judged it. Every crop position and transcription is in [followup/sample.tsv](followup/sample.tsv).

## What this means

Treat text from a restored picture as a lead to check, not as a transcript. Names and numbers need another source. A readable paper page does not show that other screens are readable, and an unreadable desktop does not show that it is safe. No countermeasure was tested here.

## Limits

- **Training exposure.** The plan checked the authors' real-capture folders only. The screenshots of 39 of the 44 screens are also in their synthetic training folder, and the other five are in the synthetic test folder ([followup/exposure.tsv](followup/exposure.tsv)). Those five are all desktop or web screens and gave only 39 of the 42,605 exact readings (1.0% exact, 3.8% answered). Exposure and screen type are therefore mixed in this panel, and it cannot separate them. We think the released network was not trained on them. On the 300 test recordings it scores PSNR 15.2 and SSIM 0.787 ([followup/pictures.json](followup/pictures.json)), and the earlier run gave 35.3% character error. All three match the paper's model trained on real captures only. The authors do not say which model the file is, so this is not confirmed.
- One network, one reader and one public dataset. The authors recorded it with an antenna close to the cable, at one display mode, and supply it already aligned to the screen. Nothing here says what another receiver, monitor, distance or network would give.
- The reference is Tesseract on the screenshot. At least six of the 13 desktop and web screens are in Spanish, and the reader used English for both the reference and the reading.
- The magnitude picture is a weak baseline. Removing its stored offset on one recording per screen still left over 99% of words declined.
- Repeated recordings are not independent, and words are counted once per recording.
- No person's reading was measured.

## Corrections after the first version

The registered plan, scorer, panel and locked readings are unchanged. Every planned count in `summary.json` stands except count 6. An audit on 24 December corrected this page.

- It said the network had not seen the 44 screens in training. That was not established. See the first limit.
- Count 6 gave 611, 165 and 47. Those cover all 53 screens, because the scorer does not restrict that count. The plan called for the 44. `summary.json` still holds the wider count, because the registered scorer was not edited.
- It said that including the nine excluded screens "does not flatter the network". Their content explains their result, so the inference was wrong.
- It said no restored picture had been read by Tesseract before the plan. The earlier page-level run had done so, as the plan discloses.
- It called the magnitude picture "signal strength" and the screens "small print". Neither was right.
- It left out the split by screen type, several quantities the plan asked for and the time between recordings.

## Rebuild

The planned counts need only Python. From `emanations/`:

```bash
python3 -B score.py
```

```bash
python3 -B followup/test_score.py
```

```bash
python3 -B followup/checks.py
```

The first checks the lock and rewrites `summary.json` and `words.csv.gz`. The second runs the scorer on a small fixture with answers known by hand. It was added to the repository after the results. The third rewrites the later checks, including count 6 on the 44 screens.

To repeat the restoration and the reading, work in a copy of the repository. Get the dataset and weights from the links in the deep-tempest repository at commit `096081cc8efeee393561a753b7b5012d130c5757`. The dataset zip has SHA-256 `8e3778aebc3a90814b76ceed98fe1bd0b648a70d293ab2c59b647c1796d23c5f` and the weights `7f39ce7a119b006ad65df68b72a4e15ccaf576f439ffebbe8c517da1c918d2d0`. Set four absolute paths first: the deep-tempest checkout, the unzipped dataset folder that contains `capturas`, the folder holding `deep-tempest_model.pth`, and an empty output folder.

```bash
export UPSTREAM=/absolute/path/deep-tempest DATASET=/absolute/path/dataset WEIGHTS=/absolute/path/weights PICTURES=/absolute/path/pictures
```

```bash
docker build -t rog-emanations:cpu build
```

```bash
docker run --rm -v "$PWD":/work:ro -v "$UPSTREAM":/upstream:ro -v "$DATASET":/data:ro -v "$WEIGHTS":/weights:ro -v "$PICTURES":/out rog-emanations:cpu python /work/build/reconstruct.py --upstream /upstream/end-to-end --data /data --weights /weights/deep-tempest_model.pth --split /work/split.tsv --out /out
```

```bash
docker run --rm -v "$PWD":/work:ro -v "$DATASET":/data:ro -v "$PICTURES":/out -w /work rog-emanations:cpu python build/read.py --data /data --pictures /out --split split.tsv --responses /out/responses.csv.gz
```

```bash
docker run --rm -v "$PWD":/work -w /work rog-emanations:cpu python plot.py
```

Restoration took about 28 seconds per recording on four processor threads. Compare the new pictures with [pictures.sha256](pictures.sha256) and the new readings with [LOCK.sha256](LOCK.sha256). In the audit, a repeat of five recordings and of more than 100 readings on the same image matched exactly. A different processor or library version may not. The usage of `exposure.py` and `pictures.py` is at the top of each file in [followup](followup). The pictures are not stored here.

## Source

Fernández, S., Martínez, E., Varela, J., Musé, P., and Larroca, F. 2024. *Deep-TEMPEST: Using Deep Learning to Eavesdrop on HDMI from its Unintended Electromagnetic Emanations*. Proceedings of the 13th Latin-American Symposium on Dependable and Secure Computing (LADC '24), pages 91 to 100. [doi.org/10.1145/3697090.3697094](https://doi.org/10.1145/3697090.3697094) · [Preprint](https://arxiv.org/abs/2407.09717) · [Code, dataset and weights](https://github.com/emidan19/deep-tempest)
