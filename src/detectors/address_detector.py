import re
from typing import List

from .entities import PIIEntity


class AddressDetector:
    STREET_KEYWORDS = (
        "Road",
        "Street",
        "Marg",
        "Lane",
        "Avenue",
        "Place",
        "Block",
        "Colony",
        "Society",
        "Sector",
        "Apartment",
        "Building",
        "Tower",
        "Floor",
        "Plot",
        "Flat",
        "Suite",
        "Unit",
        "Villa",
    )
    ADDRESS_RE = re.compile(
        r"\b(?:\d{1,4}[\-/ ]?\w*\s+)?[A-Za-z0-9 .'-]{2,60}\b(?:Road|Street|Marg|Lane|Avenue|Place|Block|Colony|Society|Sector|Apartment|Building|Tower|Floor|Plot|Flat|Suite|Unit|Villa)\b(?:\s*,?\s*[A-Za-z .'-]+)?(?:\s*,\s*[A-Za-z .'-]+)?(?:\s*,\s*\d{6})?",
        re.I,
    )
    CITY_PIN_RE = re.compile(r"\b(?:[A-Za-z][A-Za-z .'-]{2,40})\s*,\s*(?:[A-Za-z .'-]+\s*,\s*)?(\d{6})\b", re.I)
    PIN_RE = re.compile(r"\b\d{6}\b")

    def _is_address_like(self, text: str) -> bool:
        t = text.strip()
        if not t:
            return False
        if re.search(r"\d", t) is None:
            return False
        if any(k.lower() in t.lower() for k in self.STREET_KEYWORDS):
            return True
        if re.search(r"\b\d{6}\b", t):
            return True
        return False

    def detect(self, text: str) -> List[PIIEntity]:
        entities: List[PIIEntity] = []
        seen = set()

        for m in self.ADDRESS_RE.finditer(text):
            span = m.group(0).strip()
            if self._is_address_like(span):
                key = (m.start(), m.end(), span)
                if key not in seen:
                    entities.append(PIIEntity("ADDRESS", span, m.start(), m.end(), 0.9, "address_rule"))
                    seen.add(key)

        for m in self.PIN_RE.finditer(text):
            window_start = max(0, m.start() - 60)
            window_end = min(len(text), m.end() + 80)
            span = text[window_start:window_end].strip()
            if self._is_address_like(span):
                key = (window_start, window_end, span)
                if key not in seen:
                    entities.append(PIIEntity("ADDRESS", span, window_start, window_end, 0.8, "address_pin"))
                    seen.add(key)

        for m in self.CITY_PIN_RE.finditer(text):
            span = text[max(0, m.start() - 20): min(len(text), m.end() + 20)].strip()
            if self._is_address_like(span):
                key = (max(0, m.start() - 20), min(len(text), m.end() + 20), span)
                if key not in seen:
                    entities.append(PIIEntity("ADDRESS", span, key[0], key[1], 0.75, "address_citypin"))
                    seen.add(key)

        return entities
