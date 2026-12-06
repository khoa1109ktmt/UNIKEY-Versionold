from __future__ import annotations

import json
import math
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from updater import (
    CURRENT_VERSION,
    UpdateError,
    check_latest_release,
    download_verified_update,
)

BG = "#101114"
PANEL = "#1a1c21"
FIELD = "#24272e"
RED = "#e12d39"
TEXT = "#f4f4f5"
MUTED = "#a1a1aa"
DATA_DIR = Path.home() / "AppData" / "Roaming" / "UNIKEY-Versionold"
DATA_FILE = DATA_DIR / "notes.json"


class UnikeyApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("UNIKEY Versionold")
        self.geometry("980x660")
        self.minsize(820, 560)
        self.configure(bg=BG)
        self.note_widgets: dict[str, tk.Text] = {}
        self._style()
        self._build()
        self._load_notes()
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.after(700, self.check_updates_on_startup)

    def _style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure(
            "TNotebook.Tab", background=PANEL, foreground=MUTED,
            padding=(20, 12), font=("Segoe UI", 10, "bold")
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", RED)],
            foreground=[("selected", TEXT)],
        )
        style.configure(
            "TButton", background=RED, foreground=TEXT,
            padding=(14, 9), borderwidth=0, font=("Segoe UI", 9, "bold")
        )
        style.map("TButton", background=[("active", "#b9212b")])
        style.configure("TEntry", fieldbackground=FIELD, foreground=TEXT)

    def _build(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=28, pady=(24, 10))
        tk.Label(
            header, text="UNIKEY", bg=BG, fg=RED,
            font=("Segoe UI", 29, "bold")
        ).pack(side="left")
        tk.Label(
            header, text=f"VERSIONOLD  /  {CURRENT_VERSION}",
            bg=BG, fg=MUTED, font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=16, pady=(13, 0))
        self.status = tk.StringVar(value="Ready")
        tk.Label(
            header, textvariable=self.status, bg=BG, fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(side="right", pady=(13, 0))

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=28, pady=(8, 18))
        for key, label, title in (
            ("players", "PLAYER NOTES", "Player information"),
            ("creatures", "CREATURE NOTES", "Creature information"),
        ):
            panel = tk.Frame(tabs, bg=PANEL)
            tabs.add(panel, text=label)
            self._notes_tab(panel, key, title)

        distance = tk.Frame(tabs, bg=PANEL)
        tabs.add(distance, text="DISTANCE")
        self._distance_tab(distance)

        updates = tk.Frame(tabs, bg=PANEL)
        tabs.add(updates, text="UPDATES")
        self._updates_tab(updates)

        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=30, pady=(0, 14))
        tk.Label(
            footer,
            text="OFFLINE NOTES  •  MANUAL COORDINATES  •  NO GAME PROCESS ACCESS",
            bg=BG, fg="#686b74", font=("Segoe UI", 8, "bold")
        ).pack(side="left")
        tk.Label(
            footer, text="Windows 10 / 11", bg=BG, fg="#686b74",
            font=("Segoe UI", 8)
        ).pack(side="right")

    def _notes_tab(self, parent: tk.Frame, key: str, title: str) -> None:
        tk.Label(
            parent, text=title, bg=PANEL, fg=TEXT,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=26, pady=(25, 8))
        tk.Label(
            parent, text="Add notes below. They are saved locally when you close the app.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", padx=26, pady=(0, 14))
        editor = tk.Text(
            parent, bg=FIELD, fg=TEXT, insertbackground=TEXT,
            selectbackground=RED, relief="flat", wrap="word",
            font=("Segoe UI", 10), padx=12, pady=12, undo=True
        )
        editor.pack(fill="both", expand=True, padx=26, pady=(0, 20))
        self.note_widgets[key] = editor

    def _load_notes(self) -> None:
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return
            for key, widget in self.note_widgets.items():
                value = data.get(key, "")
                if isinstance(value, str):
                    widget.insert("1.0", value)
        except FileNotFoundError:
            pass
        except (OSError, json.JSONDecodeError):
            self.status.set("Could not load previous notes")

    def _save_notes(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        data = {
            key: widget.get("1.0", "end-1c")
            for key, widget in self.note_widgets.items()
        }
        temporary = DATA_FILE.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        temporary.replace(DATA_FILE)

    def _close(self) -> None:
        try:
            self._save_notes()
        except OSError as exc:
            if not messagebox.askyesno(
                "Save failed",
                f"Could not save notes: {exc}\nClose without saving?"
            ):
                return
        self.destroy()

    def _distance_tab(self, parent: tk.Frame) -> None:
        tk.Label(
            parent, text="Distance calculator", bg=PANEL, fg=TEXT,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=26, pady=(25, 8))
        tk.Label(
            parent, text="Enter two coordinate points. Distance is calculated in the same units.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", padx=26, pady=(0, 22))
        fields = tk.Frame(parent, bg=PANEL)
        fields.pack(anchor="w", padx=26)
        entries: list[tk.Entry] = []
        for label in ("X1", "Y1", "X2", "Y2"):
            group = tk.Frame(fields, bg=PANEL)
            group.pack(side="left", padx=(0, 14))
            tk.Label(
                group, text=label, bg=PANEL, fg=MUTED,
                font=("Segoe UI", 9, "bold")
            ).pack(anchor="w", pady=(0, 6))
            entry = tk.Entry(
                group, width=13, bg=FIELD, fg=TEXT,
                insertbackground=TEXT, relief="flat",
                font=("Segoe UI", 11)
            )
            entry.pack(ipady=9, padx=1)
            entries.append(entry)

        result = tk.StringVar(value="—")
        tk.Label(
            parent, text="RESULT", bg=PANEL, fg=MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=26, pady=(34, 4))
        tk.Label(
            parent, textvariable=result, bg=PANEL, fg=RED,
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", padx=26, pady=(0, 18))

        def calculate() -> None:
            try:
                x1, y1, x2, y2 = (float(item.get().strip()) for item in entries)
                if not all(math.isfinite(v) for v in (x1, y1, x2, y2)):
                    raise ValueError
                result.set(f"{math.hypot(x2 - x1, y2 - y1):,.2f} units")
            except ValueError:
                messagebox.showerror(
                    "Invalid coordinates",
                    "Please enter four finite numeric coordinate values."
                )

        ttk.Button(parent, text="CALCULATE DISTANCE", command=calculate).pack(
            anchor="w", padx=26
        )

    def _updates_tab(self, parent: tk.Frame) -> None:
        tk.Label(
            parent, text="Update Center", bg=PANEL, fg=TEXT,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=26, pady=(25, 8))
        tk.Label(
            parent, text="Checks the configured GitHub repository for a newer release.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", padx=26, pady=(0, 18))
        self.update_info = tk.StringVar(
            value=f"Installed version: {CURRENT_VERSION}\nStatus: Waiting for check"
        )
        tk.Label(
            parent, textvariable=self.update_info, bg=FIELD, fg=TEXT,
            justify="left", anchor="nw", padx=14, pady=14,
            font=("Segoe UI", 10), wraplength=760
        ).pack(fill="x", padx=26, pady=(0, 14))
        self.update_button = ttk.Button(
            parent, text="CHECK FOR UPDATES", command=self.check_updates_on_startup
        )
        self.update_button.pack(anchor="w", padx=26)

    def check_updates_on_startup(self) -> None:
        self.status.set("Checking GitHub Releases…")
        self.update_button.configure(state="disabled")
        threading.Thread(target=self._check_worker, daemon=True).start()

    def _check_worker(self) -> None:
        try:
            release = check_latest_release()
            self.after(0, self._show_update_result, release, None)
        except UpdateError as exc:
            self.after(0, self._show_update_result, None, str(exc))

    def _show_update_result(self, release: dict | None, error: str | None) -> None:
        self.update_button.configure(state="normal")
        if error:
            self.status.set("Update check unavailable")
            self.update_info.set(
                f"Installed version: {CURRENT_VERSION}\nStatus: {error}"
            )
            return
        if not release:
            self.status.set("Up to date")
            self.update_info.set(
                f"Installed version: {CURRENT_VERSION}\n"
                "Status: You are using the latest published version."
            )
            return
        self.status.set(f"Update available: {release['version']}")
        self.update_info.set(
            f"Installed version: {CURRENT_VERSION}\n"
            f"Latest version: {release['version']}\n\n"
            f"{release['notes'][:1600]}"
        )
        if messagebox.askyesno(
            "Update available",
            f"Version {release['version']} is available. Download and verify it now?"
        ):
            self.status.set("Downloading and verifying update…")
            self.update_button.configure(state="disabled")
            threading.Thread(
                target=self._download_worker, args=(release,), daemon=True
            ).start()

    def _download_worker(self, release: dict) -> None:
        try:
            path = download_verified_update(release)
            self.after(0, self._download_complete, str(path), None)
        except UpdateError as exc:
            self.after(0, self._download_complete, None, str(exc))

    def _download_complete(self, path: str | None, error: str | None) -> None:
        self.update_button.configure(state="normal")
        if error:
            self.status.set("Update failed")
            messagebox.showerror("Update failed", error)
            return
        self.status.set("Update downloaded and SHA-256 verified")
        messagebox.showinfo(
            "Update ready",
            f"Verified update saved to:\n{path}\n\n"
            "Close UNIKEY and run the downloaded executable manually."
        )


if __name__ == "__main__":
    UnikeyApp().mainloop()
