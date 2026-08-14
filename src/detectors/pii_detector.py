from typing import List

from .regex_detector import RegexDetector
from .ner_detector import NERDetector
from .address_detector import AddressDetector
from .entities import PIIEntity


class PIIDetector:
    def __init__(self) -> None:
        self.regex = RegexDetector()
        self.ner = NERDetector()
        self.address = AddressDetector()

    def detect(self, text: str) -> List[PIIEntity]:
        entities = []
        entities.extend(self.regex.detect(text))
        entities.extend(self.ner.detect(text))
        entities.extend(self.address.detect(text))
        # Basic overlap resolution: keep highest confidence
        entities = sorted(entities, key=lambda e: (e.start, -e.confidence, -(e.end - e.start)))
        resolved: List[PIIEntity] = []
        for e in entities:
            if not any((e.start < r.end and e.end > r.start) for r in resolved):
                resolved.append(e)
        return resolved

    def detect_many(self, blocks: List[dict]) -> List[PIIEntity]:
        all_entities: List[PIIEntity] = []
        for block in blocks:
            text = block.get("text", "")
            offset = block.get("offset", 0)
            ents = self.detect(text)
            # attach block context and keep block-local spans
            for ent in ents:
                ent.block_index = block.get("index")
                ent.block_type = block.get("type")
                ent.block_obj = block.get("object")
                # store start/end as block-local; full offset applied later by writer
                all_entities.append(ent)
        return all_entities
