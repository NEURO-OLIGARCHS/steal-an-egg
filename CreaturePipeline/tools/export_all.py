"""Exports everything a game build needs from the saved .blend:
  <out>/<Name>.fbx                         rigged mesh + all actions, for Studio import (needs an upload to use)
  <out>/luau/<Name>.luau                   rig description: parts, joints, FX anchors, clip list
  <out>/luau/<Name>/Clips.luau             sampled Motor6D transforms (Roblox space)
  <out>/luau/<Name>/Mesh<k>.luau           baked geometry for runtime EditableMesh baking (no upload needed)
Coordinates: Roblox X = Blender X, Y = Blender Z, Z = -Blender Y (a proper rotation). Positions are relative to
the rest bounding-box centre, so the model pivot sits mid-body and the feet are at -height/2."""
import bpy, os, json, math
from mathutils import Matrix, Vector
from materials.library import linear_to_srgb, roblox_material

B = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
BI = B.inverted()
PRESET = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "presets", "roblox.json")))["export"]


def rb(v):
    return B @ Vector(v)


def lua(v):
    """Python value -> Lua literal (dict, list, str, number, bool, None)."""
    if isinstance(v, dict):
        return "{" + ",".join("%s=%s" % (k, lua(x)) for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "{" + ",".join(lua(x) for x in v) + "}"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        return '"%s"' % v
    if v is None:
        return "nil"
    return fmt(v, 3)


def fmt(x, d=3):
    s = ("%." + str(d) + "f") % x
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return "0" if s in ("-0", "") else s


def collect(arm):
    meta = json.loads(arm["cp_meta"])
    slots = meta["slots"]
    bits = PRESET["color_bits"]
    levels = (1 << bits) - 1
    groups = {}
    allp = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.parent != arm:
            continue
        me = o.data
        me.calc_loop_triangles()
        normals = me.corner_normals
        col = me.color_attributes["Col"]
        smap = o["cp_slot_map"]
        for tri in me.loop_triangles:
            slot = slots[smap[me.polygons[tri.polygon_index].material_index]]
            cls = "glow" if roblox_material(slot) == "Neon" else "matte"
            g = groups.setdefault((o["cp_bone"], cls), {"bone": o["cp_bone"], "cls": cls, "pos": {}, "pl": [],
                                                        "nor": {}, "nl": [], "col": {}, "cl": [], "tris": []})
            for vi, li in zip(tri.vertices, tri.loops):
                p = rb(me.vertices[vi].co)
                allp.append(p)
                pk = tuple(round(c, PRESET["position_decimals"]) for c in p)
                n = rb(Vector(normals[li].vector).normalized())
                nk = tuple(round(c, PRESET["normal_decimals"]) for c in n)
                c = col.data[li].color
                ck = "".join("%02x" % round(round(linear_to_srgb(c[i]) * levels) / levels * 255) for i in range(3))
                if pk not in g["pos"]:
                    g["pos"][pk] = len(g["pl"]) + 1
                    g["pl"].append(pk)
                if nk not in g["nor"]:
                    g["nor"][nk] = len(g["nl"]) + 1
                    g["nl"].append(nk)
                if ck not in g["col"]:
                    g["col"][ck] = len(g["cl"]) + 1
                    g["cl"].append(ck)
                g["tris"].append((g["pos"][pk], g["nor"][nk], g["col"][ck]))
    low = Vector((min(p.x for p in allp), min(p.y for p in allp), min(p.z for p in allp)))
    high = Vector((max(p.x for p in allp), max(p.y for p in allp), max(p.z for p in allp)))
    return meta, groups, (low + high) / 2, high - low


def group_modules(name, groups, center, rel, flat=False):
    """Serialise groups (largest first) into modules no bigger than module_chars."""
    limit = PRESET["module_chars"]
    modules, cur, size = [], [], 0
    parts_meta = []
    for key in sorted(groups, key=lambda k: -len(groups[k]["tris"])):
        g = groups[key]
        pts = [Vector(p) - center for p in g["pl"]]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        pid = g["bone"] + ("_Glow" if g["cls"] == "glow" else "")
        mat = "Neon" if g["cls"] == "glow" else "SmoothPlastic"
        triangles = g["tris"]
        if flat:
            compact = ((a[0], b[0], c[0], a[1], a[2]) for a, b, c in zip(triangles[::3], triangles[1::3], triangles[2::3]))
            indices = ",".join("%d,%d,%d,%d,%d" % t for t in compact)
        else:
            indices = ",".join("%d,%d,%d" % t for t in triangles)
        text = ['    {id="%s",bone="%s",material="%s",center={%s},' % (pid, g["bone"], mat, ",".join(fmt(x) for x in c)),
                "     v={%s}," % ",".join(fmt(x) for p in pts for x in (p - c)),
                "     n={%s}," % ",".join(fmt(x, 2) for n in g["nl"] for x in n),
                '     c={%s},' % ",".join('"%s"' % x for x in g["cl"]),
                "     %st={%s}}," % ("flat=true," if flat else "", indices)]
        text = "\n".join(text)
        if cur and size + len(text) > limit:
            modules.append(cur)
            cur, size = [], 0
        cur.append(text)
        size += len(text)
        parts_meta.append({"id": pid, "bone": g["bone"], "material": mat, "center": c, "module": len(modules) + 1,
                           "tris": len(g["tris"]) // 3})
    modules.append(cur)
    return modules, parts_meta


def sample_clips(arm, meta):
    scene = bpy.context.scene
    anim = arm.animation_data_create()
    bones = {n: arm.pose.bones[n] for n in [b[0] for b in meta["bones"]]}
    parent = {b[0]: b[1] for b in meta["bones"]}
    h = {n: Vector(p) for n, p in meta["pivots"].items()}
    rest = {n: bones[n].bone.matrix_local.copy() for n in bones}
    out = {}
    worst_motion = 0.0
    for info in meta["clips"]:
        act = bpy.data.actions[info["name"]]
        anim.action = act
        try:
            anim.action_slot = act.slots[0]
        except Exception:
            pass
        frames = info["frames"]
        step = info["step"]
        ks = list(range(0, frames, step)) if info["loop"] else list(range(0, frames + 1, step))
        if not info["loop"] and ks[-1] != frames:
            ks.append(frames)
        tracks = {n: {"r": [], "p": []} for n in bones}
        prev = {}
        for k in ks:
            scene.frame_set(k + 1)
            A = {n: bones[n].matrix @ rest[n].inverted() for n in bones}
            for n in bones:
                Ap = A[parent[n]] if parent[n] else Matrix.Identity(4)
                T = Matrix.Translation(-h[n]) @ Ap.inverted() @ A[n] @ Matrix.Translation(h[n])
                TR = B @ T @ BI
                loc, q, _ = TR.decompose()
                if n in prev and q.dot(prev[n]) < 0:
                    q.negate()
                prev[n] = q.copy()
                tracks[n]["r"].append((q.x, q.y, q.z, q.w))
                tracks[n]["p"].append((loc.x, loc.y, loc.z))
        keep = {}
        for n, t in tracks.items():
            ang = max(2 * math.degrees(math.acos(min(1.0, abs(q[3])))) for q in t["r"])
            mv = max(max(abs(c) for c in p) for p in t["p"])
            worst_motion = max(worst_motion, mv)
            keep[n] = {"r": t["r"] if ang > 0.05 else None, "p": t["p"] if mv > 0.004 else None}
        out[info["name"]] = {"info": info, "keys": len(ks), "tracks": keep}
    anim.action = None
    return out


def clips_lua(clips):
    lines = ["-- Generated by CreaturePipeline/tools/export_all.py. Do not edit by hand.",
             "-- Motor6D Transform samples per bone (Roblox space): r = quaternion x,y,z,w per key, p = position per key.",
             "return {"]
    for name, c in clips.items():
        i = c["info"]
        ev = ",".join('{t=%s,name="%s"}' % (fmt(e["t"]), e["name"]) for e in i["events"])
        lines.append('    %s={fps=%s,step=%d,frames=%d,keys=%d,loop=%s,length=%s,speed=%s,events={%s},tracks={' % (
            name, fmt(i["fps"] / i["step"], 3), 1, i["frames"], c["keys"], "true" if i["loop"] else "false",
            fmt(i["duration"], 3), fmt(i["design_speed"] or 0, 2), ev))
        for bone, t in c["tracks"].items():
            if t["r"] is None and t["p"] is None:
                continue
            parts = []
            if t["r"] is not None:
                parts.append("r={%s}" % ",".join(fmt(x, 4) for q in t["r"] for x in q))
            if t["p"] is not None:
                parts.append("p={%s}" % ",".join(fmt(x, 3) for p in t["p"] for x in p))
            lines.append("        %s={%s}," % (bone, ",".join(parts)))
        lines.append("    }},")
    lines.append("}")
    return "\n".join(lines) + "\n"


def run(out):
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    name = json.loads(arm["cp_meta"])["name"]
    os.makedirs(os.path.join(out, "luau", name), exist_ok=True)
    meta, groups, center, size = collect(arm)
    modules, parts = group_modules(name, groups, center, True)
    joints = []
    for n, p in meta["bones"]:
        joints.append('        {name="%s",parent=%s,pivot={%s}},' % (
            n, '"%s"' % p if p else "nil", ",".join(fmt(x) for x in (rb(meta["pivots"][n]) - center))))
    fxs = []
    for f in meta["fx"]:
        fxs.append('        {name="%s",bone="%s",pos={%s},dir={%s}},' % (
            f["name"], f["bone"], ",".join(fmt(x) for x in (rb(f["pos"]) - center)),
            ",".join(fmt(x, 3) for x in rb(f["dir"]).normalized())))
    part_lines = ['        {id="%s",bone="%s",material="%s",module=%d,center={%s}},' % (
        p["id"], p["bone"], p["material"], p["module"], ",".join(fmt(x) for x in p["center"])) for p in parts]
    palette = ",".join('%s="%s"' % (k, v) for k, v in meta["palette"].items())
    header = ["-- Generated by CreaturePipeline/tools/export_all.py from %s.blend. Do not edit by hand." % name,
              "-- Roblox space, origin at the rest bounding-box centre, the creature faces +Z.",
              "return {",
              '    name="%s", family="%s", height=%s, size={%s}, modules=%d,' % (
                  name, meta["family"], fmt(size.y), ",".join(fmt(x) for x in size), len(modules)),
              "    motion={%s}," % ",".join("%s=%s" % (k, fmt(v, 3)) for k, v in meta["motion"].items()),
              "    palette={%s}," % palette,
              "    parts={", *part_lines, "    },",
              "    joints={", *joints, "    },",
              "    fx={", *fxs, "    },",
              *(["    style=%s," % lua(meta["style"])] if meta.get("style") else []),
              "}"]
    base = os.path.join(out, "luau")
    open(os.path.join(base, name + ".luau"), "w", encoding="utf-8", newline="\n").write("\n".join(header) + "\n")
    for i, mod in enumerate(modules, 1):
        text = "-- Generated by CreaturePipeline/tools/export_all.py. Do not edit by hand.\n" \
               "-- Geometry per part: v positions, n normals, c colours, t = (vertex, normal, colour) index triples.\n" \
               "return {\n" + "\n".join(mod) + "\n}\n"
        open(os.path.join(base, name, "Mesh%d.luau" % i), "w", encoding="utf-8", newline="\n").write(text)
    clips = sample_clips(arm, meta)
    text = clips_lua(clips)
    open(os.path.join(base, name, "Clips.luau"), "w", encoding="utf-8", newline="\n").write(text)
    sizes = {f: os.path.getsize(os.path.join(root, f)) for root, _, fs in os.walk(base) for f in fs}
    # FBX for Studio import
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.parent == arm:
            o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.data.objects:
        if o.name.startswith("PV_"):
            o.select_set(False)
    fbx = os.path.join(out, name + ".fbx")
    kwargs = dict(filepath=fbx, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False,
                  bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
                  bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0,
                  use_armature_deform_only=False, mesh_smooth_type="FACE", apply_unit_scale=True,
                  global_scale=1.0, colors_type="SRGB")
    try:
        bpy.ops.export_scene.fbx(**kwargs)
        fbx_size = os.path.getsize(fbx)
    except Exception as e:
        if os.environ.get("CP_MONSTER"):
            raise
        fbx_size = "FAILED: %s" % e
    print("EXPORT OK", json.dumps({"bytes": sizes, "fbx": fbx_size, "groups": len(groups),
                                   "tris": sum(len(g["tris"]) // 3 for g in groups.values())}))
