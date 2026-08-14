import re
from typing import List

from .regex_detector import RegexDetector
from .ner_detector import NERDetector
from .address_detector import AddressDetector
from .entities import PIIEntity


class PIIDetector:
    BLOCK_CANDIDATE_RE = re.compile(
        r"(?:@|DOB|Date of Birth|Born|Mobile|Phone|Email|Address|Street|Road|PIN|Aadhaar|Passport|PAN|\b\d{6,}\b|\b[A-Z][a-z]+\s+[A-Z][a-z]+\b)",
        re.I,
    )

    def __init__(self) -> None:
        self.regex = RegexDetector()
        self.ner = NERDetector()
        self.address = AddressDetector()

    def _resolve_overlaps(self, entities: List[PIIEntity]) -> List[PIIEntity]:
        ordered = sorted(entities, key=lambda e: (e.start, -(e.end - e.start), -e.confidence))
        resolved = []
        for e in ordered:
            overlap = False
            for r in resolved:
                if e.start < r.end and e.end > r.start:
                    overlap = True
                    if e.confidence > r.confidence:
                        resolved.remove(r)
                        resolved.append(e)
                    break
            if not overlap:
                resolved.append(e)
        return sorted(resolved, key=lambda e: e.start)

    def detect(self, text: str) -> List[PIIEntity]:
        entities = []
        entities.extend(self.regex.detect(text))
        entities.extend(self.ner.detect(text))
        entities.extend(self.address.detect(text))
        # Filter obvious false positives before replacing.
        filtered = []
        for e in entities:
            if e.entity_type in {"ORGANIZATION", "PERSON"}:
                if e.original_text.strip().upper() in {"INDIA", "MAHARASHTRA", "PUNE", "MUMBAI", "SEBI", "NSE", "BSE", "BOARD"}:
                    continue
            filtered.append(e)
        return self._resolve_overlaps(filtered)

    def detect_many(self, blocks: List[dict]) -> List[PIIEntity]:
        all_entities: List[PIIEntity] = []
        for block in blocks:
            text = (block.get("text") or "").strip()
            if not text or len(text) < 4:
                continue
            # Fast prefilter: avoid running the full NER pipeline on irrelevant blocks.
            if not self.BLOCK_CANDIDATE_RE.search(text) and not re.search(r"\d{3,}", text):
                continue
            ents = self.detect(text)
            for ent in ents:
                ent.block_index = block.get("index")
                ent.block_type = block.get("type")
                ent.block_obj = block.get("object")
                all_entities.append(ent)
        return all_entities
