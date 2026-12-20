# Search record | Receipt study 1.0.0

20 December 2026 • Targeted update for the reading experiment in [Read or Guess](https://canairead.org/).

This search took place alongside data collection. The statistical plan was frozen separately. This record covers a focused follow-up to the proposed test in *Quantum Receivers and Screen Privacy*, page 2. It cannot reconstruct the search history of all 125 earlier sources. R1 through R3 correspond to entries 123 through 125 in that register.

## How to repeat the search

Use ChatGPT web search, one query at a time, with the exact site restrictions below. Request four results per query with a 1,700-token search return limit. Record all returned hits in rank order, including repeated PDF pages. The index can change. Compare against the frozen list below rather than assuming identical future rankings.

1. `site:aclanthology.org transcription faithfulness document OCR "FaithC4"`
2. `site:aclanthology.org "DocHallu" numerical hallucination document`
3. `site:aclanthology.org Jang unreadable text images abstention hallucination`
4. `site:arxiv.org "ICDAR2019" "SROIE" receipts total information extraction`
5. `site:arxiv.org OCR hallucination degraded text images abstention visual language models blurry text benchmark`

Include empirical papers with a directly relevant receipt field task, text faithfulness, visual degradation or abstention comparison. Include benchmark descriptions and separate preprints. Screen titles and excerpts, then check the abstracts of retained articles at their primary records. Prefer the proceedings record to a parallel manuscript. Collapse identical paper titles and authors and multiple pages of the same PDF. Exclude directories, generic retrieval, broad multimodal tasks and parsing applications lacking a relevant contrast in the retrieved record.

**Screening result** • 16 returned hits, 4 duplicate hits, 5 exclusions, 7 retained papers. One AI screening pass. This is a bounded search of two sources. It has no exhaustive coverage or independent dual-screening claim. The first three queries deliberately recover known studies. Preprint listings identify the version consulted and imply no judgment on later publication status.

## Retained evidence and limits

### R1 · Lee et al. · Findings of EMNLP 2026

[Do VLMs Read or Rewrite? On Transcription Faithfulness in Vision-Language Models](https://aclanthology.org/2026.findings-emnlp.1368/)

FaithC4 tests whether models silently normalize perturbed text. It motivates exact copying. Its multilingual word errors cannot predict performance on monetary totals.

### R2 · Hwang et al. · Findings of ACL 2026

[Perceptual Hallucination in Vision–Language Models: Definition, Analysis and Verification](https://aclanthology.org/2026.findings-acl.1237/)

DocHallu compares intact and damaged documents and reports greater vulnerability on numerical content. It motivates tracking even single-digit errors. Damage and task definitions differ here.

### R3 · Jang, Bae & Yun · UncertaiNLP workshop, 2026

[Explicit State Gating and Implicit Refusal for Unreadable Scene Text](https://aclanthology.org/2026.uncertainlp-main.16/)

The study shows a tradeoff between false transcription and refusal on readable text. It motivates reporting coverage alongside accuracy. Its results depend on a different model and response policy.

### R4 · Huang et al. · ICDAR 2019 competition, arXiv copy posted in 2021

[ICDAR2019 Competition on Scanned Receipt OCR and Information Extraction](https://arxiv.org/abs/2103.10213)

The SROIE competition includes recognition and extraction from real scans, including total cost. It grounds the field choice. Our four synthetic layouts omit clutter and prices, making comparisons with SROIE scores inappropriate.

### R5 · He et al. · arXiv, 2025

[Seeing is Believing? Mitigating OCR Hallucinations in Multimodal Large Language Models](https://arxiv.org/abs/2506.20168)

KIE-HVQA examines unsupported output when document quality falls. It motivates separating blank fields from blurred text. No mitigation method from that paper was tested here.

### R6 · Cheng et al. · arXiv, 2026

[How Robust is OCR-Reasoning? Evaluating OCR-Reasoning Robustness of Vision-Language Models under Visual Perturbations](https://arxiv.org/abs/2606.26041)

OCR-Robust includes receipts among visual perturbation tasks. It supports evaluating more than one severity. Reading a number differs from reasoning over the whole document.

### R7 · Vatsi et al. · arXiv, 2026

[Beyond OCR Accuracy: Text-Centric VQA Under Image Degradation with Modular and End-to-End](https://arxiv.org/abs/2609.13815)

The authors compare modular and end-to-end approaches under degraded visual question answering. A conventional OCR baseline is a useful future control. Their accuracy numbers cannot be transferred here.

## Frozen screening list

| Query.rank | Record or locator | Decision |
|---|---|---|
| 1.1 | Do VLMs Read or Rewrite? On Transcription Faithfulness in Vision-Language Models · `aclanthology.org/2026.findings-emnlp.1368` | Include R1 |
| 1.2 | Kenan E. Ak - ACL Anthology · `aclanthology.org/people/kenan-e-ak` | Exclude, author index |
| 2.1 | Perceptual Hallucination in Vision–Language Models · `aclanthology.org/2026.findings-acl.1237` | Include R2 |
| 2.2 | DocHallu PDF · `aclanthology.org/2026.findings-acl.1237.pdf#page=1` | Duplicate of R2, first page |
| 2.3 | DocHallu PDF · `aclanthology.org/2026.findings-acl.1237.pdf#page=2` | Duplicate of R2, second page |
| 2.4 | DocHallu PDF · `aclanthology.org/2026.findings-acl.1237.pdf#page=9` | Duplicate of R2, ninth page |
| 3.1 | Explicit State Gating and Implicit Refusal for Unreadable Scene Text · `aclanthology.org/2026.uncertainlp-main.16` | Include R3 |
| 3.2 | Dayeon Jang - ACL Anthology · `aclanthology.org/people/dayeon-jang/unverified` | Exclude, author index |
| 3.3 | Active Retrieval Augmented Generation · `aclanthology.org/2023.emnlp-main.495.pdf#page=1` | Exclude, retrieval during text generation |
| 3.4 | K-Prism · `aclanthology.org/2026.aacl-short.41.pdf#page=1` | Exclude, general Korean multimodal multiple choice |
| 4.1 | ICDAR2019 Competition on Scanned Receipt OCR and Information Extraction · `arxiv.org/abs/2103.10213` | Include R4 |
| 4.2 | OmniParser V2 · `arxiv.org/pdf/2502.16161#page=24` | Exclude, general visual parsing application without a relevant contrast in this hit |
| 5.1 | Seeing is Believing? Mitigating OCR Hallucinations in Multimodal Large Language Models · `arxiv.org/abs/2506.20168` | Include R5 |
| 5.2 | Do VLMs Read or Rewrite? On Transcription Faithfulness in Vision-Language Models · `arxiv.org/abs/2607.21617` | Duplicate of R1, preprint |
| 5.3 | How Robust is OCR-Reasoning? Evaluating OCR-Reasoning Robustness of Vision-Language Models under Visual Perturbations · `arxiv.org/abs/2606.26041` | Include R6 |
| 5.4 | Beyond OCR Accuracy · `arxiv.org/abs/2609.13815` | Include R7 |

## Update procedure

Repeat quarterly. Check each primary record for replacements, corrections and retractions. Add date, source, reason, affected claim and proposed change for each new record. Seek contrary evidence and identify any new human or cross-model replications. Keep each prior release intact. Report null searches and unavailable sources explicitly.
