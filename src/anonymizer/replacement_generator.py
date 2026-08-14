from typing import List, Dict

from ..detectors.entities import PIIEntity
from .mapping_store import MappingStore


class ReplacementGenerator:
    def __init__(self, store: MappingStore) -> None:
        self.store = store

    def _label_for(self, entity_type: str) -> str:
        labels = {
            "PERSON": "[PERSON]",
            "EMAIL": "[EMAIL]",
            "PHONE": "[PHONE]",
            "ORGANIZATION": "[COMPANY]",
            "ADDRESS": "[ADDRESS]",
            "SSN": "[SSN]",
            "CREDIT_CARD": "[CREDIT_CARD]",
            "DATE_OF_BIRTH": "[DOB]",
            "IP_ADDRESS": "[IP_ADDRESS]",
        }
        return labels.get(entity_type, "[REDACTED]")

    def generate_for_entities(self, entities: List[PIIEntity]) -> Dict[int, List[tuple]]:
        """Return a block-indexed list of (start, end, replacement) for valid entities."""
        replacements = {}
        for e in entities:
            block_idx = e.block_index if e.block_index is not None else -1
            orig = e.original_text
            rep = self._label_for(e.entity_type)
            existing = self.store.get(orig)
            if existing:
                replacements.setdefault(block_idx, []).append((e.start, e.end, existing))
                continue
            self.store.put(orig, rep)
            replacements.setdefault(block_idx, []).append((e.start, e.end, rep))
        return replacements
