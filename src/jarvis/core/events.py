from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class NavigationChanged:
    section: str
    payload: Any | None = None
