#!/usr/bin/env python3
"""STL validation tools for Signet One – Python standard library only.

Checks watertightness/manifoldness, connectivity, volume and bounding box, and
provides ray-casting probes (is a point inside the solid?) for the functional
tests.
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STL_DIR = ROOT / "stl"

# Expected bounding boxes (minima, maxima) in mm, including export orientation.
EXPECTED = {
    "front": {
        "file": "front_shell.stl",
        "bbox_min": (-34.0, -48.0, 0.0),
        "bbox_max": (34.0, 48.0, 21.6),
        "tol": 0.02,
    },
    "back": {
        "file": "back_cover.stl",
        "bbox_min": (-33.85, -47.85, 0.0),
        "bbox_max": (33.85, 47.85, 20.05),
        "tol": 0.02,
    },
}


# ---------------------------------------------------------------------------
# Load STL
# ---------------------------------------------------------------------------
def load_stl(path):
    """Returns a list of triangles as ((x,y,z),(x,y,z),(x,y,z))."""
    data = Path(path).read_bytes()
    if len(data) < 15:
        raise ValueError(f"{path}: file too short")
    ascii_like = data[:5].lower() == b"solid" and b"facet" in data[:2000]
    if not ascii_like and len(data) >= 84:
        count = struct.unpack_from("<I", data, 80)[0]
        if 84 + 50 * count == len(data):
            return _parse_binary(data, count)
    return _parse_ascii(data)


def _parse_binary(data, count):
    tris = []
    off = 84
    for _ in range(count):
        vals = struct.unpack_from("<12fH", data, off)
        off += 50
        tris.append((vals[3:6], vals[6:9], vals[9:12]))
    return tris


def _parse_ascii(data):
    tris = []
    cur = []
    for raw in data.decode("ascii", errors="replace").splitlines():
        line = raw.strip().split()
        if len(line) >= 4 and line[0] == "vertex":
            cur.append((float(line[1]), float(line[2]), float(line[3])))
            if len(cur) == 3:
                tris.append((cur[0], cur[1], cur[2]))
                cur = []
    if not tris:
        raise ValueError("STL contains no triangles")
    return tris


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _key(v, nd=5):
    return (round(v[0], nd), round(v[1], nd), round(v[2], nd))


def analyze(tris, name="STL"):
    """Topology and dimensional analysis. Returns a JSON-serialisable dict."""
    # Degenerate triangles and areas
    area2 = 0.0
    degenerate = 0
    signed_vol6 = 0.0
    xs, ys, zs = [], [], []
    for a, b, c in tris:
        xs += [a[0], b[0], c[0]]
        ys += [a[1], b[1], c[1]]
        zs += [a[2], b[2], c[2]]
        cr = _cross(_sub(b, a), _sub(c, a))
        n = math.sqrt(_dot(cr, cr))
        if n < 1e-9:
            degenerate += 1
        area2 += n
        signed_vol6 += _dot(a, _cross(b, c))

    # Edge counting on quantised vertices
    undirected = {}
    directed = {}
    parent = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    nonmanifold_edges = 0
    boundary_edges = 0
    orientation_errors = 0
    for tri in tris:
        ks = [_key(v) for v in tri]
        for k in ks:
            if k not in parent:
                parent[k] = k
        union(ks[0], ks[1])
        union(ks[1], ks[2])
        for i in range(3):
            a, b = ks[i], ks[(i + 1) % 3]
            if a == b:
                continue
            u = (a, b) if a < b else (b, a)
            undirected[u] = undirected.get(u, 0) + 1
            directed[(a, b)] = directed.get((a, b), 0) + 1

    for (a, b), n in undirected.items():
        if n == 1:
            boundary_edges += 1
        elif n == 2:
            if directed.get((a, b), 0) != 1 or directed.get((b, a), 0) != 1:
                orientation_errors += 1
        else:
            nonmanifold_edges += 1

    roots = {find(v) for v in parent}
    # Count only components containing triangles (every vertex here has one)
    result = {
        "name": name,
        "triangles": len(tris),
        "vertices": len(parent),
        "components": len(roots),
        "boundary_edges": boundary_edges,
        "nonmanifold_edges": nonmanifold_edges,
        "orientation_errors": orientation_errors,
        "degenerate_triangles": degenerate,
        "watertight": boundary_edges == 0 and nonmanifold_edges == 0 and orientation_errors == 0,
        "volume_mm3": round(signed_vol6 / 6.0, 3),
        "surface_mm2": round(area2 / 2.0, 2),
        "bbox_min": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
        "bbox_max": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
        "size": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }
    return result


def check_spec(result, spec):
    """Compares an analysis result against target values; returns error strings."""
    errs = []
    if not result["watertight"]:
        errs.append(
            "not watertight/manifold: "
            f"boundary edges={result['boundary_edges']}, "
            f"non-manifold edges={result['nonmanifold_edges']}, "
            f"orientation errors={result['orientation_errors']}"
        )
    if result["components"] != 1:
        errs.append(f"expected 1 connected component, found {result['components']}")
    if result["volume_mm3"] <= 0:
        errs.append(f"volume is not positive: {result['volume_mm3']} mm³")
    if result["degenerate_triangles"]:
        errs.append(f"{result['degenerate_triangles']} degenerate triangles")
    tol = spec.get("tol", 0.02)
    for label, got, want in (
        ("bbox_min", result["bbox_min"], spec["bbox_min"]),
        ("bbox_max", result["bbox_max"], spec["bbox_max"]),
    ):
        for i, axis in enumerate("xyz"):
            if abs(got[i] - want[i]) > tol:
                errs.append(f"{label}.{axis}: is {got[i]:.3f}, expected {want[i]:.3f} ±{tol}")
    return errs


# ---------------------------------------------------------------------------
# Point-in-solid (ray casting, 3 directions, majority vote)
# ---------------------------------------------------------------------------
_RAYS = (
    (0.9850, 0.1549, 0.0720),
    (0.1316, 0.9787, 0.2133),
    (0.2642, 0.3047, 0.9751),
)


def _ray_hits(tris, origin, direction, td):
    ox, oy, oz = origin
    dx, dy, dz = direction
    hits = 0
    for a, b, c in tris:
        # Fast bounding-box prefiltering along the ray direction is not trivial
        # without a slab test, so use Möller–Trumbore directly.
        e1x, e1y, e1z = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        e2x, e2y, e2z = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        px = dy * e2z - dz * e2y
        py = dz * e2x - dx * e2z
        pz = dx * e2y - dy * e2x
        det = e1x * px + e1y * py + e1z * pz
        if -1e-12 < det < 1e-12:
            continue
        inv = 1.0 / det
        tx = ox - a[0]
        ty = oy - a[1]
        tz = oz - a[2]
        u = (tx * px + ty * py + tz * pz) * inv
        if u < -1e-9 or u > 1.0 + 1e-9:
            continue
        qx = ty * e1z - tz * e1y
        qy = tz * e1x - tx * e1z
        qz = tx * e1y - ty * e1x
        v = (dx * qx + dy * qy + dz * qz) * inv
        if v < -1e-9 or u + v > 1.0 + 1e-9:
            continue
        t = (e2x * qx + e2y * qy + e2z * qz) * inv
        if t > 1e-7:
            hits += 1
    return hits


def point_inside(tris, p):
    votes = 0
    for d in _RAYS:
        if _ray_hits(tris, p, d, 0) % 2 == 1:
            votes += 1
    return votes >= 2


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def analyze_file(path, part=None):
    tris = load_stl(path)
    res = analyze(tris, name=Path(path).name)
    errs = []
    if part:
        errs = check_spec(res, EXPECTED[part])
    return res, errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stl", nargs="?", help="path to the STL file")
    ap.add_argument("--part", choices=sorted(EXPECTED), help="check against the target values for this part")
    ap.add_argument("--all", action="store_true", help="check all three expected STL files")
    ap.add_argument("--json", action="store_true", help="JSON output")
    args = ap.parse_args(argv)

    jobs = []
    if args.all:
        for part, spec in EXPECTED.items():
            jobs.append((STL_DIR / spec["file"], part))
    elif args.stl:
        jobs.append((Path(args.stl), args.part))
    else:
        ap.error("specify an STL path or --all")

    failed = False
    reports = []
    for path, part in jobs:
        if not path.exists():
            err = f"{path}: file missing"
            if args.json:
                reports.append({"file": str(path), "errors": [err]})
            else:
                print(f"FAIL {err}")
            failed = True
            continue
        res, errs = analyze_file(path, part)
        reports.append({"result": res, "errors": errs})
        if errs:
            failed = True
        if not args.json:
            status = "OK" if not errs else "FAIL"
            print(
                f"{status} {path.name}: {res['triangles']} triangles, "
                f"{res['vertices']} vertices, {res['components']} component(s), "
                f"volume {res['volume_mm3'] / 1000:.2f} cm³, "
                f"bbox {res['bbox_min']} … {res['bbox_max']}"
            )
            for e in errs:
                print(f"  - {e}")
    if args.json:
        print(json.dumps(reports, indent=2, ensure_ascii=False))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
