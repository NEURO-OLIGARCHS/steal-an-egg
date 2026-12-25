"""Private form kit for the late-biome ranch pets (Frostpine Hollow, Marble Sanctum, Neon Circuit).

Chunky super-ellipsoids that can be painted by direction, swept hulls, chamfered plates, ice shards and layered eyes.
Authoring frame: x lateral, f forward, z up, feet on z = 0. pair=True mirrors an "_L" form onto its "_R" twin.
"""
from contextlib import contextmanager
from math import sin, cos, pi, radians, copysign

import bmesh
from mathutils import Vector

from generators.blocks import P, rot_matrix
from generators.forms import Shapes, frame


def spin(v, rot):
    """Rotate an authoring vector with the (pitch, roll, yaw) convention of blocks.box."""
    if not rot:
        return Vector(v)
    w = rot_matrix(*rot).to_3x3() @ P(*v)
    return Vector((w.x, -w.y, w.z))


def mix(a, b, t):
    return Vector(a).lerp(Vector(b), t)


class Surface:
    """Remembers a super-ellipsoid so that details can be seated on it."""

    def __init__(self, c, r, e, rot):
        self.c, self.r, self.e, self.rot = Vector(c), Vector(r), e, rot

    def local(self, d):
        d = Vector(d)
        size = sum(abs(q) ** self.e for q in d) ** (1 / self.e)
        return Vector([q / size * k for q, k in zip(d, self.r)])

    def at(self, d, lift=0.0):
        p = self.local(d)
        n = Vector([copysign(abs(q / k) ** (self.e - 1), q) / k for q, k in zip(p, self.r)]).normalized()
        n = spin(n, self.rot).normalized()
        return self.c + spin(p, self.rot) + n * lift, n

    def path(self, ds, lift=0.0):
        return [self.at(d, lift)[0] for d in ds]


