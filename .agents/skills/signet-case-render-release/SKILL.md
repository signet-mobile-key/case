---
name: signet-case-render-release
description: Use when rendering Signet One case website media, building the 15-file web bundle, updating release workflow/quality defaults, or preparing a case release in esp32_case.
---

# Case render and release

## Overview

The website consumes exactly 15 case render paths inside
`signet-one-case-web.tar.gz` plus `web-manifest.json`. The bundle builder
validates paths and hashes; release CI renders on the self-hosted Debian runner
with preinstalled Blender 4.3.2 and an NVIDIA GPU exposed to the runner.
`renders/render.sh` defaults to `LOCAL_DEVICE=auto`, selecting CUDA when
Blender and the driver provide a device and falling back to CPU otherwise.

## Workflow

1. Render the exact website set (requires OpenSCAD STL build + headless
   Blender 4.3+):

   ```bash
   make web       # final stills + draft loops by default
   make bundle    # validates exact 15 files, writes dist/ archive + manifest
   ```

   Overrides: `STILL_QUALITY=final|draft`, `LOOP_QUALITY=draft|final`,
   `LOOP_FRAMES=90`, `LOOP_RES=800x800`, `LOOP_SAMPLES=64`,
   `LOCAL_DEVICE=auto|cpu|cuda`, `VERSION`.

2. Inspect outputs without committing them:
   - `renders/web/` contains the 9 WebP stills + 2 loops (WebM/MP4 + poster).
   - `dist/signet-one-case-web.tar.gz` has exactly the 15 paths at archive
     root (no `renders/web/` prefix, no extra files).
   - `dist/web-manifest.json` lists matching sizes/SHA-256/media types and
     archive metadata.
3. Run deterministic checks:

   ```bash
   python3 -m unittest tests.test_web_bundle -v
   python3 scripts/check.py --all
   ```

4. For CI/workflow changes, parse `.github/workflows/release.yml`, run
   `bash -n scripts/render_web.sh renders/render.sh`, and keep the self-hosted
   runner's Blender pinned to the official 4.3.2 Linux x64 tarball (SHA-256
   `4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6`).
   Keep `fonts-dejavu-core` installed for OpenSCAD text geometry. The runner's
   GPU access requires `nvidia-devices.service`, `github-runner` in
   `video`/`render`, the runner drop-in `PrivateDevices=no`, and the official
   Blender CUDA build with `libcuda1`; verify `nvidia-smi` and GPU rendering as
   `github-runner`.
5. Release a tag (owner action; do not push unless asked):

   ```bash
   git tag -a v0.1.0 -m "Signet One case v0.1.0"
   git push origin v0.1.0
   ```

   Tag must match the checked-out clean commit. Release uses built-in
   `GITHUB_TOKEN`; no custom secret. If bumping beyond the website's pinned
   tag, update `webpage` `config/releases.json` and tests together.

## Guardrails

- Never change `REQUIRED_RENDERS` to work around a missing render; fix the
  render pipeline.
- Do not commit `dist/`, `renders/web/`, `renders/final/`, `images/`, STL, or
  3MF outputs.
- Keep default stills at `final` quality; cost-saving `draft` belongs to motion
  loops or explicit previews.
- Keep `LOCAL_DEVICE=auto` as the default so the self-hosted GPU runner uses
  CUDA while CPU-only environments still render; only force `cpu`/`cuda` for
  explicit debugging or validation.
- Repo uses SHA-256 Git objects and `actions/checkout@v6`; never push backup
  refs or rewrite shared history.
