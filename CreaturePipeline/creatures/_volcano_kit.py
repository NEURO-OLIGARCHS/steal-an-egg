"""Sculpting helpers for the Volcanic Ascent roster and the Gilded Vault replacements.

Adds soft-box masses, swept limbs, bevelled tiles, expressive layered eyes and two-tone flames to forms.Shapes.
Authoring frame: x lateral, f forward, z up. pair=True mirrors a form across x (and onto the "_R" twin of an "_L" bone).
"""
from math import cos, pi, radians, sin

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from generators.blocks import Builder, P, rot_matrix
from generators.forms import Shapes


def spow(v, e):
    return abs(v) ** e * (1 if v >= 0 else -1)


def curve(points, steps):
    """Catmull-Rom through tuples of any dimension."""
    if steps <= 1:
        return [tuple(p) for p in points]
    pts = [points[0], *points, points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        a, b, c, d = pts[i - 1:i + 3]
        for s in range(steps):
            t = s / steps
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - w) * t * t
                                   + (3 * q - p - 3 * r + w) * t ** 3) for p, q, r, w in zip(a, b, c, d)))
    out.append(tuple(points[-1]))
    return out


def oval(w, h, e=.8, n=14, turn=.5):
    return [(w * spow(cos(2 * pi * (i + turn) / n), e), h * spow(sin(2 * pi * (i + turn) / n), e)) for i in range(n)]


def basis(normal, up=(0, 0, 1), turn=0):
    """side, up, normal. A forward normal gives side = +x."""
    n = Vector(normal).normalized()
    s = n.cross(Vector(up))
    if s.length < 1e-4:
        s = Vector((1, 0, 0))
    s.normalize()
    u = s.cross(n).normalized()
    a = radians(turn)
    return s * cos(a) + u * sin(a), u * cos(a) - s * sin(a), n


def spin(v, rot):
    """Rotate an authoring vector by (pitch, roll, yaw) with the same meaning as Builder.box."""
    q = rot_matrix(*rot).to_3x3() @ P(*v)
    return Vector((q.x, -q.y, q.z))


