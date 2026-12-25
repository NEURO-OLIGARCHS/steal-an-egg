"""Chunky bevelled forms with a transform stack, shared by the jungle, factory, celestial and savanna replacements.

Authoring frame (x lateral, f forward, z up). pitch > 0 raises the forward end, roll > 0 leans the top toward +x,
yaw > 0 turns the front toward +x. Every shape inherited from generators.forms.Shapes also follows the stack.
"""
import inspect
import os
from contextlib import contextmanager
from math import atan2, cos, pi, radians, sin, sqrt

from mathutils import Matrix, Vector

from generators.forms import Shapes, on_ball

UP = Vector((0, 0, 1))


def turn(pitch=0, roll=0, yaw=0):
    p, r, y = radians(pitch), radians(roll), radians(yaw)
    a = Matrix(((1, 0, 0), (0, cos(p), -sin(p)), (0, sin(p), cos(p))))
    b = Matrix(((cos(r), 0, sin(r)), (0, 1, 0), (-sin(r), 0, cos(r))))
    c = Matrix(((cos(y), sin(y), 0), (-sin(y), cos(y), 0), (0, 0, 1)))
    return (c @ b @ a).to_4x4()


def oval(w, h, n=12, p=2.5, x=0, z=0):
    """Squircle outline, full width w and height h."""
    out = []
    for i in range(n):
        a = 2 * pi * (i + .5) / n
        c, s = cos(a), sin(a)
        out.append((x + w / 2 * abs(c) ** (2 / p) * (1 if c > 0 else -1), z + h / 2 * abs(s) ** (2 / p) * (1 if s > 0 else -1)))
    return out


def clip(outline, z0, slope=0):
    """Part of a convex outline above the line z = z0 + slope * x."""
    out = []
    side = [q[1] - z0 - slope * q[0] for q in outline]
    for i, q in enumerate(outline):
        j = (i + 1) % len(outline)
        if side[i] >= 0:
            out.append(q)
        if side[i] * side[j] < 0:
            t = side[i] / (side[i] - side[j])
            out.append((q[0] + (outline[j][0] - q[0]) * t, q[1] + (outline[j][1] - q[1]) * t))
    return out


def cross(hw, hd, c, seg):
    c = min(c, hw * .98, hd * .98)
    out = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        if not seg:
            out.append((sx * hw, sy * hd))
        for k in range(seg + 1 if seg else 0):
            a = pi / 2 * (q + k / seg)
            out.append((sx * (hw - c) + c * cos(a), sy * (hd - c) + c * sin(a)))
    return out


