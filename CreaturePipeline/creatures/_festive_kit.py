"""Shared soft-block forms for the winter and void event species.

Everything is written in the authoring frame (x lateral, f forward, z up). Chunks are superellipsoids, so the
bodies stay chunky without looking like boxes. Cookies are bevelled slabs cut from an outline. Eyes are stacked pads.
"""
from contextlib import contextmanager
from math import sin, cos, asin, atan2, degrees, pi, tau, radians, copysign

import bmesh
from mathutils import Matrix, Vector

from generators.blocks import P, rot_matrix
from generators.forms import Shapes, frame

UP = Vector((0, 0, 1))


def power(value, e):
    return copysign(abs(value) ** e, value)


def rounded(rx, rz, n=20, e=.72, cx=0, cz=0, turn=0):
    """Superellipse outline in the x/z plane."""
    out = []
    for i in range(n):
        a = tau * (i + .5) / n
        x, z = rx * power(cos(a), e), rz * power(sin(a), e)
        out.append((cx + x * cos(turn) - z * sin(turn), cz + x * sin(turn) + z * cos(turn)))
    return out


def curve(points, steps=4):
    """Catmull-Rom path through the control points. Extra tuple values (radii) are interpolated as well."""
    pts = [tuple(p) for p in points]
    pts = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        a, b, c, d = pts[i - 1:i + 3]
        for s in range(steps):
            t = s / steps
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - w) * t * t + (3 * q - p - 3 * r + w) * t ** 3)
                             for p, q, r, w in zip(a, b, c, d)))
    return out + [pts[-1]]


def skin(c, r, e=.7, ev=None, front=1):
    """Height field of a chunk: returns f(x, z) on its front (1) or back (-1) surface."""
    ev = e if ev is None else ev

    def at(x, z):
        w = max(.02, 1 - min(1, abs((z - c[2]) / r[2])) ** (2 / ev)) ** (ev / 2)
        q = max(0, 1 - min(1, abs((x - c[0]) / r[0] / w)) ** (2 / e)) ** (e / 2)
        return c[1] + front * r[1] * w * q
    return at


