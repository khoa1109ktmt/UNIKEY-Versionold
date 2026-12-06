# UNIKEY Versionold

Windows 10/11 desktop companion application.

## Current scope
- Dark/red desktop interface.
- Player and creature notes entered by the user.
- Distance calculator using manually entered coordinates.
- GitHub Releases update checker with SHA-256 verification.

This project does not read or modify game memory, inject into a game process, bypass anti-cheat, or provide live in-game ESP.

## Requirements
- Python 3.10+
- Windows 10/11 for packaging and running the Windows build.

## Run from source
```bash
python app/main.py
```

## Build
Run `BUILD_EXE_WINDOWS.bat` on Windows. The script creates a PyInstaller one-folder build in `dist/UNIKEY-Versionold/`.

## Releases and updates
Publish a GitHub Release with:
- `UNIKEY-Setup.exe` (installer or replacement package)
- `UNIKEY-Setup.exe.sha256` containing the SHA-256 hex digest of that exact file

The app checks the latest release at startup. A downloaded update is verified and saved locally; the user must close the app and run the installer manually. Do not publish unsigned or untrusted binaries.

For a private repository, set `UNIKEY_GITHUB_TOKEN` in the user's environment. Never hard-code a personal access token in source code or the executable. A public repository does not need a token.

## Configuration
The repository is currently configured in `app/updater.py`. Change `GITHUB_OWNER` and `GITHUB_REPO` only if the repository is renamed.
