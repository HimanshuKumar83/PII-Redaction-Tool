import json, os
from docx import Document
p = os.path.join('output', 'redacted_prospectus.docx')
if not os.path.exists(p):
    print(json.dumps({'error':'missing', 'path':p}))
    raise SystemExit(1)
doc = Document(p)
paragraphs = len(doc.paragraphs)
num_tables = len(doc.tables)
text = '\n'.join([p.text for p in doc.paragraphs])
text_len = len(text)
has_headers = False
has_footers = False
for s in doc.sections:
    if any(p.text.strip() for p in s.header.paragraphs):
        has_headers = True
    if any(p.text.strip() for p in s.footer.paragraphs):
        has_footers = True
size = os.path.getsize(p)
res = {'path': p, 'size_bytes': size, 'paragraphs': paragraphs, 'num_tables': num_tables, 'text_length': text_len, 'has_headers': has_headers, 'has_footers': has_footers}
print(json.dumps(res, indent=2))
