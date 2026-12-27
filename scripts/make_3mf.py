#!/usr/bin/env python3
"""Create print-bed-laid-out 3MF artifacts from the exported STL files.

Uses only the Python standard library. Produces:
  stl/front_shell.3mf  - front shell alone, shifted positive on the bed
  stl/back_cover.3mf   - rear cover alone, shifted positive on the bed
  stl/signet_one.3mf   - both parts side by side, ready to open in a slicer

The source STL geometry and print orientation are preserved unchanged; the
3MF build places the parts with a small margin so slicers see non-negative
coordinates.
"""
from __future__ import annotations

import argparse
import struct
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STL_DIR = ROOT / "stl"

ROOT_RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>
"""


def load_stl(path: Path):
    """Parse a binary or ASCII STL into a list of triangle vertex tuples."""
    data = path.read_bytes()
    if len(data) < 15:
        raise ValueError(f"{path}: file too short")
    ascii_like = data[:5].lower() == b"solid" and b"facet" in data[:2000]
    if not ascii_like and len(data) >= 84:
        count = struct.unpack_from("<I", data, 80)[0]
        if 84 + 50 * count == len(data):
            tris = []
            off = 84
            for _ in range(count):
                vals = struct.unpack_from("<12fH", data, off)
                off += 50
                tris.append((vals[3:6], vals[6:9], vals[9:12]))
            return tris
    lines = data.decode("ascii", errors="replace").splitlines()
    tris, current = [], []
    for raw in lines:
        parts = raw.strip().split()
        if len(parts) >= 4 and parts[0] == "vertex":
            current.append((float(parts[1]), float(parts[2]), float(parts[3])))
            if len(current) == 3:
                tris.append(tuple(current))
                current = []
    if not tris:
        raise ValueError(f"{path}: STL contains no triangles")
    return tris


def bounds(tris):
    xs = [v[0] for tri in tris for v in tri]
    ys = [v[1] for tri in tris for v in tri]
    zs = [v[2] for tri in tris for v in tri]
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def fmt(value: float) -> str:
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def model_document(title: str, objects: list[tuple[str, list, tuple]]) -> str:
    object_parts = []
    for object_id, (name, tris, translate) in enumerate(objects, start=1):
        dx, dy, dz = translate
        vertices, index, triangles = [], {}, []
        for tri in tris:
            ids = []
            for x, y, z in tri:
                point = (round(x + dx, 6), round(y + dy, 6), round(z + dz, 6))
                idx = index.get(point)
                if idx is None:
                    idx = len(vertices) + 1
                    index[point] = idx
                    vertices.append(point)
                ids.append(idx)
            triangles.append(ids)
        vertex_text = "".join(
            f'<vertex x="{fmt(x)}" y="{fmt(y)}" z="{fmt(z)}"/>'
            for x, y, z in vertices
        )
        triangle_text = "".join(
            f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in triangles
        )
        object_parts.append(
            f'<object id="{object_id}" type="model" name="{escape(name)}">'
            f"<mesh><vertices>{vertex_text}</vertices>"
            f"<triangles>{triangle_text}</triangles></mesh></object>"
        )
    build_items = "".join(
        f'<item objectid="{object_id}"/>'
        for object_id in range(1, len(objects) + 1)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
        f"<metadata name=\"Title\">{escape(title)}</metadata>\n"
        '<metadata name="Application">Signet One scripts/make_3mf.py</metadata>\n'
        f"<resources>{''.join(object_parts)}</resources>\n"
        f"<build>{build_items}</build>\n"
        "</model>\n"
    )


def write_3mf(path: Path, title: str, objects: list[tuple[str, list, tuple]]) -> None:
    model = model_document(title, objects)
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, content in (
            ("[Content_Types].xml", CONTENT_TYPES),
            ("_rels/.rels", ROOT_RELS),
            ("3D/3dmodel.model", model),
        ):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, content.encode("utf-8"))


def positive_translation(tris, margin: float = 4.0) -> tuple[float, float, float]:
    (min_x, min_y, min_z), _ = bounds(tris)
    return (margin - min_x, margin - min_y, -min_z)


def build(stl_dir: Path, out_dir: Path | None = None) -> list[Path]:
    stl_dir = Path(stl_dir)
    out_dir = Path(out_dir) if out_dir else stl_dir
    front_path = stl_dir / "front_shell.stl"
    back_path = stl_dir / "back_cover.stl"
    for path in (front_path, back_path):
        if not path.is_file():
            raise SystemExit(f"ERROR: missing STL: {path} (run make build first)")
    front = load_stl(front_path)
    back = load_stl(back_path)

    front_shift = positive_translation(front)
    back_shift = positive_translation(back)

    # Combined layout: front shell then rear cover with an 8 mm gap, both at
    # y = 4 mm margin. Fits a 180 x 180 mm Prusa MINI bed.
    front_x_max = bounds(front)[1][0] + front_shift[0]
    front_y_min = bounds(front)[0][1] + front_shift[1]
    back_shift_combined = (
        front_x_max + 8.0 - bounds(back)[0][0],
        4.0 - bounds(back)[0][1],
        -bounds(back)[0][2],
    )
    if front_y_min != 4.0:
        raise AssertionError("front layout margin mismatch")

    outputs = []
    targets = [
        (out_dir / "front_shell.3mf", "Signet One front shell",
         [("front_shell", front, front_shift)]),
        (out_dir / "back_cover.3mf", "Signet One rear cover",
         [("back_cover", back, back_shift)]),
        (out_dir / "signet_one.3mf", "Signet One enclosure (front shell + rear cover)",
         [("front_shell", front, front_shift),
          ("back_cover", back, back_shift_combined)]),
    ]
    for path, title, objects in targets:
        write_3mf(path, title, objects)
        outputs.append(path)
        print(f"OK 3MF: {path} ({path.stat().st_size} bytes, {len(objects)} object(s))")
    return outputs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stl-dir", type=Path, default=DEFAULT_STL_DIR)
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args(argv)
    build(args.stl_dir, args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
