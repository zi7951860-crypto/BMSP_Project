"""Download MIT-BIH Arrhythmia Database 1.0.0 records and verify SHA-256."""
from __future__ import annotations

import hashlib
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .paths import data_dir as default_data_dir
from .splits import NON_PACED_RECORDS

BASE_URL = "https://physionet.org/files/mitdb/1.0.0/"
MANIFEST = "SHA256SUMS.txt"
FILE_SUFFIXES = (".hea", ".dat", ".atr")
DEFAULT_WORKERS = 8


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(path: Path) -> dict[str, str]:
    """Parse PhysioNet SHA256SUMS.txt into {filename: expected_hex}."""
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, name = line.split(None, 1)
        out[name.strip()] = digest.lower()
    return out


def fetch(url: str, dest: Path, timeout: float = 120.0, attempts: int = 3) -> None:
    """Stream url to dest (via a .part file), retrying a few times."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    last_exc: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "bmsp-course-project/0.1"})
            with urllib.request.urlopen(req, timeout=timeout) as resp, tmp.open("wb") as fh:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    fh.write(chunk)
            tmp.replace(dest)
            return
        except Exception as exc:  # noqa: BLE001 - report and retry
            last_exc = exc
            print(f"  attempt {attempt}/{attempts} failed for {url}: {exc}")
            if tmp.exists():
                tmp.unlink()
    raise RuntimeError(f"failed to download {url}") from last_exc


def _one(name: str, dest_dir: Path, manifest: dict[str, str], force: bool) -> tuple[str, str]:
    dest = dest_dir / name
    expected = manifest[name]
    if not force and dest.exists() and sha256_file(dest) == expected:
        return "skipped", name
    fetch(BASE_URL + name, dest)
    actual = sha256_file(dest)
    if actual != expected:
        raise ValueError(f"SHA256 mismatch for {name}: expected {expected}, got {actual}")
    return "downloaded", name


def main(args) -> int:
    dest_dir = Path(getattr(args, "data_dir", None) or default_data_dir())
    force = bool(getattr(args, "force", False))
    workers = int(getattr(args, "workers", DEFAULT_WORKERS) or DEFAULT_WORKERS)
    dest_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = dest_dir / MANIFEST
    if force or not manifest_path.exists():
        print(f"Fetching {MANIFEST} -> {manifest_path}")
        fetch(BASE_URL + MANIFEST, manifest_path)
    manifest = load_manifest(manifest_path)

    wanted = [f"{rec}{suf}" for rec in NON_PACED_RECORDS for suf in FILE_SUFFIXES]
    missing_from_manifest = [name for name in wanted if name not in manifest]
    if missing_from_manifest:
        print(f"ERROR: {len(missing_from_manifest)} files missing from manifest: {missing_from_manifest[:5]}", file=sys.stderr)
        return 1

    counts = {"downloaded": 0, "skipped": 0}
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(_one, name, dest_dir, manifest, force): name for name in wanted}
            for i, fut in enumerate(as_completed(futures), 1):
                status, _name = fut.result()
                counts[status] += 1
                if i % 20 == 0 or i == len(wanted):
                    print(f"  {i}/{len(wanted)} files processed")
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Data dir: {dest_dir}")
    print(f"Records: {len(NON_PACED_RECORDS)}; files expected: {len(wanted)}; downloaded: {counts['downloaded']}; skipped: {counts['skipped']}")
    print(f"Manifest sha256: {sha256_file(manifest_path)}")
    print("SHA-256: every downloaded file matches the official SHA256SUMS.txt")
    return 0
