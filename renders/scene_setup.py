#!/usr/bin/env python3
"""scene_setup.py - photoreal Blender render pipeline for the Signet One case.

Builds the full scene from scratch: imports the two STL shells, restores the
assembly orientation, adds recognisable stand-in electronics (GC9A01 display,
ESP32-S3 SuperMini, 803040 LiPo, optional 5 V breakout + D1 diode, 4x M3
countersunk screws, 4x heat-set inserts), procedural FDM/PCB/glass/metal
materials with 0.2 mm layer-line detail and print imperfections, a seamless
pale-blueprint studio cyclorama with softbox lighting, cameras and shots.

Assembly coordinates (metres after import, STLs are in mm):
  X = width (68), Y = height (+Y up, 96), Z = depth (front face z=0, rear +Z).
  front shell z 0 .. 21.6 mm; back cover z 21.85 .. 24.25 mm.
  Display centre (0, 8), floor at y = -48.1 mm.

Usage:
  blender -b -P renders/scene_setup.py -- [options]

Options:
  --quality draft|final     preset (draft 800px/48spp, final 1600px/256spp)
  --shots a,b,c|all         still shots (default: all)
  --anim turntable|exploded render an animation instead of stills
  --frames N                animation length in frames (default 120)
  --frame-start A           first animation frame to render (default 1)
  --frame-end B             last animation frame to render (default N)
  --outdir DIR              output directory (default ./drafts or ./out)
  --res WxH                 override resolution (disables per-shot aspect)
  --samples N               override Cycles samples
  --threads N               override CPU thread count
  --device cpu|cuda         Cycles device (default cpu). cuda requires a
                            CUDA-capable GPU and a Blender build with CUDA
                            (official binary); fails if no CUDA device exists
  --list-shots              print shot names (one per line) and exit
  --list-anims              print animation names and exit
"""

import bpy
import math
import mathutils
import os
import sys
import time

# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    opts = {
        "quality": "draft",
        "shots": None,
        "outdir": None,
        "res": None,
        "samples": None,
        "threads": None,
        "device": "cpu",
        "anim": None,
        "frames": 120,
        "frame_start": 1,
        "frame_end": None,
        "list_shots": False,
        "list_anims": False,
    }
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--quality", "--shots", "--outdir", "--res", "--samples",
                 "--threads", "--device", "--anim", "--frames", "--frame-start",
                 "--frame-end") and i + 1 >= len(argv):
            raise SystemExit("Missing value for %s" % a)
        if a == "--quality":
            opts["quality"] = argv[i + 1]; i += 2
        elif a == "--shots":
            v = argv[i + 1]
            opts["shots"] = None if v == "all" else [s.strip() for s in v.split(",") if s.strip()]
            i += 2
        elif a == "--outdir":
            opts["outdir"] = argv[i + 1]; i += 2
        elif a == "--res":
            w, h = argv[i + 1].lower().split("x")
            opts["res"] = (int(w), int(h)); i += 2
        elif a == "--samples":
            opts["samples"] = int(argv[i + 1]); i += 2
        elif a == "--threads":
            opts["threads"] = int(argv[i + 1]); i += 2
        elif a == "--device":
            opts["device"] = argv[i + 1].lower(); i += 2
        elif a == "--anim":
            opts["anim"] = argv[i + 1]; i += 2
        elif a == "--frames":
            opts["frames"] = int(argv[i + 1]); i += 2
        elif a == "--frame-start":
            opts["frame_start"] = int(argv[i + 1]); i += 2
        elif a == "--frame-end":
            opts["frame_end"] = int(argv[i + 1]); i += 2
        elif a == "--list-shots":
            opts["list_shots"] = True; i += 1
        elif a == "--list-anims":
            opts["list_anims"] = True; i += 1
        elif a in ("-h", "--help"):
            print(__doc__); sys.exit(0)
        else:
            raise SystemExit("Unknown argument: %s" % a)
    if opts["quality"] not in ("draft", "final"):
        raise SystemExit("--quality must be draft or final")
    if opts["device"] not in ("cpu", "cuda"):
        raise SystemExit("--device must be cpu or cuda")
    return opts


def M(v):
    return v * 0.001


def srgb_to_linear(c):
    def f(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c)


# --------------------------------------------------------------------------
# Assembly constants from scad/signet_one.scad (mm)
# --------------------------------------------------------------------------
FRONT_H = 21.6
BACK_GAP = 0.25
BACK_Z0 = FRONT_H + BACK_GAP       # 21.85
BACK_Z1 = 24.25
DY = 8.0
FLOOR_Y = -48.1

# Exploded pull-out along +Z (assembly axis), metres. Layers follow the SCAD
# exploded preview: electronics layer, battery, cover, screws (cover + gap).
# Layers separated along the assembly axis (+Z): 9 mm gaps from the shell
# through the battery (shell 0..21.6 -> inserts 30.6..36.3 -> electronics
# 45.3..57.0 -> battery 66.0..74.1 mm), then a wider 19 mm gap to the cover
# (93.1..95.5) and 9 mm to the screws (104.5..112.5) so the battery cell is
# not hidden behind the cover in the 3/4 exploded view.
EXPLODE = {
    "inserts": 0.0158,
    "display": 0.0441,
    "esp": 0.0441,
    "pwr": 0.0441,
    "battery": 0.0522,
    "back_cover": 0.0712,
    "screws": 0.0883,
}

GROUPS = ("front_shell", "back_cover", "display", "esp", "pwr",
          "battery", "inserts", "screws")

# --------------------------------------------------------------------------
# Scene reset
# --------------------------------------------------------------------------

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.feature_set = "SUPPORTED"
    scn.render.image_settings.file_format = "PNG"
    scn.render.image_settings.color_mode = "RGB"
    scn.render.image_settings.color_depth = "8"
    scn.render.image_settings.compression = 40
    scn.render.film_transparent = True
    scn.render.use_file_extension = True
    scn.view_settings.view_transform = "AgX"
    for look in ("AgX - Base Contrast", "AgX - Medium High Contrast", "None"):
        try:
            scn.view_settings.look = look
            break
        except Exception:
            pass
    scn.view_settings.exposure = 0.0
    scn.view_settings.gamma = 1.0
    scn.unit_settings.system = "METRIC"