class Art(Shapes):
    def __init__(self, builder):
        super().__init__(builder)
        self.shells = []

    def mesh(self, bone, verts, faces, slots, pair=False, jitter=.03, drop=0):
        """Like Forms.mesh. The last drop faces only close the form for normals and are not kept."""
        bm = bmesh.new()
        vs = [bm.verts.new(P(*v)) for v in verts]
        index = self.b.slots.index
        for face, slot in zip(faces, slots):
            bm.faces.new([vs[i] for i in face]).material_index = index(slot)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if drop:
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=bm.faces[-drop:], context="FACES_ONLY")
        used = [f.material_index for f in bm.faces]
        twin = bone[:-2] + "_R" if bone.endswith("_L") else bone
        if not drop and len(faces) > 24:
            for part, sx in ((bone, 1), (twin, -1)) if pair else ((bone, 1),):
                pts = [Vector((v.co.x * sx, v.co.y, v.co.z)) for v in vs]
                self.shells.append((part, pts, [tuple(f) for f in faces]))
        self.b._commit(bm, bone, slots[0], jitter, pair)
        for key in {bone, twin} if pair else {bone}:
            count = 2 if pair and twin == bone else 1
            layer = self.b.bm[key].faces
            for f, m in zip(layer[:][-len(used) * count:], used * count):
                f.material_index = m

    def place(self, make, bone, at, rot=(0, 0, 0), scale=1.0, seed=5):
        """Sculpt a reusable piece around its own origin with make(art), then set it into bone."""
        kit = Builder(self.b.slots, seed)
        art = Art(kit)
        make(art)
        m = Matrix.Translation(P(*at)) @ rot_matrix(*rot) @ Matrix.Diagonal((scale, scale, scale, 1))
        target = self.b._bmesh(bone)
        jit = target.faces.layers.float["jit"]
        for bm in kit.bm.values():
            own = bm.faces.layers.float["jit"]
            vmap = {v: target.verts.new(m @ v.co) for v in bm.verts}
            for f in bm.faces:
                g = target.faces.new([vmap[v] for v in f.verts])
                g.material_index, g[jit] = f.material_index, f[own]
            bm.free()
        self.shells += [(bone, [m @ q for q in pts], fs) for _, pts, fs in art.shells]

    def lower(self, drop):
        """Sink the torso and head onto shorter legs."""
        for part, bm in self.b.bm.items():
            if not part.startswith("Leg_"):
                for v in bm.verts:
                    v.co.z -= drop
        self.shells = [(part, pts if part.startswith("Leg_") else [q - Vector((0, 0, drop)) for q in pts], fs) for part, pts, fs in self.shells]

    def finish(self):
        """Remove faces buried inside another closed form of the same rigid section."""
        ray = Vector((.137, .281, .95)).normalized()
        still = lambda part: "Body" if part == "Head" else part

        def inside(tree, q):
            hits, at = 0, q.copy()
            while hits < 24:
                hit = tree.ray_cast(at, ray)[0]
                if hit is None:
                    break
                hits += 1
                at = hit + ray * 1e-4
            return hits % 2 == 1
        gone = 0
        for part, bm in self.b.bm.items():
            shells = [([min(q[i] for q in pts) for i in range(3)], [max(q[i] for q in pts) for i in range(3)], BVHTree.FromPolygons(pts, fs))
                      for name, pts, fs in self.shells if still(name) == still(part)]
            dead = []
            bm.normal_update()
            for f in bm.faces:
                pts = [v.co + f.normal * .012 for v in f.verts] + [f.calc_center_median() + f.normal * .012]
                pts = [p.lerp(pts[-1], .02) for p in pts]
                for low, high, tree in shells:
                    if all(low[i] < q[i] < high[i] for q in pts for i in range(3)) and all(inside(tree, q) for q in pts):
                        dead.append(f)
                        break
            gone += sum(len(f.verts) - 2 for f in dead)
            bmesh.ops.delete(bm, geom=dead, context="FACES")
        print("CULLED", gone)

    def blob(self, bone, c, r, slot, pair=False, e=.62, n=16, k=9, rot=(0, 0, 0), paint=None, taper=(0, 0), lean=0):
        """Soft box (superellipsoid). e: 1 = ball, .4 = crate. paint(x, f, z in -1..1) may recolour a face."""
        ev, eh = e if isinstance(e, tuple) else (e, e)
        unit = [(0, 0, -1)]
        for j in range(1, k):
            a = pi * j / k
            w, z = spow(sin(a), ev), -spow(cos(a), ev)
            for i in range(n):
                t = 2 * pi * (i + .5) / n
                unit.append((w * spow(cos(t), eh), w * spow(sin(t), eh), z))
        unit.append((0, 0, 1))
        fs = []
        for i in range(n):
            j = (i + 1) % n
            fs.append((0, 1 + j, 1 + i))
            for m in range(k - 2):
                a, b = 1 + m * n + i, 1 + m * n + j
                fs.append((a, b, b + n, a + n))
            fs.append((1 + (k - 2) * n + i, 1 + (k - 2) * n + j, len(unit) - 1))
        vs = [Vector(c) + spin((x * r[0] * (1 + taper[0] * z), y * r[1] * (1 + taper[1] * z) + lean * z, z * r[2]), rot)
              for x, y, z in unit]
        cs = []
        for f in fs:
            q = [sum(unit[i][m] for i in f) / len(f) for m in range(3)]
            cs.append((paint and paint(*q)) or slot)
        self.mesh(bone, vs, fs, cs, pair)

    def sweep(self, bone, path, radii, slot, pair=False, e=1, n=10, up=(0, 0, 1), paint=None, ends=(1, 1), steps=1):
        """Smooth limb along path. radii = (side, up) or scalars. paint(t, side, up) may recolour a face."""
        rad = [(r, r) if not isinstance(r, tuple) else r for r in radii]
        pts = [Vector(p) for p in curve(path, steps)]
        rad = [(max(.012, a), max(.012, b)) for a, b in curve(rad, steps)]
        rings = []
        side = None
        for j, c in enumerate(pts):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(0, j - 1)]).normalized()
            if side is None:
                side = d.cross(Vector(up))
                if side.length < 1e-3:
                    side = Vector((1, 0, 0))
            side = (side - d * d.dot(side)).normalized()
            rings.append((c, side.copy(), side.cross(d).normalized(), *rad[j], j / (len(pts) - 1), d))
        for at, sign in ((0, -1), (-1, 1)):
            c, s, u, a, b, t, d = rings[at]
            if ends[at] and min(a, b) > .08:
                extra = (c + d * sign * min(a, b) * .5 * ends[at], s, u, a * .6, b * .6, t, d)
                rings.insert(0, extra) if at == 0 else rings.append(extra)
        vs, fs, cs = [], [], []
        for j, (c, s, u, a, b, t, d) in enumerate(rings):
            for i in range(n):
                q = 2 * pi * (i + .5) / n
                vs.append(c + s * a * spow(cos(q), e) + u * b * spow(sin(q), e))
            if j:
                for i in range(n):
                    k, m = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((k, m, m + n, k + n))
                    q = 2 * pi * (i + 1) / n
                    cs.append((paint and paint((t + rings[j - 1][5]) / 2, cos(q), sin(q))) or slot)
        fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
        cs += [cs[0] if not paint else paint(0, 0, 0) or slot, cs[-1] if not paint else paint(1, 0, 0) or slot]
        self.mesh(bone, vs, fs, cs, pair)

    def tile(self, bone, c, normal, outline, thick, slot, rim=None, inset=.12, wall=0, up=(0, 0, 1), turn=0, pair=False,
             dome=0, jitter=.03, skirt=None):
        """Bevelled plaque from a 2D outline (side, up). wall sinks a skirt below c so it seats on curved skin."""
        s, u, n = basis(normal, up, turn)
        c = Vector(c)
        k = len(outline)
        mx, my = sum(p[0] for p in outline) / k, sum(p[1] for p in outline) / k
        rings = ([(1, -wall)] if wall else []) + [(1, 0 if wall else 0), (1 - inset, thick)]
        vs = [c + s * (mx + (x - mx) * q) + u * (my + (y - my) * q) + n * h for q, h in rings for x, y in outline]
        fs = [((j - 1) * k + i, (j - 1) * k + (i + 1) % k, j * k + (i + 1) % k, j * k + i)
              for j in range(1, len(rings)) for i in range(k)]
        cs = [rim or slot] * len(fs)
        if wall and skirt:
            cs[:k] = [skirt] * k
        top = (len(rings) - 1) * k
        if dome:
            vs.append(c + s * mx + u * my + n * (thick + dome))
            fs += [(top + i, top + (i + 1) % k, len(vs) - 1) for i in range(k)]
            cs += [slot] * k
        else:
            fs.append(tuple(range(top, top + k)))
            cs.append(slot)
        fs.append(tuple(range(k - 1, -1, -1)))
        cs.append(rim or slot)
        self.mesh(bone, vs, fs, cs, pair, jitter, 1)

    def eyes(self, bone, c, normal, w, h, iris=("iris", "iris_light"), skin="coat", lid=.55, slope=.25, look=(0, -.04),
             tilt=0, up=(0, 0, 1), pupil=(.3, .46), iris_size=(.62, .74), rim="ink", white="eye", e=.8, n=14, sides=(1, -1),
             low=None, spark="spark", winks=None):
        """Big layered eyes: rim, white, two-tone iris, pupil, two sparks and an expressive upper (and lower) lid.
        c and normal describe the +x eye. slope > 0 is stern, < 0 is gentle. lid is the cut height in -1..1."""
        for sx in sides:
            cc = Vector((c[0] * sx, c[1], c[2]))
            nn = (normal[0] * sx, normal[1], normal[2])
            turn = tilt * sx
            s, u, d = basis(nn, up, turn)
            q = min(w, h) * .085
            lx, ly = look[0] * w, look[1] * h

            def layer(x, y, a, b, level, slot, ee=e, count=n):
                self.tile(bone, cc + s * x + u * y + d * (q * level - q), nn, oval(a, b, ee, count), q * 1.15, slot,
                          inset=.09, up=up, turn=turn, jitter=0)
            self.tile(bone, cc - d * q * .2, nn, oval(w * 1.16, h * 1.14, e, n), q * 1.1, rim, inset=.05, wall=w * .45, up=up, turn=turn, jitter=0, skirt=skin)
            layer(0, 0, w, h, 2, white)
            layer(lx, ly, w * iris_size[0], h * iris_size[1], 3, iris[0])
            layer(lx, ly - h * iris_size[1] * .5, w * iris_size[0] * .7, h * iris_size[1] * .36, 4, iris[1], .9, min(10, n - 2))
            layer(lx, ly + h * .03, w * pupil[0], h * pupil[1], 4.6, "ink", .9, min(10, n - 2))
            layer(lx - w * .24, ly + h * .33, w * .2, h * .2, 5.5, spark, .9, 8)
            layer(lx + w * .25, ly - h * .3, w * .095, h * .095, 5.5, spark, .9, 5)
            for cut, sl, sign in ((lid, slope, 1), (low[0], low[1], -1)) if low else ((lid, slope, 1),):
                if cut is None:
                    continue
                ring = oval(w * 1.24, h * 1.22, e, n + 6)
                keep = []
                line = lambda x: h * (cut + sl * (x / w) * sx)
                for a, b in zip(ring, ring[1:] + ring[:1]):
                    fa, fb = (a[1] - line(a[0])) * sign, (b[1] - line(b[0])) * sign
                    if fa >= 0:
                        keep.append(a)
                    if fa * fb < 0:
                        t = fa / (fa - fb)
                        keep.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                if len(keep) > 2:
                    self.tile(bone, cc + d * q * 2.4, nn, keep, q * 3.1, skin, inset=.14, wall=w * .45 + q * 2.4, up=up, turn=turn)

    def flame(self, bone, base, tip, width, side, slots, bend=.35, thick=.3, pair=False, inner=.7, seg=2, profile=None):
        """Licking tongue of fire. side = the flat width direction; slots = (outer, inner). Reads from both faces."""
        b, t = Vector(base), Vector(tip)
        d = t - b
        s = Vector(side)
        s = (s - d.normalized() * d.normalized().dot(s)).normalized()
        n = d.normalized().cross(s)
        prof = profile or (.62, 1, .86, .46, .02)
        sway = (0, -.12, .02, .16, .42)
        for k, slot in enumerate(slots):
            q = inner ** k
            path = [tuple(b + d * (i / 4) * (q if k else 1) + s * sway[i] * bend * width * 2 * q) for i in range(5)]
            self.sweep(bone, path, [(width * .5 * p * q, thick * .5 * (p if i < 4 else .1) * (1 + .42 * k)) for i, p in enumerate(prof)],
                       slot, pair, 1, 4, tuple(n), ends=(0, 0), steps=seg)

    def horn(self, bone, path, r, slots, pair=False, n=8, steps=2, flat=1.0, ends=(0, 0), tip=.02):
        """Tapered curved horn, claw or tooth. slots = tones from root to tip."""
        k = len(path) - 1
        rad = [(r * (1 - i / k) ** .8 + tip, (r * (1 - i / k) ** .8 + tip) * flat) for i in range(k + 1)]
        tones = len(slots)
        self.sweep(bone, path, rad, slots[0], pair, 1, n, paint=lambda t, *_: slots[min(tones - 1, int(t * tones))], ends=ends, steps=steps)

    def drill(self, bone, base, tip, r, slots, pair=False, flutes=3, turns=1.1, k=9, depth=.32, belly=.18):
        """Twisted fluted cone. slots = (ridge, groove, point). Closed, so it also culls what it covers."""
        a, b = Vector(base), Vector(tip)
        s, u, w = basis(b - a, (0, 1, .01) if abs((b - a).normalized().z) > .9 else (0, 0, 1))
        n = flutes * 2
        vs, fs, cs = [], [], []
        for j in range(k + 1):
            t = j / k
            q = r * ((1 - t) ** .85 + belly * sin(pi * t))
            for i in range(n):
                h = 2 * pi * (i / n + turns * t)
                z = q * (1 if i % 2 == 0 else 1 - depth) + .015
                vs.append(a.lerp(b, t) + (s * cos(h) + u * sin(h)) * z)
                if j:
                    m, o = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((m, o, o + n, m + n))
                    cs.append(slots[2] if j > k - 2 else slots[i % 2])
        fs += [tuple(range(n)), tuple(range(k * n, (k + 1) * n))]
        self.mesh(bone, vs, fs, cs + [slots[0], slots[2]], pair)

    def band(self, bone, mass, face, points, r, slot, pair=False, lift=0, n=5, taper=True, flat=.6, steps=1):
        """Raised line that hugs a blob mass. points are the two free coordinates of skin(face)."""
        at = [skin(mass, face, x, y, lift) for x, y in curve(points, steps)]
        k = len(at) - 1
        rad = [(r * (.35 if taper and i in (0, k) else 1), r * flat * (.35 if taper and i in (0, k) else 1)) for i in range(k + 1)]
        self.sweep(bone, [p for p, _ in at], rad, slot, pair, 1, n, tuple(at[k // 2][1]), ends=(0, 0))

    def rock(self, bone, c, r, slot, pair=False, n=7, k=5, rot=(0, 0, 0), rough=.16, seed=1, paint=None):
        """Chipped faceted boulder."""
        import random
        rng = random.Random(seed)
        unit = [Vector((0, 0, -1))]
        for j in range(1, k):
            a = pi * j / k
            for i in range(n):
                t = 2 * pi * (i + .5 * (j % 2)) / n
                q = 1 + rng.uniform(-rough, rough)
                unit.append(Vector((sin(a) ** .8 * cos(t), sin(a) ** .8 * sin(t), -spow(cos(a), .8))) * q)
        unit.append(Vector((0, 0, 1)))
        fs = []
        for i in range(n):
            j = (i + 1) % n
            fs.append((0, 1 + j, 1 + i))
            for m in range(k - 2):
                a, b = 1 + m * n + i, 1 + m * n + j
                fs.append((a, b, b + n, a + n))
            fs.append((1 + (k - 2) * n + i, 1 + (k - 2) * n + j, len(unit) - 1))
        vs = [Vector(c) + spin((v.x * r[0], v.y * r[1], v.z * r[2]), rot) for v in unit]
        cs = [(paint and paint(*(sum((unit[i] for i in f), Vector()) / len(f)))) or slot for f in fs]
        self.mesh(bone, vs, fs, cs, pair)

    def column(self, bone, base, top, r, slot, cap=None, n=6, pair=False, chip=.12, spin_=0):
        """Hexagonal basalt column with a chamfered crown."""
        a, b = Vector(base), Vector(top)
        d = b - a
        s, u, w = basis(d, (0, 1, .01), spin_)
        vs, fs, cs = [], [], []
        for at, q in ((a, 1), (b - w * chip * r * 1.4, 1), (b, 1 - chip * 1.5)):
            vs += [at + (s * cos(2 * pi * i / n) + u * sin(2 * pi * i / n)) * r * q for i in range(n)]
        for j in (0, 1):
            for i in range(n):
                k, m = j * n + i, j * n + (i + 1) % n
                fs.append((k, m, m + n, k + n))
                cs.append((cap or slot) if j else slot)
        fs += [tuple(range(n)), tuple(range(2 * n, 3 * n))]
        cs += [slot, cap or slot]
        self.mesh(bone, vs, fs, cs, pair, .07)


def skin(mass, face, a, b, lift=0):
    """Point and outward normal on an unrotated blob mass=(centre, radii, e).
    face: "f" takes (x, z), "b" the same on the back, "t" takes (x, f), "u" the underside, "s" takes (f, z) on +x."""
    c, r, e = mass
    ev, eh = e if isinstance(e, tuple) else (e, e)
    p, q = 2 / eh, 2 / ev
    axes = {"f": (0, 2, 1, 1), "b": (0, 2, 1, -1), "t": (0, 1, 2, 1), "u": (0, 1, 2, -1), "s": (1, 2, 0, 1)}
    i, j, k, sign = axes[face]
    v = [0, 0, 0]
    v[i] = max(-.98, min(.98, (a - c[i]) / r[i]))
    v[j] = max(-.98, min(.98, (b - c[j]) / r[j]))
    if k == 2:
        v[2] = max(0, 1 - (abs(v[0]) ** p + abs(v[1]) ** p) ** (q / p)) ** (1 / q)
    else:
        flat = max(0, 1 - abs(v[2]) ** q) ** (p / q)
        other = v[0] if k == 1 else v[1]
        v[k] = max(0, flat - abs(other) ** p) ** (1 / p)
    v[k] *= sign
    g = max(1e-6, abs(v[0]) ** p + abs(v[1]) ** p)
    k1 = g ** (q / p - 1)
    n = Vector((k1 * spow(v[0], p - 1) / r[0], k1 * spow(v[1], p - 1) / r[1], spow(v[2], q - 1) / r[2]))
    n = n.normalized() if n.length > 1e-6 else Vector((0, sign, 0))
    return Vector([c[m] + v[m] * r[m] for m in range(3)]) + n * lift, n


def wrap(mass, f, angle, lift=0):
    """Point and normal on a blob mass around its forward axis at depth f. angle 0 = +x side, 90 = top; degrees."""
    c, r, e = mass
    p = 2 / e
    y = max(-.97, min(.97, (f - c[1]) / r[1]))
    d = (cos(radians(angle)), sin(radians(angle)))
    t = ((1 - abs(y) ** p) / (abs(d[0] / r[0]) ** p + abs(d[1] / r[2]) ** p)) ** (1 / p)
    v = (d[0] * t / r[0], y, d[1] * t / r[2])
    n = Vector([spow(v[i], p - 1) / r[i] for i in range(3)]).normalized()
    return Vector((c[0] + v[0] * r[0], c[1] + y * r[1], c[2] + v[2] * r[2])) + n * lift, n
