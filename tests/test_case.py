#!/usr/bin/env python3
"""Functional and geometry tests for Signet One (single display).

The tests rebuild the STL files from scratch via scripts/build.sh and then
check the exported bodies with scripts/check.py (watertightness, bounding box,
point probes via ray casting). The red run before the single-display switch is
documented in docs/plan.md.
"""
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check  # noqa: E402

FRONT = None
BACK = None
BUILD_LOG = ""


def _inside(tris, x, y, z):
    return check.point_inside(tris, (float(x), float(y), float(z)))


def _back_asm(px, py, pz):
    """Assembly coordinates (x,y,z) -> rear cover print coordinates (x,-y,24.25-z)."""
    return px, -py, 24.25 - pz


def setUpModule():
    global FRONT, BACK, BUILD_LOG
    build = ROOT / "scripts" / "build.sh"
    if not build.exists():
        raise AssertionError(f"Build script missing: {build}")
    proc = subprocess.run(
        ["bash", str(build)], cwd=ROOT, capture_output=True, text=True, timeout=900
    )
    BUILD_LOG = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode != 0:
        raise AssertionError(f"build.sh failed (exit {proc.returncode}):\n{BUILD_LOG[-4000:]}")
    FRONT = check.load_stl(check.STL_DIR / "front_shell.stl")
    BACK = check.load_stl(check.STL_DIR / "back_cover.stl")


class CaseTest(unittest.TestCase):
    def assertInside(self, tris, point, expected, label=""):
        got = check.point_inside(tris, tuple(float(v) for v in point))
        expectation = "material" if expected else "air"
        self.assertEqual(
            got,
            expected,
            f"{label or 'Probe'}: point {point} should be {expectation} (is {'material' if got else 'air'})",
        )


class TestExports(CaseTest):
    def test_front_is_watertight_single_body_with_expected_envelope(self):
        res = check.analyze(FRONT, "front_shell.stl")
        self.assertEqual(check.check_spec(res, check.EXPECTED["front"]), [], res)
        self.assertGreater(res["volume_mm3"], 15000)

    def test_back_is_watertight_single_body_with_expected_envelope(self):
        res = check.analyze(BACK, "back_cover.stl")
        self.assertEqual(check.check_spec(res, check.EXPECTED["back"]), [], res)
        self.assertGreater(res["volume_mm3"], 8000)


