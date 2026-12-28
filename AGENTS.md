# AGENTS.md — Signet One enclosure (`case`)

## Purpose

Parametric OpenSCAD enclosure for the DIY Signet One ESP32-S3 dev-board build
and the deterministic Blender/WebM/MP4 render set consumed by the website.
The custom-PCB enclosure lives in the separate `hardware` repository.

## Repository boundaries

- Owns: `scad/signet_one.scad`, build/check/3MF/exploded scripts, Blender
  render pipeline under `renders/`, website bundle builder, geometry tests, and
  the release workflow.
- Does not own: ESP32 firmware, static website source, PCB hardware, or host
  companion.
- Source-only: STL/3MF exports, OpenSCAD previews, Blender/PNG/WebP/WebM/MP4
  outputs, `dist/`, and local slicer projects are ignored by Git. Never commit
  generated artifacts.

## Key files

| Path | Role |
| --- | --- |
| `scad/signet_one.scad` | Parametric front shell, rear cover, assembly/exploded previews |
| `scripts/build.sh` | Exports `front` and `back` STLs with OpenSCAD |
| `scripts/check.py` | Manifold/connectivity/bbox/volume checks |
| `scripts/make_3mf.py`, `scripts/make_exploded.py` | 3MF and exploded-preview generation |
| `scripts/render_web.sh` | Renders 9 website stills + 2 motion loops |
| `scripts/make_web_bundle.py` | Exact 15-file tar.gz + `web-manifest.json` |
| `renders/render.sh`, `renders/scene_setup.py` | Blender scene/render/encode pipeline |
| `tests/test_case.py`, `tests/test_web_bundle.py` | Geometry/export and bundle tests |
| `.github/workflows/release.yml` | CI render + release publishing |

## Build and verify

Requirements: OpenSCAD 2021.01+, Python 3, Pillow (`requirements.txt`),
headless Blender 4.3+ for web renders (the self-hosted release runner
preinstalls checksum-pinned Blender 4.3.2 and exposes an NVIDIA GPU; web render
scripts default to `LOCAL_DEVICE=auto`, using CUDA when available and falling
back to CPU).

```bash
make build     # stl/front_shell.stl + stl/back_cover.stl
make 3mf       # 3MF exports
make test      # build + unit/geometry tests
make check     # STL manifold/bbox/volume checks
make render    # OpenSCAD preview images
make web       # 9 Blender stills + 2 loops into ignored renders/web/
make bundle    # dist/signet-one-case-web.tar.gz + dist/web-manifest.json
make clean     # remove generated STL/3MF
```

Render defaults: `STILL_QUALITY=final`, `LOOP_QUALITY=draft`, `LOOP_FRAMES=90`
(15 fps), `LOOP_RES=800x800`, `LOOP_SAMPLES=64`, `LOCAL_DEVICE=auto` (CUDA
when available, else CPU). `RENDER_QUALITY` is a legacy fallback for stills.
`WEB_DIR`, `STILL_DIR`, `VERSION` are also overridable.

## Release contract

- Website release assets:
  - `signet-one-case-web.tar.gz` containing **exactly** these 15 paths at the
    archive root: `hero.webp`, `part_front_shell.webp`,
    `part_back_cover_interior.webp`, `closeup_display.webp`,
    `closeup_usb.webp`, `closeup_battery.webp`, `part_esp32.webp`,
    `part_screws.webp`, `rear_34.webp`, `loops/turntable.webm`,
    `loops/turntable.mp4`, `loops/turntable_poster.webp`,
    `loops/exploded.webm`, `loops/exploded.mp4`,
    `loops/exploded_poster.webp`.
  - `web-manifest.json` with matching sizes, SHA-256 hashes, media types, and
    archive name/size/hash.
- Model/release assets: `front_shell.stl`, `back_cover.stl`,
  `front_shell.3mf`, `back_cover.3mf`, `signet_one.3mf`, `SHA256SUMS.txt`.
- `.github/workflows/release.yml` runs on `v*` tags or `workflow_dispatch`;
  tag builds require the tag to match the checked-out commit. Publishing uses
  the built-in `GITHUB_TOKEN` (`contents: write`), no custom secret. Public
  releases are downloaded by the website without a token.
- Website source of truth is `signet-mobile-key/webpage`
  `config/releases.json`; currently pinned to `v0.1.0`. Coordinate bumps with
  the website config/tests.

## Geometry rules

- `scripts/check.py` target bounding boxes and `tests/test_case.py` probes are
  intentional fit/geometry invariants. Do not loosen them to hide a regression;
  update them only when the mechanical design intentionally changes.
- Keep printable exports oriented as expected by tests/docs, maintain
  watertight single-component parts, and preserve insert/display/battery/USB
  clearances.
- Blender CI is expensive; keep default stills `final` and loops `draft`
  unless specifically validating higher-quality motion renders.
- Do not claim physical print fit or hardware validation unless actually tested.

## Git and GitHub conventions

- Git object format is **SHA-256**; workflows use `actions/checkout@v6`. Do not
  rewrite history or downgrade format.
- Never push backup/old branches or tags, generated artifacts, or local
  slicer files. Do not authenticate/push unless the owner asks.
- Dependabot covers Actions and Python requirements; CI must pass on PRs.

## Skills

- `signet-case-openscad-change` — change enclosure geometry and validate
  exports/tests.
- `signet-case-render-release` — render the website bundle and prepare a
  tagged release.
