"""Supported launch helpers for The Isle on Steam."""
from __future__ import annotations

import os
import subprocess
import webbrowser

STEAM_APP_ID = 376210
SERVER_BROWSER_HELP = "https://www.theisle-game.com/"


def launch_the_isle() -> None:
    uri = f"steam://run/{STEAM_APP_ID}"
    try:
        if os.name == "nt":
            os.startfile(uri)  # type: ignore[attr-defined]
        else:
            subprocess.Popen(["xdg-open", uri], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError("Could not open Steam. Start or install Steam, then retry.") from exc


def open_evrima_server_browser() -> None:
    webbrowser.open(SERVER_BROWSER_HELP)
