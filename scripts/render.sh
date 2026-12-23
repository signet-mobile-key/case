#!/usr/bin/env bash
# Preview renders for Signet One (OpenSCAD preview mode under Xvfb).
# No --render: the CGAL renderer ignores the preview model colours.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCAD="$ROOT/scad/signet_one.scad"
OUT="$ROOT/images"

command -v openscad >/dev/null || { echo "ERROR: openscad not found" >&2; exit 1; }
command -v xvfb-run >/dev/null || { echo "ERROR: xvfb-run not found" >&2; exit 1; }

mkdir -p "$OUT"
LOG="$(mktemp /tmp/signet_render.XXXXXX.log)"
trap 'rm -f "$LOG"' EXIT

# render_image <file> <part> <width> <height> <rx,ry,rz> <distance>
render_image() {
  local name="$1" part="$2" w="$3" h="$4" rot="$5" dist="$6"
  local target="$OUT/$name"
  echo "==> images/$name (part=$part, camera $rot, distance $dist)"
  rm -f "$target"
  if ! xvfb-run -a openscad \
      -D "part=\"$part\"" \
      --imgsize="$w,$h" \
      --projection=p \
      --camera="0,0,0,$rot,$dist" \
      --autocenter --viewall \
      --colorscheme=Tomorrow \
      -o "$target" "$SCAD" >"$LOG" 2>&1; then
    echo "ERROR: rendering $name failed:" >&2
    tail -40 "$LOG" >&2
    exit 1
  fi
  if [ ! -s "$target" ]; then
    echo "ERROR: $target was not created" >&2
    exit 1
  fi
}

render_image "hero.png"     "assembly"  1000 1000 "16,138,0" 240
# front/back show the assembled case (with display / exterior of the rear cover);
# part="front"/"back" are bare print parts in export orientation.
render_image "front.png"    "assembly"   900  850 "14,155,0" 260
render_image "back.png"     "assembly"   900  850 "14,25,0"  260

# Detailed exploded assembly graphic: 3D exploded preview plus callouts, legend
# and assembly notes, composited by scripts/make_exploded.py.
echo "==> images/exploded.png (labeled exploded assembly)"
python3 "$ROOT/scripts/make_exploded.py"

echo "Done: $OUT"
