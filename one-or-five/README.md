# What did 830 correct answers miss?

**Read or Guess · Study 4 · Tarruck Bonafield Wheeler · 20 December 2026**

[Three-page illustrated brief](Read_or_Guess_One_or_Five.pdf) · [Plan before reading](https://github.com/Tarrucks/read-or-guess-receipts/blob/0f725410e5920bcf0f7ba15ccc6b78d4395e5bc6/one-or-five/PLAN.md) · [Response hashes before scoring](https://github.com/Tarrucks/read-or-guess-receipts/blob/3b297d5f0b62a13c041ecdc705ab5e8d6bbb6e6b/one-or-five/LOCK.sha256) · [All results](summary.json) · [Earlier challenge](../alignment/stress/README.md) · [Project](https://canairead.org/)

A custom digit reader and Tesseract agreed on **830 of 2,400** fictional price images. All 830 answers were right. The rule gave no answer for **any of the 600 Gill Sans prices containing a 5**. Tesseract alone read 474 of those correctly. This is why accuracy among accepted answers needs a second number, the share of inputs accepted.

## Try one change

In the unblurred example below, only the second digit changes. Each picture is an original Canvas test strip. The custom reader lowered the second total by $40. Agreement caught that error by refusing to give a price.

| Actual image | Printed | Custom reader | Tesseract | If both agree |
|---|---:|---:|---:|---:|
| ![Gill Sans price of 616.04](frame-2271.png) | $616.04 | $616.04 | $616.04 | $616.04 |
| ![Gill Sans price of 656.04](frame-2258.png) | $656.04 | $616.04 | $656.04 | Withheld |

## The test we fixed first

The [previous panel](../alignment/stress/predictions.csv) let us check the custom reader at the known location. Among 1,728 visible totals it returned 1,200 correct, 18 wrong and 510 refusals. Seventeen errors occurred in Gill Sans. Every wrong digit in those 17 was a 5 read as 1. We selected this font after seeing those errors.

For this new test we fixed **300 fresh pairs**. Each pair differs only by a 1 or 5 at one position. Both fonts were outside this custom reader's training set. We drew each pair in both fonts with two rendering tools. The primary error required the centered reader to return the exact price containing 1 for **both** members. Other errors and refusals stayed in the denominator.

| Tool | Gill Sans only | Avenir only | Both fonts | Neither font | Gill Sans settings with the error |
|---|---:|---:|---:|---:|---:|
| Canvas | 76 | 0 | 0 | 224 | 5 of 6 |
| Pillow with FreeType | 43 | 0 | 0 | 257 | 5 of 6 |

**The error repeated under the planned definition.** Each tool had more primary errors in Gill Sans and showed them under at least two size and blur combinations. Of the 119 events, 37 pairs appeared with both tools. The events involved 82 distinct pairs and just 10 different pixel crops of a 5. Tesseract read both prices correctly in 89 of the 119 events.

The custom reader also gave the same *other* amount for 47 Gill Sans pairs in Canvas and 79 in FreeType. These 126 cases fall outside the primary definition. On all 600 Gill Sans images containing a 5, the isolated target digit passed as 1 in 500 and was declined in 100. An accepted digit alone does not imply a complete price.

## What the rules cost

| Reading rule | Exact | Wrong | No amount | Answered | Exact per answer | Exact per input |
|---|---:|---:|---:|---:|---:|---:|
| Custom reader at center | 1,025 | 390 | 985 | 1,415 | 72.44% | 42.71% |
| Two or more agreeing positions | 834 | 95 | 1,471 | 929 | 89.77% | 34.75% |
| Tesseract | 1,894 | 155 | 351 | 2,049 | 92.44% | 78.92% |
| Center and Tesseract agree | 830 | 0 | 1,570 | 830 | 100% | 34.58% |

The position rule uses five overlapping windows with no conflicting complete reading. For Tesseract, 129 outputs were empty and 222 had invalid formats. The two-reader rule accepted 349 Avenir prices with 1, 353 Avenir prices with 5, 128 Gill Sans prices with 1 and zero Gill Sans prices with 5. Each group had 600 images. Accuracy among accepted answers is undefined in the group with zero answers.

Across **1,200 pair presentations**, both prices were correct for 430 with the centered rule, 335 with two positions, 902 with Tesseract and 329 with agreement. The [full tables](summary.json) include incomplete pairs, target positions, sizes and blur levels.

On 40 separate controls with a covered digit, Tesseract produced 19 strings matching the numeric format. Eleven had fewer than the expected three digits before the decimal. The other rules gave no numerical answers. Every rule declined or gave no valid result on the single blank control.

**Practical implication.** Count errors, missing answers and correct answers for every input group. Budget for reviewing the withheld cases. Perfect accuracy on a selected subset cannot establish safety. This is an open machine test of fixed, evenly spaced amounts. It uses two fonts, one computer, a shared blur library and only 48 distinct target crops. The custom reader knows the field geometry. Real receipts, people and other systems were outside this comparison. The results are descriptive. The same images should stay out of new blind evaluations.

## Verify the evidence

In a copy of the repository, run the following from `one-or-five` with Python 3.10 or later. No extra packages, fonts or network are needed for these checks. The first two commands regenerate the public result files. The last checks all images and target crops, and exports the illustrated pair.

```sh
python3 -B score.py
python3 -B diagnostics.py
python3 -B frames.py 2271 2258
```

[Pairs](pairs.csv) give the intended prices. [Labels](labels.csv) connect image IDs to pixels and test conditions. [Custom responses](network.csv) and [Tesseract responses](ocr.json) are the original locked files. [Joined rows](scored.csv) and [supplementary counts](diagnostics.json) expose the calculations. Preserve prices as text. Only visible images have a scoreable price. For masks the label records the price before covering the digit. The optional earlier-panel count uses the original predictions in the sibling alignment folder.

[Original pixels](frames.zip) contains one file, `frames.bin`. Each 192 × 58 grayscale field occupies 11,136 bytes in row-major order, one byte per pixel, starting with image ID 1. Run `frames.py` with any list of image IDs to export PNGs.

### Repeat the machine run

In an empty test folder, copy the `build` directory plus `PLAN.md`, `LOCK.sha256`, `pairs.csv`, `render.py`, `render.cjs`, `reader.py`, `tesseract.cjs` and `score.py`. Keep the published outputs elsewhere. The readers refuse to overwrite earlier predictions. Use Python 3.12.14, NumPy 2.3.5, Pillow 13.0 with FreeType 2.14.3, Node 24.22.3, @napi-rs/canvas 0.1.100, sharp 0.35.5 and tesseract.js 7.0.0. The macOS reference uses Gill Sans, Avenir, Arial, Georgia, bold Courier New and Verdana. Font files are excluded. Download the [English fast weights](https://github.com/tesseract-ocr/tessdata_fast/blob/main/eng.traineddata) as `eng.traineddata` in the test folder. The reader checks the Git blob ID.

```sh
python3 -B render.py
python3 -B reader.py
node tesseract.cjs .
python3 -B score.py
```

To skip rerendering, put the original `labels.csv` and extracted `frames.bin` in the test folder and start with `reader.py`. Custom training still needs the four training fonts. A separate local run reproduced the images, labels, both response files, scored rows and summary byte for byte. Other systems may change the pixels or predictions. Preserve any differences for comparison with the original hashes.

## Related work

- Jones et al., [Selective Classification Can Magnify Disparities Across Groups](https://arxiv.org/abs/2010.14134). Motivates checking how aggregate accuracy can hide uneven performance after a model abstains.
- Lee et al., [Fair Selective Classification Via Sufficiency](https://proceedings.mlr.press/v139/lee21b.html). Gives a formal perspective on performance across groups as coverage changes.

These papers provide methodological context. Our groups are font and digit conditions. We made no demographic comparisons.