class TestFrontShell(CaseTest):
    # Single display, centre (0, 8)
    def test_display_aperture_and_glass_pocket_are_free(self):
        self.assertInside(FRONT, (0, 8, 0.5), False, "aperture")
        for x, y in ((17.5, 8), (-17.5, 8), (0, 25.5), (0, -9.5)):
            self.assertInside(FRONT, (x, y, 1.8), False, f"glass pocket ({x},{y})")

    def test_front_lip_and_ring_position_module_without_intruding(self):
        self.assertInside(FRONT, (18.5, 8, 1.8), True, "front wall beside glass pocket")
        for x, y in ((20.2, 8), (-20.2, 8), (0, 28.2),
                     (14.3, -6.3), (-14.3, -6.3)):
            self.assertInside(FRONT, (x, y, 3.0), True, f"centring ring ({x},{y})")
        for x, y in ((18.8, 8), (-18.8, 8), (0, 26.8), (0, -10.8)):
            self.assertInside(FRONT, (x, y, 3.0), False, f"PCB space ({x},{y})")

    def test_display_cutout_has_non_circular_fpc_edge_relief(self):
        # The LCM is 35.6 x 38.1 mm with a 24 mm flat bottom where the FPC
        # exits. The visible front aperture stays purely circular; only the
        # hidden pocket behind the front lip and the ring get the D relief.
        for p in ((9.5, -7.5, 0.5), (0, -11.0, 0.5)):
            self.assertInside(FRONT, p, True,
                              f"circular front aperture keeps lip material {p}")
        self.assertInside(FRONT, (0, -11.0, 1.0), True,
                          "front lip masks FPC relief")
        for p in ((10.5, -8.5, 1.8), (0, -10.5, 1.8), (0, -11.0, 1.4)):
            self.assertInside(FRONT, p, False, f"FPC-edge pocket relief {p}")
        self.assertInside(FRONT, (12.6, -7.5, 0.5), True,
                          "front wall outside circular aperture")
        self.assertInside(FRONT, (13.0, -8.5, 1.8), True,
                          "front wall outside flat-edge pocket")
        # The C-shaped ring must leave a slot for the 23 mm PCB tab and FPC.
        for p in ((7.0, -12.0, 3.0), (0, -12.2, 3.0), (-7.0, -12.0, 3.0)):
            self.assertInside(FRONT, p, False, f"display tab/FPC ring slot {p}")
        for x, y in ((14.3, -6.3), (-14.3, -6.3)):
            self.assertInside(FRONT, (x, y, 3.0), True, f"ring side arc ({x},{y})")

    def test_shell_walls_and_cavity(self):
        self.assertInside(FRONT, (33.0, 0, 10), True, "side wall")
        self.assertInside(FRONT, (12, 46.8, 10), True, "top wall")
        self.assertInside(FRONT, (-12, -46.8, 10), True, "bottom wall")
        self.assertInside(FRONT, (20, 20, 10), False, "interior at the side")
        self.assertInside(FRONT, (0, 8, 8.8), False, "space behind display")
        self.assertInside(FRONT, (0, -30, 12), False, "interior above ESP board")

    def test_insert_blocks_have_holes_for_cnc_kitchen_m3_inserts(self):
        # CNC Kitchen M3 standard: 5.7 mm long, CAD bore ø4.2 x 6.8 mm deep.
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = 23.0 * sx, 38.0 * sy
                label = f"screw corner ({x:+.1f},{y:+.1f})"
                self.assertInside(FRONT, (x, y, 20.0), False, f"insert hole {label}")
                self.assertInside(FRONT, (x, y, 15.2), False, f"insert hole bottom {label}")
                self.assertInside(FRONT, (x, y, 14.9), False, f"deep insert bore {label}")
                self.assertInside(FRONT, (x + 2.8 * sx, y, 16.0), True, f"block material {label}")
                self.assertInside(FRONT, (x, y, 5.0), True, f"boss below insert hole {label}")
                self.assertInside(FRONT, (x, y, 14.6), True, f"floor below insert hole {label}")

    def test_insert_posts_are_fused_to_outer_corner_walls(self):
        # The four heat-set insert bosses must be integral with the outer
        # corner walls, not isolated towers standing in the cavity.
        for sx in (-1, 1):
            for sy in (-1, 1):
                label = f"corner ({sx:+d},{sy:+d})"
                # Insert bore and boss material stay intact.
                self.assertInside(FRONT, (sx * 23.0, sy * 38.0, 20.0), False,
                                  f"{label} insert bore preserved")
                self.assertInside(FRONT, (sx * 23.0, sy * 38.0, 5.0), True,
                                  f"{label} boss below insert bore preserved")
                # Material linking the boss to its outer corner/wall.
                for p in (
                    (sx * 24.0, sy * 42.6, 8.0),
                    (sx * 24.0, sy * 42.6, 18.0),
                    (sx * 26.2, sy * 41.2, 10.0),
                ):
                    self.assertInside(FRONT, p, True,
                                      f"{label} boss fused to outer corner {p}")
                # Cavity-facing clearances stay open (no inward growth).
                for p in (
                    (sx * 18.0, sy * 33.0, 10.0),
                    (sx * 16.0, sy * 44.0, 10.0),
                ):
                    self.assertInside(FRONT, p, False,
                                      f"{label} inner clearance preserved {p}")

    def test_battery_hold_posts_press_cell_forward_of_cover_plate(self):
        for sx in (-1, 1):
            x, y = 18.0 * sx, 23.5
            label = f"battery hold post ({x:+.0f},{y})"
            self.assertInside(FRONT, (x, y, 3.0), True, f"{label} base")
            self.assertInside(FRONT, (x, y, 13.0), True, f"{label} shaft")
            self.assertInside(FRONT, (x, y, 13.6), True, f"{label} tip")
            self.assertInside(FRONT, (x, y, 13.8), False, f"{label} clear above tip")
            # Tapered post: broad base near the floor, slimmer at mid-height.
            # Inside nominal cell footprint, outside display ring
            self.assertInside(FRONT, (x + 2.0 * sx, y, 10.0), True, f"{label} tapered shaft")
            self.assertInside(FRONT, (x + 2.8 * sx, y, 10.0), False, f"{label} clear at side")
            self.assertInside(FRONT, (x + 3.0 * sx, y, 3.0), True, f"{label} broad base")
            self.assertInside(FRONT, (x + 3.9 * sx, y, 3.0), False, f"{label} clear beside base")
        # Free of the display ring (outer r = 21.4 around (0, 8))
        self.assertInside(FRONT, (0, 8, 3.0), False, "display module space")
        # The wide post base merges into the display ring for print rigidity.
        self.assertInside(FRONT, (16.4, 22.1, 3.0), True, "hold post base braced on display ring")

    def test_esp_board_slot_and_bottom_usb_c_opening(self):
        # Opening covers the top-mounted USB-C receptacle (receptacle z 9.6 … 12.9)
        for z in (9.7, 11.25, 12.8):
            self.assertInside(FRONT, (0, -47.0, z), False, f"bottom USB-C data opening z={z}")
        self.assertInside(FRONT, (0, -47.0, 7.8), True, "bottom wall below USB-C")
        self.assertInside(FRONT, (0, -47.0, 14.8), True, "bottom wall above USB-C")
        self.assertInside(FRONT, (7.0, -47.0, 11.25), True, "bottom wall beside USB-C")
        self.assertInside(FRONT, (0, -35, 8.8), False, "ESP32 board channel")
        self.assertInside(FRONT, (8.85, -35, 8.8), False, "air between board and rail")
        self.assertInside(FRONT, (9.95, -35, 9.0), True, "ESP32 guide rail right")
        self.assertInside(FRONT, (-9.95, -35, 9.0), True, "ESP32 guide rail left")

    def test_actual_18mm_wide_board_envelope_fits_board_channel(self):
        # The AYWHP/XD048 ESP32-S3 Super Mini is 22.52 x 18 mm, not 24 x 12 mm.
        # Every point across and along the 18 x 22.52 mm PCB envelope (z 8.0..9.6)
        # must be free, including at the old 12 mm rail positions.
        for x in (-8.9, -7.5, -6.5, -6.0, 0.0, 6.0, 6.5, 7.5, 8.9):
            for y in (-43.8, -35.0, -21.7):
                self.assertInside(FRONT, (x, y, 8.8), False, f"18 mm board envelope ({x},{y})")
        for x in (-8.5, -7.5, 7.5, 8.5):
            self.assertInside(FRONT, (x, -45.0, 5.0), True, f"corner stop under wide board x={x}")

    def test_esp_plinth_and_bottom_stops(self):
        self.assertInside(FRONT, (0, -35, 5.0), True, "ESP32 carrier")
        self.assertInside(FRONT, (9.0, -35, 5.0), True, "ESP32 carrier wide enough for 18 mm board")
        self.assertInside(FRONT, (0, -35, 8.6), False, "above ESP32 carrier")
        self.assertInside(FRONT, (0, -19.0, 6.5), False, "carrier ends below display tab")
        # Stops sit under the wide board's outer corners, outside the centred
        # USB-C opening, and below the bottom USB-C slot in Z.
        self.assertInside(FRONT, (7.5, -45.0, 5.0), True, "ESP32 stop right")
        self.assertInside(FRONT, (-7.5, -44.5, 7.5), True, "ESP32 stop left")
        self.assertInside(FRONT, (0, -44.5, 5.0), False, "centre between stops free")
        self.assertInside(FRONT, (7.5, -45.0, 9.2), False, "stop stays below USB-C slot")

    def test_esp_board_is_captured_axially_at_its_back_edge(self):
        # Plugging into the bottom USB-C port pushes the board inward (+Y).
        # The old carrier only had stops on the USB-port side, so the board
        # could slide rearward. Rear stops now sit just beyond its top edge.
        for p in ((7.5, -20.8, 5.0), (-7.5, -20.8, 5.0),
                  (7.5, -20.8, 9.0), (-7.5, -20.8, 9.0),
                  (7.5, -20.8, 10.4), (-7.5, -20.8, 10.4)):
            self.assertInside(FRONT, p, True, f"ESP rear stop {p}")
        # 0.25 mm clearance between the board's top edge and the stops.
        for p in ((7.5, -21.35, 8.8), (-7.5, -21.35, 8.8),
                  (7.5, -21.60, 8.8), (-7.5, -21.60, 8.8)):
            self.assertInside(FRONT, p, False, f"ESP rear stop clearance {p}")
        # Centre stays open above the carrier plinth for display leads.
        for p in ((0, -20.8, 8.5), (0, -20.8, 9.0), (0, -20.8, 10.4)):
            self.assertInside(FRONT, p, False, f"ESP rear centre wire clearance {p}")
        # Rear stops stay clear of the display tab/wire bay and antenna bay.
        for p in ((0, -16.0, 5.0), (5.0, -15.0, 8.0), (0, -23.0, 10.0)):
            self.assertInside(FRONT, p, False, f"space behind ESP top edge {p}")

    def test_space_behind_display_tab_stays_free_for_header_and_wires(self):
        # Display tab: x −11.5 … 11.5, y −18.5 … −11; header and wires sit behind it.
        for p in ((0, -16, 5), (0, -17, 6), (5, -15, 8), (8, -16, 10.5), (-6, -13, 11.5)):
            self.assertInside(FRONT, p, False, f"tab space {p}")

    def test_power_breakout_envelope_above_display_is_free(self):
        # The pictured red 6-pin USB-C breakout is 21.6 x 12.8 mm, not 15 x 12 mm.
        # y 31.3 … 44.1, z 8.0 … 9.6; its outer edges and the old 15 mm rail
        # positions must all be air.
        for z in (8.2, 8.8, 9.4):
            for x, y in ((0, 32.3), (0, 40.0), (0, 44.0), (10.4, 34.0), (10.4, 44.0),
                         (-10.4, 36.0), (8.4, 40.0), (-8.4, 40.0)):
                self.assertInside(FRONT, (x, y, z), False, f"21.6 mm PWR envelope ({x},{y},{z})")

    def test_power_breakout_bay_top_center_and_usb_c_opening(self):
        for z in (9.0, 11.25, 13.8):
            self.assertInside(FRONT, (0, 47.0, z), False, f"top USB-C PWR opening z={z}")
        self.assertInside(FRONT, (0, 47.0, 8.0), True, "top wall below PWR opening")
        self.assertInside(FRONT, (0, 47.0, 14.8), True, "top wall above PWR opening")
        self.assertInside(FRONT, (6.5, 47.0, 11.0), True, "top wall beside PWR opening")
        # Carrier, rails, stops
        self.assertInside(FRONT, (0, 40.0, 5.0), True, "PWR carrier")
        self.assertInside(FRONT, (0, 29.5, 5.0), False, "below PWR carrier (above ring)")
        self.assertInside(FRONT, (0, 40.0, 8.2), False, "PWR board channel")
        self.assertInside(FRONT, (11.1, 40.0, 5.0), True, "PWR carrier wide enough")
        self.assertInside(FRONT, (11.75, 40.0, 9.0), True, "PWR rail right")
        self.assertInside(FRONT, (-11.75, 40.0, 9.0), True, "PWR rail left")
        # Rails sit fully on the carrier plinth, end before the board's top
        # edge instead of overhanging it, and extend down to the board's
        # lower edge rather than leaving a 1.7 mm gap.
        self.assertInside(FRONT, (12.1, 40.0, 5.0), True,
                          "PWR carrier supports full rail width")
        self.assertInside(FRONT, (12.35, 40.0, 7.3), True,
                          "PWR carrier supports the rail's outer edge")
        for p in ((11.75, 44.5, 9.0), (11.75, 45.4, 9.0),
                  (-11.75, 44.5, 9.0)):
            self.assertInside(FRONT, p, False, f"PWR rail past board top {p}")
        for p in ((11.75, 32.0, 9.0), (-11.75, 32.0, 9.0)):
            self.assertInside(FRONT, p, True, f"PWR rail beside lower board edge {p}")
        self.assertInside(FRONT, (8.0, 30.7, 9.2), True, "PWR stop right")
        self.assertInside(FRONT, (-8.0, 30.7, 9.2), True, "PWR stop left")
        self.assertInside(FRONT, (0, 30.7, 9.2), False, "centre between PWR stops free")

    def test_power_breakout_mounting_holes_are_engaged_by_posts(self):
        # The breakout has two plated mounting holes ~16.2 mm apart, ~2.7 mm
        # below the connector edge; posts on the carrier locate the board.
        for sx in (-1, 1):
            x = sx * 8.12
            y = 44.1 - 2.7
            for z in (8.4, 9.0, 10.2):
                self.assertInside(FRONT, (x, y, z), True, f"PWR locating post z={z}")
            self.assertInside(FRONT, (x - sx * 1.3, y, 10.2), False, "air beside PWR locating post")
            self.assertInside(FRONT, (x, y - 1.3, 10.2), False, "air beside PWR locating post (Y)")
            self.assertInside(FRONT, (x, y, 10.9), False, "PWR locating post ends above PCB")


