# UNIKEY — The Isle Evrima Companion

UNIKEY is a Windows desktop companion for **The Isle: Evrima**.

## Features
- Dark desktop UI with Dashboard, Servers, 500 m Dino Radar, Dino Field Guide, Settings and Updates.
- Launches The Isle through the supported Steam URI (App ID 376210).
- Server-browser guidance using the game's supported in-game browser.
- Local settings stored in the current user's application data directory.
- JSON telemetry import and a top-down 500 m radar for coordinates supplied by a server-approved mod/API/export.
- 3D distance filtering, nearest-first sorting, input validation and unit tests.
- Private GitHub Releases updater with SHA-256 verification.
- Windows one-file GUI executable build through PyInstaller.

## Important: what the radar does and does not do
The radar visualizes coordinate data that the user explicitly imports from an authorized telemetry source. It is a standalone companion visualization. It does **not** discover live dinos by itself, read or write The Isle process memory, inject into the game, reverse engineer private server protocols, bypass anti-cheat, or draw outlines over the game window. No live coordinate API has been verified or bundled, so sample data is only a demonstration.

The in-game server browser remains the authoritative live server directory. UNIKEY does not claim to enumerate every Evrima session through undocumented endpoints.

## Telemetry JSON format
Choose a JSON file from the **DINO RADAR** tab. Coordinates must use the same metre-based local coordinate system and the same origin. The radar uses X/Z for its top-down display and the 3D filter also accounts for Y.

See [examples/authorized_feed.sample.json](examples/authorized_feed.sample.json) for a sample. Replace the sample coordinates with data exported by a source you are authorized to use.

## Run from source
Requires Python 3.10+:
```bash
python -m pip install -r requirements.txt
python app/main.py
```

## Build on Windows
Run `BUILD_EXE_WINDOWS.bat`. Output: `dist/UNIKEY-Setup.exe`.

## Private GitHub updater
The repository is private. To check private releases, create a fine-grained token scoped only to this repository with **Contents: Read-only**, then set `UNIKEY_GITHUB_TOKEN` in the Windows environment. Never embed or commit the token.

## CI and releases
- Pull requests to `main` run Python compilation and unit tests.
- Pushing a `v*` tag triggers the Windows release workflow, which attaches `UNIKEY-Setup.exe` and its SHA-256 sidecar.
- The updater downloads and verifies the file; the user runs it manually.

## Local data
Settings: `%APPDATA%\UNIKEY-Versionold\settings.json` on Windows.
