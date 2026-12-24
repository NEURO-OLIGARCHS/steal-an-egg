"""Shared Blender primitives for biome eggs.

Coordinates are Roblox Y-up with +Z toward the viewer. Every primitive is a closed
piece, written into the current group. Groups become one MeshPart each in Studio.
Export format: {group: [[x,y,z,nx,ny,nz,r,g,b, ...], [1-based triangle indices]]}.
"""
import json
import random
import tempfile
from contextlib import contextmanager
from math import acos, ceil, cos, degrees, exp, hypot, pi, sin, sqrt
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector as V, noise

out = Path(tempfile.gettempdir())
groups = {}
state = {"m": Matrix.Identity(4), "g": "Heart"}

GOLD = "a04a10 f59a1c ffcf48 fff3ac"
INK = "0d0a1c 1c1733"
# Guardians, drills and eggs share one EditableMesh budget. Keep a design near 6,500 triangles.
DETAIL = .74


def less(n, low):
    return max(min(n, low), round(n * DETAIL))


def shade(pal, t):
    cs = [V(tuple(bytes.fromhex(c))) for c in pal.split()]
    if len(cs) == 1:
        return cs[0]
    u = min(.99999, max(0, t)) * (len(cs) - 1)
    return cs[int(u)].lerp(cs[int(u) + 1], u % 1)


@contextmanager
def group(name):
    old = state["g"]
    state["g"] = name
    yield
    state["g"] = old


@contextmanager
def at(p=(0, 0, 0), rx=0, ry=0, rz=0, s=1, m=None):
    """Nested local frame: translate, yaw, pitch, roll, scale (number or triple)."""
    old = state["m"]
    k = (s, s, s) if isinstance(s, (int, float)) else s
    local = Matrix.Translation(p) @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(rz, 4, "Z")
    if m is not None:
        local = m @ local
    state["m"] = old @ local @ Matrix.Diagonal((*k, 1))
    yield
    state["m"] = old


def add(vs, fs, cs, ang):
    groups.setdefault(state["g"], []).append(([state["m"] @ V(v) for v in vs], fs, cs, ang))


def grid(rows, n, pos, color, ang=70, loop=False, caps=True):
    """pos(t, a). Open ends collapse to a pole at t=0 and t=1 unless caps is False."""
    vs, fs, cs, rings = [], [], [], []
    for j in range(rows if loop else rows + 1):
        t = j / rows
        count = 1 if (not loop and caps and j in (0, rows)) else n
        ring = []
        for i in range(count):
            a = 2 * pi * i / n
            ring.append(len(vs))
            vs.append(pos(t, a))
            cs.append(color(t, a))
        rings.append(ring)
    for r, q in zip(rings, rings[1:] + ([rings[0]] if loop else [])):
        for i in range(n):
            ids = (r[i % len(r)], r[(i + 1) % len(r)], q[(i + 1) % len(q)], q[i % len(q)])
            fs.append(list(dict.fromkeys(ids)))
    if not loop and not caps:
        fs.append(rings[0])
        fs.append(rings[-1])
    add(vs, fs, cs, ang)


def ball(r, pal, p=(0, 0, 0), taper=0, n=12, k=7, power=1, ang=70, rz=0, rx=0, ry=0, tint=None):
    """Ellipsoid, or a soft cushion when power < 1. Colour runs bottom to top."""
    r = (r, r, r) if isinstance(r, (int, float)) else r

    def se(v):
        return abs(v) ** power * (1 if v >= 0 else -1)

    def pos(t, a):
        y = -cos(pi * t)
        b = sin(pi * t)
        flare = 1 - taper * y
        return (r[0] * se(sin(a)) * b * flare, r[1] * y, r[2] * se(cos(a)) * b * flare)

    with at(p, rx, ry, rz):
        grid(less(k, 4), less(n, 6), pos, tint or (lambda t, a: shade(pal, .5 - .5 * cos(pi * t) + .04 * cos(a) * sin(pi * t))), ang)


