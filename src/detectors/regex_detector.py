import re
from typing import List
from .entities import PIIEntity
from ..utils.text_utils import luhn_checksum_is_valid


class RegexDetector:
    EMAIL_RE = re.compile(r"\b[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+\b")
    # phone: allow plus/country code, spaces, dashes, parentheses; conservative length
    PHONE_RE = re.compile(r"(\+?\d[\d\s\-()]{6,}\d)")
    IPV4_RE = re.compile(r"\b(25[0-5]|2[0-4]\d|1?\d?\d)(\.(25[0-5]|2[0-4]\d|1?\d?\d)){3}\b")
    SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
    CC_RE = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
    DOB_CONTEXT = re.compile(r"\b(?:DOB|Date of Birth|Date of birth|Born)\b", re.I)
    # match many date formats: 12/05/1980, 1980-05-12, 12 May 1980, May 12, 1980
    DATE_RE = re.compile(r"\b(?:\d{1,2}[\-/]\d{1,2}[\-/]\d{2,4}|\d{4}-\d{2}-\d{2}|\d{1,2}\s(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s\d{4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s\d{1,2},?\s\d{4})\b", re.I)
    BORN_RE = re.compile(r"\b[Bb]orn\b")

    def detect(self, text: str) -> List[PIIEntity]:
        entities: List[PIIEntity] = []
        for m in self.EMAIL_RE.finditer(text):
            entities.append(PIIEntity("EMAIL", m.group(), m.start(), m.end(), 0.99, "regex"))
        for m in self.IPV4_RE.finditer(text):
            entities.append(PIIEntity("IP_ADDRESS", m.group(), m.start(), m.end(), 0.99, "regex"))
        for m in self.SSN_RE.finditer(text):
            entities.append(PIIEntity("SSN", m.group(), m.start(), m.end(), 0.99, "regex"))
        for m in self.CC_RE.finditer(text):
            candidate = re.sub(r"[ -]", "", m.group())
            if 13 <= len(candidate) <= 19 and luhn_checksum_is_valid(candidate):
                entities.append(PIIEntity("CREDIT_CARD", m.group(), m.start(), m.end(), 0.98, "regex"))
        # Phone: more conservative filter
        for m in self.PHONE_RE.finditer(text):
            raw = m.group()
            token = re.sub(r"[^\d+]", "", raw)
            # avoid matching year ranges or date-like short patterns like 2022-2023
            if re.match(r"^\d{4}-\d{4}$", raw) or re.match(r"^\d{4}-\d{2}-\d{2}$", raw):
                continue
            # strip leading + for length check
            check = token[1:] if token.startswith("+") else token
            if 7 <= len(check) <= 15:
                entities.append(PIIEntity("PHONE", raw, m.start(), m.end(), 0.9, "regex"))
        # DOB contextual detection: keyword or 'born' nearby
        if self.DOB_CONTEXT.search(text) or self.BORN_RE.search(text):
            for m in self.DATE_RE.finditer(text):
                # avoid matching financial year ranges like 2022-2023
                if re.match(r"^\d{4}-\d{4}$", m.group()):
                    continue
                entities.append(PIIEntity("DATE_OF_BIRTH", m.group(), m.start(), m.end(), 0.85, "regex"))
        return entities
