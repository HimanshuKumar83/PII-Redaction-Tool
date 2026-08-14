import json
import re
from pathlib import Path

IN = Path("output/detected_candidates.json")
OUT = Path("evaluation/ground_truth.json")

GENERIC_TITLES = {
    "OFFER",
    "COMPANY",
    "BOARD",
    "PROMOTERS",
    "DIRECTORS",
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
    "THE CARE REPORT",
}

def is_generic_title(text: str) -> bool:
    if not text:
        return True
    normalized = text.strip().upper()
    if normalized in GENERIC_TITLES:
        return True
    if re.fullmatch(r"\d{4}-\d{4}", normalized):
        return True
    return False


data = []
if IN.exists():
    cand = json.loads(IN.read_text(encoding="utf-8"))
    seen = set()
    for e in cand:
        text = e.get("text")
        typ = e.get("type")
        if not text:
            continue
        if is_generic_title(text):
            continue
        key = (typ, text)
        if key in seen:
            continue
        seen.add(key)
        # select high-confidence regex detections and representative persons/orgs
        if e.get("method") == "regex":
            data.append({"text": text, "type": typ})
        elif typ in ("PERSON", "ORGANIZATION"):
            data.append({"text": text, "type": typ})

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(data, indent=2), encoding="utf-8")
print(f"Wrote {len(data)} ground-truth items to {OUT}")
