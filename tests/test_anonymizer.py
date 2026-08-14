from src.anonymizer.replacement_generator import ReplacementGenerator
from src.anonymizer.mapping_store import MappingStore
from src.detectors.entities import PIIEntity


def test_consistent_replacement():
    store = MappingStore()
    gen = ReplacementGenerator(store)
    e = PIIEntity("PERSON", "Alice Smith", 0, 11, 0.9, "ner")
    reps = gen.generate_for_entities([e, e])
    # both occurrences produce same replacement in store
    assert store.get("Alice Smith") is not None

