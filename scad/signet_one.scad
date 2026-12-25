// SIGNET ONE – parametric single-display enclosure (OpenSCAD 2021.01+)
// One GC9A01 eye, ESP32-S3 SuperMini, 803040 LiPo, optional 5 V USB-C input.
// Assembly coordinates: X width, Y height (+Y is up), Z depth (front z=0, rear +Z).
// The front shell is print-ready in assembly orientation; the rear cover is
// rotated 180° about X for export (outside face on the print bed).
//
// Layout from top to bottom:
//   y  45   PWR bay (optional, USB-C 5 V) with top-wall slot
//   y  30   partition wall to the display area
//   y  8    display (GC9A01), round PCB ø38, aperture ø33.4
//   y -10   three rear-cover clamp posts at the lower PCB edge
//   y -16   contact tab/header (freely accessible)
//   y -33   ESP32-S3 SuperMini, USB-C at the bottom
//   y -45…  rear-cover battery tray (803040) behind display/ESP

/* [Output] */
part = "assembly"; // [front,back,assembly,exploded]
power_port = true; // optional 5 V input at the top (JYCONNECTS USB-C breakout)
show_text = true;

/* [Quality] */
$fn = 64;

/* [Enclosure] */
W = 68;
H = 96;
R_OUT = 18;
WALL = 2.4;
FRONT_H = 21.6;          // parting plane
FRONT_BEVEL = 1.2;
CAV_W = W - 2 * WALL;    // 63.2
CAV_H = H - 2 * WALL;    // 91.2
CAV_R = R_OUT - WALL;    // 15.6

BACK_GAP = 0.25;
BACK_T = 2.4;
BACK_Z0 = FRONT_H + BACK_GAP; // 21.85
BACK_Z1 = BACK_Z0 + BACK_T;   // 24.25
BACK_W = W - 0.3;             // 67.7
BACK_H = H - 0.3;             // 95.7
BACK_R = R_OUT - 0.15;        // 17.85
BACK_BEVEL = 1.0;

/* [Display GC9A01] */
DY = 8.0;                // display centre (X = 0)
GLASS_R = 17.8;          // 35.6 mm diameter/width of the LCM panel
// LH128R-IG01 / GERUI LCM outline is 35.6 x 38.1 mm with a 24 mm flat bottom
// where the FPC exits. Relative to DY the top is +17.8 and the bottom -20.3.
GLASS_H = 38.1;
GLASS_BOTTOM_REL = GLASS_R - GLASS_H; // -20.3 -> absolute y = -12.3
GLASS_FLAT_W = 24.0;
DISPLAY_CLEAR = 0.15;    // radial/side clearance for the glass in its pocket
FPC_NOTCH_TOP_REL = -8.0; // safely overlaps the circular glass outline
// The visible front aperture stays circular (R16.7); only the hidden pocket
// behind the 1.2 mm front lip gets the D-shaped flat-bottom relief.
POCKET_FPC_HX = GLASS_FLAT_W / 2 + DISPLAY_CLEAR; // 12.15
POCKET_BOTTOM_REL = GLASS_BOTTOM_REL - DISPLAY_CLEAR; // -20.45
POCKET_Z0 = 1.2;         // starts behind the front lip / glass front face
POCKET_Z1 = 2.8;
POCKET_R = 17.95;
APERTURE_R = 16.7;
CONE_R = 17.8;
RING_IN = 19.15;
RING_OUT = 21.4;
RING_Z0 = 2.0;
RING_Z1 = 4.5;
// C-ring bottom slot for the 23 mm PCB tab + FPC tail: 0.25 mm per side.
RING_SLOT_HX = 11.5 + 0.25; // 11.75
RING_SLOT_REL_Y0 = -(RING_OUT + 1.0); // -22.4, below the ring bottom
RING_SLOT_REL_Y1 = -15.0; // -7.0, above where the 23 mm tab meets the round PCB
CLAMP_TIP_Z = 4.2;       // 0.2 mm preload on the PCB back face (4.4)
CLAMP_TIP_R = 1.8;       // contact radius at the PCB
CLAMP_BASE_R = 3.4;      // broad base at the cover plate for printability
CLAMP_POST_Z1 = BACK_Z0 + 0.15;
// Three rear-cover clamp posts, absolute (x, y) at the lower PCB edge.
// The round PCB (r = 19, centre (0, 8)) ends at y = -11.
CLAMP_POSTS = [[0.0, -9.8], [6.0, -10.0], [-6.0, -10.0]];

