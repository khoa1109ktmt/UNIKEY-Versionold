from __future__ import annotations

import math
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from updater import (
    CURRENT_VERSION,
    UpdateError,
    check_latest_release,
    download_verified_update,
)

BG = "#111111"
PANEL = "#1b1b1b"
RED = "#d62828"
TEXT = "#f2f2f2"
MUTED = "#aaaaaa"


class UnikeyApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("UNIKEY Versionold")
        self.geometry("900x600")
        self.minsize(760, 500)
        self.configure(bg=BG)
        self._style()
        self._build()
        self.after(900, self.check_updates_on_startup)

    def _style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "TNotebook", background=BG, borderwidth=0
        )
        style.configure(
            "TNotebook.Tab", background=PANEL, foreground=TEXT,
            padding=(18, 10)
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", RED)],
            foreground=[("selected", "white")],
        )
        style.configure(
            "TButton", background=RED, foreground="white",
            padding=8, borderwidth=0
        )
        style.map("TButton", background=[("active", "#a91f1f")])

    def _build(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 12))
        tk.Label(
            header, text="UNIKEY", bg=BG, fg=RED,
            font=("Segoe UI", 25, "bold")
        ).pack(side="left")
        tk.Label(
            header, text=f"VERSIONOLD  •  v{CURRENT_VERSION}",
            bg=BG, fg=MUTED, font=("Segoe UI", 10)
        ).pack(side="left", padx=14, pady=(10, 0))

        self.status = tk.StringVar(value="Ready")
        tk.Label(
            self, textvariable=self.status, bg=BG, fg=MUTED,
            anchor="w", font=("Segoe UI", 9)
        ).pack(fill="x", padx=26, pady=(0, 10))

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        player = tk.Frame(tabs, bg=PANEL)
        creature = tk.Frame(tabs, bg=PANEL)
        distance = tk.Frame(tabs, bg=PANEL)
        updates = tk.Frame(tabs, bg=PANEL)
        tabs.add(player, text="Player Notes")
        tabs.add(creature, text="Creature Notes")
        tabs.add(distance, text="Distance")
        tabs.add(updates, text="Updates")

        self._notes_tab(player, "Player information", "Player name / notes")
        self._notes_tab(creature, "Creature information", "Creature / notes")
        self._distance_tab(distance)
        self._updates_tab(updates)

        tk.Label(
            self, text="Standalone companion utility • No game process access",
            bg=BG, fg="#777777", font=("Segoe UI", 8)
        ).pack(pady=(0, 10))

    def _notes_tab(self, parent: tk.Frame, title: str, hint: str) -> None:
        tk.Label(
            parent, text=title, bg=PANEL, fg=TEXT,
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", padx=24, pady=(24, 12))
        entry = tk.Entry(
            parent, bg="#292929", fg=TEXT, insertbackground=TEXT,
            relief="flat", font=("Segoe UI", 11)
        )
        entry.pack(fill="x", padx=24, pady=6, ipady=9)
        entry.insert(0, hint)
        notes = tk.Text(
            parent, bg="#202020", fg=TEXT, insertbackground=TEXT,
            relief="flat", height=12, font=("Segoe UI", 10)
        )
        notes.pack(fill="both", expand=True, padx=24, pady=12)
        ttk.Button(
            parent, text="Add note",
            command=lambda: self._append_note(entry, notes)
        ).pack(anchor="e", padx=24, pady=(0, 20))

    @staticmethod
    def _append_note(entry: tk.Entry, notes: tk.Text) -> None:
        value = entry.get().strip()
        if value:
            notes.insert("end", value + "\n")
            entry.delete(0, "end")

    def _distance_tab(self, parent: tk.Frame) -> None:
        tk.Label(
            parent, text="Manual coordinate distance calculator",
            bg=PANEL, fg=TEXT, font=("Segoe UI", 15, "bold")
        ).pack(anchor="w", padx=24, pady=(24, 14))
        fields = tk.Frame(parent, bg=PANEL)
        fields.pack(anchor="w", padx=24)
        entries: list[tk.Entry] = []
        for label in ("X1", "Y1", "X2", "Y2"):
            tk.Label(fields, text=label, bg=PANEL, fg=MUTED).pack(
                side="left", padx=(0, 5)
            )
            field = tk.Entry(
                fields, width=10, bg="#292929", fg=TEXT,
                insertbackground=TEXT, relief="flat"
            )
            field.pack(side="left", padx=(0, 14), ipady=6)
            entries.append(field)
        result = tk.StringVar(value="Distance: —")
        tk.Label(
            parent, textvariable=result, bg=PANEL, fg=RED,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=24, pady=24)

        def calculate() -> None:
            try:
                x1, y1, x2, y2 = (float(item.get()) for item in entries)
                value = math.hypot(x2 - x1, y2 - y1)
                result.set(f"Distance: {value:.2f} units")
            except ValueError:
                messagebox.showerror("Invalid input", "Enter four valid numbers.")

        ttk.Button(parent, text="Calculate", command=calculate).pack(
            anchor="w", padx=24
        )

    def _updates_tab(self, parent: tk.Frame) -> None:
        tk.Label(
            parent, text="GitHub Releases",
            bg=PANEL, fg=TEXT, font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", padx=24, pady=(24, 10))
        self.update_info = tk.StringVar(
            value=f"Installed version: {CURRENT_VERSION}\nChecking for updates at startup."
        )
        tk.Label(
            parent, textvariable=self.update_info, bg=PANEL, fg=MUTED,
            justify="left", anchor="w"
        ).pack(fill="x", padx=24, pady=8)
        self.update_button = ttk.Button(
            parent, text="Check again", command=self.check_updates_on_startup
        )
        self.update_button.pack(anchor="w", padx=24, pady=12)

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
            self.update_info.set(f"Installed version: {CURRENT_VERSION}\n{error}")
            return
        if not release:
            self.status.set("Application is up to date")
            self.update_info.set(f"Installed version: {CURRENT_VERSION}\nNo newer release found.")
            return
        self.status.set(f"Update available: {release['version']}")
        self.update_info.set(
            f"Installed version: {CURRENT_VERSION}\n"
            f"Latest version: {release['version']}\n\n"
            f"{release['notes'][:1200]}"
        )
        if messagebox.askyesno(
            "Update available",
            f"Version {release['version']} is available. Download and verify it now?"
        ):
            self.status.set("Downloading and verifying update…")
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
        if error:
            self.status.set("Update rejected or download failed")
            messagebox.showerror("Update failed", error)
            return
        self.status.set("Update downloaded and SHA-256 verified")
        messagebox.showinfo(
            "Update ready",
            f"Verified update saved to:\n{path}\n\n"
            "Close UNIKEY and run the installer manually."
        )


if __name__ == "__main__":
    UnikeyApp().mainloop()
