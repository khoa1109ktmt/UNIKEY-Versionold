from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from game import launch_the_isle, open_evrima_server_browser
from settings import load_settings, save_settings
from updater import CURRENT_VERSION, UpdateError, check_latest_release, download_verified_update

BG, PANEL, FIELD = "#101114", "#1a1c21", "#24272e"
RED, TEXT, MUTED = "#e12d39", "#f4f4f5", "#a1a1aa"


class UnikeyApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("UNIKEY | The Isle Evrima Companion")
        self.geometry("1040x720")
        self.minsize(900, 620)
        self.configure(bg=BG)
        self.settings = load_settings()
        self._style()
        self._build()
        self.after(900, self.check_updates)

    def _style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=MUTED,
                        padding=(18, 11), font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", RED)],
                  foreground=[("selected", TEXT)])
        style.configure("TButton", background=RED, foreground=TEXT, padding=(13, 9),
                        borderwidth=0, font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#b9212b")])
        style.configure("TCheckbutton", background=PANEL, foreground=TEXT)
        style.configure("TEntry", fieldbackground=FIELD, foreground=TEXT)

    def _build(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 12))
        tk.Label(header, text="UNIKEY", bg=BG, fg=RED,
                 font=("Segoe UI", 30, "bold")).pack(side="left")
        tk.Label(header, text="THE ISLE / EVRIMA COMPANION",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10, "bold")).pack(
                     side="left", padx=16, pady=(14, 0))
        self.status = tk.StringVar(value="Ready")
        tk.Label(header, textvariable=self.status, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right", pady=(14, 0))

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=28, pady=(4, 18))
        for title, builder in (
            ("DASHBOARD", self._dashboard),
            ("SERVERS", self._servers),
            ("DINO FIELD GUIDE", self._field_guide),
            ("SETTINGS", self._settings),
            ("UPDATES", self._updates),
        ):
            page = tk.Frame(notebook, bg=PANEL)
            notebook.add(page, text=title)
            builder(page)

        tk.Label(self, text="Standalone companion • no game-process access or anti-cheat modification",
                 bg=BG, fg="#686b74", font=("Segoe UI", 8, "bold")).pack(
                     anchor="w", padx=30, pady=(0, 14))

    def _heading(self, parent: tk.Frame, title: str, subtitle: str) -> None:
        tk.Label(parent, text=title, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w", padx=26, pady=(25, 5))
        tk.Label(parent, text=subtitle, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9), wraplength=900, justify="left").pack(
                     anchor="w", padx=26, pady=(0, 18))

    def _dashboard(self, page: tk.Frame) -> None:
        self._heading(page, "Welcome to UNIKEY",
                      "A desktop companion for The Isle: Evrima. Launch the game, open its live server browser, and keep your own play settings in one place.")
        cards = tk.Frame(page, bg=PANEL)
        cards.pack(fill="x", padx=26, pady=6)
        self._metric(cards, "GAME", "The Isle · Steam App 376210", 0)
        self._metric(cards, "BUILD", f"UNIKEY {CURRENT_VERSION}", 1)
        self._metric(cards, "MODE", "Evrima", 2)
        ttk.Button(page, text="LAUNCH THE ISLE", command=self._launch).pack(
            anchor="w", padx=26, pady=(24, 10))
        ttk.Button(page, text="OPEN SERVER BROWSER GUIDE",
                   command=open_evrima_server_browser).pack(anchor="w", padx=26)

    def _metric(self, parent: tk.Frame, label: str, value: str, column: int) -> None:
        card = tk.Frame(parent, bg=FIELD, padx=16, pady=15)
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 10, 0))
        parent.grid_columnconfigure(column, weight=1)
        tk.Label(card, text=label, bg=FIELD, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(card, text=value, bg=FIELD, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(5, 0))

    def _servers(self, page: tk.Frame) -> None:
        self._heading(page, "Evrima Server Access",
                      "The in-game server browser is the authoritative live directory. UNIKEY opens the supported game/browser flow instead of relying on undocumented endpoints or fabricated server data.")
        ttk.Button(page, text="LAUNCH GAME", command=self._launch).pack(
            anchor="w", padx=26, pady=(0, 10))
        ttk.Button(page, text="OPEN SERVER BROWSER HELP",
                   command=open_evrima_server_browser).pack(anchor="w", padx=26)
        tk.Label(page, text="How to find a server", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=26, pady=(28, 8))
        steps = ("1. Start The Isle from Steam and choose the Evrima branch.\n"
                 "2. Open the in-game server browser.\n"
                 "3. Choose Official or Unofficial, then search by server name.\n"
                 "4. Join from the game's own server list.")
        tk.Label(page, text=steps, bg=FIELD, fg=TEXT, justify="left",
                 padx=16, pady=16, font=("Segoe UI", 10)).pack(
                     fill="x", padx=26)
        tk.Label(page, text="A third-party list is not guaranteed to include every EOS-backed session.",
                 bg=PANEL, fg=MUTED, wraplength=850, font=("Segoe UI", 9)).pack(
                     anchor="w", padx=26, pady=14)

    def _field_guide(self, page: tk.Frame) -> None:
        self._heading(page, "Dino Field Guide",
                      "Quick reference notes for planning encounters. This is a static companion reference, not a live ESP overlay and does not read game memory.")
        columns = ("Dinosaur", "Role", "Field note")
        rows = (
            ("Tyrannosaurus", "Apex carnivore", "Powerful head-on threat; manage stamina and positioning."),
            ("Deinosuchus", "Ambush predator", "Treat water edges and river crossings with caution."),
            ("Stegosaurus", "Defensive herbivore", "Keep clear of the tail and avoid predictable approaches."),
            ("Tenontosaurus", "Defensive herbivore", "Watch its counterattack range and stamina."),
            ("Pteranodon", "Aerial scout", "Use terrain and cover when moving through exposed areas."),
        )
        table = ttk.Treeview(page, columns=columns, show="headings", height=10)
        for col, width in zip(columns, (190, 170, 520)):
            table.heading(col, text=col)
            table.column(col, width=width, anchor="w")
        for row in rows:
            table.insert("", "end", values=row)
        table.pack(fill="both", expand=True, padx=26, pady=(0, 24))

    def _settings(self, page: tk.Frame) -> None:
        self._heading(page, "Companion Settings",
                      "Settings are stored locally in your Windows user profile.")
        self.launch_var = tk.BooleanVar(value=self.settings.get("confirm_launch", True))
        ttk.Checkbutton(page, text="Ask before launching The Isle",
                        variable=self.launch_var).pack(anchor="w", padx=28, pady=8)
        ttk.Button(page, text="SAVE SETTINGS", command=self._save_settings).pack(
            anchor="w", padx=26, pady=18)
        tk.Label(page, text="No process injection, memory scanning, automated attacks, or anti-cheat bypass.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=28)

    def _save_settings(self) -> None:
        self.settings["confirm_launch"] = bool(self.launch_var.get())
        save_settings(self.settings)
        messagebox.showinfo("Settings", "Settings saved.")

    def _launch(self) -> None:
        if self.settings.get("confirm_launch", True) and not messagebox.askyesno(
                "Launch The Isle", "Open The Isle through Steam?"):
            return
        try:
            launch_the_isle()
            self.status.set("Steam launch requested")
        except RuntimeError as exc:
            messagebox.showerror("Launch failed", str(exc))

    def _updates(self, page: tk.Frame) -> None:
        self._heading(page, "Update Center",
                      "Checks the configured private GitHub repository for a published release.")
        self.update_text = tk.StringVar(value=f"Installed version: {CURRENT_VERSION}\nWaiting for update check…")
        tk.Label(page, textvariable=self.update_text, bg=FIELD, fg=TEXT,
                 justify="left", anchor="nw", padx=16, pady=16,
                 wraplength=850, font=("Segoe UI", 10)).pack(fill="x", padx=26)
        self.update_button = ttk.Button(page, text="CHECK FOR UPDATES", command=self.check_updates)
        self.update_button.pack(anchor="w", padx=26, pady=16)

    def check_updates(self) -> None:
        self.update_button.configure(state="disabled")
        threading.Thread(target=self._update_worker, daemon=True).start()

    def _update_worker(self) -> None:
        try:
            release = check_latest_release()
            self.after(0, self._update_result, release, None)
        except UpdateError as exc:
            self.after(0, self._update_result, None, str(exc))

    def _update_result(self, release: dict | None, error: str | None) -> None:
        self.update_button.configure(state="normal")
        if error:
            self.update_text.set(f"Installed version: {CURRENT_VERSION}\nUpdate check unavailable: {error}")
            return
        if not release:
            self.update_text.set(f"Installed version: {CURRENT_VERSION}\nYou are up to date.")
            return
        self.update_text.set(f"Installed: {CURRENT_VERSION}\nAvailable: {release['version']}\n\n{release['notes'][:1200]}")
        if messagebox.askyesno("Update available", f"Download version {release['version']}?"):
            threading.Thread(target=self._download_worker, args=(release,), daemon=True).start()

    def _download_worker(self, release: dict) -> None:
        try:
            path = download_verified_update(release)
            self.after(0, lambda: messagebox.showinfo(
                "Update ready", f"Verified installer saved to:\n{path}\nRun it manually after closing UNIKEY."))
        except UpdateError as exc:
            self.after(0, lambda: messagebox.showerror("Update failed", str(exc)))


if __name__ == "__main__":
    UnikeyApp().mainloop()