/* [Battery 803040] */
BAT_CY = 10.7;
BAT_W = 40;
BAT_H = 30;
BAT_D = 8;
BAT_X = 20;
// Cell rests against the rear-cover plate (z = 21.85); nominal thickness 8.0.
BAT_Z0 = 13.85;
BAT_Z1 = 21.85;
// Front-shell hold-down posts at the upper cell corners. Tips preload the
// cell by 0.15 mm against the rear-cover plate when the case is closed.
BAT_HOLD_POSTS = [[18.0, 23.5], [-18.0, 23.5]];
BAT_HOLD_R = 1.8;        // contact radius at the cell
BAT_HOLD_BASE_R = 3.6;   // wide base on the floor, merged into the display ring
BAT_HOLD_TIP_Z = 13.70;
TRAY_CY = BAT_CY;        // tray walls concentric with the cell
TRAY_W_IN = 41.2;        // 0.6 mm clearance per side to the 40 mm cell
TRAY_H_IN = 31.2;        // 0.6 mm clearance top/bottom to the 30 mm cell
TRAY_WALL = 1.8;         // uniform wall thickness, including all corners
TRAY_R_IN = 1.2;         // rounded inside corners; still clears the cell corners
TRAY_W_OUT = TRAY_W_IN + 2 * TRAY_WALL;
TRAY_H_OUT = TRAY_H_IN + 2 * TRAY_WALL;
TRAY_OUT_Y0 = TRAY_CY - TRAY_H_OUT / 2;
TRAY_OUT_Y1 = TRAY_CY + TRAY_H_OUT / 2;
TRAY_IN_Y0 = TRAY_CY - TRAY_H_IN / 2;
TRAY_IN_Y1 = TRAY_CY + TRAY_H_IN / 2;
TRAY_CY_OUT = TRAY_CY;
TRAY_CY_IN = TRAY_CY;
TRAY_Z0 = 13.2;         // full-depth locating walls, open at the front
TRAY_Z1 = 22.0;
TRAY_R_OUT = TRAY_R_IN + TRAY_WALL;
TRAY_NOTCH_R = 4.5;

/* [ESP32-S3 SuperMini] */
// AYWHP/XD048 ESP32-S3 Super Mini board body: 22.52 mm along the pin rows
// × 18 mm wide (measured from the real board; the earlier 24 × 12 mm estimate
// was wrong), 9 castellated pads per long edge, USB-C on the short bottom edge.
ESP_W = 18.0;
ESP_H = 22.52;
ESP_BOARD_Y0 = -44.0;
ESP_BOARD_Y1 = ESP_BOARD_Y0 + ESP_H; // -21.48
ESP_BOARD_Z0 = 8.0;
ESP_BOARD_Z1 = 9.6;
ESP_PLINTH_HX = 9.9;
ESP_PLINTH_Y0 = -44.4;
ESP_PLINTH_Y1 = -19.5;   // ends before the display tab (starts at y = -18.5)
ESP_RAIL_IN = 9.25;      // 0.25 mm clearance to the 18 mm PCB
ESP_RAIL_OUT = 10.65;
ESP_RAIL_Y0 = -43.0;
ESP_RAIL_Y1 = -21.0;
ESP_STOP_X0 = 6.6;       // outside the centred USB-C opening, under the wide corners
ESP_STOP_X1 = 8.6;
ESP_STOP_Y0 = -45.6;
ESP_STOP_Y1 = -44.25;    // 0.25 mm clearance to the board's lower edge
ESP_STOP_Z1 = 8.3;       // stays below the bottom USB-C opening (z >= 8.5)
// Rear stops behind the board's top edge take the inward (+Y) insertion force
// when a YubiKey is plugged into the bottom USB-C port. Split side blocks keep
// the centre open for the display leads.
ESP_BACK_STOP_X0 = 6.6;
ESP_BACK_STOP_X1 = 8.6;
ESP_BACK_STOP_Y0 = ESP_BOARD_Y1 + 0.25; // 0.25 mm clearance to top edge
ESP_BACK_STOP_Y1 = ESP_BACK_STOP_Y0 + 0.85;
ESP_BACK_STOP_Z0 = 2.0;
ESP_BACK_STOP_Z1 = 10.8;
USB_DATA_Z = 11.25;      // receptacle sits on top of the PCB (z 9.6 … 12.9)
USB_DATA_W = 12.0;
USB_DATA_H = 5.5;
USB_DATA_R = 1.6;

/* [Power-Breakout JYCONNECTS – 5 V only] */
// Red 6-pin USB-C breakout measured from the supplied photo: 21.6 (X) × 12.8 (Y).
// Connector at the top, six solder pads along the bottom edge, two plated
// mounting holes near the top edge. Keep the top edge at 44.1 so the USB-C
// receptacle and top-wall slot stay aligned.
PWR_BOARD_HX = 10.8;
PWR_BOARD_H = 12.8;
PWR_BOARD_Y0 = 31.3;
PWR_BOARD_Y1 = PWR_BOARD_Y0 + PWR_BOARD_H; // 44.1
PWR_RAIL_IN = PWR_BOARD_HX + 0.25; // 0.25 mm side clearance
PWR_RAIL_OUT = PWR_RAIL_IN + 1.4;
PWR_RAIL_Y0 = PWR_BOARD_Y0 + 0.25;
PWR_RAIL_Y1 = PWR_BOARD_Y1 - 0.25;
// The carrier plate extends under the full rail width so the rails do not
// overhang it, and the rails stop flush within the board's Y span.
PWR_PLINTH_HX = PWR_RAIL_OUT;
PWR_PLINTH_Y0 = 30.0;    // 0.6 mm gap to the display ring (which ends at y = 29.4)
PWR_PLINTH_Y1 = 48.0;    // into the top wall
PWR_STOP_X0 = 6.6;
PWR_STOP_X1 = 9.8;
PWR_STOP_Y0 = 30.0;
PWR_STOP_Y1 = PWR_BOARD_Y0 - 0.25; // 31.05
PWR_STOP_Z1 = 10.2;
// Mounting holes measured from the photo: 16.24 mm apart, 2.7 mm below the
// connector edge. The posts are deliberately slightly under the observed
// 2.2–2.5 mm hole size. Measure the physical board before first use.
PWR_PIN_X = PWR_BOARD_HX - 2.68;   // 8.12 -> 16.24 mm spacing
PWR_PIN_Y = PWR_BOARD_Y1 - 2.70;   // 41.4
PWR_PIN_R = 0.85;
PWR_PIN_Z1 = 10.4;       // 0.8 mm above the seated PCB; stays in the foam gap
USB_PWR_Z = 11.25;
USB_PWR_W = 10.6;
USB_PWR_H = 5.5;
USB_PWR_R = 1.6;

