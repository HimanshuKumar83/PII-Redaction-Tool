import json
from pathlib import Path
from typing import Dict


class MappingStore:
    def __init__(self, path: str = None) -> None:
        self.path = Path(path) if path else None
        self._map: Dict[str, str] = {}
        # load existing mapping if provided
        if self.path and self.path.exists():
            try:
                with open(self.path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        self._map.update(data)
            except Exception:
                # ignore load errors; start fresh
                pass

    def get(self, original: str):
        return self._map.get(original)

    def put(self, original: str, replacement: str):
        self._map[original] = replacement

    def items(self):
        return self._map.items()

    def save(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._map, f, indent=2, ensure_ascii=False)
        # update internal path
        try:
            self.path = Path(path)
        except Exception:
            pass

    def load(self, path: str):
        p = Path(path)
        if not p.exists():
            return
        try:
            with open(p, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    self._map = data
                    self.path = p
        except Exception:
            pass
