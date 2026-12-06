from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from server_browser import (
    add_favorite,
    load_favorites,
    remove_favorite,
    launch_the_isle,
    open_server_browser_help,
    ServerBrowserError,
)
from updater import CURRENT_VERSION, UpdateError, check_latest_release, download_verified_update

BG = "#101114"
PANEL = "#1a1c21"
FIELD = "#24272e"
RED = "#e12d39"
TEXT = "#f4f4f5"
MUTED = "#a1a1aa"


class UnikeyApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("UNIKEY Evrima Companion")
        self.geometry("1020x700")
        self.minsize(860, 600)
        self.configure(bg=BG)
        self.favorites = load_favorites()
        self._style()
        self._build()
        self._refresh_favorites()
        self.after(800, self.check_updates_on_startup)

    def _style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=MUTED,
                        padding=(20, 12), font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", RED)],
                  foreground=[("selected", TEXT)])
        style.configure("TButton", background=RED, foreground=TEXT,
                        padding=(14, 9), borderwidth=0,
                        font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#b9212b")])
        style.configure("TEntry", fieldbackground=FIELD, foreground=TEXT)

    def _build(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 10))
        tk.Label(header, text="UNIKEY", bg=BG, fg=RED,
                 font=("Segoe UI", 29, "bold")).pack(side="left")
        tk.Label(header, text=f"EVRIMA COMPANION / {CURRENT_VERSION}",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10, "bold")).pack(
                     side="left", padx=16, pady=(13, 0))
        self.status = tk.StringVar(value="Ready")
        tk.Label(header, textvariable=self.status, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right", pady=(13, 0))

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=28, pady=(8, 18))
        server_tab = tk.Frame(tabs, bg=PANEL)
        tabs.add(server_tab, text="SERVER BROWSER")
        self._server_tab(server_tab)
        game_tab = tk.Frame(tabs, bg=PANEL)
        tabs.add(game_tab, text="GAME")
        self._game_tab(game_tab)
        updates = tk.Frame(tabs, bg=PANEL)
        tabs.add(updates, text="UPDATES")
        self._updates_tab(updates)

        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=30, pady=(0, 14))
        tk.Label(footer, text="EVRIMA SERVER FAVORITES • STEAM LAUNCHER • NO GAME PROCESS ACCESS",
                 bg=BG, fg="#686b74", font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Label(footer, text="Windows 10 / 11", bg=BG, fg="#686b74",
                 font=("Segoe UI", 8)).pack(side="right")

    def _server_tab(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Evrima Server Hub", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=26, pady=(24, 5))
        tk.Label(parent,
                 text="Open the game's own EOS-backed browser to discover current Official and Unofficial servers.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9), wraplength=850,
                 justify="left").pack(anchor="w", padx=26, pady=(0, 16))

        actions = tk.Frame(parent, bg=PANEL)
        actions.pack(anchor="w", padx=26, pady=(0, 20))
        ttk.Button(actions, text="LAUNCH THE ISLE", command=self._launch_game).pack(side="left", padx=(0, 10))
        ttk.Button(actions, text="SERVER BROWSER HELP", command=open_server_browser_help).pack(side="left")

        tk.Label(parent, text="SAVED SERVER NAMES", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=26, pady=(0, 8))
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", padx=26)
        self.server_name = tk.Entry(row, bg=FIELD, fg=TEXT, insertbackground=TEXT,
                                    relief="flat", font=("Segoe UI", 11))
        self.server_name.pack(side="left", fill="x", expand=True, ipady=9, padx=(0, 10))
        self.server_name.bind("<Return>", lambda _event: self._add_server())
        ttk.Button(row, text="ADD NAME", command=self._add_server).pack(side="left")

        list_frame = tk.Frame(parent, bg=FIELD)
        list_frame.pack(fill="both", expand=True, padx=26, pady=16)
        self.server_list = tk.Listbox(list_frame, bg=FIELD, fg=TEXT,
                                      selectbackground=RED, selectforeground=TEXT,
                                      relief="flat", font=("Segoe UI", 10),
                                      activestyle="none", height=10)
        self.server_list.pack(side="left", fill="both", expand=True, padx=12, pady=12)
        scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.server_list.yview)
        scroll.pack(side="right", fill="y")
        self.server_list.configure(yscrollcommand=scroll.set)

        controls = tk.Frame(parent, bg=PANEL)
        controls.pack(anchor="w", padx=26, pady=(0, 18))
        ttk.Button(controls, text="REMOVE SELECTED", command=self._remove_server).pack(side="left")

        note = ("Important: this build does not scrape undocumented endpoints or claim to list every server. "
                "The Isle's in-game browser remains the authoritative live list; use Session Filter "
                "to switch between Official and Unofficial, then search by server name.")
        tk.Label(parent, text=note, bg=PANEL, fg=MUTED, wraplength=900,
                 justify="left", font=("Segoe UI", 9)).pack(anchor="w", padx=26, pady=(0, 18))

    def _game_tab(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Game Integration", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=26, pady=(25, 8))
        tk.Label(parent,
                 text="UNIKEY starts The Isle through Steam. Server selection and connection are completed in the game's supported server browser.",
                 bg=PANEL, fg=MUTED, wraplength=850, justify="left",
                 font=("Segoe UI", 10)).pack(anchor="w", padx=26, pady=(0, 18))
        ttk.Button(parent, text="OPEN THE ISLE IN STEAM", command=self._launch_game).pack(anchor="w", padx=26)
        tk.Label(parent, text="Steam App ID: 376210  •  Branch: Evrima Public",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=26, pady=18)

    def _updates_tab(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Update Center", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=26, pady=(25, 8))
        tk.Label(parent, text="Checks the private GitHub repository for a newer verified release.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=26, pady=(0, 18))
        self.update_info = tk.StringVar(value=f"Installed version: {CURRENT_VERSION}\nStatus: Waiting for check")
        tk.Label(parent, textvariable=self.update_info, bg=FIELD, fg=TEXT,
                 justify="left", anchor="nw", padx=14, pady=14,
                 font=("Segoe UI", 10), wraplength=820).pack(fill="x", padx=26, pady=(0, 14))
        self.update_button = ttk.Button(parent, text="CHECK FOR UPDATES",
                                         command=self.check_updates_on_startup)
        self.update_button.pack(anchor="w", padx=26)

    def _launch_game(self) -> None:
        try:
            launch_the_isle()
            self.status.set("Steam launch request sent")
        except ServerBrowserError as exc:
            messagebox.showerror("Could not launch The Isle", str(exc))

    def _add_server(self) -> None:
        name = self.server_name.get().strip()
        try:
            self.favorites = add_favorite(name)
            self.server_name.delete(0, "end")
            self._refresh_favorites()
        except ServerBrowserError as exc:
            messagebox.showerror("Invalid server name", str(exc))

    def _remove_server(self) -> None:
        selection = self.server_list.curselection()
        if not selection:
            return
        name = self.server_list.get(selection[0])
        self.favorites = remove_favorite(name)
        self._refresh_favorites()

    def _refresh_favorites(self) -> None:
        self.server_list.delete(0, "end")
        for name in self.favorites:
            self.server_list.insert("end", name)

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
            self.update_info.set(f"Installed version: {CURRENT_VERSION}\nStatus: {error}")
            return
        if not release:
            self.status.set("Up to date")
            self.update_info.set(f"Installed version: {CURRENT_VERSION}\nStatus: Latest published version.")
            return
        self.status.set(f"Update available: {release['version']}")
        self.update_info.set(f"Installed version: {CURRENT_VERSION}\nLatest version: {release['version']}\n\n{release['notes'][:1600]}")
        if messagebox.askyesno("Update available",
                               f"Version {release['version']} is available. Download and verify it now?"):
            self.status.set("Downloading and verifying update…")
            self.update_button.configure(state="disabled")
            threading.Thread(target=self._download_worker, args=(release,), daemon=True).start()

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
        messagebox.showinfo("Update ready",
                            f"Verified update saved to:\n{path}\n\nClose UNIKEY and run it manually.")


if __name__ == "__main__":
    UnikeyApp().mainloop()
