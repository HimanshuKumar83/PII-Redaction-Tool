# PII Redaction Tool

A production-style document privacy toolkit that detects and redacts personally identifiable information (PII) from DOCX files such as legal and financial prospectuses. The project uses a hybrid detection pipeline combining regex-based matching, spaCy NER, and document-aware heuristics to identify sensitive content while preserving the original document structure.

## Problem
Legal and financial documents often contain personally identifiable information such as names, emails, phone numbers, addresses, and organization references. Manual review is slow and error-prone. This project automates the redaction process while keeping the output reproducible and readable.

## Features
- Redacts emails, phone numbers, names, and organization references from DOCX files
- Uses hybrid detection with regex + spaCy NER + rules-based filters
- Preserves document formatting and layout as much as possible
- Stores deterministic replacements in a mapping file for traceability
- Evaluates results against curated ground truth using precision, recall, and F1 score
- Includes a lightweight Streamlit UI for easy upload and download

## Project structure
- `src/` — pipeline logic, detectors, anonymizer, document processing, config
- `scripts/` — evaluation and ground-truth utilities
- `output/` — generated redacted output and evaluation artifacts
- `evaluation/` — curated ground truth and evaluation reports
- `app.py` — Streamlit frontend
- `render.yaml` — Render deployment configuration

## Setup

### 1) Create a virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Download spaCy model (required for NER)
```bash
python -m spacy download en_core_web_sm
```

## Run from command line
```bash
python run.py --evaluate --debug
```

This reads the default document, redacts the PII, and writes the output to `output/redacted_prospectus.docx`.

## Run the Streamlit app
```bash
streamlit run app.py
```

Or, if using the project environment directly:
```bash
python -m streamlit run app.py --server.headless true --server.port 8501
```

Once running, upload a DOCX file and download the redacted version.

## Output files
- `output/redacted_prospectus.docx` — redacted document
- `output/mapping_store.json` — replacement mapping for traceability
- `output/evaluation_report.json` — summary metrics
- `output/evaluation_detailed.json` — detailed detection results
- `evaluation/evaluation_report.md` — human-readable report

## Evaluation strategy
The project compares predictions to a curated ground-truth set and computes:
- Precision
- Recall
- F1-score
- TP / FP / FN counts

The current verified result on the project dataset is:
- TP: 601
- FN: 93
- FP: 0
- Precision: 1.0
- Recall: 0.86599
- F1: 0.92819

## Deployment on Render

### Option 1: Use the included config
1. Push the project to GitHub as a public repository.
2. Go to https://render.com
3. Click New -> Web Service.
4. Connect your GitHub repo.
5. Use the following build and start commands:

```bash
pip install -r requirements.txt
python -m streamlit run app.py --server.address 0.0.0.0 --server.port $PORT
```

### Option 2: Use the Render YAML file
Render can also read the included `render.yaml` file in the repo root.

## Useful scripts
- `scripts/detect_candidates.py` — detect candidate PII items
- `scripts/generate_ground_truth.py` — create a draft ground-truth list
- `scripts/curate_ground_truth.py` — remove noisy headings and generic labels
- `scripts/export_false_examples.py` — review missed/incorrect detections
- `scripts/generate_evaluation_report.py` — summarize evaluation metrics

## Testing
```bash
pytest -q
```

## Status
The core pipeline is implemented, tested, and validated. The project is ready to be used for document privacy workflows and can be deployed as a lightweight web app for demos and assignment submissions.
