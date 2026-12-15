"""Build drill 2 "Surge" in the open Blender scene. Run with exec(open(path).read()) in Blender.

Everything is created in its own collections (SurgeModel, SurgeStage, SurgeSources) beside the existing
DrillModel. Existing objects, materials and collections are never edited. Re-running deletes and rebuilds
only the Surge objects.

Frame: the drill axis runs along Blender X with the bit pointing to -X. Part geometry is authored around the
axis (z = 0). Static parts sit on SurgeRoot at z = AXIS, the rotor parts are children of SurgeSpin.
tools/ExportDrill.py maps this frame into the game's drill space.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

R = math.radians
AXIS = 1.45
ORIGIN = Vector((0.0, 9.0, 0.0))        # SurgeRoot sits beside the existing drill

# ---------- cleanup of an earlier Surge build ----------
for cname in ("SurgeModel", "SurgeStage", "SurgeSources"):
    c = bpy.data.collections.get(cname)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
for d in list(bpy.data.particles):
    if d.name.startswith("Surge"):
        bpy.data.particles.remove(d)
for d in list(bpy.data.lights):
    if d.name.startswith("Surge"):
        bpy.data.lights.remove(d)
for d in list(bpy.data.cameras):
    if d.name.startswith("Surge"):
        bpy.data.cameras.remove(d)
for d in list(bpy.data.meshes):
    if d.name.startswith("Surge") and d.users == 0:
        bpy.data.meshes.remove(d)

scene = bpy.context.scene
cols = {}
for cname in ("SurgeModel", "SurgeStage", "SurgeSources"):
    cols[cname] = bpy.data.collections.new(cname)
    scene.collection.children.link(cols[cname])

# ---------- materials (new ones only; Navy and CyanGlow are shared with the existing drill) ----------
def material(name, base=None, emit=None, metal=0.0, rough=0.5, strength=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]       # these materials belong to Surge, so values are refreshed
    if base:
        b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

NAVY = bpy.data.materials["Navy"]
CYAN = bpy.data.materials["CyanGlow"]
DEEP = material("DeepBlue", base=(0.02, 0.13, 0.62), metal=0.1, rough=0.4)
STEEL = material("Steel", base=(0.55, 0.72, 0.9), metal=0.55, rough=0.3)
CORE = material("CoreGlow", base=(1, 1, 1), emit=(1, 1, 1), strength=7)
VEIN = material("BlueGlow", base=(0.02, 0.1, 0.5), emit=(0.1, 0.35, 1.0), strength=9)
S_CYAN = material("SparkCyan", base=(0.2, 0.9, 1), emit=(0.2, 0.9, 1), strength=14)
S_WHITE = material("SparkWhite", base=(1, 1, 1), emit=(0.9, 0.97, 1), strength=16)
S_BLUE = material("SparkBlue", base=(0.1, 0.35, 1), emit=(0.1, 0.4, 1), strength=12)

# ---------- geometry helpers (axis along X, radius measured from the axis) ----------
def finish(bm, smooth_angle=35):
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > R(smooth_angle))
    for f in bm.faces:
        f.smooth = True

def box(bm, c, s, rot=None, bevel=0.035):
    m = Matrix.Translation(c)
    if rot is not None:
        m = m @ rot
    m = m @ Matrix.Diagonal((s[0], s[1], s[2], 1.0))
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    if bevel:
        edges = {e for v in r["verts"] for e in v.link_edges}
        bmesh.ops.bevel(bm, geom=list(edges), offset=bevel, segments=2, affect="EDGES")

def cyl(bm, x0, x1, r0, r1, seg=24, c=(0, 0), twist=0.0):
    m = (Matrix.Translation(((x0 + x1) / 2, c[0], c[1])) @ Matrix.Rotation(R(90), 4, "Y")
         @ Matrix.Rotation(twist, 4, "Z"))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r0, radius2=r1,
                          depth=x1 - x0, matrix=m)

def ball(bm, c, r, seg=20):
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r,
                              matrix=Matrix.Translation(c))

def around(a):                      # rotation about the drill axis
    return Matrix.Rotation(a, 4, "X")

def radial(x, r, a):                # point at radius r, angle a (0 = up)
    return (around(a) @ Vector((x, 0, r)))

def add(name, builder, mat, parent, collection, static=True):
    bm = bmesh.new()
    builder(bm)
    finish(bm)
    me = bpy.data.meshes.new("Surge_" + name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.parent = parent
    o.location = (0, 0, AXIS) if static else (0, 0, 0)
    collection.objects.link(o)
    return o

model = cols["SurgeModel"]
root = bpy.data.objects.new("SurgeRoot", None)
root.empty_display_type = "ARROWS"
root.location = ORIGIN
model.objects.link(root)
spin = bpy.data.objects.new("SurgeSpin", None)
spin.empty_display_type = "PLAIN_AXES"
spin.parent = root
spin.location = (0, 0, AXIS)
model.objects.link(spin)

# ---------- body ----------
add("Barrel", lambda bm: cyl(bm, -0.1, 1.55, 0.82, 0.82, 32), NAVY, root, model)

def plates(bm):
    for k in range(6):
        a = R(30 + 60 * k)
        box(bm, radial(0.62, 0.9, a), (1.3, 0.6, 0.16), rot=around(a), bevel=0.05)
add("ArmorPlates", plates, DEEP, root, model)

def veins(bm):
    for k in range(6):
        a = R(60 * k)
        box(bm, radial(0.62, 0.86, a), (1.34, 0.09, 0.07), rot=around(a), bevel=0.0)
add("EnergyVeins", veins, VEIN, root, model)

def collar(bm):
    cyl(bm, -0.4, -0.1, 0.98, 0.98, 32)
    cyl(bm, 1.4, 1.7, 0.95, 0.95, 32)
add("Collars", collar, NAVY, root, model)
def front_ring(bm):
    n = 32
    for k in range(n):
        a = 2 * math.pi * k / n
        box(bm, radial(-0.45, 1.03, a), (0.1, 0.2, 0.1), rot=around(a), bevel=0.0)
add("FrontRing", front_ring, CYAN, root, model)
add("RearDisc", lambda bm: cyl(bm, 1.95, 2.0, 0.4, 0.4, 24), CYAN, root, model)
add("BackCap", lambda bm: cyl(bm, 1.7, 1.95, 0.72, 0.6, 24), DEEP, root, model)

# ---------- side capacitors ----------
def pods(bm):
    for s in (-1, 1):
        cyl(bm, -0.05, 1.0, 0.23, 0.23, 14, c=(s * 1.0, -0.03))
add("CapacitorPods", pods, NAVY, root, model)

def pod_caps(bm):
    for s in (-1, 1):
        cyl(bm, -0.15, -0.05, 0.27, 0.27, 14, c=(s * 1.0, -0.03))
        cyl(bm, 1.0, 1.1, 0.27, 0.27, 14, c=(s * 1.0, -0.03))
        box(bm, (0.45, s * 0.84, -0.03), (0.5, 0.26, 0.16), bevel=0.04)
add("PodCaps", pod_caps, STEEL, root, model)

def pod_cells(bm):
    for s in (-1, 1):
        box(bm, (0.48, s * 1.2, -0.03), (0.78, 0.05, 0.13), bevel=0.0)
add("PodCells", pod_cells, CYAN, root, model)

# ---------- top core ----------
add("CoreHousing", lambda bm: box(bm, (0.55, 0, 0.88), (0.95, 0.72, 0.2), bevel=0.05), NAVY, root, model)

def frame(bm):
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(bm, (0.55 + sx * 0.38, sy * 0.28, 1.12), (0.1, 0.1, 0.34), bevel=0.02)
    for sx in (-1, 1):
        box(bm, (0.55 + sx * 0.38, 0, 1.31), (0.1, 0.66, 0.08), bevel=0.02)
add("CoreFrame", frame, STEEL, root, model)
add("CoreOrb", lambda bm: ball(bm, (0.55, 0, 1.12), 0.27), CORE, root, model)

def halo(bm):
    n = 14
    for k in range(n):
        a = 2 * math.pi * k / n
        box(bm, (0.55 + 0.4 * math.cos(a), 0.4 * math.sin(a), 1.12), (0.22, 0.09, 0.07),
            rot=Matrix.Rotation(a + math.pi / 2, 4, "Z"), bevel=0.0)
add("CoreHalo", halo, CYAN, root, model)

def crest(bm):
    for i, (x, h) in enumerate(((1.05, 0.38), (1.33, 0.3), (1.6, 0.2))):
        box(bm, (x, 0, 0.82 + h / 2), (0.2, 0.15, h), bevel=0.03)
add("Crest", crest, DEEP, root, model)

def crest_glow(bm):
    for x, h in ((1.05, 0.38), (1.33, 0.3), (1.6, 0.2)):
        box(bm, (x, 0, 0.82 + h + 0.02), (0.17, 0.1, 0.04), bevel=0.0)
add("CrestGlow", crest_glow, CYAN, root, model)

# ---------- handle (same transform as the first drill so the hand fits) ----------
add("HandleNeck", lambda bm: box(bm, (1.15, 0, 0.429 - AXIS), (0.55, 0.7, 0.6), bevel=0.05), NAVY, root, model)
add("HandleFoot", lambda bm: box(bm, (1.45, 0, 0.159 - AXIS), (1.4, 0.8, 0.32), bevel=0.06), DEEP, root, model)
add("HandleCap", lambda bm: box(bm, (2.15, 0, 0.159 - AXIS), (0.12, 0.84, 0.36), bevel=0.03), NAVY, root, model)
add("RearBlock", lambda bm: box(bm, (1.78, 0, 0.829 - AXIS), (0.5, 0.7, 0.5), bevel=0.05), NAVY, root, model)

def grip_glow(bm):
    for s in (-1, 1):
        box(bm, (1.45, s * 0.41, 0.159 - AXIS), (0.7, 0.03, 0.1), bevel=0.0)
    box(bm, (1.78, 0, 0.829 - AXIS + 0.26), (0.34, 0.5, 0.03), bevel=0.0)
add("GripGlow", grip_glow, VEIN, root, model)

# ---------- spinning bit ----------
TIP, BASE = -2.35, -0.62
add("BitSocket", lambda bm: cyl(bm, -0.62, -0.5, 0.9, 0.9, 32), STEEL, spin, model, static=False)

def core(bm):
    cyl(bm, TIP, BASE, 0.05, 0.7, 20)
add("BitCore", core, STEEL, spin, model, static=False)

STEPS, TURNS, STARTS = 48, 1.8, 3
def helix(start, i):
    t = i / (STEPS - 1)
    x = BASE - 0.04 - t * (BASE - TIP - 0.12)
    r = 0.68 * (1 - t) + 0.05
    a = R(360 / STARTS * start) + t * 2 * math.pi * TURNS
    return t, x, r, a

def blade(bm, start):
    """Closed rectangular profile swept along the helix: one continuous flute."""
    rings = []
    for i in range(STEPS):
        t, x, r, a = helix(start, i)
        w = 0.24 * (1 - 0.55 * t) + 0.04
        h = 0.2 * (1 - 0.55 * t) + 0.04
        rings.append([bm.verts.new(around(a) @ Vector((x + dx, 0, r + dr)))
                      for dx, dr in ((-w / 2, -0.02), (w / 2, -0.02), (w / 2, h), (-w / 2, h))])
    for i in range(STEPS - 1):
        for k in range(4):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % 4], rings[i + 1][(k + 1) % 4], rings[i + 1][k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

def ridges(bm):
    for start in range(STARTS):
        blade(bm, start)
add("BitRidges", ridges, DEEP, spin, model, static=False)

def ridge_glow(bm):
    """A thin glowing ribbon on the crest of every flute."""
    for start in range(STARTS):
        rings = []
        for i in range(STEPS):
            t, x, r, a = helix(start, i)
            w = 0.09 * (1 - 0.5 * t) + 0.02
            h = (0.2 * (1 - 0.55 * t) + 0.04) + 0.012
            rings.append([bm.verts.new(around(a) @ Vector((x + dx, 0, r + h))) for dx in (-w / 2, w / 2)])
        for i in range(STEPS - 1):
            f = bm.faces.new((rings[i][0], rings[i][1], rings[i + 1][1], rings[i + 1][0]))
            c = f.calc_center_median()
            out = Vector((0, c.y, c.z))
            if f.normal.dot(out) < 0:
                f.normal_flip()
add("BitGlow", ridge_glow, VEIN, spin, model, static=False)
add("BitTip", lambda bm: cyl(bm, TIP - 0.02, TIP + 0.2, 0.02, 0.13, 12), CYAN, spin, model, static=False)

# preview spin
fc = spin.driver_add("rotation_euler", 0)
fc.driver.type = "SCRIPTED"
fc.driver.expression = "frame * 0.55"

# ---------- particles (Blender systems are the source of the in-game emitters) ----------
sources = cols["SurgeSources"]
def instance_cube(name, mat):
    me = bpy.data.meshes.new("Surge_" + name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.location = (0, 80, -6)      # parked away from every stage; instances still render
    sources.objects.link(o)
    return o

cube_cyan = instance_cube("SurgeCyanCube", S_CYAN)
cube_white = instance_cube("SurgeWhiteCube", S_WHITE)
cube_blue = instance_cube("SurgeBlueCube", S_BLUE)

def emitter(name, loc, dims, cube, idle, **kw):
    me = bpy.data.meshes.new("Surge_" + name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((dims[0], dims[1], dims[2], 1.0)))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.parent = root
    o.location = loc
    o.display_type = "WIRE"
    o["idle"] = idle
    o.show_instancer_for_render = False   # particles render, the emitter box does not
    o.show_instancer_for_viewport = True
    model.objects.link(o)
    mod = o.modifiers.new("Sparks", "PARTICLE_SYSTEM")
    st = mod.particle_system.settings
    st.name = "Surge_" + name
    st.type = "EMITTER"
    st.frame_start, st.frame_end = 1, 120
    st.render_type = "OBJECT"
    st.instance_object = cube
    st.use_rotations = True
    st.angular_velocity_mode = "RAND"
    for k, v in kw.items():
        try:
            if k == "gravity":
                st.effector_weights.gravity = v
            else:
                setattr(st, k, v)
        except Exception as ex:
            print("particle attr", k, ex)
    return o

emitter("SurgeEmitterCore", (0.55, 0, AXIS + 1.12), (0.7, 0.6, 0.5), cube_cyan, 0.5, emit_from="VOLUME", count=80,
        lifetime=60, lifetime_random=0.6, normal_factor=0.35, factor_random=0.3, gravity=-0.2,
        particle_size=0.05, size_random=0.8, brownian_factor=0.5, angular_velocity_factor=4)
emitter("SurgeEmitterBody", (0.45, 0, AXIS), (2.0, 2.2, 1.9), cube_white, 0.3, emit_from="VOLUME", count=70,
        lifetime=50, lifetime_random=0.6, normal_factor=0.5, factor_random=0.3, gravity=-0.1,
        particle_size=0.045, size_random=0.9, brownian_factor=0.6, angular_velocity_factor=5)
emitter("SurgeEmitterTip", (TIP, 0, AXIS), (0.22, 0.22, 0.22), cube_cyan, 0.0, emit_from="FACE", count=100,
        lifetime=28, lifetime_random=0.6, normal_factor=3.2, factor_random=1.9, gravity=0.4,
        particle_size=0.06, size_random=0.8, brownian_factor=0.2, angular_velocity_factor=8)
emitter("SurgeEmitterTip2", (TIP, 0, AXIS), (0.22, 0.22, 0.22), cube_blue, 0.0, emit_from="FACE", count=70,
        lifetime=36, lifetime_random=0.6, normal_factor=2.2, factor_random=1.3, gravity=1.0,
        particle_size=0.08, size_random=0.7, brownian_factor=0.3, angular_velocity_factor=6)

# core light, exported to a PointLight in game
ld = bpy.data.lights.new("SurgeCoreLight", "POINT")
ld.color = (0.25, 0.85, 1.0)
ld.energy = 400
lo = bpy.data.objects.new("SurgeCoreLight", ld)
lo.parent = root
lo.location = (0.55, 0, AXIS + 1.12)
lo["range"] = 11
lo["brightness"] = 1.6
model.objects.link(lo)

# ---------- stage: floor, camera, lights (own objects only) ----------
stage = cols["SurgeStage"]
fme = bpy.data.meshes.new("SurgeFloor")
fb = bmesh.new()
bmesh.ops.create_grid(fb, x_segments=1, y_segments=1, size=9.0)
fb.to_mesh(fme)
fb.free()
if "FloorGrid" in bpy.data.materials:
    fme.materials.append(bpy.data.materials["FloorGrid"])
floor = bpy.data.objects.new("SurgeFloor", fme)
floor.location = ORIGIN + Vector((0, 0, -0.02))
stage.objects.link(floor)

cd = bpy.data.cameras.new("SurgeCam")
cd.lens = 42
cam = bpy.data.objects.new("SurgeCam", cd)
cam.location = ORIGIN + Vector((-6.2, -6.0, 3.6))
stage.objects.link(cam)
target = ORIGIN + Vector((-0.2, 0, 1.55))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()

for nm, loc, en, col in (("SurgeKey", (-4, -3, 6), 900, (1, 0.95, 0.9)), ("SurgeRim", (4, 5, 4), 600, (0.5, 0.7, 1))):
    ad = bpy.data.lights.new(nm, "AREA")
    ad.energy = en
    ad.size = 4
    ad.color = col
    ao = bpy.data.objects.new(nm, ad)
    ao.location = ORIGIN + Vector(loc)
    ao.rotation_euler = ((ORIGIN + Vector((0, 0, 1.5))) - ao.location).to_track_quat("-Z", "Y").to_euler()
    stage.objects.link(ao)

result = {"objects": len(model.objects), "meshes": len([o for o in model.objects if o.type == "MESH"]),
          "emitters": [o.name for o in model.objects if o.modifiers]}
