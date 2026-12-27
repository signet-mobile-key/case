#!/usr/bin/env python3
"""Package the exact 15 web renders required by the website and write its manifest.

The website's scripts/site_artifacts.py RENDER_MAP defines the stable set of
case render paths. This script validates that every required file exists under
--web-dir, creates a deterministic tar.gz named
`signet-one-case-web.tar.gz` containing exactly those 15 paths at the archive
root, and writes a `web-manifest.json` whose file list/hashes/sizes match the
archive members. It also verifies the archive after writing it.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import mimetypes
import os
import tarfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WEB_DIR = ROOT / "renders" / "web"
DEFAULT_OUT_DIR = ROOT / "dist"
ARCHIVE_NAME = "signet-one-case-web.tar.gz"

# Exact paths expected by esp32_site/scripts/site_artifacts.py RENDER_MAP.
REQUIRED_RENDERS = (
    "hero.webp",
    "part_front_shell.webp",
    "part_back_cover_interior.webp",
    "closeup_display.webp",
    "closeup_usb.webp",
    "closeup_battery.webp",
    "part_esp32.webp",
    "part_screws.webp",
    "rear_34.webp",
    "loops/turntable.webm",
    "loops/turntable.mp4",
    "loops/turntable_poster.webp",
    "loops/exploded.webm",
    "loops/exploded.mp4",
    "loops/exploded_poster.webp",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_required(web_dir: Path) -> list[dict]:
    missing = []
    files = []
    for rel in REQUIRED_RENDERS:
        path = web_dir / rel
        if not path.is_file() or path.stat().st_size == 0:
            missing.append(rel)
            continue
        files.append({
            "path": rel,
            "source": path,
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
            "mediaType": mimetypes.guess_type(rel)[0] or "application/octet-stream",
        })
    if missing:
        raise SystemExit(
            "ERROR: renders/web is missing required website files: " + ", ".join(missing)
        )
    return files


def build_archive(files: list[dict], archive_path: Path) -> None:
    tar_buffer = io.BytesIO()
    with tarfile.open(fileobj=tar_buffer, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for entry in files:
            data = entry["source"].read_bytes()
            if sha256_bytes(data) != entry["sha256"]:
                raise SystemExit(f"ERROR: source changed while packaging: {entry['path']}")
            info = tarfile.TarInfo(name=entry["path"])
            info.size = len(data)
            info.mode = 0o644
            info.mtime = 0
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            tf.addfile(info, io.BytesIO(data))
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    with archive_path.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as gz:
            gz.write(tar_buffer.getvalue())


def verify_archive(archive_path: Path, files: list[dict]) -> None:
    expected = {entry["path"]: entry for entry in files}
    try:
        with tarfile.open(archive_path, "r:gz") as tf:
            members = {m.name: m for m in tf.getmembers() if m.isfile()}
            if set(members) != set(expected):
                extra = sorted(set(members) - set(expected))
                missing = sorted(set(expected) - set(members))
                raise SystemExit(
                    f"ERROR: archive paths mismatch (extra={extra}, missing={missing})"
                )
            for name, member in members.items():
                stream = tf.extractfile(member)
                if stream is None:
                    raise SystemExit(f"ERROR: could not read archive member {name}")
                data = stream.read()
                if len(data) != expected[name]["size"]:
                    raise SystemExit(f"ERROR: archive size mismatch for {name}")
                if sha256_bytes(data) != expected[name]["sha256"]:
                    raise SystemExit(f"ERROR: archive hash mismatch for {name}")
    except tarfile.TarError as exc:
        raise SystemExit(f"ERROR: archive verification failed: {exc}") from None


def build_manifest(web_dir: Path, out_dir: Path, version: str, commit: str | None,
                   repository: str | None) -> tuple[Path, Path]:
    files = read_required(web_dir)
    archive_path = out_dir / ARCHIVE_NAME
    build_archive(files, archive_path)
    verify_archive(archive_path, files)
    manifest_path = out_dir / "web-manifest.json"
    manifest = {
        "schemaVersion": 1,
        "component": "case",
        "name": "Signet One case web renders",
        "version": version,
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "archive": {
            "file": ARCHIVE_NAME,
            "size": archive_path.stat().st_size,
            "sha256": sha256_file(archive_path),
        },
        "files": [
            {
                "path": entry["path"],
                "size": entry["size"],
                "sha256": entry["sha256"],
                "mediaType": entry["mediaType"],
            }
            for entry in files
        ],
    }
    if commit:
        manifest["commit"] = commit
    if repository:
        manifest["repository"] = repository
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                             encoding="utf-8")
    return archive_path, manifest_path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--web-dir", type=Path, default=DEFAULT_WEB_DIR)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--version", default=os.environ.get("VERSION", "local"))
    ap.add_argument("--commit", default=os.environ.get("COMMIT") or None)
    ap.add_argument("--repository", default=os.environ.get("REPOSITORY") or None)
    args = ap.parse_args(argv)

    archive_path, manifest_path = build_manifest(
        args.web_dir, args.out_dir, args.version, args.commit, args.repository
    )
    print(f"OK bundle: {archive_path} ({archive_path.stat().st_size} bytes, "
          f"{len(REQUIRED_RENDERS)} files)")
    print(f"OK manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
