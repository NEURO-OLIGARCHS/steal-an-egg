"""Build the Blender scene for a creature spec: meshes, armature, skin weights, materials, baked colours."""
import bpy, bmesh, math, json
from mathutils import Vector, Matrix
import rigs
from generators.blocks import Builder, P, mirror_bone
from generators.detail import bake_colors
from materials.library import make_blender_materials, roblox_material

SMOOTH_ANGLE = 32


def clear_scene():
    bpy.ops.object.select_all(action="DESELECT")
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions, bpy.data.materials, bpy.data.cameras,
                 bpy.data.lights):
        for d in list(coll):
            coll.remove(d)


def full_pivots(spec, fam):
    out = {}
    for name, _ in fam["bones"]:
        if name in spec.PIVOTS:
            x, f, z = spec.PIVOTS[name]
        else:
            twin = name[:-2] + "_L"
            x, f, z = spec.PIVOTS[twin]
            x = -x
        out[name] = P(x, f, z)
    return out


def make_armature(name, fam, pivots, collection):
    arm = bpy.data.armatures.new(name + "_Rig")
    obj = bpy.data.objects.new(name + "_Rig", arm)
    collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    children = {}
    for n, p in fam["bones"]:
        children.setdefault(p, []).append(n)
    for n, p in fam["bones"]:
        eb = arm.edit_bones.new(n)
        eb.head = pivots[n]
        kids = children.get(n)
        tail = pivots[kids[0]] if kids else pivots[n] + Vector((0, 0, 0.5))
        if (tail - eb.head).length < 0.15:
            tail = eb.head + Vector((0, 0, 0.5))
        eb.tail = tail
        eb.roll = 0
    for n, p in fam["bones"]:
        if p:
            arm.edit_bones[n].parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.display_type = "STICK"
    return obj


def make_meshes(spec, fam, builder, arm_obj, collection, slots):
    objs = []
    for bone, bm in builder.bm.items():
        for e in bm.edges:
            e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(SMOOTH_ANGLE))
        for f in bm.faces:
            f.smooth = True
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        used = sorted({f.material_index for f in bm.faces})
        remap = {u: i for i, u in enumerate(used)}
        for f in bm.faces:
            f.material_index = remap[f.material_index]
        me = bpy.data.meshes.new("%s_%s" % (spec.NAME, bone))
        bm.to_mesh(me)
        bm.free()
        for u in used:
            me.materials.append(bpy.data.materials["CP_" + slots[u]])
        o = bpy.data.objects.new("%s_%s" % (spec.NAME, bone), me)
        o["cp_slot_map"] = used
        o["cp_bone"] = bone
        collection.objects.link(o)
        o.parent = arm_obj
        mod = o.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_obj
        vg = o.vertex_groups.new(name=bone)
        vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
        objs.append(o)
    return objs


def assemble(spec):
    clear_scene()
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.unit_settings.system = "NONE"
    coll = bpy.data.collections.new(spec.NAME)
    scene.collection.children.link(coll)
    fam = rigs.family(spec.FAMILY)
    slots = list(spec.PALETTE)
    make_blender_materials(spec.PALETTE)
    builder = Builder(slots)
    spec.build(builder)
    pivots = full_pivots(spec, fam)
    arm_obj = make_armature(spec.NAME, fam, pivots, coll)
    objs = make_meshes(spec, fam, builder, arm_obj, coll, slots)
    zs = [v.co.z for o in objs for v in o.data.vertices]
    height = max(zs)
    bake_colors(objs, slots, spec.PALETTE, height)
    fx = []
    for item in spec.FX:
        x, f, z = item["pos"]
        dx, df, dz = item["dir"]
        fx.append({"name": item["name"], "bone": item["bone"], "pos": list(P(x, f, z)), "dir": list(P(dx, df, dz))})
        empty = bpy.data.objects.new("FX_" + item["name"], None)
        empty.empty_display_type = "PLAIN_AXES"
        empty.empty_display_size = 0.25
        empty.location = P(x, f, z)
        coll.objects.link(empty)
        empty.parent = arm_obj
    meta = {
        "name": spec.NAME, "family": spec.FAMILY, "slots": slots,
        "palette": spec.PALETTE, "classes": {s: roblox_material(s) for s in slots},
        "pivots": {n: list(p) for n, p in pivots.items()}, "fx": fx, "motion": spec.MOTION,
        "bones": [list(b) for b in fam["bones"]], "height": height, "style": getattr(spec, "STYLE", None),
    }
    arm_obj["cp_meta"] = json.dumps(meta)
    return arm_obj, objs, meta
