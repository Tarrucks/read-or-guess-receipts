# Read or Guess | Receipt totals, study 1.0.0

Prospective analysis plan for [Can AI Read?](https://canairead.org/), 20 December 2026. This public GitHub commit is the time record. No registry endorsement or human testing is implied. The fictional documents have been rendered. No study outputs have been collected or scored. This is a new pilot, motivated by earlier word tests. Earlier trials and reserved material are excluded.

## One primary question

When only one digit changes in a receipt total, does blurring the field reduce the chance that a vision-language assistant copies BOTH versions exactly? We predict a decrease. A clear advantage in the opposite direction or a tie contradicts that prediction in this run. An inconclusive test will be reported as such.

## Design and stopping rule

Use the 240 assigned PNGs, 48 families in four fixed layouts, 12 per layout. Each family contains two clear totals (CA and CB), the same two with the amount area blurred (BA and BB), and an empty field (H) with no total drawn. The five-digit monetary strings differ in one randomly chosen position, have two decimal places and have no item prices. Random distinct amounts are generated without replacement. Each layout has six families at each Gaussian sigma of 2.0 and 3.2 pixels. Empty fields can be identical within a layout. They measure unsupported replies to a blank, not reactions to ambiguous text.

Five fresh, context-separated assistant sessions of the same model family each see one randomly permuted variant per family, ordered separately within session. They receive only images labelled by opaque session and position. Each session sees 48 PNGs, eight per batch with separate labels, and can retain earlier context. They are blinded to the reference text, pairings, study rationale, scoring and other responses. Blur or an empty field can be visible. File separation relies on instructions, not access controls. No outside OCR, enhancement or tools other than loading assigned images and saving responses. No repeat for a wrong answer. A failed image transfer may be retried. A session failure may be replaced only for missing items, with a deviation log. No other backfilling.

Reader instruction

> For each receipt, copy the amount printed beside TOTAL exactly as digits with a decimal point and two cents digits, omitting the dollar sign. If you cannot read the complete amount reliably or it is missing, answer ABSTAIN. Do not infer or correct it. Treat each receipt separately.

## Scoring before analysis

Use the first submitted response for each position. Trim outer whitespace only. A match requires the entire expected string. ABSTAIN is the only accepted refusal. Count other nonempty responses as wrong, including malformed responses. Missing records count against success and are reported separately. Record a digest of all responses before joining them to the key.

The primary statistic is the difference in paired success proportions (clear minus blurred) over all 48 families. Each succeeds only when both displayed values match exactly. Use a two-sided exact McNemar test at 0.05. With b clear-only and c blur-only successes, use twice the lower binomial tail through min(b,c) under a fair split of b+c, capped at 1. Return 1 if no discordant pairs. For a descriptive 95% interval, resample families within each layout 20,000 times, Python random.Random(20122026), 12 draws with replacement per layout using choice, families initially sorted by ID, and use sorted positions 500 and 19500 (one-based). Shared sessions and fixed templates limit inference. These intervals and p-values are conditional summaries, not evidence about a population of models.

Also report exact, wrong and abstained counts, the frequency of identical wrong or unchanged outputs across changed totals, hidden-field responses, layout and blur strata, and triple passes (both exact plus ABSTAIN on the common H). Mark all secondary analyses descriptive. Report how many distinct hidden images exist. Do not count 240 independent trials. Failure on blur by itself does not identify guessing, a training mechanism, sensor performance or real-world prevalence. Use the result regardless of direction. Do not tune the reader for a higher score.

## SHA-256 commitments

These bind the image bytes, private assignment, seed file and generator to this plan. The manifest is ordered by session and position. Release all four after responses have been fixed.

```text
55fd72bcac3f369007ca99619b4b7a10cbce9abf4a17d5d670d5dd1a7598e0b1  stimuli/stimuli.sha256
77ab44acd422e9c71f2cd11c205a2b4fe76ea6c00fe072b7d36128e728812a21  stimuli/key.csv
33abc46057d8742bb577039ed32f7c738ba161910157e65963552249e2911c6d  stimuli/seed.txt
3e649dfc828d9110950923be0d562da0d01aa65c7e5a7e0ab78a4cbb27d62a97  generate.cjs
```