/* [Rear-cover retainers] */
// The boards are inserted from the rear onto the front-shell carriers. These
// platens on the rear cover close the channels; 2 mm self-adhesive foam tape
// on each face presses the PCB onto its carrier and absorbs component height.
RETAIN_FACE_Z = 11.4;    // clears the tallest ESP components except USB-C
RETAIN_FOAM_T = 2.0;     // takes up the 1.8 mm gap to the PCB at z = 9.6
ESP_RETAIN_HX = 8.2;     // presses across the actual 18 mm-wide board
ESP_RETAIN_Y0 = -36.8;   // starts above the USB-C receptacle
ESP_RETAIN_Y1 = -23.6;   // clears the antenna at the new Y1 = -21.48 top edge
PWR_RETAIN_HX = 9.8;     // outer edge of the two side pressure legs
PWR_RETAIN_INNER_X = 5.5; // clears the ~8.94 mm-wide USB-C shell by >1 mm
PWR_RETAIN_Y0 = 32.6;
PWR_RETAIN_Y1 = 40.2;    // stops short of the locating posts at y = 41.4
// USB-C receptacle body on the breakout: projects inward from the top edge
// and stands about 3.3 mm above the PCB. Keep the central platen open here.
PWR_USB_LEN = 7.4;
PWR_USB_W = 8.94;
PWR_USB_Z1 = 12.9;

/* [Rear-cover alignment] */
// Four tapered guide ribs on the hidden inner face of the cover. They slip
// just inside the front-shell cavity at the midpoint of each wall, centring
// the cover before the four M3 screws are tightened. They need no matching
// holes in the front shell and stay clear of parts, bosses, vents and ports.
ALIGN_CLEAR = 0.2;       // radial clearance to the front-shell cavity wall
ALIGN_THICK = 1.6;       // rib thickness, measured inwards from the wall
ALIGN_HALF_LEN = 4.0;    // half-length along the wall (8 mm total)
ALIGN_DEPTH = 3.5;       // forward protrusion from the cover inner face
ALIGN_Z0 = BACK_Z0 - ALIGN_DEPTH; // 18.35, free end of the rib
ALIGN_Z1 = BACK_Z0 + 0.1;         // overlaps the plate for a clean union

/* [Screw corners] */
BLOCK_X = 23.0;
BLOCK_Y = 38.0;
BLOCK_R = 4.2;
BLOCK_Z0 = 2.0;
// Solid corner webs fuse each insert boss into the outer corner wall over the
// full height, avoiding isolated towers and print-head travel. They overlap
// 1.6 mm into the 2.4 mm wall and stop 0.8 mm short of the outer skin.
CORNER_INSET = 0.8;
// CNC Kitchen M3 standard heat-set insert, 5.7 mm long, 4.6 mm knurl OD.
// Datasheet hole 4.0 mm; 4.2 mm CAD compensates for typical FDM hole shrink.
INSERT_R = 2.1;
INSERT_DEPTH = 6.8;      // 5.7 mm insert + 1.1 mm plastic reservoir
INSERT_Z0 = FRONT_H - INSERT_DEPTH; // 14.8, blind hole to z = 21.6
INSERT_LENGTH = 5.7;
SCREW_HOLE_R = 1.7;
CSK_R = 3.2;
CSK_Z0 = 22.75;

/* [Text] */
FONT = "DejaVu Sans:style=Bold";
DEBOSS = 0.45;
FRONT_TEXT_Y = 36.0;
FRONT_TEXT_SIZE = 4.6;
BACK_TEXT_Y = 40.2;
BACK_TEXT_SIZE = 5.2;
BACK_SUB_Y = 36.9;
BACK_SUB_SIZE = 1.9;

/* [Preview colours] */
COL_FRONT = [0.58, 0.62, 0.68];
COL_BACK = [0.42, 0.46, 0.52];

/* [Exploded preview only] */
// Layered pull-out along +Z (rearwards); values do not affect the STL parts.
EXPLODE_Z_ELECTRONICS = 30; // display, ESP32 and PWR breakout as one mounting layer
EXPLODE_INSERT_GAP = 3.0;   // gap between front-shell rear plane and inserts
EXPLODE_Z_BATTERY = 66;
EXPLODE_Z_COVER = 88;
EXPLODE_SCREW_GAP = 16;     // gap between cover outer face and screw heads

// ---------------------------------------------------------------------------
// 2D/3D helpers
// ---------------------------------------------------------------------------
module rrect(w, h, r) {
  if (r > 0) {
    offset(r = r) square([w - 2 * r, h - 2 * r], center = true);
  } else {
    square([w, h], center = true);
  }
}

// Rounded rectangle as hull of four circles; also works when
// 2*r equals width or height (slots).
module rounded_slot_2d(w, h, r) {
  rr = min(r, min(w, h) / 2);
  hull() {
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * (w / 2 - rr), sy * (h / 2 - rr)]) circle(r = rr);
  }
}

module box_xyz(x0, x1, y0, y1, z0, z1) {
  translate([min(x0, x1), min(y0, y1), min(z0, z1)])
    cube([abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)]);
}

module sym_box(hx, y0, y1, z0, z1) {
  box_xyz(-hx, hx, y0, y1, z0, z1);
}

