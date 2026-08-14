import json
import csv
from pathlib import Path

IN = Path('output/evaluation_detailed.json')
OUT_FN = Path('evaluation/false_negatives.csv')
OUT_FP = Path('evaluation/false_positives.csv')

if not IN.exists():
    print('No detailed evaluation JSON at', IN)
    raise SystemExit(1)

data = json.loads(IN.read_text(encoding='utf-8'))
fn = data.get('fn_items', [])
fp = data.get('fp_items', []) if 'fp_items' in data else []

OUT_FN.parent.mkdir(parents=True, exist_ok=True)
with OUT_FN.open('w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['type', 'text'])
    for it in fn:
        writer.writerow([it.get('type'), it.get('text')])

with OUT_FP.open('w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['type', 'text'])
    for it in fp:
        writer.writerow([it.get('type'), it.get('text')])

print('Wrote', OUT_FN, 'and', OUT_FP)
