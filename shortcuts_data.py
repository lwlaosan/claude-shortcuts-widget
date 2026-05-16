from __future__ import annotations

import json
import sys
from pathlib import Path


def _data_dir() -> Path:
    if getattr(sys, "_MEIPASS", None):
        return Path(sys._MEIPASS) / "data"
    return Path(__file__).resolve().parent / "data"


def load_categories() -> list[dict]:
    path = _data_dir() / "shortcuts.json"
    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload.get("categories", [])