// Mirrorable box on side sx (+1 right, -1 left)
module xbox(sx, xa, xb, y0, y1, z0, z1) {
  box_xyz(sx * xa, sx * xb, y0, y1, z0, z1);
}

// Slot in the XZ plane, through along Y from ya to yb
module slot_y(cx, cz, w, h, r, ya, yb) {
  translate([cx, yb, cz]) rotate([90, 0, 0])
    linear_extrude(height = yb - ya)
      rounded_slot_2d(w, h, r);
}

// ---------------------------------------------------------------------------
// Front shell
// ---------------------------------------------------------------------------
module front_outer_body() {
  hull() {
    linear_extrude(height = 0.02)
      rrect(W - 2 * FRONT_BEVEL, H - 2 * FRONT_BEVEL, R_OUT - FRONT_BEVEL);
    translate([0, 0, FRONT_BEVEL]) linear_extrude(height = 0.02)
      rrect(W, H, R_OUT);
  }
  translate([0, 0, FRONT_BEVEL - 0.02])
    linear_extrude(height = FRONT_H - FRONT_BEVEL + 0.02)
      rrect(W, H, R_OUT);
}

// 2D bottom relief for the flat FPC exit, in display-centred coordinates
// (display_cutout/display_ring are translated to DY by front_shell).
module fpc_relief_2d(hx, top_rel, bottom_rel) {
  translate([-hx, bottom_rel])
    square([2 * hx, top_rel - bottom_rel]);
}

// D-shaped glass outline for previews: round panel plus the 24 mm flat
// bottom extension down to the 38.1 mm overall LCM height.
module display_glass_2d() {
  translate([0, DY]) union() {
    circle(r = GLASS_R);
    translate([-GLASS_FLAT_W / 2, GLASS_BOTTOM_REL])
      square([GLASS_FLAT_W, FPC_NOTCH_TOP_REL - GLASS_BOTTOM_REL]);
  }
}

module display_cutout() {
  // Cone 17.8 -> 16.7 from z=-0.2 to 0.9, then cylindrical through the wall.
  // This visible front aperture stays purely circular.
  translate([0, 0, -0.2]) cylinder(h = 1.1, r1 = CONE_R, r2 = APERTURE_R);
  translate([0, 0, 0.9]) cylinder(h = 2.0, r = APERTURE_R);
  // Glass pocket from z=1.2 (lens 35.6 mm + 0.15 mm radial clearance)
  translate([0, 0, POCKET_Z0])
    cylinder(h = POCKET_Z1 - POCKET_Z0, r = POCKET_R);
  // Hidden flat-bottom FPC/glass relief behind the front lip. It starts at
  // z=1.2 and never cuts the visible front face/aperture.
  translate([0, 0, POCKET_Z0])
    linear_extrude(height = POCKET_Z1 - POCKET_Z0)
      fpc_relief_2d(POCKET_FPC_HX, FPC_NOTCH_TOP_REL, POCKET_BOTTOM_REL);
}

module display_ring() {
  translate([0, 0, RING_Z0]) difference() {
    cylinder(h = RING_Z1 - RING_Z0, r = RING_OUT);
    translate([0, 0, -0.5]) cylinder(h = RING_Z1 - RING_Z0 + 1.0, r = RING_IN);
    // Bottom slot for the 23 mm PCB tab and FPC tail (C-shaped ring)
    translate([-RING_SLOT_HX, RING_SLOT_REL_Y0, -0.5])
      cube([2 * RING_SLOT_HX,
            RING_SLOT_REL_Y1 - RING_SLOT_REL_Y0,
            RING_Z1 - RING_Z0 + 1.0]);
  }
}

module esp_carrier() {
  // Carrier plate (embedded in the front wall), ends before the display tab
  sym_box(ESP_PLINTH_HX, ESP_PLINTH_Y0, ESP_PLINTH_Y1, 2.0, ESP_BOARD_Z0);
  // Guide rails, 0.25 mm clearance to the actual 18 mm PCB
  for (sx = [-1, 1])
    xbox(sx, ESP_RAIL_IN, ESP_RAIL_OUT, ESP_RAIL_Y0, ESP_RAIL_Y1, 7.4, 10.8);
  // Stops at the bottom edge (retain the board when unplugged), full height
  for (sx = [-1, 1])
    xbox(sx, ESP_STOP_X0, ESP_STOP_X1, ESP_STOP_Y0, ESP_STOP_Y1, 2.0, ESP_STOP_Z1);
  // Rear stops behind the top edge take the inward USB insertion force
  for (sx = [-1, 1])
    xbox(sx, ESP_BACK_STOP_X0, ESP_BACK_STOP_X1,
         ESP_BACK_STOP_Y0, ESP_BACK_STOP_Y1,
         ESP_BACK_STOP_Z0, ESP_BACK_STOP_Z1);
}

module pwr_carrier() {
  // Carrier plate above the display, in front of the battery tray
  sym_box(PWR_PLINTH_HX, PWR_PLINTH_Y0, PWR_PLINTH_Y1, 2.0, 8.0);
  // Rails alongside the breakout board
  for (sx = [-1, 1])
    xbox(sx, PWR_RAIL_IN, PWR_RAIL_OUT, PWR_RAIL_Y0, PWR_RAIL_Y1, 7.4, 10.8);
  // Stops at the bottom of the breakout, full height from the floor
  for (sx = [-1, 1])
    xbox(sx, PWR_STOP_X0, PWR_STOP_X1, PWR_STOP_Y0, PWR_STOP_Y1, 2.0, PWR_STOP_Z1);
  // Two tapered locating posts engage the breakout's mounting holes. They
  // stop 0.8 mm above the PCB so the foam/platen still presses it down.
  for (sx = [-1, 1])
    translate([sx * PWR_PIN_X, PWR_PIN_Y, 8.0])
      cylinder(h = PWR_PIN_Z1 - 8.0, r1 = 1.05, r2 = PWR_PIN_R);
}

