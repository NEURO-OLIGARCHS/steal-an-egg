"""Validation gate. Runs inside Blender on the saved <creature>.blend and fails (exit 1) on any ERROR.
Writes exports/<name>/validation.json. Checks: budgets, scale/grounding, skin weights, materials and vertex
colours, mesh hygiene, FX anchors, animation set / bone coverage / loop continuity / ground penetration."""
import bpy, bmesh, os, json, math
from mathutils import Quaternion
import rigs
from materials.library import roblox_material

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESET = json.load(open(os.path.join(ROOT, "presets", "roblox.json")))
BUDGET = PRESET["budget"]
REQUIRED_CLIPS = ("Idle", "Walk", "Run")
GROUND_TOL = 0.03  # fraction of height


class Report:
    def __init__(self):
        self.errors, self.warnings, self.info = [], [], {}

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


def check_budget(rep, arm, meshes, meta):
    tris = 0
    for o in meshes:
        o.data.calc_loop_triangles()
        n = len(o.data.loop_triangles)
        tris += n
        if n > BUDGET["max_part_triangles"]:
            rep.err("part %s has %d tris (limit %d)" % (o.name, n, BUDGET["max_part_triangles"]))
    rep.info.update(triangles=tris, bones=len(arm.data.bones), mesh_objects=len(meshes))
    if tris > BUDGET["max_triangles"]:
        rep.err("triangles %d > %d" % (tris, BUDGET["max_triangles"]))
    if len(arm.data.bones) > BUDGET["max_bones"]:
        rep.err("bones %d > %d" % (len(arm.data.bones), BUDGET["max_bones"]))
    groups = {(o["cp_bone"], "glow" if any(roblox_material(meta["slots"][i]) == "Neon" for i in o["cp_slot_map"]) else "m")
              for o in meshes}
    parts = sum(1 for _ in groups) + sum(
        1 for o in meshes if any(roblox_material(meta["slots"][i]) == "Neon" for i in o["cp_slot_map"])
        and any(roblox_material(meta["slots"][i]) != "Neon" for i in o["cp_slot_map"]))
    rep.info["runtime_parts_estimate"] = parts
    if parts > BUDGET["max_parts"]:
        rep.err("runtime parts %d > %d" % (parts, BUDGET["max_parts"]))


def check_scale(rep, meshes, meta):
    zs = [v.co.z for o in meshes for v in o.data.vertices]
    height = max(zs)
    low = min(zs)
    rep.info["height"] = round(height, 3)
    if abs(low) > GROUND_TOL * height:
        rep.err("feet are not on the ground plane: min z = %.3f" % low)
    if meta["height"] <= 0:
        rep.err("invalid height")
    return height


def check_skin(rep, arm, meshes):
    names = {b.name for b in arm.data.bones}
    for o in meshes:
        mods = [m for m in o.modifiers if m.type == "ARMATURE" and m.object == arm]
        if not mods:
            rep.err("%s has no Armature modifier" % o.name)
        if o.get("cp_bone") not in names:
            rep.err("%s references unknown bone %s" % (o.name, o.get("cp_bone")))
        groups = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            if len(v.groups) > PRESET["budget"]["max_influences"]:
                rep.err("%s vertex %d has %d influences" % (o.name, v.index, len(v.groups)))
                break
            total = sum(g.weight for g in v.groups)
            if abs(total - 1.0) > 1e-3:
                rep.err("%s vertex %d weights sum to %.3f" % (o.name, v.index, total))
                break
            if any(groups[g.group] not in names for g in v.groups):
                rep.err("%s has weights on unknown group" % o.name)
                break