def tube(path, w, pal, thick=None, n=7, steps=12, normal=None, loop=False, ang=80, flow=.35, tint=None):
    """Flattened sweep. path(t), w(t) or number, thick is the half depth along the normal."""
    width = w if callable(w) else (lambda t: w * min(1, 5 * sin(pi * min(1, max(0, t)))) ** .5)
    if loop and not callable(w):
        width = lambda t: w
    if not callable(path):
        pts = [V(p) for p in path]

        def path(t, pts=pts):
            x = t * (len(pts) - 1)
            i = min(len(pts) - 2, int(x))
            u = x - i
            a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
            return b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))
        steps = max(steps, (len(pts) - 1) * 4)

    def frame(t):
        lo, hi = (t - .001, t + .001) if loop else (max(0, t - .001), min(1, t + .001))
        tangent = (V(path(hi)) - V(path(lo))).normalized()
        up = V(normal(t)) if normal else V((0, 0, 1))
        across = up.cross(tangent)
        if across.length < 1e-3:
            across = V((1, 0, 0)).cross(tangent)
        across.normalize()
        return across, tangent.cross(across)

    def pos(t, a):
        x, z = frame(t)
        ww = width(t)
        d = ww if thick is None else thick * min(1, ww / max(1e-6, width(.5)))
        return V(path(t)) + x * ww * cos(a) + z * d * sin(a)

    grid(less(steps, 4), less(n, 4 if thick else 5), pos, tint or (lambda t, a: shade(pal, .42 + flow * sin(a) + .12 * cos(a) + .2 * (t - .5) * (not loop))), ang, loop)


def ring(y, r, w, pal, h=None, wave=0, freq=6, n=6, steps=28, p=(0, 0), ang=80, tint=None):
    h = h or w

    def pos(t, a):
        q = r + w * cos(a)
        b = 2 * pi * t
        return (p[0] + q * sin(b), y + h * sin(a) + wave * cos(freq * b), p[1] + q * cos(b))

    grid(max(12, min(less(steps, 12), round(9 + 5 * r))), less(n, 4), pos, tint or (lambda t, a: shade(pal, .5 + .38 * sin(a) + .1 * cos(a))), ang, True)


def lathe(profile, pal, n=24, ang=38, flute=0, count=12, tint=None):
    """Rotational solid from (radius, height) points, closed on the axis."""
    pts = [(0, profile[0][1])] + list(profile) + [(0, profile[-1][1])]
    lo, hi = min(p[1] for p in pts), max(p[1] for p in pts)

    def pos(t, a):
        r, y = pts[round(t * (len(pts) - 1))]
        r *= 1 + flute * cos(count * a)
        return (r * sin(a), y, r * cos(a))

    def color(t, a):
        r, y = pts[round(t * (len(pts) - 1))]
        if tint:
            return tint(y, a, r)
        return shade(pal, (y - lo) / max(.001, hi - lo) + .05 * cos(3 * a))

    grid(len(pts) - 1, n, pos, color, ang)


def prism(poly, d, pal, bevel=.08, side=None, dome=0, ang=42, tint=None):
    """Bevelled extrusion of a star-shaped outline in XY, centred on z=0, half depth d."""
    side = side or pal
    m = len(poly)
    size = max(hypot(*p) for p in poly)
    lo, hi = min(p[1] for p in poly), max(p[1] for p in poly)
    k = max(.2, 1 - bevel / size)
    b = min(bevel, d * .8)
    loops = [(k, -d), (1, -d + b), (1, d - b), (k, d)]
    vs, cs, fs = [(0, 0, -d)], [shade(side, .2)], []
    for f, z in loops:
        for x, y in poly:
            vs.append((x * f, y * f, z))
            u = (y - lo) / max(.001, hi - lo)
            top = z == d
            cs.append(tint(x * f, y * f, z) if tint and top else shade(pal if top else side, u * .75 + (.25 if z >= d - b else 0)))
    vs.append((0, 0, d + dome))
    cs.append(tint(0, 0, d) if tint else shade(pal, min(1, -lo / max(.001, hi - lo) * .75 + .3)))
    for j in range(len(loops)):
        s = 1 + j * m
        for i in range(m):
            a, c = s + i, s + (i + 1) % m
            if j == 0:
                fs.append([0, c, a])
            if j + 1 < len(loops):
                fs.append([a, c, c + m, a + m])
            else:
                fs.append([a, c, len(vs) - 1])
    add(vs, fs, cs, ang)


def rect(w, h, c=.12):
    return [(w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c), (-w + c, -h)]


def box(p, size, pal, bevel=.08, rx=0, ry=0, rz=0, corner=None):
    """Upright box, size is full width, height and depth."""
    w, h, d = (v / 2 for v in size)
    c = corner if corner is not None else min(w, h) * .18
    small = max(size) < 1
    outline = [(w, -h), (w, h), (-w, h), (-w, -h)] if small else rect(w, h, c)
    with at(p, rx, ry, rz):
        prism(outline, d, pal, min(bevel, d * .7))