class Kit(Shapes):
    def __init__(self, builder):
        super().__init__(builder)
        self.stage = []
        plain = builder._commit

        def commit(tb, bone, slot, jitter, mirror):
            keys = {bone, bone[:-2] + "_R" if mirror and bone.endswith("_L") else bone}
            seen = {key: len(builder._bmesh(key).verts) for key in keys}
            plain(tb, bone, slot, jitter, mirror)
            for pivot, scale, rot, shift in reversed(self.stage):
                turn = rot_matrix(*rot).to_3x3()
                for key, count in seen.items():
                    for v in list(builder.bm[key].verts)[count:]:
                        v.co = pivot + turn @ ((v.co - pivot) * scale) + shift
        builder._commit = commit

    @contextmanager
    def pose(self, pivot, scale=1.0, rot=(0, 0, 0), shift=(0, 0, 0)):
        """Scale, rotate and then shift everything built inside the block, mirrored twins included."""
        self.stage.append((P(*pivot), scale, rot, P(*shift)))
        yield
        self.stage.pop()

    def hull(self, bone, verts, faces, slots, inside, pair=False, jitter=.02):
        """Open convex shell. Every face is wound away from the inside point, hidden backs are left out."""
        bm = bmesh.new()
        vs = [bm.verts.new(P(*v)) for v in verts]
        core = P(*inside)
        used = []
        for face, slot in zip(faces, slots):
            f = bm.faces.new([vs[i] for i in face])
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - core) < 0:
                f.normal_flip()
            f.material_index = self.b.slots.index(slot)
            used.append(f.material_index)
        self.b._commit(bm, bone, slots[0], jitter, pair)
        twin = bone[:-2] + "_R" if bone.endswith("_L") else bone
        for key in {bone, twin} if pair else {bone}:
            count = 2 if pair and twin == bone else 1
            done = list(self.b.bm[key].faces)[-len(used) * count:]
            for f, m in zip(done, used * count):
                f.material_index = m

    def box(self, bone, c, s, slot, bevel=.12, rot=(0, 0, 0), pair=False, jitter=.03):
        if min(s) < .2:
            bevel = 0
        self.b.box(bone, P(*c), s, rot=rot, bevel=bevel, slot=slot, mirror=pair, jitter=jitter)

    def blob(self, bone, c, r, slot, e=2.5, n=14, k=8, rot=None, pair=False, paint=None, tint=None, jitter=.025):
        """Rounded block. e = 2 is an ellipsoid, 4 is nearly a box. paint(direction) or tint(point) may change a slot."""
        s = Surface(c, r, e, rot)
        ds, fs = [Vector((0, 0, -1))], []
        for j in range(1, k):
            a = pi * j / k
            for i in range(n):
                t = 2 * pi * (i + .5) / n
                ds.append(Vector((sin(a) * cos(t), sin(a) * sin(t), -cos(a))))
                u, v = 1 + (j - 1) * n + i, 1 + (j - 1) * n + (i + 1) % n
                fs.append((v, u, 0) if j == 1 else (u, v, v - n, u - n))
        ds.append(Vector((0, 0, 1)))
        top = 1 + (k - 2) * n
        fs += [(top + i, top + (i + 1) % n, len(ds) - 1) for i in range(n)]
        cs = []
        for f in fs:
            d = sum((ds[i] for i in f), Vector()).normalized()
            cs.append(paint and paint(d) or tint and tint(s.at(d)[0]) or slot)
        self.mesh(bone, [s.at(d)[0] for d in ds], fs, cs, pair, jitter)
        return s

    def sweep(self, bone, rings, slot, n=10, e=2.2, up=(0, 0, 1), paint=None, pair=False, dome=(0, 0), jitter=.025,
              twist=0, tint=None):
        """Loft along a free path. rings = (point, side radius, up radius[, slot of the band that ends here]).
        dome = rounded cap length at the start and the end. paint(segment, angle in degrees) and tint(point) may override a slot."""
        rings = [tuple(r) for r in rings]
        first, last = rings[0], rings[-1]
        d0 = (Vector(first[0]) - Vector(rings[1][0])).normalized()
        d1 = (Vector(last[0]) - Vector(rings[-2][0])).normalized()
        lead = 0
        if dome[0]:
            rings[0:0] = [(Vector(first[0]) + d0 * dome[0], first[1] * .38, first[2] * .38, slot),
                          (Vector(first[0]) + d0 * dome[0] * .62, first[1] * .78, first[2] * .78, slot)]
            lead = 2
        if dome[1]:
            tail = last[3] if len(last) > 3 and last[3] else slot
            rings += [(Vector(last[0]) + d1 * dome[1] * .62, last[1] * .78, last[2] * .78, tail),
                      (Vector(last[0]) + d1 * dome[1], last[1] * .38, last[2] * .38, tail)]
        pts = [Vector(r[0]) for r in rings]
        side = None
        vs, fs, cs = [], [], []
        for j, ring in enumerate(rings):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized()
            if side is None:
                side = d.cross(Vector(up))
                if side.length < 1e-3:
                    side = Vector((1, 0, 0))
                if side.x < -1e-4:
                    side = -side
            side = (side - d * side.dot(d)).normalized()
            high = side.cross(d).normalized()
            if j == 0:
                flip = -1 if high.dot(Vector(up)) < 0 else 1
            high = high * flip
            for i in range(n):
                a = 2 * pi * (i + .5) / n + radians(twist) * j
                size = (abs(cos(a)) ** e + abs(sin(a)) ** e) ** (1 / e)
                vs.append(pts[j] + side * (ring[1] * cos(a) / size) + high * (ring[2] * sin(a) / size))
                if j:
                    u, v = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((u, v, v + n, u + n))
                    base = ring[3] if len(ring) > 3 and ring[3] else slot
                    cs.append(paint and paint(j - 1 - lead, 360 * (i + 1) / n % 360) or base)
        if tint:
            cs = [tint(sum((vs[q] for q in f), Vector()) / 4) or c for f, c in zip(fs, cs)]
        fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
        cs += [cs[0], cs[-1]]
        self.mesh(bone, vs, fs, cs, pair, jitter)

    def rope(self, bone, pts, r, slot, n=5, pair=False, ends=.4):
        """Slim line with tapered ends: mouths, whiskers, veins and strips."""
        pts = list(map(Vector, pts))
        w = [r * (ends if i in (0, len(pts) - 1) else 1) for i in range(len(pts))]
        self.tube(bone, pts, w, [slot], n, pair)

    def disc(self, bone, c, normal, w, h, thick, slot, n=12, e=2.2, up=(0, 0, 1), sink=.2, bevel=.8, turn=0, pair=False,
             rim=None, jitter=0, soft=False):
        """Raised oval badge without a back face, soft adds a chamfer. w and h are half sizes, turn rotates it in its plane."""
        s, u, q = frame(normal, up)
        if s.x < 0 and abs(s.x) > .2:
            s = -s
        c = Vector(c)
        t0 = radians(turn)
        s, u = s * cos(t0) + u * sin(t0), u * cos(t0) - s * sin(t0)
        vs = []
        rings = ((-sink, 1), (thick * .55, 1), (thick, bevel)) if soft else ((-sink, 1), (thick, bevel))
        for lift, scale in rings:
            for i in range(n):
                a = 2 * pi * (i + .5) / n
                size = (abs(cos(a)) ** e + abs(sin(a)) ** e) ** (1 / e)
                vs.append(c + (s * (w * cos(a) / size) + u * (h * sin(a) / size)) * scale + q * lift)
        m = len(rings) - 1
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
        fs.append(tuple(range(m * n, m * n + n)))
        self.hull(bone, vs, fs, [rim or slot] * (m * n) + [slot], c - q * (sink + .3), pair, jitter)

    def eye(self, bone, c, normal, w, h, iris, glint, look=(0, 0), white=None, ink="ink", spark="spark", lid=None,
            skin=None, pupil=(.5, .62), turn=0, e=2.3, sink=.3, pair=True, size=.74, rim=None, slit=False):
        """Layered eye: rim, optional white, iris with a lighter lower bow, pupil and two highlights.
        look shifts iris and pupil in half sizes (positive = towards the outside of the face, up).
        lid = (height, slope): skin coloured upper lid; slope > 0 lowers the inner corner (stern)."""
        for sign in (1, -1) if pair else (1,):
            p = Vector((c[0] * sign, c[1], c[2]))
            q = Vector((normal[0] * sign, normal[1], normal[2])).normalized()
            s, u, q = frame(q)
            if s.x < 0:
                s = -s
            tilt = turn * sign
            at = lambda x, z, lift: p + s * (x * w) + u * (z * h) + q * lift
            self.disc(bone, p, q, w * 1.13, h * 1.11, .1, rim or ink, 14, e, sink=sink, turn=tilt, bevel=.93)
            base, big = .1, size
            if white:
                self.disc(bone, at(0, 0, 0), q, w * .97, h * .97, .16, white, 12, e, sink=0, turn=tilt, bevel=.93)
                base = .16
            else:
                big = .93
            x, z = look[0] * sign, look[1]
            self.disc(bone, at(x, z, 0), q, w * big, h * big, base + .06, iris, 12, e, sink=0, turn=tilt, bevel=.93)
            self.disc(bone, at(x, z - .46 * big, 0), q, w * big * .66, h * big * .4, base + .1, glint, 8, 2, sink=0, turn=tilt)
            self.disc(bone, at(x, z + .04, 0), q, w * big * pupil[0], h * big * pupil[1], base + .14, ink, 8, 2.2, sink=0,
                      turn=tilt)
            if not slit:
                self.disc(bone, at(x - .27 * big, z + .4 * big, 0), q, w * .23, h * .22, base + .2, spark, 6, 2.4, sink=0)
                self.disc(bone, at(x + .3 * big, z - .36 * big, 0), q, w * .11, h * .1, base + .19, spark, 4, 2, sink=0)
            else:
                self.disc(bone, at(x - .34 * big, z + .42 * big, 0), q, w * .2, h * .17, base + .2, spark, 6, 2.4, sink=0)
            if lid:
                cut, slope = lid
                ring, m = [], 12
                for i in range(m + 1):
                    a = 2 * pi * i / m
                    k = (abs(cos(a)) ** e + abs(sin(a)) ** e) ** (1 / e)
                    ring.append((cos(a) / k * 1.17, sin(a) / k * 1.15))
                above = lambda v: v[1] - cut - slope * v[0] * sign
                out = []
                for a, b in zip(ring, ring[1:]):
                    ka, kb = above(a), above(b)
                    if ka >= 0:
                        out.append(a)
                    if ka * kb < 0:
                        t = ka / (ka - kb)
                        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                t0 = radians(tilt)
                place = lambda v, k, lift: p + (s * cos(t0) + u * sin(t0)) * (v[0] * w * k) + (u * cos(t0) - s * sin(t0)) * (v[1] * h * k) + q * lift
                m = len(out)
                mid = sum((Vector((v[0], v[1], 0)) for v in out), Vector()) / m
                vs = [place(v, 1, -sink) for v in out] + [place(v, 1, base + .16) for v in out]
                vs += [place((v[0] + (mid.x - v[0]) * .22, v[1] + (mid.y - v[1]) * .22), 1, base + .25) for v in out]
                fs = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(2) for i in range(m)]
                fs.append(tuple(range(2 * m, 3 * m)))
                self.hull(bone, vs, fs, [skin] * len(fs), place((mid.x, mid.y), 1, -sink - .4), False, 0)

    def slate(self, bone, outline, thick, slot, rim=None, back=None, inset=.12, normal=None, pair=False, both=False,
              puff=0, jitter=.02):
        """Chamfered plate from a (nearly) planar outline, convex or concave. both also chamfers the rear side."""
        pts = [Vector(p) for p in outline]
        m = len(pts)
        n = Vector()
        for a, b in zip(pts, pts[1:] + pts[:1]):
            n += a.cross(b)
        n.normalize()
        if normal and n.dot(Vector(normal)) < 0:
            pts.reverse()
            n = -n
        inner = []
        for i, p in enumerate(pts):
            a, b = (p - pts[i - 1]).normalized(), (pts[(i + 1) % m] - p).normalized()
            na, nb = n.cross(a), n.cross(b)
            t = (na + nb)
            k = max(.35, t.length_squared / 2)
            inner.append(p + t * (inset / k if t.length > .01 else 0))
        h = thick / 2
        drop = min(h * .8, inset * .7)
        layers = [([p - n * (h - drop) for p in pts]), ([p + n * (h - drop) for p in pts]), ([p + n * (h + puff) for p in inner])]
        if both:
            layers.insert(0, [p - n * h for p in inner])
        vs = [v for layer in layers for v in layer]
        fs, cs = [], []
        for j in range(len(layers) - 1):
            for i in range(m):
                k = (i + 1) % m
                fs.append((j * m + i, j * m + k, (j + 1) * m + k, (j + 1) * m + i))
                cs.append(rim or slot)
        fs += [tuple(range((len(layers) - 1) * m, len(layers) * m)), tuple(range(m - 1, -1, -1))]
        cs += [slot, back or rim or slot]
        self.mesh(bone, vs, fs, cs, pair, jitter)

    def shard(self, bone, base, tip, w, slots, sides=5, belly=.55, root=.7, pair=False, turn=0):
        """Faceted crystal. slots alternate around the shaft."""
        a, b = Vector(base), Vector(tip)
        s, u, _ = frame(b - a, (0, 1, .01))
        mid = a.lerp(b, belly)
        vs = []
        for c, k in ((a, root), (mid, 1)):
            for i in range(sides):
                t = 2 * pi * (i + turn) / sides
                vs.append(c + (s * cos(t) + u * sin(t)) * w * k)
        vs.append(b)
        fs, cs = [], []
        for i in range(sides):
            k = (i + 1) % sides
            tint = slots[i % len(slots)]
            fs += [(i, k, sides + k, sides + i), (sides + i, sides + k, 2 * sides)]
            cs += [tint, slots[(i + 1) % len(slots)] if len(slots) > 2 else tint]
        fs.append(tuple(range(sides)))
        cs.append(slots[0])
        self.mesh(bone, vs, fs, cs, pair, .02)

    def lock(self, bone, base, tip, w, slots, normal=(0, 1, 0), pair=False, thick=.22, belly=.4, droop=0):
        """Fur lock or feather; slots = one name or (light, dark, underside)."""
        if isinstance(slots, str):
            slots = (slots,) * 3
        self.leaf(bone, base, tip, w, normal, slots, thick, pair, belly, droop)

    def plume(self, bone, base, tip, w, slots, edge, normal=(0, 1, 0), pair=False, thick=.16, belly=.5, lift=.07):
        """Feather with a contrasting rim: a slightly longer blade peeks out from underneath."""
        base, tip, n = Vector(base), Vector(tip), Vector(normal).normalized()
        self.lock(bone, base - n * lift, tip + (tip - base) * .07 - n * lift, w * 1.22, (edge, edge, slots[2] if len(slots) == 3 else edge), n, pair, thick * .7, belly)
        self.lock(bone, base, tip, w, slots, n, pair, thick, belly)

    def toes(self, bone, c, w, r, slot, count=3, claw=None, length=.35, pair=True, spread=.9):
        """Front toes of a paw centred on c, optionally with claws."""
        for i in range(count):
            t = i - (count - 1) / 2
            p = Vector(c) + Vector((t * w * spread, -abs(t) * r * .35, 0))
            self.blob(bone, p, (w * .54, r, r * .86), slot, 2.5, 7, 4, pair=pair)
            if claw:
                self.b.spike(bone, P(p.x, p.y + r * .7, p.z), P(p.x, p.y + r * .7 + length, max(.05, p.z - r * .5)), width=w * .5,
                             tip_width=.04, sides=5, slot=claw, jitter=0, mirror=pair)

    def peak(self, bone, base, tip, w, ice, snow, n=6, line=.62, pair=False):
        """Glacier pinnacle: two-tone ice cliffs under a snow cap."""
        a, b = Vector(base), Vector(tip)
        at = lambda t, r, slot: (a.lerp(b, t), w * r, w * r, slot)
        rings = [at(0, 1, ice[0]), at(line * .55, .94, ice[0]), at(line, .74, ice[0]), at(line + .02, .84, snow), at(.9, .42, snow), at(1, .1, snow)]
        self.sweep(bone, rings, ice[0], n, 2, (0, 1, 0), lambda s, q: ice[int(q / (360 / n)) % len(ice)] if s < 2 else None, pair, jitter=.03)
