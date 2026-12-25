"""Soft toy-like forms shared by the early biome pets. Private to the species that import it.

Authoring frame: x lateral, f forward, z up. Every point is an (x, f, z) tuple. pair=True mirrors "_L" onto "_R".
"""
import math
import random

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from generators.blocks import P, rot_matrix
from generators.forms import Shapes


def basis(normal, up=(0, 0, 1)):
    """side, up, normal. A plate that faces forward gets side = +x."""
    n = Vector(normal).normalized()
    side = n.cross(Vector(up))
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    return side, side.cross(n).normalized(), n


def flip(point, sign):
    return (point[0] * sign, point[1], point[2])


class Kit(Shapes):
    def __init__(self, builder):
        super().__init__(builder)
        self.rng = random.Random(7)
        self.trees = {}

    # ---------- mesh plumbing ----------
    def put(self, bone, verts, faces, slots, pair=False, ref=None, jitter=.02):
        """Commit a mesh with one slot per face. ref is an inner point that orients an open shell."""
        kit = self.b
        bm = bmesh.new()
        vs = [bm.verts.new(P(*v)) for v in verts]
        for face, slot in zip(faces, slots):
            loop = []
            for i in face:
                if vs[i] not in loop:
                    loop.append(vs[i])
            if len(loop) > 2:
                try:
                    bm.faces.new(loop).material_index = kit.slots.index(slot)
                except ValueError:
                    continue
        if ref is None:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        else:
            origin = P(*ref)
            bm.normal_update()
            if sum(f.normal.dot(f.calc_center_median() - origin) * f.calc_area() for f in bm.faces) < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        shade = 1 + kit.rng.uniform(-jitter, jitter)
        twin = bone[:-2] + "_R" if bone.endswith("_L") else bone
        for name, sx in ((bone, 1), (twin, -1)) if pair else ((bone, 1),):
            out = kit._bmesh(name)
            layer = out.faces.layers.float["jit"]
            made = {v: out.verts.new((v.co.x * sx, v.co.y, v.co.z)) for v in bm.verts}
            for f in bm.faces:
                loop = [made[v] for v in f.verts]
                new = out.faces.new(loop if sx > 0 else loop[::-1])
                new.material_index = f.material_index
                new[layer] = shade
        kit.shape_count += 1
        bm.free()

    def cast(self, bone, origin, direction):
        """First surface point and outward normal of what is already modelled on a bone."""
        bm = self.b.bm[bone]
        key = (bone, len(bm.faces))
        if key not in self.trees:
            bm.normal_update()
            self.trees[key] = BVHTree.FromBMesh(bm)
        hit, normal, *_ = self.trees[key].ray_cast(P(*origin), P(*direction).normalized())
        if hit is None:
            return None, None
        return Vector((hit.x, -hit.y, hit.z)), Vector((normal.x, -normal.y, normal.z))

    def front(self, bone, x, z, lift=0):
        p, n = self.cast(bone, (x, 30, z), (0, -1, 0))
        return p + n * lift, n

    # ---------- solids ----------
    def soft(self, bone, c, r, slot, e=2.8, s=4, rot=(0, 0, 0), pair=False, paint=None, warp=None, jitter=.02):
        """Rounded block. e = 2 is an ellipsoid, 4 and more a cushion. s = quads per edge.
        paint(x, f, z) and warp(x, f, z) get unit coordinates."""
        turn = rot_matrix(*rot).to_3x3()
        index, unit, verts, faces, cols = {}, [], [], [], []

        def vert(key):
            if key not in index:
                p = [math.tan((2 * t / s - 1) * math.pi / 4) for t in key]
                size = sum(abs(a) ** e for a in p) ** (1 / e)
                u = tuple(a / size for a in p)
                index[key] = len(verts)
                unit.append(u)
                w = warp(*u) if warp else u
                q = turn @ Vector((w[0] * r[0], -w[1] * r[1], w[2] * r[2]))
                verts.append((c[0] + q.x, c[1] - q.y, c[2] + q.z))
            return index[key]

        for axis in range(3):
            for side in (0, s):
                for i in range(s):
                    for j in range(s):
                        quad = []
                        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            key = [a, b]
                            key.insert(axis, side)
                            quad.append(vert(tuple(key)))
                        faces.append(quad)
                        mid = [sum(unit[q][m] for q in quad) / 4 for m in range(3)]
                        cols.append((paint(*mid) if paint else None) or slot)
        self.put(bone, verts, faces, cols, pair, jitter=jitter)

    def bx(self, bone, c, size, slot, bevel=.09, rot=(0, 0, 0), pair=False, jitter=.025):
        self.b.box(bone, P(*c), size, rot=rot, bevel=min(bevel, min(size) * .4), slot=slot, mirror=pair, jitter=jitter)

    def cone(self, bone, a, c, w0, w1, slot, sides=6, pair=False, twist=0):
        self.b.spike(bone, P(*a), P(*c), width=w0, tip_width=w1, sides=sides, slot=slot, mirror=pair, twist=twist, jitter=.02)

    def pom(self, bone, c, r, slots, pair=False, s=3, bump=.13):
        """Fluffy pompom: a ball with tufted, two-tone cells."""
        rng = random.Random(int(abs(c[0] * 91 + c[1] * 37 + c[2] * 53) * 10))
        jag = {}

        def warp(x, f, z):
            key = (round(x, 2), round(f, 2), round(z, 2))
            if key not in jag:
                jag[key] = 1 + rng.uniform(-bump, bump)
            q = jag[key]
            return x * q, f * q, z * q
        self.soft(bone, c, (r, r, r), slots[0], 2, s, pair=pair, warp=warp,
                  paint=lambda *_: slots[rng.randrange(len(slots))])

    def disc(self, bone, c, normal, w, h, slot, thick=.1, n=12, up=(0, 0, 1), clip=(-9, 9), chamfer=.12, sink=.08,
             pair=False, edge=None, shape=None, plain=False):
        """Elliptic button-like plate. clip cuts it horizontally in units of h. shape(angle) scales the radius.
        plain drops the chamfer ring."""
        s, u, m = basis(normal, up)
        c = Vector(c)
        vs = []
        for lift, k in ((-sink, 1), (thick, 1 - chamfer * .5)) if plain else ((-sink, 1), (thick * .55, 1), (thick, 1 - chamfer)):
            for i in range(n):
                a = 2 * math.pi * (i + .5) / n
                q = shape(a) if shape else 1
                v = min(max(math.sin(a) * q * k, clip[0] + 1 - k if clip[0] > -9 else -9), clip[1] - 1 + k if clip[1] < 9 else 9)
                vs.append(c + s * (w * math.cos(a) * q * k) + u * (h * v) + m * lift)
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(1 if plain else 2) for i in range(n)]
        cs = [edge or slot] * len(fs)
        self.put(bone, vs, fs + [tuple(range(len(vs) - n, len(vs)))], cs + [slot], pair, ref=c - m * 9)

    def decal(self, bone, c, normal, w, h, slot, lift=.07, n=12, up=(0, 0, 1), pair=False, shape=None, onto=None,
              rim=None, rings=(1, .9, .5), sink=.05):
        """Patch that hugs the surface below it. shape(angle) scales the radius, rim colours the outer band."""
        s, u, m = basis(normal, up)
        c, onto = Vector(c), onto or bone
        vs = []

        def drop(point, height):
            p, q = self.cast(onto, point + m * 6, -m)
            if p is None or (p - point).length > 1.6 * max(w, h) + .6:
                return point + m * height
            return p + (q + m).normalized() * height
        for j, k in enumerate(rings):
            for i in range(n):
                a = 2 * math.pi * (i + .5) / n
                q = (shape(a) if shape else 1) * k
                vs.append(drop(c + s * (w * math.cos(a) * q) + u * (h * math.sin(a) * q), -sink if j == 0 else lift))
        vs.append(drop(c, lift))
        fs, cs, last = [], [], (len(rings) - 1) * n
        for j in range(len(rings) - 1):
            for i in range(n):
                fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
                cs.append((rim or slot) if j == 0 else slot)
        fs += [(last + i, last + (i + 1) % n, len(vs) - 1) for i in range(n)]
        self.put(bone, vs, fs, cs + [slot] * n, pair, ref=c - m * 9)

    def cell(self, bone, points, normal, slot, lift=.12, edge=None, onto=None, pair=False, dome=.03, inset=.84, flat=False):
        """Raised polygonal scute or mud plate, given by its corner points near a surface. flat drops the sides."""
        m = Vector(normal).normalized()
        pts = [Vector(p) for p in points]
        mid = sum(pts, Vector()) / len(pts)
        n = len(pts)

        def drop(point, height):
            p, _ = self.cast(onto or bone, point + m * 5, -m)
            return (p if p is not None and (p - point).length < 2.2 else point) + m * height
        if flat:
            self.put(bone, [drop(p, lift) for p in pts] + [drop(mid, lift + dome)], [(i, (i + 1) % n, n) for i in range(n)],
                     [slot] * n, pair, ref=mid - m * 9)
            return
        vs = [drop(p, -.06) for p in pts] + [drop(mid.lerp(p, inset), lift) for p in pts] + [drop(mid, lift + dome)]
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
        self.put(bone, vs, fs, [edge or slot] * n + [slot] * n, pair, ref=mid - m * 9, jitter=.05)

    def shell(self, bone, point, nu, nt, slot_at, inner=.12, pair=False, ref=None):
        """Bell or hood. point(u, t) with u 0..1 from the closed top to the rim and t 0..1 around."""
        out = [[Vector(point(u / nu, t / nt)) for t in range(nt)] for u in range(nu + 1)]
        axis = [sum(ring, Vector()) / nt for ring in out]
        vs = [v for ring in out for v in ring]
        for ring, mid in zip(out, axis):
            vs += [v + (mid - v).normalized() * min(inner, (mid - v).length * .5) for v in ring]
        k = (nu + 1) * nt
        fs, cs = [tuple(range(nt)), tuple(range(k, k + nt))], [slot_at(0, 0, True), slot_at(0, 0, False)]
        for u in range(nu):
            for t in range(nt):
                a, b = u * nt + t, u * nt + (t + 1) % nt
                fs += [(a, b, b + nt, a + nt), (k + a, k + b, k + b + nt, k + a + nt)]
                cs += [slot_at(u, t, True), slot_at(u, t, False)]
        for t in range(nt):
            a, b = nu * nt + t, nu * nt + (t + 1) % nt
            fs.append((a, b, b + k, a + k))
            cs.append(slot_at(nu, t, True))
        self.put(bone, vs, fs, cs, pair)

    def crescent(self, bone, c, normal, r, slot, turn=0, bite=.62, lift=.07, n=9, up=(0, 0, 1), pair=False, onto=None, project=True, spread=128):
        """Moon sickle laid on a surface. turn rotates it, bite is how much of the disc is cut away."""
        s, u, m = basis(normal, up)
        c, vs = Vector(c), []
        for i in range(n + 1):
            a = math.radians(turn - spread + 2 * spread * i / n)
            d = s * math.cos(a) + u * math.sin(a)
            mid = s * math.cos(math.radians(turn)) + u * math.sin(math.radians(turn))
            thick = r * bite * max(.03, math.sin(math.pi * i / n) ** .8)
            for point, high in ((c + d * r, -.05), (c + d * r * .97, lift), (c + d * r * .97 - mid * thick, lift), (c + d * r * .95 - mid * thick, -.05)):
                p = self.cast(onto or bone, point + m * 5, -m)[0] if project else None
                vs.append((p if p is not None and (p - point).length < 1.8 * r + .5 else point) + m * high)
        fs = [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for i in range(n) for j in range(3)]
        self.put(bone, vs, fs, [slot] * len(fs), pair, ref=c - m * 9)

    # ---------- faces ----------
    def eye(self, bone, c, normal, w, h, iris="iris", low="iris_light", white=None, tilt=0, lid=None, lid_at=.25, look=(0, 0),
            pupil=(.46, .56), rim="ink", lash=None, signs=(1, -1), gaze=.68, n=12, under=None, stack=.82):
        """Layered cartoon eye on both sides. w and h are half sizes, tilt raises the outer corner."""
        for sign in signs:
            t = math.radians(tilt)
            up = (-math.sin(t) * sign, 0, math.cos(t))
            s, u, m = basis(flip(normal, sign), up)
            o = Vector(flip(c, sign))

            def layer(kw, kh, x, z, lift, slot, clip=(-9, 9), sides=10, thick=.06, plain=True):
                self.disc(bone, o + s * (x * w) + u * (z * h) + m * lift * stack, m, w * kw, h * kh, slot, thick, sides, up, clip, .1, .05, plain=plain)
            layer(1, 1, 0, 0, .04, rim, sides=n, thick=.08, plain=False)
            if white:
                layer(.86, .87, 0, 0, .11, white, sides=n)
            k = gaze if white else .86
            x, z = look[0], look[1]
            layer(k, k if not white else k * 1.05, x, z, .17, iris)
            if low:
                layer(k * .84, k * .84, x, z - .02, .215, low, (-9, -.28), 10, .05)
            layer(pupil[0], pupil[1], x, z + .03, .26, rim, thick=.05)
            layer(.23, .25, x - .24, z + .36, .33, "spark", sides=8, thick=.05)
            layer(.11, .12, x + .25, z - .36, .33, "spark", sides=6, thick=.05)
            if under:
                layer(1.06, 1.06, 0, 0, .36, under, (-9, -.72), 12, .07)
            if lid:
                layer(1.09, 1.09, 0, 0, .39, lid, (lid_at, 9), 12, .09, False)
                edge = o + u * (h * 1.09 * lid_at) + m * (.39 * stack + .04)
                wide = w * 1.02 * math.sqrt(max(.1, 1 - lid_at * lid_at))
                self.tube(bone, [edge - s * wide, edge - s * wide * .4 + m * .04, edge + s * wide * .4 + m * .04, edge + s * wide],
                          [.05, .08, .08, .05], [rim], 5)
            if lash:
                for q, size in ((.98, .42), (.72, .5), (.4, .46)):
                    a = q if sign > 0 else math.pi - q
                    base = o + s * (w * .98 * math.cos(a)) + u * (h * .98 * math.sin(a)) + m * .2
                    tip = base + (s * math.cos(a) + u * math.sin(a) * .75) * size * lash + m * .16
                    self.cone(bone, base, tip, .15, .03, rim, 4)

    def brow(self, bone, c, normal, w, thick, slot, tilt=0, signs=(1, -1), arch=.1, depth=.2, snap=True):
        """Tapered brow. Positive tilt = inner end down (angry). snap lays it on the forehead."""
        for sign in signs:
            s, u, m = basis(flip(normal, sign))
            t = math.radians(tilt) * sign
            d = s * math.cos(t) + u * math.sin(t)
            v = m.cross(d).normalized()
            v = v if v.z > 0 else -v
            o = Vector(flip(c, sign))
            path = [o - d * w + m * -.05, o - d * w * .35 + v * arch, o + d * w * .35 + v * arch, o + d * w + m * -.05]
            for i, p in enumerate(path if snap else ()):
                hit, _ = self.cast(bone, p + m * 1.5, -m)
                if hit is not None and (hit - p).length < 1.4:
                    path[i] = hit + m * thick * (.1 if i in (0, 3) else .45)
            thicks = [thick * (1.05 if sign > 0 else .55), thick * 1.15, thick * 1.15, thick * (.55 if sign > 0 else 1.05)]
            self.tube(bone, path, thicks, [slot], 6, flat=depth / thick if thick else 1)

    def crease(self, bone, points, r, slot, lift=.02, direction=(0, 1, 0), n=5, pair=False, onto=None, ends=.5):
        """Line drawn on the surface: smiles, seams, piping."""
        d = Vector(direction).normalized()
        path = []
        for p in points:
            hit, m = self.cast(onto or bone, Vector(p) + d * 6, -d)
            path.append(Vector(p) if hit is None else hit + m * lift)
        self.tube(bone, path, [r * (ends if i in (0, len(path) - 1) else 1) for i in range(len(path))], [slot], n, pair)

    # ---------- textiles ----------
    def stitches(self, bone, points, slot, direction=None, size=(.22, .075), gap=.16, across=False, pair=False, onto=None, lift=.05,
                 centre=None):
        """Raised thread dashes along a polyline. direction is the outward side, or centre an inner point."""
        pts = [Vector(p) for p in points]
        length, width = size
        step = length + gap
        travelled, target = 0, step * .5
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            while d.length and target <= travelled + d.length:
                mid = a + d * ((target - travelled) / d.length)
                out = Vector(direction) if direction else (mid - Vector(centre))
                out.normalize()
                hit, m = self.cast(onto or bone, mid + out * 5, -out)
                target += step
                if hit is None or (hit - mid).length > 1.5:
                    continue
                t = d.normalized()
                t = (t - m * t.dot(m)).normalized()
                v = m.cross(t)
                if across:
                    t, v = v, t
                o = hit + m * lift
                e, w = t * length * .5, v * width * .5
                low = m * (lift + .03)
                vs = [o - e - w - low, o - e + w - low, o + e + w - low, o + e - w - low,
                      o - e * .8 + m * width * .5, o + e * .8 + m * width * .5]
                fs = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]
                self.put(bone, vs, fs, [slot] * 4, pair, ref=o - m * 4)
            travelled += d.length

    def button(self, bone, c, normal, r, slot, hole="ink", rim=None, thread=None, thick=.16, holes=4, up=(0, 0, 1), n=12, pair=False):
        """Sewn button with a raised rim, holes and an optional thread cross."""
        s, u, m = basis(normal, up)
        c = Vector(c)
        self.disc(bone, c, m, r, r, rim or slot, thick, n, up, chamfer=.14, sink=.12, pair=pair)
        self.disc(bone, c + m * (thick + .01), m, r * .7, r * .7, slot, .05, n, up, chamfer=.1, sink=.04, pair=pair)
        spots = [(i * r * .25, j * r * .25) for i in (-1, 1) for j in (-1, 1)] if holes == 4 else [(-r * .3, 0), (r * .3, 0)]
        for x, z in spots:
            q = r * (.14 if holes == 4 else .17)
            self.disc(bone, c + s * x + u * z + m * (thick + .055), m, q, q * (1 if holes == 4 else 1.35), hole, .03, 6, up, sink=.02, pair=pair)
        if thread:
            for a, b in ((spots[0], spots[3]), (spots[1], spots[2])) if holes == 4 else ((spots[0], spots[1]),):
                p, q = (c + s * k[0] + u * k[1] + m * (thick + .1) for k in (a, b))
                self.tube(bone, [p, (p + q) / 2 + m * .05, q], [r * .07] * 3, [thread], 4, pair)

    def wound(self, bone, c, r, axis, slots, lat=(-90, 90), strands=8, n=18, ridge=.09, lift=0, pair=False, up=(0, 0, 1), arc=(0, 1)):
        """Corrugated yarn: strands wound around axis between two latitudes of an ellipsoid."""
        s, u, w = basis(axis, up)
        c = Vector(c)
        r = Vector(r) if hasattr(r, "__len__") else Vector((r, r, r))
        rows, half, closed = [], 2 * strands, arc == (0, 1)
        for j in range(half + 1):
            a = math.radians(lat[0] + (lat[1] - lat[0]) * j / half)
            k = 1 + lift + (ridge if j % 2 else 0)
            if j in (0, half) and lat != (-90, 90):
                k = 1 - .04
            ring = []
            for i in range(n if closed else n + 1):
                t = 2 * math.pi * (arc[0] + (arc[1] - arc[0]) * i / n)
                d = (s * math.cos(t) + u * math.sin(t)) * max(math.cos(a), .02) + w * math.sin(a)
                ring.append(c + Vector((d.x * r.x, d.y * r.y, d.z * r.z)) * k)
            rows.append(ring)
        count = len(rows[0])
        vs = [v for ring in rows for v in ring]
        fs, cs = [], []
        for j in range(half):
            for i in range(n):
                k = (i + 1) % count
                fs.append((j * count + i, j * count + k, (j + 1) * count + k, (j + 1) * count + i))
                cs.append(slots[(j // 2) % len(slots)])
        if lat == (-90, 90):
            fs += [tuple(range(count)), tuple(range(len(vs) - count, len(vs)))]
            cs += [slots[0], slots[(strands - 1) % len(slots)]]
        self.put(bone, vs, fs, cs, pair, ref=c)

    def drape(self, bone, onto, axis_z, f0, f1, a0, a1, nf, na, slot_at, lift=.1, hem=None, pair=False):
        """Cloth laid over a back. Angles in degrees, 0 = straight up. hem(i) lengthens single columns."""
        rows, ref = [], Vector((0, (f0 + f1) / 2, axis_z))
        for i in range(nf + 1):
            f = f0 + (f1 - f0) * i / nf
            row = []
            for j in range(na + 1):
                a = math.radians(a0 + (a1 - a0) * j / na)
                d = Vector((math.sin(a), 0, math.cos(a)))
                p, _ = self.cast(onto, Vector((0, f, axis_z)) + d * 9, -d)
                edge = i in (0, nf) or j in (0, na)
                p = p if p is not None else Vector((0, f, axis_z)) + d
                row.append((p + d * lift, p - d * .05, edge))
            rows.append(row)
        vs, fs, cs = [q[0] for row in rows for q in row], [], []
        w = na + 1
        for i in range(nf):
            for j in range(na):
                fs.append((i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1))
                cs.append(slot_at(i, j))
        loop = [(0, j) for j in range(na)] + [(i, na) for i in range(nf)] + [(nf, j) for j in range(na, 0, -1)] + [(i, 0) for i in range(nf, 0, -1)]
        base = len(vs)
        vs += [rows[i][j][1] for i, j in loop]
        for k, (i, j) in enumerate(loop):
            q = (k + 1) % len(loop)
            fs.append((i * w + j, loop[q][0] * w + loop[q][1], base + q, base + k))
            cs.append(slot_at(-1, -1))
        self.put(bone, vs, fs, cs, pair, ref=ref)
        return [[q[0] for q in row] for row in rows]

    def tassel(self, bone, top, length, r, slots, pair=False, down=(0, 0, -1)):
        """Knot, band and flared skirt. slots = (knot, thread, band)."""
        a, d = Vector(top), Vector(down).normalized()
        self.tube(bone, [a, a + d * r * .5, a + d * r, a + d * (r * 1.4), a + d * length],
                  [r * .3, r * .75, r * .5, r * .62, r * 1.05], [slots[0], slots[0], slots[2], slots[1]], 6, pair)

    def flower(self, bone, c, normal, r, slots, petals=6, up=(0, 0, 1), layers=1, lift=.5, core=.3, pair=False, width=.42):
        """Open blossom. slots = (petal, petal shade, core)."""
        s, u, m = basis(normal, up)
        c = Vector(c)
        for j in range(layers):
            q, high = r * (1 - .3 * j), lift + .45 * j
            for i in range(petals):
                a = 2 * math.pi * (i + .5 * j) / petals
                d = s * math.cos(a) + u * math.sin(a)
                self.leaf(bone, c + d * r * .12, c + d * q + m * r * high, r * width * (1 - .15 * j), m - d * .4,
                          (slots[0], slots[1], slots[1]), r * .08, pair, .58)
        self.soft(bone, c + m * r * .16, (r * core,) * 3, slots[2], 2, 2, pair=pair)

    def on(self, bone, c, d, lift=0):
        """Outermost surface point seen from direction d, looking at c."""
        d = Vector(d).normalized()
        p, n = self.cast(bone, Vector(c) + d * 12, -d)
        if p is None:
            return Vector(c) + d, d
        return p + n * lift, n

    def band(self, bone, c, axis, slot, width=.3, lift=.1, n=18, onto=None, up=(0, 0, 1), pair=False, arc=(0, 1), rim=None,
             reach=8):
        """Strap that follows the real cross-section around c. Used for collars, girths, halters and seams.
        reach keeps the strap off larger forms further out."""
        s, u, w = basis(axis, up)
        c = Vector(c)
        closed = arc == (0, 1)
        count = n if closed else n + 1
        vs = []
        for i in range(count):
            a = 2 * math.pi * (arc[0] + (arc[1] - arc[0]) * i / n)
            d = s * math.cos(a) + u * math.sin(a)
            for side, high in ((-.5, -.12), (-.42, lift), (.42, lift), (.5, -.12)):
                o = c + w * width * side
                p, _ = self.cast(onto or bone, o + d * reach, -d)
                vs.append((p if p is not None else o + d) + d * high)
        fs, cs = [], []
        for i in range(n):
            k = (i + 1) % count
            for j in range(3):
                fs.append((i * 4 + j, k * 4 + j, k * 4 + j + 1, i * 4 + j + 1))
                cs.append(slot if j == 1 else rim or slot)
        self.put(bone, vs, fs, cs, pair, ref=c)
