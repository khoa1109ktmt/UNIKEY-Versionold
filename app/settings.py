"""Local UNIKEY settings persistence."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

APP_NAME = "UNIKEY-Versionold"
DEFAULTS: dict[str, Any] = {"confirm_launch": True}


def settings_path() -> Path:
    roaming = os.environ.get("APPDATA")
    root = Path(roaming) if roaming else Path.home() / ".config"
    return root / APP_NAME / "settings.json"


def load_settings() -> dict[str, Any]:
    try:
        data = json.loads(settings_path().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return DEFAULTS.copy()
    if not isinstance(data, dict):
        return DEFAULTS.copy()
    return {**DEFAULTS, **data}


def save_settings(data: dict[str, Any]) -> None:
    path = settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps({**DEFAULTS, **data}, indent=2), encoding="utf-8")
    temp.replace(path)
