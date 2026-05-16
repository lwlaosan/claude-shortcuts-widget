from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

APP_NAME = "ClaudeShortcutsWidget"


def _config_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    return Path(base) / APP_NAME


def _config_path() -> Path:
    return _config_dir() / "config.json"


DEFAULTS: dict[str, Any] = {
    "pos": None,           # [x, y] or None
    "visible": True,
    "size": [380, 720],    # [width, height]
}


def load() -> dict[str, Any]:
    path = _config_path()
    if not path.exists():
        return dict(DEFAULTS)
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return dict(DEFAULTS)
    merged = dict(DEFAULTS)
    merged.update({k: v for k, v in data.items() if k in DEFAULTS})
    return merged


def save(cfg: dict[str, Any]) -> None:
    path = _config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
