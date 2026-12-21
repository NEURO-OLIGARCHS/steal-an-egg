"""Runs inside Blender (headless). Usage:
    blender -b --factory-startup --python tools/entry.py -- <creature> <step[,step...]> [out_root]
Steps: build, validate, export, render, all. build writes creatures/<name>/<name>.blend; the other steps open it."""
import sys, os, json, importlib, traceback
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
NAME = argv[0].lower()
STEPS = argv[1].split(",") if len(argv) > 1 else ["all"]
if "all" in STEPS:
    STEPS = ["build", "validate", "export", "render"]
CRE_DIR = os.path.join(ROOT, "creatures")
BLEND = os.path.join(CRE_DIR, NAME + ".blend")
OUT = os.path.join(ROOT, "exports", NAME)
spec = importlib.import_module("creatures." + NAME)


def step_build():
    import assemble, animations.library as lib
    from animations import theropod
    if os.environ.get("CP_MONSTER"):
        bpy.context.preferences.filepaths.save_version = 0
        if spec.NAME.lower() != NAME:
            raise ValueError("Creature ID and NAME must match")
    arm, objs, meta = assemble.assemble(spec)
    if os.environ.get("CP_MONSTER"):
        meta["clearance"] = getattr(spec, "CLEARANCE", [])
    rest = lib.Rest(meta)
    anim_mod = importlib.import_module("animations." + meta["family"])
    clips = []
    for factory in getattr(spec, "CLIPS", anim_mod.CLIPS):
        c = factory(rest)
        info = lib.bake_clip(arm, rest, c["name"], c["duration"], c["key_step"], c["fn"], c["loop"], c["events"])
        info["design_speed"] = c.get("design_speed")
        clips.append(info)
    meta["clips"] = clips
    arm["cp_meta"] = json.dumps(meta)
    arm.animation_data.action = None
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    tris = sum(len(o.data.loop_triangles) or (o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for o in objs)
    print("BUILD OK", NAME, "parts", len(objs), "tris", tris, "clips", [c["name"] for c in clips])


def open_blend():
    bpy.ops.wm.open_mainfile(filepath=BLEND)


for step in STEPS:
    try:
        if step == "build":
            step_build()
        else:
            if bpy.data.filepath != BLEND:
                open_blend()
            mod = importlib.import_module({"validate": "validate", "export": "export_all", "render": "render"}[step])
            if step == "validate":
                mod.run()
            elif step == "export":
                mod.run(OUT)
            else:
                cp = os.environ.get("CP_CLIPS", "")
                mod.run(os.environ.get("CP_PREVIEW_DIR") or os.path.join(OUT, "preview"), clips="auto" if cp == "auto" else (json.loads(cp or "{}") or None))
    except Exception:
        traceback.print_exc()
        sys.exit(1)