def configure_device(scn, device):
    """Select the Cycles compute device. CPU leaves the scene untouched."""
    if device == "cpu":
        return
    if device != "cuda":
        raise SystemExit("--device must be cpu or cuda")
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except Exception as exc:
        raise SystemExit(
            "ERROR: --device cuda requested, but the Cycles add-on preferences "
            "are unavailable (%s)" % exc)
    try:
        prefs.compute_device_type = "CUDA"
    except Exception as exc:
        raise SystemExit(
            "ERROR: --device cuda requested, but this Blender build does not "
            "support CUDA (%s). Use the official Blender binary." % exc)
    prefs.refresh_devices()
    cuda_devs = [d for d in prefs.devices if d.type == "CUDA"]
    if not cuda_devs:
        found = ", ".join("%s (%s)" % (d.name, d.type) for d in prefs.devices)
        raise SystemExit(
            "ERROR: --device cuda requested, but no CUDA device is available "
            "(found: %s). Check the NVIDIA driver and that Blender is the "
            "official CUDA-enabled build." % (found or "none"))
    for d in prefs.devices:
        d.use = (d.type == "CUDA")
    scn.cycles.device = "GPU"
    print("DEVICE cuda: %s" % ", ".join(
        "%s (%s)" % (d.name, d.type) for d in cuda_devs))


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def link(obj):
    coll = bpy.context.scene.collection
    if obj.name not in coll.objects:
        coll.objects.link(obj)
    return obj


def auto_smooth(obj, angle_deg=35.0, smooth=True):
    mesh = obj.data
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    if hasattr(mesh, "set_sharp_from_angle"):
        try:
            mesh.set_sharp_from_angle(angle=math.radians(angle_deg))
        except Exception:
            pass


def import_stl(path, name, flip=False):
    """Import an STL (mm), scale to metres, apply transform.

    flip=True restores assembly orientation for back_cover.stl, exported in
    print orientation: assembly(x,y,z) = (x, -y, BACK_Z1 - z_stl).
    """
    before = set(bpy.data.objects)
    try:
        bpy.ops.wm.stl_import(filepath=path)
    except AttributeError:
        bpy.ops.import_mesh.stl(filepath=path)
    obj = (set(bpy.data.objects) - before).pop()
    obj.name = name
    obj.data.name = name
    obj.scale = (0.001, 0.001, 0.001)
    if flip:
        obj.rotation_euler = (math.pi, 0.0, 0.0)
        obj.location = (0.0, 0.0, M(BACK_Z1))
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)
    auto_smooth(obj, 32.0)
    return obj


