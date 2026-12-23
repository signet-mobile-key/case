# Signet One implementation plan

> **Historical naming:** This plan covers the enclosure later named Signet One.
> It was developed under the working name MIRA ONE; the earlier two-display
> concept was called MIRA DUO. The historical record below is preserved.

Approach following TDD: write the checks first, observe red, then build the
model, export the STL files, observe green, review visually and refine. After
switching from two displays to one, the tests were first adjusted to the
single-display geometry (red run: 18 of 19 tests failed), then the model was
rebuilt (green run: 19 of 19 tests passed). Later, at the client's request, the
12° desk stand was dropped: its model code, STL export, preview and tests were
removed, leaving 16 tests. A design review then added board and battery
retention, relocated the vents, corrected the ESP32 board proportions to the
product photo and changed the insert bores to CNC Kitchen M3 inserts; three new
tests brought the suite to 19. Four tapered alignment ribs were then added
to the hidden inner face of the rear cover so it centres itself in the
front-shell cavity; one new test brought the suite to 20. A review point found
that the old battery tray's square inner corners nearly broke through its
rounded outer corners (0.08 mm wall, and no wall at the lower corners). The
tray was rebuilt as a 1.8 mm uniform offset (inner R 1.2, outer R 3.0), with a
dedicated corner-wall test, bringing the suite to 21. Finally, printability
review replaced the slender battery hold posts and rear-cover clamp shafts
with full-height tapered cones and braced/merged bases; the existing post tests
were extended to check the taper (suite remains 21 tests).

## Steps

1. **Workspace and documents**
   - `docs/design.md` (approaches, dimensions, retention, power architecture,
     assumptions)
   - `docs/plan.md` (this plan)
2. **Checks first (`tests/test_case.py`, `scripts/check.py`)**
   - STL parser without extra packages (ASCII/binary), edge-manifold check,
     connectivity, volume, bounding box.
   - Point-in-solid test (ray casting) for functional probes on the front shell
     and rear cover.
   - Expected dimensions and collision freedom for the display, ESP32, PWR
     breakout, battery, battery hold posts, rear-cover board retainers,
     rear-cover alignment ribs, screw bosses, CNC Kitchen insert bores, USB
     openings (bottom and top), PWR carrier, vents and clear tab space.
   - Tests rebuild the STL files through `scripts/build.sh`; missing files or a
     missing model fail the tests first.
3. **OpenSCAD model (`scad/signet_one.scad`)**
   - Parametric part selector: `front`, `back`, `assembly`, `exploded`;
     `power_port`, `show_text`, `$fn`.
   - Front shell: bevelled outer body, cavity, display cutout/pocket/ring, ESP
     and PWR carriers, two tapered battery hold posts braced into the display
     ring, 4 full-height screw bosses with
     ø 4.2 × 6.8 mm CNC Kitchen M3 insert bores, USB openings at the bottom and
     top, front lettering.
   - Rear cover: bevelled outer body, full-depth battery tray, 3 full-height
     tapered display clamp posts (broad bases merged into the tray wall),
     foam-lined ESP32 and PWR retainer platens, 4 tapered alignment ribs
     at the cavity-wall midpoints, 4 countersunk holes, 5 vent slots behind the
     ESP32, lettering; export rotated (outside face on the bed).
   - Preview models: display module, ESP32 board (12 × 24 mm, 2 × 9 pads),
     optional PWR breakout, LiPo cell, optional D1 diode, heat-set inserts and
     countersunk screws.
   - No stand geometry; the earlier stand constants and `stand()` module were
     removed.
4. **Build and render tools**
   - `scripts/build.sh`: exports `front_shell.stl` and `back_cover.stl`; aborts
     on OpenSCAD errors with a log excerpt.
   - `scripts/render.sh`: preview images (`hero`, `front`, `back`) with
     xvfb/OpenSCAD into `images/`, then calls `scripts/make_exploded.py`.
   - `scripts/make_exploded.py`: renders the layered exploded 3D preview at
     high resolution and composites a labeled assembly sheet
     (`images/exploded.png`) with numbered callouts, parts legend and notes.
   - `Makefile`: `build`, `test`, `check`, `render`, `clean`.
