---
name: signet-case-openscad-change
description: Use when modifying Signet One enclosure OpenSCAD geometry, parameters, tests, or STL/3MF export and geometry checks in esp32_case.
---

# Case geometry change

## Overview

`scad/signet_one.scad` exports the front shell and rear cover. Geometry is
guarded by watertightness/bounding-box checks and functional probe tests.

## Workflow

1. Read the relevant `scad/signet_one.scad` parameters and the matching probe
   in `tests/test_case.py` / expected bounds in `scripts/check.py`.
2. Make the smallest parameter/geometry change in the SCAD source. Preserve
   display/FPC relief, battery tray/clamp, insert bores, USB/power openings,
   alignment ribs, and vent clearances unless the change explicitly targets
   them.
3. Export and validate (requires OpenSCAD):

   ```bash
   make build
   make test
   python3 scripts/check.py --all
   ```

   If OpenSCAD is unavailable, run the Python-only bundle tests and report
   that geometry export/tests could not run; do not claim they passed.
4. If a dimension intentionally changes, update the matching probe/target and
   the README/design documentation in the same change. Never loosen a check
   just to pass.
5. Check `git status`: generated `stl/`, `images/`, `renders/`, and `dist/`
   files must not be tracked.

## Common mistakes

- Editing generated STL files instead of the SCAD source.
- Changing only one shell/parameter while leaving the fit counterpart or test
  target stale.
- Committing local slicer `.3mf` projects or preview images.
- Changing website render quality/defaults as part of a geometry fix.
