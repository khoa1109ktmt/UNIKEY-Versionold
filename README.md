# UNIKEY Evrima Companion

Windows 10/11 desktop companion for **The Isle – Evrima**.

## Current features
- Dark/red desktop interface.
- Launch The Isle through Steam (Steam App ID 376210).
- Save and manage a local list of server names to search in-game.
- Open a server-browser guide for Official and Unofficial sessions.
- GitHub Releases update checker with SHA-256 verification.
- GitHub Actions validation and Windows release build.

## Important server-list limitation
The Isle's in-game browser is the authoritative live server list. UNIKEY does not claim to enumerate every server: no stable, documented public endpoint for a complete player-facing Evrima server directory has been verified in this project. The app therefore launches the game and keeps user-entered server-name favorites; select Official or Unofficial and search by name in-game. Some servers may not appear in third-party Steam query browsers.

This app does not read or modify game memory, inject into a game process, bypass anti-cheat, provide live ESP, or automate attacks/aiming.

## Run from source
Python 3.10+:
```bash
python app/main.py
```

## Build on Windows
Run `BUILD_EXE_WINDOWS.bat`. Output: `dist/UNIKEY-Setup.exe`.

## Private repository updates
This repository is Private. The app needs a user-provided read-only GitHub token through `UNIKEY_GITHUB_TOKEN` to access private releases. Create a fine-grained token limited to this repository with **Contents: Read-only**. Never commit or share the token.

## Automated releases
- `.github/workflows/ci.yml` compiles Python and runs unit tests.
- `.github/workflows/release.yml` builds a Windows executable when a `v*` tag is pushed and publishes the EXE plus SHA-256 sidecar.

To publish a release from a local clone:
```bash
git tag v1.0.0
git push origin v1.0.0
```

A downloaded update is verified and saved locally; the user runs it manually. SHA-256 detects file mismatch but does not independently authenticate the publisher.

## Local data
Server-name favorites are stored at:
`%APPDATA%\UNIKEY-Versionold\server_favorites.json`
