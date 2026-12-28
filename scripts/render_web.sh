#!/usr/bin/env bash
# Render the exact website render set (9 stills + 2 motion loops) with Blender.
#
# Requires stl/front_shell.stl and stl/back_cover.stl (run `make build` first)
# and a headless Blender 4.3+ binary (BLENDER_BIN or --blender via render.sh).
#
# Environment overrides:
#   STILL_QUALITY   final (default) or draft Cycles preset for website stills
#   LOOP_QUALITY    draft (default) or final Cycles preset for motion loops
#   RENDER_QUALITY  fallback stills preset when STILL_QUALITY is unset
#   LOOP_FRAMES     animation frames per loop at 15 fps (default 90 = 6 s)
#   LOOP_RES        loop resolution (default 800x800)
#   LOOP_SAMPLES    loop Cycles samples (default 64)
#   WEB_DIR         output web directory (default renders/web)
#   STILL_DIR       full-resolution still scratch directory (default renders/final)
#   LOCAL_DEVICE    auto (default: CUDA when Blender/GPU can render, else CPU),
#                   cpu, or cuda (passed through to renders/render.sh)
#   REMOTE_DEVICE   auto|cpu|cuda for optional remote rendering
#   BLENDER_BIN     Blender binary override (default /usr/bin/blender)
#
# The output paths match esp32_site/scripts/site_artifacts.py RENDER_MAP; the
# repository keeps them untracked and packages only those 15 paths via
# scripts/make_web_bundle.py.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STILL_QUALITY="${STILL_QUALITY:-${RENDER_QUALITY:-final}}"
LOOP_QUALITY="${LOOP_QUALITY:-draft}"
FRAMES="${LOOP_FRAMES:-90}"
RES="${LOOP_RES:-800x800}"
SAMPLES="${LOOP_SAMPLES:-64}"
WEB_DIR="${WEB_DIR:-$ROOT/renders/web}"
STILL_DIR="${STILL_DIR:-$ROOT/renders/final}"

STILL_SHOTS="hero,part_front_shell,part_back_cover_interior,closeup_display,closeup_usb,closeup_battery,part_esp32,part_screws,rear_34"

if ! [[ "$FRAMES" =~ ^[0-9]+$ ]] || [ "$FRAMES" -lt 1 ]; then
  echo "ERROR: LOOP_FRAMES must be a positive integer (got '$FRAMES')" >&2
  exit 2
fi

mkdir -p "$WEB_DIR" "$STILL_DIR"
TMP_BASE="${RUNNER_TEMP:-/tmp/opencode}"
[ -d "$TMP_BASE" ] || TMP_BASE="${TMPDIR:-/tmp}"
LOOP_ROOT="$(mktemp -d "$TMP_BASE/signet-web-loops.XXXXXX")"
trap 'rm -rf "$LOOP_ROOT"' EXIT

echo "==> Rendering 9 website stills ($STILL_QUALITY) -> $STILL_DIR -> $WEB_DIR"
bash "$ROOT/renders/render.sh" "$STILL_QUALITY" "$STILL_SHOTS" "$STILL_DIR" \
  --web --web-dir "$WEB_DIR"

for anim in turntable exploded; do
  loop_dir="$LOOP_ROOT/$anim"
  mkdir -p "$loop_dir"
  echo "==> Rendering $anim loop ($LOOP_QUALITY, $FRAMES frames, $RES, $SAMPLES spp) -> $WEB_DIR/loops"
  bash "$ROOT/renders/render.sh" "$LOOP_QUALITY" "anim:${anim}:${FRAMES}" "$loop_dir" \
    --res "$RES" --samples "$SAMPLES" --encode --encode-format both
  mkdir -p "$WEB_DIR/loops"
  for ext in webm mp4; do
    if [ ! -s "$loop_dir/${anim}.${ext}" ]; then
      echo "ERROR: missing encoded loop $loop_dir/${anim}.${ext}" >&2
      exit 1
    fi
    cp -f "$loop_dir/${anim}.${ext}" "$WEB_DIR/loops/"
  done
  if [ ! -s "$loop_dir/${anim}_poster.png" ]; then
    echo "ERROR: missing poster $loop_dir/${anim}_poster.png" >&2
    exit 1
  fi
  python3 "$ROOT/renders/make_web.py" --src "$loop_dir" --dst "$WEB_DIR/loops" \
    --shots "${anim}_poster" --formats webp --long 800
done

python3 - "$ROOT/scripts" "$WEB_DIR" <<'PY'
import pathlib
import sys

sys.path.insert(0, sys.argv[1])
import make_web_bundle  # noqa: E402

web_dir = pathlib.Path(sys.argv[2])
missing = [rel for rel in make_web_bundle.REQUIRED_RENDERS
           if not (web_dir / rel).is_file() or (web_dir / rel).stat().st_size == 0]
if missing:
    raise SystemExit("ERROR: website render set incomplete: " + ", ".join(missing))
print(f"OK website render set: {len(make_web_bundle.REQUIRED_RENDERS)} files in {web_dir}")
PY
