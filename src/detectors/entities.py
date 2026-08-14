from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class PIIEntity:
    entity_type: str
    original_text: str
    start: int
    end: int
    confidence: float
    detection_method: str
    # block context filled by the detector (index and object reference)
    block_index: Optional[int] = None
    block_type: Optional[str] = None
    block_obj: Optional[Any] = None
