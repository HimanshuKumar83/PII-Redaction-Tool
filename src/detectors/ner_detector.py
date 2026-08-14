import logging
from typing import List

import spacy
from .entities import PIIEntity
from ..config import ORG_EXCLUSIONS, PERSON_EXCLUSIONS


class NERDetector:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except Exception:
            logging.getLogger(__name__).warning("spaCy model en_core_web_sm not found. NER disabled.")
            self.nlp = None

    def detect(self, text: str) -> List[PIIEntity]:
        entities: List[PIIEntity] = []
        if not self.nlp:
            return entities
        doc = self.nlp(text)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                txt = ent.text.strip()
                if txt and txt.upper() in (x.upper() for x in PERSON_EXCLUSIONS):
                    continue
                # skip overly short single token person detections like 'Board'
                if len(txt) <= 2:
                    continue
                entities.append(PIIEntity("PERSON", ent.text, ent.start_char, ent.end_char, 0.8, "ner"))
            elif ent.label_ == "ORG":
                # filter out heading-like uppercase tokens (common in prospectuses)
                txt = ent.text.strip()
                if txt:
                    # skip explicit exclusions (case-insensitive)
                    if txt.upper() in (x.upper() for x in ORG_EXCLUSIONS):
                        continue
                    # filter out heading-like uppercase tokens (common in prospectuses)
                    if txt.upper() == txt and len(txt) <= 40:
                        # likely a section heading or table header - skip
                        continue
                entities.append(PIIEntity("ORGANIZATION", ent.text, ent.start_char, ent.end_char, 0.7, "ner"))
        return entities
