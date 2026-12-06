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

## Build locally
Run `BUILD_EXE_WINDOWS.bat` on Windows. The script creates `dist/UNIKEY-Setup.exe`.

## Automated Windows releases
The repository now includes GitHub Actions workflows:
- `.github/workflows/ci.yml` validates Python syntax on pushes to `main` and pull requests.
- `.github/workflows/release.yml` builds the Windows executable when a version tag matching `v*` is pushed, then publishes a GitHub Release.

To publish the first release, create and push a tag such as:
```bash
git tag v1.0.0
git push origin v1.0.0
```

The release workflow attaches:
- `UNIKEY-Setup.exe`
- `UNIKEY-Setup.exe.sha256`

The app checks the latest release at startup. A downloaded update is verified and saved locally; the user must close the app and run the downloaded executable manually. SHA-256 detects file corruption or mismatch against the published checksum; it does not independently prove who published the release.

For a private repository, set `UNIKEY_GITHUB_TOKEN` in the user's environment. Never hard-code a personal access token in source code or the executable. A public repository does not need a token.

## Configuration
The repository is configured in `app/updater.py`. Change `GITHUB_OWNER` and `GITHUB_REPO` only if the repository is renamed.
