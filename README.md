# UNIKEY Versionold

Windows 10/11 desktop companion application.

## Features
- Dark/red desktop interface.
- Player and creature notes entered by the user, saved locally on this computer.
- Distance calculator using manually entered coordinates.
- GitHub Releases update checker with SHA-256 verification.
- GitHub Actions validation and automated Windows release builds.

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

## Private repository update access
This repository is Private. The desktop app cannot use the GitHub connection from ChatGPT; it needs a token supplied by the person running the app.

1. Create a fine-grained Personal Access Token in GitHub Settings.
2. Restrict repository access to `UNIKEY-Versionold`.
3. Grant only **Contents: Read-only** permission.
4. On Windows, set the environment variable `UNIKEY_GITHUB_TOKEN` to that token, then restart UNIKEY.

Never commit the token, paste it into source code, or send it in chat. Anyone who does not have access to this private repository cannot download its private releases through the updater.

## Automated Windows releases
The repository includes:
- `.github/workflows/ci.yml`: compiles Python files and runs unit tests on pushes to `main` and pull requests.
- `.github/workflows/release.yml`: builds the Windows executable when a version tag matching `v*` is pushed, then publishes a GitHub Release.

To publish the first release, create and push a tag from a local clone:
```bash
git tag v1.0.0
git push origin v1.0.0
```

The release workflow attaches:
- `UNIKEY-Setup.exe`
- `UNIKEY-Setup.exe.sha256`

The app checks the latest release at startup. A downloaded update is verified and saved locally; the user must close UNIKEY and run the downloaded executable manually. SHA-256 detects a mismatch against the published checksum; it does not independently prove who published the release.

## Local data
Notes are stored in:
`%APPDATA%\UNIKEY-Versionold\notes.json`

## Configuration
The repository is configured in `app/updater.py`. Change `GITHUB_OWNER` and `GITHUB_REPO` only if the repository is renamed.
