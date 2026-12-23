#!/usr/bin/env bash
# Export the two print-ready STL files from scad/signet_one.scad.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCAD="$ROOT/scad/signet_one.scad"
OUT="$ROOT/stl"
OPENSCAD="${OPENSCAD:-openscad}"

if ! command -v "$OPENSCAD" >/dev/null 2>&1; then
  echo "ERROR: OpenSCAD not found (OPENSCAD=$OPENSCAD)" >&2
  exit 127
fi
if [ ! -f "$SCAD" ]; then
  echo "ERROR: model file missing: $SCAD" >&2
  exit 2
fi

mkdir -p "$OUT"

export_part() {
  local name="$1" selector="$2" target="$3" extra="${4:-}"
  local log
  log="$(mktemp /tmp/signet_build.XXXXXX.log)"
  echo "==> $name (part=$selector${extra:+, $extra})"
  rm -f "$target"
  # shellcheck disable=SC2086
  if ! "$OPENSCAD" -D "part=\"$selector\"" ${extra:+-D "$extra"} -o "$target" "$SCAD" >"$log" 2>&1; then
    echo "ERROR: OpenSCAD export of $name failed:" >&2
    tail -40 "$log" >&2
    rm -f "$log"
    exit 1
  fi
  grep -E 'WARNING|ERROR|Current top level|Volumes|Total rendering' "$log" || true
  rm -f "$log"
  if [ ! -s "$target" ]; then
    echo "ERROR: $target was not created" >&2
    exit 1
  fi
}

export_part "Front shell" front "$OUT/front_shell.stl"
export_part "Rear cover (print orientation)" back "$OUT/back_cover.stl"

echo "Done:"
ls -lh "$OUT/front_shell.stl" "$OUT/back_cover.stl"
