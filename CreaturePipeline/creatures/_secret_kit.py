"""Sculpting helpers shared by the twelve Secret species. Authoring frame: x lateral, f forward, z up."""
from math import atan2, ceil, cos, exp, pi, sin, sqrt, tau

from mathutils import Matrix, Vector

from generators.blocks import P, rot_matrix
from generators.forms import Shapes, UP, frame

V = Vector


def mix(a, b, t):
    return a + (b - a) * t


def table(rows, t):
    """Piecewise smooth lookup in ((t, value), ...)."""
    if t <= rows[0][0]:
        return rows[0][1]
    for (a, p), (b, q) in zip(rows, rows[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            return p + (q - p) * k * k * (3 - 2 * k)
    return rows[-1][1]


def spline(points, per=4):
    """Catmull-Rom samples through tuples of any size."""
    pts = [tuple(p) for p in points]
    ext = [tuple(2 * a - b for a, b in zip(pts[0], pts[1]))] + pts + [tuple(2 * a - b for a, b in zip(pts[-1], pts[-2]))]
    out = []
    for i in range(1, len(ext) - 2):
        a, b, c, d = ext[i - 1:i + 3]
        for k in range(per):
            t = k / per
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t
                                   + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))
    out.append(pts[-1])
    return out


def arc(c, r, a0, a1, n, z0=0, z1=0, r1=None):
    """Points on a rising planar arc, degrees, 0 = +x and 90 = forward."""
    pts = []
    for i in range(n + 1):
        t = i / n
        a = (a0 + (a1 - a0) * t) * pi / 180
        q = mix(r, r1 if r1 is not None else r, t)
        pts.append((c[0] + q * cos(a), c[1] + q * sin(a), z0 + (z1 - z0) * t))
    return pts


def around(c, rx, rf, deg, z):
    a = deg * pi / 180
    return V((c[0] + rx * cos(a), c[1] + rf * sin(a), z))


def basis(axis, up=UP):
    """Side, up and axis. The side points to +x when axis runs forward."""
    w = V(axis).normalized()
    s = w.cross(V(up))
    if s.length < 1e-3:
        s = w.cross(V((0, 1, 0)) if abs(w.y) < .9 else V((0, 0, 1)))
    s.normalize()
    return s, s.cross(w).normalized(), w


def place(origin, axis, up=UP, scale=1.0):
    """Local (side, along, up) to authoring space, for details on a turned head."""
    s, u, w = basis(axis, up)
    o = V(origin)

    def at(x, d, z):
        return o + (s * x + w * d + u * z) * scale

    def way(x, d, z):
        return s * x + w * d + u * z
    return at, way