class Kit(Shapes):
    def __init__(self, builder):
        super().__init__(builder)
        self.m = Matrix()
        self.cost = {}

    def report(self):
        if self.cost:
            print("PET cost by line", sorted(self.cost.items(), key=lambda q: -q[1])[:16])

    @contextmanager
    def at(self, pos=(0, 0, 0), rot=(0, 0, 0), scale=1):
        old = self.m
        self.m = old @ Matrix.Translation(pos) @ turn(*rot) @ Matrix.Diagonal((scale, scale, scale, 1))
        yield self
        self.m = old

    @contextmanager
    def on(self, point, normal, up=UP, spin=0):
        """Local forward follows a surface normal."""
        f = Vector(normal).normalized()
        x = f.cross(Vector(up))
        x = (x if x.length > 1e-3 else Vector((1, 0, 0))).normalized()
        z = x.cross(f)
        basis = Matrix((x, f, z)).transposed().to_4x4()
        old = self.m
        self.m = old @ Matrix.Translation(point) @ basis @ turn(0, spin, 0)
        yield self
        self.m = old

    def mesh(self, bone, verts, faces, slots, pair=False, jitter=.03):
        if os.environ.get("CP_COUNT"):
            line = next(f.lineno for f in inspect.stack() if not f.filename.endswith(("_middle_kit.py", "forms.py", "contextlib.py")))
            self.cost[line] = self.cost.get(line, 0) + sum(len(f) - 2 for f in faces) * (1 + pair)
        super().mesh(bone, [self.m @ Vector(v) for v in verts], faces, slots, pair, jitter)

    # ---------- masses ----------
    def stack(self, bone, sections, slot, seg=2, pair=False, jitter=.03):
        """Loft of rounded rectangles. section = (z, half width, half depth, corner[, x, f, slot of the band below])."""
        vs, fs, cs = [], [], []
        n = 4 * (seg + 1)
        for j, s in enumerate(sections):
            z, hw, hd, c = s[:4]
            ox, oy = s[4:6] if len(s) > 4 else (0, 0)
            band = s[6] if len(s) > 6 and s[6] else slot
            vs += [(ox + x, oy + y, z) for x, y in cross(hw, hd, c, seg)]
            if j:
                for i in range(n):
                    k, l = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((k, l, l + n, k + n))
                    cs.append(band)
        first = sections[1][6] if len(sections[1]) > 6 and sections[1][6] else slot
        last = sections[-1][6] if len(sections[-1]) > 6 and sections[-1][6] else slot
        fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
        self.mesh(bone, vs, fs, cs + [first, last], pair, jitter)

    def block(self, bone, c, size, slot, r=.3, seg=2, rot=(0, 0, 0), top=1, bot=1, lean=(0, 0), bands=(), pair=False,
              jitter=.03):
        """Rounded, optionally tapered block. bands = ((fraction, slot), ...) colours the lower part from the floor up."""
        w, d, h = size[0] / 2, size[1] / 2, size[2] / 2
        r = min(r, .92 * min(w, d, h))
        top, bot = [q if isinstance(q, tuple) else (q, q) for q in (top, bot)]
        rows = []
        for k in range(seg + 1):
            a = pi / 2 * k / seg if seg else pi / 2
            rows.append((-h + (r * (1 - cos(a)) if seg else 0), r * (1 - sin(a))))
        cuts = sorted(b[0] for b in bands)
        mids = [(-h + 2 * h * q, 0) for q in cuts if -h + r < -h + 2 * h * q < h - r]
        rows = rows + mids + [(-z, i) for z, i in rows[::-1]]
        out = []
        for j, (z, inset) in enumerate(rows):
            t = (z + h) / (2 * h)
            sx, sy = bot[0] + (top[0] - bot[0]) * t, bot[1] + (top[1] - bot[1]) * t
            m = ((rows[j - 1][0] + z) / 2 + h) / (2 * h) if j else 0
            band = next((s for q, s in sorted(bands) if m <= q), None)
            out.append((z, w * sx - inset, d * sy - inset, r * (1 - .5 * inset / r), lean[0] * t, lean[1] * t, band))
        with self.at(c, rot):
            self.stack(bone, out, slot, seg, pair, jitter)

    def limb(self, bone, path, sizes, slots, seg=1, pair=False, axis=(1, 0, 0), corner=.55, tip=.3):
        """Rounded square tube through a path. sizes are half widths or (half side, half other)."""
        pts = [Vector(p) for p in path]
        sizes = [s if isinstance(s, tuple) else (s, s) for s in sizes]
        side = Vector(axis)
        rows = []
        for j, c in enumerate(pts):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(0, j - 1)]).normalized()
            if abs(side.dot(d)) > .97:
                side = UP if abs(d.z) < .9 else Vector((0, 1, 0))
            side = (side - d * d.dot(side)).normalized()
            rows.append((c, d, side.copy(), sizes[j], j))
        if tip:
            c, d, s, z, _ = rows[0]
            rows.insert(0, (c - d * min(z) * tip, d, s, (z[0] * .66, z[1] * .66), 0))
            c, d, s, z, _ = rows[-1]
            rows.append((c + d * min(z) * tip, d, s, (z[0] * .66, z[1] * .66), len(pts) - 1))
        vs, fs, cs = [], [], []
        n = 4 * (seg + 1)
        for j, (c, d, s, (a, b), at) in enumerate(rows):
            other = d.cross(s)
            a, b = max(a, .012), max(b, .012)
            vs += [c + s * x + other * y for x, y in cross(a, b, corner * min(a, b), seg)]
            if j:
                for i in range(n):
                    k, l = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((k, l, l + n, k + n))
                    cs.append(slots[max(0, min(len(pts) - 2, at - 1 if j < len(rows) - 1 or not tip else at - 1)) % len(slots)])
        fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
        self.mesh(bone, vs, fs, cs + [slots[0], slots[(len(pts) - 2) % len(slots)]], pair)

    def drill(self, bone, base, tip, r, slots, lobes=3, rings=12, twist=360, depth=.3, point=.04, pair=False):
        """Twisted cone. Each lobe uses the next slot, so the flutes read as spiral stripes."""
        base, tip = Vector(base), Vector(tip)
        s, u, w = self._basis(tip - base)
        n = lobes * 2
        vs, fs, cs = [], [], []
        for j in range(rings + 1):
            t = j / rings
            for i in range(n):
                a = 2 * pi * i / n + radians(twist) * t
                q = (r * (1 - t) ** .9 + point) * (1 if i % 2 == 0 else 1 - depth)
                vs.append(base.lerp(tip, t) + (s * cos(a) + u * sin(a)) * q)
                if j:
                    k, l = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((k, l, l + n, k + n))
                    cs.append(slots[i % 2 if len(slots) == 2 else (i // 2) % len(slots)])
        fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
        self.mesh(bone, vs, fs, cs + [slots[0]] * 2, pair)

    @staticmethod
    def _basis(d):
        w = Vector(d).normalized()
        s = (Vector((0, 0, 1)) if abs(w.z) < .95 else Vector((0, 1, 0))).cross(w).normalized()
        return s, w.cross(s), w

    # ---------- plates ----------
    def panel(self, bone, outline, depth, slot, rim=None, bevel=.06, pair=False, f=0, back=None, jitter=.03):
        """Bevelled plate in the local x/z plane whose front face sits at f and faces forward."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
        pts = [Vector(q) for q in (outline if area > 0 else outline[::-1])]
        n = len(pts)
        inner = []
        for i, q in enumerate(pts):
            a, b = (q - pts[i - 1]).normalized(), (pts[(i + 1) % n] - q).normalized()
            na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
            m = na + nb
            m = m.normalized() if m.length > 1e-3 else na
            inner.append(q + m * bevel / max(.45, m.dot(na)))
        vs = [(q.x, f, q.y) for q in inner] + [(q.x, f - min(bevel, depth * .6), q.y) for q in pts] + [(q.x, f - depth, q.y) for q in pts]
        fs, cs = [tuple(range(n)), tuple(range(3 * n - 1, 2 * n - 1, -1))], [slot, back or rim or slot]
        for i in range(n):
            j = (i + 1) % n
            fs += [(i, j, j + n, i + n), (i + n, j + n, j + 2 * n, i + 2 * n)]
            cs += [rim or slot] * 2
        self.mesh(bone, vs, fs, cs, pair, jitter)

    def chip(self, bone, outline, depth, slot, bevel=.03, f=0, pair=False):
        """Cheap flat inlay: a plate with slanted sides."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
        pts = [Vector(q) for q in (outline if area > 0 else outline[::-1])]
        n = len(pts)
        c = sum(pts, Vector((0, 0))) / n
        vs = []
        for q in pts:
            d = c - q
            i = q + d * min(.5, bevel / max(d.length, .01))
            vs.append((i.x, f, i.y))
        vs += [(q.x, f - depth, q.y) for q in pts]
        fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        self.mesh(bone, vs, fs, [slot] * len(fs), pair, 0)

    def quill(self, bone, base, tip, width, normal, slots, thick=.14, pair=False, blunt=.55, taper=.55):
        """Blunt layered feather: body tone, shaft side tone and a contrasting tip. slots = (body, shade, tip)."""
        b, t = Vector(base), Vector(tip)
        d = (t - b)
        n = Vector(normal)
        n = (n - d.normalized() * n.dot(d.normalized())).normalized()
        s = d.normalized().cross(n)
        cols = ((0, taper), (.42, 1), (.76, 1), (1, blunt))
        vs = []
        for u, w in cols:
            c = b + d * u
            lift = thick * (1.0 if u in (.42, .76) else .75)
            vs += [c - s * width * w, c + n * lift, c + s * width * w, c - n * thick * .35]
        fs, cs = [(0, 1, 2, 3), (15, 14, 13, 12)], [slots[0], slots[2]]
        for j in range(3):
            for i in range(4):
                k, l = j * 4 + i, j * 4 + (i + 1) % 4
                fs.append((k, l, l + 4, k + 4))
                cs.append(slots[2] if j == 2 else slots[0] if i == 0 else slots[1])
        self.mesh(bone, vs, fs, cs, pair)

    # ---------- faces ----------
    def eyes(self, bone, pos, w, h, slots, yaw=0, pitch=0, roll=0, lid=None, cover=.24, slope=.0, look=(0, 0), low=None, sides=(1, -1),
             rim=.12, iris=.72, pupil=.4, p=2.5, depth=.4, lash=None, round_=12):
        """Layered eyes. slots = (rim, white, iris, iris light, pupil, spark). lid is a skin slot that hides the top part;
        slope > 0 lowers the lid toward the nose (stern), slope < 0 toward the temple (gentle)."""
        ink, white, tone, light, black, spark = slots
        for s in sides:
            with self.at((pos[0] * s, pos[1], pos[2]), (pitch, roll * s, yaw * s)):
                self.panel(bone, oval(w + 2 * rim, h + 2 * rim, round_, p), depth, ink, bevel=.05)
                self.chip(bone, oval(w, h, round_, p), .1, white, bevel=.03, f=.06)
                x, z = look[0] * s, look[1]
                self.chip(bone, oval(w * iris, h * iris, round_, p, x, z), .1, tone, bevel=.03, f=.12)
                if light:
                    glint = clip(oval(w * iris * .84, h * iris * .84, round_, p, x, -z), h * .1 - z)
                    self.chip(bone, [(q, -v) for q, v in glint], .08, light, bevel=.02, f=.16)
                self.chip(bone, oval(w * pupil, h * (pupil + .08), 8, p, x, z + h * .02), .1, black, bevel=.03, f=.2)
                self.chip(bone, oval(w * .25, h * .25, 8, 3, x - w * .14, z + h * .19), .1, spark, bevel=.02, f=.26)
                self.chip(bone, oval(w * .13, h * .13, 4, 2, x + w * .16, z - h * .17), .1, spark, bevel=.01, f=.25)
                if lid:
                    top = clip(oval(w + 2 * rim + .1, h + 2 * rim + .1, round_, p), h * (.5 - cover), slope * s)
                    self.panel(bone, top, depth + .24, lid, bevel=.07, f=.26)
                    if lash:
                        edge = [q for q in top]
                        a = min(edge, key=lambda q: q[0])
                        c = max(edge, key=lambda q: q[0])
                        self.limb(bone, [(a[0], .24, h * (.5 - cover) + slope * s * a[0]), (c[0], .24, h * (.5 - cover) + slope * s * c[0])],
                                  [.055, .055], [lash], tip=0)
                if low:
                    bottom = [(a, -b) for a, b in clip(oval(w + 2 * rim + .1, h + 2 * rim + .1, round_, p), h * .36)]
                    self.panel(bone, bottom, depth + .16, low, bevel=.06, f=.2)

    def line(self, bone, pts, r, slot, pair=False):
        self.limb(bone, pts, [r * .9] * len(pts), [slot], 0, pair, tip=0)

    def rivet(self, bone, point, normal, r, slot, pair=False, n=6):
        n3 = Vector(normal).normalized()
        c = Vector(point)
        self.tube(bone, [c - n3 * r * .5, c + n3 * r * .7], [r * 1.05, r * .68], [slot], n, pair)

    def collar(self, bone, c, axis, r, h, slot, n=10, pair=False):
        """Flat metal band around a tube."""
        a = Vector(axis).normalized() * h * .5
        c = Vector(c)
        self.tube(bone, [c - a, c + a], [r, r], [slot], n, pair)

    def fringe(self, bone, c, radii, arc, count, length, width, slots, flare=.35, thick=.14, pair=False, wave=.12, belly=.4):
        """Hanging fur or feather locks around an ellipse. arc in degrees, 90 = front; slots alternate as leaf tone sets."""
        for i in range(count):
            a = radians(arc[0] + (arc[1] - arc[0]) * (i + .5) / count)
            out = Vector((cos(a), sin(a), 0))
            base = Vector(c) + Vector((out.x * radii[0], out.y * radii[1], 0))
            size = length * (1 + wave * (-1) ** i)
            tip = base + out * size * flare - UP * size
            self.leaf(bone, base, tip, width, out + UP * .3, slots[i % len(slots)], thick, pair, belly)

    def dot(self, bone, point, normal, size, slot, lift=.1, n=6, pair=False, up=UP):
        """Low hexagonal spot or bead sitting on a surface."""
        w, h = size if isinstance(size, tuple) else (size, size)
        with self.on(point, normal, up):
            self.chip(bone, oval(w, h, n, 2.2), lift + .16, slot, min(w, h) * .16, lift, pair)

    def flower(self, bone, point, normal, r, petal, core, petals=5, pair=False, shade=None, up=UP):
        with self.on(point, normal, up):
            for i in range(petals):
                a = 2 * pi * i / petals + .3
                d = Vector((cos(a), 0, sin(a)))
                self.leaf(bone, d * r * .12, d * r + Vector((0, r * .28, 0)), r * .42, (0, 1, 0), (petal, shade or petal, shade or petal), r * .18, pair, .6)
            self.block(bone, (0, r * .18, 0), (r * .52, r * .4, r * .52), core, r * .16, 1, pair=pair)

    def smile(self, bone, c, w, sag, r, slot, bow=.12):
        """Curved mouth line. bow pushes the middle forward so it follows a round muzzle."""
        pts = []
        for i in range(6):
            t = -1 + 2 * i / 5
            pts.append((c[0] + t * w / 2, c[1] + bow * (1 - t * t), c[2] + sag * t * t))
        self.line(bone, pts, r, slot)

    def grin(self, bone, c, w, h, slot, tongue=None, teeth=None, pitch=0, rim=None):
        """Open half-moon mouth with an optional tongue and tooth bar."""
        with self.at(c, (pitch, 0, 0)):
            half = [(x, -z) for x, z in clip(oval(w, 2 * h, 14, 2.2), 0)]
            if rim:
                self.panel(bone, [(x * 1.12, z * 1.16 + .05) for x, z in half], .2, rim, bevel=.04, f=-.02)
            self.chip(bone, half, .2, slot, bevel=.03, f=.04)
            if tongue:
                self.chip(bone, oval(w * .52, h * .52, 8, 2.2, 0, -h * .68), .1, tongue, bevel=.03, f=.1)
            if teeth:
                self.chip(bone, [(-w * .34, -.02), (-w * .28, -h * .28), (w * .28, -h * .28), (w * .34, -.02)], .1, teeth, bevel=.02, f=.11)
