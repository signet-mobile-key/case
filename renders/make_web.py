#!/usr/bin/env python3
"""make_web.py - resize final PNG renders to web-ready 1200 px copies.

Reads full-resolution stills from --src and writes, for each image, a WebP
and an optimized PNG (same basename) into --dst. Aspect ratio is preserved;
the long edge is scaled down to --long. Source files are never modified.

Usage:
  python3 renders/make_web.py [--src renders/final] [--dst renders/web]
                              [--long 1200] [--quality 88]
                              [--formats webp,png] [--shots a,b,c]

Requires Pillow with WebP support (present on the render machine).
"""

import argparse
import os
import sys
import time

try:
    from PIL import Image
except ImportError:
    raise SystemExit("ERROR: Pillow (PIL) is required for make_web.py")


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "final"))
    ap.add_argument("--dst", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "web"))
    ap.add_argument("--long", type=int, default=1200, help="target long edge in px (default 1200)")
    ap.add_argument("--quality", type=int, default=88, help="WebP quality (default 88)")
    ap.add_argument("--formats", default="webp,png", help="comma list: webp,png")
    ap.add_argument("--shots", default="", help="optional comma list of shot basenames")
    return ap.parse_args()


def main():
    o = parse_args()
    src = os.path.abspath(o.src)
    dst = os.path.abspath(o.dst)
    if not os.path.isdir(src):
        raise SystemExit("ERROR: source dir not found: %s" % src)
    os.makedirs(dst, exist_ok=True)
    formats = [f.strip().lower() for f in o.formats.split(",") if f.strip()]
    for f in formats:
        if f not in ("webp", "png"):
            raise SystemExit("ERROR: unsupported format %r (use webp,png)" % f)
    if o.shots:
        names = [s.strip() for s in o.shots.split(",") if s.strip()]
        files = [os.path.join(src, n + ".png") for n in names]
    else:
        files = sorted(
            os.path.join(src, n) for n in os.listdir(src)
            if n.lower().endswith(".png") and os.path.isfile(os.path.join(src, n))
        )
    if not files:
        raise SystemExit("ERROR: no PNG files found in %s" % src)

    t0 = time.time()
    total = 0
    done = 0
    for path in files:
        if not os.path.isfile(path):
            print("WARNING: missing %s" % path, file=sys.stderr)
            continue
        name = os.path.splitext(os.path.basename(path))[0]
        im = Image.open(path)
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        elif im.mode == "L":
            im = im.convert("RGB")
        w, h = im.size
        scale = min(1.0, float(o.long) / float(max(w, h)))
        if scale < 1.0:
            nw = max(1, int(round(w * scale)))
            nh = max(1, int(round(h * scale)))
            im = im.resize((nw, nh), Image.LANCZOS)
        else:
            nw, nh = w, h
        outs = []
        if "webp" in formats:
            out = os.path.join(dst, name + ".webp")
            im.save(out, "WEBP", quality=o.quality, method=6)
            outs.append((out, os.path.getsize(out)))
        if "png" in formats:
            out = os.path.join(dst, name + ".png")
            im.save(out, "PNG", optimize=True, compress_level=9)
            outs.append((out, os.path.getsize(out)))
        done += 1
        total += sum(sz for _, sz in outs)
        desc = ", ".join("%s %d KB" % (os.path.basename(p), sz // 1024) for p, sz in outs)
        print("WEB %s %dx%d -> %s" % (name, nw, nh, desc))
    print("WEB_DONE %d image(s), %.1f MB total, %.1fs -> %s" % (
        done, total / 1048576.0, time.time() - t0, dst))


if __name__ == "__main__":
    main()