class Sculpt(Shapes):
    # ---------- low level ----------
    def section(self, name, part):
        """Run part(self) with its Body geometry in a second static section. It keeps one mesh module under the size
        limit; a section without a pivot never moves, exactly like Body."""
        plain = self.b._bmesh
        self.b._bmesh = lambda bone: plain(name if bone == "Body" else bone)
        self.alias = name
        part(self)
        self.b._bmesh = plain
        self.alias = None

    def mesh(self, bone, *rest, **options):
        super().mesh(getattr(self, "alias", None) or bone if bone == "Body" else bone, *rest, **options)

    def shell(self, bone, verts, faces, slots, out, pair=False, jitter=.03):
        """Open or closed mesh. out is a point the faces turn away from, or a function centre -> direction."""
        pts = [V(v) for v in verts]
        b = self.b
        jit = 1 + b.rng.uniform(-jitter, jitter)
        order = []
        for face in faces:
            q = [pts[i] for i in face]
            c = sum(q, V((0, 0, 0))) / len(q)
            n = V((0, 0, 0))
            for i in range(1, len(q) - 1):
                n += (q[i] - q[0]).cross(q[i + 1] - q[0])
            d = out(c) if callable(out) else c - V(out)
            # The authoring frame is left handed, so the winding flips once more in Blender space.
            order.append(tuple(face) if n.dot(d) < 0 else tuple(reversed(face)))
        twin = bone[:-2] + "_R" if bone.endswith("_L") else bone
        for name, sx in ((bone, 1), (twin, -1)) if pair else ((bone, 1),):
            bm = b._bmesh(name)
            layer = bm.faces.layers.float["jit"]
            made = [bm.verts.new((v.x * sx, -v.y, v.z)) for v in pts]
            for face, slot in zip(order, slots):
                f = bm.faces.new([made[i] for i in (face if sx > 0 else reversed(face))])
                f.material_index = b.slots.index(slot)
                f[layer] = jit

    def mark(self, bone="Body"):
        return len(self.b._bmesh(bone).verts)

    def shift(self, start, move, bone="Body"):
        """Translate everything added to a bone since mark()."""
        d = P(*move)
        for v in list(self.b._bmesh(bone).verts)[start:]:
            v.co += d

    # ---------- wrappers in the authoring frame ----------
    def box(self, bone, c, s, slot, bevel=.06, rot=(0, 0, 0), pair=False, jitter=.03):
        self.b.box(bone, P(*c), s, rot=rot, bevel=bevel, slot=slot, mirror=pair, jitter=jitter)

    def horn(self, bone, a, b, w, slot, tip=0, sides=5, pair=False, jitter=.03):
        self.b.spike(bone, P(*a), P(*b), width=w, tip_width=tip, sides=sides, slot=slot, mirror=pair, jitter=jitter)

    def drop(self, bone, c, size, slot, pair=False, rot=(0, 0, 0)):
        self.b.gem(bone, P(*c), size, rot=rot, slot=slot, mirror=pair)

    def bead(self, bone, c, r, slot, pair=False, n=6, k=4):
        r = r if isinstance(r, tuple) else (r, r, r)
        self.ball(bone, c, r, slot, pair, n, k)

    # ---------- tubes ----------
    def frames(self, pts, up=None, lateral=None):
        """Tangent, side and top for each path point. up=None transports the frame, a vector keeps it level,
        lateral fixes the side axis (the bending plane of a neck or a serpent)."""
        pts = [V(p[:3]) for p in pts]
        out = []
        side = None
        for j in range(len(pts)):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(0, j - 1)]).normalized()
            if lateral is not None:
                s = V(lateral)
            elif up is not None:
                s = d.cross(V(up(pts[j]) if callable(up) else up))
                if s.length < .05:
                    s = side or V((1, 0, 0))
            elif side is None:
                s = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((0, 1, 0)))
            else:
                s = side
            s = (s - d * d.dot(s)).normalized()
            side = s
            out.append((pts[j], d, s, s.cross(d).normalized()))
        return out

    def rope(self, bone, points, slots, n=8, per=4, pair=False, flat=1.0, up=None, cap=True, jitter=.03, lateral=None):
        """Smooth tube through (x, f, z, radius). slots is a slot, a list per segment or f(segment, side, count)."""
        path = spline(points, per) if per > 1 else [tuple(p) for p in points]
        fr = self.frames(path, up, lateral)
        vs, fs, cs = [], [], []
        m = len(path)
        for j, (c, d, s, t) in enumerate(fr):
            for i in range(n):
                a = tau * i / n
                vs.append(c + (s * cos(a) + t * sin(a) * flat) * max(.004, path[j][3]))
                if j:
                    k, l = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((k, l, l + n, k + n))
                    cs.append(slots if isinstance(slots, str) else slots(j - 1, i, m - 1) if callable(slots) else slots[(j - 1) % len(slots)])
        if cap:
            fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
            cs += [cs[0], cs[-1]]
        mids = [fr[f[0] // n][0] for f in fs]
        ends = len(fs) - 2 if cap else len(fs)
        look = {}
        for q, f in enumerate(fs):
            c = sum((vs[i] for i in f), V((0, 0, 0))) / len(f)
            if q >= ends:
                look[tuple(round(x, 5) for x in c)] = -fr[0][1] if q == ends else fr[-1][1]
            else:
                j = f[0] // n
                look[tuple(round(x, 5) for x in c)] = c - (fr[j][0] + fr[j + 1][0]) / 2
        self.shell(bone, vs, fs, cs, lambda c: look[tuple(round(x, 5) for x in c)], pair, jitter)
        return fr, path

    def scales(self, bone, points, rows, cols, a0, a1, slot, lift=.05, per=6, up=(0, 0, 1), shrink=.9, pair=False, flat=1.0,
               peak=1.07, start=0, stop=1, lateral=None):
        """Raised diamond scales over a tube through (x, f, z, radius). slot(row, col) names each one, None skips it."""
        path = spline(points, per)
        fr = self.frames(path, up, lateral)
        # Arc length parameter, so the scales keep an even length.
        dist = [0]
        for a, b in zip(fr, fr[1:]):
            dist.append(dist[-1] + (b[0] - a[0]).length)

        def at(u, angle, extra):
            g = mix(start, stop, u) * dist[-1]
            j = max(0, min(len(dist) - 2, next((i for i, q in enumerate(dist) if q > g), len(dist)) - 1))
            k = min(1.02, (g - dist[j]) / max(1e-6, dist[j + 1] - dist[j]))
            c, s, t = (fr[j][q].lerp(fr[j + 1][q], k) for q in (0, 2, 3))
            r = mix(path[j][3], path[j + 1][3], k)
            a = angle * pi / 180
            o = s * cos(a) + t * sin(a) * flat
            return c + o * (r * extra + lift), o

        vs, fs, cs, look = [], [], [], []
        da, du = (a1 - a0) / cols, 1 / rows
        for r in range(rows):
            for q in range(cols + r % 2):
                name = slot(r, q)
                if not name:
                    continue
                a = a0 + (q + (0 if r % 2 else .5)) * da
                u = (r + .5) * du
                hu, ha = du * shrink, da * .5 * shrink
                if r % 2 and q in (0, cols):
                    ha *= .9
                base = len(vs)
                for uu, aa, e in ((u - hu, a, 1), (u, a + ha, 1), (u + hu, a, 1.02), (u, a - ha, 1), (u + hu * .15, a, peak)):
                    p, o = at(min(1, max(0, uu)), aa, e)
                    vs.append(p)
                look.append(at(u, a, 1)[1])
                fs += [(base + i, base + (i + 1) % 4, base + 4) for i in range(4)]
                cs += [name] * 4
        centre = {}
        for i, f in enumerate(fs):
            c = sum((vs[k] for k in f), V((0, 0, 0))) / 3
            centre[tuple(round(x, 5) for x in c)] = look[i // 4]
        self.shell(bone, vs, fs, cs, lambda c: centre[tuple(round(x, 5) for x in c)], pair, .02)

    def crack(self, bone, points, lateral, marks, width=.05, slot="gold_lit", per=6, up=None, lift=.0, pair=False):
        """Gold seam on a tube: marks = (0..1 along, angle) polylines, kintsugi style."""
        path = spline(points, per)
        fr = self.frames(path, up, lateral)
        out = []
        for u, a in marks:
            g = u * (len(fr) - 1)
            j = min(len(fr) - 2, int(g))
            c, s, t = (fr[j][q].lerp(fr[j + 1][q], g - j) for q in (0, 2, 3))
            r = mix(path[j][3], path[j + 1][3], g - j) + lift
            a *= pi / 180
            out.append(c + (s * cos(a) + t * sin(a)) * r * .985)
        self.rope(bone, [(*p, width * (.35 if i in (0, len(out) - 1) else 1)) for i, p in enumerate(out)], slot, 4, 1, pair, jitter=0)

    # ---------- cloth ----------
    def drape(self, bone, rings, n=20, folds=0, inner=None, phase=0, slot_at=None, pair=False, arc_=None, jitter=.02):
        """Cloth or armour lathe. rings run downwards or upwards: (z, side radius, forward radius, slot, dx, df, fold depth).
        inner closes the last ring with a recessed lining."""
        vs, fs, cs = [], [], []
        for j, ring in enumerate(rings):
            z, rx, rf, slot, dx, df, amp = (tuple(ring) + (0, 0, 0))[:7]
            for i in range(n):
                a = tau * i / n + pi / n
                k = 1 + amp * cos(folds * a + phase)
                vs.append(V((dx + rx * k * cos(a), df + rf * k * sin(a), z)))
                if j:
                    p, q = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((p, q, q + n, p + n))
                    cs.append(slot_at(j, i, slot) if slot_at else slot)
        count = len(rings)
        axis = [V((r[4] if len(r) > 4 else 0, r[5] if len(r) > 5 else 0, r[0])) for r in rings]
        down = 1 if axis[-1].z > axis[0].z else -1
        look = []
        for f in fs:
            c = sum((vs[i] for i in f), V((0, 0, 0))) / 4
            j = f[0] // n
            o = c - (axis[j] + axis[j + 1]) / 2
            # Flat collars and hems need the sideways term to be removed.
            along = axis[j + 1] - axis[j]
            spread = sum((vs[i] - axis[j + 1]).length for i in f[2:]) - sum((vs[i] - axis[j]).length for i in f[:2])
            look.append(V((o.x, o.y, 0)).normalized() * max(along.length, .02) + V((0, 0, -down * spread * .5)))
        fs.append(tuple(range(n)))
        cs.append(cs[0])
        look.append(V((0, 0, -down)))
        if inner:
            last = len(vs) - n
            c = axis[-1]
            z = c.z - down * inner[1]
            for i in range(n):
                p = vs[last + i]
                vs.append(V((c.x + (p.x - c.x) * .8, c.y + (p.y - c.y) * .8, z)))
            for i in range(n):
                p, q = last + i, last + (i + 1) % n
                fs.append((p, q, q + n, p + n))
                cs.append(inner[0])
                m = (vs[p] + vs[q]) / 2 - c
                look.append(V((-m.x, -m.y, down * .5)))
            fs.append(tuple(range(last + n, last + 2 * n)))
            cs.append(inner[0])
            look.append(V((0, 0, down)))
        else:
            fs.append(tuple(range(len(vs) - n, len(vs))))
            cs.append(cs[-2] if len(cs) > 1 else cs[0])
            look.append(V((0, 0, down)))
        self._faced(bone, vs, fs, cs, look, pair, jitter)

    def _faced(self, bone, vs, fs, cs, look, pair=False, jitter=.02):
        it = iter(look)
        self.shell(bone, vs, fs, cs, lambda c: next(it), pair, jitter)

    # ---------- faces ----------
    def decal(self, bone, outline, surf, lift, slot, pair=False, depth=.08, dome=0, back=False):
        """Flat paint on a curved surface: outline of (x, z), surf(x, z) -> forward. Side walls sink into the skin."""
        n = len(outline)
        cx, cz = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
        sgn = -1 if back else 1
        top = [V((x, surf(x, z) + sgn * lift, z)) for x, z in outline]
        low = [V((x, surf(x, z) + sgn * (lift - depth), z)) for x, z in outline]
        mid = V((cx, surf(cx, cz) + sgn * (lift + dome), cz))
        vs = top + low + [mid]
        fs = [(i, (i + 1) % n, 2 * n) for i in range(n)] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        look = [V((0, sgn, 0))] * n
        for i in range(n):
            a, b = outline[i], outline[(i + 1) % n]
            look.append(V((b[1] - a[1], 0, a[0] - b[0])))
        area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
        if area < 0:
            look = look[:n] + [-q for q in look[n:]]
        self._faced(bone, vs, fs, [slot] * len(fs), look, pair, 0)

    def stroke(self, bone, line, surf, lift, slot, pair=False, thick=.05):
        """Thin raised line on a surface. line = (x, z, half width) samples."""
        a, b = [], []
        for i, (x, z, w) in enumerate(line):
            p, q = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
            dx, dz = q[0] - p[0], q[1] - p[1]
            k = sqrt(dx * dx + dz * dz) or 1
            a.append((x - dz / k * w, z + dx / k * w))
            b.append((x + dz / k * w, z - dx / k * w))
        top = [V((x, surf(x, z) + lift, z)) for x, z in a + b]
        low = [V((x, surf(x, z) + lift - thick, z)) for x, z in a + b]
        n, m = len(a), 2 * len(a)
        vs = top + low
        fs, look = [], []
        for i in range(n - 1):
            fs.append((i, i + 1, n + i + 1, n + i))
            look.append(V((0, 1, 0)))
            for s, o in ((0, 1), (n, -1)):
                fs.append((s + i, s + i + 1, m + s + i + 1, m + s + i))
                d = V((a[i][0] - b[i][0], 0, a[i][1] - b[i][1])) + V((a[i + 1][0] - b[i + 1][0], 0, a[i + 1][1] - b[i + 1][1]))
                look.append(d * o)
        for i, o in ((0, -1), (n - 1, 1)):
            fs.append((i, n + i, m + n + i, m + i))
            j = 0 if i == 0 else n - 2
            look.append(V((line[j + 1][0] - line[j][0], 0, line[j + 1][1] - line[j][1])) * o)
        self._faced(bone, vs, fs, [slot] * len(fs), look, pair, 0)

    def head(self, bone, face, slot, cols=(0, .1, .22, .4, .6, .8, .93), back=6, rows=None, slot_at=None):
        """Sculpted head from a Face description. The front half has dense columns, the back is a smooth cap."""
        rows = rows or face.rows
        front = [-c for c in cols[:0:-1]] + list(cols)
        ring = len(front) + back + 1
        vs = []
        for y in rows:
            w, z = face.width(y), face.c.z + y * face.h
            for s in front:
                x = s * w
                vs.append(V((face.c.x + x, face.at(face.c.x + x, z), z)))
            for i in range(back + 1):
                a = pi * i / back
                vs.append(V((face.c.x + w * cos(a), face.c.y - face.back(y) * sin(a), z)))
        fs, cs, look = [], [], []
        mid = V((face.c.x, face.c.y, face.c.z))
        half = len(cols) - 1
        for j in range(len(rows) - 1):
            for i in range(ring):
                p, q = j * ring + i, j * ring + (i + 1) % ring
                c = (vs[p] + vs[q + ring]) / 2
                tone = slot_at((c.x - face.c.x) / face.hw, (c.z - face.c.z) / face.h, c.y > face.c.y) if slot_at else slot
                d = V((c.x - mid.x, c.y - mid.y, (c.z - mid.z) * .4))
                # Mirror the diagonals, so that both cheeks carry the same planes.
                left = i < half if i < 2 * half else i >= 2 * half + (ring - 2 * half) / 2
                tris = ((p, q, p + ring), (q, q + ring, p + ring)) if left else ((p, q, q + ring), (p, q + ring, p + ring))
                fs += tris
                cs += [tone, tone]
                look += [d, d]
        for base, sgn in ((0, -1), ((len(rows) - 1) * ring, 1)):
            c = len(vs)
            y = rows[0] if sgn < 0 else rows[-1]
            vs.append(sum((vs[base + i] for i in range(ring)), V((0, 0, 0))) / ring + V((0, 0, sgn * .04)))
            for i in range(ring):
                fs.append((base + i, base + (i + 1) % ring, c))
                cs.append(slot)
                look.append(V((0, 0, sgn)))
        self._faced(bone, vs, fs, cs, look, False, .0)

    # ---------- figures ----------
    def hand(self, bone, wrist, aim, palm, size, slot, curl=(.25, .2, .25, .35), spread=.32, pair=False, thumb=1, nail=None, skip=()):
        """Slender hand. aim points along the fingers, palm is the palm normal, thumb = +1 or -1 picks the thumb side."""
        w, d = V(wrist), V(aim).normalized()
        p = V(palm)
        p = (p - d * p.dot(d)).normalized()
        s = d.cross(p).normalized() * thumb
        k = size
        # Palm: a tapered six sided slab.
        ring = []
        for u, hw, th in ((-.02, .19, .15), (.24, .3, .15), (.56, .34, .12)):
            c = w + d * u * k
            ring += [c + s * hw * k + p * 0, c + s * hw * .6 * k + p * th * k, c - s * hw * .6 * k + p * th * k,
                     c - s * hw * k, c - s * hw * .6 * k - p * th * k, c + s * hw * .6 * k - p * th * k]
        fs = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(2) for i in range(6)]
        fs += [tuple(range(6)), tuple(range(12, 18))]
        self.shell(bone, ring, fs, [slot] * len(fs), w + d * .28 * k, pair, .0)
        lens = (.5, .6, .56, .42)
        for i in range(4):
            if i in skip:
                continue
            o = (1.5 - i) / 1.5
            a = w + d * .5 * k + s * o * .25 * k
            e = (d + s * o * spread).normalized()
            c = curl[i]
            q1 = a + (e * cos(c) + p * sin(c)) * lens[i] * .52 * k
            q2 = q1 + (e * cos(c * 2.4) + p * sin(c * 2.4)) * lens[i] * .5 * k
            self.rope(bone, [(*a, .085 * k), (*q1, .075 * k), (*q2, .03 * k)], slot if not nail else [slot, nail], 4, 1, pair, jitter=0)
        a = w + d * .12 * k + s * .22 * k
        q1 = a + (s * .75 + d * .55 + p * .25).normalized() * .3 * k
        q2 = q1 + (s * .15 + d * .95 + p * .25).normalized() * .24 * k
        self.rope(bone, [(*a, .1 * k), (*q1, .08 * k), (*q2, .035 * k)], slot if not nail else [slot, nail], 4, 1, pair, jitter=0)

    def snake(self, bone, points, slot_at, head, eye, tongue="tongue", n=6, per=3, pair=False, size=1, heading=None):
        """Serpent lock: tapered body through (x, f, z, radius) that ends in a sculpted head with eyes and tongue.
        Side 1 of 6 is the spine and side 4 the belly."""
        h = V(heading) if heading else V(points[-1][:3]) - V(points[-2][:3])
        h.z = 0
        side = h.normalized().cross(UP)
        fine = spline(points, 8)
        count = per * (len(points) - 1) - 1
        flow = [fine[round(i * (len(fine) - 1) / count)] for i in range(count + 1)]
        fr, path = self.rope(bone, flow, slot_at, n, 1, pair, cap=False, lateral=side)
        c, d, _, t = fr[-1]
        self.snake_head(bone, c, d, size, head, eye, tongue, pair, t, path[-1][3])

    def snake_head(self, bone, c, d, k, head, eye, tongue="tongue", pair=False, up=UP, neck=.1, crest=None):
        top, low, brow = head
        d = V(d).normalized()
        s = d.cross(V(up))
        if s.length < .1:
            s = d.cross(V((0, 1, .1)))
        s.normalize()
        t = s.cross(d).normalized()
        c = V(c) - d * .05
        vs = []
        # Rings: distance, half width, height up, depth down.
        for u, hw, hu, hd in ((0, neck, neck, neck), (.16 * k, .2 * k, .12 * k, .1 * k), (.34 * k, .19 * k, .13 * k, .09 * k),
                              (.52 * k, .11 * k, .075 * k, .07 * k), (.62 * k, .05 * k, .03 * k, .045 * k)):
            q = c + d * u
            vs += [q + s * hw, q + s * hw * .5 + t * hu, q - s * hw * .5 + t * hu, q - s * hw, q - s * hw * .55 - t * hd, q + s * hw * .55 - t * hd]
        fs, cs = [], []
        for j in range(4):
            for i in range(6):
                fs.append((j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i))
                cs.append(low if i in (3, 4, 5) else brow if i == 1 and j < 3 else top)
        fs.append(tuple(range(24, 30)))
        cs.append(top)
        self.shell(bone, vs, fs, cs, c + d * .3 * k, pair, .02)
        for sg in (1, -1):
            e = c + d * .37 * k + s * sg * .135 * k + t * .075 * k
            o = (s * sg * .9 + d * .35 + t * .35).normalized()
            a, b_, _ = o, d, 0
            b_ = (b_ - a * b_.dot(a)).normalized()
            g = a.cross(b_)
            r = .075 * k
            pts = [e + b_ * r * 1.2, e + g * r * .8, e - b_ * r * 1.2, e - g * r * .8, e + a * r * .8]
            self.shell(bone, pts, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [eye] * 4, e - a * r, pair, 0)
        if tongue:
            a = c + d * .58 * k - t * .02 * k
            m = a + d * .2 * k - t * .02 * k
            w = .022 * k
            for sg in (1, -1):
                e = m + d * .13 * k + s * sg * .08 * k - t * .05 * k
                pts = [a + s * w * sg * 1.2, a - t * w * 1.6, a + t * w * 1.2, m + s * sg * w * 1.4 - t * w, m + t * w, e]
                q = (a + m + e) / 3
                self.shell(bone, pts, [(0, 2, 4, 3), (3, 4, 5)], [tongue] * 2, q - s * sg * .001, pair, 0)
                self.shell(bone, pts, [(0, 2, 4, 3), (3, 4, 5)], [tongue] * 2, lambda c_: -((c_ - q) + s * sg * .001), pair, 0)

    # ---------- creature heads ----------
    def form(self, bone, origin, axis, up, rings, n=12, slot_at=None, power=1.0, jitter=.02, pair=False, inner=None):
        """Loft with separate crown and jaw radii. rings = (distance, half width, up, down, slot[, lift[, shift]]).
        power below 1 squares the section. slot_at(ring, side, slot) may repaint a cell; side n/4 is the crown."""
        s, u, w = basis(axis, up)
        o = V(origin)
        vs, fs, cs, look = [], [], [], []
        mids = []
        for j, ring in enumerate(rings):
            d, hw, hu, hd, slot, lift, shift = (tuple(ring) + (0, 0))[:7]
            c = o + w * d + u * lift + s * shift
            mids.append(c)
            for i in range(n):
                a = tau * i / n
                x, y = cos(a), sin(a)
                x, y = abs(x) ** power * (1 if x > 0 else -1), abs(y) ** power * (1 if y > 0 else -1)
                vs.append(c + s * max(.01, hw) * x + u * max(.01, hu if y > 0 else hd) * y)
                if j:
                    p, q = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((p, q, q + n, p + n))
                    cs.append(slot_at(j, i, slot) if slot_at else slot)
        for f in fs:
            c = sum((vs[i] for i in f), V((0, 0, 0))) / 4
            j = f[0] // n
            m = c - (mids[j] + mids[j + 1]) / 2
            along = (mids[j + 1] - mids[j]).dot(w)
            grow = (sum((vs[i] - mids[j + 1]).length for i in f[2:]) - sum((vs[i] - mids[j]).length for i in f[:2])) / 2
            m -= w * m.dot(w)
            look.append(m.normalized() * abs(along) - w * grow * (1 if along >= 0 else -1))
        sgn = 1 if rings[-1][0] >= rings[0][0] else -1
        fs.append(tuple(range(n)))
        cs.append(rings[1][4])
        look.append(-w * sgn)
        if inner:
            # Recessed mouth of a hood, bell or sleeve: inner = (slot, depth, shrink).
            last, m = len(vs) - n, mids[-1]
            for q in (.92, inner[2]):
                vs += [m + (vs[last + i] - m) * q - w * sgn * (inner[1] if q < .9 or inner[2] >= .9 else 0) for i in range(n)]
            for h, lip in ((last, True), (last + n, False)):
                for i in range(n):
                    p, q = h + i, h + (i + 1) % n
                    fs.append((p, q, q + n, p + n))
                    cs.append(rings[-1][4] if lip else inner[0])
                    look.append(w * sgn if lip else w * sgn * .3 - ((vs[p] + vs[q]) / 2 - m))
            fs.append(tuple(range(last + 2 * n, last + 3 * n)))
            cs.append(inner[0])
        else:
            fs.append(tuple(range(len(vs) - n, len(vs))))
            cs.append(rings[-1][4])
        look.append(w * sgn)
        self._faced(bone, vs, fs, cs, look, pair, jitter)

    def orb(self, bone, c, r, look, iris, white="ink", pupil="ink", lid=None, stern=.3, slit=False, pair=False, wide=46, n=12, shine="white",
            open_=58, up=UP, glint=(-.42, .5)):
        """Compact glossy eye: ball, iris, pupil and two catchlights, optional heavy lid."""
        w = V(look).normalized()
        c = V(c)
        self.shell_cap(bone, c, r, w, 112, white, pair, n, 4, up)
        self.shell_cap(bone, c, r * 1.05, w, wide, iris, pair, n, 2, up)
        if slit:
            self.shell_cap(bone, c, r * 1.12, w, wide * .74, pupil, pair, 8, 2, up, squash=.26)
        else:
            self.shell_cap(bone, c, r * 1.09, w, wide * .60, pupil, pair, 10, 2, up)
        s, u, _ = basis(w, up)
        self.shell_cap(bone, c, r * 1.14, w + s * glint[0] * .8 + u * glint[1] * .8, 13, shine, pair, 7, 1, up)
        self.shell_cap(bone, c, r * 1.13, w - s * glint[0] * .5 - u * glint[1] * .6, 7, shine, pair, 5, 1, up)
        if lid:
            self.cap(bone, c, r * 1.17, (V(up) + s * stern * (1 if c.x >= 0 else -1) + w * .25), open_, lid, pair, 12, 3, .06)

    def shell_cap(self, bone, c, r, axis, angle, slot, pair=False, n=12, k=2, up=UP, squash=1.0):
        """Open spherical cap. squash narrows it sideways (slit pupils)."""
        s, u, w = basis(axis, up)
        c = V(c)
        vs, fs = [c + w * r], []
        for j in range(1, k + 1):
            a = angle * pi / 180 * j / k
            for i in range(n):
                t = tau * i / n
                d = w * cos(a) + (s * cos(t) * squash + u * sin(t)) * sin(a)
                vs.append(c + d.normalized() * r)
                p, q = 1 + (j - 1) * n + i, 1 + (j - 1) * n + (i + 1) % n
                fs.append((0, p, q) if j == 1 else (p - n, q - n, q, p))
        self.shell(bone, vs, fs, [slot] * len(fs), c, pair, 0)

    def plume(self, bone, base, bend, tip, width, normal, slots, eye=None, pair=False, thick=.07, tipslot=None):
        """Long curved feather in three sections with a raised shaft and an optional eye spot."""
        pts = [V(p[:3]) for p in spline([base, bend, tip], 2)]
        n0 = V(normal).normalized()
        light, dark, under = slots
        vs, fs, cs, look = [], [], [], []
        wide = (.35, .8, 1, .82, .02)
        for j, p in enumerate(pts):
            d = (pts[min(j + 1, 4)] - pts[max(j - 1, 0)]).normalized()
            n = (n0 - d * n0.dot(d)).normalized()
            s = d.cross(n)
            w = width * wide[j]
            vs += [p - s * w - n * thick * .3, p + n * thick, p + s * w - n * thick * .3, p - n * thick * .9]
            if j:
                a, b = (j - 1) * 4, j * 4
                fin = tipslot if tipslot and j == 4 else None
                for (q, r), slot, o in (((0, 1), light, n - s * .2), ((1, 2), dark, n + s * .2), ((2, 3), under, -n + s * .2), ((3, 0), under, -n - s * .2)):
                    fs.append((a + q, a + r, b + r, b + q))
                    cs.append(fin or slot)
                    look.append(o)
        self._faced(bone, vs, fs, cs, look, pair, .03)
        if eye:
            c = pts[3] + n0 * thick * 1.1
            d = (pts[4] - pts[2]).normalized()
            s = d.cross(n0).normalized()
            for scale, slot, lift in ((1, eye[0], .02), (.55, eye[1], .05)):
                ring = [c + n0 * lift + (d * cos(tau * i / 6) * 1.3 + s * sin(tau * i / 6)) * width * .52 * scale for i in range(6)] + [c + n0 * (lift + .05)]
                self.shell(bone, ring, [(i, (i + 1) % 6, 6) for i in range(6)], [slot] * 6, lambda q, n=n0: n, pair, 0)

    # ---------- ornament ----------
    def flame(self, bone, base, height, width, slots, lean=(0, 0), n=6, pair=False):
        """Teardrop flame with a curled tip. slots = (outer, inner) with the inner core nested in front."""
        x, f, z = base
        for k, (slot, q) in enumerate(zip(slots, (1, .62, .36))):
            o = .16 * width * k
            pts = [(x, f + o, z, .34 * width * q), (x - lean[0] * .15 * q, f + o, z + height * .2 * q, .5 * width * q),
                   (x + lean[0] * .3 * q, f + o + lean[1] * .3, z + height * .5 * q, .34 * width * q),
                   (x + lean[0] * .5 * q, f + o + lean[1] * .7, z + height * .78 * q, .15 * width * q),
                   (x + lean[0] * q, f + o + lean[1], z + height * q, .01)]
            self.rope(bone, pts, slot, n, 1, pair, jitter=0)

    def chain(self, bone, points, r, slot, per=5, pair=False, n=4, jewel=None):
        """Row of small beads along a curve."""
        for i, p in enumerate(spline(points, per)):
            self.drop(bone, p, (r * 2, r * 2, r * 2.2), jewel if jewel and i % 2 else slot, pair)

    def crest(self, bone, base, tips, slots, width, normal, thick=.1, pair=False, belly=.55, droop=0):
        for i, tip in enumerate(tips):
            self.leaf(bone, base, tip, width, normal, slots[i % len(slots)], thick, pair, belly, droop)

    def lathe(self, bone, c, profile, slot, n=10, pair=False, axis=(0, 0, 1)):
        """Turned solid: profile = (height, radius[, slot])."""
        self.loft(bone, c, [(h, r, r, (q[0] if q else slot)) for h, r, *q in profile], axis, (0, 1, 0), n, pair)


class Face:
    """Analytic head: width, front and back profiles plus nose, sockets, cheeks and chin, all in half heights."""

    def __init__(self, c, hw, front, back, h, rows=None, nose=.2, socket=.07, cheek=.05, eye=(.4, .06), wide=None, power=2.5,
                 nose_y=(.2, -.3), nose_w=.12, muzzle=.05, chin=.06, brow=.05):
        self.c, self.hw, self.hf, self.hb, self.h = V(c), hw, front, back, h
        self.power = power
        self.nose, self.socket, self.cheek, self.eye = nose, socket, cheek, eye
        self.nose_y, self.nose_w, self.muzzle, self.chin, self.brow = nose_y, nose_w, muzzle, chin, brow
        self.rows = rows or (-1, -.93, -.8, -.66, -.52, -.4, -.3, -.2, -.08, .06, .2, .34, .5, .68, .84, .96)
        self.wide = wide or ((-1, .2), (-.93, .34), (-.8, .5), (-.6, .68), (-.3, .86), (0, .95), (.3, 1), (.6, .93), (.84, .66), (.96, .34), (1, .1))
        self.deep = ((-1, .56), (-.9, .84), (-.6, .86), (-.2, .92), (.1, .95), (.35, 1), (.6, .93), (.84, .66), (.96, .34), (1, .1))
        self.rear = ((-1, .1), (-.8, .2), (-.5, .42), (-.2, .74), (.2, .98), (.5, 1), (.84, .68), (.96, .34), (1, .1))

    def width(self, y):
        return self.hw * table(self.wide, y)

    def back(self, y):
        return self.hb * table(self.rear, y)

    def at(self, x, z):
        y = (z - self.c.z) / self.h
        u = abs(x - self.c.x)
        w = self.width(y)
        base = self.hf * table(self.deep, y) * max(0, 1 - min(1, u / w) ** self.power) ** .5
        q = u / self.hw
        top, tip = self.nose_y
        t = (top - y) / (top - tip)
        ridge = 0 if t < 0 else .25 + .75 * t if t < 1 else max(0, 1 - (t - 1) * 3.4)
        base += self.nose * ridge * exp(-(q / (self.nose_w * (1 + .45 * max(0, min(1, t))))) ** 2)
        ex, ey = self.eye
        base -= self.socket * exp(-((q - ex) / .24) ** 2 - ((y - ey) / .17) ** 2)
        base += self.brow * exp(-((q - ex * .95) / .3) ** 2 - ((y - ey - .24) / .08) ** 2)
        base += self.cheek * exp(-((q - .56) / .2) ** 2 - ((y + .26) / .16) ** 2)
        base += self.muzzle * exp(-(q / .3) ** 2 - ((y + .56) / .16) ** 2)
        base += self.chin * exp(-(q / .2) ** 2 - ((y + .88) / .1) ** 2)
        return self.c.y + base

    def p(self, x, y):
        """Local (fraction of half width, fraction of half height) to authoring (x, z)."""
        return (self.c.x + x * self.hw, self.c.z + y * self.h)

    def pts(self, points):
        return [self.p(*q) for q in points]
