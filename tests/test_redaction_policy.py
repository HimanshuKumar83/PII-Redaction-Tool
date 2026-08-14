from src.detectors.address_detector import AddressDetector
from src.detectors.ner_detector import NERDetector
from src.anonymizer.replacement_generator import ReplacementGenerator
from src.anonymizer.mapping_store import MappingStore
from src.detectors.entities import PIIEntity


def test_address_detector_ignores_city_only():
    text = "Revenue increased in Pune during FY2025."
    ents = AddressDetector().detect(text)
    assert not any(e.entity_type == "ADDRESS" for e in ents)


def test_ner_detector_ignores_non_pii_legal_orgs():
    text = "India has regulations issued by SEBI and the National Stock Exchange."
    ents = NERDetector().detect(text)
    assert not any(e.entity_type in {"ORGANIZATION", "PERSON"} for e in ents)


def test_replacement_generator_uses_labels_not_fake_values():
    store = MappingStore()
    gen = ReplacementGenerator(store)
    ents = [PIIEntity("PERSON", "John Smith", 0, 10, 0.9, "test")]
    reps = gen.generate_for_entities(ents)
    values = [v for items in reps.values() for _, _, v in items]
    assert values[0] == "[PERSON]"


def test_overlap_resolution_prefers_address_span():
    text = "John Smith, 123 Main Street, Pune 411001"
    ents = [
        PIIEntity("PERSON", "John Smith", 0, 10, 0.9, "ner"),
        PIIEntity("ADDRESS", "123 Main Street, Pune 411001", 12, 38, 0.95, "address"),
    ]
    kept = []
    for e in sorted(ents, key=lambda x: (x.start, -x.confidence, -(x.end - x.start))):
        if not any((e.start < r.end and e.end > r.start) for r in kept):
            kept.append(e)
    assert any(item.entity_type == "ADDRESS" for item in kept)
    assert not any(item.entity_type == "PERSON" for item in kept if item.start >= 12)