class TestBackCover(CaseTest):
    def in_back(self, p, expected, label):
        self.assertInside(BACK, _back_asm(*p), expected, label)

    def test_plate_and_battery_tray(self):
        self.in_back((0, 0, 23.0), True, "rear cover plate")
        self.in_back((0, 10.0, 20.5), False, "battery compartment inside")
        for px in (-19.8, 19.8):
            for py in (-4.6, 24.8):
                self.in_back((px, py, 20.5), False, f"battery compartment corner ({px},{py})")
        self.in_back((21.2, 10.0, 20.5), True, "battery tray side wall")
        self.in_back((8.0, 27.2, 20.5), True, "battery tray top wall")
        self.in_back((0, 27.2, 20.5), False, "thumb notch at top")
        self.in_back((8.0, -6.2, 20.5), True, "battery tray bottom wall")
        self.in_back((0, 10.0, 23.0), True, "rear cover behind battery")

    def test_battery_tray_corners_have_full_wall_thickness(self):
        # Inner and outer tray outlines are concentric rounded rectangles, so
        # the wall is 1.8 mm everywhere, including all four corners.
        diag = 0.70710678
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx = sx * 19.4
                cy = 10.7 + sy * 14.4
                label = f"tray corner ({sx:+d},{sy:+d})"
                self.in_back((cx + sx * 1.8 * diag, cy + sy * 1.8 * diag, 20.5),
                             True, f"{label} wall material")
                self.in_back((cx + sx * 1.8 * diag, cy + sy * 1.8 * diag, 14.0),
                             True, f"{label} wall at the open end")
                self.in_back((cx + sx * 0.7 * diag, cy + sy * 0.7 * diag, 20.5),
                             False, f"{label} inside cavity")
                self.in_back((cx + sx * 3.3 * diag, cy + sy * 3.3 * diag, 20.5),
                             False, f"{label} outside tray")

    def test_rear_vents_are_open_and_not_blocked_by_retainers(self):
        # Slots sit at y = -41.5, below the ESP32 retainer platen (ends -36.8)
        for x in (-8, -4, 0, 4, 8):
            self.in_back((x, -41.5, 21.0), False, f"vent slot x={x} interior side")
            self.in_back((x, -41.5, 22.5), False, f"vent slot x={x} front")
            self.in_back((x, -41.5, 23.6), False, f"vent slot x={x} back")
        self.in_back((2, -41.5, 22.5), True, "web between vent slots")
        self.in_back((0, -44.0, 22.5), True, "cover below the slots")
        # Old positions are solid: neither the battery/PWR bay nor the platen
        self.in_back((0, 29.6, 22.5), True, "no vent above battery")
        self.in_back((0, -33.0, 21.0), True, "no vent hidden behind ESP32 platen")
        self.in_back((0, -33.0, 22.5), True, "no vent hidden behind ESP32 platen, outer")

    def test_rear_cover_alignment_ribs_centre_inside_front_cavity(self):
        # Four tapered ribs at the midpoints of the top, bottom, left and right
        # cavity walls; full section at the plate, lead-in at the free end.
        # Top and bottom ribs: x +/-4, y just inside +/-45.6, z 18.35 ... 21.85.
        for sy in (-1, 1):
            tag = "top" if sy > 0 else "bottom"
            self.in_back((0, sy * 44.8, 21.0), True, f"{tag} rib body")
            self.in_back((0, sy * 44.5, 18.45), True, f"{tag} rib lead-in")
            self.in_back((0, sy * 44.5, 18.30), False, f"{tag} rib tip clearance")
            self.in_back((0, sy * 43.5, 21.0), False, f"{tag} rib inside clearance")
            self.in_back((0, sy * 45.5, 21.0), False, f"{tag} rib wall clearance")
        # Left and right ribs: y +/-4, x just inside +/-31.6, same z range.
        for sx in (-1, 1):
            tag = "right" if sx > 0 else "left"
            self.in_back((sx * 30.7, 0, 21.0), True, f"{tag} rib body")
            self.in_back((sx * 30.5, 0, 18.45), True, f"{tag} rib lead-in")
            self.in_back((sx * 30.5, 0, 18.30), False, f"{tag} rib tip clearance")
            self.in_back((sx * 29.5, 0, 21.0), False, f"{tag} rib inside clearance")
            self.in_back((sx * 31.5, 0, 21.0), False, f"{tag} rib wall clearance")

    def test_battery_tray_walls_surround_full_cell_thickness(self):
        # Walls extend forward to z = 13.2 so the 8 mm cell cannot tip out.
        for p in ((21.2, 10.0, 14.0), (-21.2, 10.0, 14.0),
                  (8.0, 27.2, 14.0), (8.0, -6.2, 14.0)):
            self.in_back(p, True, f"full-depth battery tray wall {p}")
        self.in_back((0, 10.0, 14.0), False, "battery compartment open at z=14")
        self.in_back((0, 27.2, 14.0), False, "thumb notch reaches the front")

    def test_board_retainer_platens_clear_connectors_and_antennas(self):
        # ESP32 retainer: x ±8.2, y -36.8 … -23.6, face at z = 11.4. It spans
        # most of the actual 18 mm-wide board but stays clear of the USB-C
        # receptacle and the antenna at the new top edge.
        for p in ((0, -30.0, 15.0), (7.8, -30.0, 12.0), (-7.8, -33.0, 12.0),
                  (0, -24.0, 12.0)):
            self.in_back(p, True, f"ESP32 retainer body {p}")
        self.in_back((-8.5, -30.0, 12.0), False, "ESP32 retainer outside 18 mm platen width")
        for p in ((0, -30.0, 11.0), (0, -30.0, 11.3)):
            self.in_back(p, False, f"foam space in front of ESP32 retainer {p}")
        for p in ((0, -40.0, 12.0), (0, -23.0, 12.0)):
            self.in_back(p, False, f"ESP32 retainer clear of USB-C/antenna {p}")
        # PWR retainer: two side platens x ±(5.5 … 9.8), y 32.6 … 40.2.
        # The USB-C receptacle is ~8.94 mm wide and projects ~7.4 mm inward
        # from the top edge, standing ~3.3 mm above the PCB; the center of the
        # platen must stay open for it, and the side legs stop short of the
        # locating posts at y = 41.4.
        for p in ((7.6, 35.0, 15.0), (-7.6, 35.0, 15.0),
                  (7.6, 39.8, 12.0), (-7.6, 39.8, 12.0)):
            self.in_back(p, True, f"PWR side retainer body {p}")
        for p in ((0, 37.0, 15.0), (4.5, 35.0, 12.0), (0, 40.0, 12.0),
                  (0, 42.5, 12.0), (5.0, 36.0, 12.0), (-5.0, 36.0, 12.0)):
            self.in_back(p, False, f"PWR retainer clear of USB-C center {p}")
        for p in ((7.6, 41.4, 12.0), (-7.6, 41.4, 12.0),
                  (7.6, 40.6, 12.0), (-7.6, 40.6, 12.0)):
            self.in_back(p, False, f"PWR retainer clear of locating posts/top {p}")
        for p in ((10.3, 37.0, 12.0), (-10.3, 37.0, 12.0)):
            self.in_back(p, False, f"PWR retainer outside 21.6 mm platen width {p}")
        for p in ((7.6, 35.0, 11.0), (-7.6, 35.0, 11.0),
                  (7.6, 35.0, 11.3), (-7.6, 35.0, 11.3)):
            self.in_back(p, False, f"foam space in front of PWR retainer {p}")
        for p in ((7.6, 44.0, 12.0), (7.6, 31.8, 12.0)):
            self.in_back(p, False, f"PWR retainer clear of USB-C/bottom edge {p}")

    def test_four_countersunk_screw_holes(self):
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = 23.0 * sx, 38.0 * sy
                label = f"rear cover screw ({x:+.1f},{y:+.1f})"
                self.in_back((x, y, 22.5), False, f"through hole {label}")
                self.in_back((x + 2.4 * sx, y, 22.5), True, f"material beside hole {label}")
                self.in_back((x + 2.5 * sx, y, 23.7), False, f"90° countersink {label}")
                self.in_back((x + 3.0 * sx, y, 23.7), True, f"material beside countersink {label}")

    def test_three_display_clamp_posts_preload_pcb_and_clear_tray(self):
        posts = [(0.0, -9.8), (6.0, -10.0), (-6.0, -10.0)]
        for x, y in posts:
            label = f"clamp post ({x},{y})"
            self.in_back((x, y, 10.0), True, label)
            self.in_back((x, y, 4.5), True, f"{label} tip")
            self.in_back((x, y, 4.0), False, f"{label} preload gap")
            # Full-height taper: wider than the old thin shaft at mid-height.
            self.in_back((x + 2.0, y, 10.0), True, f"{label} tapered shaft")
            self.in_back((x + 2.8, y, 10.0), False, f"{label} clear at the side")
        # Broad base near the plate (wide enough to print without a thin shaft)
        self.in_back((0, -9.8 - 3.0, 21.0), True, "clamp post broad base")
        self.in_back((0, -9.8 - 3.6, 21.0), False, "clear below clamp post base")
        self.in_back((0, -8.5, 20.0), True, "post body near cover plate")
        # Tapered bases fuse to the tray wall near the plate; the cell cavity
        # itself stays clear (tray inner bottom is y = -4.9).
        self.in_back((0, -6.95, 15.0), False, "air between post and tray at mid-height")
        self.in_back((6.0, -6.95, 15.0), False, "air between side post and tray at mid-height")
        # No material in the display space except the posts
        for p in ((0, 8, 10), (0, 20, 10), (0, -2, 10)):
            self.in_back(p, False, f"display space rear cover {p}")

    def test_battery_and_power_bay_keepout_against_rear_cover(self):
        for p in (
            (0, 10, 17.0), (19.8, -4.8, 17.0), (-19.8, 24.8, 17.0),
            (19.8, 24.8, 20.5), (-19.8, -4.8, 20.5),
            (0, 40, 9.0), (0, 40, 5.0), (7.2, 40, 8.8), (-7.2, 36, 9.4),
            (25, 20, 10.0), (-25, 20, 10.0),
        ):
            self.in_back(p, False, f"battery/PWR envelope {p}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
