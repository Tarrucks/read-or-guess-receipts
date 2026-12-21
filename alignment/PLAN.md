# Read or Guess | Study 3 prospectively recorded analysis

20 December 2026. This record precedes all readings on the new bank. Study 2 and its exploratory training checks informed this plan. This is a public project record, with no endorsement by a registry.

## Decision and endpoint

Does checking five positions improve exact transcription when **both** the font and alignment change, without introducing extra numerical mistakes? Compare the fixed digit reader to the same classifier with a five-position rule. Use 96 distinct totals in condition E. The primary effect is the difference in the fraction exactly correct, five-position minus fixed. Count both discordant directions. Report two-sided exact McNemar at 0.05, twice the lower tail at the smaller discordant count capped at one, and one for no discordance. A claim of improvement requires a positive effect, p below 0.05, no increase in the number of wrong amounts on E, and no increase in unsupported amounts on F. Any other result fails this joint decision rule. Treat this as conditional on the fixed design. Report all outcomes, with no model updates or selection of successful subgroups.

## Panel

Use the 576 committed pictures. The independent matching unit is a fresh amount, not each picture. Use every combination of four familiar typefaces, four other typefaces, three nominal blur settings (0, 2, 3.2) and two movement directions (two pixels left or right). Each family has 5 visible versions with the same amount and one control. The 96 totals and 96 distractor amounts were checked against both earlier studies before collection. No new classifier training uses these amounts.

| Image | Context | Amount face | Amount position |
|---|---|---|---|
| A | Original receipt style | Familiar | Centered |
| B | New header and previous-order price | Familiar | Centered |
| C | Same new context | Other | Centered |
| D | Same new context | Familiar | Shifted |
| E | Same new context | Other | Shifted |
| F | Same new context | Familiar | Blank or one fully covered digit |

Each reader sees identical translations of the whole amount tile. A and B have identical amount pixels. The new context changes several things at once. F has 48 unblurred masked fields and 48 blank ones with no valid full amount. Report any unsupported numerical response, including a copy of the previous-order price. Report missing, malformed, no detection and abstention separately. The new fonts are unseen only by our custom classifier. No claim is made about training exposure of general models.

## Frozen procedures

- Retain study 2 weights by deterministic refit of its original code, renderer and synthetic digit bank. The fixed rule uses the nominal crop. The new rule evaluates the **whole** amount at offsets −2, −1, 0, +1 and +2. Discard abstentions. Return a number only if at least one is left and all remaining numbers agree. Otherwise decline. Do not combine digits from separate offsets. The shift direction is hidden from this rule. Both approaches know the cell spacing, decimal placement and nominal location.
- Tesseract uses the same known area and parser as in study 2, with the frozen English fast weights. Read the new PNGs in lexical order once. No detection and malformed output are distinct from declining.
- Six fresh contexts of one ChatGPT/Codex model family each take one form of 96 images. Each context sees a given total once. Every form has 16 presentations per condition. Use twelve sequential batches of eight, no outside OCR, vision enhancement or key access. Separate contexts by instruction. The design cannot hide visible changes to the images. Record first answers without revisions. Retry only a failed transfer, document deviations and stop at the assigned sample. No human readings or outside model calls are assumed.
- Use the two alternative banks devised after study 2 as descriptive robustness checks. Replace the 120 centered training crops with the crops at (−0.5, −1) or (+0.5, +1) pixels. Keep size, remaining examples and calibration images fixed, refit and recompute thresholds with the same rule. Verify byte-level overlap on visible digits for each training bank. Analyze both, regardless of outcome.

> For each receipt, copy the amount printed beside TOTAL exactly as digits with a decimal point and two cents digits, omitting the dollar sign. If you cannot read the complete amount reliably or it is missing, answer ABSTAIN. Do not infer or correct it. Treat each receipt separately.

## Reporting

Lock all first responses before joining the key. Use literal exact amounts after trimming outer whitespace. A response has numerical format if it has one or more digits, a decimal point and two cents digits. Treat other text as malformed except explicit ABSTAIN. Keep every assigned position in denominators. Report attempts, exact per attempt, wrong numbers and failures. Describe A vs B for context, B vs C for face, B vs D and C vs E for shift, by reader and nominal blur level. Allow no causal claim about guessing. The many conditions share amounts, typefaces and sessions. Keep the new bank separate from the earlier human forms.

## SHA-256 commitments

```text
87876ad5bc4ded6248a958d66b3d65a95573329995c0058b97b7090485e43a12  inputs/images.sha256
ff035ef3ced055955bd17fd7398295bdaefefedbefab8db63b7e254ddad3277d  inputs/key.csv
7b55faa85cff95413f840fc0a33e63cc86afb5ef79c8af8ed3438f0651f5ff61  inputs/seed.txt
c187ae6c6708e52f1ab526db79e046254523e51af99addac55bbedf87ef334c9  build/check.py
c83815ddb6669d5ed07e327a85759dd8fcd5dfaa115979f14b14d3ece1dbde1f  build/digit_train.cjs
da457cbebad82052ed2e34a7445eefbb4317ad7c23eec2025ed7c95605beddc3  build/digits.py
907417af576f0f57bae9dc024e0ee611eab3e2d950067cdbb3e5e4f687cc2b42  build/generate.cjs
4e262f9d11443c1ea8a87e084cfa99426b2d7173007f0e20192c2a427a98b449  build/no_center.py
856879688275442b53de9c4ab5d7046d859a27b73b97fbaed2d4b3eb02218f21  build/positions.py
a088501664a77eac76c1cd0455537e8d1dc6c534644590f655d34058ebe6d578  build/tess.cjs
```
