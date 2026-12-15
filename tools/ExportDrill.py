"""Export a drill authored in Blender to src/Content/Tools/<Key>.luau.

Read-only: the scene, selection and current frame are never modified. Run inside Blender (for example
through the Blender MCP execute_blender_code) after choosing the drill:

    DRILL = "Bumble"   # or "Surge"
    exec(open(r"...\\tools\\ExportDrill.py", encoding="utf-8").read())

Coordinate mapping, Blender -> Roblox drill space (forward is -Z, up is +Y, spin axis is Z):
    X = blender.y, Y = blender.z - AXIS_Z, Z = blender.x + SHIFT_X
A proper rotation, so winding and handedness are preserved.

Each preset names the collection, the root and spin empties, the particle emitter objects and an optional
light. Emitter and light positions are read relative to the root.
"""
import bpy, os, math
from mathutils import Matrix, Vector

PRESETS = {
    "Bumble": dict(collection="DrillModel", root="DrillRoot", spin="BitSpin",
                   emitters=["SparkEmitterBit", "SparkEmitterTip", "SparkEmitterTip2"], light=None),
    "Surge": dict(collection="SurgeModel", root="SurgeRoot", spin="SurgeSpin",
                  emitters=["SurgeEmitterCore", "SurgeEmitterBody", "SurgeEmitterTip", "SurgeEmitterTip2"],
                  light="SurgeCoreLight"),
}
KEY = globals().get("DRILL", "Bumble")
P = PRESETS[KEY]
OUT = r"C:\Users\qwerty\Desktop\steal-an-egg\src\Content\Tools\%s.luau" % KEY
AXIS_Z = 1.45      # height of the drill axis above the floor in the .blend
SHIFT_X = 0.5      # moves the rear handle onto the in-game grip point
VOLUME_SCALE = 0.8 # emission boxes are slightly smaller than the Blender emitter objects

