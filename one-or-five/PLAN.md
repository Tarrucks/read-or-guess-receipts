# Can the same reader tell 1 from 5?

Read or Guess · Paired font challenge · 20 December 2026 · Tarruck Bonafield Wheeler

This plan follows the open [alignment challenge](../alignment/stress/README.md). A retrospective diagnostic at the known correct location found 17 Gill Sans errors, all substituting 1 for 5, and one other error on the 1,728 visible strips. The 21 individual Gill Sans substitutions reused five distinct digit crops. We selected Gill Sans for this reason. The new amounts and sizes are fixed here before either new reader runs. Input and reader code digests follow. The new data are public synthetic tests for machines only.

## Decision fixed in advance

The primary event is a specific collision. On matched amounts that differ at one digit, the custom network at the known center must return the exact 1-version on **both** strips. A refusal, another error or the same different number is not a primary event. The denominator includes all 300 pairs per font and renderer. Count the exact same event on Avenir, a comparison face outside the training bank. For each engine, count the numbers of pairs that collide only for Gill Sans, only for Avenir, for both, or for neither.

A result will be called repeated across rendering paths only if Gill Sans has a strictly higher collision count than Avenir **in each engine** and exhibits the event in at least two distinct size-by-blur cells per engine. If this fails, say so. State even a single counterexample separately. No sampling inference over fonts, significance test, claim about real receipts or assurance that a classifier is safe. Repeated amounts and reused glyphs make these matched tests of a fixed panel, not thousands of independent observations.

## Fixed panel and readers

- 300 new pairs, each in Gill Sans and Avenir, each rendered by Canvas and Pillow/FreeType. Each family changes one digit at the same position. Background digits exclude both 1 and 5. All 600 visible totals are unique across pairs and excluded the prior 2,488 reference and distractor prices. The committed list fixes the random draw. Each of five positions, two sizes (23 or 25 pixels) and three nominal blur settings (0, 1.4 or 2.6) has ten pairs. The earlier panel used 22 and 24 pixels. All prices have fixed spacing and are centered. The 2,400 visible strips share 40 separate unblurred single-cell masked controls and one blank field. The blank is one case.
- The 192 × 58 intensity fields share the same blur software. Font matching and rasterization can differ by platform. We compare two rendering paths on the same system. This does not constitute replication on another device or by a human. Record the number of distinct target-cell pixel arrays. Retain any repeated patches.
- Use the unchanged custom classifier from the alignment test. Its five 16 × 28 cells and decimal location are known. Accept only when every cell passes its existing gate. As a diagnostic, count when both center target cells pass as 1 even if the whole amount is declined. Also report a two-position rule across −2 through +2 that requires at least two complete readings and no conflicting numbers.
- Tesseract.js 7.0.0 sees the whole amount strip enlarged threefold with cubic interpolation. Use English fast weights and single-line recognition. Trim outer whitespace, remove at most one initial dollar sign and require digits, a decimal point and two cents digits. Classify empty and malformed separately. The joint rule requires that the centered network and Tesseract return exactly the same valid number. Otherwise withhold. Systems share pixels and may share mistakes.
- Run the committed image order once. Keep the original predictions and hash both outputs before joining the key. Rechecks must be kept separate. Analyze all conditions independent of the outcome. Report exact, wrong, refused or withheld, empty, malformed, attempts, correct per answer and correct per input. Count unsupported numbers on masks and blank separately. For pairs, report both exact, same number, the primary collision, both numbers different, and incomplete. Inspect position, blur and size. Alternative rules and conditional analyses are descriptive. Do not train or tune on this panel.

## Committed SHA-256 values

```text
da457cbebad82052ed2e34a7445eefbb4317ad7c23eec2025ed7c95605beddc3  build/digits.py
c83815ddb6669d5ed07e327a85759dd8fcd5dfaa115979f14b14d3ece1dbde1f  build/digit_train.cjs
31c415e79a399fba0daa0d3b3ae20d4f696195137678f5381f51b0008c0e84f8  render.py
0610f7fc65f5253e5f38c59dd562a5addd612c7c84dd8f1afadb59cf0218813b  render.cjs
9834b3d1a66ff72d90116612d0b90db15f8038912c48512a926536a51f6f39d0  reader.py
5409def8743cb210562ca91fbe3c81d1a1b59030f57631b04c7ccbd5545f5841  tesseract.cjs
24930d3555abdfc6e30ba537b6dd763fb4a4aed527035b02e3da60425c58ae55  pairs.csv
41999c7c15f56eca362f7c003cff923b434ea8f049dd830e66f840f182506ac8  labels.csv
317be31306d10f18176f5c5f50f33077955b9feb7e9c44d8fe47aac1aac3f718  frames.bin
```
