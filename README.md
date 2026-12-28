# Signet One – ESP32-S3 enclosure with a round GC9A01 display

*Your key, on the move.*

A compact, 3D-printable desktop enclosure for **one** round GC9A01 display
(1.28″), an ESP32-S3 SuperMini and an 803040 LiPo (1000 mAh). The front shell
carries the display, the board and an optional additional 5 V USB-C input at
the top; the rear cover holds the battery and is fastened with four M3 screws.
The earlier desk stand has been dropped: no separate stand is included. The
enclosure can rest flat on its rear cover or lean against a suitable support.

> **Historical naming:** Signet One was developed under the working name MIRA ONE
> (and an earlier two-display concept under MIRA DUO). Historical records retain
> those names for provenance.

> **Generated media is not tracked:** Preview images (`images/`), STL/3MF
> exports (`stl/`), and web render outputs (`renders/web/`) are reproducible
> build artifacts and are ignored by Git. Build them locally with the commands
> below or download them from a case release; see
> [Artifacts and release workflow](#artifacts-and-release-workflow).

> **Important:** Everything here has been checked automatically on the CAD
> model and the exported STL files. There has been **no physical print, fit or
> electronics test**. Dimensions come from the product listings and images;
> print a test piece of the critical pockets before the final print.

## Deliverables

| File | Contents | Tracked? |
|---|---|---|
| `scad/signet_one.scad` | Parametric OpenSCAD model (source of truth) | yes |
| `stl/front_shell.stl` | Front shell, print-ready orientation (front face z = 0 on the bed) | generated, ignored |
| `stl/back_cover.stl` | Rear cover with battery tray, 3 display clamp posts, 4 alignment ribs, board retainers, vents, print-ready orientation (outside face on the bed) | generated, ignored |
| `stl/front_shell.3mf`, `stl/back_cover.3mf`, `stl/signet_one.3mf` | Print-bed-laid-out 3MF artifacts generated from the STLs (`signet_one.3mf` contains both parts) | generated, ignored |
| `docs/prusa-slicer-profile.md` | Original vs optimized PrusaSlicer profile settings, rationale and verification; the optimized local project `stl/signet_one_Dev_optimized.3mf` is a generated/local artifact, not tracked | yes |
| `scripts/build.sh` | Exports the two STL files from the SCAD model | yes |
| `scripts/make_3mf.py` | Converts the exported STLs into standalone and combined 3MF artifacts | yes |
| `scripts/check.py` | STL checks: watertightness, connectivity, volume, bounding box, point probes | yes |
| `scripts/render.sh` | Generates the preview images in `images/` | yes |
| `scripts/make_exploded.py` | Renders and composites the labeled exploded assembly diagram | yes |
| `scripts/render_web.sh` | Renders the 9 stills and 2 motion loops required by the website with Blender | yes |
| `scripts/make_web_bundle.py` | Validates the 15 website render paths and writes `signet-one-case-web.tar.gz` + matching `web-manifest.json` | yes |
| `tests/test_case.py` | Functional and geometry tests (rebuild the STL files first) | yes |
| `tests/test_web_bundle.py` | Checks the website bundle paths, manifest/archive hashes and deterministic archive output | yes |
| `renders/` scripts | Blender/photoreal render pipeline and `make_web.py` web render generator | yes |
| `Makefile` | `make build`, `make 3mf`, `make test`, `make check`, `make render`, `make web`, `make bundle`, `make clean` | yes |
| `docs/design.md` | Design rationale, dimensions, collision checks, power architecture | yes |
| `docs/plan.md` | Process and acceptance criteria | yes |

`make render` generates the OpenSCAD preview set into `images/` — front, rear,
hero and the labeled exploded assembly diagram — as preview renders/composites,
not photographs. The placeholder electronics show approximate shapes and
colours. `make web` runs the full photoreal Blender website render pipeline
(`scripts/render_web.sh`, wrapper around `renders/render.sh`) to produce the
9 required stills and 2 motion loops in `renders/web/`; see
`renders/README.md`. None of these generated outputs are committed.

## Bill of materials (BOM)

| Qty | Part | Use / note |
|---|---|---|
| 1 (2-pack) | GERUI GC9A01 1.28″ round, 7-pin SPI, 2-pack · [ASIN B0DB5MR27T](https://www.amazon.de/dp/B0DB5MR27T) | One display is used; the second is a spare. PCB ø 38 mm, lower tab 23 mm wide. |
| 1 (2-pack) | AYWHP/XD048 ESP32-S3 SuperMini, 2-pack · [ASIN B0FKH3RLXV](https://www.amazon.de/dp/B0FKH3RLXV) | One board is used; the second is a spare. Board body approx. 22.52 × 18 mm (18 mm wide; USB-C adds ~1.3 mm at the bottom edge), 9 pads per long edge, USB-C at the bottom, BAT pads on the component side near USB-C, loose pin headers. |
| 1 | Hosifiy 803040 LiPo 3.7 V 1000 mAh, JST 1.25 2-pin · [ASIN B0G5NM9YJ4](https://www.amazon.de/dp/B0G5NM9YJ4) | 8 × 30 × 40 mm, red = +, black = −. |
| 1 (optional) | JYCONNECTS USB-C breakout, 6 pads · [ASIN B0H49CC9PY](https://www.amazon.de/dp/B0H49CC9PY) | Optional 5 V input at the top. The pictured board measures **21.6 × 12.8 mm** (the listing's “12 × 15 mm” is wrong), with two mounting holes ~16.2 mm apart, pads GND/VBUS/CC1/CC2/D+/D− at 2.54 mm pitch and 5.1 kΩ on CC1/CC2. Verify the physical board width and hole spacing before printing. Listing quantity is inconsistent (10 or 5 pcs) – irrelevant for this project. |
| 1 | Schottky diode **D1**, e.g. 1N5819, SS14 or SS34 (≥ 1 A, ≥ 40 V) | **Required** if the top and bottom USB-C ports can be powered from 5 V at the same time. Otherwise connect only one source at a time. |
| 4 | M3×8 countersunk screws | For the rear cover; 90° countersink, head diameter ≤ 6.4 mm. |
| 4 | **CNC Kitchen M3 standard** heat-set inserts (5.7 mm long, 4.6 mm knurl OD) | Model has ø 4.2 mm CAD bores × 6.8 mm deep in the four front-shell corner bosses, each fused into the outer corner/wall by a solid corner web (4.0 mm datasheet hole plus 0.2 mm for FDM shrink). M3 short inserts use the same diameter but only need 4 mm depth; M3 Voron inserts need ø 4.4 mm — adjust `INSERT_R`/`INSERT_DEPTH`. |
| 3 small pieces | 2 mm self-adhesive foam tape (EVA or silicone), approx. 10 × 13 mm (ESP32) and two strips about 4 × 7 mm (PWR side legs) | Stuck on the rear-cover pressure platen/legs; presses the boards onto their carriers and absorbs component height. Keep the PWR center clear for the USB-C shell. |
| – | 26–28 AWG silicone wire, heat-shrink tubing, solder; optional JST 1.25 socket/adapter | Wiring; do not crush the battery cable or leave it without strain relief. |
| – | 5 V USB-C power supply, ≥ 1 A (1.5–2 A recommended), USB-C cable | For charging/operation; a data cable for programming via the bottom port. |

The two 2-packs are not fully used: **one** display and **one** ESP32 board
remain as spares.

## Printing

The two STL files are already oriented correctly and need **no supports**.
A combined print-bed-laid-out 3MF (`stl/signet_one.3mf`) is generated locally by
`make 3mf` or attached to a case release. The optimized PrusaSlicer project
described in `docs/prusa-slicer-profile.md` is a local generated artifact
(`stl/signet_one_Dev_optimized.3mf`, ignored by Git; recreate it in
PrusaSlicer using the documented profile settings). It targets a Prusa MINI with Input Shaper
and a 0.4 mm nozzle using `Prusament PETG @MINIIS` (250 °C nozzle / 85 °C bed):
0.2 mm layers, 4 perimeters, 20 % gyroid infill, 5 top / 4 bottom solid
layers, aligned seams, Arachne walls, no brim/skirt, supports **off**, wipe
tower **off**, ironing **off** and no multi-material priming. Open it with
**File → Open Project** in PrusaSlicer so the embedded profile and part
placement stay together; see `docs/prusa-slicer-profile.md` for the full
before/after settings, rationale and verification.

| Part | File | Orientation | Notes |
|---|---|---|---|
| Front shell | `stl/front_shell.stl` (or `front_shell.3mf`) | Front face on the bed (z = 0), internal features grow upwards | Ring, carriers and stops are short overhangs; prints well with 0.2 mm layers. The PWR rails sit entirely on their widened carrier plate and end inside the board's Y span, avoiding lateral unsupported overhangs. The four insert bosses are fused into solid corner webs that grow with the outer corners/walls, eliminating isolated towers and head-travel jumps. The two battery hold posts are tapered cones whose wide bases merge into the display ring. |
| Rear cover | `stl/back_cover.stl` (or `back_cover.3mf`) | Outside face on the bed | Full-depth battery tray, tapered display clamp posts, board retainer platens, alignment ribs and countersinks grow upwards; vents are small bridges. Each clamp post is one continuous cone, broad at the plate and fused into the tray wall near its base. |

For other printers, slicers or materials, starting points: 0.4 mm nozzle,
0.2 mm layers, 3–4 walls, 15–20 % infill, 4–5 top/bottom layers, PLA or PETG.
Do not run ironing passes across the vent slots or the insert holes.

### Dimensions and tolerances

- Enclosure outside 68 × 96 × 24.25 mm (X × Y × Z), wall 2.4 mm.
- Battery compartment inside 41.2 × 31.2 mm (cell 40 × 30 mm), 0.6 mm
  clearance on all four sides, with full-depth tray walls z = 13.2 … 22.0 mm.
  Tray wall thickness is 1.8 mm everywhere: the outer tray (44.8 × 34.8 mm)
  is a 1.8 mm outward offset of the inner cavity, both concentric at y = 10.7,
  with inside corner radius 1.2 mm and outside corner radius 3.0 mm. Inner
  corners still clear the cell corners by about 0.35 mm. The cell rests against
  the rear-cover plate (z = 21.85); two tapered posts on the front shell at
  (±18, 23.5) preload it by 0.15 mm, so it cannot slide out when the cover is
  off or shaken. Each post narrows from ø 7.2 mm at its base (merged into the
  display ring) to ø 3.6 mm at the contact tip.
- ESP32 board channel 18.5 mm between the rails (0.25 mm clearance to the
  actual 18 mm-wide, 22.52 mm-long PCB). Lower stops at the USB-port edge and
  two rear stops just behind the board's opposite edge capture it axially:
  plugging in a YubiKey pushes the board inward against the rear stops instead
  of letting it slide toward the display. The rear stops are split side blocks
  so the centre stays open for the display leads. The optional PWR board channel is
  22.1 mm wide for the pictured 21.6 × 12.8 mm breakout; its guide rails sit
  fully on a 24.9 mm-wide carrier plate and stop 0.25 mm inside the board's
  lower and upper edges, so there are no unsupported rail overhangs for the
  slicer to flag. Two tapered locating posts under its mounting holes
  (16.2 mm apart) stop it sliding when the cover is open. Both channels are closed at the rear by foam-lined
  retainers on the rear cover: the ESP32 platen is 16.4 mm wide, and the PWR
  breakout has two side legs (x = ±5.5 … ±9.8 mm, y = 32.6 … 40.2 mm) that
  press its outer edges while leaving the center open for the USB-C shell. The
  receptacle projects roughly 7.4 mm inward from the breakout's top edge and
  rises ~3.3 mm above its PCB; a full-width central platen cannot clear it and
  would stop the cover closing.
- Display LCM outline 35.6 × 38.1 mm with a 24 mm flat bottom FPC exit
  (top y = +25.8 mm, bottom y = −12.3 mm). The visible front aperture remains
  purely circular (ø 33.4 mm, R 16.7 mm round profile); the front lip masks
  the panel edge. Behind the 1.2 mm front lip, the glass pocket (ø 35.9 mm)
  opens into a centered bottom relief notch 24.3 mm wide down to
  y = −12.45 mm (z = 1.2 … 2.8 mm only) for the flat FPC exit. The centring
  ring (inside ø 38.3 mm for the ø 38 mm PCB) is C-shaped with a 23.5 mm
  bottom slot (0.25 mm clearance each side for the 23 mm PCB tab and FPC tail).
- Heat-set insert corners: each boss at (±23, ±38) is fused to its outer
  corner by a solid full-height corner web clipped 0.8 mm inside the outer
  envelope and overlapping 1.6 mm into the 2.4 mm wall. The ø 4.2 × 6.8 mm
  insert bores, centres, outer footprint and inward clearances are
  unchanged; the reinforcement stays in the corner quadrant and does not
  enter the display, ESP/PWR, battery or alignment-rib spaces.
- Rear-cover alignment: four tapered ribs on the hidden inner face slip inside
  the front-shell cavity at the top, bottom, left and right wall midpoints.
  Each is 8 mm long, 1.6 mm thick and protrudes 3.5 mm forward, with 0.2 mm
  radial clearance to the cavity wall. They centre the cover before the four
  M3 screws are tightened; no receiver holes are needed in the front shell.
- Caution: display glass thickness, the 24 mm flat FPC bottom relief, the exact
  position of the USB-C socket and the board dimensions are derived from the
  datasheet/photos (ESP32-S3 body
  22.52 × 18 mm; red PWR breakout 21.6 × 12.8 mm with holes ~16.2 mm apart).
  The ESP32 was earlier wrongly assumed to be 24 × 12 mm and the PWR board
  15 × 12 mm; both carrier widths and rear retainers were corrected. The PWR
  hole spacing is inferred from the photo (Amazon's listing claims “12 × 15 mm”
  and 1.0 mm holes), so measure the physical breakout before printing and
  adjust `PWR_BOARD_HX/H`, `PWR_PIN_X/Y/R` if needed. The USB-C shell depth is
  also derived from the photo/standard 16-pin receptacle proportions; the
  split PWR retainer legs clear it regardless of where the center stays open.

## Assembly

1. **Prepare the printed parts:** clean up strings or stray plastic; dry-fit
   screws, heat-set inserts and the display/board.
2. **Fit the heat-set inserts:** these are **CNC Kitchen M3 standard** inserts
   (5.7 mm long, 4.6 mm knurl OD). Melt the four inserts into the ø 4.2 mm ×
   6.8 mm deep blind bores in the fused outer-corner blocks from the rear of
   the front shell (parting plane, z = 21.6) with a soldering iron at approx. 200–230 °C, following CNC
   Kitchen's instructions. The 4.2 mm CAD bore allows for typical FDM hole
   shrink (datasheet minimum hole is 4.0 mm); keep the insert vertical and
   flush, with no plastic pushed into the thread. Use fume extraction. If you
   use the short (3 mm) variant, a 4.0 mm deep hole is sufficient; the Voron
   variant needs a wider bore (change `INSERT_R`/`INSERT_DEPTH`).
3. **Prepare the battery:** cut off the JST 1.25 plug or use an adapter.
   **Check polarity with a multimeter before soldering** (red = +, black = −).
   On the pictured board the `BAT` marking and small B+/B− solder pads are on
   the **component side, next to the USB-C socket**; confirm this on your
   actual board. Red to `B+`, black to `B−`. Solder the battery leads while the
   board is still loose, or before seating it in the carrier: the solid plinth
   covers the underside once the board is installed. Never reverse the
   polarity, short-circuit or crush the cell.
4. **Connect the display:** solder the 7-pin header of the GC9A01 to the ESP32
   board according to the table below (3.3 V logic). Leave the wires long enough
   that closing the rear cover does not put them under tension.
5. **Optional 5 V input:** wire the breakout board with D1 as described below.
   D1 goes in the VBUS line, cathode (ring) to the ESP32 `5V` pin. Insulate all
   solder joints. D+/D−/CC1/CC2 remain unconnected.
6. **Fit the board:** slide the ESP32 onto the lower carrier from the rear, with
   the USB-C socket at the bottom opening and the component side (including the
   BAT pads) facing rearward. The rails guide it laterally; the lower stops and
   rear stops behind its top edge capture it axially, so USB insertion force is
   taken by the rear stops. Make sure the socket sits cleanly in the slot.
   When the rear cover is fitted, its foam-lined platen presses the PCB onto the
   carrier and closes the channel.
7. **Fit the PWR breakout (if used):** place it on the upper carrier from the
   rear, USB-C socket in the top slot, pads facing rearward, and push the two
   mounting holes over the carrier's locating posts. The posts keep it from
   sliding with the cover open; the rear-cover's two foam-lined side legs press
   its outer edges down when closed, leaving the USB-C shell clear in the
   center. If the holes are only 1 mm in diameter, tell me / reduce `PWR_PIN_R`
   before printing.
8. **Fit the display:** insert it from the rear into the ring with the glass
   facing forward; the flat bottom/FPC exit and 23 mm contact tab point down
   into the hidden pocket relief notch (behind the round front lip) and C-ring
   slot. When the cover is closed, the three tapered retaining posts hold it
   with 0.2 mm preload – do not tilt it or overtighten.

   **FPC relief regression note:** earlier revisions used purely circular
   pocket/ring cuts, which blocked the LCM's 24 mm flat bottom FPC exit and
   prevented the panel sitting flush. The hidden D-shaped pocket relief,
   C-shaped ring slot and corresponding probes are intentional; the visible
   front aperture must stay circular, so do not cut the relief through the
   front lip/face.
9. **Insert the battery:** place it in the full-depth tray of the rear cover
   (behind the display). Route the leads to the board with some slack and keep
   them away from sharp edges.
10. **Fit the foam pads and close the case:** stick the 2 mm foam pad onto the
    ESP32 retainer platen and the two narrow strips onto the PWR side legs (if
    used) on the rear cover; keep the PWR center open for the USB-C shell. Fit
    the rear cover so the four tapered alignment ribs slide
    just inside the front-shell cavity walls, centring the cover. Tighten the
    4 × M3×8 countersunk screws evenly in a cross pattern (not too tight;
    plastic/inserts). The foam compresses the boards onto their carriers, and
    the two front-shell posts press the battery gently against the cover plate.
    Then check operation, USB-C access and ventilation.

## Wiring

### Proposed wiring at a glance

All connections are point-to-point 26–28 AWG wire. The battery and display
connections are required; the top USB-C input and D1 are optional. This is a
proposal — read the silkscreen on your actual board and display before
soldering.

```text
  GC9A01 display (rear tab)             ESP32-S3 SuperMini
  ┌───────────────────────┐             ┌──────────────────────────┐
  │ VCC  ─────────────────┼────────────►│ 3V3                      │
  │ GND  ─────────────────┼────────────►│ GND                      │
  │ SCL  ─────────────────┼────────────►│ GPIO12  (SPI SCK)        │
  │ SDA  ─────────────────┼────────────►│ GPIO11  (SPI MOSI)       │
  │ DC   ─────────────────┼────────────►│ GPIO9                    │
  │ CS   ─────────────────┼────────────►│ GPIO10                   │
  │ RST  ─────────────────┼────────────►│ GPIO8                    │
  └───────────────────────┘             │                          │
                                        │ B+ / BAT  ◄──────────────┼── red   LiPo +
  803040 LiPo (in rear tray)            │ B−        ◄──────────────┼── black LiPo −
                                        │                          │
  Optional top USB-C breakout J1         │                          │
  ┌───────────────────────┐             │                          │
  │ VBUS ──► D1 anode ──► D1 cathode ──►│ 5V                       │
  │ GND  ─────────────────┼────────────►│ GND                      │
  │ D+, D−, CC1, CC2      │  (not connected)                       │
  └───────────────────────┘             └──────────────────────────┘
                         D1: Schottky, ≥ 1 A / 40 V (1N5819, SS14, SS34)
                         A = anode, K = cathode (marked with a ring)
```

**Suggested wire harness and routing**

| Harness | Wires | Proposed wire colours (suggestions only) | Route inside the case |
|---|---|---|---|
| Battery | 2 | red = `+` → `B+`/`BAT`; black = `−` → `B−` | From the cell in the rear-cover tray to the lower ESP32 board; leave enough slack at the cover gap that the leads are not pulled tight when the cover is lifted off. |
| Display | 7 | red = VCC, black = GND, yellow = SCL, green = SDA, blue = DC, orange = CS, white = RST | From the display tab behind the round PCB to the lower ESP32 board. Keep the bundle clear of the battery and clamp posts. |
| Optional 5 V input | 2 + D1 | red = breakout `VBUS` → D1 → ESP32 `5V`; black = breakout `GND` → ESP32 `GND` | From the top breakout down the side of the cavity to the ESP32 `5V`/`GND` pins. Insulate both D1 leads with heat-shrink. |
| Common ground | shared | black | All three grounds (display, breakout, ESP32) must meet at the ESP32 `GND`; a small star connection avoids ground loops. |

**Wiring checklist**

1. Verify the ESP32 board pin labels: the SuperMini silkscreen may show `D…`
   names instead of GPIO numbers, and the physical pin order may differ from
   the table. Confirm each GPIO against the board's own pinout.
2. Check the display tab order against its silkscreen; `VCC` must go to `3V3`,
   never to `5V` or `B+`.
3. Solder the battery leads to the `BAT`/`B+`/`B−` pads while the board is
   loose (the carrier blocks the underside once seated). Check polarity with a
   multimeter before connecting the cell.
4. Fit D1 only in the top `VBUS` line, cathode (ring) towards the ESP32 `5V`
   pin. Without D1, never connect both USB-C ports to power at the same time.
5. Check every connection for continuity and shorts, especially between `5V`,
   `3V3`, `GND` and `B+`/`B−`, before inserting the battery or applying power.
6. Bundle the display and battery leads with a small tie or tape and leave
   strain relief so closing the cover cannot pinch or pull on a solder joint.

### GC9A01 display (7 pins, 4-wire SPI)

Suggested GPIO assignment; **verify the actual pin labels and strapping/USB
pins of your specific ESP32-S3 SuperMini board before soldering** (the
silkscreen may show `D…` names instead of GPIO numbers). GPIO0/3/45/46 are
avoided as strapping pins; GPIO19/20 are the native USB pins.

| Display pin | ESP32-S3 | Note |
|---|---|---|
| VCC | `3V3` | 3.3 V; not `5V` or `B+` |
| GND | `GND` | Common ground with the board and, if used, the PWR breakout |
| SCL | `GPIO12` | SPI SCK |
| SDA | `GPIO11` | SPI MOSI |
| DC | `GPIO9` | Data/Command |
| CS | `GPIO10` | Chip Select |
| RST | `GPIO8` | Reset |

This pinout is a suggestion and has not been verified against a specific board.
The order on the display tab may differ from the list; always read the PCB
silkscreen.

### Battery

| Battery | ESP32 board |
|---|---|
| red (`+`) | `B+` |
| black (`−`) | `B−` |

The SuperMini board's onboard charger (via USB-C) is assumed; the exact
circuitry of the B+/B− pads and the charge current are not specified. Product
photos show only the component side: look for the `BAT` marking and two small
pads next to the USB-C socket. The board mounts component-side rearward, so
those pads are accessible with the cover off, but the solid carrier plinth
blocks the underside after installation — solder the battery leads before
seating the board or with the board loose. After soldering, measure voltage and
polarity before charging for the first time.

### Optional 5 V input at the top (breakout J1)

| Breakout pad | Connection |
|---|---|
| `VBUS` | Anode (A) of D1 (Schottky, ≥ 1 A/40 V); cathode (K, ring) → ESP32 `5V` pin |
| `GND` | ESP32 `GND` |
| `D+`, `D−`, `CC1`, `CC2` | Do not connect (CC pull-downs are on the breakout) |

- **D1 is required if both USB-C ports can be connected at the same time.**
  Without D1, always connect only one 5 V source at a time. D1 prevents
  back-feeding into a PC or power supply.
- Before soldering, use a multimeter to check that the board's `5V` pin is
  low-resistance to VBUS of the bottom USB-C socket. If the board has a diode
  there, use the VBUS-side solder point instead.
- The top input is an **additional 5 V input**, not a data port and not a full
  charging port. Use the ESP32's bottom USB-C socket for charging/programming
  (there are no diode losses there either).
- **Never** connect the breakout to `B+`/`B−`, to `3V3`, or directly to the
  battery cell.

### Power scenarios

| Source at the top PWR input | Suitable? | Note |
|---|---|---|
| 5 V / ≥ 1 A USB-C power supply (C-to-C or A-to-C) | Yes | 5.1 kΩ pull-downs on CC1/CC2; stable 5 V. |
| 5 V / 1.5–2 A USB-C power supply | Yes, recommended | Enough for running and charging at the same time. |
| PC USB 2.0 port (500 mA) | With limits | Operation usually works; simultaneous charging at full brightness may be too slow. Use ≥ 1 A for charging, or switch the device off. |
| 5 V power bank | Yes, usually | Some power banks switch off automatically at low continuous load (e.g. in sleep). |
| USB-C PD charger (60 W etc.) | 5 V only | No PD handshake, no fast charging; the source provides the default 5 V level. |
| USB-C supply with 9/12/15/20 V | No, without a 5 V converter | The breakout requests only 5 V. For 12 V car/solar or a PD trigger, put a 5 V buck converter in front of it. |
| Two sources at the same time (top + bottom) | Only with D1 | Without D1 there is a back-feed/race risk; with D1 they are decoupled. |
| Data transfer through the top port | No | D+/D− are not connected; data only via the bottom USB-C socket. |
| 3.3 V supply | No | The board needs 5 V on the `5V` pin; do not misuse `3V3` as an input. |
| Direct connection to LiPo/JST | No | 5 V would destroy the cell/board; battery only to B+/B− with correct polarity. |
| USB charging cable without data wires | Yes, at the top | A charge-only cable is sufficient for the PWR port. |

**Power consumption (estimate, not measured):** one GC9A01 with backlight plus
an ESP32-S3 in active Wi-Fi operation draws about 80–150 mA at 3.3 V, with peaks
around 400–500 mA. The 1000 mAh battery therefore lasts roughly 5–9 h in
theory, more realistically 4–8 h including converter losses; charging time is
about 2.5–4 h (charge current not specified). Measure these values on the
finished device.

### Safety

- Never short-circuit, reverse, crush, puncture, heat or immerse LiPo cells.
  Do not use damaged or swollen cells.
- Do not leave the battery unattended during its first charge; watch for
  heating.
- Measure polarity and voltages with a multimeter before first power-up.
- Keep soldering on the cell brief and use insulated tools; provide strain
  relief for the wires. Melt heat-set inserts in a well-ventilated area.
- The device is not waterproof; the USB-C sockets are open.

## Modifying and rebuilding the model

Requirements: OpenSCAD 2021.01 or newer, Python 3 with Pillow (for the
exploded diagram and web conversion), `xvfb-run` (Linux) for the OpenSCAD
preview images, and Blender 4.3+ for the photoreal website renders. `make check`
and `tests/test_web_bundle.py` need only the Python standard library. Run the
scripts from the project root.

```bash
make build                 # builds stl/front_shell.stl and stl/back_cover.stl
make 3mf                   # builds stl/front_shell.3mf, back_cover.3mf, signet_one.3mf
make test                  # rebuilds and runs all unit/geometry tests
make check                 # checks both STL files for manifold errors, bbox, volume
make render                # generates the four OpenSCAD preview PNGs in images/
make web                   # renders 9 Blender stills + 2 loops into renders/web/
make bundle                # packages signet-one-case-web.tar.gz + web-manifest.json into dist/
make clean                 # removes generated STL/3MF files (not images or sources)
```

`make web` uses `STILL_QUALITY` (`final` by default, or `draft`),
`LOOP_QUALITY` (`draft` by default, or `final`), `LOOP_FRAMES` (90 = 6 s at
15 fps), `LOOP_RES` (`800x800`) and `LOOP_SAMPLES` (64) environment
overrides. `LOCAL_DEVICE` defaults to `auto` (CUDA GPU when Blender and the
NVIDIA driver are available, otherwise CPU); use `LOCAL_DEVICE=cpu` or
`LOCAL_DEVICE=cuda` to force a backend. `RENDER_QUALITY` remains a fallback
for stills. It writes the 15
required website paths (`esp32_site/scripts/site_artifacts.py` `RENDER_MAP`)
plus PNG copies; `make bundle` selects exactly those 15 paths, writes the
deterministic `signet-one-case-web.tar.gz`, and writes a matching
`web-manifest.json` with sizes and SHA-256 hashes.

Individual parts directly with OpenSCAD:

```bash
openscad -D 'part="front"'  -o front.stl  scad/signet_one.scad
openscad -D 'part="back"'   -o back.stl   scad/signet_one.scad
openscad -D 'part="assembly"' -o preview.png scad/signet_one.scad   # preview
```

Useful parameters at the top of `scad/signet_one.scad`:

| Parameter | Effect |
|---|---|
| `part` | `front`, `back` (print parts), `assembly`, `exploded` (preview only; `front/back` are also used for STL export) |
| `power_port` | `true`/`false`: show/hide the upper PWR carrier, top USB-C slot and optional breakout/diode in the preview |
| `show_text` | `true`/`false`: front and rear lettering |
| `INSERT_R`, `INSERT_DEPTH`, `INSERT_LENGTH` | Heat-set insert bore radius/depth (defaults: CNC Kitchen M3 standard) |
| `ALIGN_CLEAR`, `ALIGN_THICK`, `ALIGN_HALF_LEN`, `ALIGN_DEPTH` | Rear-cover alignment ribs: wall clearance, thickness, half-length and protrusion |
| `EXPLODE_Z_*` | Layer offsets and gaps used only by the `exploded` preview |

The exploded graphic is regenerated by `python3 scripts/make_exploded.py` (also
called from `make render`). It renders `part="exploded"` and adds the callouts,
legend and notes; adjust `REF_ANCHORS` in that script if the exploded layout
changes.

After geometry changes, run `make test` and `python3 scripts/check.py --all`.
The target values (bounding boxes) are in `scripts/check.py`, and the point
probes are in `tests/test_case.py`.

## Artifacts and release workflow

This repository is **source-only**. Generated STL/3MF models, `images/`
previews, `renders/final/`, `renders/drafts/`, `renders/web/` outputs and local
PrusaSlicer projects (including `stl/signet_one_Dev.3mf` and
`stl/signet_one_Dev_optimized.3mf`) are ignored by Git and must not be
committed. Rebuild them locally with the commands above, or download a tagged
release produced by `.github/workflows/release.yml`.

The release workflow runs on `v*` tags (and manually via `workflow_dispatch`)
on the self-hosted Debian runner with preinstalled OpenSCAD, headless Blender
4.3.2 (official CUDA build), an NVIDIA GPU/driver (CUDA used automatically when
available, CPU fallback), and Python/Pillow dependencies from
`requirements.txt`; it verifies that toolchain before:

1. builds the STL files, runs all Python/geometry tests (`make test`) and
   `scripts/check.py --all`;
2. builds the 3MF artifacts with `scripts/make_3mf.py`;
3. runs `scripts/render_web.sh` to render the 9 Blender stills and both
   90-frame motion loops (WebM + MP4 + WebP posters) into `renders/web/`;
4. runs `scripts/make_web_bundle.py`, which validates the exact 15 paths in
   `esp32_site/scripts/site_artifacts.py` `RENDER_MAP`, writes the
   deterministic `signet-one-case-web.tar.gz` with those paths at the archive
   root, and writes `web-manifest.json` matching the archive's sizes, SHA-256
   hashes and media types;
5. uploads and (for tags) publishes these release assets:
   - `front_shell.stl`, `back_cover.stl`, `front_shell.3mf`, `back_cover.3mf`,
     `signet_one.3mf`;
   - `signet-one-case-web.tar.gz` (exactly the 15 required website renders);
   - `web-manifest.json` at the asset root;
   - `SHA256SUMS.txt`.

Manual runs with no `release_tag` are build-only (`build-<sha>` manifest
version). Providing an existing `v*` tag validates that it matches the checked
out commit and publishes a release whose manifest version is exactly that tag;
tag pushes use the same tag/commit check. No repository secrets are embedded
in the workflow; publishing uses the automatic scoped `GITHUB_TOKEN` with
`contents: write` only in the release job, `GH_REPO`/`--repo` for repository
context, and an explicit checkout in the release job.
`.github/dependabot.yml` keeps GitHub Actions and the Python/Pillow requirement
updated weekly.

### Owner remote actions

The project owner is the only person with GitHub access. After reviewing the
prepared source-only branch locally:

1. Create the private `signet-mobile-key/case` repository on GitHub.
2. Add the remote and push only the clean source-only branch as `main` (do
   **not** push the local `backup/*` refs or old branches; they preserve the
   pre-cleanup history and generated artifacts locally only):

   ```bash
   cd /workspace/esp32_case
   git remote add origin git@github.com:signet-mobile-key/case.git
   git push -u origin repo-structure/source-only:main
   ```

3. Tag and push a release to trigger `.github/workflows/release.yml`:

   ```bash
   git tag -a v0.1.0 -m "Signet One case v0.1.0"
   git push origin v0.1.0
   ```

4. In the website repository, keep the `SIGNET_RELEASE_TOKEN` secret
   (fine-grained, read-only contents access to the private case/firmware
   repositories) and pin the case release tag/assets used by the Pages build.
5. Confirm the release contains the model files, `signet-one-case-web.tar.gz`,
   `web-manifest.json` and `SHA256SUMS.txt`, then trigger the website workflow.

## Verification (latest run)

Run on 2026-12-25 in this environment (OpenSCAD 2021.01, after the flat-bottom
FPC display relief and fused corner insert posts):

- `python3 scripts/check.py --all`: both STL files **OK** – each is watertight,
  a single component, with no open/non-manifold edges or orientation errors:
  - `front_shell.stl`: 8,324 triangles, volume 36.05 cm³, bbox
    [−34, −48, 0] … [34, 48, 21.6] mm
  - `back_cover.stl`: 16,016 triangles, volume 22.22 cm³, bbox
    [−33.85, −47.85, 0] … [33.85, 47.85, 20.05] mm
- `python3 -m unittest tests.test_case -v`: **25 of 25 tests passed** (exports,
  circular front aperture with hidden D-shaped pocket FPC relief and C-ring slot, display aperture/pocket/ring,
  ESP and PWR carriers, USB openings, CNC Kitchen insert bores, fused corner
  insert webs and preserved clearances, battery hold posts, deep battery tray
  including corner wall thickness, tapered battery and clamp posts, rear-cover
  board retainers and alignment ribs, ESP vents, clear tab space, bounding
  boxes).
- `make render`: four preview images generated in `images/` and inspected
  visually, including the 2600 × 1866 labeled Signet One exploded assembly
  diagram. The front preview shows a round bezel opening over the flat-bottom
  panel/FPC tail behind it; the cavity/exploded views show the hidden pocket
  relief and all four insert bosses merged into the outer corner walls with no
  stray gaps. The wider "SIGNET" deboss fits
  both faces: approximately 18.9 mm wide on the front and 21.4 mm wide on the
  rear, clear of the screw bosses and rounded corners.

**Not tested / limitations:**

- No physical 3D print, no fit check with real parts, no measurement of the
  supplied parts. In particular, the printed insert bore, foam-pad compression,
  vent airflow, battery-post preload and the 0.2 mm alignment-rib fit have not
  been tested physically.
- No electrical testing, no charging test, no measurement of current draw,
  and no thermal measurement. The vents are passive; there is no fan.
- The board dimensions (22.52 × 18 mm body, corrected from the real board and
  listing), BAT pad location and USB-C position must still be checked against
  the physical board before a final print.
- The pinout is a suggestion and must match the specific board.
- Tolerance assumptions (0.2–0.25 mm clearance at PCB/rails, 0.25 mm at the
  rear cover gap, 0.15 mm battery preload) are typical FDM values, not a
  guarantee.
- No stand is included; the desk stand from the earlier design iteration has
  been dropped.
- The preview images show placeholder models (display as a flat-bottom panel
  with FPC tail, board/breakout/battery as simple coloured bodies), not the
  real parts.

More details on the design and collision checks: [docs/design.md](docs/design.md).
