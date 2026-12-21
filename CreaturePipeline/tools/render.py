"""Preview renders (EEVEE) from the saved .blend: turntable-style views and clip contact frames."""
import bpy, math, os, json
from mathutils import Vector


def setup_stage(height):
    scene = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name.startswith("PV_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    world = bpy.data.worlds.get("PV_World") or bpy.data.worlds.new("PV_World")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.36, 0.55, 0.72, 1)
    bg.inputs["Strength"].default_value = 0.9
    scene.world = world
    sun = bpy.data.objects.new("PV_Sun", bpy.data.lights.new("PV_Sun", "SUN"))
    sun.data.energy = 3.6
    sun.data.angle = math.radians(18)
    sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-35))
    scene.collection.objects.link(sun)
    fill = bpy.data.objects.new("PV_Fill", bpy.data.lights.new("PV_Fill", "SUN"))
    fill.data.energy = 1.0
    fill.rotation_euler = (math.radians(70), 0, math.radians(150))
    scene.collection.objects.link(fill)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=11, fill_type="NGON")
    ground = bpy.context.active_object
    ground.name = "PV_Ground"
    m = bpy.data.materials.new("PV_GroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.2, 0.42, 0.14, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    ground.data.materials.append(m)
    ground.location.z = -0.02
    cam = bpy.data.objects.new("PV_Cam", bpy.data.cameras.new("PV_Cam"))
    cam.data.lens = 42
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def aim(cam, pos, target):
    cam.location = pos
    d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def render(cam, path, res):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = path
    scene.view_settings.view_transform = "Standard"
    bpy.ops.render.render(write_still=True)


def run(out_dir, res=(900, 900), clips=None):
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    meta = json.loads(arm["cp_meta"])
    os.makedirs(out_dir, exist_ok=True)
    h = meta["height"]
    cam = setup_stage(h)
    anim = arm.animation_data_create()
    rest_action = None
    anim.action = None
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.scene.frame_set(1)
    target = (0, 0, h * 0.42)
    kscale = h / 14.4  # camera rig was tuned on a 14.4 stud creature; scale it for any height
    sc = lambda v: tuple(c * kscale for c in v)
    if os.environ.get("CP_MONSTER"):
        # Fit both orthographic views to all rigid pieces, including lateral props.
        meshes = [o for o in bpy.context.scene.objects if o.type=="MESH" and o.parent==arm]
        pts = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
        lo, hi = [Vector([fn(p[i] for p in pts) for i in range(3)]) for fn in (min,max)]
        centre = (lo+hi)*.5
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = max(hi.x-lo.x,hi.z-lo.z)*1.13
        for name, sign in (("front",-1),("back",1)):
            aim(cam,centre+Vector((0,sign*3*h,0)),centre)
            render(cam, os.path.join(out_dir,name+".png"),(1200,1200))
        return
    views = {
        "front34": ((17, -25, 9.5), (0, -0.5, 6.4)),
        "side": ((33, -2, 8), (0, -0.5, 6.6)),
        "back34": ((-15, 24, 10), (0, -0.5, 6.6)),
        "head": ((8, -17, 12.8), (0, -5.6, 10.8)),
    }
    wanted = (os.environ.get("CP_VIEWS") or "front34,back34").split(",")  # extra views only for debugging
    for name, (pos, tgt) in views.items():
        if name not in wanted:
            continue
        aim(cam, sc(pos), sc(tgt))
        render(cam, os.path.join(out_dir, name + ".png"), res)
    if clips == "auto":
        clips = {}
        for act in bpy.data.actions:
            if "cp_clip" not in act:
                continue
            info = json.loads(act["cp_clip"])
            n = 6 if info["loop"] else 5
            div = n if info["loop"] else n - 1  # loops end one step before they repeat the first frame
            clips[act.name] = [1 + round(info["frames"] * i / div) for i in range(n)]
    if clips:
        frames_per = {}
        for cname, frames in clips.items():
            act = bpy.data.actions.get(cname)
            if not act:
                continue
            anim.action = act
            for k, f in enumerate(frames):
                bpy.context.scene.frame_set(f)
                aim(cam, sc((27, -11, 8)), sc((0, -0.5, 6.4)))
                render(cam, os.path.join(out_dir, "%s_%02d.png" % (cname, k)), (640, 640))