def check_mesh_hygiene(rep, meshes, meta):
    for o in meshes:
        me = o.data
        if "Col" not in me.color_attributes:
            rep.err("%s has no baked vertex colours (Col)" % o.name)
        bm = bmesh.new()
        bm.from_mesh(me)
        degenerate = sum(1 for f in bm.faces if f.calc_area() < 1e-7)
        if os.environ.get("CP_MONSTER") and any(not e.is_manifold for e in bm.edges):
            rep.err(f"{o.name} has an open or non-manifold edge")
        loose = sum(1 for v in bm.verts if not v.link_faces)
        bm.free()
        if degenerate:
            rep.err("%s has %d degenerate faces" % (o.name, degenerate))
        if loose:
            rep.warn("%s has %d loose vertices" % (o.name, loose))
        for i in o["cp_slot_map"]:
            if i >= len(meta["slots"]):
                rep.err("%s uses unknown slot %d" % (o.name, i))
        if not me.materials:
            rep.err("%s has no materials" % o.name)
    unused = [s for s in meta["slots"] if not any(meta["slots"][i] == s for o in meshes for i in o["cp_slot_map"])]
    if unused:
        rep.warn("palette slots never used: %s" % ", ".join(unused))


def check_fx(rep, arm, meta):
    names = {b.name for b in arm.data.bones}
    fx = {f["name"]: f for f in meta["fx"]}
    for f in meta["fx"]:
        if f["bone"] not in names:
            rep.err("FX anchor %s uses unknown bone %s" % (f["name"], f["bone"]))
    for required in ("Crown", "Mouth", "FootL", "FootR", "Impact"):
        if required not in fx:
            rep.warn("FX anchor %s missing (runtime effects fall back to defaults)" % required)
    for k in ("design_speed_run", "design_speed_walk", "stride_run", "stride_walk"):
        if k not in meta["motion"]:
            rep.err("motion hint %s missing" % k)


def quat_angle(a, b):
    return 2.0 * math.acos(min(1.0, abs(a.dot(b))))


def fcurves(act):
    """All fcurves of an action (Blender 5 slotted actions or legacy)."""
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out.extend(bag.fcurves)
    return out


def action_keys(act, bone):
    """frame -> quaternion for one bone."""
    curves = {}
    for fc in fcurves(act):
        if fc.data_path == 'pose.bones["%s"].rotation_quaternion' % bone:
            curves[fc.array_index] = fc
    if len(curves) < 4:
        return {}
    frames = sorted({int(round(p.co.x)) for p in curves[0].keyframe_points})
    return {f: Quaternion([curves[i].evaluate(f) for i in range(4)]) for f in frames}