module battery_hold_posts() {
  // Two tapered posts on the cavity floor that press the cell against the
  // rear-cover plate when the case is closed. The wide bases merge into the
  // display ring so they print as braced cones, not slender towers.
  for (p = BAT_HOLD_POSTS)
    translate([p[0], p[1], WALL])
      cylinder(h = BAT_HOLD_TIP_Z - WALL, r1 = BAT_HOLD_BASE_R, r2 = BAT_HOLD_R);
}

module insert_boss() {
  cylinder(h = FRONT_H - BLOCK_Z0, r = BLOCK_R);
}

module insert_corner_webs() {
  // Fill the corner quadrant from each boss centre to the outer corner, clipped
  // slightly inside the outer footprint so the shell envelope stays unchanged.
  // The webs merge with both the boss cylinder and the outer wall/corner.
  for (sx = [-1, 1], sy = [-1, 1])
    translate([0, 0, BLOCK_Z0])
      linear_extrude(height = FRONT_H - BLOCK_Z0)
        intersection() {
          rrect(W - 2 * CORNER_INSET, H - 2 * CORNER_INSET,
                R_OUT - CORNER_INSET);
          translate([min(sx * BLOCK_X, sx * W / 2),
                     min(sy * BLOCK_Y, sy * H / 2)])
            square([abs(W / 2 - BLOCK_X), abs(H / 2 - BLOCK_Y)]);
        }
}

module insert_hole() {
  translate([0, 0, INSERT_Z0]) cylinder(h = 7.0, r = INSERT_R);
  // Lead-in chamfer on the rear face (parting plane)
  translate([0, 0, INSERT_Z0 + INSERT_DEPTH - 0.85])
    cylinder(h = 0.9, r1 = INSERT_R, r2 = INSERT_R + 0.45);
}

module front_brand_cut() {
  // Mirror so the branding reads correctly from the front (viewing direction +Z)
  mirror([1, 0, 0])
    translate([0, FRONT_TEXT_Y, -0.05])
      linear_extrude(height = DEBOSS + 0.05)
        text("SIGNET", size = FRONT_TEXT_SIZE, font = FONT,
             halign = "center", valign = "baseline");
}

module front_shell() {
  difference() {
    union() {
      difference() {
        front_outer_body();
        // Interior, open at the rear (parting plane)
        translate([0, 0, WALL])
          linear_extrude(height = FRONT_H)
            rrect(CAV_W, CAV_H, CAV_R);
      }
      translate([0, DY, 0]) display_ring();
      esp_carrier();
      if (power_port) pwr_carrier();
      battery_hold_posts();
      for (sx = [-1, 1], sy = [-1, 1])
        translate([sx * BLOCK_X, sy * BLOCK_Y, BLOCK_Z0]) insert_boss();
      insert_corner_webs();
    }
    translate([0, DY, 0]) display_cutout();
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * BLOCK_X, sy * BLOCK_Y, 0]) insert_hole();
    // USB-C data/power at the bottom (ESP32-S3)
    slot_y(0, USB_DATA_Z, USB_DATA_W, USB_DATA_H, USB_DATA_R, -49.5, -44.0);
    // USB-C 5 V input at the top (breakout), optional
    if (power_port)
      slot_y(0, USB_PWR_Z, USB_PWR_W, USB_PWR_H, USB_PWR_R, 45.0, 49.0);
    if (show_text) front_brand_cut();
  }
}

// ---------------------------------------------------------------------------
// Rear cover (assembly orientation; rotated for export)
// ---------------------------------------------------------------------------
module back_plate_asm() {
  translate([0, 0, BACK_Z0])
    linear_extrude(height = BACK_T - BACK_BEVEL + 0.02)
      rrect(BACK_W, BACK_H, BACK_R);
  hull() {
    translate([0, 0, BACK_Z1 - BACK_BEVEL]) linear_extrude(height = 0.02)
      rrect(BACK_W, BACK_H, BACK_R);
    translate([0, 0, BACK_Z1 - 0.02]) linear_extrude(height = 0.02)
      rrect(BACK_W - 2 * BACK_BEVEL, BACK_H - 2 * BACK_BEVEL, BACK_R - BACK_BEVEL);
  }
}

module clamp_post(x, y) {
  // Single full-height taper: wide at the cover plate, narrow at the PCB.
  // Avoids a long, thin shaft that would print as an unstable tower.
  translate([x, y, CLAMP_TIP_Z])
    cylinder(h = CLAMP_POST_Z1 - CLAMP_TIP_Z, r1 = CLAMP_TIP_R, r2 = CLAMP_BASE_R);
}

// Rounded pressure platen growing from the rear-cover plate towards the PCB.
// A 2 mm foam pad (not printed) is stuck onto the face in assembly.
module retainer_platen(hx, y0, y1) {
  translate([0, (y0 + y1) / 2, RETAIN_FACE_Z])
    linear_extrude(height = BACK_Z0 - RETAIN_FACE_Z + 0.05)
      rrect(2 * hx, y1 - y0, 2.0);
}