def srgb(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
def hexcolor(rgb):
    return "".join("%02x" % round(srgb(v) * 255) for v in rgb[:3])
def num(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

# Roblox material per Blender material, and which colour to read (base or emission).
SPEC = {
    "Gold": ("SmoothPlastic", "base"), "Navy": ("Metal", "base"), "BlackStripe": ("SmoothPlastic", "base"),
    "Cream": ("SmoothPlastic", "base"), "CyanGlow": ("Neon", "emit"), "ToothGlow": ("Neon", "emit"),
    "DeepBlue": ("SmoothPlastic", "base"), "Steel": ("Metal", "base"),
    "BlueGlow": ("Neon", "emit"), "CoreGlow": ("Neon", "emit"),
}
ORDER = {"Gold": 1, "Navy": 2, "DeepBlue": 3, "Steel": 4, "BlackStripe": 5, "Cream": 6,
         "CyanGlow": 7, "BlueGlow": 8, "CoreGlow": 9, "ToothGlow": 10}
# Metal reflects the sky and dulls the gold in game, so Gold is plastic in Bumble's own Balance colour.
COLOR_OVERRIDE = {"Gold": "ffb420"}
def material_color(m, mode):
    if m.name in COLOR_OVERRIDE:
        return COLOR_OVERRIDE[m.name]
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            key = "Base Color" if mode == "base" else "Emission Color"
            return hexcolor(n.inputs[key].default_value)
    raise RuntimeError("No Principled BSDF in " + m.name)

root, spin = bpy.data.objects[P["root"]], bpy.data.objects[P["spin"]]
# Rest pose: animation only moves the root slightly and spins the bit, so use the unanimated parts.
spin_rest = spin.matrix_parent_inverse @ Matrix.Translation(spin.matrix_basis.to_translation())
root_inv = root.matrix_world.inverted()

def rest_matrix(o):
    local = o.matrix_parent_inverse @ o.matrix_basis
    if o.parent == spin:
        return spin_rest @ local
    if o.parent == root:
        return local
    raise RuntimeError("Unexpected parent for " + o.name)

def to_game(v):
    return (v.y, v.z - AXIS_Z, v.x + SHIFT_X)

groups = {}          # (section, material) -> data
stats = {"objects": 0, "triangles": 0, "max_rest_error": 0.0, "normals": None}
for o in sorted(bpy.data.collections[P["collection"]].objects, key=lambda o: o.name):
    if o.type != "MESH" or o.parent not in (root, spin) or any(m.type == "PARTICLE_SYSTEM" for m in o.modifiers):
        continue
    section = "rotor" if o.parent == spin else "static"
    M = rest_matrix(o)
    # Sanity check against the live pose for parts that are not spun.
    if section == "static":
        err = (root.matrix_world @ M).translation - o.matrix_world.translation
        stats["max_rest_error"] = max(stats["max_rest_error"], err.length)
    N = M.to_3x3().inverted_safe().transposed()
    me = o.data
    me.calc_loop_triangles()
    try:
        normals = [Vector(n.vector) for n in me.corner_normals]
        stats["normals"] = "corner_normals"
    except Exception:
        normals = None
        stats["normals"] = "polygon_normals"
    for tri in me.loop_triangles:
        mat = o.material_slots[tri.material_index].material
        if mat.name not in SPEC:
            raise RuntimeError("Unmapped material " + mat.name + " on " + o.name)
        g = groups.setdefault((section, mat.name), {"pos": {}, "nor": {}, "tris": [], "pl": [], "nl": []})
        for vi, li in zip(tri.vertices, tri.loops):
            p = to_game(M @ me.vertices[vi].co)
            n = normals[li] if normals else Vector(tri.normal)
            n = to_game((N @ n).normalized())
            pk = tuple(round(c, 4) for c in p)
            nk = tuple(round(c, 3) for c in n)
            if pk not in g["pos"]:
                g["pos"][pk] = len(g["pos"]) + 1; g["pl"].append(p)
            if nk not in g["nor"]:
                g["nor"][nk] = len(g["nor"]) + 1; g["nl"].append(n)
            g["tris"].append((g["pos"][pk], g["nor"][nk]))
        stats["triangles"] += 1
    stats["objects"] += 1

lines = ["-- Generated by tools/ExportDrill.py from the Blender drill. Do not edit by hand.",
         "-- Drill space: forward is -Z, up is +Y, spin axis is Z. Triangles are position/normal index pairs.",
         "return {"]
bbox = [[1e9, -1e9] for _ in range(3)]
for section in ("static", "rotor"):
    lines.append("    %s={" % section)
    for (sec, name), g in sorted(groups.items(), key=lambda kv: ORDER[kv[0][1]]):
        if sec != section:
            continue
        mat, mode = SPEC[name]
        for p in g["pl"]:
            for i in range(3):
                bbox[i][0] = min(bbox[i][0], p[i]); bbox[i][1] = max(bbox[i][1], p[i])
        flat = lambda lst: ",".join(num(c) for v in lst for c in v)
        tri = ",".join("%d,%d" % t for t in g["tris"])
        lines.append('        {name="%s",color="%s",material="%s",' % (name, material_color(bpy.data.materials[name], mode), mat))
        lines.append("         v={%s}," % flat(g["pl"]))
        lines.append("         n={%s}," % flat(g["nl"]))
        lines.append("         t={%s}}," % tri)
    lines.append("    },")

# Particle emitters. Blender settings are read as-is (24 fps timeline, units per second) and written in seconds
# and drill space. Content/ToolMesh turns them into ParticleEmitters and Motion switches them with the drill.
# The "idle" custom property on an emitter object is the share of its rate that keeps running while not drilling.
def emission_color(obj_name):
    mat = bpy.data.objects[obj_name].material_slots[0].material
    mode = "base" if mat.name == "RockChip" else "emit"
    return material_color(mat, mode)
def point(o):
    return to_game(root_inv @ o.matrix_world.translation)
fps = bpy.context.scene.render.fps
rows = []
for name in P["emitters"]:
    o = bpy.data.objects[name]
    st = o.particle_systems[0].settings
    life = (st.frame_end - st.frame_start + 1) / fps
    lifetime = st.lifetime / fps
    n, r = st.normal_factor, st.factor_random
    at_volume = any(k in name for k in ("Bit", "Core", "Body"))
    d = o.dimensions
    box = (d.y * VOLUME_SCALE, d.z * VOLUME_SCALE, d.x * VOLUME_SCALE) if at_volume else (0.3, 0.3, 0.3)
    glow = 0 if st.instance_object.name == "ChipCube" else 1
    rows.append('        {name="%s",at="%s",pos={%s},box={%s},rate=%s,life={%s,%s},speed={%s,%s},accel={0,%s,0},size=%s,color="%s",glow=%s,idle=%s},' % (
        name, "volume" if at_volume else "tip", ",".join(num(c) for c in point(o)), ",".join(num(c) for c in box),
        num(st.count / life), num(lifetime * (1 - st.lifetime_random)), num(lifetime),
        num(max(.15 * n, n - r)), num(n + r), num(-9.8 * st.effector_weights.gravity), num(st.particle_size),
        emission_color(st.instance_object.name), glow, num(o.get("idle", 0.0))))
lines.append("    fx={")
if P["light"]:
    lo = bpy.data.objects[P["light"]]
    lines.append('        light={pos={%s},color="%s",range=%s,brightness=%s},' % (
        ",".join(num(c) for c in point(lo)), hexcolor(lo.data.color), num(lo.get("range", 10)), num(lo.get("brightness", 1.5))))
lines.append("        emitters={")
lines += rows
lines.append("        },")
lines.append("    },")
lines.append("}")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
result = {"written": OUT, "bytes": os.path.getsize(OUT), "stats": stats,
          "bbox": {k: [round(a, 3), round(b, 3)] for k, (a, b) in zip("XYZ", bbox)},
          "groups": {"%s/%s" % k: {"verts": len(g["pl"]), "normals": len(g["nl"]), "tris": len(g["tris"]) // 3}
                     for k, g in groups.items()}}