5. **Check geometry and iterate**
   - Get the tests green; fix manifold errors, collisions and walls that are
     too thin.
   - Inspect preview images and review appearance/structural viability; refine
     cameras, the exploded layer spacing, callout anchors and the preview render
     path (colours, OpenCSG artifacts).
6. **Documentation and delivery**
   - README (English): parts list including PWR breakout, D1 and CNC Kitchen
     inserts, print settings, assembly, wiring/pin suggestion, battery-pad
     access, power scenarios, safety, check commands, known limits.
   - Final run: run `make test` and `scripts/check.py --all` from scratch, list
     results and files; clearly state that no physical print/fit test was
     performed.

## Acceptance criteria

- Two print-ready STL files (front shell and rear cover) exist, each a single
  connected, watertight and consistently oriented body; no stand STL exists.
- Bounding boxes match the design (front 68 × 96 × 21.6 mm, rear cover
  67.7 × 95.7 × 20.05 mm); point probes confirm openings, cavity, battery
  compartment, deep tray and 1.8 mm tray corner walls, PWR/data USB-C,
  CNC Kitchen insert holes, ESP vents, carriers, tapered battery hold posts,
  board retainer platens, alignment ribs and clear tab space.
- No collision between the nominal installed volumes of the display, ESP32
  board, PWR breakout and battery with the front shell; the 3 clamp posts touch
  the display PCB only at the intended 0.2 mm preload face, and the two
  tapered battery posts preload the cell against the cover plate while their
  tips clear the display ring (their bases intentionally merge into the ring).
- Rear-cover retainers cover the ESP32 and PWR board channels behind their
  PCBs while clearing the USB-C receptacles and ESP antenna/antenna end; vents
  are directly behind the ESP32. Four tapered alignment ribs sit 0.2 mm inside
  the cavity walls at the top, bottom, left and right midpoints, clear of
  bosses, battery tray, retainers and vents.
- Preview images exist (`hero`, `front`, `back`) plus a detailed, labeled
  exploded assembly diagram (`exploded.png`) showing both printed parts,
  display, ESP32, optional PWR breakout, optional D1 diode, battery, inserts and
  screws. The README lists all limitations of the power architecture (5 V only,
  no PD, D1 for dual supply, no direct connection to battery/3V3) and of the
  untested mechanical details (foam pads, printed insert fit, airflow).
- `make test` runs from scratch and passes completely (21 tests).

## Firmware/portal implementation checkpoint

The enclosure deliverables above were completed first and remain unchanged.
The follow-up firmware and site work (approved spec in the companion
`esp32_firmware` repository at
`docs/superpowers/specs/2026-12-21-firmware-portal-design.md`, plan in
`docs/superpowers/plans/2026-12-21-firmware-portal.md`) added:

- Separation into three repositories: `esp32_case` (this enclosure),
  `esp32_firmware`, and `esp32_site` (built firmware artifacts are generated,
  not committed).
- ESP-IDF v5.5.7 project with particle UI, config/NVS, captive portal,
  Wi-Fi/VPN orchestration, boot/demo tasks and vendored MicroLink fork.
- Host C tests and IPv6 source audit passing; default and VPN-disabled ESP32-S3
  builds verified; merged image and flasher manifest produced for the site.
- Vendor-specific browser flasher bundle and static site validator/tests.

Outstanding: all physical hardware tests (print/fit incl. critical pockets,
display and pinout, SoftAP/portal, BOOT, Wi-Fi/VPN retry/recovery, IPv4-only/
dual-stack/IPv6-only Headscale paths, direct IPv6 peer endpoints limitation,
no-PSRAM runtime memory, power/thermal and serial flashing). See `esp32_firmware/README.md`, `esp32_site/README.md` and this repository's
README for current details.
