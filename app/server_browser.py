"""Supported The Isle Evrima launcher and local server-name favorites.

The game owns the authoritative live server list. This module deliberately does
not call undocumented backend endpoints or attempt to inspect game memory.
"""
from __future__ import annotations

import json
import os
import subprocess
import webbrowser
from pathlib import Path

STEAM_APP_ID = 376210
APP_NAME = "UNIKEY-Versionold"


class ServerBrowserError(ValueError):
    """Raised for invalid favorites or an unavailable Steam launch."""


def _data_file() -> Path:
    roaming = os.environ.get("APPDATA")
    base = Path(roaming) if roaming else Path.home() / "AppData" / "Roaming"
    return base / APP_NAME / "server_favorites.json"


def load_favorites() -> list[str]:
    path = _data_file()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(data, list):
        return []
    return sorted({item.strip() for item in data if isinstance(item, str) and item.strip()},
                  key=str.casefold)


def _save_favorites(items: list[str]) -> None:
    path = _data_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def add_favorite(name: str) -> list[str]:
    value = name.strip()
    if not value or len(value) > 120 or any(ord(char) < 32 for char in value):
        raise ServerBrowserError("Enter a server name between 1 and 120 printable characters.")
    items = load_favorites()
    if value.casefold() not in {item.casefold() for item in items}:
        items.append(value)
    items.sort(key=str.casefold)
    _save_favorites(items)
    return items


def remove_favorite(name: str) -> list[str]:
    items = [item for item in load_favorites() if item.casefold() != name.casefold()]
    _save_favorites(items)
    return items


def launch_the_isle() -> None:
    uri = f"steam://run/{STEAM_APP_ID}"
    try:
        if os.name == "nt":
            os.startfile(uri)  # type: ignore[attr-defined]
        else:
            subprocess.Popen(["xdg-open", uri], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ServerBrowserError(
            "Could not open Steam. Install or start Steam, then try again."
        ) from exc


def open_server_browser_help() -> None:
    webbrowser.open("https://www.theisle.info/how-to/play-unofficial-servers")
