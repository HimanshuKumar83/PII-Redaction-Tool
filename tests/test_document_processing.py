from src.document.docx_reader import DocxReader
from docx import Document
import os

def test_docx_reader_roundtrip(tmp_path):
    doc = Document()
    doc.add_paragraph("Hello John Doe, contact john@example.com")
    fp = tmp_path / "sample.docx"
    doc.save(str(fp))
    reader = DocxReader(str(fp))
    d = reader.load()
    blocks = reader.extract_text_blocks(d)
    assert any("Hello John Doe" in b["text"] for b in blocks)