def check_clips(rep, arm, meshes, meta, height):
    fam = rigs.family(meta["family"])
    bones = {b.name for b in arm.data.bones}
    present = {a.name: a for a in bpy.data.actions if "cp_clip" in a}
    for name in REQUIRED_CLIPS:
        if name not in present:
            rep.err("required clip %s missing" % name)
    scene = bpy.context.scene
    arm.animation_data_create()
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    dg = bpy.context.evaluated_depsgraph_get
    clip_report = {}
    for name, act in present.items():
        info = json.loads(act["cp_clip"])
        keyed = {fc.data_path.split('"')[1] for fc in fcurves(act) if fc.data_path.startswith("pose.bones[")}
        if not keyed <= bones:
            rep.err("clip %s keys unknown bones %s" % (name, sorted(keyed - bones)))
        if info["fps"] != PRESET["export"]["fps"]:
            rep.err("clip %s fps %s != %s" % (name, info["fps"], PRESET["export"]["fps"]))
        for ev in info["events"]:
            if not 0 <= ev["t"] <= info["duration"] + 1e-6:
                rep.err("clip %s event %s outside the clip" % (name, ev["name"]))
        # loop continuity: the wrap step may not be a jump compared with the other steps
        worst_ratio = 0.0
        if info["loop"]:
            for b in keyed:
                keys = action_keys(act, b)
                fr = sorted(keys)
                if len(fr) < 3:
                    continue
                steps = [quat_angle(keys[fr[i]], keys[fr[i + 1]]) for i in range(len(fr) - 1)]
                wrap = quat_angle(keys[fr[-1]], keys[fr[0]])
                limit = max(steps) * 1.6 + math.radians(2.0)
                if wrap > limit:
                    worst_ratio = max(worst_ratio, wrap / limit)
                    rep.err("clip %s bone %s does not loop (wrap %.1f deg vs max step %.1f deg)" % (
                        name, b, math.degrees(wrap), math.degrees(max(steps))))
        # ground penetration / floating across the clip
        arm.animation_data.action = act
        lo, hi = 1e9, -1e9
        full = os.environ.get("CP_MONSTER")
        frames = range(info["frames"]+1) if full else [int(info["frames"]*i/10) for i in range(10)]
        previous = {}
        for i in frames:
            scene.frame_set(1+i)
            if full:
                for bone in arm.pose.bones:
                    mat = bone.matrix
                    if not abs(mat.to_3x3().determinant()-1) < .001:
                        rep.err(f"{name} frame {i} invalid transform on {bone.name}")
                        return
                    rot = mat.to_quaternion()
                    last = previous.get(bone.name)
                    if last and abs(rot.dot(last)) < .7071:
                        rep.err(f"{name} frame {i} rotation jump on {bone.name}")
                        return
                    previous[bone.name] = rot
            if full:
                from mathutils.bvhtree import BVHTree
                by_bone = {o["cp_bone"]: o for o in meshes}
                trees = {}
                def tree(key):
                    if key not in trees:
                        obj = by_bone[key]
                        bone = arm.pose.bones[key]
                        matrix = bone.matrix @ bone.bone.matrix_local.inverted()
                        trees[key] = BVHTree.FromPolygons(
                            [matrix @ v.co for v in obj.data.vertices],
                            [tuple(f.vertices) for f in obj.data.polygons])
                    return trees[key]
                for left,right in meta.get("clearance", []):
                    if tree(left).overlap(tree(right)):
                        rep.err(f"{name} frame {i} collision {left}/{right}")
                        return
            dgr = dg()
            ground = 1e9
            for o in meshes:
                ev = o.evaluated_get(dgr)
                m = ev.to_mesh()
                mw = o.matrix_world
                for v in m.vertices:
                    z = (mw @ v.co).z
                    lo = min(lo, z)
                    ground = min(ground, z)
                ev.to_mesh_clear()
            if full and name in ("Walk","Idle") and ground > .035*height:
                rep.err(f"{name} frame {i} lost ground contact")
                return
        clip_report[name] = {"min_z": round(lo, 3), "frames": info["frames"], "loop": info["loop"]}
        if lo < -0.04 * height and (full or name in ("Idle", "Walk", "Run")):
            rep.err("clip %s sinks %.2f below ground" % (name, lo))
    arm.animation_data.action = None
    scene.frame_set(1)
    rep.info["clips"] = clip_report
    del fam


def run():
    rep = Report()
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    meta = json.loads(arm["cp_meta"])
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm]
    rep.info["creature"] = meta["name"]
    rep.info["family"] = meta["family"]
    check_budget(rep, arm, meshes, meta)
    height = check_scale(rep, meshes, meta)
    check_skin(rep, arm, meshes)
    check_mesh_hygiene(rep, meshes, meta)
    check_fx(rep, arm, meta)
    check_clips(rep, arm, meshes, meta, height)
    out = os.path.join(ROOT, "exports", meta["name"].lower())
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "validation.json"), "w") as fh:
        json.dump({"errors": rep.errors, "warnings": rep.warnings, "info": rep.info}, fh, indent=1)
    for w in rep.warnings:
        print("WARN ", w)
    for e in rep.errors:
        print("ERROR", e)
    print("VALIDATE %s: %d errors, %d warnings, info=%s" % (
        "FAILED" if rep.errors else "OK", len(rep.errors), len(rep.warnings), json.dumps(rep.info)[:600]))
    if rep.errors:
        raise SystemExit(1)