def disc(r, n=20):
    return [(r * sin(2 * pi * i / n), r * cos(2 * pi * i / n)) for i in range(n)][::-1]


def star(points, r, q, twist=0):
    return [((r if i % 2 == 0 else q) * sin(pi * i / points + twist), (r if i % 2 == 0 else q) * cos(pi * i / points + twist))
            for i in range(points * 2)][::-1]


def gear(teeth, r, depth=.17):
    pts = []
    for i in range(teeth):
        for u, f in ((-.32, 1 - depth), (-.2, 1), (.2, 1), (.32, 1 - depth)):
            a = 2 * pi * (i + u) / teeth
            pts.append((r * f * sin(a), r * f * cos(a)))
    return pts[::-1]


def heart(k, n=22):
    pts = []
    for i in range(n):
        a = 2 * pi * i / n
        pts.append((k * sin(a) ** 3, k * (.8125 * cos(a) - .3125 * cos(2 * a) - .125 * cos(3 * a) - .0625 * cos(4 * a)) + .1 * k))
    return pts[::-1]


def crystal(p, h, r, pal, rz=0, rx=0, ry=0, n=6, tip=.3):
    """Sharp faceted shard rooted at p."""
    pts = [(0, 0), (r * .72, 0), (r, h * (.72 - tip * .4)), (r * .55, h * (1 - tip * .42)), (0, h)]

    def pos(t, a):
        q, y = pts[round(t * 4)]
        return (q * sin(a), y, q * cos(a))

    with at(p, rx, ry, rz):
        grid(4, n, pos, lambda t, a: shade(pal, pts[round(t * 4)][1] / h * .85 + .15 * cos(a - .6)), 12)


def boulder(p, size, pal, seed=1, n=11, k=7, rough=.24, ang=34, flat=0, tint=None):
    off = V((seed * 7.3, seed * 3.1, seed * 5.7))

    def pos(t, a):
        d = V((sin(pi * t) * sin(a), -cos(pi * t), sin(pi * t) * cos(a)))
        s = 1 + rough * noise.noise(d * 1.55 + off) * 1.7 + rough * .5 * noise.noise(d * 3.6 + off)
        # Broad planes read as cut stone instead of a lumpy ball.
        d = V([abs(c) ** .74 * (1 if c > 0 else -1) for c in d]) * .87
        y = min(d.y, 1 - flat) if flat else d.y
        return (d.x * s * size[0], y * s * size[1], d.z * s * size[2])

    def color(t, a):
        return shade(pal, .5 - .5 * cos(pi * t) + .22 * noise.noise(V((sin(a) * 2, t * 3, cos(a) * 2)) + off))

    with at(p, ry=seed * 1.3):
        grid(k, n, pos, tint or color, ang)


def cloud(p, k, pal="9fb6f0 d5e2ff ffffff", seed=1, wide=1):
    rng = random.Random(seed)
    puffs = [(0, .1, 0, .78), (-.72 * wide, -.05, .08, .58), (.74 * wide, -.03, .05, .6), (-.3, .42, -.12, .52), (.38, .36, .05, .48),
             (-1.2 * wide, -.2, 0, .36), (1.24 * wide, -.2, .1, .36)]
    lo = -.55
    with at(p, s=k):
        for x, y, z, r in puffs:
            r *= rng.uniform(.92, 1.08)

            def tint(t, a, y=y, r=r):
                return shade(pal, (y - r * cos(pi * t) - lo) / 1.35)
            ball((r, r * .86, r * .9), pal, (x, y, z), n=11 if r > .45 else 8, k=6 if r > .45 else 5, tint=tint)


