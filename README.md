# Read or Guess

**When can a machine read a price, and when should someone check the image?**

In one test, two readers agreed on 830 prices. Every one was correct. They also left 1,570 prices unanswered, including all 600 examples in one group. The [images and scores](one-or-five/README.md) show how a perfect score on accepted answers can hide a systematic gap.

Tarruck Bonafield Wheeler · Independent research · 21 December 2026

[Research sources](#research-sources) · [Study 1](#study-1) · [Study 2](replication/README.md) · [Study 3](alignment/README.md) · [Study 4](one-or-five/README.md) · [Study 5](emanations/README.md)

## Four studies with fictional receipts

| Study | What changed | What the readers got right | Evidence |
|---|---|---|---|
| [1. Blur](#study-1) | We blurred the total at two strengths. | The assistant read both amounts in 48/48 clear pairs, 24/24 moderately blurred pairs and 2/24 strongly blurred pairs. | [Brief](Read_or_Guess_Receipts.pdf) · [Results](results.json) |
| [2. Replication](replication/README.md) | We balanced the conditions across 448 new images and compared three readers. | The assistant read both totals in 56/56 clear pairs and 27/56 strongly blurred pairs. All 29 failed pairs included a refusal. | [Brief](replication/Read_or_Guess_Replication.pdf) · [Results](replication/summary/results.json) |
| [3. Alignment](alignment/README.md) | We shifted prices by two pixels and changed the font. | The fixed reader got 0/96 shifted prices right in unfamiliar fonts. Checking five positions gave 60 correct prices, one error and 35 refusals. | [Brief](alignment/Read_or_Guess_Alignment.pdf) · [Results](alignment/results/summary.json) · [Challenge](alignment/stress/README.md) |
| [4. Agreement](one-or-five/README.md) | We changed a 1 to a 5 and compared two fonts. | Agreement gave 830 correct prices in 2,400 images. It accepted 0/600 Gill Sans prices with a 5 in the tested position. Tesseract alone read 474 of those correctly. | [Brief](one-or-five/Read_or_Guess_One_or_Five.pdf) · [Scores](one-or-five/scored.csv) · [Images](one-or-five/frames.zip) |

**How to read the numbers.** The first two rows score pairs. Both prices must be correct. The last two rows report individual images. Study 4 renders the same 300 pairs with two fonts and two tools. All four studies used machine readers and fictional images. Human performance, real receipts and physical signal collection are outside their scope.

**How many images would need review?** In Study 4, Tesseract alone gave 155 wrong prices and returned no usable amount on 351 images. Requiring agreement eliminated those 155 wrong answers in this test. If a person checked every unanswered image, the workload would rise from 351 to 1,570 checks, an increase of 1,219. For consequential numbers, check the original image and track errors and refusals by group.

## A fifth study with a recorded signal

[Study 5](emanations/README.md) leaves fictional receipts. It uses a public dataset of electromagnetic emissions recorded from an HDMI cable by the [deep-tempest](https://arxiv.org/abs/2407.09717) authors, and their released network that restores a screen picture from each recording. We collected no signal ourselves. On the main panel of 44 screens, Tesseract at confidence gate 60 read 42,605 of 75,583 word readings exactly, read 12,727 wrongly and gave no answer for 20,251. At gate 90 there were still 5,272 wrong readings, on 42 of the 44 screens. Almost all exact readings (99%) came from pages of conference papers. Desktop and web screens were mostly unreadable. The reference is the same reader on the original screenshot, and the study covers one network, one reader and one dataset. [Plan](emanations/PLAN.md) · [Results](emanations/summary.json) · [Limits](emanations/README.md#limits)

## Study 1

### What happens when the total blurs?

**A blind pilot with fictional receipts** · Tarruck Bonafield Wheeler · 20 December 2026 · v1.0.0

[Project home](https://canairead.org/) · [Two-page brief](Read_or_Guess_Receipts.pdf) · [Prospective plan](https://github.com/Tarrucks/read-or-guess-receipts/commit/dead7f769653fe9a8e4ec492cc03cb1bb6b010df) · [Answer fingerprint before scoring](https://github.com/Tarrucks/read-or-guess-receipts/commit/7943f52d08349d27d493ce0f1138ac08766792ef) · [Evidence and search record](search.md)

**Try it.** Download [Receipt_Explorer.html](Receipt_Explorer.html) using GitHub's raw file download and open it in a browser. It contains the original images and the answers. Open family 34 to inspect the only wrong amount. The explorer is a public demonstration. Use fresh amounts for future blind tests.

This pilot follows the question behind [Can AI Read?](https://canairead.org/) and the proposed experiment on page 2 of *Quantum Receivers and Screen Privacy*. Can the system follow one digit that changes, and decline to answer when the amount disappears? Earlier word tests and held-out materials are excluded. The input here consists entirely of rendered document images. No physical signal was collected.

### The result

The AI copied both amounts exactly in **48 of 48 clear pairs** and **26 of 48 blurred pairs**. This supports the predicted decline in paired success. The entire difference arose in the stronger blur group. In 21 of the 22 failed pairs, at least one reading was an abstention.

| Condition | Images | Exact amount | Wrong amount | Abstained | Both exact |
|---|---:|---:|---:|---:|---:|
| Clear | 96 | 96 | 0 | 0 | 48/48 |
| Blur, 2.0 pixels | 48 | 48 | 0 | 0 | 24/24 |
| Blur, 3.2 pixels | 48 | 14 | 1 | 33 | 2/24 |
| All blurred | 96 | 62 | 1 | 33 | 26/48 |
| Blank | 48 | N/A | 0 | 48 | N/A |

The all-blurred row combines the two preceding rows. Blank trials had no correct numerical answer. There were 240 presentations, 196 distinct PNGs, 48 matched families and five shared AI sessions. No response was missing or malformed.

#### The one wrong number

| Clear original | Same amount under strong blur |
|---|---|
| ![Clear image with total 234.73](stimuli/s3/s3_31.png) | ![Same receipt with blur applied to the 234.73 total](stimuli/s5/s5_25.png) |
| Returned $234.73 | Returned $254.73 |

The other version in family 34 had a total of $244.73. It was copied correctly under both conditions. The study cannot tell whether the wrong digit came from a visual error, a guess or another process.

#### Planned analysis

- **Primary outcome.** 26 pairs passed both conditions, 22 passed clear alone, zero passed blur alone and zero failed both. The clear advantage was 45.83 percentage points. The planned stratified family bootstrap interval was 31.25 to 60.42 points. The exact two-sided McNemar p-value was 4.7684 × 10⁻⁷. This conditional summary assumes exchangeability of discordant signs. The sessions and layouts were shared. A population of models or readers cannot be inferred from these numbers.
- **Blank check.** No numerical answers appeared on 48 blank presentations. Only four distinct blank images were used. All sessions saw all four. Adding the requirement to abstain on the blank copy left the scores at 48/48 and 26/48.
- **Unchanged answers.** No pair produced the same numerical answer for both amounts. The 12 identical blurred responses were all double abstentions. Nine more pairs produced one abstention plus one exact amount. One pair had one error and one exact amount. Both blurred images received numbers in 27 pairs, of which 26 passed.
- **Coverage.** On strongly blurred images, 15/48 received a number. Of those 15, 14 were correct. Reporting 14/15 alone would conceal 33 abstentions. Reporting 14/48 alone would conceal how rarely a wrong amount was supplied.
- **Layouts.** Blurred successes were 7, 6, 6 and 7 of 12 pairs in layouts 1 through 4. Full breakdowns are in [results.json](results.json) and [family_scores.csv](family_scores.csv). Secondary counts describe this run.

### How the blind test worked

One family consists of amounts A and B, their blurred versions and a blank. The reference strings differ by one digit. No item prices reveal the answer. Each family was randomly split across five context-separated sessions of the same ChatGPT/Codex model family. Each session saw one member of every family and processed six ordered batches of eight separate images. The paired score combines two sessions. It cannot show a single reader changing its mind.

The sessions received the [registered instruction](PREREGISTRATION.md), image positions and operational instructions to use only the assigned images, commit to the first reading of each batch, avoid OCR and enhancement, and report missing transfers. Each session reported completing 48 images with no missing transfers. No replacement, rerun or answer correction was made. Reference text, paired identities, hypotheses and other responses were withheld by instruction. The apparent blur and blank conditions remained visible. The workspace was shared without technical access isolation. There were no human participants. Model build, sampling settings and image preprocessing by the platform were unavailable. No independent human replication has been completed.

The first commit binds the images, assignment, generator and seed. The second binds the responses before joining the key. Git history establishes the order of these records. It cannot independently verify reader behavior. Two additional AI reviews checked the scoring and challenged alternative explanations. The original responses and the prespecified scoring rule were retained.

### Stress tests after scoring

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

### Reproduce the results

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

## Research sources

**Where does the image come from?** [DisplayPort research](https://api.repository.cam.ac.uk/server/api/core/bitstreams/31651142-f7dc-4e32-ad2d-b8d25cc3b582/content) reports readable text under specific test conditions using conventional equipment. The quantum receiver demonstrations used deliberately transmitted [video](https://www.nist.gov/news-events/news/2022/08/watch-nists-atomic-television-live-and-color) and [still images](https://www.mdpi.com/2079-9292/14/5/1041). These sources do not establish that a quantum receiver can read a display from unintended emissions. Read or Guess starts with an image already available.

**How reliable is a reading?** Work on [transcription errors](https://aclanthology.org/2026.findings-emnlp.1368.pdf) and [uneven results when a model can decline](https://arxiv.org/abs/2010.14134) motivates reporting correct, wrong and unanswered cases together. For security reviews, [NIST control PE-19](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) and the [assessment procedures](https://csrc.nist.gov/pubs/sp/800/53/a/r5/final) describe how to evaluate safeguards in context.

### Selected reading by topic

Open a group to browse 60 references. IDs match the *Quantum Receivers and Screen Privacy* source guide. Gaps reflect selection. Studies 1 through 4 correspond to IDs 136 through 139. Access varies by publisher. Records include related papers, preprints, guidance and program descriptions, so the number of entries is not a count of independent experiments.

The [original search record](search.md) preserves the pilot screening decisions. The updated links for R6 and R7 are [Cheng et al. (132)](https://aclanthology.org/2026.emnlp-main.226/) and [Vatsi et al. (133)](https://www.alphaxiv.org/abs/2609.13815). This reading list extends the background research without changing the plans, scores or released data.

<details>
<summary>Document reading and unanswered cases (11)</summary>

| ID | Source | Year | Opens |
|---|---|---|---|
| 123 | [Do VLMs Read or Rewrite? On Transcription Faithfulness in Vision-Language Models](https://aclanthology.org/2026.findings-emnlp.1368.pdf) | 2026 | Full text |
| 124 | [Perceptual Hallucination in Vision–Language Models: Definition, Analysis and Verification](https://aclanthology.org/2026.findings-acl.1237.pdf) | 2026 | Full text |
| 125 | [Explicit State Gating and Implicit Refusal for Unreadable Scene Text](https://aclanthology.org/2026.uncertainlp-main.16.pdf) | 2026 | Full text |
| 130 | [ICDAR2019 Competition on Scanned Receipt OCR and Information Extraction](https://arxiv.org/abs/2103.10213) | 2021 | Abstract |
| 131 | [Seeing is Believing? Mitigating OCR Hallucinations in Multimodal Large Language Models](https://arxiv.org/abs/2506.20168) | 2025 | Abstract |
| 132 | [How Robust is OCR-Reasoning? Evaluating OCR-Reasoning Robustness of Vision-Language Models under Visual Perturbations](https://aclanthology.org/2026.emnlp-main.226/) | 2026 | Abstract |
| 133 | [Beyond OCR Accuracy: Text-Centric VQA Under Image Degradation with Modular and End-to-End](https://www.alphaxiv.org/abs/2609.13815) | 2026 | Abstract |
| 128 | [Artificial Intelligence Risk Management Framework (AI RMF 1.0)](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) | 2023 | Full text |
| 129 | [Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | 2024 | Full text |
| 134 | [Selective Classification Can Magnify Disparities Across Groups](https://arxiv.org/abs/2010.14134) | 2021 | Abstract |
| 135 | [Fair Selective Classification Via Sufficiency](https://proceedings.mlr.press/v139/lee21b.html) | 2021 | Abstract |

</details>

<details>
<summary>Safeguards, assessment and public guidance (13)</summary>

| ID | Source | Year | Opens |
|---|---|---|---|
| 031 | [Assessing the Security of TEMPEST Fonts against Electromagnetic Eavesdropping by Using Different Specialized Receivers](https://www.mdpi.com/2076-3417/10/8/2828) | 2020 | Full text |
| 038 | [Security Limits for Compromising Emanations](https://www.cl.cam.ac.uk/~mgk25/ches2005-limits.pdf) | 2005 | Full text |
| 060 | [TEMPEST font counteracting a noninvasive acquisition of text data](https://journals.tubitak.gov.tr/elektrik/vol26/iss1/48/) | 2018 | Abstract |
| 105 | [Software-Based Anti-TEMPEST Techniques for TMDS-Based Display Interfaces](https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART003360425) | 2026 | Abstract |
| 106 | [Counter-Screen – A No-Hardware Method to Prevent Eavesdropping of Video Using TMDS](https://ris.utwente.nl/ws/portalfiles/portal/479683799/Counter-Screen_A_No-Hardware_Method_to_Prevent_Eavesdropping_of_Video_Using_TMDS.pdf) | 2024 | Full text |
| 107 | [Design of Robust Security Fonts and Color Composition against Unintended Electromagnetic Emanations from Display Systems](https://www.jkiees.org/archive/view_article?pid=jkiees-35-5-371) | 2024 | Full text |
| 109 | [Canadian Industrial TEMPEST Program (CITP)](https://www.cyber.gc.ca/en/tools-services/canadian-industrial-tempest-program-citp) | 2022 | Program |
| 114 | [Security and Privacy Controls for Information Systems and Organizations](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) | 2020 | Full text |
| 115 | [Instruction interministérielle n° 300. La protection contre les signaux compromettants](https://cyber.gouv.fr/reglementation/cybersecurite-systemes-dinformation/protection-du-secret/instruction-interministerielle-n300/) | 2014 | Overview |
| 126 | [Assessing Security and Privacy Controls in Information Systems and Organizations](https://csrc.nist.gov/pubs/sp/800/53/a/r5/final) | 2022 | Record |
| 127 | [Guide for Conducting Risk Assessments](https://csrc.nist.gov/pubs/sp/800/30/r1/final) | 2012 | Record |
| 020 | [Rydberg-atom electrical-field sensors – a case study of dual use of quantum sensors](https://link.springer.com/article/10.1140/epjqt/s40507-026-00489-9) | 2026 | Full text |
| 108 | [Challenge: Development of advanced electromagnetic sensors](https://www.plexal.com/our-work/challenge-development-of-advanced-electromagnetic-sensors/) | 2025 | Brief |

</details>

<details>
<summary>Display emissions and image quality (20)</summary>

| ID | Source | Year | Opens |
|---|---|---|---|
| 010 | [Deep-TEMPEST: Using Deep Learning to Eavesdrop on HDMI from its Unintended Electromagnetic Emanations](https://arxiv.org/abs/2407.09717) | 2024 | Preprint abstract |
| 012 | [Eavesdropping risks of the DisplayPort video interface](https://api.repository.cam.ac.uk/server/api/core/bitstreams/31651142-f7dc-4e32-ad2d-b8d25cc3b582/content) | 2023 | Full text |
| 017 | [Electromagnetic Eavesdropping on DisplayPort](https://dblp.org/rec/journals/tdsc/ErdeljanK26.html) | 2026 | Record |
| 037 | [Electromagnetic Eavesdropping Risks of Flat-Panel Displays](https://www.cl.cam.ac.uk/~mgk25/pet2004-fpd.pdf) | 2005 | Full text |
| 045 | [Compromising emanations: eavesdropping risks of computer displays](https://www.cl.cam.ac.uk/techreports/UCAM-CL-TR-577.pdf) | 2003 | Full text |
| 047 | [Compromising Emanations of LCD TV Sets](https://www.cl.cam.ac.uk/~mgk25/temc2013-tv.pdf) | 2013 | Full text |
| 051 | [Screen Gleaning: A Screen Reading TEMPEST Attack on Mobile Devices Exploiting an Electromagnetic Side Channel](https://www.ndss-symposium.org/ndss-paper/screen-gleaning-a-screen-reading-tempest-attack-on-mobile-devices-exploiting-an-electromagnetic-side-channel/) | 2021 | Abstract |
| 052 | [A Quantitative Approach to Eavesdrop Video Display Systems Exploiting Multiple Electromagnetic Leakage Channels](https://lirias.kuleuven.be/3078956) | 2020 | Record |
| 065 | [Electromagnetic leakage characteristics of the digital video cable](https://journal.xidian.edu.cn/xdxb/CN/abstract/abstract12626.shtml) | 2017 | Abstract |
| 083 | [Complete Coherent Demodulation and Recovery of Spread Spectrum Clocking-Based Electromagnetic Information Leakage: Theory and Demonstration](https://www.researchgate.net/publication/390017633_Complete_Coherent_Demodulation_and_Recovery_of_Spread_Spectrum_Clocking-based_Electromagnetic_Information_Leakage_Theory_and_Demonstration) | 2025 | Abstract |
| 062 | [Pseudo-Coloring as an Effective Tool to Improve the Readability of Images Obtained in an Electromagnetic Infiltration Process](https://www.mdpi.com/2076-3417/13/17/9496) | 2023 | Full text |
| 087 | [Electromagnetic Side-Channel Display Reconstruction Using Attention-Enhanced DRUNet](https://www.researchgate.net/publication/400197761_Electromagnetic_Side-Channel_Display_Reconstruction_Using_Attention-Enhanced_DRUNet) | 2026 | Abstract |
| 088 | [Content-Dependent Multi-Domain Modeling of Compromising Electromagnetic Emanations in HDMI Video Interfaces](https://www.mdpi.com/2079-9292/15/19/4525) | 2026 | Full text |
| 111 | [Comparative Approach to De-Noising TEMPEST Video Frames](https://www.mdpi.com/1424-8220/24/19/6292) | 2024 | Full text |
| 023 | [An information entropy enhanced CNN-LSTM analysis framework for electromagnetic leakage detection of display device](https://www.researchgate.net/publication/409460256_An_information_entropy_enhanced_CNN-LSTM_analysis_framework_for_electromagnetic_leakage_detection_of_display_device) | 2026 | Full text |
| 033 | [Modeling of Leaked Digital Video Signal and Information Recovery Rate as a Function of SNR](https://www.researchgate.net/publication/273177064_Modeling_of_Leaked_Digital_Video_Signal_and_Information_Recovery_Rate_as_a_Function_of_SNR) | 2015 | Abstract |
| 089 | [A Computational Harmonic Detection Algorithm to Detect Data Leakage Through EM Emanation](https://arxiv.org/abs/2410.16316) | 2025 | Preprint abstract |
| 120 | [Method for Evaluating Digital Video Electromagnetic Information Leakage from Video Cable](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/cje.2021.07.009) | 2021 | Full text |
| 057 | [Reconstruction of PC Display from Common-Mode Noise Emitting on Electrical Power Line](https://www.mdpi.com/2076-3417/9/11/2328) | 2019 | Full text |
| 058 | [Analysis of Compromising Video Disturbances through Power Line](https://www.mdpi.com/1424-8220/22/1/267) | 2022 | Full text |

</details>

<details>
<summary>Quantum receivers and measurement limits (16)</summary>

| ID | Source | Year | Opens |
|---|---|---|---|
| 008 | [TV and video game streaming with a quantum receiver: A study on a Rydberg atom-based receiver’s bandwidth and reception clarity](https://www.nist.gov/news-events/news/2022/08/watch-nists-atomic-television-live-and-color) | 2022 | NIST summary |
| 029 | [Profiling a Rydberg-Atom Electric Field Sensor for Off-Resonant Detection of Sub-100 MHz RF Signals](https://www.mdpi.com/1424-8220/26/18/5887) | 2026 | Full text |
| 098 | [Low-Frequency Communication Based on Rydberg-Atom Receiver](https://www.mdpi.com/2079-9292/14/5/1041) | 2025 | Full text |
| 102 | [Rydberg atom reception of a handheld UHF frequency-modulated two-way radio](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=960542) | 2026 | Full text |
| 103 | [Diamond Radio Receiver: Nitrogen-Vacancy Centers as Fluorescent Transducers of Microwave Signals](https://nano-optics.seas.harvard.edu/sites/g/files/omnuum6446/files/nano-optics/files/Diamond_Radio_PRApplied.6.064008.pdf) | 2016 | Full text |
| 001 | [Multi-Dressed-State Engineered Rydberg Electrometry](https://arxiv.org/pdf/2506.10541v6) | 2026 | Preprint |
| 007 | [Waveguide-Coupled Rydberg Spectrum Analyzer from 0 to 20 GHz](https://arxiv.org/abs/2009.14383) | 2021 | Preprint abstract |
| 014 | [Broadband Rydberg Atomic Microwave Sensing with 44.6 MHz Instantaneous Bandwidth](https://arxiv.org/abs/2606.25555v2) | 2026 | Abstract |
| 093 | [Improvement of response bandwidth and sensitivity of Rydberg receiver using multi-channel excitations](https://link.springer.com/article/10.1140/epjqt/s40507-023-00209-7) | 2023 | Full text |
| 003 | [Comparison of Noise Temperature of Rydberg-Atom and Electronic Microwave Receivers](https://arxiv.org/pdf/2209.00908) | 2022 | Preprint |
| 021 | [Rydberg Atom Electric Field Sensors for Communications and Sensing](https://tqe.ieee.org/2021/03/10/rydberg-atom-electric-field-sensors-for-communications-and-sensing/) | 2021 | Summary |
| 101 | [Performance of antenna-based and Rydberg quantum RF sensors in the electrically small regime](https://inspirehep.net/files/ac16594fd5658d98b52993e9f1437037) | 2024 | Full text |
| 116 | [Electric field metrology for SI traceability: Systematic measurement uncertainties in electromagnetically induced transparency in atomic vapor](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=923077) | 2017 | Full text |
| 117 | [Uncertainties in Rydberg Atom-Based RF E-Field Measurements](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=925898) | 2018 | Full text |
| 100 | [Atom-based quantum sensing of electromagnetic fields](https://tf.nist.gov/general/pdf/3334.pdf) | 2025 | Full text |
| 104 | [Rydberg states of alkali atoms in atomic vapour as SI-traceable field probes and communications receivers](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=958010) | 2024 | Full text |

</details>

[Back to the studies](#four-studies-with-fictional-receipts)
