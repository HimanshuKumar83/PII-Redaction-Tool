import logging
import re
from typing import List

import spacy

from .entities import PIIEntity
from ..config import ORG_EXCLUSIONS, PERSON_EXCLUSIONS


class NERDetector:
    COMPANY_SUFFIXES = (
        "LIMITED",
        "PRIVATE LIMITED",
        "PVT",
        "LTD",
        "TECHNOLOGIES",
        "INDUSTRIES",
        "SERVICES",
        "SYSTEMS",
        "SOLUTIONS",
        "CONSULTANTS",
        "ADVISORS",
        "HOLDINGS",
        "GROUP",
        "BANK",
        "FINANCE",
        "CAPITAL",
        "TRUST",
        "INTERNATIONAL",
        "CORPORATION",
        "CORP",
        "INC",
        "LLC",
    )
    LEGAL_NON_PII = {
        "INDIA",
        "MAHARASHTRA",
        "PUNE",
        "MUMBAI",
        "USA",
        "SEBI",
        "NSE",
        "BSE",
        "STOCK EXCHANGE",
        "GOVERNMENT OF INDIA",
        "THE GOVERNMENT OF INDIA",
        "REGISTRAR OF COMPANIES",
        "MINISTRY",
        "BOARD",
    }

    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except Exception:
            logging.getLogger(__name__).warning("spaCy model en_core_web_sm not found. NER disabled.")
            self.nlp = None

    def _is_excluded(self, text: str, exclusions) -> bool:
        if not text:
            return True
        t = text.strip()
        return t.upper() in {x.upper() for x in exclusions}

    def _looks_like_person(self, text: str) -> bool:
        t = text.strip()
        if not t or len(t.split()) < 2:
            return False
        if t.upper() in self.LEGAL_NON_PII:
            return False
        if self._is_excluded(t, PERSON_EXCLUSIONS):
            return False
        if t.upper() == t and len(t) <= 40:
            return False
        # reject generic legal headings and single-name mentions that are not individuals
        if len(t.split()) == 2 and all(part.isalpha() for part in t.split()):
            return True
        return True

    def _looks_like_company(self, text: str) -> bool:
        t = text.strip()
        if not t:
            return False
        if self._is_excluded(t, ORG_EXCLUSIONS):
            return False
        if t.upper() in self.LEGAL_NON_PII:
            return False
        if t.upper() == t and len(t) <= 30:
            return False
        upper = t.upper()
        if any(suffix in upper for suffix in self.COMPANY_SUFFIXES):
            return True
        if any(word in upper for word in ("PRIVATE LIMITED", "PVT", "LTD", "GROUP", "TECHNOLOGIES")):
            return True
        # Keep company matches conservative: names without a company suffix are usually not confidential entities.
        return False

    def detect(self, text: str) -> List[PIIEntity]:
        entities: List[PIIEntity] = []
        if not self.nlp:
            return entities
        doc = self.nlp(text)
        for ent in doc.ents:
            candidate = ent.text.strip()
            if not candidate:
                continue
            if ent.label_ == "PERSON":
                if self._looks_like_person(candidate):
                    entities.append(PIIEntity("PERSON", candidate, ent.start_char, ent.end_char, 0.8, "ner"))
            elif ent.label_ in {"ORG", "COMPANY"}:
                if self._looks_like_company(candidate):
                    entities.append(PIIEntity("ORGANIZATION", candidate, ent.start_char, ent.end_char, 0.7, "ner"))
        return entities
