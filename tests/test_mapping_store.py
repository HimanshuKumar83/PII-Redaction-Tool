from pathlib import Path
from src.anonymizer.mapping_store import MappingStore


def test_mapping_persistence(tmp_path):
    p = tmp_path / 'map.json'
    store = MappingStore()
    store.put('Alice', 'A. User')
    store.save(str(p))
    # load new store from path
    s2 = MappingStore(str(p))
    assert s2.get('Alice') == 'A. User'
