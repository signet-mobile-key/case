#!/usr/bin/env python3
"""encode_webm.py - assemble numbered PNG frames into a loop with Blender's
built-in FFmpeg (Video Sequence Editor; no system ffmpeg needed).

Supports WebM (VP9) and MP4 (H.264). With --format both and --out
DIR/turntable.webm, writes DIR/turntable.webm and DIR/turntable.mp4.

Usage:
  blender -b -P renders/encode_webm.py -- --frames-dir DIR --prefix turntable \
      --frames 120 --fps 15 --out DIR/turntable.webm \
      [--format webm|mp4|both] [--crf MEDIUM]
"""
import bpy
import os
import sys


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    o = {"frames_dir": None, "prefix": "turntable", "frames": 0, "fps": 15,
         "out": None, "crf": "MEDIUM", "format": "webm"}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--frames-dir":
            o["frames_dir"] = argv[i + 1]; i += 2
        elif a == "--prefix":
            o["prefix"] = argv[i + 1]; i += 2
        elif a == "--frames":
            o["frames"] = int(argv[i + 1]); i += 2
        elif a == "--fps":
            o["fps"] = int(argv[i + 1]); i += 2
        elif a == "--out":
            o["out"] = argv[i + 1]; i += 2
        elif a == "--crf":
            o["crf"] = argv[i + 1]; i += 2
        elif a == "--format":
            o["format"] = argv[i + 1].lower(); i += 2
        else:
            raise SystemExit("Unknown argument: %s" % a)
    if not o["frames_dir"] or not o["out"] or o["frames"] <= 0:
        raise SystemExit("--frames-dir, --frames and --out are required")
    if o["format"] not in ("webm", "mp4", "both"):
        raise SystemExit("--format must be webm, mp4 or both")
    return o


def encode_one(files, width, height, o, fmt, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.view_settings.view_transform = "Standard"
    for look in ("None",):
        try:
            scn.view_settings.look = look
        except Exception:
            pass
    scn.render.resolution_x = width
    scn.render.resolution_y = height
    scn.render.resolution_percentage = 100
    scn.render.fps = o["fps"]
    scn.frame_start = 1
    scn.frame_end = o["frames"]
    scn.frame_step = 1

    scn.sequence_editor_create()
    se = scn.sequence_editor
    if hasattr(se, "sequences") and se.sequences is not None:
        seqs = se.sequences
    else:
        seqs = se.strips
    strip = seqs.new_image(name=o["prefix"], filepath=files[0], channel=1,
                           frame_start=1)
    for p in files[1:]:
        strip.elements.append(os.path.basename(p))
    try:
        se.sequences_all
        if hasattr(scn, "sequencer_colorspace_settings"):
            scn.sequencer_colorspace_settings.name = "sRGB"
    except Exception:
        pass

    scn.render.image_settings.file_format = "FFMPEG"
    scn.render.ffmpeg.format = "WEBM" if fmt == "webm" else "MPEG4"
    scn.render.ffmpeg.codec = "WEBM" if fmt == "webm" else "H264"
    scn.render.ffmpeg.constant_rate_factor = o["crf"]
    scn.render.ffmpeg.ffmpeg_preset = "GOOD"
    scn.render.ffmpeg.gopsize = 12
    scn.render.ffmpeg.audio_codec = "NONE"
    scn.render.use_file_extension = False
    scn.render.filepath = out
    bpy.ops.render.render(animation=True)
    if not os.path.isfile(out):
        # some builds still append the extension
        alt = out + "." + fmt
        if os.path.isfile(alt):
            os.replace(alt, out)
        else:
            raise SystemExit("Encoding finished but output missing: %s" % out)
    print("ENCODED %s (%s, %dx%d, %d frames, %dfps, %.1f KB)" % (
        out, fmt, width, height, o["frames"], o["fps"],
        os.path.getsize(out) / 1024.0))


def main():
    o = parse_args()
    fd = os.path.abspath(o["frames_dir"])
    files = []
    for i in range(1, o["frames"] + 1):
        p = os.path.join(fd, "%s_%04d.png" % (o["prefix"], i))
        if not os.path.isfile(p):
            raise SystemExit("Missing frame: %s" % p)
        files.append(p)

    img = bpy.data.images.load(files[0])
    w, h = img.size
    bpy.data.images.remove(img)

    formats = ["webm", "mp4"] if o["format"] == "both" else [o["format"]]
    stem = os.path.splitext(os.path.abspath(o["out"]))[0]
    for fmt in formats:
        out = stem + "." + fmt
        encode_one(files, w, h, o, fmt, out)


if __name__ == "__main__":
    main()
