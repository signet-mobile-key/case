#!/usr/bin/env python3
"""Build the labeled exploded-assembly diagram (images/exploded.png).

Renders part="exploded" from scad/signet_one.scad with OpenSCAD under Xvfb,
crops the rendered scene to its content, and composites it onto a designed
sheet with numbered callouts, a parts legend and assembly notes.

Requires: OpenSCAD 2021.01+, xvfb-run and Pillow.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover - depends on the environment
    sys.exit("ERROR: Pillow is required for the exploded graphic (pip install Pillow)")

ROOT = Path(__file__).resolve().parent.parent
SCAD = ROOT / "scad" / "signet_one.scad"
TARGET = ROOT / "images" / "exploded.png"

# Raw render: 2x the 2200 x 1250 reference frame used to place the callouts.
RAW_W, RAW_H = 4400, 2500
CAMERA = "0,0,0,20,62,0,420"
# Content bounding box of the reference frame (2200 x 1250), measured from the
# background-coloured border of a test render. Used to map reference anchors
# onto the freshly rendered frame.
REF_BBOX = (593.0, 192.0, 1617.0, 1027.0)
REF_ANCHORS = {
    1: (1560.0, 620.0),   # front shell, near side wall
    2: (1270.0, 600.0),   # display PCB
    3: (1250.0, 905.0),   # ESP32 board, lower half (keeps the leader clear of the insert)
    4: (1238.0, 400.0),   # PWR breakout
    5: (1336.0, 347.0),   # D1 diode body
    6: (985.0, 505.0),    # battery cell
    7: (1398.0, 373.0),   # upper-right heat-set insert
    8: (780.0, 560.0),    # rear cover
    9: (612.0, 845.0),    # lower-left screw
}

# Sheet layout
SHEET_W, SHEET_H = 2600, 1866
CONTENT_LEFT, CONTENT_TOP = 565, 222
CONTENT_W, CONTENT_H = 1471, 1200
CARD_TOP, CARD_BOTTOM = 1462, 1808

INK = (24, 32, 42)
MUTED = (88, 102, 118)
ACCENT = (14, 116, 128)
BORDER = (216, 222, 230)
WHITE = (255, 255, 255)
CARD_BG = (255, 255, 255)


def font(name: str, size: int):
    base = Path("/usr/share/fonts/truetype/dejavu")
    path = base / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


F_BOLD = "DejaVuSans-Bold.ttf"
F_REG = "DejaVuSans.ttf"

# Callout labels: number -> (side, y_center, title, subtitle)
CALLOUTS = {
    6: ("left", 560, "803040 LiPo battery", "3.7 V · 1000 mAh · 40 × 30 × 8 mm"),
    8: ("left", 825, "Rear cover", "printed · tray, retainers, alignment ribs, vents"),
    9: ("left", 1158, "M3×8 countersunk screws", "4× · through rear cover into inserts"),
    5: ("right", 366, "D1 Schottky diode", "optional · for dual USB-C sources"),
    7: ("right", 476, "CNC Kitchen M3 inserts", "4× · 5.7 mm, ø4.2 × 6.8 mm bores"),
    4: ("right", 592, "USB-C 5 V breakout", "optional · 5 V sink, VBUS + GND only"),
    2: ("right", 790, "GC9A01 display module", "1.28″ round · SPI · 7-pin header"),
    1: ("right", 960, "Front shell", "printed part · display aperture, USB-C slot"),
    3: ("right", 1310, "ESP32-S3 SuperMini", "USB-C data / programming / charging"),
}

LEGEND = {
    1: (
        "Front shell",
        "Printed part · 68 × 96 × 21.6 mm. Print front face down; fused corner "
        "insert blocks, display FPC relief, ESP32/PWR carriers and battery posts.",
    ),
    2: (
        "GC9A01 display module",
        "1.28″ round IPS, 240 × 240, SPI. Round front aperture/lip over "
        "35.6 × 38.1 mm flat-bottom glass/FPC exit, ø38 mm PCB and 7-pin header; "
        "clamped by three rear-cover posts.",
    ),
    3: (
        "ESP32-S3 SuperMini",
        "22.52 × 18 mm board (18 mm wide, plus USB-C at the bottom). Slides into the guide rails and seats "
        "against the stops. Bottom USB-C port; BAT pads are on this side.",
    ),
    4: (
        "USB-C 5 V breakout",
        "Optional: 21.6 × 12.8 mm pictured board, VBUS/GND only. Top USB-C; holes on locating "
        "posts. Omit with power_port=false.",
    ),
    5: (
        "D1 Schottky diode",
        "Optional 1N5819 / SS14 / SS34. VBUS → anode, cathode → ESP 5V. Required if "
        "both USB-C ports may be powered at the same time.",
    ),
    6: (
        "803040 LiPo battery",
        "3.7 V, 1000 mAh, 40 × 30 × 8 mm. Sits in the rear-cover tray behind display "
        "and ESP32. Check polarity before soldering.",
    ),
    7: (
        "CNC Kitchen M3 heat-set inserts",
        "Four standard 5.7 mm inserts. Model bores ø4.2 × 6.8 mm deep; melt in flush, "
        "then let them cool before installing the screws.",
    ),
    8: (
        "Rear cover",
        "Printed part · full-depth battery tray, three display clamp posts, foam-lined "
        "ESP32/PWR retainers, four alignment ribs, five ESP vents and four countersunk holes.",
    ),
    9: (
        "M3×8 countersunk screws",
        "Four pieces, through the rear cover into the heat-set inserts. Tighten evenly; "
        "the countersunk heads sit flush.",
    ),
}


def render_raw(raw_path: Path) -> None:
    openscad = shutil.which("openscad")
    xvfb = shutil.which("xvfb-run")
    if not openscad:
        sys.exit("ERROR: openscad not found")
    if not xvfb:
        sys.exit("ERROR: xvfb-run not found")
    if not SCAD.exists():
        sys.exit(f"ERROR: model not found: {SCAD}")
    cmd = [
        xvfb, "-a", openscad,
        '-D', 'part="exploded"',
        f"--imgsize={RAW_W},{RAW_H}",
        "--projection=p",
        f"--camera={CAMERA}",
        "--autocenter", "--viewall",
        "--colorscheme=Tomorrow",
        "-o", str(raw_path), str(SCAD),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if proc.returncode != 0 or not raw_path.exists() or raw_path.stat().st_size == 0:
        tail = "\n".join(((proc.stdout or "") + (proc.stderr or "")).splitlines()[-30:])
        sys.exit(f"ERROR: OpenSCAD render of the exploded view failed:\n{tail}")


def content_bbox(img: Image.Image):
    """Bounding box of pixels that differ from the corner background colour."""
    bg = img.getpixel((0, 0))
    rgb = img.convert("RGB")
    # Fast difference-vs-background mask via channel arithmetic in Pillow.
    from PIL import ImageChops

    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, bg))
    r, g, b = diff.split()
    mask = ImageChops.lighter(ImageChops.lighter(r, g), b).point(
        lambda v: 255 if v > 12 else 0
    )
    bbox = mask.getbbox()
    if not bbox:
        raise RuntimeError("rendered exploded view is empty")
    return bg, bbox


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt, max_width: int):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def badge(draw, cx, cy, r, number, fill=ACCENT, text_fill=WHITE):
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)
    draw.text((cx, cy - 1), str(number), font=font(F_BOLD, int(r * 1.12)),
              fill=text_fill, anchor="mm")


def draw_callout(draw, number, anchor, bg):
    side, cy, title, subtitle = CALLOUTS[number]
    f_title = font(F_BOLD, 26)
    f_sub = font(F_REG, 18)
    if side == "left":
        text_right = 452
        bx = 497
        start = (bx + 21, cy)
        draw.text((text_right, cy - 12), title, font=f_title, fill=INK, anchor="rm")
        draw.text((text_right, cy + 17), subtitle, font=f_sub, fill=MUTED, anchor="rm")
    else:
        text_left = 2172
        bx = 2127
        start = (bx - 21, cy)
        draw.text((text_left, cy - 12), title, font=f_title, fill=INK, anchor="lm")
        draw.text((text_left, cy + 17), subtitle, font=f_sub, fill=MUTED, anchor="lm")
    # Leader: background-coloured halo, accent line, dot on the part.
    draw.line([start, anchor], fill=bg, width=7)
    draw.line([start, anchor], fill=ACCENT, width=3)
    ax, ay = anchor
    draw.ellipse((ax - 7, ay - 7, ax + 7, ay + 7), fill=bg)
    draw.ellipse((ax - 4, ay - 4, ax + 4, ay + 4), fill=ACCENT)
    badge(draw, bx, cy, 21, number)


def build_sheet(raw_path: Path, out_path: Path) -> None:
    raw = Image.open(raw_path).convert("RGB")
    bg, bbox = content_bbox(raw)
    x0, y0, x1, y1 = bbox
    scene = raw.crop(bbox).resize((CONTENT_W, CONTENT_H), Image.Resampling.LANCZOS)

    sheet = Image.new("RGB", (SHEET_W, SHEET_H), bg)
    sheet.paste(scene, (CONTENT_LEFT, CONTENT_TOP))
    draw = ImageDraw.Draw(sheet)

    # --- Header -----------------------------------------------------------
    f_kicker = font(F_BOLD, 19)
    f_title = font(F_BOLD, 58)
    f_subtitle = font(F_REG, 23)
    f_meta_b = font(F_BOLD, 19)
    f_meta = font(F_REG, 17)

    draw.rectangle((70, 56, 78, 196), fill=ACCENT)
    draw.text((100, 58), "SIGNET ONE  ·  SINGLE-DISPLAY ENCLOSURE", font=f_kicker,
              fill=ACCENT, anchor="la")
    draw.text((98, 88), "Exploded assembly", font=f_title, fill=INK, anchor="la")
    draw.text(
        (100, 168),
        "Both printed parts, electronics, battery and hardware — layers pulled out along the rearward assembly axis.",
        font=f_subtitle, fill=MUTED, anchor="la",
    )
    draw.text((2534, 92), "9 components  ·  2 printed parts", font=f_meta_b,
              fill=INK, anchor="ra")
    draw.text((2534, 124), "Case 68 × 96 × 24.25 mm  ·  no supports required", font=f_meta,
              fill=MUTED, anchor="ra")
    draw.line((100, 204, 2534, 204), fill=BORDER, width=2)

    # --- Scene callouts ---------------------------------------------------
    rx0, ry0, rx1, ry1 = REF_BBOX

    def to_sheet(px, py):
        return (
            CONTENT_LEFT + (px - rx0) / (rx1 - rx0) * CONTENT_W,
            CONTENT_TOP + (py - ry0) / (ry1 - ry0) * CONTENT_H,
        )

    anchors = {}
    for number, (ax, ay) in REF_ANCHORS.items():
        anchors[number] = to_sheet(ax, ay)
    # Draw longest leaders first so shorter ones sit on top near dense areas.
    for number in sorted(anchors, key=lambda n: -abs(anchors[n][0] - (
        497 if CALLOUTS[n][0] == "left" else 2127))):
        draw_callout(draw, number, anchors[number], bg)

    # --- Legend card ------------------------------------------------------
    draw.rounded_rectangle(
        (60, CARD_TOP, 2540, CARD_BOTTOM), radius=22, fill=CARD_BG, outline=BORDER, width=2
    )
    draw.text((96, CARD_TOP + 20), "PARTS & NOTES", font=font(F_BOLD, 18),
              fill=ACCENT, anchor="la")
    cols = [96, 912, 1728]
    col_w = 776
    f_item = font(F_BOLD, 20)
    f_detail = font(F_REG, 17)
    row_y = [CARD_TOP + 58, CARD_TOP + 142, CARD_TOP + 226]
    for idx, number in enumerate(sorted(LEGEND)):
        row, col = divmod(idx, 3)
        x = cols[col]
        y = row_y[row]
        title, detail = LEGEND[number]
        badge(draw, x + 17, y + 15, 15, number)
        draw.text((x + 44, y + 14), title, font=f_item, fill=INK, anchor="lm")
        lines = wrap_text(draw, detail, f_detail, col_w)
        if len(lines) > 2:
            raise RuntimeError(f"legend entry {number} wraps to {len(lines)} lines")
        for li, line in enumerate(lines):
            draw.text((x, y + 36 + li * 21), line, font=f_detail, fill=MUTED, anchor="la")

    # --- Footer -----------------------------------------------------------
    draw.text(
        (SHEET_W / 2, 1834),
        "Components install from the rear. Exploded spacing is illustrative — not to scale. Foam pads, wiring and diode leads are not shown.",
        font=font(F_REG, 16), fill=MUTED, anchor="mm",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, optimize=True)


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="signet_exploded_") as tmp:
        raw_path = Path(tmp) / "exploded_raw.png"
        render_raw(raw_path)
        build_sheet(raw_path, TARGET)
    print(f"OK exploded diagram: {TARGET} ({TARGET.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
