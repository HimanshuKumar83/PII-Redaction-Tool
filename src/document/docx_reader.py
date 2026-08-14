from docx import Document
from typing import List, Dict


class DocxReader:
    def __init__(self, path: str):
        self.path = path

    def load(self) -> Document:
        return Document(self.path)

    def extract_text_blocks(self, doc: Document) -> List[Dict]:
        # returns list of blocks with text and offset (offset is cumulative char count)
        blocks = []
        offset = 0
        idx = 0
        for p in doc.paragraphs:
            text = p.text
            blocks.append({"index": idx, "type": "paragraph", "text": text, "offset": offset, "object": p})
            offset += len(text) + 1
            idx += 1
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text = cell.text
                    blocks.append({"index": idx, "type": "table_cell", "text": text, "offset": offset, "object": cell})
                    offset += len(text) + 1
                    idx += 1
        return blocks
