"""Closed organic and ornamental forms on top of blocks.Builder. Authoring frame (x, forward, up).
Every method takes the owning bone first and pair=True to mirror an "_L" form onto its "_R" twin."""
from math import sin, cos, pi, sqrt
import bmesh
from mathutils import Vector
from generators.blocks import P

UP = Vector((0, 0, 1))


def frame(normal, up=UP):
    n = Vector(normal).normalized()
    side = Vector(up).cross(n)
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    return side, n.cross(side).normalized(), n


class Forms:
    def __init__(self, builder):
        self.b = builder

    def mesh(self, bone, verts, faces, slots, pair=False, jitter=.03):
        bm = bmesh.new()
        vs = [bm.verts.new(P(*v)) for v in verts]
        for face, slot in zip(faces, slots):
            f = bm.faces.new([vs[i] for i in face])
            f.material_index = self.b.slots.index(slot)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        used = [f.material_index for f in bm.faces]
        self.b._commit(bm, bone, slots[0], jitter, pair)
        twin = bone[:-2] + "_R" if bone.endswith("_L") else bone
        for key in {bone, twin} if pair else {bone}:
            count = 2 if pair and twin == bone else 1
            layer = self.b.bm[key].faces
            for f, m in zip(layer[:][-len(used) * count:], used * count):
                f.material_index = m

    def ball(self, bone, c, r, slot, pair=False, n=12, k=8, low=None):
        """Ellipsoid. low=(slot, fraction) recolours the bottom rings."""
        vs, fs, cs = [(c[0], c[1], c[2] - r[2])], [], []
        for j in range(1, k):
            a = pi * j / k
            for i in range(n):
                t = 2 * pi * i / n
                vs.append((c[0] + r[0] * sin(a) * cos(t), c[1] + r[1] * sin(a) * sin(t), c[2] - r[2] * cos(a)))
                u, v = 1 + (j - 1) * n + i, 1 + (j - 1) * n + (i + 1) % n
                fs.append((u, v, 0) if j == 1 else (u, v, v - n, u - n))
                cs.append(low[0] if low and j <= low[1] * k else slot)
        vs.append((c[0], c[1], c[2] + r[2]))
        top = 1 + (k - 2) * n
        for i in range(n):
            fs.append((top + i, top + (i + 1) % n, len(vs) - 1))
            cs.append(slot)
        self.mesh(bone, vs, fs, cs, pair)

    def tube(self, bone, path, radii, slots, n=10, pair=False, flat=1.0):
        """Capped tube. slots cycle per segment; flat squashes the second cross axis."""
        pts = list(map(Vector, path))
        axis = Vector((1, 0, 0))
        vs, fs, cs = [], [], []
        for j, c in enumerate(pts):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(0, j - 1)]).normalized()
            if abs(axis.dot(d)) > .97:
                axis = Vector((0, 0, 1))
            axis = (axis - d * d.dot(axis)).normalized()
            cross = d.cross(axis)
            for i in range(n):
                a = 2 * pi * i / n
                vs.append(c + radii[j] * (axis * cos(a) + cross * sin(a) * flat))
                if j:
                    k, l = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((k, l, l + n, k + n))
                    cs.append(slots[(j - 1) % len(slots)])
        fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
        self.mesh(bone, vs, fs, cs + [slots[0], slots[(len(pts) - 2) % len(slots)]], pair)

    def ring(self, bone, c, axis, r, thick, slot, n=16, m=6, pair=False, squash=1.0, arc=None, up=UP):
        """Torus (or an open arc=(from, to) in turns) around axis. squash scales the second radius."""
        a0, a1 = arc or (0, 1)
        s, u, w = frame(axis, up)
        vs, fs = [], []
        count = n + 1 if arc else n
        for i in range(count):
            a = 2 * pi * (a0 + (a1 - a0) * i / n)
            out = (s * cos(a) + u * sin(a) * squash)
            centre = Vector(c) + out * r
            o = out.normalized()
            for j in range(m):
                t = 2 * pi * (j + .5) / m
                vs.append(centre + (o * cos(t) + w * sin(t)) * thick)
        for i in range(n):
            k = (i + 1) % count
            for j in range(m):
                l = (j + 1) % m
                fs.append((i * m + j, k * m + j, k * m + l, i * m + l))
        if arc:
            fs += [tuple(range(m)), tuple(range(n * m, n * m + m))]
        self.mesh(bone, vs, fs, [slot] * len(fs), pair)

    def cap(self, bone, c, r, axis, angle, slot, pair=False, n=12, k=3, depth=.1, up=UP):
        """Spherical cap of half-angle (degrees) around axis, with a solid base. r is a scalar."""
        s, u, w = frame(axis, up)
        c = Vector(c)
        ang = angle * pi / 180
        vs, fs = [c + w * r], []
        for j in range(1, k + 1):
            a = ang * j / k
            for i in range(n):
                t = 2 * pi * i / n
                vs.append(c + (w * cos(a) + (s * cos(t) + u * sin(t)) * sin(a)) * r)
                p, q = 1 + (j - 1) * n + i, 1 + (j - 1) * n + (i + 1) % n
                fs.append((0, p, q) if j == 1 else (p - n, q - n, q, p))
        base = len(vs)
        for i in range(n):
            t = 2 * pi * i / n
            vs.append(c + (w * cos(ang) + (s * cos(t) + u * sin(t)) * sin(ang)) * r * (1 - depth))
            p, q = base - n + i, base - n + (i + 1) % n
            fs.append((p, q, q + n, p + n))
        fs.append(tuple(range(base, base + n)))
        self.mesh(bone, vs, fs, [slot] * len(fs), pair, 0)

    def plate(self, bone, c, width, down, out, slots=("jade", "light", "dark"), edge="gold", pair=True, rim=.16):
        """Carved pointed scale: raised centre ridge and a contrasting lower lip.
        width = half width vector, down = towards the tip, out = thickness."""
        c, w, h, o = map(Vector, (c, width, down, out))
        v = [c - w * .8 - h * .55, c - h * .78, c + w * .8 - h * .55, c + w - h * .02, c + w * .62 + h * .6,
             c + h, c - w * .62 + h * .6, c - w - h * .02]
        n = len(v)
        vs = v + [c + (x - c) * (1 - rim) + o * .5 for x in v] + [c + o - h * .12]
        fs, cs = [], []
        tone = [2, 1, 0, 0, 2, 0, 1, 1]
        for i in range(n):
            j = (i + 1) % n
            fs += [(i, j, j + n, i + n), (n + i, n + j, 2 * n)]
            cs += [edge if 2 <= i <= 6 else slots[2], slots[tone[i]]]
        fs.append(tuple(range(n - 1, -1, -1)))
        cs.append(slots[2])
        self.mesh(bone, vs, fs, cs, pair)

    def jewel(self, bone, c, normal, r, slot, setting="gold", pair=False, n=8, up=UP, tall=1.0):
        """Cut cabochon in a raised setting."""
        s, u, w = frame(normal, up)
        c = Vector(c)
        turn = 0 if n == 4 else .5
        for scale, lift, height, color, close in ((1.32, -.12, .3, setting, .88), (1, .1, .36, slot, .56)):
            vs = []
            for h, q in ((lift, 1), (lift + height, close)):
                vs += [c + (s * cos(2 * pi * (i + turn) / n) + u * sin(2 * pi * (i + turn) / n) * tall) * r * scale * q + w * r * h for i in range(n)]
            fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))]
            self.mesh(bone, vs, fs, [color] * len(fs), pair, .02)

    def sheet(self, bone, grid, thick, slot_at, pair=False):
        """Closed slab from a grid[u][v] of points. thick(i, j) or scalar; slot_at(i, j, front) names each cell."""
        nu, nv = len(grid), len(grid[0])
        g = [[Vector(p) for p in row] for row in grid]
        t = thick if callable(thick) else (lambda i, j: thick)
        front, back = [], []
        for i in range(nu):
            for j in range(nv):
                du = g[min(i + 1, nu - 1)][j] - g[max(0, i - 1)][j]
                dv = g[i][min(j + 1, nv - 1)] - g[i][max(0, j - 1)]
                n = du.cross(dv).normalized() * t(i, j) * .5
                front.append(g[i][j] + n)
                back.append(g[i][j] - n)
        k = nu * nv
        fs, cs = [], []
        at = lambda i, j: i * nv + j
        for i in range(nu - 1):
            for j in range(nv - 1):
                q = (at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
                fs += [q, tuple(x + k for x in reversed(q))]
                cs += [slot_at(i, j, True), slot_at(i, j, False)]
        loop = [at(i, 0) for i in range(nu)] + [at(nu - 1, j) for j in range(1, nv)] \
            + [at(i, nv - 1) for i in range(nu - 2, -1, -1)] + [at(0, j) for j in range(nv - 2, 0, -1)]
        edge = slot_at(-1, -1, True)
        for a, b in zip(loop, loop[1:] + loop[:1]):
            fs.append((a, b, b + k, a + k))
            cs.append(edge)
        self.mesh(bone, front + back, fs, cs, pair)

    def vein(self, bone, ball, points, thick, slot, pair=False, lift=.03):
        """Inlaid line that follows an ellipsoid ball=(centre, radii). points are (x, f, z) near its surface."""
        c, r = map(Vector, ball)
        path = []
        for p in points:
            d = Vector(p) - c
            k = 1 / sqrt(sum((d[i] / r[i]) ** 2 for i in range(3)))
            path.append(c + d * k * (1 + lift / max(r)))
        w = [thick * (.45 if i in (0, len(path) - 1) else 1) for i in range(len(path))]
        self.tube(bone, path, w, [slot], n=3, pair=pair)


def on_ball(ball, azimuth, elevation, lift=0):
    """Point and outward normal on an ellipsoid. azimuth 0 = +x side, 90 = forward; degrees."""
    c, r = map(Vector, ball)
    a, e = azimuth * pi / 180, elevation * pi / 180
    d = Vector((cos(a) * cos(e), sin(a) * cos(e), sin(e)))
    p = Vector((d.x * r.x, d.y * r.y, d.z * r.z))
    n = Vector((d.x / r.x, d.y / r.y, d.z / r.z)).normalized()
    return c + p + n * lift, n


def turned(axis, up=UP):
    """Basis (side, up, axis) as three vectors for forms that stand along axis."""
    return frame(axis, up)


class Shapes(Forms):
    """Forms plus lathes, plates, feathers, gears and character eyes."""

    def loft(self, bone, origin, rings, axis=(0, 0, 1), up=(0, 1, 0), n=16, pair=False):
        """Lathe along axis. rings = (distance, side radius, up radius, slot[, side offset, up offset]). slot colours
        the band that ends at that ring."""
        s, u, w = frame(axis, up)
        o = Vector(origin)
        vs, fs, cs = [], [], []
        for j, ring in enumerate(rings):
            d, rs, ru, slot = ring[:4]
            ox, oy = ring[4:6] if len(ring) > 4 else (0, 0)
            for i in range(n):
                a = 2 * pi * i / n
                vs.append(o + w * d + s * (ox + max(rs, .02) * cos(a)) + u * (oy + max(ru, .02) * sin(a)))
                if j:
                    k, l = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    fs.append((k, l, l + n, k + n))
                    cs.append(slot)
        fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
        self.mesh(bone, vs, fs, cs + [rings[1][3], rings[-1][3]], pair)

    def slab(self, bone, outline, thick, slot, rim=None, pair=False, normal=None, bulge=0):
        """Extruded planar outline (list of points). bulge raises a centre point on the front face."""
        pts = [Vector(p) for p in outline]
        c = sum(pts, Vector()) / len(pts)
        n = Vector(normal).normalized() if normal else (pts[1] - pts[0]).cross(pts[2] - pts[1]).normalized()
        h = n * thick * .5
        k = len(pts)
        vs = [p + h for p in pts] + [p - h for p in pts]
        fs = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
        cs = [rim or slot] * k
        if bulge:
            vs.append(c + h + n * bulge)
            fs += [(i, (i + 1) % k, 2 * k) for i in range(k)]
            cs += [slot] * k
        else:
            fs.append(tuple(range(k)))
            cs.append(slot)
        fs.append(tuple(range(2 * k - 1, k - 1, -1)))
        cs.append(rim or slot)
        self.mesh(bone, vs, fs, cs, pair)

    def star(self, bone, c, normal, r, slot, thick=.2, points=5, inner=.45, rim=None, pair=False, up=UP, turn=0):
        s, u, w = frame(normal, up)
        c = Vector(c)
        ring = []
        for i in range(points * 2):
            a = pi * i / points + pi / 2 + turn
            q = r if i % 2 == 0 else r * inner
            ring.append(c + (s * cos(a) + u * sin(a)) * q)
        self.slab(bone, ring, thick, slot, rim, pair, w, thick * .9)

    def gear(self, bone, c, axis, r, thick, slot, teeth=8, rim=None, pair=False, up=UP):
        s, u, w = frame(axis, up)
        c = Vector(c)
        ring = []
        for i in range(teeth):
            for t, q in ((-.3, .78), (-.18, 1), (.18, 1), (.3, .78)):
                a = 2 * pi * (i + t) / teeth
                ring.append(c + (s * cos(a) + u * sin(a)) * r * q)
        self.slab(bone, ring, thick, slot, rim, pair, w)

    def leaf(self, bone, base, tip, width, normal, slots, thick=.18, pair=False, belly=.45, droop=0):
        """Feather, fur lock or petal: ridge on top, two tones. slots = (light half, dark half, underside)."""
        b, t = Vector(base), Vector(tip)
        d = t - b
        n = Vector(normal)
        n = (n - d.normalized() * n.dot(d.normalized())).normalized()
        s = d.normalized().cross(n)
        m = b + d * belly - n * droop
        q = b + d * .82 - n * droop * .6
        vs = [b - s * width * .5, m - s * width, q - s * width * .55, t, q + s * width * .55, m + s * width, b + s * width * .5,
              b + n * thick, m + n * thick * 1.5, q + n * thick, m - n * thick * .3]
        fs = [(0, 1, 8, 7), (1, 2, 9, 8), (2, 3, 9), (7, 8, 5, 6), (8, 9, 4, 5), (9, 3, 4), (0, 7, 6),
              (1, 0, 10), (2, 1, 10), (3, 2, 10), (4, 3, 10), (5, 4, 10), (6, 5, 10), (0, 6, 10)]
        l, k, u = slots
        self.mesh(bone, vs, fs, [l, l, l, k, k, k, u] + [u] * 7, pair)

    def coil(self, bone, a, b, r, thick, slot, turns=4, n=10, pair=False, r2=None):
        """Stacked spring rings between two points."""
        p, q = Vector(a), Vector(b)
        for i in range(turns):
            t = (i + .5) / turns
            self.ring(bone, p.lerp(q, t), q - p, r + ((r2 or r) - r) * t, thick, slot, n, 4, pair, up=(0, 1, .01))

    def eye(self, bone, lid, c, r, look, iris, skin, socket="ink", stern=.3, open_=55, pair=True, wide=41, pupil=27, white=False):
        """Ink orb with iris, pupil and two catchlights, plus a rotating eyelid. Returns the lid pivot."""
        look = Vector(look)
        c = Vector(c)
        self.ball(bone, c, (r, r, r), "white" if white else socket, pair, 10, 8)
        self.cap(bone, c, r * 1.07, look + Vector((-.03, 0, -.14)), wide, iris, pair, 14, 2)
        self.cap(bone, c, r * 1.095, look + Vector((-.05, 0, -.04)), pupil, "ink", pair, 12, 2)
        self.cap(bone, c, r * 1.12, look + Vector((-.24, 0, .3)), 13, "white", pair, 8, 2)
        self.cap(bone, c, r * 1.12, look + Vector((.16, 0, -.28)), 6.5, "white", pair, 6, 1)
        if lid:
            self.cap(lid, c, r * 1.17, (-stern, .36, .95), open_, skin, pair, 12, 4, .06)

    def seam(self, bone, inner, outer, r, slot, n=28, pair=False, cut=None):
        """Piping along the line where ellipsoid outer emerges from ellipsoid inner (outer sits further forward)."""
        (c, q), (d, k) = [tuple(map(Vector, e)) for e in (outer, inner)]
        pts = []
        for i in range(n + 1):
            a = 2 * pi * i / n
            for j in range(1, 60):
                e = pi * j / 60
                p = c + Vector((q.x * sin(e) * cos(a), q.y * cos(e), q.z * sin(e) * sin(a)))
                if sum(((p[m] - d[m]) / k[m]) ** 2 for m in range(3)) < 1:
                    break
            if cut is None or p.z > cut:
                pts.append(p)
        self.tube(bone, pts, [r] * len(pts), [slot], 5, pair)
