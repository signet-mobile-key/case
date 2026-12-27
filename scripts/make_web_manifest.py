#!/usr/bin/env python3
"""Write web-manifest.json describing the files in the renders/web bundle.

The website uses the manifest to discover and pin render assets from a case
release. Paths are relative to the renders/web directory; each entry includes
size, SHA-256, and media type. The generated manifest itself and OS metadata
files are excluded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WEB_DIR = ROOT / "renders" / "web"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect(web_dir: Path, out_path: Path, version: str, commit: str | None,
            repository: str | None) -> dict:
    if not web_dir.is_dir():
        raise SystemExit(f"ERROR: web render directory missing: {web_dir}")
    resolved_out = out_path.resolve()
    files = []
    for path in sorted(web_dir.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        if path.resolve() == resolved_out:
            continue
        if path.name in (".DS_Store", "Thumbs.db"):
            continue
        rel = path.relative_to(web_dir).as_posix()
        media_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        files.append({
            "path": rel,
            "size": path.stat().st_size,
            "sha256": sha256(path),
            "mediaType": media_type,
        })
    manifest = {
        "schemaVersion": 1,
        "component": "case",
        "name": "Signet One case renders",
        "version": version,
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": files,
    }
    if commit:
        manifest["commit"] = commit
    if repository:
        manifest["repository"] = repository
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--web-dir", type=Path, default=DEFAULT_WEB_DIR)
    ap.add_argument("--out", type=Path, default=None,
                    help="manifest output path (default: <web-dir>/web-manifest.json)")
    ap.add_argument("--version", default="dev")
    ap.add_argument("--commit", default=None)
    ap.add_argument("--repository", default=None)
    args = ap.parse_args(argv)

    web_dir = args.web_dir
    out_path = args.out or (web_dir / "web-manifest.json")
    manifest = collect(web_dir, out_path, args.version, args.commit, args.repository)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(f"OK manifest: {out_path} ({len(manifest['files'])} file(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