// Two side pressure legs on the PWR retainer. They leave the center open for
// the USB-C receptacle, which projects most of the way across the small
// breakout board and is taller than the foam gap in front of the platen.
module pwr_side_retainers() {
  for (sx = [-1, 1])
    translate([sx * (PWR_RETAIN_INNER_X + PWR_RETAIN_HX) / 2, 0, 0])
      retainer_platen((PWR_RETAIN_HX - PWR_RETAIN_INNER_X) / 2,
                      PWR_RETAIN_Y0, PWR_RETAIN_Y1);
}

module alignment_ribs() {
  // Tapered lead-in at the front tip, full section at the cover plate.
  // Top and bottom ribs (guide faces towards +/-Y).
  for (sy = [-1, 1])
    hull() {
      box_xyz(
        -(ALIGN_HALF_LEN - 0.4), ALIGN_HALF_LEN - 0.4,
        sy * (CAV_H / 2 - ALIGN_CLEAR - ALIGN_THICK + 0.2),
        sy * (CAV_H / 2 - ALIGN_CLEAR - 0.5),
        ALIGN_Z0, ALIGN_Z0 + 0.05
      );
      box_xyz(
        -ALIGN_HALF_LEN, ALIGN_HALF_LEN,
        sy * (CAV_H / 2 - ALIGN_CLEAR - ALIGN_THICK),
        sy * (CAV_H / 2 - ALIGN_CLEAR),
        BACK_Z0, ALIGN_Z1
      );
    }
  // Left and right ribs (guide faces towards +/-X).
  for (sx = [-1, 1])
    hull() {
      box_xyz(
        sx * (CAV_W / 2 - ALIGN_CLEAR - ALIGN_THICK + 0.2),
        sx * (CAV_W / 2 - ALIGN_CLEAR - 0.5),
        -(ALIGN_HALF_LEN - 0.4), ALIGN_HALF_LEN - 0.4,
        ALIGN_Z0, ALIGN_Z0 + 0.05
      );
      box_xyz(
        sx * (CAV_W / 2 - ALIGN_CLEAR - ALIGN_THICK),
        sx * (CAV_W / 2 - ALIGN_CLEAR),
        -ALIGN_HALF_LEN, ALIGN_HALF_LEN,
        BACK_Z0, ALIGN_Z1
      );
    }
}

module battery_tray() {
  difference() {
    translate([0, TRAY_CY_OUT, 0])
      translate([0, 0, TRAY_Z0])
        linear_extrude(height = TRAY_Z1 - TRAY_Z0)
          rrect(TRAY_W_OUT, TRAY_H_OUT, TRAY_R_OUT);
    translate([0, TRAY_CY_IN, 0])
      translate([0, 0, TRAY_Z0 - 1.0])
        linear_extrude(height = TRAY_Z1 - TRAY_Z0 + 2.0)
          rrect(TRAY_W_IN, TRAY_H_IN, TRAY_R_IN);
    // Thumb notch in the top wall (x=0, outer edge y = 28.0)
    translate([0, TRAY_OUT_Y1, TRAY_Z0 - 1.0])
      cylinder(h = TRAY_Z1 - TRAY_Z0 + 2.0, r = TRAY_NOTCH_R);
  }
}

module back_cover_asm() {
  difference() {
    union() {
      back_plate_asm();
      // 3 clamp posts at the lower edge of the single display
      for (p = CLAMP_POSTS) clamp_post(p[0], p[1]);
      // Foam-lined retainers that close the ESP32 and PWR-board channels
      retainer_platen(ESP_RETAIN_HX, ESP_RETAIN_Y0, ESP_RETAIN_Y1);
      if (power_port) pwr_side_retainers();
      // Four guide ribs that centre the cover in the front-shell cavity
      alignment_ribs();
      battery_tray();
    }
    // 4 countersunk holes
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * BLOCK_X, sy * BLOCK_Y, 0]) {
        translate([0, 0, 21.0]) cylinder(h = 4.0, r = SCREW_HOLE_R);
        translate([0, 0, CSK_Z0]) cylinder(h = BACK_Z1 - CSK_Z0, r1 = SCREW_HOLE_R, r2 = CSK_R);
        translate([0, 0, BACK_Z1 - 0.05]) cylinder(h = 0.6, r = CSK_R);
      }
    // Vent slots directly behind the ESP32 (board y = -44 … -20), below the
    // foam-lined retainer platen (which ends at y = -36.8). Air enters through
    // the bottom USB-C opening and exits here.
    for (vx = [-8, -4, 0, 4, 8])
      translate([vx, -41.5, 21.8])
        linear_extrude(height = 3.4)
          rounded_slot_2d(1.6, 3.0, 0.8);
    if (show_text) {
      translate([0, BACK_TEXT_Y, BACK_Z1 - DEBOSS - 0.05])
        linear_extrude(height = DEBOSS + 0.55)
          text("SIGNET", size = BACK_TEXT_SIZE, font = FONT,
               halign = "center", valign = "baseline");
      translate([0, BACK_SUB_Y, BACK_Z1 - DEBOSS - 0.05])
        linear_extrude(height = DEBOSS + 0.55)
          text("ESP32-S3 · 1× GC9A01", size = BACK_SUB_SIZE, font = FONT,
               halign = "center", valign = "baseline");
    }
  }
}

// Print orientation: outside face (z = 24.25) on the bed, y mirrored
module back_cover_print() {
  translate([0, 0, BACK_Z1]) rotate([180, 0, 0]) back_cover_asm();
}

