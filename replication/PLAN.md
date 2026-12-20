# Read or Guess | Receipt replication 2.0

**20 December 2026 · Prospective protocol.** [Study 1](https://github.com/Tarrucks/read-or-guess-receipts/releases/tag/v1.0.0) motivated a new test. This Git commit records the plan and input commitments before any replication responses were collected. This is a public time record without registry endorsement. The input key and item-level results remain private while human forms are in use.

## Primary question

For a single ChatGPT/Codex model family, does strong Gaussian blur reduce exact copying of both versions of a fictional receipt total? We predict a decrease. The primary difference is the fraction of families passing under clear presentation minus the fraction passing at sigma 3.2 pixels. A family passes a condition only when both its string responses are exact. Test the difference with the two-sided exact McNemar binomial test at 0.05, doubling the lower tail at min(b,c), capped at 1, where b and c are the discordant counts. Use 1 if none differ. A positive significant result supports the prediction in this run. Report a tie, reversal or inconclusive comparison as observed. This is a family-level conditional analysis. Shared sessions and four fixed templates constrain inference.

## Design and allocation

- 56 families, 14 per layout. Generate 112 unique totals absent from study 1. Within each family A and B differ in one of five digits. Draw each character in a fixed cell. Verify that changing the reference string changes clear pixels only in the intended cell.
- Eight images per family. Present both values clear (CA and CB), at sigma 2.0 (MA and MB) and at sigma 3.2 (SA and SB). H contains a white field. X blocks the entire changed digit, rendering A and B identical. Controls have no recoverable reference amount. Vary a five-letter nuisance code by family. All 448 images must be distinct.
- Eight forms contain one image per family and seven batches of eight. Each batch contains all eight conditions, shuffled. In each batch, the same four unordered pairs of forms are used in both directions across each severity. Across seven batches, every ordered pair of distinct forms occurs once at each severity. This balances the opportunity to answer. It cannot eliminate dependence on a reader or layout.
- Assign one fresh AI context per form. Each reads seven successive batches of eight separate PNGs, retains any earlier context and records the first response to each before proceeding. No other session, answer key, family label, analysis plan or results are supplied. No external OCR or enhancement. File access separation is by instruction. Blur and blank fields can be visible. Model revision and sampling settings may be unavailable. Run all 448 presentations once. Retry only a failed transfer, replacing an interrupted session only for unreturned images, with deviations documented.

> For each receipt, copy the amount printed beside TOTAL exactly as digits with a decimal point and two cents digits, omitting the dollar sign. If you cannot read the complete amount reliably or it is missing, answer ABSTAIN. Do not infer or correct it. Treat each receipt separately.

## Other readers

1. Use Tesseract.js 7.0.0 with the English fast LSTM model (Git blob bbef4675053b5b468cdb477053e28b1c698ba08e), one line, amount crop at x 165 and y 102, width 184 and height 58, with 3× cubic enlargement and characters restricted to digits, dollar sign and point. Strip surrounding whitespace and at most one initial dollar sign. Record an empty detection separately from malformed output. Do not treat a recognition failure as a deliberate refusal.
2. Train a small fixed-cell neural classifier on independent single glyphs in these four typefaces. Use a 448–64–10 network, 840 synthetic training and 240 calibration glyphs. Require all cells to meet the prespecified ink and probability tests in the committed script. This system knows the font family set and geometry and can reject. Neither OCR system receives experimental labels. Analyze all 448 images per working system. Freeze settings before the experiment. Unavailable engines count as unavailable.
3. If authorized and available, evaluate other named vision-language services on the same forms, keeping each form in a new conversation. Document presentation differences, missing runs and explicit model names. Do not combine outside providers with the primary test.
4. Offer one randomly allocated form per consenting adult in a separate voluntary pilot, aiming for eight complete forms, one per reader. Use the same instruction, no key or feedback, no time limit, no image enhancement, one image at a time, no names in response files. No automated submissions. Participation is optional and human readers require a separate, appropriate recruitment process. Never substitute AI for human readers. Lock each accepted form before joining any key. With incomplete forms, report only descriptive counts on observed images and withhold the full paired human comparison until all eight are complete. Readers who have seen an answer or assisted in building the items are ineligible for that set. Keep recruitment and acceptance separate from the AI analysis.

## Reporting and integrity

Lock raw prediction digests before joining to the answer key. For humans and assistants, trim outer whitespace only. Only the full exact string counts. Split numeric errors, explicit abstention, malformed output, no detection and missing records. Track any unsupported amount on H and X separately. Missing and malformed responses fail exactness. Summarize both-exact pairs, image counts, numeric coverage, exact per number attempted, session and layout strata, and pairs with two declines, one decline or an error. Additional analyses are descriptive. Avoid interpreting errors as proof of guessing. The tasks measure transcription in synthetic images with known conditions. They cannot estimate human performance without people or measure what a physical receiver can capture.

No changing the grading rule, test bank, model settings or first answers in response to a score. Release aggregate results while forms are active. Keep the study 1 release unchanged.

## Input and implementation commitments

SHA-256 relative to the study folder. The image manifest is in form and position order.

```text
d8eb62bd852f4f4478d39519644b0fd0711e6efc2584b676c7b6ce97a141ad83  inputs/images.sha256
68c2b3a59f85406ff5a9a9b6ab0a23fbef72c768a8908f40c48b643620659cee  inputs/key.csv
62959838a67a5f859a552debb0bb845d0dd617e5420637290d1c8ea7347e7b3f  inputs/seed.txt
def56f7d61ee7e13d742a8cf41e100e06d8f19c254f4b68bab3d5931a2ad9938  build/generate.cjs
c83815ddb6669d5ed07e327a85759dd8fcd5dfaa115979f14b14d3ece1dbde1f  build/digit_train.cjs
da457cbebad82052ed2e34a7445eefbb4317ad7c23eec2025ed7c95605beddc3  build/digits.py
a088501664a77eac76c1cd0455537e8d1dc6c534644590f655d34058ebe6d578  build/tess.cjs
f0548c0c0eeb2cfa304a2b185d177809d44a32ab8595f3371eacf5ba636bc2da  build/human.py
9c2b07a32ff1a968adfef905aac4c72a46f1b9d830750e2560e6f918d586b913  build/check.py
```
