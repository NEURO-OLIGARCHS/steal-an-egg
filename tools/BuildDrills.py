"""Build drills 3-17 headlessly and export them to src/Content/Tools/<Name>.luau (playtest stage 4).

Run: blender -b --factory-startup --python tools/BuildDrills.py -- [Name,Name|all] [preview]
Geometry is authored directly in drill space (x right, y up, forward -z, spin axis z through the
origin), the same space tools/ExportDrill.py writes for Bumble and Surge, so Content.ToolMesh bakes
the output unchanged. Every drill shares the rear pistol grip (hand IK targets stay valid) and gets
its own body, bit and props. Flat per-face normals keep the blocky look.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "src", "Content", "Tools")
R = math.radians
TIP = -2.35

def hexrgb(h):
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))

class Kit:
    def __init__(self):
        self.groups = {}   # (section, name) -> (color, material, bmesh)
        self.xy = 1.0      # lateral scale for body and bit; the shared grip stays at 1

    def _bm(self, section, name, color, material):
        key = (section, name)
        if key not in self.groups:
            self.groups[key] = (color, material, bmesh.new())
        return self.groups[key][2]

    def _add(self, tb, section, name, color, material, matrix, bevel=0.0):
        if bevel > 0.004:
            bmesh.ops.bevel(tb, geom=list(tb.edges), offset=bevel, segments=1, affect="EDGES")
        bmesh.ops.transform(tb, matrix=Matrix.Diagonal((self.xy, self.xy, 1, 1)) @ matrix, verts=tb.verts[:])
        bm = self._bm(section, name, color, material)
        vmap = {v: bm.verts.new(v.co) for v in tb.verts}
        for f in tb.faces:
            try:
                bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                pass
        tb.free()

    def box(self, s, c, size, rot=(0, 0, 0), bevel=0.05, section="static", **m):
        tb = bmesh.new()
        bmesh.ops.create_cube(tb, size=1.0, matrix=Matrix.Diagonal((*size, 1)))
        M = Matrix.Translation(c) @ (Matrix.Rotation(R(rot[2]), 4, "Z") @ Matrix.Rotation(R(rot[1]), 4, "Y") @ Matrix.Rotation(R(rot[0]), 4, "X"))
        self._add(tb, section, s[0], s[1], s[2], M, min(bevel, min(size)*.4))

    def cyl(self, s, z0, z1, r0, r1=None, sides=12, section="static", center=(0, 0), axis="z", bevel=0.0):
        tb = bmesh.new()
        bmesh.ops.create_cone(tb, cap_ends=True, cap_tris=False, segments=sides, radius1=r0,
                              radius2=r0 if r1 is None else r1, depth=abs(z1-z0))
        mid = (z0+z1)/2
        if axis == "z":
            rot = Matrix.Rotation(0 if z1 > z0 else math.pi, 4, "X")
            M = Matrix.Translation((center[0], center[1], mid)) @ rot
        else:  # vertical cylinder at (center x, z) spanning y z0..z1
            rot = Matrix.Rotation(-math.pi/2 if z1 > z0 else math.pi/2, 4, "X")
            M = Matrix.Translation((center[0], mid, center[1])) @ rot
        self._add(tb, section, s[0], s[1], s[2], M, bevel)

    def ball(self, s, c, r, section="static", seg=10):
        tb = bmesh.new()
        bmesh.ops.create_uvsphere(tb, u_segments=seg, v_segments=max(4, seg//2), radius=r)
        self._add(tb, section, s[0], s[1], s[2], Matrix.Translation(c))

    def ring(self, s, z, radius, thick, count=12, section="static", size=None):
        # Solid ring: tangential segments meet edge to edge.
        count = max(count, int(radius*14))
        seg = 2*math.pi*radius/count*1.08
        for i in range(count):
            a = i*2*math.pi/count
            sz = size or (thick, seg, thick*1.3)
            self.box(s, (math.cos(a)*radius, math.sin(a)*radius, z), sz, (0, 0, math.degrees(a)), .01, section)

    def spike(self, s, base, tip, width, section="static", sides=4):
        base, tip = Vector(base), Vector(tip)
        d = tip-base
        tb = bmesh.new()
        bmesh.ops.create_cone(tb, cap_ends=True, cap_tris=False, segments=sides, radius1=width/2, radius2=0.01, depth=d.length)
        q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self._add(tb, section, s[0], s[1], s[2], Matrix.Translation((base+tip)/2) @ q)


def build(spec):
    k = Kit()
    main, dark, trim, glow = spec["main"], spec.get("dark", "2a2840"), spec.get("trim", "fff1c9"), spec["glow"]
    MAIN, DARK, TRIM = ("Main", main, "SmoothPlastic"), ("Dark", dark, "SmoothPlastic"), ("Trim", trim, "Metal")
    GLOW, STEEL = ("Glow", glow, "Neon"), ("Steel", spec.get("steel", "c8cfdc"), "Metal")
    # Shared rear pistol grip (same layout as the procedural drill, so hand IK matches).
    k.box(MAIN, (0, -.55, 1.49), (.63, .49, 1.19), (7, 0, 0))
    k.box(DARK, (0, -1.08, 1.98), (.42, 1.06, .48), (-11, 0, 0))
    k.box(GLOW, (0, -.94, 1.62), (.34, .32, .26))
    k.box(MAIN, (0, -1.64, 1.99), (.8, .38, 1.04))
    k.box(DARK, (0, -1.87, 1.99), (.75, .11, .95))
    # Bumble and Surge are about 2 to 2.5 studs wide; keep the new bodies in that range.
    k.xy = spec.get("xy", .7)
    body = spec["body"]
    if body == "barrel":
        k.cyl(MAIN, -.7, 1.3, 1.5, 1.4, 14, bevel=.06)
        k.cyl(DARK, 1.3, 1.75, 1.2, 1.0, 14)
        k.cyl(TRIM, -.95, -.7, 1.3, 1.5, 14)
        k.ring(GLOW, .3, 1.52, .16, 14)
    elif body == "boxy":
        k.box(MAIN, (0, 0, .4), (2.6, 2.3, 2.4), bevel=.22)
        k.box(DARK, (0, 0, 1.75), (2.0, 1.8, .5), bevel=.1)
        for x in (-1.32, 1.32):
            for i in range(3):
                k.box(DARK, (x, .5-i*.45, .4), (.1, .28, 1.6))
        k.box(GLOW, (0, 1.2, .3), (1.6, .14, .5))
        k.cyl(TRIM, -1.05, -.8, 1.0, 1.25, 12)
    elif body == "rocket":
        k.cyl(MAIN, -1.0, 1.4, 1.05, 1.45, 12, bevel=.05)
        k.cyl(DARK, 1.4, 1.85, 1.45, 1.1, 12)
        for a in (45, 135, 225, 315):
            ca, sa = math.cos(R(a)), math.sin(R(a))
            k.box(TRIM, (ca*1.45, sa*1.45, 1.1), (.18, 1.0, 1.1), (0, 0, a+90), .04)
        k.ring(GLOW, 1.55, 1.25, .2, 10)
    elif body == "orb":
        k.ball(MAIN, (0, 0, .5), 1.55, seg=12)
        k.ball(GLOW, (0, 0, .5), 1.0, seg=10)
        k.cyl(DARK, -1.15, -.75, .9, 1.2, 12)
        k.cyl(DARK, 1.5, 1.85, 1.0, .8, 12)
    elif body == "tanks":
        k.cyl(MAIN, -.7, 1.4, 1.2, 1.2, 12, bevel=.05)
        for x in (-1.3, 1.3):
            k.cyl(GLOW, -.3, 1.2, .45, .45, 10, center=(x, .35))
            k.cyl(TRIM, -.45, -.3, .5, .5, 10, center=(x, .35))
            k.cyl(TRIM, 1.2, 1.35, .5, .5, 10, center=(x, .35))
        k.cyl(TRIM, -.95, -.7, 1.0, 1.2, 12)
    # Props.
    for prop in spec.get("props", ()):
        if prop == "fins":
            for a in range(0, 360, 60):
                ca, sa = math.cos(R(a)), math.sin(R(a))
                k.box(GLOW, (ca*1.55, sa*1.55, 1.45), (.12, .9, .55), (0, 0, a+90), .03)
        elif prop == "spikes":
            for x, z in ((-.6, .0), (0, .55), (.6, 1.1), (-.3, 1.4)):
                k.spike(GLOW, (x, 1.25, z), (x*1.3, 2.25, z), .45)
        elif prop == "rings":
            for z in (-.25, .85):
                k.ring(GLOW, z, 1.62, .18)
        elif prop == "coils":
            for i in range(4):
                k.cyl(TRIM, .1+i*.35, .25+i*.35, 1.62, 1.62, 14)
            k.spike(GLOW, (0, 1.4, .6), (0, 2.4, .6), .3, sides=6)
        elif prop == "gem":
            k.ball(GLOW, (0, 1.45, .4), .42, seg=6)
            k.cyl(TRIM, 1.35, 1.5, .55, .55, 8, center=(0, .4), axis="y")
        elif prop == "crown":
            for x in (-.6, 0, .6):
                k.spike(TRIM, (x, 1.3, 1.0), (x, 2.0+(.35 if x == 0 else 0), 1.0), .4)
        elif prop == "exhaust":
            for x in (-.75, .75):
                k.cyl(DARK, 1.5, 2.3, .26, .3, 8, center=(x, .55))
                k.cyl(GLOW, 2.3, 2.38, .2, .2, 8, center=(x, .55))
        elif prop == "halo":
            k.ring(GLOW, 1.9, 1.1, .16, 14)
        elif prop == "disc":
            k.cyl(DARK, 1.85, 2.0, 1.75, 1.75, 16)
            k.ring(GLOW, 1.9, 1.85, .14, 16)
    # Bit (rotor).
    bit = spec["bit"]
    if bit == "spiral":
        k.cyl(DARK, -1.25, -.9, .95, .95, 12, section="rotor")
        k.cyl(STEEL, -1.25, TIP, .82, .08, 12, section="rotor")
        for i in range(18):
            t = i/18
            r = .78*(1-t)+.08
            a = t*3.4*math.pi
            k.box(GLOW if i % 6 == 0 else TRIM, (math.cos(a)*r, math.sin(a)*r, -1.3-t*(-TIP-1.35)),
                  (.24, .16, .22), (0, 0, math.degrees(a)), .02, "rotor")
    elif bit == "tri":
        k.cyl(DARK, -1.2, -.9, 1.05, 1.05, 12, section="rotor")
        for a in (90, 210, 330):
            cx, cy = math.cos(R(a))*.5, math.sin(R(a))*.5
            k.cyl(STEEL, -1.2, TIP+.15, .34, .05, 8, section="rotor", center=(cx, cy))
        k.cyl(GLOW, -1.25, -1.6, .25, .1, 8, section="rotor")
    elif bit == "auger":
        k.cyl(DARK, -1.2, -.9, .7, .7, 12, section="rotor")
        k.cyl(STEEL, -1.2, TIP-.35, .3, .04, 8, section="rotor")
        # Continuous helical flight: overlapping blades sweep around the shaft.
        for i in range(30):
            t = i/30
            a = t*6*math.pi
            r = .72*(1-t*.75)+.12
            k.box(TRIM if i % 5 else GLOW, (math.cos(a)*r*.5, math.sin(a)*r*.5, -1.25-t*(-TIP-1.15)),
                  (r, .16, .12), (0, 0, math.degrees(a)), .02, "rotor")
    elif bit == "crown":
        k.cyl(STEEL, -1.0, -1.9, 1.0, 1.0, 14, section="rotor")
        k.cyl(DARK, -1.05, -1.95, .7, .7, 14, section="rotor")
        for i in range(10):
            a = i*2*math.pi/10
            k.spike(GLOW, (math.cos(a)*.88, math.sin(a)*.88, -1.9), (math.cos(a)*.88, math.sin(a)*.88, -2.35), .26, "rotor")
    elif bit == "plasma":
        k.cyl(DARK, -1.15, -.9, .95, .95, 12, section="rotor")
        k.cyl(GLOW, -1.15, TIP, .62, .05, 10, section="rotor")
        for z, r in ((-1.45, .78), (-1.8, .56), (-2.1, .36)):
            k.ring(TRIM, z, r, .12, 8, "rotor")
    elif bit == "fang":
        k.cyl(DARK, -1.2, -.9, .95, .95, 12, section="rotor")
        k.cyl(STEEL, -1.2, TIP, .85, .1, 8, section="rotor")
        for i in range(12):
            a = i*2*math.pi/6 + (i//6)*.5
            z = -1.45-(i//6)*.45
            r = .62-(i//6)*.18
            k.spike(GLOW, (math.cos(a)*r, math.sin(a)*r, z), (math.cos(a)*(r+.45), math.sin(a)*(r+.45), z-.25), .22, "rotor")
    elif bit == "gemcone":
        k.cyl(DARK, -1.2, -.9, .95, .95, 12, section="rotor")
        k.cyl(GLOW, -1.2, TIP, .85, .05, 6, section="rotor")
        k.cyl(TRIM, -1.25, -1.45, .9, .9, 6, section="rotor")
    return k


def write(name, spec, k):
    def num(v):
        s = ("%.3f" % v).rstrip("0").rstrip(".")
        return "0" if s in ("-0", "") else s
    lines = ["-- Generated by tools/BuildDrills.py (playtest stage 4). Do not edit by hand.",
             "-- Drill space: forward is -Z, up is +Y, spin axis is Z. Triangles are position/normal index pairs.",
             "return {"]
    for section in ("static", "rotor"):
        lines.append("    %s={" % section)
        for (sec, gname), (color, mat, bm) in sorted(k.groups.items()):
            if sec != section:
                continue
            bm.normal_update()
            pos, nor, pl, nl, tris = {}, {}, [], [], []
            for face in bm.calc_loop_triangles():
                n = face[0].face.normal
                nk = tuple(round(c, 3) for c in n)
                if nk not in nor:
                    nor[nk] = len(nl)+1; nl.append(nk)
                for loop in face:
                    pk = tuple(round(c, 3) for c in loop.vert.co)
                    if pk not in pos:
                        pos[pk] = len(pl)+1; pl.append(pk)
                    tris.append((pos[pk], nor[nk]))
            lines.append('        {name="%s",color="%s",material="%s",' % (gname, color, mat))
            lines.append("         v={%s}," % ",".join(num(c) for p in pl for c in p))
            lines.append("         n={%s}," % ",".join(num(c) for p in nl for c in p))
            lines.append("         t={%s}}," % ",".join("%d,%d" % t for t in tris))
        lines.append("    },")
    glow = spec["glow"]
    lines += ["    fx={",
              '        light={pos={0,0,0.4},color="%s",range=10,brightness=1.4},' % glow,
              "        emitters={",
              '        {name="Core",at="volume",pos={0,0,0.4},box={1.6,1.6,1.6},rate=14,life={0.8,2},speed={0.15,0.7},accel={0,1,0},size=0.045,color="%s",glow=1,idle=0.35},' % glow,
              '        {name="Tip",at="tip",pos={0,0,%s},box={0.3,0.3,0.3},rate=20,life={0.45,1.15},speed={1.2,5},accel={0,-4,0},size=0.06,color="%s",glow=1,idle=0},' % (num(TIP), glow),
              '        {name="Chips",at="tip",pos={0,0,%s},box={0.3,0.3,0.3},rate=14,life={0.6,1.5},speed={0.9,3.6},accel={0,-9.8,0},size=0.07,color="%s",glow=0,idle=0},' % (num(TIP), spec["main"]),
              "        },", "    },", "}"]
    path = os.path.join(OUT, name+".luau")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines)+"\n")
    return os.path.getsize(path)


def preview(name, k, folder):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for (sec, gname), (color, mat, bm) in k.groups.items():
        me = bpy.data.meshes.new(name+gname+sec)
        bm.to_mesh(me)
        m = bpy.data.materials.new(gname)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        rgb = hexrgb(color)
        b.inputs["Base Color"].default_value = (*[c**2.2 for c in rgb], 1)
        if mat == "Neon":
            b.inputs["Emission Color"].default_value = (*[c**2.2 for c in rgb], 1)
            b.inputs["Emission Strength"].default_value = 3
        if mat == "Metal":
            b.inputs["Metallic"].default_value = .7
        me.materials.append(m)
        o = bpy.data.objects.new(me.name, me)
        o.rotation_euler = (R(90), 0, 0)   # game y (up) -> Blender z
        bpy.context.scene.collection.objects.link(o)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    bpy.context.scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 6.4
    cam.location = (7.0, -1.2, 1.6)
    cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 3.5; sun.rotation_euler = (R(40), R(10), R(60))
    bpy.context.scene.collection.objects.link(sun)
    w = bpy.context.scene.world or bpy.data.worlds.new("W")
    bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.08, .1, .14, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .9
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.render.resolution_x = sc.render.resolution_y = 320
    sc.render.filepath = os.path.join(folder, name+".png")
    bpy.ops.render.render(write_still=True)


SPECS = {
    "Vortex":  dict(main="bc66ff", glow="e3b8ff", body="barrel", bit="spiral", props=("rings",)),
    "Solar":   dict(main="ff5546", glow="ffc247", body="barrel", bit="spiral", props=("fins",), trim="ffd77a"),
    "Pulsar":  dict(main="ff4dab", glow="ffb8e2", body="orb", bit="tri", props=("rings",)),
    "Fang":    dict(main="61e55e", glow="c8ff5a", body="boxy", bit="fang", props=(), dark="23402a"),
    "Blizzard":dict(main="32c5fe", glow="d6f6ff", body="barrel", bit="auger", props=("spikes",), trim="e8fbff"),
    "Nova":    dict(main="9b69f7", glow="ffe27a", body="rocket", bit="plasma", props=()),
    "Tempest": dict(main="ffd05b", glow="7af0ff", body="tanks", bit="crown", props=("coils",), dark="3a3040"),
    "Meteor":  dict(main="ff8146", glow="ffd34a", body="boxy", bit="spiral", props=("exhaust",), dark="3a2420"),
    "Quasar":  dict(main="fa57af", glow="b8f2ff", body="orb", bit="plasma", props=("rings", "halo")),
    "Eclipse": dict(main="a1fff1", glow="fff3b0", body="barrel", bit="crown", props=("disc",), dark="1c2030"),
    "Mirage":  dict(main="ff9a3c", glow="fff0a0", body="rocket", bit="auger", props=("exhaust",)),
    "Rime":    dict(main="8ce9ff", glow="eafcff", body="barrel", bit="gemcone", props=("spikes", "gem"), trim="ffffff"),
    "Halo":    dict(main="fff0c2", glow="ffe27a", body="orb", bit="tri", props=("halo", "crown"), trim="ffd24a"),
    "Voltage": dict(main="39f7ff", glow="9bffef", body="boxy", bit="plasma", props=("coils",), dark="14203a"),
    "Midas":   dict(main="ffcf3a", glow="fff3b0", body="tanks", bit="crown", props=("crown", "gem"), trim="ffe8a0", dark="6a4a10"),
}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    names = list(SPECS) if not args or args[0] == "all" else args[0].split(",")
    folder = os.path.join(os.environ.get("TEMP", "."), "steal-egg-drill-previews")
    os.makedirs(folder, exist_ok=True)
    for name in names:
        k = build(SPECS[name])
        size = write(name, SPECS[name], k)
        tris = sum(len(bm.calc_loop_triangles()) for _, _, bm in k.groups.values())
        print("DRILL %s: %d bytes, %d triangles" % (name, size, tris))
        if "preview" in args:
            preview(name, k, folder)