// ---------------------------------------------------------------------------
// Preview models (only for assembly/exploded, not part of the STL)
// ---------------------------------------------------------------------------
// M3 heat-set insert, local z = 0 … 6 (outer r 2.6, bore r 1.6, chamfered)
module insert_visual() {
  // CNC Kitchen M3 standard: 5.7 mm long, 4.6 mm knurl OD, 3.2 mm bore
  color([0.78, 0.60, 0.25])
    rotate_extrude($fn = 36)
      polygon([[1.6, 0], [2.3, 0], [2.3, 5.3], [2.05, 5.7], [1.6, 5.7]]);
}

// M3×8 countersunk screw, local z = 0 (head top) … -8 (tip)
module screw_visual() {
  color([0.72, 0.74, 0.77])
    rotate_extrude($fn = 36)
      polygon([[0, -8], [1.5, -8], [1.5, -1.7], [3.0, 0], [0, 0]]);
  // Dark hex-socket hint on the head
  color([0.16, 0.17, 0.19])
    translate([0, 0, 0.02]) rotate([0, 0, 30])
      cylinder(h = 0.04, r = 1.5, $fn = 6);
}

// Axial Schottky diode D1 (optional), local axis Z, body centred at z = 0
module diode_visual() {
  color([0.20, 0.20, 0.22])
    cylinder(h = 4.0, r = 1.15, center = true);
  // Cathode band (silver ring)
  color([0.80, 0.82, 0.85])
    translate([0, 0, 1.2]) cylinder(h = 0.6, r = 1.20, center = true);
  // Axial leads
  color([0.72, 0.74, 0.77]) {
    translate([0, 0, -5.5]) cylinder(h = 3.5, r = 0.28);
    translate([0, 0, 2.0]) cylinder(h = 3.5, r = 0.28);
  }
}

module display_visual() {
  // Circular front lens/aperture face (the bezel masks everything outside it)
  // over the D-shaped 35.6 x 38.1 mm panel body with its 24 mm flat bottom
  // and FPC exit behind it.
  color([0.015, 0.015, 0.02])
    translate([0, DY, 1.2]) cylinder(h = 0.12, r = GLASS_R);
  color([0.03, 0.03, 0.042])
    translate([0, 0, 1.32])
      linear_extrude(height = 1.08)
        display_glass_2d();
  color([0.025, 0.04, 0.075])
    translate([0, DY, 1.18]) cylinder(h = 0.019, r = 16.2);
  // FPC tail exiting the flat bottom edge towards the PCB header
  color([0.10, 0.075, 0.045])
    box_xyz(-5.7, 5.7, DY + GLASS_BOTTOM_REL - 3.35,
            DY + GLASS_BOTTOM_REL - 0.01, 2.29, 2.38);
  // Round PCB + 23 mm contact/PCB tab as one clean extruded outline
  color([0.04, 0.15, 0.55])
    translate([0, 0, 2.4])
      linear_extrude(height = 2.0)
        union() {
          translate([0, DY]) circle(r = 19.0);
          translate([-11.5, DY - 26.5])
            square([23.0, 26.5 - sqrt(19.0 * 19.0 - 11.5 * 11.5)]);
        }
  // 7-pin header on the tab (RST, CS, DC, SDA, SCL, GND, VCC)
  color([0.02, 0.02, 0.02])
    box_xyz(-8.9, 8.9, DY - 26.1, DY - 23.6, 4.4, 6.9);
  color([0.85, 0.68, 0.22])
    for (i = [-3:3])
      translate([i * 2.54, DY - 24.85, 4.4]) cylinder(h = 6.5, r = 0.3);
}

module battery_visual() {
  color([0.72, 0.75, 0.8])
    translate([-BAT_X, BAT_CY - BAT_H / 2, BAT_Z0]) cube([BAT_W, BAT_H, BAT_D]);
  color([0.1, 0.35, 0.65])
    translate([-BAT_X + 0.1, BAT_CY - BAT_H / 2 + 1.0, BAT_Z0 - 0.05])
      cube([BAT_W - 0.2, 10.0, 0.05]);
  // Short terminal stubs at the bottom (towards the board)
  color([0.75, 0.05, 0.05])
    translate([-6, BAT_CY - BAT_H / 2 - 3.0, 19.8]) rotate([90, 0, 0]) cylinder(h = 3.0, r = 0.45);
  color([0.03, 0.03, 0.03])
    translate([-3.5, BAT_CY - BAT_H / 2 - 3.0, 19.8]) rotate([90, 0, 0]) cylinder(h = 3.0, r = 0.45);
}

