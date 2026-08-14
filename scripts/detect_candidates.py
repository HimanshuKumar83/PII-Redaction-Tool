import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.document.docx_reader import DocxReader
from src.detectors.pii_detector import PIIDetector

from src.config import DEFAULT_INPUT

reader = DocxReader(str(DEFAULT_INPUT))
doc = reader.load()
blocks = reader.extract_text_blocks(doc)
detector = PIIDetector()
entities = detector.detect_many(blocks)

out = []
seen = set()
for e in entities:
    key = (e.entity_type, e.original_text)
    if key in seen:
        continue
    seen.add(key)
    # capture a short context
    context = ''
    # find block containing the span
    for b in blocks:
        start = b['offset']
        end = start + len(b['text'])
        if e.start >= start and e.end <= end:
            rel_start = e.start - start
            rel_end = e.end - start
            txt = b['text']
            context = txt[max(0, rel_start-30):min(len(txt), rel_end+30)]
            break
    out.append({'type': e.entity_type, 'text': e.original_text, 'confidence': e.confidence, 'method': e.detection_method, 'context': context})

with open('output/detected_candidates.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print(f'Wrote {len(out)} candidate entities to output/detected_candidates.json')