def mat_simple(name, base_srgb, rough, metal=0.0, sheen=0.0, coat=0.0,
               rough_noise=0.0, bump_scale=0.0, bump_strength=0.0,
               emission=None, emission_strength=0.0):
    """Principled material. base_srgb is in sRGB display space."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    base = srgb_to_linear(base_srgb)
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = 0.55
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if rough_noise > 0.0:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 320.0
        noise.inputs["Detail"].default_value = 6.0
        rng = nt.nodes.new("ShaderNodeMapRange")
        rng.inputs["From Min"].default_value = 0.3
        rng.inputs["From Max"].default_value = 0.7
        rng.inputs["To Min"].default_value = max(0.02, rough - rough_noise)
        rng.inputs["To Max"].default_value = min(1.0, rough + rough_noise)
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], rng.inputs["Value"])
        nt.links.new(rng.outputs["Result"], bsdf.inputs["Roughness"])
    if bump_scale > 0.0 and bump_strength > 0.0:
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = bump_scale
        n2.inputs["Detail"].default_value = 8.0
        n2.inputs["Roughness"].default_value = 0.6
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.00015
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
        nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_print(name, base_srgb, layer=0.00035, roughness=0.46):
    """FDM-printed plastic: 0.2 mm procedural layer lines along Z (sine of
    z / layer with organic jitter), strong colour + roughness banding, sparse
    print blobs/zits, micro grain and stretched scratches. Procedural, metres."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    base = srgb_to_linear(base_srgb)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.0
        bsdf.inputs["Sheen Roughness"].default_value = 0.55
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # --- layer phase = z + organic jitter (waviness, slightly uneven layers)
    jitter = nt.nodes.new("ShaderNodeTexNoise")
    jitter.inputs["Scale"].default_value = 48.0
    jitter.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], jitter.inputs["Vector"])
    jmap = nt.nodes.new("ShaderNodeMapRange")
    jmap.inputs["From Min"].default_value = 0.0
    jmap.inputs["From Max"].default_value = 1.0
    jmap.inputs["To Min"].default_value = -layer * 0.30
    jmap.inputs["To Max"].default_value = layer * 0.30
    nt.links.new(jitter.outputs["Fac"], jmap.inputs["Value"])
    zadd = nt.nodes.new("ShaderNodeMath")
    zadd.operation = "ADD"
    nt.links.new(sep.outputs["Z"], zadd.inputs[0])
    nt.links.new(jmap.outputs["Result"], zadd.inputs[1])
    # continuous layer profile: sine of z/layer with organic jitter. (A
    # sawtooth/fract discontinuity wraps on flat bed faces where z is
    # constant and the jitter crosses zero, producing fake blotches.)
    phase = nt.nodes.new("ShaderNodeMath")
    phase.operation = "MULTIPLY"
    phase.inputs[1].default_value = 2.0 * math.pi / layer
    nt.links.new(zadd.outputs["Value"], phase.inputs[0])
    sine = nt.nodes.new("ShaderNodeMath")
    sine.operation = "SINE"
    nt.links.new(phase.outputs["Value"], sine.inputs[0])
    band = nt.nodes.new("ShaderNodeMapRange")
    band.inputs["From Min"].default_value = -1.0
    band.inputs["From Max"].default_value = 1.0
    band.inputs["To Min"].default_value = 0.0
    band.inputs["To Max"].default_value = 1.0
    nt.links.new(sine.outputs["Value"], band.inputs["Value"])

    # --- sparse print blobs / zits: thresholded noise mask
    blob_noise = nt.nodes.new("ShaderNodeTexNoise")
    blob_noise.inputs["Scale"].default_value = 850.0
    blob_noise.inputs["Detail"].default_value = 4.0
    blob_noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], blob_noise.inputs["Vector"])
    blob_mask = nt.nodes.new("ShaderNodeMapRange")
    blob_mask.inputs["From Min"].default_value = 0.70
    blob_mask.inputs["From Max"].default_value = 0.80
    blob_mask.inputs["To Min"].default_value = 0.0
    blob_mask.inputs["To Max"].default_value = 1.0
    blob_mask.clamp = True
    nt.links.new(blob_noise.outputs["Fac"], blob_mask.inputs["Value"])

    # --- colour banding (strong but calm) + large-scale mottling
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.interpolation = "B_SPLINE"
    ramp.color_ramp.elements[0].position = 0.04
    ramp.color_ramp.elements[0].color = (base[0] * 0.42, base[1] * 0.42, base[2] * 0.42, 1.0)
    ramp.color_ramp.elements[1].position = 0.96
    ramp.color_ramp.elements[1].color = (base[0] * 1.30, base[1] * 1.30, base[2] * 1.30, 1.0)
    mid = ramp.color_ramp.elements.new(0.26)
    mid.color = (base[0] * 0.82, base[1] * 0.82, base[2] * 0.82, 1.0)
    hi = ramp.color_ramp.elements.new(0.68)
    hi.color = (base[0] * 1.58, base[1] * 1.58, base[2] * 1.58, 1.0)
    nt.links.new(band.outputs["Result"], ramp.inputs["Fac"])
    mottle = nt.nodes.new("ShaderNodeTexNoise")
    mottle.inputs["Scale"].default_value = 42.0
    mottle.inputs["Detail"].default_value = 4.0
    mottle.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], mottle.inputs["Vector"])
    mmap = nt.nodes.new("ShaderNodeMapRange")
    mmap.inputs["From Min"].default_value = 0.30
    mmap.inputs["From Max"].default_value = 0.70
    mmap.inputs["To Min"].default_value = 0.955
    mmap.inputs["To Max"].default_value = 1.045
    nt.links.new(mottle.outputs["Fac"], mmap.inputs["Value"])
    # macro banding: ~1.1 mm (5-6 layer) extrusion variation, readable on
    # side/bevel walls in full-size product shots where single 0.2 mm layers
    # are near the pixel pitch
    macro_phase = nt.nodes.new("ShaderNodeMath")
    macro_phase.operation = "MULTIPLY"
    macro_phase.inputs[1].default_value = 2.0 * math.pi / (layer * 5.5)
    nt.links.new(zadd.outputs["Value"], macro_phase.inputs[0])
    macro_sin = nt.nodes.new("ShaderNodeMath")
    macro_sin.operation = "SINE"
    nt.links.new(macro_phase.outputs["Value"], macro_sin.inputs[0])
    macro_map = nt.nodes.new("ShaderNodeMapRange")
    macro_map.inputs["From Min"].default_value = -1.0
    macro_map.inputs["From Max"].default_value = 1.0
    macro_map.inputs["To Min"].default_value = 0.86
    macro_map.inputs["To Max"].default_value = 1.13
    nt.links.new(macro_sin.outputs["Value"], macro_map.inputs["Value"])
    mix0 = nt.nodes.new("ShaderNodeMixRGB")
    mix0.blend_type = "MULTIPLY"
    mix0.inputs["Fac"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mix0.inputs["Color1"])
    nt.links.new(macro_map.outputs["Result"], mix0.inputs["Color2"])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs["Fac"].default_value = 1.0
    nt.links.new(mix0.outputs["Color"], mix.inputs["Color1"])
    nt.links.new(mmap.outputs["Result"], mix.inputs["Color2"])
    # blobs are slightly darker (dusty filament)
    blob_dark = nt.nodes.new("ShaderNodeMixRGB")
    blob_dark.blend_type = "MIX"
    blob_dark.inputs["Color1"].default_value = (1.0, 1.0, 1.0, 1.0)
    blob_dark.inputs["Color2"].default_value = (0.50, 0.50, 0.50, 1.0)
    nt.links.new(blob_mask.outputs["Result"], blob_dark.inputs["Fac"])
    blob_col = nt.nodes.new("ShaderNodeMixRGB")
    blob_col.blend_type = "MULTIPLY"
    blob_col.inputs["Fac"].default_value = 1.0
    nt.links.new(mix.outputs["Color"], blob_col.inputs["Color1"])
    nt.links.new(blob_dark.outputs["Color"], blob_col.inputs["Color2"])
    nt.links.new(blob_col.outputs["Color"], bsdf.inputs["Base Color"])

    # --- roughness: broad blotches + layer variation + blobs rougher
    rnoise = nt.nodes.new("ShaderNodeTexNoise")
    rnoise.inputs["Scale"].default_value = 420.0
    rnoise.inputs["Detail"].default_value = 6.0
    rnoise.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], rnoise.inputs["Vector"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.30
    rmap.inputs["From Max"].default_value = 0.70
    rmap.inputs["To Min"].default_value = roughness - 0.07
    rmap.inputs["To Max"].default_value = roughness + 0.08
    nt.links.new(rnoise.outputs["Fac"], rmap.inputs["Value"])
    rband = nt.nodes.new("ShaderNodeMapRange")
    rband.inputs["From Min"].default_value = 0.0
    rband.inputs["From Max"].default_value = 1.0
    rband.inputs["To Min"].default_value = -0.06
    rband.inputs["To Max"].default_value = 0.06
    nt.links.new(band.outputs["Result"], rband.inputs["Value"])
    radd1 = nt.nodes.new("ShaderNodeMath")
    radd1.operation = "ADD"
    nt.links.new(rmap.outputs["Result"], radd1.inputs[0])
    nt.links.new(rband.outputs["Result"], radd1.inputs[1])
    rblob = nt.nodes.new("ShaderNodeMath")
    rblob.operation = "MULTIPLY"
    rblob.inputs[1].default_value = 0.14
    nt.links.new(blob_mask.outputs["Result"], rblob.inputs[0])
    radd2 = nt.nodes.new("ShaderNodeMath")
    radd2.operation = "ADD"
    nt.links.new(radd1.outputs["Value"], radd2.inputs[0])
    nt.links.new(rblob.outputs["Value"], radd2.inputs[1])
    rclamp = nt.nodes.new("ShaderNodeClamp")
    rclamp.inputs["Min"].default_value = 0.18
    rclamp.inputs["Max"].default_value = 0.92
    nt.links.new(radd2.outputs["Value"], rclamp.inputs["Value"])
    nt.links.new(rclamp.outputs["Result"], bsdf.inputs["Roughness"])

    # --- bump chain: layer ridges -> blobs -> micro grain -> scratches
    bump1 = nt.nodes.new("ShaderNodeBump")
    bump1.inputs["Strength"].default_value = 0.85
    bump1.inputs["Distance"].default_value = 0.00011
    nt.links.new(band.outputs["Result"], bump1.inputs["Height"])

    bump_blob = nt.nodes.new("ShaderNodeBump")
    bump_blob.inputs["Strength"].default_value = 0.55
    bump_blob.inputs["Distance"].default_value = 0.00006
    nt.links.new(blob_mask.outputs["Result"], bump_blob.inputs["Height"])
    nt.links.new(bump1.outputs["Normal"], bump_blob.inputs["Normal"])

    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 1500.0
    grain.inputs["Detail"].default_value = 8.0
    grain.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], grain.inputs["Vector"])
    bump2 = nt.nodes.new("ShaderNodeBump")
    bump2.inputs["Strength"].default_value = 0.20
    bump2.inputs["Distance"].default_value = 0.00002
    nt.links.new(grain.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump_blob.outputs["Normal"], bump2.inputs["Normal"])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 28.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    scratch = nt.nodes.new("ShaderNodeTexNoise")
    scratch.inputs["Scale"].default_value = 900.0
    scratch.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], scratch.inputs["Vector"])
    bump3 = nt.nodes.new("ShaderNodeBump")
    bump3.inputs["Strength"].default_value = 0.06
    bump3.inputs["Distance"].default_value = 0.000015
    nt.links.new(scratch.outputs["Fac"], bump3.inputs["Height"])
    nt.links.new(bump2.outputs["Normal"], bump3.inputs["Normal"])
    nt.links.new(bump3.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_screen(name, ring_r=0.0084, ring_w=0.0009, dot_r=0.0022):
    """Dark glossy round display with a subtle emissive ring + dot glyph."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.004, 0.007, 0.012, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.16
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    def sq(sock):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = "POWER"
        n.inputs[1].default_value = 2.0
        nt.links.new(sock, n.inputs[0])
        return n

    x2, y2 = sq(sep.outputs["X"]), sq(sep.outputs["Y"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(x2.outputs["Value"], add.inputs[0])
    nt.links.new(y2.outputs["Value"], add.inputs[1])
    rad = nt.nodes.new("ShaderNodeMath"); rad.operation = "SQRT"
    nt.links.new(add.outputs["Value"], rad.inputs[0])

    def between(lo, hi):
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "GREATER_THAN"
        a.inputs[1].default_value = lo
        nt.links.new(rad.outputs["Value"], a.inputs[0])
        b = nt.nodes.new("ShaderNodeMath"); b.operation = "LESS_THAN"
        b.inputs[1].default_value = hi
        nt.links.new(rad.outputs["Value"], b.inputs[0])
        c = nt.nodes.new("ShaderNodeMath"); c.operation = "MULTIPLY"
        nt.links.new(a.outputs["Value"], c.inputs[0])
        nt.links.new(b.outputs["Value"], c.inputs[1])
        return c

    ring = between(ring_r - ring_w * 0.5, ring_r + ring_w * 0.5)
    dot = between(-1.0, dot_r)
    ring2 = between(0.0135, 0.0145)      # faint outer dial ring
    mmax = nt.nodes.new("ShaderNodeMath"); mmax.operation = "MAXIMUM"
    nt.links.new(ring.outputs["Value"], mmax.inputs[0])
    nt.links.new(dot.outputs["Value"], mmax.inputs[1])
    mmax2 = nt.nodes.new("ShaderNodeMath"); mmax2.operation = "MAXIMUM"
    nt.links.new(mmax.outputs["Value"], mmax2.inputs[0])
    nt.links.new(ring2.outputs["Value"], mmax2.inputs[1])

    col = nt.nodes.new("ShaderNodeMixRGB")
    col.inputs["Color1"].default_value = (0.004, 0.010, 0.018, 1.0)
    col.inputs["Color2"].default_value = (0.06, 0.55, 0.78, 1.0)
    nt.links.new(mmax2.outputs["Value"], col.inputs["Fac"])
    nt.links.new(col.outputs["Color"], bsdf.inputs["Emission Color"])
    estr = nt.nodes.new("ShaderNodeMapRange")
    estr.inputs["To Min"].default_value = 0.04
    estr.inputs["To Max"].default_value = 3.5
    nt.links.new(mmax2.outputs["Value"], estr.inputs["Value"])
    nt.links.new(estr.outputs["Result"], bsdf.inputs["Emission Strength"])
    return m


def add_box(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0, group=None, groups=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    o = bpy.context.object
    o.name = name
    o.data.name = name
    o.scale = (M(x1 - x0), M(y1 - y0), M(z1 - z0))
    o.location = (M((x0 + x1) / 2), M((y0 + y1) / 2), M((z0 + z1) / 2))
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width = M(bevel)
        mod.segments = 2
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
    o.data.materials.append(mat)
    auto_smooth(o, 40.0)
    link(o)
    if group and groups is not None:
        groups[group].append(o)
    return o


def add_cyl(name, x, y, z0, z1, r, mat, verts=64, group=None, groups=None):
    """Cylinder along Z between z0 and z1 (mm)."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=M(r), depth=M(z1 - z0),
        location=(M(x), M(y), M((z0 + z1) / 2)))
    o = bpy.context.object
    o.name = name
    o.data.name = name
    o.data.materials.append(mat)
    auto_smooth(o, 50.0)
    link(o)
    if group and groups is not None:
        groups[group].append(o)
    return o