class Shell:
    """Egg body. Angle 0 faces the viewer."""

    def __init__(self, cy=3.85, h=2.62, r=2.06, k=.17):
        self.cy, self.h, self.r, self.k = cy, h, r, k

    def rad(self, y):
        u = max(-1, min(1, (y - self.cy) / self.h))
        return self.r * sqrt(max(0, 1 - u * u)) * (1 - self.k * u)

    def pt(self, a, y, lift=0):
        r = self.rad(y)
        p = V((r * sin(a), y, r * cos(a)))
        return p + self.normal(a, y) * lift if lift else p

    def normal(self, a, y):
        e = .02
        slope = (self.rad(y + e) - self.rad(y - e)) / (2 * e)
        return V((sin(a), -slope, cos(a))).normalized()

    def frame(self, a, y, lift=0):
        z = self.normal(a, y)
        x = V((0, 1, 0)).cross(z).normalized()
        up = z.cross(x)
        m = Matrix((x, up, z)).transposed().to_4x4()
        return Matrix.Translation(self.pt(a, y, lift)) @ m

    def draw(self, paint, rows=22, n=34, puff=None, ang=75):
        def pos(t, a):
            y = self.cy - self.h * cos(pi * t)
            p = self.pt(a, y)
            if puff:
                p = p + self.normal(a, y) * puff(t, a) * min(1, 4 * sin(pi * t))
            return p

        def color(t, a):
            c = paint(t, a)
            shine = .3 * exp(-((t - .74) ** 2 * 140 + (cos(a + .42) - 1) ** 2 * 60))
            return c.lerp(V((255, 255, 255)), shine)
        if not puff:
            rows, n = less(rows, 16), less(n, 26)
        grid(rows, n, pos, color, ang)

    def line(self, pts, w, pal, lift=.03, thick=None, n=6, steps=8, loop=False, dense=4):
        """Trim along (angle, height) points on the surface."""
        qs = [V((p[0], p[1], 0)) for p in pts]
        m = len(qs)

        def key(t):
            if loop:
                x = (t % 1) * m
                i = int(x)
                u = x - i
                a, b, c, d = (qs[(i + j) % m] for j in (-1, 0, 1, 2))
            else:
                x = min(1, max(0, t)) * (m - 1)
                i = min(m - 2, int(x))
                u = x - i
                a, b, c, d = qs[max(0, i - 1)], qs[i], qs[i + 1], qs[min(m - 1, i + 2)]
            return b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))
        tube(lambda t: self.pt(key(t).x, key(t).y, lift), w, pal, thick or w * .8, n,
             max(steps, dense * m), lambda t: self.normal(key(t).x, key(t).y), loop)

    def straight(self, pts, w, pal, lift=.03, thick=None, n=6):
        for a, b in zip(pts, pts[1:]):
            self.line([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], w, pal, lift, thick, n, 4, dense=1)

    def band(self, y, w, pal, h=None, wave=0, freq=6, lift=.02, steps=28, n=5):
        h = h or w

        def pos(t, a):
            b = 2 * pi * t
            yy = y + wave * cos(freq * b) + h * sin(a)
            r = self.rad(yy) + lift + w * cos(a)
            return (r * sin(b), yy, r * cos(b))
        grid(steps if freq * wave > .5 else less(steps, 16), less(n, 4), pos, lambda t, a: shade(pal, .5 + .36 * sin(a) + .12 * cos(a)), 80, True)

    @contextmanager
    def on(self, a, y, lift=0, rz=0, s=1):
        with at(m=self.frame(a, y, lift), rz=rz, s=s):
            yield

    def stud(self, a, y, r, pal=GOLD, n=8, k=5, flat=.6, lift=0):
        with self.on(a, y, lift):
            ball((r, r, r * flat), pal, n=n, k=k)


def leaf(length, w, pal, thick=.1, bend=.2, n=6, steps=7):
    """Blade along +Y from the current origin, bowed toward +Z."""
    tube(lambda t: (0, length * t, bend * sin(pi * t * .8)), lambda t: w * max(0, sin(pi * t ** .8)) ** .72,
         pal, thick, n, steps, tint=lambda t, a: shade(pal, .12 + .72 * t + .16 * sin(a)))


def coin(p, r, pal=GOLD, rx=0, ry=0, rz=0, n=11):
    """Flat coin lying on XZ with a raised rim."""
    with at(p, rx, ry, rz):
        lathe([(r, -.06), (r, .05), (r * .82, .085), (r * .74, .045)], pal, n, 30)


PACK = [i for i in range(35, 127) if i != 92]


