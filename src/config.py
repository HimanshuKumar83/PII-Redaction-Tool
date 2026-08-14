from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
DEFAULT_INPUT = INPUT_DIR / "Red Herring Prospectus.docx"
DEFAULT_OUTPUT = OUTPUT_DIR / "redacted_prospectus.docx"
MAPPING_STORE = OUTPUT_DIR / "mapping_store.json"
# evaluation files live under project_root/evaluation
GROUND_TRUTH = BASE_DIR / "evaluation" / "ground_truth.json"
SYNTHETIC_TESTS = BASE_DIR / "evaluation" / "synthetic_test_cases.json"
LOG_LEVEL = "INFO"
# organizations to ignore from NER (common headings / table labels)
ORG_EXCLUSIONS = [
	"DEFINITIONS",
	"OFFER",
	"CURRENCY",
	"KEY FINANCIAL",
	"FINANCIAL DATA",
	"OFFER RELATED TERMS",
	"GENERAL TERMS AND ABBREVIATIONS",
    "RED HERRING PROSPECTUS",
    "THE GENERAL INFORMATION DOCUMENT",
    "REGISTERED OFFICE",
    "COMPANY",
    "OFFICE",
    "BOARD",
    "PROMOTERS",
    "DIRECTORS",
    "PUNE",
    "MAHARASHTRA",
    "ANCHOR INVESTORS",
    "REGISTRAR OF COMPANIES",
    "CARE EDGE RESEARCH",
    "THE CARE REPORT",
]
PERSON_EXCLUSIONS = [
    "BOARD",
    "DIRECTORS",
    "PROMOTERS",
    "OFFER",
    "COMPANY",
    "PUNE",
    "MAHARASHTRA",
    "RED HERRING PROSPECTUS",
    "THE GENERAL INFORMATION DOCUMENT",
    "REGISTERED OFFICE",
    "GENERAL TERMS AND ABBREVIATIONS",
    "OFFER RELATED TERMS",
    "KEY FINANCIAL",
    "FINANCIAL DATA",
    "RESTATED FINANCIAL STATEMENTS",
    "CARE EDGE RESEARCH",
    "THE CARE REPORT",
    "ANCHOR INVESTORS",
    "REGISTRAR OF COMPANIES",
]
