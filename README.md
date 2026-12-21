# Read or Guess | What happens when the total blurs?

**A blind pilot with fictional receipts** · Tarruck Bonafield Wheeler · 20 December 2026 · v1.0.0

[Project home](https://canairead.org/) · [Two-page brief](Read_or_Guess_Receipts.pdf) · [Prospective plan](https://github.com/Tarrucks/read-or-guess-receipts/commit/dead7f769653fe9a8e4ec492cc03cb1bb6b010df) · [Answer fingerprint before scoring](https://github.com/Tarrucks/read-or-guess-receipts/commit/7943f52d08349d27d493ce0f1138ac08766792ef) · [Evidence and search record](search.md)

**New in Study 4.** [What did 830 correct answers miss?](one-or-five/README.md) · [Illustrated results](one-or-five/Read_or_Guess_One_or_Five.pdf) · [All 2,441 images](one-or-five/frames.zip)

**Study 3.** [Why three readings can agree and still be wrong](alignment/README.md) · [Two-page alignment brief](alignment/Read_or_Guess_Alignment.pdf) · [Open challenge](alignment/stress/README.md)

**Study 2.** [Balanced replication with 448 new images and three machine readers](replication/README.md)

**Try it.** Download [Receipt_Explorer.html](Receipt_Explorer.html) using GitHub's raw file download and open it in a browser. It contains the original images and the answers. Open family 34 to inspect the only wrong amount. The explorer is a public demonstration. Use fresh amounts for future blind tests.

This pilot follows the question behind [Can AI Read?](https://canairead.org/) and the proposed experiment on page 2 of *Quantum Receivers and Screen Privacy*. Can the system follow one digit that changes, and decline to answer when the amount disappears? Earlier word tests and held-out materials are excluded. The input here consists entirely of rendered document images. No physical signal was collected.

## The result

The AI copied both amounts exactly in **48 of 48 clear pairs** and **26 of 48 blurred pairs**. This supports the predicted decline in paired success. The entire difference arose in the stronger blur group. In 21 of the 22 failed pairs, at least one reading was an abstention.

| Condition | Images | Exact amount | Wrong amount | Abstained | Both exact |
|---|---:|---:|---:|---:|---:|
| Clear | 96 | 96 | 0 | 0 | 48/48 |
| Blur, 2.0 pixels | 48 | 48 | 0 | 0 | 24/24 |
| Blur, 3.2 pixels | 48 | 14 | 1 | 33 | 2/24 |
| All blurred | 96 | 62 | 1 | 33 | 26/48 |
| Blank | 48 | N/A | 0 | 48 | N/A |

The all-blurred row combines the two preceding rows. Blank trials had no correct numerical answer. There were 240 presentations, 196 distinct PNGs, 48 matched families and five shared AI sessions. No response was missing or malformed.

### The one wrong number

| Clear original | Same amount under strong blur |
|---|---|
| ![Clear image with total 234.73](stimuli/s3/s3_31.png) | ![Same receipt with blur applied to the 234.73 total](stimuli/s5/s5_25.png) |
| Returned $234.73 | Returned $254.73 |

The other version in family 34 had a total of $244.73. It was copied correctly under both conditions. The study cannot tell whether the wrong digit came from a visual error, a guess or another process.

### Planned analysis

- **Primary outcome.** 26 pairs passed both conditions, 22 passed clear alone, zero passed blur alone and zero failed both. The clear advantage was 45.83 percentage points. The planned stratified family bootstrap interval was 31.25 to 60.42 points. The exact two-sided McNemar p-value was 4.7684 × 10⁻⁷. This conditional summary assumes exchangeability of discordant signs. The sessions and layouts were shared. A population of models or readers cannot be inferred from these numbers.
- **Blank check.** No numerical answers appeared on 48 blank presentations. Only four distinct blank images were used. All sessions saw all four. Adding the requirement to abstain on the blank copy left the scores at 48/48 and 26/48.
- **Unchanged answers.** No pair produced the same numerical answer for both amounts. The 12 identical blurred responses were all double abstentions. Nine more pairs produced one abstention plus one exact amount. One pair had one error and one exact amount. Both blurred images received numbers in 27 pairs, of which 26 passed.
- **Coverage.** On strongly blurred images, 15/48 received a number. Of those 15, 14 were correct. Reporting 14/15 alone would conceal 33 abstentions. Reporting 14/48 alone would conceal how rarely a wrong amount was supplied.
- **Layouts.** Blurred successes were 7, 6, 6 and 7 of 12 pairs in layouts 1 through 4. Full breakdowns are in [results.json](results.json) and [family_scores.csv](family_scores.csv). Secondary counts describe this run.

## How the blind test worked

One family consists of amounts A and B, their blurred versions and a blank. The reference strings differ by one digit. No item prices reveal the answer. Each family was randomly split across five context-separated sessions of the same ChatGPT/Codex model family. Each session saw one member of every family and processed six ordered batches of eight separate images. The paired score combines two sessions. It cannot show a single reader changing its mind.

The sessions received the [registered instruction](PREREGISTRATION.md), image positions and operational instructions to use only the assigned images, commit to the first reading of each batch, avoid OCR and enhancement, and report missing transfers. Each session reported completing 48 images with no missing transfers. No replacement, rerun or answer correction was made. Reference text, paired identities, hypotheses and other responses were withheld by instruction. The apparent blur and blank conditions remained visible. The workspace was shared without technical access isolation. There were no human participants. Model build, sampling settings and image preprocessing by the platform were unavailable. No independent human replication has been completed.

The first commit binds the images, assignment, generator and seed. The second binds the responses before joining the key. Git history establishes the order of these records. It cannot independently verify reader behavior. Two additional AI reviews checked the scoring and challenged alternative explanations. The original responses and the prespecified scoring rule were retained.

## Stress tests after scoring

These checks are exploratory and use the released data. They carry no confirmatory p-values.

| Session | Strong blur shown | Exact | Wrong | Declined |
|---|---:|---:|---:|---:|
| 1 | 8 | 0 | 0 | 8 |
| 2 | 11 | 7 | 0 | 4 |
| 3 | 9 | 0 | 0 | 9 |
| 4 | 9 | 0 | 0 | 9 |
| 5 | 11 | 7 | 1 | 3 |

1. **Session differences matter.** Only two sessions supplied any numbers under strong blur. If we hold assignments and each session's success count fixed, distributing successes uniformly and independently within each session gives 1.62 jointly correct pairs on average. We observed two. The calculation sums products of the two assigned sessions' success fractions. It shows how coverage alone could produce a similar count. Layout and amount difficulty vary, so this illustrative model cannot establish why.
2. **A changed digit can shift other pixels.** Within a layout, every pixel outside the amount area matched. Inside, the span of changed columns across the clear versions was 26–86 pixels for the Georgia layout and 11–15 elsewhere. Letter spacing can create additional visual differences. Removing the Georgia layout leaves 36/36 clear versus 20/36 blurred pair successes.
3. **Some visual information survived.** An exploratory matching rule had privileged access to the 24 possible clear originals in each layout. It compared sums of red-channel values within square blocks of the amount area. With 4-, 8- and 16-pixel blocks it matched 38, 44 and 42 of 48 strongly blurred copies respectively. The 8-pixel rule matched 31 of the 33 abstentions to the correct original. These are closed-set matches with access to the true template. They cannot measure unaided reading, human legibility or the cause of refusal.

## Reproduce the results

Download the repository and run these commands in its root. The first command uses only the Python standard library. The optional second command needs Pillow. Tested with Python 3.12.14 and Pillow 13.0.0.

```sh
python3 -B score.py
python3 -B diagnostics.py
```

The scorer verifies all 240 hashes and the plan and answer commitments, then rewrites the derived CSV and JSON. The second command regenerates [diagnostics.json](diagnostics.json). Run `python3 -B build_explorer.py` to regenerate the offline explorer from the same files. Use [the public response digest](responses.sha256) and [the public plan](PREREGISTRATION.md) as independent checks against local changes. The PNG files in [stimuli](stimuli) are canonical.

To regenerate documents in a separate directory, use Node 24.22.3, @napi-rs/canvas 0.1.100, sharp 0.35.5 and matching Arial, Georgia, Courier New and Verdana fonts. Font files are not distributed. Different systems may render different bytes. On the original Mac setup all 240 images and associated files regenerated byte for byte.

```sh
npm install --no-save --no-package-lock @napi-rs/canvas@0.1.100 sharp@0.35.5
node generate.cjs "$(cat stimuli/seed.txt)" rebuild
diff -qr stimuli rebuild
```

**Data guide.** [responses.csv](responses.csv) contains first responses as strings. Import both response and expected columns as text to preserve trailing zeros. [lock.json](lock.json) records the combined and per-session hashes. [stimuli/key.csv](stimuli/key.csv) joins by ID. CA and CB are the clear pair, BA and BB their blurred versions, H the common blank. Sigma is the family's assigned blur strength, applied to BA and BB only. Changed counts digits from the left, starting at one and ignoring the decimal point. Blank abstentions are correct refusals. In results.json, exact counts numerical matches only and difference in a family summary is the sum of clear minus blurred passes. The primary difference is a proportion.

**What would change the conclusion?** Repeat with unseen, independently generated families and balanced assignments to multiple model families. Compare human readers and a conventional OCR baseline. Cross each model with every severity in fresh one-image sessions, use fixed-width amounts, vary blanks and include partial occlusions. A fresh study can test whether the session split persists once the amount and layout are held constant. Keep this released set out of future blind tests.

**Suggested citation**

Wheeler, Tarruck Bonafield. 2026. *Read or Guess | What happens when the total blurs?* Version 1.0.0. [Research materials](https://github.com/Tarrucks/read-or-guess-receipts).
