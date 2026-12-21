# What changed when receipts blurred?

**Read or Guess · Balanced replication 2.0 · Machine results · 20 December 2026**

Tarruck Bonafield Wheeler

[Two-page brief](Read_or_Guess_Replication.pdf) · [Original study](https://github.com/Tarrucks/read-or-guess-receipts/releases/tag/v1.0.0) · [Preregistered plan](https://github.com/Tarrucks/read-or-guess-receipts/commit/83cc1989d0f27063f387b6ef87a7ed3478b63889) · [Response lock](https://github.com/Tarrucks/read-or-guess-receipts/commit/80a3bc6880f2eb7ad495b14bb5d3d3549a2b3463) · [Project home](https://canairead.org/)

## What held up

The assistant read 56 of 56 clear pairs exactly and 27 of 56 strongly blurred pairs exactly. **All 29 failures under strong blur involved an abstention.** Thirteen pairs had two abstentions. Fifteen paired one abstention with one correct amount. One paired an abstention with a wrong amount. All 56 moderately blurred pairs passed.

The prespecified clear advantage was estimated at 51.79 percentage points. The paired table had 27 joint passes, 29 clear-only passes, zero strong-only passes and zero joint failures. The exact two-sided McNemar p-value was 3.7253 × 10⁻⁹, conditional on the usual assumptions for the discordant pairs. Five features limit inference. There were only four layouts, one vision-language model family, eight sessions with shared context within each session, synthetic data and one run. The comparison does not establish why a wrong digit was produced.

| Strong blur | Exact | Wrong number | Declined | No text | Malformed | Both totals exact |
|---|---:|---:|---:|---:|---:|---:|
| Assistant | 69 | 1 | 42 | 0 | 0 | 27/56 |
| Tesseract | 10 | 12 | 0 | 68 | 22 | 4/56 |
| Fixed-cell classifier | 112 | 0 | 0 | 0 | 0 | 56/56 |
| Font held out, exploratory | 41 | 5 | 66 | 0 | 0 | 19/56 |

Counts represent 112 strong-blur images per reader. The last column uses the 56 families as its denominator. No rows were missing. For clear, moderate, blank and masked trials, see [complete tables](summary/results.json). The new input bank contains 112 totals absent from study 1. Only 2/24 strongly blurred pairs passed in study 1. The direction of the decline replicated. The two magnitudes are not interchangeable because spacing, nuisance codes, assignment, amount sets and readers differed.

## How much did the sessions matter?

Every ordered pair of distinct sessions appeared once per severity. Each form contained 14 images per severity plus seven blanks and seven masked images. Each set of eight had one image of each type. The assistant gave 11, 14, 5, 6, 13, 6, 11 and 4 numerical answers across the eight forms at strong blur. Variation persisted despite balanced assignments. All sessions attempted at least four strong-blur images this time. By layout, pairs passed 10, 3, 2 and 12 times out of 14. These differences could reflect layout, character identity, session behavior or a combination.

## Why the systems differ

- The assistant received entire PNGs in order, eight at a time, with the instruction in [PLAN.md](PLAN.md). It used eight fresh, separate ChatGPT/Codex contexts and had no answer key or label information in the prompt. The sessions reported all 56 first answers each with no missing items or deviations. Separation was instruction-based within a shared workspace. Apparent blur and masking were visible. The model revision and decoding settings were unavailable.
- Tesseract.js 7.0.0 used the known amount box, 3× cubic enlargement and a single-line English recognizer. Its empty output is distinct from an explicit abstention. It supplied 20 amounts on 56 fully masked digits. This count includes any string matching digits, decimal point and two cents digits after optional dollar removal, regardless of the number of digits before the point. The remaining masked outputs were 34 malformed and two empty. It returned no text on 56 blanks.
- The supervised digit classifier used known 16 × 28 pixel crops and inserted a decimal after the third digit. It was trained on 840 rendered examples of individual digits and calibrated on 240 further examples. An ink-mass rule rejects solid black and white crops. The classifier and assistant each declined all 56 masked fields and all 56 blanks. The outcome cannot establish that their reasons were the same.
- The three machine systems completed 1,344 readings. They had different information and decision rules. The assistant result is from one vision-language family. No independent outside chatbot or human result is included. Apple Vision failed on a study 1 practice image before collection and contributed no trials.

## Three tests of the perfect result

**Identical crops.** All 1,680 numerical digit crops matched training patches exactly. The full amounts were new, but the reader encountered familiar glyphs in a known position. The following checks were added after the planned outcomes. They do not replace the locked results.

1. [Localization check](summary/offsets.json). Moving all five sampling windows 2 pixels right without changing the test pictures reduced strong-blur accuracy to 4/112, with 10 wrong and 98 refusals. At 2 pixels left it was 5/112. The file reports the entire range from −3 to +3.
2. [Unseen-font check](summary/font_holdout.json). For each layout, remove its typeface from both training and calibration and retrain from scratch. Each fold had 630 training glyphs and 180 calibration glyphs. No evaluated digit crop matched the retained glyph bank byte for byte. Across 336 visible amounts, 129 were correct, five were wrong and 202 were declined. Font exclusion also changes training-set size and the recalculated confidence gate. This stress test cannot isolate a pure font effect.

3. [Same-size replacement](summary/no_center.json). We kept 720 training samples and all 240 calibration samples unchanged. We replaced the 120 centered samples with 120 shifted samples. Both directions gave zero byte matches with any of the 1,680 test crops, which represented 120 distinct glyph patches. Both refits still read all 336 visible totals exactly and declined all 112 controls. [Replacement code](build/no_center.py).

**What this changes.** Exact duplication was present, but it was unnecessary for a perfect score with these familiar fonts and known locations. Similar glyphs, common rendering and fixed spacing remained. The earlier checks do not establish that duplication caused the result. [Study 3](../alignment/README.md) tests new fonts and actual movement of the amount on fresh receipts.

Two details matter for reproducing these scores. Blur settings are nominal values applied to the amount tile. Of the 20 numerical Tesseract outputs on covered fields, nine had three whole-number digits, seven had two and four had one. A numerical answer can therefore be a fragment. The [copy of the response lock](summary/LOCK.sha256) under the summary directory matches the original and gives the scorer its expected path.

## What can be verified today

The plan, raw file digests, [code](build) and aggregate tables are public. The inputs, key, seed and raw predictions remain private while humans can still take the blind forms. The research lead can rerun the locked scoring now. Independent public item-level reproduction must wait for release of the inputs. There are no human results in this report. Do not treat the release as independent human review.

A separate AI analysis recomputed the main outcomes from the original files and parsed all Tesseract strings. The hidden-key arrangement does not establish physical separation or external validation. All findings pertain to rendered, fictional documents. They give no evidence of what a physical receiver could capture.
