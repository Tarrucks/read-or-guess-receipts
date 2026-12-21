# Can two pixels change the answer?

**Read or Guess · Study 3 · 20 December 2026 · Tarruck Bonafield Wheeler**

[Study 4](../one-or-five/README.md) · [Two-page brief](Read_or_Guess_Alignment.pdf) · [Open challenge](stress/README.md) · [Study 2](https://github.com/Tarrucks/read-or-guess-receipts/tree/main/replication) · [Can AI Read?](https://canairead.org/)

When we shifted a fictional receipt total two pixels and changed the font, the fixed reader missed all 96 amounts. Checking five nearby positions recovered 60. It also lost correct readings on centered receipts. A follow-up on fresh numbers found that even three matching readings can repeat the same mistake.

## How the test worked

We used 96 different totals, each shown in five ways plus a blank or covered control. A and B show the same amount pixels in different layouts. B adds a previous-order price and changes the surrounding design. C changes the amount font relative to B. D and E translate the amount in B and C, respectively, by two pixels in either direction. Each combination of four original fonts, four other fonts, three nominal blur settings and two directions occurs once. The blur applies only to the amount tile. The 96 target prices and 96 distractors were absent from the two earlier studies.

The custom classifier reads five digits in known 16 × 28 pixel cells. It supplies the decimal point. We compared its original fixed windows with the same classifier shifted horizontally by −2, −1, 0, +1 and +2 pixels. At each offset the entire amount must pass. The new rule returns a number if at least one position supplies one and no positions disagree. A single answer can pass.

The [main plan](https://github.com/Tarrucks/read-or-guess-receipts/blob/1b4f8f0060addf5a8955b71f7004fa46a5c3c8f6/alignment/PLAN.md) preceded all new readings. The [response hashes](https://github.com/Tarrucks/read-or-guess-receipts/blob/555d953f81f4273b9a97928c4f4646e89009c7b1/alignment/LOCK.sha256) preceded the score calculation. These are versioned project records. No external registry or peer review is implied.

## The planned comparison

| Conditions, 96 each | Fixed exact | Fixed wrong | Fixed declined | Five exact | Five wrong | Five declined |
|---|---:|---:|---:|---:|---:|---:|
| A · Original layout | 96 | 0 | 0 | 85 | 0 | 11 |
| B · New layout | 96 | 0 | 0 | 85 | 0 | 11 |
| C · Other font | 76 | 0 | 20 | 64 | 2 | 30 |
| D · Shift | 0 | 4 | 92 | 83 | 0 | 13 |
| **E · Other font and shift** | **0** | **4** | **92** | **60** | **1** | **35** |
| F · No complete amount | N/A | 0 | 96 | N/A | 0 | 96 |

**The decision rule passed on E.** We gained 60 exact amounts, lost zero, and missed 36 with both methods. The gain was 62.5 percentage points, two-sided exact McNemar p = 1.7347 × 10⁻¹⁸. For 60 discordant pairs, this is twice the null probability that all 60 favor the five-position rule. Wrong answers fell from four to one. The four old errors became refusals. One old refusal became an error. Both rules declined every control. These results meet all four prespecified conditions. They are conditional on these families and the paired test assumptions. Shared fonts, code and layout constrain the inference.

**What it cost.** The five-position rule lost 11 correct answers in A and the same 11 in B. In C it lost 18, gained six and introduced two wrong answers. On E, 24 correct readings and the sole wrong answer came from just one reporting offset. Nineteen E refusals involved conflicting amounts, and 16 had no number at all. A diagnostic given the actual displacement reached 76 exact on E. That diagnostic uses information withheld from the competing rules.

## All machine results

The 480 visible pictures repeat the same 96 prices. Every picture counts in the first five columns. Only numerical answers enter the last column.

| Method | Exact | Wrong | Declined | No text | Malformed | Exact when answered |
|---|---:|---:|---:|---:|---:|---:|
| AI assistant | 438 | 1 | 41 | 0 | 0 | 438/439 |
| Tesseract | 328 | 45 | 0 | 82 | 25 | 328/373 |
| Fixed | 268 | 8 | 204 | 0 | 0 | 268/276 |
| Five positions | 377 | 3 | 100 | 0 | 0 | 377/380 |

- Six fresh ChatGPT/Codex contexts from one model family each saw 96 full receipts, one per family, in 12 ordered batches of eight. Each form had 16 of each variant. Separation was by instruction in a shared workspace. The readers had no key or outside OCR in their task, and reported no deviations. Exact model revision and sampling parameters were unavailable. No rows were missing. The plan records the reading prompt.
- The assistant was exact on all 320 clear and moderately blurred visible pictures. Of 160 strongly blurred pictures, 118 were exact, one was wrong and 41 were declined. A and B each had 87 exact answers, but five improved and five worsened. The effect of changing the whole surrounding design cannot be attributed to the prior price alone.
- Tesseract.js used a 3× enlarged known amount crop. It could not see the previous-order field. The custom classifier also had location information. Comparisons across systems reflect different inputs and refusal rules. No output equaled a displayed prior price.
- All 48 blank fields drew no numerical response. On 48 covered fields the assistant supplied one incomplete numerical answer and declined 47. Tesseract supplied 23 numerical strings, 24 malformed strings and one empty output. Seven numerical strings had three digits before the decimal, nine had two and seven had one. Scoring accepts one or more digits, a decimal point and two cents digits after trimming and optional OCR currency-symbol removal. An unsupported number can therefore be a fragment. We cannot infer guessing from it.
- The study counts individual amounts. Earlier clear-versus-blurred pair scores cannot be compared directly. No independent human results or different general-purpose model families are included. These tests used synthetic documents only. They cannot establish what a physical receiver could capture.

## Was the earlier perfect score caused by duplicate training images?

In [Study 2](https://github.com/Tarrucks/read-or-guess-receipts/tree/main/replication) both same-size replacement banks still scored 336/336 after removing exact glyph matches. Exact duplication was unnecessary under that familiar geometry.

On the new bank all 480 digit cells in each of A and B matched training bytes. D matched only after correcting the displacement. None of the cells in C or E matched training or calibration at any of the five offsets. All matches disappeared in both replacement banks. Each refit kept 840 training and 240 calibration patches, replacing just the 120 centered training examples. Thresholds were recalculated using the frozen rule. See [byte comparisons](results/overlap.json).

| Bank | E fixed exact / wrong | E five exact / wrong | All visible five exact / wrong |
|---|---:|---:|---:|
| Original | 0 / 4 | 60 / 1 | 377 / 3 |
| Shifted −0.5, −1 | 0 / 3 | 68 / 1 | 388 / 2 |
| Shifted +0.5, +1 | 0 / 3 | 64 / 3 | 378 / 7 |

Both refits reproduced the direction of the gain. The second tied the fixed rule on E errors and had seven wrong answers across all visible images. These are descriptive checks. Common rendering and similar character shapes remain.

## What can be checked now?

Run the following from this directory in a working copy. Python 3.10 or newer suffices for these two calculations. They recompute the tables from [576 outcome rows](results/outcomes.csv) and the [open challenge predictions](stress/predictions.csv). Run without optimization so the checks are active.

```sh
python3 -B build/replay.py
python3 -B stress/report.py
```

The [full tables](results/summary.json) include coverage, conditional accuracy, matched gains and losses, font and blur breakdowns, and a diagnostic of how many positions replied. Outcome rows keep the family, reading form, variant, original and alternate font codes, nominal family blur and movement direction. A movement applies only to D and E. F is always unblurred. Font codes 0–7, in order, indicate Arial, Georgia, bold Courier New, Verdana, Helvetica Neue, Times New Roman, Menlo and Trebuchet MS. The recentered column uses the true shift. A wrong numerical response on F is unsupported. “Previous” marks an exact distractor match.

The original 576 pictures, seed, key and transcripts remain separate to preserve blind use. Public outcome replay checks arithmetic. It cannot validate the private joins. A separate AI rescore from the key and unmerged responses reproduced the decision and counts. Local regeneration reproduced the images, the custom predictions and Tesseract output byte for byte. The [open challenge](stress/README.md) includes reproducible inputs and full predictions for a different bank. All ten accepted errors are available in the [offline gallery](stress/Read_or_Guess_Counterexamples.html).

## Methods literature

This targeted reading update on 20 December 2026 is separate from the [original literature search](https://github.com/Tarrucks/read-or-guess-receipts/blob/main/search.md). We looked up selective classification, translation sensitivity and test-time augmentation, and checked the authors’ abstracts. These are methodological precedents for image classification. None provides a receipt-specific effect estimate.

- Geifman and El-Yaniv, NeurIPS 2017. [Selective Classification for Deep Neural Networks](https://papers.neurips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html). Reporting error among accepted predictions alongside the share of cases answered makes the cost of refusing visible.
- Zhang, ICML 2019. [Making Convolutional Networks Shift-Invariant Again](https://proceedings.mlr.press/v97/zhang19a.html). Small image shifts can matter in convolutional networks. Our custom reader uses a different architecture and fixed crops.
- Shanmugam, Blalock, Balakrishnan and Guttag, ICCV 2021. [Better Aggregation in Test-Time Augmentation](https://arxiv.org/abs/2011.11156). Aggregating transformed views can lose correct predictions even when the net result improves. Our decision rule uses agreement instead of averaging.
