import os
from docx import Document
from src.document.docx_reader import DocxReader
from src.detectors.pii_detector import PIIDetector
from src.anonymizer.mapping_store import MappingStore
from src.anonymizer.replacement_generator import ReplacementGenerator
from src.document.docx_writer import DocxWriter


def test_run_split_phone(tmp_path):
    # create a docx with a phone number split across runs
    doc = Document()
    p = doc.add_paragraph()
    p.add_run('Contact: ')
    p.add_run('+91 ')
    p.add_run('98765')
    p.add_run('43210')
    p.add_run(' ext')
    p.add_run('123')
    path = tmp_path / "split.docx"
    doc.save(str(path))

    reader = DocxReader(str(path))
    doc2 = reader.load()
    blocks = reader.extract_text_blocks(doc2)

    detector = PIIDetector()
    entities = detector.detect_many(blocks)
    assert len(entities) > 0

    store = MappingStore()
    gen = ReplacementGenerator(store)
    replacements = gen.generate_for_entities(entities)

    writer = DocxWriter(doc2)
    writer.apply_replacements(replacements)
    out = tmp_path / "redacted.docx"
    writer.save(str(out))

    # verify original phone fragment not present
    red = Document(str(out))
    text = '\n'.join([p.text for p in red.paragraphs])
    assert '+91' not in text or '9876543210' not in text