module esp_visual() {
  // PCB
  color([0.03, 0.035, 0.04])
    box_xyz(-ESP_W / 2, ESP_W / 2, ESP_BOARD_Y0, ESP_BOARD_Y1, ESP_BOARD_Z0, ESP_BOARD_Z1);
  // USB-C receptacle at the bottom, sitting on top of the PCB (z 9.6 … 12.9)
  color([0.72, 0.74, 0.77])
    box_xyz(-4.5, 4.5, ESP_BOARD_Y0 - 1.2, ESP_BOARD_Y0 + 6.6, ESP_BOARD_Z1, 12.9);
  color([0.02, 0.02, 0.02])
    box_xyz(-3.80, 3.80, ESP_BOARD_Y0 - 1.25, ESP_BOARD_Y0 - 1.15, ESP_BOARD_Z1 + 0.45, 12.45);
  // Ceramic antenna near the top edge
  color([0.78, 0.12, 0.12])
    box_xyz(-2.5, 2.5, ESP_BOARD_Y1 - 1.9, ESP_BOARD_Y1 - 0.4, ESP_BOARD_Z1, ESP_BOARD_Z1 + 0.5);
  // 2 × 9 castellated pads along the long edges of the 18 mm-wide board
  color([0.85, 0.68, 0.22])
    for (sx = [-1, 1], i = [0:8])
      box_xyz(sx * (ESP_W / 2 - 0.55) - 0.65, sx * (ESP_W / 2 - 0.55) + 0.65,
              ESP_BOARD_Y0 + 0.45 + i * 2.54, ESP_BOARD_Y0 + 0.45 + i * 2.54 + 1.3,
              ESP_BOARD_Z1, ESP_BOARD_Z1 + 0.08);
  // BOOT/RESET buttons (visual only)
  color([0.08, 0.08, 0.08])
    for (bx = [-5.0, 5.0])
      translate([bx, ESP_BOARD_Y0 + 8.0, ESP_BOARD_Z1]) cylinder(h = 1.6, r = 1.3);
}

module pwr_visual() {
  // Red 6-pin breakout: 21.6 × 12.8 mm; connector at top, pads at bottom.
  color([0.62, 0.05, 0.04])
    box_xyz(-PWR_BOARD_HX, PWR_BOARD_HX, PWR_BOARD_Y0, PWR_BOARD_Y1, 8.0, 9.6);
  // USB-C receptacle: overhangs the top edge and projects ~7.4 mm inward
  color([0.75, 0.77, 0.8])
    box_xyz(-PWR_USB_W / 2, PWR_USB_W / 2,
            PWR_BOARD_Y1 - PWR_USB_LEN, PWR_BOARD_Y1 + 1.35,
            9.6, PWR_USB_Z1);
  color([0.02, 0.02, 0.02])
    box_xyz(-3.8, 3.8, PWR_BOARD_Y1 + 1.3, PWR_BOARD_Y1 + 1.4, 10.05, 12.45);
  // Two mounting holes (visual rings; the carrier posts engage them)
  color([0.82, 0.82, 0.78])
    for (sx = [-1, 1])
      translate([sx * PWR_PIN_X, PWR_PIN_Y, 9.6]) cylinder(h = 0.08, r = 1.25);
  color([0.12, 0.06, 0.05])
    for (sx = [-1, 1])
      translate([sx * PWR_PIN_X, PWR_PIN_Y, 9.68]) cylinder(h = 0.08, r = 0.95);
  // 6 solder pads GND, VBUS, CC1, CC2, D+, D-
  color([0.9, 0.75, 0.25])
    for (i = [0:5])
      translate([(i - 2.5) * 2.54, PWR_BOARD_Y0 + 0.9, 9.6]) cylinder(h = 0.12, r = 0.75);
  // Two 5.1 kΩ CC resistors between pads and holes
  color([0.16, 0.16, 0.18])
    for (sx = [-1, 1])
      translate([sx * 3.6, PWR_BOARD_Y0 + 4.4, 9.6]) box_xyz(-0.8, 0.8, -0.6, 0.6, 0, 0.35);
}

module case_upright() {
  // render() for preview only: avoids OpenCSG stencil artefacts in the
  // aperture; the STL exports (part=front/back) are unaffected.
  color(COL_FRONT) render() front_shell();
  display_visual();
  esp_visual();
  if (power_port) pwr_visual();
  battery_visual();
  color(COL_BACK) back_cover_asm();
}

module case_exploded() {
  // Layer 0: front shell and the four heat-set inserts pulled out of the bosses
  color(COL_FRONT) render() front_shell();
  for (sx = [-1, 1], sy = [-1, 1])
    translate([sx * BLOCK_X, sy * BLOCK_Y, FRONT_H + EXPLODE_INSERT_GAP])
      insert_visual();

  // Layer 1: display module, ESP32 board and optional PWR breakout
  translate([0, 0, EXPLODE_Z_ELECTRONICS]) {
    display_visual();
    esp_visual();
    if (power_port) pwr_visual();
    // Optional inline Schottky diode, shown enlarged beside the PWR breakout
    // (illustrative only; the real part is wired into the harness, not clipped)
    if (power_port)
      translate([23, 39, 10]) rotate([0, 90, 0]) scale([1.7, 1.7, 1.7])
        diode_visual();
  }

  // Layer 2: LiPo cell lifted out of the rear-cover tray
  translate([0, 0, EXPLODE_Z_BATTERY]) battery_visual();

  // Layer 3: rear cover and four countersunk screws pulled out of the holes
  translate([0, 0, EXPLODE_Z_COVER]) {
    color(COL_BACK) back_cover_asm();
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * BLOCK_X, sy * BLOCK_Y, BACK_Z1 + EXPLODE_SCREW_GAP])
        screw_visual();
  }
}

// ---------------------------------------------------------------------------
// Output
// ---------------------------------------------------------------------------
// color()+render() apply to preview only; STL export ignores colours
// and the geometry remains identical.
if (part == "front") {
  color(COL_FRONT) render() front_shell();
} else if (part == "back") {
  color(COL_BACK) render() back_cover_print();
} else if (part == "assembly") {
  case_upright();
} else if (part == "exploded") {
  case_exploded();
} else {
  assert(false, "Unknown part – allowed: front, back, assembly, exploded");
}
