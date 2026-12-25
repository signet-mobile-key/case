# Signet One – Design

Date: 2026-12-25 · Status: CAD implemented and checked automatically (no physical print/fit test)

## 1. Intent and rationale

The supplied Amazon parts are turned into a compact desktop device with one
round eye: **Signet One**. A GC9A01 display sits centred in the front, an
ESP32-S3 SuperMini below the display drives it, and a 1000 mAh LiPo behind the
display powers everything. The enclosure is a two-part shell with a screwed-on
rear cover, and the optional 5 V input (USB-C breakout) sits at the top centre.
Only two parts are printed; there is no separate desk stand (the earlier 12°
stand was dropped at the client's request).

**Historical naming:** Signet One was developed under the working name **MIRA
ONE**; an earlier two-display iteration was called **MIRA DUO**. Originally the
two-display design was planned with both displays. At the client's request
("use 1 display") the model was changed to a single display: narrower (68
instead of 96 mm), one centred eye, three instead of six retaining posts. The
second display and second ESP32 board from the 2-packs remain spares.

The brief was to decide everything independently and implement it in OpenSCAD.
There were therefore no follow-up questions; assumptions are recorded here and
in the README.

## 2. Goals / non-goals

**Goals**

- Build a coherent, compact device using one GC9A01 display, one ESP32-S3
  SuperMini and the 803040 LiPo; the second display/board are spares.
- Clean front without visible screws; USB-C access; assembly/disassembly
  without glue.
- Printable on a common FDM printer (0.4 mm nozzle), preferably without
  supports.
- Parametric OpenSCAD model, reproducible STL exports, automatic geometry
  checks.
- Serviceable battery: rear cover removable with 4 screws.

**Non-goals**

- No splash/dust protection (no gasket), no metal enclosure.
- No integrated charging electronics; the ESP32 board handles charging.
- No power supply, PD supply, or solar/12 V electronics inside the enclosure.
- No guarantee of fit without a test print; dimensions come from listings and
  product images, not from measurements of the supplied parts.

**Anti-goals**

- Connect the battery or 3.3 V rail directly to 5 V.
- Operate both 5 V inputs in parallel without decoupling.
- Pinch the display PCB without the glass sitting cleanly.

## 3. Supplied parts (researched)

| Role | Item / ASIN | Findings |
|---|---|---|
| Display (1 used, 1 spare) | GERUI GC9A01 1.28″ round, 2-pack · B0DB5MR27T | Round PCB ø 38 mm, module 38 × 45.5 × 3.2 mm, lower contact tab 23 mm wide, 7 pins 2.54 mm (RST, CS, DC, SDA, SCL, GND, VCC), 4-wire SPI, 3.3 V logic, VCC 3.3–5 V (we use 3.3 V). Active area ø ≈ 32.4 mm; LCM glass 35.6 × 38.1 mm (LH128R-IG01 datasheet) with a 24 mm flat bottom FPC exit above the flex tail and 23 mm PCB tab. |
| Battery | Hosifiy 803040 LiPo 3.7 V 1000 mAh · B0G5NM9YJ4 | 8 × 30 × 40 mm, protection PCM, 5 cm lead, Micro JST 1.25 2-pin, red +, black −, approx. 19–20 g. |
| MCU (1 used, 1 spare) | AYWHP ESP32-S3 Mini Development Board, XD048, 2-pack · B0FKH3RLXV | Real board and listing show a **22.52 × 18 mm** PCB body (18 mm wide, 22.52 mm long; USB-C adds ~1.3 mm overhang), USB-C on the short bottom edge, BOOT/RESET buttons next to USB, **9 castellated pads per long edge (2 × 9)**, ceramic antenna and RGB LED at the far end. The `BAT` marking and small B+/B− solder pads sit on the component side next to the USB-C socket. Loose pin headers. The earlier 24 × 12 mm estimate was wrong and was corrected. |
| 5 V input (optional) | JYCONNECTS USB-C breakout, 6 pads · B0H49CC9PY | Pictured red PCB measures **21.6 × 12.8 × 1.6 mm** (the listing says 12 × 15 mm, which does not match the photo); USB-C socket, pads GND, VBUS, CC1, CC2, D+, D− at 2.54 mm pitch, 5.1 kΩ pull-downs on CC1/CC2, two plated mounting holes ~16.2 mm apart and ~2.7 mm below the connector edge, USB 2.0 only. The hole spacing and 21.6 mm width are derived from the photo using the 2.54 mm pad pitch; verify the physical board before the final print. Listing quantity is inconsistent (title 10 pcs, description 5 pcs); packaging is irrelevant for this project. |

Product image references were cached during research under `/tmp/opencode/ref`
(temporary, not part of the project).

## 4. Approaches considered

1. **Two-display concept (working name MIRA DUO): two eyes** – used both
   displays; originally chosen, then reduced to one display at the client's
   request. The second display remains a spare.
2. **Single-display puck** – even more compact, but the device rests flat or
   leans on a support; originally a separate desk stand was included, then
   removed at the client's request ("drop the stand"). No stand geometry,
   export or test remains.
3. **Snap-fit rear cover** – no screws, but less service-friendly and sensitive
   to tolerances and fatigue in PLA/PETG. Rejected.
4. **Single-display Signet One (working name MIRA ONE): one eye, front shell +
   screwed rear cover, no stand** (chosen). Compact, serviceable, robust and
   printable without supports. Screws sit only
   in the rear cover, so the front stays clean.

## 5. Layout and coordinates

Assembly coordinates: X width, Y height (+Y up), Z depth (front face z = 0,
rear +Z). The front shell is already print-ready in this orientation (front face
on the bed). For export the rear cover is rotated 180° about X so its outside
face lies on the bed (print coordinates: x, −y, 24.25 − z). There is no stand
coordinate system; the enclosure is shown and used without a stand.

| Element | Value |
|---|---|
| External dimensions | 68 × 96 × 24.25 mm (X × Y × Z), corner radius 18 mm, front bevel 1.2 mm, rear bevel 1.0 mm |
| Wall thickness | 2.4 mm |
| Interior | 63.2 × 91.2 mm, R 15.6 mm, z = 2.4 … 21.6 mm |
| Parting line | z = 21.6 mm; 0.25 mm gap; rear cover z = 21.85 … 24.25 mm, 67.7 × 95.7 mm, R 17.85 mm |
| Display | 1× GC9A01, centre (0, 8.0) mm; glass front z = 1.2, glass thickness 1.2, PCB z = 2.4 … 4.4 mm; round PCB r = 19 mm, tab x = ±11.5, y = −18.5 … −11 (joins the round PCB at y ≈ −7.1 for the 23 mm width). LCM outline 35.6 × 38.1 mm, top y = +25.8 mm, flat bottom y = −12.3 mm, flat width 24 mm |
| Display cutout | Visible front aperture stays purely circular: r = 16.7 mm with the existing cone 17.8 → 16.7 mm over 1.1 mm depth, masked by the front lip. Glass pocket r = 17.95 mm from z = 1.2 mm. Hidden centered bottom FPC/glass relief notch in the pocket only (z = 1.2 … 2.8 mm): x = ±12.15 mm (24.3 mm) from rel y = −8 mm down to y = −12.45 mm (LCM bottom −12.3 plus 0.15 mm clearance). It starts behind the 1.2 mm front lip and does not break through the front face |
| Display centring | C-shaped ring inside r = 19.15, outside r = 21.4, z = 2.0 … 4.5 mm (embedded in the front wall), with a bottom slot x = ±11.75 mm (23.5 mm = 23 mm PCB tab + 0.25 mm each side) from y = −14.4 to −7.0 mm, keeping the side arcs and upper ring intact |
| Display retaining posts | 3 full-height tapered posts on the rear cover: (0, −9.8), (6, −10.0), (−6, −10.0); tip r = 1.8 mm at z = 4.2 mm (0.2 mm preload on PCB rear at 4.4 mm), base r = 3.4 mm at the cover plate (z = 21.85); no thin constant-diameter shaft. Bases merge into the tray bottom wall near the plate |
| Battery | 40 × 30 × 8 mm (X × Y × Z), centre (0, 10.7), cell x = ±20, y = −4.3 … 25.7, z = 13.85 … 21.85 (rests on the rear-cover plate); tray outside 44.8 × 34.8 mm (y = −6.7 … 28.1), inside 41.2 × 31.2 mm (y = −4.9 … 26.3), concentric at y = 10.7, **uniform wall 1.8 mm including corners**, **z = 13.2 … 22.0** (full-depth locating walls), outside radius 3.0, inside radius 1.2; thumb notch r = 4.5 at the top |
| Battery hold posts | 2 tapered posts on the front-shell floor at (±18.0, 23.5), base r = 3.6 mm at z = 2.4 merging into the display ring, tip r = 1.8 mm at z = 13.70; tips preload the cell front face (z = 13.85) by 0.15 mm against the cover plate; at the contact tip the nearest edge r = 21.95 > ring outer 21.4 |
| ESP32-S3 | Actual PCB body 22.52 × 18 × 1.6 mm, x = ±9.0, y = −44.0 … −21.48, z = 8.0 … 9.6 (component side +Z); carrier x = ±9.9, y = −44.4 … −19.5, z = 2.0 … 8.0 (ends before the display tab); rails x = ±(9.25 … 10.65), y = −43.0 … −21.0, z = 7.4 … 10.8; lower stops x = ±(6.6 … 8.6), y = −45.6 … −44.25, z = 2.0 … 8.3 (under the wide corners, below the bottom USB-C slot); rear stops x = ±(6.6 … 8.6), y = −21.23 … −20.38, z = 2.0 … 10.8 (0.25 mm behind the board's top edge, taking the inward USB insertion force, centre open for display leads) |
| Rear-cover board retainers | ESP32 platen x = ±8.2, y = −36.8 … −23.6, face z = 11.4, grows from the plate to z = 21.85. PWR retainer: two side legs x = ±(5.5 … 9.8), y = 32.6 … 40.2, same face, leaving the center open for the ~8.94 mm-wide USB-C shell that projects ~7.4 mm inward from the top edge and rises to z = 12.9. Both clear their connectors and the ESP antenna. A 2 mm foam pad on the ESP32 platen and two ~4 × 7 mm foam strips on the PWR legs bridge the 1.8 mm gap to the PCB at z = 9.6 and press the boards onto their carriers |
| Rear-cover alignment ribs | Four tapered guide ribs on the cover inner face at the cavity-wall midpoints. At the plate: top/bottom ribs x = ±4.0, y = ±(43.8 … 45.4); left/right ribs y = ±4.0, x = ±(29.8 … 31.4); 1.6 mm thick, z = 18.35 … 21.85 (3.5 mm protrusion). Lead-in at the free tip z = 18.35, 0.2 mm radial clearance to the cavity walls. They centre the cover before the four screws are tightened and require no receiver holes |
| USB-C data/power, bottom | Slot x = ±6.0, z = 8.5 … 14.0, r = 1.6, through the bottom wall y = −48 … −45.6; covers the top-mounted socket (z 9.6 … 12.9) |
| PWR breakout (optional) | Pictured PCB 21.6 (X) × 12.8 (Y) × 1.6 (Z), x = ±10.8, y = 31.3 … 44.1, z = 8.0 … 9.6, socket facing up; the USB-C receptacle is ~8.94 mm wide and projects ~7.4 mm inward from the top edge (to y ≈ 36.7), reaching z = 12.9; carrier x = ±12.45, y = 30.0 … 48.0, z = 2.0 … 8.0 (extends under the full rail width); rails x = ±(11.05 … 12.45), y = 31.55 … 43.85, z = 7.4 … 10.8 (flush within the board span, fully supported by the carrier); stops x = ±(6.6 … 9.8), y = 30.0 … 31.05, z = 2.0 … 10.2; two tapered locating posts r = 1.05 base / 0.85 tip at x = ±8.12, y = 41.4, z = 8.0 … 10.4 engaging the mounting holes (~16.2 mm apart, ~2.2–2.5 mm hole in photo; listing says 1.0 mm, so verify the physical board) |
| USB-C 5 V input, top | Slot x = ±5.3, z = 8.5 … 14.0, r = 1.6, through the top wall y = 45.0 … 48.0 |
| Screw bosses / inserts | Bosses r = 4.2 at (±23.0, ±38.0), z = 2.0 … 21.6 (full height), each fused to its outer corner by a solid full-height corner web filling the quadrant from the boss centre to the corner. The web is clipped 0.8 mm inside the outer envelope (overlapping 1.6 mm into the 2.4 mm wall), so the outer footprint and cavity-facing clearances stay unchanged. Blind insert bore **r = 2.1 (ø 4.2), 6.8 mm deep (z = 14.8 … 21.6)** for CNC Kitchen M3 standard inserts (5.7 mm long, 4.6 mm knurl OD; 4.0 mm datasheet hole + 0.2 mm FDM allowance) with lead-in chamfer; rear cover holes r = 1.7, countersink r = 3.2 to z = 22.75 (90°, for M3 countersunk head) |
| Ventilation | 5 vertical slots, width 1.6, length 3.0 (r = 0.8), x = −8, −4, 0, 4, 8, centre **y = −41.5 (so y = −43.0 … −40.0)**, through the rear cover behind the lower end of the ESP32 (board y = −44 … −20) and **below the ESP32 retainer platen (which ends at y = −36.8)**. The vent path is clear from z = 21.0 outward, so no cover structure blocks it. Air enters through the bottom USB-C slot and exits these rear slots; no fan. The old y = 30.2 slots above the battery/PWR bay and the first y = −33.0 attempt behind the platen were removed. |
| Desk stand | Not included. The earlier 12° stand (base 68 × 56 × 4 mm, lip, two angled supports) was dropped on request; no stand STL, preview mode or test remains. |
| Text | "SIGNET" at the front (deboss 0.45 mm, DejaVu Sans Bold, y = 36.0, size 4.6; ≈18.9 mm wide, clear of the upper screw bosses), at the rear "SIGNET" (y = 40.2, size 5.2; ≈21.4 mm wide, inside the rounded corners) + "ESP32-S3 · 1× GC9A01" (y = 36.9, size 1.9); optional via parameter |

### How the parts are retained

- **Display:** captured in the front shell. The round front aperture/lip masks
  the panel edge so the front looks round; behind it, the hidden pocket bottom
  notch clears the LCM's 24 mm flat FPC exit. The front centring ring positions
  the round PCB laterally; its bottom C-slot clears the 23 mm PCB tab/FPC tail
  with 0.25 mm per side. The three rear-cover clamp posts press the PCB
  forward against the front wall/pocket with 0.2 mm preload. Each clamp post is
  a single full-height cone (base r = 3.4 mm at the plate, tip r = 1.8 mm), not
  a thin shaft on a short foot, so it prints as a broad tapered column. The
  bases reach the tray bottom wall near the plate and fuse with it; at the tray
  mouth (z = 13.2) the post radius is at most 2.61 mm, leaving at least 0.49 mm
  to the tray's outer bottom edge.
- **ESP32-S3 board:** inserted from the rear onto the front-shell plinth,
  between the two guide rails and captured axially between the lower stops at
  its USB-port edge and the two rear stops just beyond its opposite edge. The
  rear stops take the inward insertion force when a YubiKey is plugged into the
  bottom USB-C port; they are split side blocks, leaving the centre open for
  the display leads. The rectangular
  rear-cover platen lies behind it; a 2 mm foam pad on the platen takes up the
  remaining gap and presses the PCB onto the plinth, closing the channel in +Z.
  The platen contacts the component side through the foam, so component height
  variation is absorbed; its footprint stops above the USB-C receptacle
  (y = −37.4) and below the antenna end (y = −23.6).
- **PWR breakout (optional):** held like the ESP32 board by its own carrier,
  rails, stops and two foam-lined rear-cover side legs. The carrier plate is
  widened to x = ±12.45 to sit under the whole rail width, and the rails end at
  y = 31.55 … 43.85, inside the 31.3 … 44.1 board span, so neither rail hangs
  over the plate or past the board's top edge (which PrusaSlicer would mark as
  an overhang). The legs press the outer edges of the PCB while leaving the
  center open for the USB-C shell, which projects most of the way across this
  small breakout and is taller than the foam gap. In addition, two tapered
  posts on the carrier rise through the breakout's two mounting holes to keep
  it from sliding when the cover is open. The posts stop at z = 10.4, 0.8 mm
  above the seated PCB, inside the foam gap and 1.0 mm below the platen face at
  z = 11.4; the legs stop at y = 40.2, before the posts at y = 41.4.
- **Battery:** the rear-cover tray now has full-depth walls (z = 13.2 … 22.0)
  around the whole 8 mm cell instead of a shallow lip. When the cover is
  closed, two front-shell posts at the upper cell corners press the cell
  rearward by 0.15 mm against the cover plate, so the cell cannot slide out of
  the tray in either direction. These posts are tapered too: each has a ø 7.2
  mm base merged into the display ring and narrows to a ø 3.6 mm contact tip.
- **Rear cover:** four M3×8 countersunk screws into CNC Kitchen M3 heat-set
  inserts in the full-height front-shell corner bosses, which are fused into
  the outer corners by solid corner webs. Four tapered alignment ribs on
  the hidden inner face slip just inside the front-shell cavity at the top,
  bottom, left and right wall midpoints (0.2 mm radial clearance), centring the
  cover before the screws are tightened. They are guide ribs, not a snap fit:
  the screws still take the clamping load, and with the screws removed the
  cover lifts straight off.

### Collision checks of the layout

- The ESP carrier ends at y = −19.5, while the display tab only begins at
  y = −18.5 (1.0 mm clearance). The display retaining posts sit on the lower
  edge of the round PCB (y ≈ −10), not on the tab; the header/wire space behind
  the tab remains clear (verified by point probes).
- The PWR carrier begins at y = 30.0; the display ring ends at y = 29.4
  (0.6 mm clearance). The breakout PCB, at y = 31.3 … 44.1, lies completely
  above it and in front of the battery compartment (battery tray ends at
  y = 28.1).
- The ESP32 retainer starts at y = −36.8, 0.6 mm above the USB-C body, and
  ends at y = −23.6, leaving the antenna end (starting at −23.38) and the BAT
  pads near USB-C uncovered. The PWR retainer is split into two side legs
  (x = ±5.5 … ±9.8, y = 32.6 … 40.2), leaving the central USB-C receptacle
  footprint open; an earlier full-width platen ending at y = 42.8 collided with
  the ~7.4 mm-deep, 3.3 mm-tall shell and prevented the cover closing.
- Battery tray (|x| ≤ 22.4, y ≤ 28.1) and screw bosses (centre x = ±23,
  y = ±38, r = 4.2 → y ≥ 33.8) do not overlap; the upper bosses lie above the
  tray, the lower ones (y ≤ −33.8) below it. The fused corner webs occupy only
  the corner quadrants |x| ≥ 23 and |y| ≥ 38 (clipped to the outer footprint),
  so they stay clear of the battery tray, PWR/display carriers, ESP channel,
  battery hold posts and rear-cover alignment ribs while leaving the inner
  cavity open. Each web overlaps the outer wall/corner continuously in Z from
  z = 2.0 to 21.6, with no isolated tower or stray gap.
- Display FPC relief: the 35.6 × 38.1 mm LCM has a 24 mm flat bottom at
  y = −12.3 mm (rel −20.3 from the display centre). The visible front aperture
  stays purely circular: outside its R16.7 mm round profile the front lip/face
  at z = 0.5 … 1.0 mm remains solid (e.g. probes (9.5, −7.5) and (0, −11.0)).
  Only the hidden pocket notch (24.3 mm wide, x = ±12.15 mm, z = 1.2 … 2.8 mm)
  extends to y = −12.45 mm behind the 1.2 mm front lip, and the C-ring bottom
  slot is 23.5 mm wide (x = ±11.75) for the 23 mm PCB tab with 0.25 mm
  clearance per side. The ring's side arcs at (14.3, −6.3) and the front wall
  outside the pocket notch remain solid. **Regression note:** the earlier
  purely circular pocket/ring collided with this flat FPC edge and stopped the
  panel seating flush; keep the hidden pocket notch and C-ring slot, but do not
  cut the relief through the visible circular front aperture/lip.
- Battery hold posts at (±18, 23.5) taper from r = 3.6 mm at the floor to
  r = 1.8 mm at the cell contact. Their tips are inside the nominal cell
  footprint (x ≤ 20, y ≤ 25.7) and clear the display ring outer radius 21.4 by
  0.55 mm (nearest tip edge r = 21.95); their wide bases deliberately merge
  with the display ring at z = 2.4 … 4.5 for rigidity. They do not enter the
  PCB/glass space: the nearest base edge is r = 20.15 > ring inner 19.15.
- Display clamp posts are full-height cones r = 1.8 mm at the tip, r = 3.4 mm
  at the plate. Their bases merge into the tray bottom wall only near the plate
  (centre post reaches y = −6.4 at z = 21.85, still 1.5 mm outside the tray's
  inner bottom at y = −4.9; side posts reach y = −6.6). At the tray mouth
  z = 13.2 the post radius is at most 2.61 mm, leaving at least 0.49 mm to the
  tray outer bottom edge.
- PWR and data USB-C are two separate openings on opposite sides; the PWR
  breakout is optional (`power_port = true/false` disables the carrier, top
  opening and PWR retainer side legs).
- Rear-cover display posts are separate from the battery tray over most of
  their height and fuse into its bottom wall only near the plate, as described
  above. The vents at y = −41.5 lie below the ESP32 retainer platen and clear
  of the display posts, screw bosses and cover corners.
- Alignment ribs sit at the four wall midpoints at z = 18.35 … 21.85. The top
  rib (inner face y = 43.8 at the plate) clears the PWR retainer legs (end
  y = 40.2) by 3.6 mm and the top screw bosses (max y = 42.2) by 1.6 mm. The
  bottom rib (inner face y = −43.8) clears the vents (start y = −43.0) by
  0.8 mm. The side ribs (inner face x = ±29.8) clear the screw bosses
  (max |x| = 27.2) by 2.6 mm and the battery tray (|x| = 22.4) by 7.4 mm. All
  ribs are far behind the carriers and ports (z ≤ 14.0), so they do not reduce
  component or wiring space.

## 6. Power architecture and scenarios

The JYCONNECTS breakout is a **USB-C sink with 5.1 kΩ pull-downs on CC1/CC2**.
It requests only **5 V** from a USB-C source (no USB-PD, no 9/12/15/20 V) and
routes that 5 V to the VBUS/GND pads. It contains no charger, fuse or
reverse-polarity protection. D+/D− are only broken out and are not connected in
this project.

**Recommended wiring (separate 5 V input, top):**

- `J1 VBUS` → anode of Schottky diode **D1** (e.g. 1N5819, SS14 or SS34,
  ≥ 1 A/40 V) → cathode to **ESP32 pin "5V"**.
- `J1 GND` → **ESP32 GND**.
- `J1 D+`, `D−`, `CC1`, `CC2` remain open (CC pull-downs are on the board).
- The bottom USB-C socket of the ESP32 board remains for data/programming and
  charges the battery via the B+/B− pads. The PWR input feeds the same 5 V node
  and therefore also the onboard charger.
- **D1 is required if both USB-C sockets can be connected at the same time.**
  Without D1: always connect only one 5 V source. D1 prevents back-feeding from
  the top input into a PC or a second power supply.
- Before soldering, use a multimeter to check that the "5V" pad of the specific
  board is low-resistance to VBUS of the bottom USB-C socket. If the board has a
  built-in diode there, use the VBUS-side solder point instead.
- **Never** connect the breakout to B+/B−, to 3V3 or directly to the cell.

| Scenario | Suitable? | Note |
|---|---|---|
| 5 V / ≥ 1 A USB-C supply (C-to-C or A-to-C) | Yes | 5.1 kΩ CC pull-downs make C-to-C sources compatible; stable 5 V. |
| PC USB 2.0 port (500 mA) | With limits | Operation works; simultaneous charging at full brightness may be too slow. Use ≥ 1 A for charging or switch the device off. |
| 5 V power bank | Yes, usually | Check that the output rating is sufficient; some power banks switch off automatically at low continuous load (especially in sleep). |
| USB-C PD charger (60 W etc.) | 5 V only | No PD handshake, no fast charging; the source provides the default 5 V level. |
| USB-C supply with 9/12/15/20 V | No, without a 5 V converter | The breakout requests only 5 V. For 12 V car/solar or a PD trigger, put a 5 V buck regulator in front. |
| Two sources at the same time (top + bottom) | Only with D1 | Without D1 there is a back-feed/race risk; with D1 they are safely decoupled. |
| Data transfer via the top PWR port | No | D+/D− are deliberately not connected; data only via the bottom USB-C socket. |
| 3.3 V supply | No | Needs 5 V on the 5V pin; do not misuse 3V3 as an input. |
| Direct connection to LiPo / JST | No | 5 V would destroy the cell and board; battery only to B+/B− with correct polarity. |
| USB-C cable without data wires (charge-only cable) | Yes, at the top | A charge-only cable is sufficient for the PWR port. |

**Power consumption (estimate, not measured):** one display with backlight plus
an ESP32-S3 in active Wi-Fi operation draws about 80–150 mA at 3.3 V, with peaks
up to about 400–500 mA. The 1000 mAh battery therefore lasts roughly 5–9 h in
theory, more realistically 4–8 h including conversion losses; charging via the
onboard charger takes roughly 2.5–4 h (board charge current not specified). For
reliable charging while running, use a 5 V / 1.5–2 A supply. These figures are
rules of thumb and must be measured on the finished device.

## 7. Printing and assembly concept

- **Front shell:** front face on the bed (z = 0), outer bevel 45°, all internal
  features grow upwards. No supports needed; the stops are short overhangs from
  the carrier structure, and the PWR rails sit on the widened carrier plate
  instead of overhanging it laterally. The four insert bosses are fused into solid corner
  webs that grow as part of the outer corner perimeter, rather than isolated
  towers, avoiding weak posts and print-head travel/jump artifacts. The two
  battery hold posts are tapered cones with a 9° side slope and wide bases
  merged into the display ring, so neither is a slender freestanding tower.
- **Rear cover:** outside face on the bed (rotated about X), the battery tray,
  board retainer platens/legs, alignment ribs and clamp posts grow upwards. No
  supports needed; the alignment ribs taper towards their free end, and the
  display clamp posts are full-height cones (about 5° side slope, base ø 6.8 mm
  to tip ø 3.6 mm) whose bases merge into the tray wall, so they print without
  overhangs or unstable thin shafts. The countersinks open upwards. The tray
  walls are about 8.7 mm tall in print orientation, so use normal bridging
  settings for the vent slots only.
- **No stand:** only the front shell and rear cover are printed; the enclosure
  rests flat on its rear cover or leans against a suitable support.
- Starting points: 0.4 mm nozzle, 0.2 mm layers, 3 walls, 15–20 % infill,
  4–5 top/bottom layers, PLA or PETG. No glue on load-bearing parts.
- Assembly: melt CNC Kitchen M3 standard inserts into the ø 4.2 × 6.8 mm
  front-shell bores; solder the battery leads to the component-side BAT pads
  before seating the ESP32; insert the display from the rear into the ring
  (glass facing forward), slide the ESP32 board from the rear onto the lower
  carrier (USB-C at the bottom, component side rearward), place the PWR
  breakout similarly on the upper carrier (if used, socket at the top). Stick
  the 2 mm foam pad onto the ESP32 platen and two narrow strips onto the PWR
  side legs (keeping the USB-C center clear), put the battery in the
  full-depth tray of the rear cover, route wires with strain relief/slack, fit
  the cover with its alignment ribs inside the cavity, and screw it with
  4 × M3×8 countersunk screws into the inserts.

## 8. Open points / deliberate assumptions

- Dimensions are derived from listings/images/datasheet; before the final
  print, print a small fit test (display ring with hidden flat-bottom FPC
  pocket relief, board rails, battery compartment, insert bore). The
  35.6 × 38.1 mm LCM outline with its 24 mm flat bottom FPC exit comes from
  the LH128R-IG01 drawing and product photos; verify the physical module's
  flat edge and FPC tail fit against the hidden pocket notch and C-ring slot.
- Corner insert webs are full-height solid blocks in the unused corner
  quadrants. They preserve the insert bores, outer envelope and component
  spaces; check that your chosen print settings handle the solid corners
  without excessive stringing across the corner bore.
  The ESP32 body is taken as 22.52 × 18 mm from the real board and listing;
  the earlier 24 × 12 mm estimate was wrong. The PWR breakout is taken as
  21.6 × 12.8 mm with holes 16.24 mm apart from the supplied photo; the
  listing's 12 × 15 mm size and 1.0 mm hole claim conflict with the photo.
  Verify the physical boards, especially PWR width and hole spacing/diameter,
  before a final print and adjust `PWR_*` constants if needed. The PWR USB-C
  shell's inward projection (~7.4 mm) and height (~3.3 mm) are taken from the
  photo and standard 16-pin receptacle proportions; the split side-leg retainer
  keeps the whole central shell footprint open so the cover closes even if the
  exact connector length varies.
- Insert bores default to CNC Kitchen M3 standard at ø 4.2 × 6.8 mm. Printed
  holes shrink depending on printer/material; test the insert fit first. M3
  short inserts are 3 mm long (same diameter, 4 mm depth is enough); Voron
  inserts need ø 4.4 mm.
- The retainer platens/legs rely on 2 mm self-adhesive foam tape; without the
  foam the ESP32 and PWR boards can still lift rearward. Foam compression and
  actual component heights are not physically tested; keep tall wires or pin
  headers off the PWR pads under the side legs/close to the platen.
- Vent placement and airflow are not thermally tested; the case has no fan.
- The BAT pads are shown on the component side in product photos but are not
  measured; confirm their location and polarity on the real board before
  soldering.
- The ESP32-S3 SuperMini pinout (display SPI, CS, DC, RST) is documented as a
  suggestion in the README and must be verified against the specific board.
- The onboard charge current and the exact circuitry of the B+/B− pads are not
  specified; measure the charging behaviour.
- USB-C sockets are not sealed; do not force cables in at an angle.
- The PWR breakout is optional; without it the top opening is omitted
  (`-D power_port=false`).
- The second display and second ESP32 board are spares and are not installed.
- No stand is included; the previously planned 12° stand was removed from the
  model, scripts, tests, exports and previews.

## 9. Firmware and site integration (companion repositories)

The enclosure design above is unchanged. Companion repositories contain:

- `esp32_firmware`: ESP-IDF v5.5.7 firmware for the ESP32-S3 SuperMini with a
  custom GC9A01 particle renderer (512 particles, two DMA strips, no LVGL or
  full framebuffer), NVS configuration, WPA2 setup SoftAP + captive HTTP
  portal, Wi-Fi station backoff/recovery, BOOT-held 3 s setup entry (only
  while running, never at reset), optional demo and a vendored dual-stack /
  IPv6-only-capable MicroLink fork behind `signet_vpn`. Display pins default to
  the wiring proposal (`SCL` GPIO12, `SDA` GPIO11, `DC` GPIO9, `CS` GPIO10,
  `RST` GPIO8) and remain unverified on hardware.
- VPN policy: tunnel IPv4 and/or IPv6 addresses are installed as assigned
  (IPv4-only, dual-stack and IPv6-only supported); control/DERP/STUN resolve
  and try both families. Known limitation: direct peer-to-peer DISCO/WG UDP
  endpoints are still IPv4-only; IPv6-only deployments relay WireGuard traffic
  through DERP over IPv6 TCP/TLS.
- `esp32_site`: static single-page build/assembly/wiring/firmware guide with a
  browser flasher using vendored ESP Web Tools 10.5.2 and a merged ESP32-S3
  image generated at deploy/build time by the firmware build (not committed).
- Security: configuration and the ACME certificate key are stored in NVS with
  HMAC-based NVS encryption using a per-device eFuse HMAC key burned on first
  boot. This keeps a universal hobby image flashable, but flash encryption and
  Secure Boot remain disabled: an attacker running unsigned firmware or reading
  live console/RAM can still recover secrets. The portal does not return or
  log secrets; use a revocable VPN auth key or browser login.

All firmware/site checks are host/build-time only. No physical display,
button, Wi-Fi, VPN, IPv6-only network, memory, thermal, battery or serial
flashing test has been performed.
