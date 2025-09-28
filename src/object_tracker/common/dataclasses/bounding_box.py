from dataclasses import dataclass
from typing import Optional

@dataclass
class BoundingBox:
    x: int
    y: int
    width: int
    height: int
    class_id: int = 0
    class_name: str = "object"
    tracker_id: Optional[int] = None