def pack(data, index):
    """Printable base-91 text: per vertex xyz (2 chars each), normal and colour (1 each); 2 chars per index."""
    points = [data[i::9] for i in range(3)]
    low = [min(p) for p in points]
    span = max(max(p) - q for p, q in zip(points, low)) or 1
    text = []

    def two(v):
        text.append(chr(PACK[v // 91]) + chr(PACK[v % 91]))
    for i in range(0, len(data), 9):
        for k in range(3):
            two(round((data[i + k] - low[k]) * 8280 / span))
        for c in data[i + 3:i + 6]:
            text.append(chr(PACK[round((c + 1000) * .045)]))
        for c in data[i + 6:i + 9]:
            text.append(chr(PACK[round(c * 90 / 255)]))
    verts = "".join(text)
    text.clear()
    assert len(data) // 9 <= 8281, "Too many vertices in one group"
    for i in index:
        two(i - 1)
    return {"low": low, "span": span, "v": verts, "i": "".join(text)}


def finish(name):
    result = {}
    total = 0
    for label, pieces in groups.items():
        data, index = [], []
        for vs, fs, cs, ang in pieces:
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(vs, [], fs)
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bad = [e for e in bm.edges if not e.is_manifold]
            assert not bad, f"{name} {label}: open piece, {len(bad)} edges"
            # Signed volume keeps every closed piece facing outward.
            if bm.calc_volume(signed=True) < 0:
                bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
            bmesh.ops.triangulate(bm, faces=list(bm.faces))
            bm.normal_update()
            bm.verts.ensure_lookup_table()
            cut = cos(ang * pi / 180)
            seen = {}
            for f in bm.faces:
                if f.calc_area() < 1e-7:
                    continue
                for v in f.verts:
                    nrm = V()
                    for g in v.link_faces:
                        if g.normal.dot(f.normal) >= cut:
                            nrm += g.normal * g.calc_area()
                    nrm = nrm.normalized() if nrm.length > 1e-9 else f.normal
                    q = tuple(round(c * 50) * 20 for c in nrm)
                    key = (v.index, q)
                    if key not in seen:
                        c = cs[v.index]
                        data += [round(x * 1000) for x in v.co] + list(q) + [max(0, min(255, round(x))) for x in c]
                        seen[key] = len(data) // 9
                    index.append(seen[key])
            bm.free()
            bpy.data.meshes.remove(mesh)
        result[label] = [data, index]
        total += len(index) // 3
    raw = json.dumps({k: pack(*v) for k, v in result.items()}, separators=(",", ":"))
    sizes = {k: len(v[1]) // 3 for k, v in result.items()}
    # Import.py stores at most two StringValues per design.
    if len(raw) <= 399998:
        (out / (name + "Study.json")).write_text(raw)
    else:
        raise SystemExit(f"{name} is too large {len(raw)}")
    print(f"{name}: {total} triangles, {len(raw)} chars, {sizes}")
    groups.clear()
    return result


def preview(data, target, size=(760, 640)):
    """Quick vertex-colour render of one export. Not a review capture."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    turn = Matrix.Rotation(pi / 2, 4, "X")
    for label, (d, idx) in data.items():
        n = len(d) // 9
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata([[c / 1000 for c in d[i * 9:i * 9 + 3]] for i in range(n)], [],
                         [[j - 1 for j in idx[i:i + 3]] for i in range(0, len(idx), 3)])
        attr = mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        for i in range(n):
            attr.data[i].color = [(c / 255) ** 2.2 for c in d[i * 9 + 6:i * 9 + 9]] + [1]
        for p in mesh.polygons:
            p.use_smooth = True
        mesh.normals_split_custom_set_from_vertices([V(d[i * 9 + 3:i * 9 + 6]).normalized() for i in range(n)])
        ob = bpy.data.objects.new(label, mesh)
        ob.matrix_world = turn
        mat = bpy.data.materials.new(label)
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        col = nodes.new("ShaderNodeVertexColor")
        col.layer_name = "Col"
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        end = nodes.new("ShaderNodeOutputMaterial")
        links.new(col.outputs[0], bsdf.inputs["Base Color"])
        links.new(col.outputs[0], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = .75 if label in ("Ice", "Glow") else .15
        bsdf.inputs["Roughness"].default_value = .38
        links.new(bsdf.outputs[0], end.inputs[0])
        mesh.materials.append(mat)
        scene.collection.objects.link(ob)
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (.16, .24, .5, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = .9
    scene.world = world
    for rot, power in (((.7, .25, .5), 3.2), ((1.1, -.3, -.9), 1.2)):
        sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
        sun.data.energy = power
        sun.rotation_euler = rot
        scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.location = (2, -24, 9.8)
    cam.rotation_euler = (V((0, 0, 3.35)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 62
    scene.collection.objects.link(cam)
    scene.camera = cam
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.image_settings.file_format = "JPEG"
    scene.render.filepath = str(target)
    bpy.ops.render.render(write_still=True)
