from faker import Faker
from typing import List, Dict
from ..detectors.entities import PIIEntity
from .mapping_store import MappingStore
import hashlib

fake = Faker()


class ReplacementGenerator:
    def __init__(self, store: MappingStore) -> None:
        self.store = store

    def _deterministic(self, key: str) -> int:
        return int(hashlib.sha1(key.encode("utf-8")).hexdigest()[:8], 16)

    def generate_for_entities(self, entities: List[PIIEntity]) -> Dict[int, List[tuple]]:
        # returns mapping of block_index -> list of (start, end, replacement)
        replacements = {}
        for e in entities:
            # allow entities without block_index (backcompat for tests)
            block_idx = e.block_index if e.block_index is not None else -1
            orig = e.original_text
            existing = self.store.get(orig)
            if existing:
                replacements.setdefault(block_idx, []).append((e.start, e.end, existing))
                continue
                continue
            # generate based on type
            if e.entity_type == "PERSON":
                seed = self._deterministic(orig)
                Faker.seed(seed)
                name = fake.name()
                rep = name
            elif e.entity_type == "EMAIL":
                local = hashlib.sha1(orig.encode()).hexdigest()[:8]
                rep = f"{local}@example.com"
            elif e.entity_type == "PHONE":
                rep = fake.phone_number()
            elif e.entity_type == "ORGANIZATION":
                Faker.seed(self._deterministic(orig))
                rep = fake.company()
            elif e.entity_type == "ADDRESS":
                Faker.seed(self._deterministic(orig))
                rep = fake.address().replace('\n', ', ')
            elif e.entity_type == "SSN":
                # fake SSN-like
                rep = "000-00-0000"
            elif e.entity_type == "CREDIT_CARD":
                rep = "4111 1111 1111 1111"
            elif e.entity_type == "DATE_OF_BIRTH":
                rep = "1970-01-01"
            elif e.entity_type == "IP_ADDRESS":
                rep = "192.0.2.1"
            else:
                rep = "[REDACTED]"
            self.store.put(orig, rep)
            replacements.setdefault(block_idx, []).append((e.start, e.end, rep))
        return replacements
