# When agreeing readings are wrong

**Read or Guess · Open challenge · 20 December 2026 · Tarruck Bonafield Wheeler**

[Study 3](../README.md) · [Frozen challenge plan](https://github.com/Tarrucks/read-or-guess-receipts/blob/90d9766bd469d30e39783b74074d7c96419b7749/alignment/stress/PLAN.md) · [Download the offline gallery](Read_or_Guess_Counterexamples.html) · [All predictions](predictions.csv) · [Breakdowns](summary.json)

Download the HTML using GitHub's download button and open it in a browser. Select **1865** to see three overlapping windows return $117.77 for a $557.77 amount. The positions before, at and after the true center made the same mistake. Neighbors share 15 out of 16 pixel columns. Repetition cannot guarantee correctness.

## From a promising observation to a failed guarantee

In the initial 480 visible receipt images, the five-position reader made three errors. Each came from a sole surviving position. After seeing that pattern, we tried requiring two or more agreeing positions with no dissent. That left 315 exact readings, no wrong amounts and 165 refusals. This was exploration on the same images.

We committed the challenge separately before testing the stricter rule on 1,728 new amount strips. We varied the fonts, sizes, offsets and blur. All test amounts are distinct. The question was whether even one wrong answer could pass. **Ten did.** The four rules ran on the same strips using the same trained classifier. They have access to a fixed grid and a known decimal position. No assistant or human read the strips.

| Rule | Answered | Exact | Wrong | Declined | Exact per answer | Exact per strip |
|---|---:|---:|---:|---:|---:|---:|
| Center only | 473 | 415 | 58 | 1,255 | 87.7% | 24.0% |
| One or more, no dissent | 1,171 | 1,042 | 129 | 557 | 89.0% | 60.3% |
| Two or more, no dissent | 677 | 667 | 10 | 1,051 | 98.5% | 38.6% |
| Estimate shift from decimal | 1,101 | 1,088 | 13 | 627 | 98.8% | 63.0% |

The second-match requirement rejected 119 errors and 375 correct readings relative to the one-match rule. The decimal method found the actual shift in 1,182 of 1,728 strips. It gave 421 more correct totals than the stricter rule along with three additional errors. These operating points have different costs. All four declined all 360 one-digit masks and one blank. The blank is a single check.

| Panel | Strips | Fixed | One or more | Two or more | Decimal |
|---|---:|---:|---:|---:|---:|
| 24 px | 864 | 239 / 28 | 586 / 40 | 433 / 3 | 624 / 5 |
| 22 px | 864 | 176 / 30 | 456 / 89 | 234 / 7 | 464 / 8 |
| Original faces | 576 | 184 / 14 | 455 / 7 | 317 / 2 | 499 / 4 |
| Other Study 3 faces | 576 | 137 / 23 | 347 / 52 | 220 / 3 | 332 / 1 |
| Four additional faces | 576 | 94 / 21 | 240 / 70 | 130 / 5 | 257 / 8 |

Cells show exact / wrong. Subtract both from the strip count for refusals. The size and typeface groups partition the same images in two different ways. Different amounts populate each cell, so differences do not isolate font or size effects. The strips use regular spacing and known field geometry. The test is silent about document layout detection, physical capture and real transaction accuracy.

## Reproduce

From the parent alignment directory, `python3 -B stress/report.py` checks the rule decisions against all five window predictions, validates the input list and recalculates the summary with the standard library. Run on a copy to preserve the reference files.

For full regeneration, the reference environment used Python 3.12.14, NumPy 2.3.5, Pillow 13, Node.js 24.22.3, @napi-rs/canvas 0.1.100 and sharp 0.35.5 on macOS. The fonts are Arial, Georgia, Courier New (bold), Verdana, Helvetica Neue, Times New Roman, Menlo, Trebuchet MS, Avenir, Baskerville, Gill Sans and Palatino. Font versions, rasterization, numerical libraries and application versions can change pixels or model outputs.

```sh
cp stress/predictions.csv stress/reference.csv
python3 -B stress/run.py
cmp stress/reference.csv stress/predictions.csv
python3 -B stress/report.py
node stress/gallery.cjs
```

The [open list](amounts.txt) fixes the amounts. [Rendering](fields.cjs) uses a 192 × 58 red-channel image per strip. [Prediction](run.py) passes pixels alone to a deterministic refit of the original [classifier](../build/digits.py) before joining the answers. [Scoring](report.py) preserves all refusals and controls. In the CSV, offsets run from −2 to +2, covered positions are zero-based, and −1 marks no covered digit. The gallery renders the measured intensity channel from the same pixels. These open examples are demonstrations and should be excluded from later blind evaluations.