class Kit(Shapes):
    def __init__(self, builder):
        super().__init__(builder)
        self.matrix = Matrix.Identity(4)
        commit = builder._commit

        def placed(tb, *rest):
            if self.matrix != Matrix.Identity(4):
                bmesh.ops.transform(tb, matrix=self.matrix, verts=tb.verts[:])
            commit(tb, *rest)
        builder._commit = placed

    @contextmanager
    def at(self, origin, rot=(0, 0, 0), scale=1.0):
        """Local frame: every shape inside is rotated (pitch, roll, yaw), scaled and moved to origin."""
        before = self.matrix
        s = scale if isinstance(scale, tuple) else (scale,) * 3
        self.matrix = before @ Matrix.Translation(P(*origin)) @ rot_matrix(*rot) @ Matrix.Diagonal((*s, 1))
        yield self
        self.matrix = before

    # ---------- bodies ----------
    def box(self, bone, c, size, slot, bevel=.1, rot=(0, 0, 0), pair=False, jitter=.03):
        if min(size) < .22:
            bevel = 0
        self.b.box(bone, P(*c), size, rot=rot, bevel=bevel, slot=slot, mirror=pair, jitter=jitter)

    def chunk(self, bone, c, r, slot, e=.7, ev=None, n=16, k=9, rot=(0, 0, 0), pair=False, paint=None, taper=0, jitter=.02):
        """Rounded block. e squares the plan, ev the profile. taper narrows the top (or the bottom when negative).
        paint(x, f, z) works on the unit shape and may return another slot."""
        ev = e if ev is None else ev
        m = rot_matrix(*rot).to_3x3()
        unit, fs = [(0, 0, -1)], []
        for j in range(1, k):
            a = pi * j / k
            for i in range(n):
                t = tau * (i + .5) / n
                w = power(sin(a), ev)
                unit.append((w * power(cos(t), e), w * power(sin(t), e), -power(cos(a), ev)))
                u, v = 1 + (j - 1) * n + i, 1 + (j - 1) * n + (i + 1) % n
                fs.append((u, v, 0) if j == 1 else (u, v, v - n, u - n))
        unit.append((0, 0, 1))
        top = 1 + (k - 2) * n
        fs += [(top + i, top + (i + 1) % n, len(unit) - 1) for i in range(n)]
        cs = []
        for face in fs:
            q = [sum(unit[i][axis] for i in face) / len(face) for axis in range(3)]
            cs.append((paint(*q) if paint else None) or slot)
        vs = []
        for x, f, z in unit:
            s = 1 - taper * z
            v = m @ P(x * r[0] * s, f * r[1] * s, z * r[2])
            vs.append((c[0] + v.x, c[1] - v.y, c[2] + v.z))
        self.mesh(bone, vs, fs, cs, pair, jitter)

    def cookie(self, bone, outline, back, front, slot, side=None, rear=None, bevel=.2, pair=False, jitter=.02):
        """Slab cut from an (x, z) outline with rounded edges on both faces."""
        n = len(outline)
        pts = [Vector((x, z, 0)) for x, z in outline]
        area = sum(pts[i].x * pts[(i + 1) % n].y - pts[(i + 1) % n].x * pts[i].y for i in range(n))
        inner = []
        for i in range(n):
            a = (pts[i] - pts[i - 1]).normalized()
            b = (pts[(i + 1) % n] - pts[i]).normalized()
            d = Vector((-a.y - b.y, a.x + b.x, 0))
            d = d.normalized() * (1 if area > 0 else -1) / max(.6, (1 + a.dot(b)) / 2) ** .5
            inner.append(pts[i] + d * bevel)
        rings = [(inner, back), (pts, back + bevel), (pts, front - bevel), (inner, front)]
        vs = [(p.x, f, p.y) for ring, f in rings for p in ring]
        fs, cs = [], []
        for j in range(3):
            for i in range(n):
                k = (i + 1) % n
                fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
                cs.append((rear or side or slot, side or slot, slot)[j])
        fs += [tuple(range(n)), tuple(range(3 * n, 4 * n))]
        self.mesh(bone, vs, fs, cs + [rear or side or slot, slot], pair, jitter)

    # ---------- surface pieces ----------
    def pad(self, bone, c, normal, w, h, depth, slot, n=14, e=.8, inset=.84, up=UP, pair=False, jitter=0, turn=0, shift=(0, 0)):
        """Raised rounded pad. shift moves it in its own plane: (towards +x, up)."""
        s, u, d = frame(normal, up)
        s = -s
        c = Vector(c) + s * shift[0] + u * shift[1]
        vs = []
        for lift, q in ((0, 1), (depth, inset)):
            for i in range(n):
                a = tau * (i + .5) / n
                x, z = w * .5 * power(cos(a), e), h * .5 * power(sin(a), e)
                x, z = x * cos(turn) - z * sin(turn), x * sin(turn) + z * cos(turn)
                vs.append(c + (s * x + u * z) * q + d * lift)
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]
        self.mesh(bone, vs, fs, [slot] * len(fs), pair, jitter)

    def eyes(self, bone, c, normal, w, h, rim="ink", white="white", iris="iris", glow=None, pupil="ink", spark="white",
             depth=.12, look=(0, 0), tilt=0, lid=None, lid_drop=.3, lid_tilt=0, e=.82, pw=.44, ph=.6, iw=.74, ih=.8, n=14, sides=(1, -1), up=UP):
        """Two layered cartoon eyes. c and normal describe the +x eye. Highlights fall on the same side of both."""
        for sign in sides:
            o = Vector((c[0] * sign, c[1], c[2]))
            d = Vector((normal[0] * sign, normal[1], normal[2]))
            t = tilt * sign
            layer = lambda k: o + d.normalized() * depth * k
            self.pad(bone, o, d, w * 1.22, h * 1.18, depth * 1.25, rim, n, e, .9, turn=t, up=up)
            if white:
                self.pad(bone, layer(1), d, w, h, depth, white, n, e, .92, turn=t, up=up)
            self.pad(bone, layer(1.75), d, w * iw, h * ih, depth, iris, n, e + .05, .92, turn=t, shift=(look[0] - .04 * sign * w, look[1]), up=up)
            if glow:
                self.pad(bone, layer(2.45), d, w * iw * .72, h * ih * .36, depth * .8, glow, 10, 1, .85, shift=(look[0] - .04 * sign * w, look[1] - h * ih * .27), up=up)
            self.pad(bone, layer(2.6), d, w * pw, h * ph, depth * .9, pupil, n - 2, 1, .9, turn=t, shift=(look[0] - .05 * sign * w, look[1] + .03 * h), up=up)
            self.pad(bone, layer(3.35), d, w * .27, h * .27, depth * .7, spark, 8, 1, .85, shift=(look[0] - .17 * w, look[1] + .2 * h), up=up)
            self.pad(bone, layer(3.35), d, w * .13, h * .13, depth * .6, spark, 6, 1, .85, shift=(look[0] + .14 * w, look[1] - .16 * h), up=up)
            if lid:
                s, u, q = frame(d, up)
                s = -s
                hw, hh = w * .63, h * .61
                cut = min(.86, max(.05, 1 - 2 * lid_drop))
                start = max(.08, cut ** (1 / e))
                start = min(1.3, asin(start))
                ring = []
                for i in range(8):
                    a = start + (pi - 2 * start) * i / 7
                    ring.append((hw * power(cos(a), e), hh * power(sin(a), e) + (lid_tilt * sign * hw * cos(a) if i in (0, 7) else 0)))
                base = o + q * depth * .2
                self.slab(bone, [base + q * depth * 1.75 + s * x + u * z for x, z in ring], depth * 3.4, lid, normal=q, bulge=depth * .4)

    def spiral(self, bone, path, radii, slots, n=12, twist=1.0, pair=False, flat=1.0):
        """Tube with candy stripes that wind around it. slots repeat around the circumference."""
        pts = list(map(Vector, path))
        axis, vs, fs, cs = Vector((1, 0, 0)), [], [], []
        span = n / len(slots)
        for j, c in enumerate(pts):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(0, j - 1)]).normalized()
            axis = (axis - d * d.dot(axis)).normalized()
            cross = d.cross(axis)
            for i in range(n):
                a = tau * (i + j * twist) / n
                vs.append(c + radii[j] * (axis * cos(a) + cross * sin(a) * flat))
                if j:
                    k, l = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((k, l, l + n, k + n))
                    cs.append(slots[int(i // span) % len(slots)])
        fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
        self.mesh(bone, vs, fs, cs + [slots[0], slots[0]], pair)

    def rope(self, bone, path, r, slot, n=6, pair=False, taper=True, slots=None):
        """Piped line with soft ends."""
        count = len(path)
        radii = [r * (.45 if taper and i in (0, count - 1) else 1) for i in range(count)]
        self.tube(bone, path, radii, slots or [slot], n, pair)

    def strap(self, bone, surface, path, width, slot, thick=.12, lift=.04, front=1):
        """Belt laid on a chunk surface. path is a list of (x, z)."""
        pts = [Vector((x, z, 0)) for x, z in path]
        grid = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized()
            w = Vector((-d.y, d.x, 0)) * width * .5
            grid.append([(q.x, surface(q.x, q.y) + front * lift, q.y) for q in (p - w, p + w)])
        self.sheet(bone, grid, thick * 2, lambda i, j, face: slot)

    def tuft(self, bone, base, tip, width, normal, slots, pair=False, thick=.2, droop=0):
        self.leaf(bone, base, tip, width, normal, slots, thick, pair, .42, droop)

    def ruff(self, bone, c, r, count, length, width, slots, drop=60, start=0, end=360, thick=.22, lift=0, stagger=0, squash=1):
        """Ring of pointed fur locks around the vertical axis. drop is the angle below the horizon."""
        for i in range(count):
            a = radians(start + (end - start) * (i + .5) / count)
            out = Vector((cos(a), sin(a) * squash, 0))
            base = Vector(c) + Vector((cos(a) * r[0], sin(a) * r[1], lift * sin(a)))
            reach = length * (1 + stagger * (1 if i % 2 else -1))
            tip = base + (out.normalized() * cos(radians(drop)) - UP * sin(radians(drop))) * reach
            n = out.normalized() * sin(radians(drop)) + UP * cos(radians(drop))
            tone = slots[i % len(slots)] if isinstance(slots[0], (tuple, list)) else slots
            self.leaf(bone, base, tip, width, n, tone, thick)

    def bell(self, bone, c, r, slot="gold", light="shine", dark="ink", pair=False, rot=(0, 0, 0)):
        """Sleigh bell: globe, belt, loop and the cross-cut mouth."""
        x, f, z = c
        if r < .3:
            self.ball(bone, c, (r, r, r), slot, pair, 7, 5)
            self.loft(bone, (x, f, z - r * .12), [(0, r * 1.1, r * 1.1, light), (r * .26, r * 1.1, r * 1.1, light)], n=7, pair=pair)
            self.box(bone, (x, f + r * .62, z - r * .6), (r * .24, r * .9, r * .5), dark, 0, (-38, 0, 0), pair, 0)
            return
        self.ball(bone, c, (r, r, r * .96), slot, pair, 9, 6)
        self.ring(bone, (x, f, z), (0, 0, 1), r * 1.0, r * .13, light, 9, 3, pair)
        self.ring(bone, (x, f, z + r * 1.08), (0, 1, 0), r * .26, r * .11, light, 6, 3, pair)
        self.box(bone, (x, f + r * .62, z - r * .6), (r * .17, r * .9, r * .5), dark, 0, (-38, 0, 0), pair, 0)
        self.pad(bone, (x, f + r * .82, z - r * .36), (0, .8, -.42), r * .42, r * .42, r * .1, dark, 8, 1, pair=pair)

    def holly(self, bone, c, normal, size, leaf="leaf", dark="leaf_dark", berry="berry", up=UP):
        s, u, d = frame(normal, up)
        c = Vector(c)
        for turn in (-1, 1):
            axis = (s * turn * .95 + u * .32).normalized()
            across = d.cross(axis)
            ring = []
            for t, w in ((0, .08), (.18, .3), (.3, .2), (.48, .4), (.6, .25), (.78, .3), (1, 0), (.78, -.3), (.6, -.25), (.48, -.4), (.3, -.2), (.18, -.3), (0, -.08)):
                ring.append(c + axis * size * (t * 1.25 + .1) + across * size * w + d * size * .12)
            self.slab(bone, ring, size * .16, leaf, dark, normal=d + axis * .3, bulge=size * .1)
        for x, z in ((-.2, .02), (.2, 0), (0, .3)):
            self.ball(bone, c + s * x * size + u * z * size + d * size * .22, (size * .21,) * 3, berry, False, 8, 5)

    def crystal(self, bone, base, tip, width, slots, n=6, pair=False):
        """Faceted ice or void shard with a stepped shoulder."""
        b, t = Vector(base), Vector(tip)
        self.tube(bone, [b, b.lerp(t, .16), b.lerp(t, .68), t], [width * .32, width * .5, width * .42, .012], slots, n, pair)

    def bow(self, bone, c, normal, size, slot, shade, knot=None, tails=True, rise=70, loop=1.0, edge=None):
        """Ribbon bow: two puffed loops with a dark opening, a knot and swallow tails."""
        d = Vector(normal).normalized()
        with self.at(c, (degrees(asin(d.z)), 0, degrees(atan2(d.x, d.y))), size):
            for side in (1, -1):
                t = radians(rise)
                along = Vector((side * sin(t), 0, cos(t)))
                mid = along * .72 * loop
                self.chunk(bone, mid, (.42, .27, .66 * loop), slot, .82, n=10, k=7, rot=(0, side * rise, 0), taper=-.3,
                           paint=lambda x, f, z: edge if edge and z > .62 else shade if z < -.55 else None)
                self.pad(bone, along * .84 * loop + Vector((0, .235, 0)), (side * .12, 1, 0), .3, .62 * loop, .06, shade, 9, 1, .8, up=along)
                if tails:
                    a, e = Vector((side * .12, .02, -.12)), Vector((side * .66, .06, -1.2))
                    w = Vector((.2, 0, .06 * side))
                    self.slab(bone, [a - w * .6, a + w * .6, e + w * 1.25 + Vector((0, 0, .06)), e + Vector((0, 0, .26)), e - w * 1.25 - Vector((0, 0, .02))], .13, slot, shade, normal=(0, 1, 0))
            self.chunk(bone, (0, .1, 0), (.25, .27, .27), knot or shade, .7, n=8, k=5)

    def gem(self, bone, c, r, slot="glow_magenta", pair=False):
        self.ball(bone, c, (r, r, r * 1.25), slot, pair, 6, 4)
