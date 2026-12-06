"""GitHub Releases updater with SHA-256 verification.

Updates are downloaded to the user's Downloads folder. The app does not
silently execute or replace itself; the user launches the verified installer.
"""
from __future__ import annotations

import hashlib
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

GITHUB_OWNER = "khoa1109ktmt"
GITHUB_REPO = "UNIKEY-Versionold"
CURRENT_VERSION = "1.0.0"
ASSET_NAME = "UNIKEY-Setup.exe"
TIMEOUT_SECONDS = 20


class UpdateError(RuntimeError):
    """Raised when release metadata or update verification fails."""


def _headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "UNIKEY-Versionold-Updater",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    # Optional for private repositories. Keep tokens outside source code.
    token = os.environ.get("UNIKEY_GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _version_tuple(value: str) -> tuple[int, ...]:
    match = re.match(r"^v?(\d+(?:\.\d+){1,3})", value.strip())
    if not match:
        raise UpdateError(f"Invalid version string: {value}")
    return tuple(int(part) for part in match.group(1).split("."))


def _get_json(url: str) -> dict[str, Any]:
    request = urllib.request.Request(url, headers=_headers())
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            import json
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise UpdateError("No published GitHub Release was found.") from exc
        if exc.code in (401, 403):
            raise UpdateError(
                "GitHub denied access. Check repository visibility and "
                "UNIKEY_GITHUB_TOKEN if the repository is private."
            ) from exc
        raise UpdateError(f"GitHub request failed: HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise UpdateError(f"Could not reach GitHub: {exc}") from exc
    except ValueError as exc:
        raise UpdateError("GitHub returned invalid release metadata.") from exc
    if not isinstance(data, dict):
        raise UpdateError("Unexpected GitHub response.")
    return data


def check_latest_release() -> dict[str, Any] | None:
    """Return release metadata if a newer version exists, else None."""
    url = (
        f"https://api.github.com/repos/{GITHUB_OWNER}/"
        f"{GITHUB_REPO}/releases/latest"
    )
    release = _get_json(url)
    tag = str(release.get("tag_name", "")).strip()
    if not tag:
        raise UpdateError("The latest release has no version tag.")
    if _version_tuple(tag) <= _version_tuple(CURRENT_VERSION):
        return None

    assets = release.get("assets", [])
    by_name = {
        item.get("name"): item
        for item in assets
        if isinstance(item, dict) and item.get("name")
    }
    installer = by_name.get(ASSET_NAME)
    checksum = by_name.get(f"{ASSET_NAME}.sha256")
    if not installer or not checksum:
        raise UpdateError(
            f"Release {tag} must include {ASSET_NAME} and "
            f"{ASSET_NAME}.sha256."
        )
    return {
        "version": tag,
        "name": release.get("name") or tag,
        "notes": release.get("body") or "No release notes.",
        "html_url": release.get("html_url", ""),
        "installer_url": installer.get("browser_download_url"),
        "checksum_url": checksum.get("browser_download_url"),
    }


def _download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers=_headers())
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            with destination.open("wb") as output:
                while True:
                    chunk = response.read(1024 * 128)
                    if not chunk:
                        break
                    output.write(chunk)
    except Exception:
        destination.unlink(missing_ok=True)
        raise


def download_verified_update(release: dict[str, Any]) -> Path:
    """Download release installer and verify its SHA-256 sidecar."""
    downloads = Path.home() / "Downloads" / "UNIKEY-Updates"
    downloads.mkdir(parents=True, exist_ok=True)
    target = downloads / ASSET_NAME
    temporary = downloads / f"{ASSET_NAME}.part"
    checksum_file = downloads / f"{ASSET_NAME}.sha256"

    try:
        _download(str(release["checksum_url"]), checksum_file)
        checksum_text = checksum_file.read_text(encoding="utf-8").strip()
        expected_match = re.search(r"\b([a-fA-F0-9]{64})\b", checksum_text)
        if not expected_match:
            raise UpdateError("The release checksum file is malformed.")
        expected = expected_match.group(1).lower()

        _download(str(release["installer_url"]), temporary)
        digest = hashlib.sha256()
        with temporary.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest().lower() != expected:
            raise UpdateError("SHA-256 verification failed; update rejected.")

        os.replace(temporary, target)
        return target
    except UpdateError:
        temporary.unlink(missing_ok=True)
        raise
    except Exception as exc:
        temporary.unlink(missing_ok=True)
        raise UpdateError(f"Update download failed: {exc}") from exc
    finally:
        checksum_file.unlink(missing_ok=True)
