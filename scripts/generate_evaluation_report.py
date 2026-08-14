import json
from pathlib import Path

IN = Path('output/evaluation_detailed.json')
OUT = Path('evaluation/evaluation_report.md')

if not IN.exists():
    print('No detailed evaluation found at', IN)
    raise SystemExit(1)

d = json.loads(IN.read_text(encoding='utf-8'))
summary = d.get('summary', {})
per_type = d.get('per_type', {})
fn_items = d.get('fn_items', [])

lines = []
lines.append('# Evaluation Report')
lines.append('')
lines.append('## Summary')
lines.append('')
lines.append(f"- TP: {summary.get('tp')}")
lines.append(f"- FN: {summary.get('fn')}")
lines.append(f"- FP: {summary.get('fp')}")
lines.append(f"- Precision: {summary.get('precision'):.3f}")
lines.append(f"- Recall: {summary.get('recall'):.3f}")
lines.append(f"- F1: {summary.get('f1'):.3f}")
lines.append('')
lines.append('## Per-type Breakdown')
lines.append('')
for t, vals in per_type.items():
    lines.append(f"- **{t}**: TP={vals.get('tp',0)}, FN={vals.get('fn',0)}")
lines.append('')
lines.append('## Sample False Negatives')
lines.append('')
# group FNs by type
from collections import defaultdict
fn_by_type = defaultdict(list)
for it in fn_items:
    fn_by_type[it['type']].append(it['text'])

for t, items in fn_by_type.items():
    lines.append(f'### {t} (showing up to 10 examples)')
    lines.append('')
    for ex in items[:10]:
        lines.append(f'- {ex}')
    lines.append('')

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text('\n'.join(lines), encoding='utf-8')
print('Wrote', OUT)
