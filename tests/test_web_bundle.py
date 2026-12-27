#!/usr/bin/env python3
"""Tests for the website web-render bundle and manifest contract."""
from __future__ import annotations

import hashlib
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import make_web_bundle  # noqa: E402

EXPECTED_RENDERS = (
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


class WebBundleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.web = self.root / "web"
        for rel in EXPECTED_RENDERS:
            path = self.web / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(("payload:" + rel).encode("utf-8"))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_required_paths_match_website_contract(self) -> None:
        self.assertEqual(tuple(make_web_bundle.REQUIRED_RENDERS), EXPECTED_RENDERS)
        self.assertEqual(len(EXPECTED_RENDERS), 15)

    def test_archive_contains_exact_paths_and_manifest_matches(self) -> None:
        out = self.root / "dist"
        archive_path, manifest_path = make_web_bundle.build_manifest(
            self.web, out, "v0.1.0", "abc123", "signet-mobile-key/case"
        )
        self.assertEqual(archive_path.name, "signet-one-case-web.tar.gz")
        self.assertEqual(manifest_path.name, "web-manifest.json")

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], "v0.1.0")
        self.assertEqual(manifest["commit"], "abc123")
        self.assertEqual(manifest["repository"], "signet-mobile-key/case")
        self.assertEqual(manifest["archive"]["file"], "signet-one-case-web.tar.gz")
        self.assertEqual(manifest["archive"]["size"], archive_path.stat().st_size)
        self.assertEqual(
            manifest["archive"]["sha256"],
            hashlib.sha256(archive_path.read_bytes()).hexdigest(),
        )

        with tarfile.open(archive_path, "r:gz") as tf:
            members = {m.name: m for m in tf.getmembers() if m.isfile()}
            self.assertEqual(set(members), set(EXPECTED_RENDERS))
            self.assertEqual([f["path"] for f in manifest["files"]], list(EXPECTED_RENDERS))
            for entry in manifest["files"]:
                data = tf.extractfile(members[entry["path"]]).read()
                self.assertEqual(entry["size"], len(data))
                self.assertEqual(entry["sha256"], hashlib.sha256(data).hexdigest())
                self.assertEqual(data, ("payload:" + entry["path"]).encode("utf-8"))

    def test_archive_is_deterministic_for_same_inputs(self) -> None:
        out1 = self.root / "dist1"
        out2 = self.root / "dist2"
        a1, _ = make_web_bundle.build_manifest(self.web, out1, "v0.1.0", None, None)
        a2, _ = make_web_bundle.build_manifest(self.web, out2, "v0.1.0", None, None)
        self.assertEqual(a1.read_bytes(), a2.read_bytes())

    def test_missing_required_file_fails(self) -> None:
        (self.web / "loops" / "exploded_poster.webp").unlink()
        with self.assertRaises(SystemExit) as ctx:
            make_web_bundle.build_manifest(self.web, self.root / "dist", "v0.1.0", None, None)
        self.assertIn("loops/exploded_poster.webp", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
