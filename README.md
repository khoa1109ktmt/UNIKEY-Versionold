# UNIKEY — The Isle Evrima Companion

UNIKEY is a Windows desktop companion for **The Isle: Evrima**.

## Rebuilt project scope
- Dark desktop interface with Dashboard, Servers, Dino Field Guide, Settings and Updates.
- Launches The Isle through its supported Steam URI (App ID 376210).
- Opens the game's supported server-browser help and explains how to use the in-game Official/Unofficial filters.
- Saves local companion settings under the current user's application data directory.
- Checks private GitHub Releases and verifies downloaded installer SHA-256.
- Builds a Windows one-file GUI executable with PyInstaller.

## Server discovery limitation
The in-game server browser is the authoritative live server directory. UNIKEY does not claim to enumerate all Evrima sessions because a stable, documented public endpoint for the complete EOS-backed player-facing server list has not been verified here. It will not fabricate server results or scrape undocumented private endpoints.

## ESP data prototype\n- `app/esp.py` provides a tested 3D, 500-metre radius filter for dino coordinates supplied by an explicitly authorized telemetry/mod/API source.\n- This is a data-processing component only: it does not acquire live game coordinates, draw an in-game outline, or claim to be a functioning live ESP without such a permitted source.\n\n## Multiplayer integrity boundary
This companion does not inject into The Isle, read or write game memory, bypass anti-cheat, draw live player/dinosaur ESP, or automate aiming/attacks. The Dino Field Guide is reference information only.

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
- Pushes and pull requests run Python compilation and unit tests.
- Pushing a `v*` tag triggers the Windows release workflow, which attaches `UNIKEY-Setup.exe` and its SHA-256 sidecar.
- The updater downloads and verifies the file; the user runs the installer manually.

## Local data
Settings: `%APPDATA%\UNIKEY-Versionold\settings.json` on Windows.
