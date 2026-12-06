from __future__ import annotations

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from esp import filter_dinos_within_radius, load_dino_feed
from game import launch_the_isle, open_evrima_server_browser
from settings import load_settings, save_settings
from updater import CURRENT_VERSION, UpdateError, check_latest_release, download_verified_update

BG, PANEL, FIELD = "#101114", "#1a1c21", "#24272e"
RED, TEXT, MUTED = "#e12d39", "#f4f4f5", "#a1a1aa"


class UnikeyApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("UNIKEY | The Isle Evrima Companion")
        self.geometry("1100x780")
        self.minsize(940, 660)
        self.configure(bg=BG)
        self.settings = load_settings()
        self.feed_origin = (0.0, 0.0, 0.0)
        self.feed_dinos = []
        self.feed_path = ""
        self._style()
        self._build()
        self.after(900, self.check_updates)

    def _style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=MUTED,
                        padding=(16, 10), font=("Segoe UI", 9, "bold"))
        style.map("TNotebook.Tab", background=[("selected", RED)],
                  foreground=[("selected", TEXT)])
        style.configure("TButton", background=RED, foreground=TEXT, padding=(12, 8),
                        borderwidth=0, font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#b9212b")])
        style.configure("TCheckbutton", background=PANEL, foreground=TEXT)
        style.configure("TEntry", fieldbackground=FIELD, foreground=TEXT)

    def _build(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(18, 10))
        tk.Label(header, text="UNIKEY", bg=BG, fg=RED,
                 font=("Segoe UI", 28, "bold")).pack(side="left")
        tk.Label(header, text="THE ISLE / EVRIMA COMPANION",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(
                     side="left", padx=14, pady=(12, 0))
        self.status = tk.StringVar(value="Ready")
        tk.Label(header, textvariable=self.status, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right", pady=(12, 0))

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=24, pady=(4, 14))
        for title, builder in (
            ("DASHBOARD", self._dashboard),
            ("SERVERS", self._servers),
            ("DINO RADAR", self._radar),
            ("DINO FIELD GUIDE", self._field_guide),
            ("SETTINGS", self._settings),
            ("UPDATES", self._updates),
        ):
            page = tk.Frame(notebook, bg=PANEL)
            notebook.add(page, text=title)
            builder(page)

        tk.Label(self, text="Standalone companion • telemetry visualization requires an authorized data export",
                 bg=BG, fg="#777984", font=("Segoe UI", 8, "bold")).pack(
                     anchor="w", padx=26, pady=(0, 10))

    def _heading(self, parent: tk.Frame, title: str, subtitle: str) -> None:
        tk.Label(parent, text=title, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=24, pady=(20, 5))
        tk.Label(parent, text=subtitle, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9), wraplength=950, justify="left").pack(
                     anchor="w", padx=24, pady=(0, 14))

    def _dashboard(self, page: tk.Frame) -> None:
        self._heading(page, "Welcome to UNIKEY",
                      "Desktop companion for The Isle: Evrima. Launch the game, access its server browser, consult the field guide and visualize authorized dino telemetry.")
        cards = tk.Frame(page, bg=PANEL)
        cards.pack(fill="x", padx=24, pady=6)
        self._metric(cards, "GAME", "The Isle · Steam App 376210", 0)
        self._metric(cards, "BUILD", f"UNIKEY {CURRENT_VERSION}", 1)
        self._metric(cards, "RADAR RANGE", "500 metres", 2)
        ttk.Button(page, text="LAUNCH THE ISLE", command=self._launch).pack(
            anchor="w", padx=24, pady=(22, 10))
        ttk.Button(page, text="OPEN SERVER BROWSER GUIDE",
                   command=open_evrima_server_browser).pack(anchor="w", padx=24)

    def _metric(self, parent: tk.Frame, label: str, value: str, column: int) -> None:
        card = tk.Frame(parent, bg=FIELD, padx=15, pady=14)
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 9, 0))
        parent.grid_columnconfigure(column, weight=1)
        tk.Label(card, text=label, bg=FIELD, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(card, text=value, bg=FIELD, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(5, 0))

    def _servers(self, page: tk.Frame) -> None:
        self._heading(page, "Evrima Server Access",
                      "The in-game server browser is the authoritative live directory. UNIKEY uses the supported game flow rather than undocumented endpoints or fabricated server data.")
        ttk.Button(page, text="LAUNCH GAME", command=self._launch).pack(
            anchor="w", padx=24, pady=(0, 10))
        ttk.Button(page, text="OPEN SERVER BROWSER HELP",
                   command=open_evrima_server_browser).pack(anchor="w", padx=24)
        tk.Label(page, text="How to find a server", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=24, pady=(26, 8))
        steps = ("1. Start The Isle from Steam and choose the Evrima branch.\n"
                 "2. Open the in-game server browser.\n"
                 "3. Choose Official or Unofficial, then search by server name.\n"
                 "4. Join from the game's own server list.")
        tk.Label(page, text=steps, bg=FIELD, fg=TEXT, justify="left",
                 padx=16, pady=16, font=("Segoe UI", 10)).pack(fill="x", padx=24)

    def _radar(self, page: tk.Frame) -> None:
        self._heading(page, "500 m Dino Radar",
                      "Loads a JSON coordinate export from a server-approved mod/API. This is a standalone top-down radar, not an in-game wallhack: it does not discover entities or read The Isle process memory.")
        controls = tk.Frame(page, bg=PANEL)
        controls.pack(fill="x", padx=24, pady=(0, 10))
        ttk.Button(controls, text="LOAD AUTHORIZED JSON FEED",
                   command=self._load_feed).pack(side="left")
        self.radius_var = tk.StringVar(value="500")
        tk.Label(controls, text="  Radius (m)", bg=PANEL, fg=MUTED).pack(side="left")
        tk.Entry(controls, textvariable=self.radius_var, width=8,
                 bg=FIELD, fg=TEXT, insertbackground=TEXT, relief="flat").pack(side="left", padx=6)
        ttk.Button(controls, text="APPLY", command=self._draw_radar).pack(side="left", padx=6)
        self.radar_info = tk.StringVar(value="No telemetry loaded. Use the sample JSON in examples/authorized_feed.sample.json.")
        tk.Label(page, textvariable=self.radar_info, bg=FIELD, fg=MUTED,
                 anchor="w", padx=12, pady=9, wraplength=900).pack(fill="x", padx=24, pady=(0, 10))
        self.radar_canvas = tk.Canvas(page, bg="#0c0e12", highlightthickness=0, height=390)
        self.radar_canvas.pack(fill="both", expand=True, padx=24, pady=(0, 18))
        self.radar_canvas.bind("<Configure>", lambda _event: self._draw_radar())
        self._draw_radar()

    def _load_feed(self) -> None:
        path = filedialog.askopenfilename(
            title="Select authorized dino telemetry JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            self.feed_origin, self.feed_dinos = load_dino_feed(path)
        except ValueError as exc:
            messagebox.showerror("Invalid telemetry feed", str(exc))
            return
        self.feed_path = path
        self.radar_info.set(f"Loaded {len(self.feed_dinos)} telemetry records from {path}")
        self._draw_radar()

    def _draw_radar(self) -> None:
        canvas = getattr(self, "radar_canvas", None)
        if canvas is None:
            return
        canvas.delete("all")
        width = max(canvas.winfo_width(), 400)
        height = max(canvas.winfo_height(), 300)
        cx, cy = width / 2, height / 2
        radius_px = min(width, height) * 0.40
        try:
            radius_m = float(self.radius_var.get())
            if not (radius_m > 0 and radius_m < float("inf")):
                raise ValueError
        except ValueError:
            self.radar_info.set("Radius must be a positive finite number.")
            return
        for fraction in (1.0, 0.5, 0.25):
            r = radius_px * fraction
            canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#343943")
            canvas.create_text(cx+5, cy-r+10, text=f"{radius_m*fraction:.0f} m",
                               fill="#737987", font=("Segoe UI", 8))
        canvas.create_line(cx-radius_px, cy, cx+radius_px, cy, fill="#343943")
        canvas.create_line(cx, cy-radius_px, cx, cy+radius_px, fill="#343943")
        canvas.create_oval(cx-5, cy-5, cx+5, cy+5, fill="#e12d39", outline="")
        canvas.create_text(cx+12, cy+12, text="YOU", fill="#f4f4f5", anchor="nw",
                           font=("Segoe UI", 8, "bold"))
        if not self.feed_dinos:
            empty_message = ("No dino records in the selected feed."
                             if self.feed_path else "WAITING FOR AUTHORIZED TELEMETRY")
            canvas.create_text(cx, cy-radius_px-20, text=empty_message,
                               fill="#a1a1aa", font=("Segoe UI", 9, "bold"))
            return
        nearby = filter_dinos_within_radius(self.feed_dinos, self.feed_origin, radius_m)
        scale = radius_px / radius_m
        for dino, distance in nearby:
            px = cx + (dino.x - self.feed_origin[0]) * scale
            py = cy - (dino.z - self.feed_origin[2]) * scale
            canvas.create_rectangle(px-5, py-5, px+5, py+5,
                                    outline="#54d6a0", width=2)
            canvas.create_text(px+9, py-8, text=f"{dino.species} • {distance:.0f}m",
                               fill="#d7f8e9", anchor="w", font=("Segoe UI", 8))
        self.radar_info.set(
            f"{len(nearby)} dino(s) within {radius_m:.0f} m • {len(self.feed_dinos)} total records • "
            f"Origin: {self.feed_origin} • {self.feed_path or 'sample data'}"
        )

    def _field_guide(self, page: tk.Frame) -> None:
        self._heading(page, "Dino Field Guide",
                      "Quick reference notes for planning encounters. Entries are static reference information.")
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
        table.pack(fill="both", expand=True, padx=24, pady=(0, 20))

    def _settings(self, page: tk.Frame) -> None:
        self._heading(page, "Companion Settings",
                      "Settings are stored locally in your Windows user profile.")
        self.launch_var = tk.BooleanVar(value=self.settings.get("confirm_launch", True))
        ttk.Checkbutton(page, text="Ask before launching The Isle",
                        variable=self.launch_var).pack(anchor="w", padx=26, pady=8)
        ttk.Button(page, text="SAVE SETTINGS", command=self._save_settings).pack(
            anchor="w", padx=24, pady=16)
        tk.Label(page, text="No process injection, memory scanning, automated attacks, or anti-cheat bypass.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=26)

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
                 wraplength=850, font=("Segoe UI", 10)).pack(fill="x", padx=24)
        self.update_button = ttk.Button(page, text="CHECK FOR UPDATES", command=self.check_updates)
        self.update_button.pack(anchor="w", padx=24, pady=16)

    def check_updates(self) -> None:
        self.update_button.configure(state="disabled")
        threading.Thread(target=self._update_worker, daemon=True).start()

    def _update_worker(self) -> None:
        try:
            release = check_latest_release()
            self.after(0, self._update_result, release, None)
        except UpdateError as exc:
            self.after(0, self._update_result, None, str(exc))
        except Exception as exc:
            self.after(0, self._update_result, None, f"Unexpected update error: {exc}")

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
