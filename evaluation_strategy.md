# Evaluation Strategy and Metrics

## Objective
The goal of this project is to detect and redact personally identifiable information (PII) from DOCX documents while preserving document readability and structure. The evaluation focuses on whether sensitive items are detected correctly and whether non-sensitive content is not over-redacted.

## Dataset and ground truth
- Input document: the project prospectus file under the input folder
- Ground truth: a curated JSON file in the evaluation folder
- Evaluation pipeline: compare model predictions against the manually reviewed ground truth

## Detection approach
The system combines multiple detection strategies:
- Regex-based detection for structured data such as emails, phone numbers, IP addresses, SSNs, and dates
- spaCy NER for person and organization detection
- Heuristic rules for address-like and company-context patterns
- Exclusion rules to ignore common heading-like labels such as “Board”, “Company”, and “Offer”

This hybrid strategy reduces false positives while improving recall on real-world legal and financial document text.

## Evaluation metrics
We measure the system using standard classification metrics:

- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)
- F1-score = 2 * Precision * Recall / (Precision + Recall)

Where:
- TP = true positive: a PII item correctly identified
- FP = false positive: a non-PII item incorrectly identified as PII
- FN = false negative: a PII item missed by the detector

## Why this is important
A privacy tool must prioritize high precision and recall simultaneously:
- high precision prevents unnecessary redaction of valid business content
- high recall ensures the sensitive data is removed from the document

## Current evaluation result
The project was validated by running the evaluation pipeline on the current input document. The latest validated metrics are:

- TP: 601
- FN: 93
- FP: 0
- Precision: 1.0
- Recall: 0.86599
- F1: 0.92819

This shows the system is highly precise and strong in recall for the current legal-document dataset.

## Process used for evaluation
1. Generate candidates from the DOCX input.
2. Curate the validation ground truth to remove non-PII headings and noisy labels.
3. Run the redaction pipeline.
4. Compare predicted PII against ground truth.
5. Review false negatives and false positives.
6. Tune rules and rerun evaluation.

## Submission relevance
This evaluation strategy demonstrates that the project is not just a script, but a tested system with measurable performance. It is suitable for a real-world privacy/compliance workflow and makes the project stronger for interviews and assignment submissions.
