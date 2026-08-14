import re
from typing import List
from .entities import PIIEntity


class AddressDetector:
    KEYWORDS = [
        "Village",
        "Road",
        "Street",
        "Marg",
        "Taluka",
        "District",
        "Plot",
        "Building",
        "Tower",
        "Floor",
        "Industrial Area",
        "PIN",
        "PIN code",
        "Postal",
    ]
    PIN_RE = re.compile(r"\b\d{6}\b")
    # common address line patterns (number + street/road/marg/lane)
    STREET_RE = re.compile(r"\b\d{1,4}[,\s]+[A-Za-z0-9\-\.\s]{3,40}?\b(?:Road|Street|Marg|Lane|Avenue|Place|Block)\b", re.I)
    CITY_PIN_RE = re.compile(r"([A-Za-z\s]+)[,\s\-]*?(\d{3,6})")

    def detect(self, text: str) -> List[PIIEntity]:
        entities: List[PIIEntity] = []
        # look for PIN codes
        for m in self.PIN_RE.finditer(text):
            # expand to a reasonable surrounding window (up to 120 chars)
            span_start = max(0, text.rfind('\n', 0, m.start()))
            if span_start == -1:
                span_start = max(0, m.start() - 80)
            span_end = min(len(text), m.end() + 80)
            span = text[span_start:span_end].strip()
            entities.append(PIIEntity("ADDRESS", span, span_start, span_end, 0.9, "address_pin"))
        # keyword-based
        for kw in self.KEYWORDS:
            idx = text.find(kw)
            if idx != -1:
                # capture a window around keyword
                start = max(0, idx - 30)
                end = min(len(text), idx + 120)
                span = text[start:end].strip()
                entities.append(PIIEntity("ADDRESS", span, start, end, 0.6, "address_kw"))
        # street-like patterns
        for m in self.STREET_RE.finditer(text):
            entities.append(PIIEntity("ADDRESS", m.group().strip(), m.start(), m.end(), 0.85, "address_street"))
        # city + pin like patterns
        for m in self.CITY_PIN_RE.finditer(text):
            city = m.group(1).strip()
            pin = m.group(2)
            if len(pin) >= 3:
                # capture surrounding phrase
                start = max(0, m.start(1) - 20)
                end = min(len(text), m.end(2) + 20)
                entities.append(PIIEntity("ADDRESS", text[start:end].strip(), start, end, 0.7, "address_citypin"))
        return entities
