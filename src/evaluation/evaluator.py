import json
from pathlib import Path
from typing import Dict, List

from ..config import GROUND_TRUTH, SYNTHETIC_TESTS
from .metrics import Confusion


class Evaluator:
    def __init__(self, ground_truth_path: str = None):
        self.gt_path = ground_truth_path or str(GROUND_TRUTH)
        self.gt = self._load(self.gt_path)

    def _load(self, path: str):
        p = Path(path)
        if not p.exists():
            return []
        return json.loads(p.read_text(encoding='utf-8'))

    def run(self, redacted_path: str):
        # simplistic: compare ground truth spans to replaced markers in output docx text
        from docx import Document
        doc = Document(redacted_path)
        text = "\n".join([p.text for p in doc.paragraphs])
        results = {}
        conf = Confusion()
        tp_items = []
        fn_items = []
        per_type = {}
        for ann in self.gt:
            typ = ann.get("type")
            txt = ann.get("text")
            # If the original text no longer appears in the redacted document,
            # consider it a true positive (was removed/replaced). Otherwise false negative.
            if txt not in text:
                conf.tp += 1
                tp_items.append({"type": typ, "text": txt})
                per_type.setdefault(typ, {"tp": 0, "fn": 0})["tp"] += 1
            else:
                conf.fn += 1
                fn_items.append({"type": typ, "text": txt})
                per_type.setdefault(typ, {"tp": 0, "fn": 0})["fn"] += 1
        # cannot compute FP/TN without full annotation; set fp=0
        report_path = Path(redacted_path).parent / "evaluation_report.json"
        report = {
            "tp": conf.tp,
            "fn": conf.fn,
            "fp": conf.fp,
            "precision": conf.precision(),
            "recall": conf.recall(),
            "f1": conf.f1(),
        }
        report_path.write_text(json.dumps(report, indent=2))
        # write detailed breakdown
        detail_path = Path(redacted_path).parent / "evaluation_detailed.json"
        detail = {
            "summary": report,
            "per_type": per_type,
            "tp_items": tp_items,
            "fn_items": fn_items,
        }
        detail_path.write_text(json.dumps(detail, indent=2))
        return str(report_path)