def add_rod(name, p0, p1, r, mat, verts=16, group=None, groups=None):
    """Cylinder between two arbitrary points (metres, in mm-space args)."""
    import mathutils
    v0 = mathutils.Vector(tuple(M(v) for v in p0))
    v1 = mathutils.Vector(tuple(M(v) for v in p1))
    d = v1 - v0
    length = d.length
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=M(r), depth=length,
                                        location=(v0 + v1) / 2.0)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.name = name
    o.data.name = name
    o.data.materials.append(mat)
    auto_smooth(o, 50.0)
    link(o)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    o.select_set(False)
    if group and groups is not None:
        groups[group].append(o)
    return o


def add_cone(name, x, y, z0, z1, r0, r1, mat, verts=64, group=None, groups=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=M(r0), radius2=M(r1),
                                    depth=M(z1 - z0),
                                    location=(M(x), M(y), M((z0 + z1) / 2)))
    o = bpy.context.object
    o.name = name
    o.data.name = name
    o.data.materials.append(mat)
    auto_smooth(o, 50.0)
    link(o)
    if group and groups is not None:
        groups[group].append(o)
    return o


def add_text(name, body, size_mm, loc, mat, rot=(0.0, math.pi, 0.0),
             extrude_mm=0.05, group=None, groups=None, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = M(size_mm)
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = M(extrude_mm)
    cu.resolution_u = 3
    o = bpy.data.objects.new(name, cu)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    link(o)
    if group and groups is not None:
        groups[group].append(o)
    return o


# --------------------------------------------------------------------------
# Geometry
# --------------------------------------------------------------------------

def build_geometry():
    groups = {k: [] for k in GROUPS}
    base_loc = {}
    base_rot = {}

    stl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl")
    front = import_stl(os.path.join(stl_dir, "front_shell.stl"), "front_shell")
    back = import_stl(os.path.join(stl_dir, "back_cover.stl"), "back_cover", flip=True)
    m_front = mat_print("print_front", (0.168, 0.176, 0.196), roughness=0.50)
    m_back = mat_print("print_back", (0.120, 0.126, 0.142), roughness=0.52)
    front.data.materials.append(m_front)
    back.data.materials.append(m_back)
    groups["front_shell"].append(front)
    groups["back_cover"].append(back)

    # ---- electronics materials
    m_screen = mat_screen("display_screen")
    m_glass_edge = mat_simple("display_glass_bezel", (0.01, 0.011, 0.014), 0.04, coat=1.0)
    m_pcb_blue = mat_simple("pcb_blue", (0.04, 0.16, 0.50), 0.38, rough_noise=0.08)
    m_pcb_dark = mat_simple("pcb_dark", (0.035, 0.04, 0.05), 0.36, rough_noise=0.06)
    m_pcb_red = mat_simple("pcb_red", (0.55, 0.06, 0.05), 0.38, rough_noise=0.06)
    m_black = mat_simple("plastic_black", (0.03, 0.03, 0.033), 0.42, rough_noise=0.05)
    m_chip = mat_simple("chip_epoxy", (0.045, 0.047, 0.052), 0.34, rough_noise=0.04)
    m_metal = mat_simple("metal_usbc", (0.72, 0.74, 0.77), 0.26, metal=1.0,
                         rough_noise=0.08)
    m_steel = mat_simple("screw_steel", (0.70, 0.71, 0.74), 0.24, metal=1.0,
                         rough_noise=0.10)
    m_gold = mat_simple("metal_gold", (0.86, 0.69, 0.25), 0.28, metal=1.0)
    m_brass = mat_simple("insert_brass", (0.76, 0.60, 0.28), 0.32, metal=1.0,
                         rough_noise=0.10)
    m_ceramic = mat_simple("antenna_red", (0.62, 0.10, 0.08), 0.48)
    m_pouch = mat_simple("battery_pouch", (0.72, 0.75, 0.80), 0.30, metal=0.60,
                         sheen=0.25, rough_noise=0.07, bump_scale=180.0,
                         bump_strength=0.18)
    m_label = mat_simple("battery_label", (0.07, 0.28, 0.62), 0.45)
    m_label_ink = mat_simple("battery_ink", (0.88, 0.90, 0.92), 0.55)
    m_red = mat_simple("wire_red", (0.60, 0.06, 0.05), 0.42)
    m_wire = mat_simple("wire_black", (0.035, 0.035, 0.038), 0.42)
    m_diode = mat_simple("diode_epoxy", (0.05, 0.05, 0.055), 0.36)
    m_smd = mat_simple("smd_cap", (0.36, 0.25, 0.14), 0.42)

    # ---- GC9A01 round display: centre (0, 8), r 17.8 lens, r 19 PCB, tab
    add_cyl("disp_lens", 0, DY, 1.2, 2.28, 17.8, m_glass_edge, group="display", groups=groups)
    add_cyl("disp_screen", 0, DY, 1.18, 1.205, 16.2, m_screen, group="display", groups=groups)
    add_cyl("disp_pcb", 0, DY, 2.4, 4.4, 19.0, m_pcb_blue, group="display", groups=groups)
    add_box("disp_tab", -11.5, 11.5, DY - 26.5, DY - 14.0, 2.4, 4.4, m_pcb_blue,
            group="display", groups=groups)
    add_box("disp_header", -8.9, 8.9, DY - 26.1, DY - 23.6, 4.4, 6.9, m_black,
            bevel=0.2, group="display", groups=groups)
    for i in range(-3, 4):
        add_cyl("disp_pin_%d" % i, i * 2.54, DY - 24.85, 4.4, 6.95, 0.32, m_gold,
                verts=16, group="display", groups=groups)
    # a few tiny SMD parts on the visible back of the round PCB
    for i, (px, py) in enumerate(((-13, 11), (-10, 14), (12, 12), (14, 5), (-14, 2))):
        add_box("disp_smd_%d" % i, px - 1.0, px + 1.0, py - 0.6, py + 0.6,
                4.4, 5.0, m_smd, group="display", groups=groups)

    # ---- ESP32-S3 SuperMini: board x +-6, y -44..-20, z 8..9.6
    add_box("esp_pcb", -6, 6, -44, -20, 8.0, 9.6, m_pcb_dark, bevel=0.35,
            group="esp", groups=groups)
    add_box("esp_usb", -4.5, 4.5, -45.2, -37.4, 9.6, 12.9, m_metal, bevel=0.25,
            group="esp", groups=groups)
    add_box("esp_usb_mouth", -3.8, 3.8, -45.3, -45.1, 10.05, 12.45, m_black,
            group="esp", groups=groups)
    add_box("esp_antenna", -2.5, 2.5, -21.9, -20.4, 9.6, 10.15, m_ceramic,
            bevel=0.1, group="esp", groups=groups)
    add_cyl("esp_chip_main", 0.0, -30.0, 9.6, 10.55, 2.6, m_chip, verts=32,
            group="esp", groups=groups)
    add_box("esp_chip_flash", -1.9, 1.9, -26.8, -23.8, 9.6, 10.35, m_chip,
            bevel=0.15, group="esp", groups=groups)
    add_box("esp_reg", -2.4, 0.0, -23.4, -22.2, 9.6, 10.15, m_chip,
            group="esp", groups=groups)
    for bx in (-3.5, 3.5):
        add_cyl("esp_btn_%d" % (0 if bx < 0 else 1), bx, -36.0, 9.6, 11.0, 1.25,
                m_black, verts=28, group="esp", groups=groups)
    for sx in (-1, 1):
        for i in range(9):
            yy = -44.0 + 1.92 + i * 2.54
            add_box("esp_pad_%s%d" % ("l" if sx < 0 else "r", i),
                    sx * 5.45 - 0.7, sx * 5.45 + 0.7, yy, yy + 1.3,
                    9.6, 9.72, m_gold, group="esp", groups=groups)

    # ---- optional 5 V JYCONNECTS breakout + inline Schottky diode D1
    add_box("pwr_pcb", -7.5, 7.5, 32.1, 44.1, 8.0, 9.6, m_pcb_red, bevel=0.3,
            group="pwr", groups=groups)
    add_box("pwr_usb", -4.45, 4.45, 43.7, 45.5, 9.6, 12.9, m_metal, bevel=0.25,
            group="pwr", groups=groups)
    add_box("pwr_usb_mouth", -3.8, 3.8, 45.55, 45.6, 10.05, 12.45, m_black,
            group="pwr", groups=groups)
    for i in range(6):
        add_cyl("pwr_pad_%d" % i, (i - 2.5) * 2.54, 41.3, 9.6, 9.78, 0.78, m_gold,
                verts=20, group="pwr", groups=groups)
    # D1 axial Schottky diode beside the PWR board (axis along X, y=38.5, z=10.5)
    add_rod("diode_body", (9.0, 38.5, 10.5), (13.0, 38.5, 10.5), 1.15, m_diode,
            verts=32, group="pwr", groups=groups)
    add_rod("diode_band", (11.7, 38.5, 10.5), (12.3, 38.5, 10.5), 1.21, m_metal,
            verts=32, group="pwr", groups=groups)
    add_rod("diode_lead_a", (5.0, 38.5, 10.5), (9.0, 38.5, 10.5), 0.28, m_metal,
            verts=12, group="pwr", groups=groups)
    add_rod("diode_lead_b", (13.0, 38.5, 10.5), (17.0, 38.5, 10.5), 0.28,
            m_metal, verts=12, group="pwr", groups=groups)

    # ---- 803040 LiPo: x +-20, y -4.3..25.7, z 13.85..21.85
    add_box("battery", -20, 20, -4.3, 25.7, 13.85, 21.85, m_pouch, bevel=1.4,
            group="battery", groups=groups)
    add_box("bat_label_band", -19.95, 19.95, -4.15, 7.5, 13.80, 13.86, m_label,
            group="battery", groups=groups)
    add_box("bat_label_strip", -16.0, 16.0, 8.6, 21.5, 13.80, 13.85, m_label,
            group="battery", groups=groups)
    add_text("bat_text", "803040  3.7V  1000mAh", 2.1,
             (0.0, M(15.05), M(13.785)), m_label_ink, extrude_mm=0.04,
             group="battery", groups=groups)
    # matching wrap label on the rear face so the cell reads from rear angles too
    add_box("bat_label_band_r", -19.95, 19.95, -4.15, 7.5, 21.85, 21.91, m_label,
            group="battery", groups=groups)
    add_box("bat_label_strip_r", -16.0, 16.0, 8.6, 21.5, 21.86, 21.91, m_label,
            group="battery", groups=groups)
    add_text("bat_text_r", "803040  3.7V  1000mAh", 2.1,
             (0.0, M(15.05), M(21.93)), m_label_ink, rot=(0.0, 0.0, 0.0),
             extrude_mm=0.04, group="battery", groups=groups)
    add_rod("bat_lead_red", (-6.0, -4.3, 19.8), (-6.0, -8.8, 19.8), 0.45, m_red,
            verts=16, group="battery", groups=groups)
    add_rod("bat_lead_blk", (-3.5, -4.3, 19.8), (-3.5, -8.8, 19.8), 0.45, m_wire,
            verts=16, group="battery", groups=groups)

    # ---- 4x M3x8 countersunk screws + heat-set inserts
    for sx in (-1, 1):
        for sy in (-1, 1):
            tag = "%s%s" % ("n" if sx < 0 else "p", "n" if sy < 0 else "p")
            x, y = sx * 23.0, sy * 38.0
            add_cyl("screw_shank_" + tag, x, y, 16.2, 22.6, 1.5, m_steel,
                    verts=24, group="screws", groups=groups)
            add_cone("screw_head_" + tag, x, y, 22.55, 24.25, 1.5, 3.0, m_steel,
                     verts=48, group="screws", groups=groups)
            add_cyl("screw_hex_" + tag, x, y, 24.20, 24.27, 1.45, m_black,
                    verts=6, group="screws", groups=groups)
            add_cyl("insert_" + tag, x, y, 14.8, 20.5, 2.3, m_brass,
                    verts=40, group="inserts", groups=groups)
            add_cyl("insert_bore_" + tag, x, y, 20.46, 20.53, 1.6, m_black,
                    verts=32, group="inserts", groups=groups)

    for g, objs in groups.items():
        for o in objs:
            base_loc[o.name] = o.location.copy()
            base_rot[o.name] = tuple(o.rotation_euler)
    return groups, base_loc, base_rot


# --------------------------------------------------------------------------
# Studio: cyclorama, world, lights
# --------------------------------------------------------------------------

def setup_compositor():
    """Composite the transparent render over a seamless pale blueprint
    backdrop (no horizon/band). Shadow-catcher floor contributes soft contact
    shadows; the background colour is linear and tuned for AgX to land near
    the site's #edf1f3 pale blue-grey."""
    scn = bpy.context.scene
    scn.use_nodes = True
    nt = scn.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    bg = nt.nodes.new("CompositorNodeRGB")
    bg.outputs[0].default_value = (4.30, 4.90, 5.35, 1.0)
    ao = nt.nodes.new("CompositorNodeAlphaOver")
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(bg.outputs[0], ao.inputs[1])
    nt.links.new(rl.outputs["Image"], ao.inputs[2])
    nt.links.new(ao.outputs[0], comp.inputs[0])


def build_studio():
    # --- world: cool ambient fill + soft reflections (not visible directly:
    # film is transparent and the compositor supplies the seamless backdrop)
    w = bpy.data.worlds.new("StudioWorld")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.50, 0.55, 0.63, 1.0)
    bg.inputs["Strength"].default_value = 0.10

    # --- shadow-catcher floor: only soft shadows reach the composited sweep
    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0.0, M(FLOOR_Y), 0.0),
                                     rotation=(math.pi / 2.0, 0.0, 0.0))
    floor = bpy.context.object
    floor.name = "floor_shadow_catcher"
    floor.data.materials.append(
        mat_simple("floor_catcher", (0.72, 0.74, 0.76), 0.8))
    floor.is_shadow_catcher = True
    link(floor)

    setup_compositor()

    tgt = bpy.data.objects.new("aim", None)
    tgt.empty_display_size = 0.01
    tgt.location = (0, 0, 0.012)
    link(tgt)

    def area_light(name, loc, size, energy, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.shape = "SQUARE"
        ld.size = size
        ld.energy = energy
        ld.color = color
        o = bpy.data.objects.new(name, ld)
        o.location = loc
        link(o)
        edge = mathutils.Vector(tgt.location) - mathutils.Vector(loc)
        o.rotation_euler = edge.to_track_quat("-Z", "Y").to_euler()
        return o

    # Directional soft key from front-left, restrained fill, and strong rim
    # lights behind/beside the product so graphite edges + layer ridges read.
    area_light("key_front", (-0.48, 0.44, -0.34), 0.20, 10.0, (1.0, 0.978, 0.94))
    area_light("fill_front", (0.40, 0.04, -0.24), 0.55, 0.30, (0.92, 0.96, 1.0))
    area_light("top_soft", (0.02, 0.62, 0.02), 0.70, 0.8, (1.0, 1.0, 1.0))
    area_light("rim_rear_right", (0.38, 0.22, 0.32), 0.22, 12.0, (0.96, 0.985, 1.0))
    area_light("rim_rear_left", (-0.38, 0.14, 0.26), 0.26, 5.0, (0.95, 0.98, 1.0))
    area_light("fill_rear", (0.34, 0.06, 0.34), 0.50, 0.35, (0.96, 0.98, 1.0))
    area_light("kick_front_low", (-0.32, -0.10, -0.22), 0.28, 0.55, (0.95, 0.97, 1.0))
    area_light("rim_side_right", (0.46, 0.24, -0.04), 0.20, 7.0, (1.0, 1.0, 1.0))
    return tgt


def look_quat(loc, target):
    """Camera rotation for a Y-up scene: local -Z looks at target, local +Y
    stays as close to world +Y (up) as possible."""
    loc = mathutils.Vector(loc)
    tgt = mathutils.Vector(target)
    f = (tgt - loc).normalized()
    up = mathutils.Vector((0.0, 1.0, 0.0))
    r = f.cross(up)
    if r.length < 1e-6:
        r = mathutils.Vector((1.0, 0.0, 0.0))
    r.normalize()
    u = r.cross(f).normalized()
    b = -f
    m = mathutils.Matrix(((r.x, u.x, b.x),
                          (r.y, u.y, b.y),
                          (r.z, u.z, b.z)))
    return m.to_quaternion()


def add_camera(name, loc, target, lens=50):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.002
    cd.clip_end = 100.0
    o = bpy.data.objects.new(name, cd)
    o.location = loc
    tgt_loc = target.location if hasattr(target, "location") else target
    o.rotation_euler = look_quat(loc, tgt_loc).to_euler()
    link(o)
    return o


# --------------------------------------------------------------------------
# Shots
# --------------------------------------------------------------------------
# loc / aim in metres, lens in mm, aspect = width/height.
# only / hidden refer to groups; explode pulls groups apart along +Z.

CARD = 4.0 / 3.0

SHOTS = {
    # ---- assembled product
    "hero": dict(
        loc=(-0.108, 0.078, -0.172), aim=(0.0, 0.002, 0.0115), lens=55,
        aspect=1.0),
    "front": dict(
        loc=(0.0, 0.010, -0.215), aim=(0.0, 0.002, 0.012), lens=60,
        aspect=1.0),
    "rear": dict(
        loc=(0.0, 0.010, 0.240), aim=(0.0, 0.002, 0.012), lens=60,
        aspect=1.0),
    "rear_34": dict(
        loc=(0.105, 0.076, 0.185), aim=(0.0, 0.002, 0.012), lens=55,
        aspect=1.0),
    # ---- exploded stack along +Z
    "exploded": dict(
        loc=(-0.499, 0.174, 0.300), aim=(0.0, 0.000, 0.056), lens=135,
        explode=True, aspect=1.0),
    # ---- detail close-ups
    "closeup_display": dict(
        loc=(0.060, 0.078, -0.150), aim=(0.0, 0.020, 0.0025), lens=72,
        aspect=CARD),
    "closeup_usb": dict(
        loc=(0.032, -0.038, -0.058), aim=(0.0, -0.008, 0.011), lens=80,
        aspect=CARD, lift=0.040),
    "closeup_battery": dict(
        loc=(0.135, 0.100, -0.030), aim=(0.0, 0.008, 0.075), lens=58,
        explode=True, only=["battery", "back_cover"], aspect=CARD),
    # ---- 01 Hardware card assets: front shell
    "part_front_shell": dict(
        loc=(-0.100, 0.088, -0.145), aim=(0.0, 0.002, 0.010), lens=55,
        only=["front_shell"], aspect=CARD),
    "part_front_shell_front": dict(
        loc=(0.0, 0.016, -0.205), aim=(0.0, 0.002, 0.011), lens=60,
        only=["front_shell"], aspect=CARD),
    "part_front_shell_usb": dict(
        loc=(0.080, -0.043, -0.150), aim=(0.0, 0.040, 0.011), lens=52,
        only=["front_shell"], aspect=CARD, lift=0.040),
    # ---- back cover exterior / interior
    "part_back_cover_exterior": dict(
        loc=(0.100, 0.070, 0.160), aim=(0.0, 0.002, 0.023), lens=55,
        only=["back_cover"], aspect=CARD),
    "part_back_cover_interior": dict(
        loc=(-0.090, 0.082, -0.125), aim=(0.0, 0.011, 0.019), lens=55,
        only=["back_cover"], aspect=CARD),
    # ---- electronics / hardware stand-ins
    "part_display": dict(
        loc=(-0.068, 0.056, -0.092), aim=(0.0, 0.004, 0.0042), lens=62,
        only=["display"], aspect=CARD),
    "part_esp32": dict(
        loc=(-0.052, 0.006, 0.078), aim=(0.0, -0.031, 0.0105), lens=66,
        only=["esp"], aspect=CARD),
    "part_battery": dict(
        loc=(-0.060, 0.058, -0.070), aim=(0.0, 0.0107, 0.01785), lens=62,
        only=["battery"], aspect=CARD),
    "part_pwr": dict(
        loc=(-0.042, 0.044, 0.052), aim=(0.006, 0.038, 0.0105), lens=78,
        only=["pwr"], aspect=CARD),
    "part_screws": dict(
        loc=(0.040, -0.012, -0.062), aim=(0.0, -0.041, 0.011), lens=75,
        only=["screws"], pose="screws_grid", aspect=CARD),
}

SHOT_ORDER = list(SHOTS.keys())
ANIMS = ("turntable", "exploded")


def apply_explode(groups, base_loc, on):
    for g, off in EXPLODE.items():
        for o in groups[g]:
            base = base_loc[o.name]
            o.location = (base.x, base.y, base.z + (off if on else 0.0))


def set_hidden(groups, only=None, hidden=None):
    for g, objs in groups.items():
        vis = True
        if only is not None:
            vis = g in only
        if hidden is not None and g in hidden:
            vis = False
        for o in objs:
            o.hide_render = not vis
            o.hide_viewport = not vis


def reset_transforms(groups, base_loc, base_rot):
    for objs in groups.values():
        for o in objs:
            o.location = base_loc[o.name].copy()
            o.rotation_euler = base_rot[o.name]
            s = o.scale
            o.scale = s


def apply_pose(groups, base_loc, base_rot, pose, tgt, aim):
    """Special per-shot object arrangements (restored by reset_transforms)."""
    if pose == "screws_grid":
        # Stand the four screws on their tips on the studio floor in a 2x2 grid.
        idx = 0
        for sx in (-1, 1):
            for sy in (-1, 1):
                tag = "%s%s" % ("n" if sx < 0 else "p", "n" if sy < 0 else "p")
                tx = sx * 11.0
                tz = 12.0 + sy * 10.0
                # rest on the tip: tip at floor, shank 6.4 -> head 1.7
                y_tip = M(FLOOR_Y) + 0.0002
                specs = (("screw_shank_" + tag, y_tip + M(3.2)),
                         ("screw_head_" + tag, y_tip + M(6.4 + 0.85)),
                         ("screw_hex_" + tag, y_tip + M(6.4 + 1.7 - 0.02)))
                for nm, yy in specs:
                    o = bpy.data.objects[nm]
                    o.rotation_euler = (-math.pi / 2, 0.0, 0.0)
                    o.location = (M(tx), yy, M(tz))
                idx += 1


def render_still(scn, shot_name, spec, opts, preset, outdir, tgt, groups,
                 base_loc, base_rot):
    t0 = time.time()
    reset_transforms(groups, base_loc, base_rot)
    set_hidden(groups, only=spec.get("only"), hidden=spec.get("hidden"))
    apply_explode(groups, base_loc, bool(spec.get("explode")))
    apply_pose(groups, base_loc, base_rot, spec.get("pose"), tgt, spec["aim"])
    if spec.get("lift"):
        for objs in groups.values():
            for o in objs:
                o.location.y += spec["lift"]
    tgt.location = spec["aim"]
    cam = add_camera("cam_" + shot_name, spec["loc"], tgt, spec.get("lens", 50))
    scn.camera = cam

    if opts["res"]:
        rw, rh = opts["res"]
    else:
        base = preset["long"]
        aspect = spec.get("aspect", 1.0)
        if aspect >= 1.0:
            rw, rh = base, int(round(base / aspect))
        else:
            rw, rh = int(round(base * aspect)), base
    scn.render.resolution_x = rw
    scn.render.resolution_y = rh
    outpath = os.path.join(outdir, shot_name + ".png")
    scn.render.filepath = outpath
    bpy.ops.render.render(write_still=True)
    print("SHOT_DONE %s %dx%d %.1fs -> %s" % (shot_name, rw, rh, time.time() - t0, outpath))
    bpy.data.objects.remove(cam)
    reset_transforms(groups, base_loc, base_rot)
    set_hidden(groups)


# --------------------------------------------------------------------------
# Animations
# --------------------------------------------------------------------------

def setup_anim(scn, anim, nframes, tgt, groups, base_loc, base_rot, preset):
    reset_transforms(groups, base_loc, base_rot)
    set_hidden(groups)
    apply_explode(groups, base_loc, False)
    return fresh_anim_camera(scn, anim, nframes, tgt, groups, base_loc)


def fresh_anim_camera(scn, anim, nframes, tgt, groups, base_loc):
    cam = add_camera("cam_" + anim, (0, 0.05, -0.20), tgt, 50)
    scn.camera = cam
    if anim == "turntable":
        tgt.location = (0.0, 0.002, 0.0115)
        cam.data.lens = 55
        r, h = 0.195, 0.072
        for i in range(1, nframes + 2):
            a = 2.0 * math.pi * (i - 1) / nframes
            loc = (r * math.sin(a), h, -r * math.cos(a))
            cam.location = loc
            cam.rotation_euler = look_quat(loc, tgt.location).to_euler()
            cam.keyframe_insert(data_path="location", frame=i)
            cam.keyframe_insert(data_path="rotation_euler", frame=i)
        act = cam.animation_data.action
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    elif anim == "exploded":
        # same 3/4 stack framing as the exploded still (long lens keeps the
        # layers separated visually across the whole pull-apart cycle)
        tgt.location = (0.0, 0.000, 0.056)
        cam.data.lens = 135
        cam.location = (-0.499, 0.174, 0.300)
        cam.rotation_euler = look_quat(cam.location, tgt.location).to_euler()
        # smooth pull-apart cycle: assembled hold -> exploded hold -> back
        def ease(t):
            t = max(0.0, min(1.0, t))
            return t * t * (3.0 - 2.0 * t)
        for f in range(1, nframes + 2):
            t = ((f - 1) % nframes) / float(nframes)
            if t < 0.12:
                factor = 0.0
            elif t < 0.48:
                factor = ease((t - 0.12) / 0.36)
            elif t < 0.62:
                factor = 1.0
            elif t < 0.94:
                factor = 1.0 - ease((t - 0.62) / 0.32)
            else:
                factor = 0.0
            for g, off in EXPLODE.items():
                for o in groups[g]:
                    base = base_loc[o.name]
                    o.location = (base.x, base.y, base.z + off * factor)
                    o.keyframe_insert(data_path="location", frame=f)
            for objs in groups.values():
                for o in objs:
                    if o.animation_data and o.animation_data.action:
                        for fc in o.animation_data.action.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = "LINEAR"
    return cam


def render_animation(scn, opts, preset, outdir, tgt, groups, base_loc, base_rot):
    anim = opts["anim"]
    if anim not in ANIMS:
        raise SystemExit("Unknown animation: %s (known: %s)" % (anim, ", ".join(ANIMS)))
    n = opts["frames"]
    fs = max(1, opts["frame_start"])
    fe = min(n, opts["frame_end"] if opts["frame_end"] is not None else n)
    if fe < fs:
        raise SystemExit("Empty frame range %d..%d" % (fs, fe))
    setup_anim(scn, anim, n, tgt, groups, base_loc, base_rot, preset)
    scn.frame_start = fs
    scn.frame_end = fe
    scn.frame_step = 1
    scn.render.fps = 15
    if opts["res"]:
        scn.render.resolution_x, scn.render.resolution_y = opts["res"]
    else:
        base = preset["long"]
        scn.render.resolution_x = base
        scn.render.resolution_y = base
    scn.render.filepath = os.path.join(outdir, anim + "_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    print("ANIM_DONE %s frames %d..%d %.1fs -> %s" % (anim, fs, fe, time.time() - t0, outdir))


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    opts = parse_args()
    if opts["list_shots"]:
        print("SHOTS_BEGIN")
        for s in SHOT_ORDER:
            print(s)
        print("SHOTS_END")
        return
    if opts["list_anims"]:
        for a in ANIMS:
            print(a)
        return

    t_start = time.time()
    reset_scene()
    configure_device(bpy.context.scene, opts["device"])
    groups, base_loc, base_rot = build_geometry()
    tgt = build_studio()
    scn = bpy.context.scene

    presets = {
        "draft": {"long": 800, "samples": 48, "noise": 0.04},
        "final": {"long": 1600, "samples": 256, "noise": 0.012},
    }
    p = presets[opts["quality"]]
    scn.cycles.samples = opts["samples"] or p["samples"]
    scn.cycles.use_adaptive_sampling = True
    scn.cycles.adaptive_threshold = p["noise"]
    # This Blender build may lack OpenImageDenoise; fall back to raw sampling.
    if getattr(bpy.app.build_options, "openimagedenoise", False):
        scn.cycles.use_denoising = True
        try:
            scn.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
    else:
        scn.cycles.use_denoising = False
        print("NOTE: Blender build has no OpenImageDenoise; rendering without denoiser")
    scn.cycles.max_bounces = 8
    scn.cycles.diffuse_bounces = 4
    scn.cycles.glossy_bounces = 4
    scn.cycles.transmission_bounces = 6
    scn.cycles.caustics_reflective = False
    scn.cycles.caustics_refractive = False
    scn.cycles.seed = 7
    scn.cycles.use_animated_seed = False
    if opts["threads"]:
        scn.render.threads_mode = "FIXED"
        scn.render.threads = opts["threads"]
    else:
        scn.render.threads_mode = "AUTO"

    outdir = opts["outdir"] or os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "drafts" if opts["quality"] == "draft" else "out")
    outdir = os.path.abspath(outdir)
    os.makedirs(outdir, exist_ok=True)

    if opts["anim"]:
        render_animation(scn, opts, p, outdir, tgt, groups, base_loc, base_rot)
        print("ALL_DONE quality=%s anim=%s outdir=%s %.1fs" % (
            opts["quality"], opts["anim"], outdir, time.time() - t_start))
        return

    shots = opts["shots"] if opts["shots"] is not None else SHOT_ORDER
    for name in shots:
        if name not in SHOTS:
            raise SystemExit("Unknown shot: %s (known: %s)" % (
                name, ", ".join(SHOT_ORDER)))
        render_still(scn, name, SHOTS[name], opts, p, outdir, tgt, groups,
                     base_loc, base_rot)
    print("ALL_DONE quality=%s shots=%d outdir=%s %.1fs" % (
        opts["quality"], len(shots), outdir, time.time() - t_start))


if __name__ == "__main__":
    main()
