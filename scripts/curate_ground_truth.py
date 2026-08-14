import json
from pathlib import Path

IN = Path("evaluation/ground_truth.json")
OUT = IN

def is_heading(text: str) -> bool:
    t = text.strip()
    if not t:
        return True
    # emails/phones should be kept
    if "@" in t or any(ch.isdigit() for ch in t):
        return False
    # if fully uppercase and short, consider heading
    if t.upper() == t and len(t) <= 40:
        # if contains many words but all-caps, still heading
        return True
    return False

if not IN.exists():
    print("No ground truth found to curate")
    raise SystemExit(1)

items = json.loads(IN.read_text(encoding='utf-8'))
curated = []
removed = []
for it in items:
    if is_heading(it.get('text', '')) and it.get('type') in ('ORGANIZATION', 'PERSON'):
        removed.append(it)
    else:
        curated.append(it)

OUT.write_text(json.dumps(curated, indent=2), encoding='utf-8')
print(f"Curated ground truth: kept {len(curated)}, removed {len(removed)}")
if removed:
    Path('evaluation/ground_truth_removed.json').write_text(json.dumps(removed, indent=2), encoding='utf-8')
    print('Wrote removed items to evaluation/ground_truth_removed.json')
