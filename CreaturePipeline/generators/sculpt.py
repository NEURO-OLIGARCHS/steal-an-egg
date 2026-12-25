"""Smooth sculpts with one painted texture. Authoring frame: x lateral, f forward, z up, feet on z = 0, faces +f.

A spec in sculpts/<key lowercase>.py defines SIZE (texture), TRIS (budget), PIVOTS and sculpt(s), and optionally
paint(s, p, n, part) for organic skin. Organic pieces of one section melt together (voxel remesh, smoothing).
Crisp pieces (claws, teeth, plates, flames, cloth) keep their own shape and are painted by colour ramps along t.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

V = Vector


def rgb(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def mix(a, b, t):
    t = np.asarray(t)
    # Colours need a trailing axis. Two plain per-texel arrays do not.
    if t.ndim == 1 and any(np.ndim(q) == 2 or np.shape(q) == (3,) for q in (a, b)):
        t = t[:, None]
    return a + (b - a) * t


def step(a, b, x):
    x = np.clip((np.asarray(x) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def ramp(stops, x):
    """stops = [(position, 'rrggbb'), ...] sampled with smooth interpolation."""
    x = np.asarray(x)
    xs = [q[0] for q in stops]
    cols = np.array([rgb(q[1]) for q in stops])
    return np.stack([np.interp(x, xs, cols[:, i]) for i in range(3)], -1)


def spline(points, per=5):
    pts = [np.array(p, float) for p in points]
    ext = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        a, b, c, d = ext[i - 1:i + 3]
        for k in range(per):
            t = k / per
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [pts[-1]]


def noise(p, scale=1.0, seed=0, octaves=3):
    """Cheap smooth value noise from layered sines, about -1..1."""
    rng = np.random.default_rng(seed)
    out = np.zeros(len(p))
    amp = 1.0
    total = 0
    for o in range(octaves):
        for _ in range(4):
            k = rng.normal(size=3)
            k = k / np.linalg.norm(k) * scale * 2 ** o * rng.uniform(1.6, 3.2)
            out += amp * np.sin(p @ k + rng.uniform(0, 6.28))
        total += amp * 2.4
        amp *= .5
    return out / total


class Sculpt:
    def __init__(self, seed=3):
        self.rng = random.Random(seed)
        self.pieces = []  # section, verts, faces, t per vertex, skin

    # ------------------------------------------------------------ base
    def add(self, section, verts, faces, t, skin, mirror):
        self.pieces.append((section, [V(v) for v in verts], faces, list(t), skin))
        if mirror:
            twin = section[:-2] + "_R" if section.endswith("_L") else section
            self.pieces.append((twin, [V((-v[0], v[1], v[2])) for v in verts], [tuple(reversed(f)) for f in faces], list(t), skin))

    def tube(self, path, radii, skin="skin", sec="Body", m=False, n=12, flat=1.0, up=(0, 0, 1), per=4, round_=True, twist=0, profile=None):
        """Sweep. path and radii are smoothed together. radii may be numbers or (side, up) pairs."""
        rows = [tuple(p) + (r if isinstance(r, (tuple, list)) else (r, r * flat)) for p, r in zip(path, radii)]
        s = spline(rows, per) if per > 1 else [np.array(r, float) for r in rows]
        pts = [V(r[:3]) for r in s]
        rad = [(max(r[3], .004), max(r[4], .004)) for r in s]
        ts = [i / (len(s) - 1) for i in range(len(s))]
        if round_:
            for end in (0, -1):
                d = (pts[end] - pts[1 if end == 0 else -2]).normalized()
                a = pts[end]
                ra, rb = rad[end]
                extra = [(a + d * min(ra, rb) * q, (ra * w, rb * w), ts[end]) for q, w in ((.5, .86), (.85, .5), (.98, .14))]
                for e in extra:
                    if end == 0:
                        pts.insert(0, e[0]); rad.insert(0, e[1]); ts.insert(0, e[2])
                    else:
                        pts.append(e[0]); rad.append(e[1]); ts.append(e[2])
        verts, tv, faces = [], [], []
        side = None
        u0 = V(up)
        for j, c in enumerate(pts):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(0, j - 1)])
            d = d.normalized() if d.length > 1e-6 else V((0, 0, 1))
            if side is None:
                side = d.cross(u0)
                if side.length < .05:
                    side = d.cross(V((0, 1, 0)) if abs(d.y) < .8 else V((1, 0, 0)))
            side = (side - d * side.dot(d)).normalized()
            w = side.cross(d).normalized()
            turn = twist * ts[j]
            for i in range(n):
                a = 2 * math.pi * i / n + turn
                k = profile(a, ts[j]) if profile else 1
                verts.append(c + side * math.cos(a) * rad[j][0] * k + w * math.sin(a) * rad[j][1] * k)
                tv.append(ts[j])
        for j in range(len(pts) - 1):
            for i in range(n):
                k = (i + 1) % n
                faces.append((j * n + i, j * n + k, j * n + n + k, j * n + n + i))
        faces += [tuple(range(n - 1, -1, -1)), tuple(range(len(verts) - n, len(verts)))]
        self.add(sec, verts, faces, tv, skin, m)

    def ball(self, c, r, skin="skin", sec="Body", m=False, rot=(0, 0, 0), n=16, k=10):
        """Ellipsoid. rot = pitch, roll, yaw degrees."""
        if isinstance(r, (int, float)):
            r = (r, r, r)
        q = Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y") @ Matrix.Rotation(math.radians(rot[0]), 3, "X")
        verts, faces, t = [], [], []
        for j in range(k + 1):
            a = math.pi * j / k
            for i in range(n):
                b = 2 * math.pi * i / n
                s = max(math.sin(a), .02)
                verts.append(V(c) + q @ V((r[0] * s * math.cos(b), r[1] * s * math.sin(b), -r[2] * math.cos(a))))
                t.append(j / k)
        for j in range(k):
            for i in range(n):
                l = (i + 1) % n
                faces.append((j * n + i, j * n + l, j * n + n + l, j * n + n + i))
        faces += [tuple(range(n - 1, -1, -1)), tuple(range(k * n, k * n + n))]
        self.add(sec, verts, faces, t, skin, m)

    def spike(self, a, b, r, skin="claw", sec="Body", m=False, bend=(0, 0, 0), n=8, flat=1.0, up=(0, 0, 1), rows=4):
        """Tapered curved horn, claw, tooth or thorn. bend moves the middle."""
        a, b = V(a), V(b)
        mid = (a + b) / 2 + V(bend)
        path, rad = [], []
        for i in range(rows + 1):
            t = i / rows
            path.append(a * (1 - t) ** 2 + mid * 2 * t * (1 - t) + b * t * t)
            rad.append(r * (1 - t) ** .8 + .006)
        self.tube(path, rad, skin, sec, m, n, flat, up, 1, False)

    def flame(self, a, b, w, skin="flame", sec="Body", m=False, bend=(0, 0, 0), curl=(0, 0, 0), side=(1, 0, 0), thick=.42, n=10, rows=8):
        """Flat teardrop tongue: swells after the root, then runs into a curling tip."""
        a, b = V(a), V(b)
        p1, p2 = a.lerp(b, .35) + V(bend), a.lerp(b, .75) + V(bend) * .6 - V(curl)
        path, rad = [], []
        for i in range(rows + 1):
            t = i / rows
            path.append(a * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + b * t ** 3)
            k = (.62 + 1.5 * t) * (1 - t) ** 1.05 if t < 1 else 0
            rad.append((w * k * thick + .01, w * k + .01))
        d = (b - a).normalized()
        up = V(side).cross(d)
        self.tube(path, rad, skin, sec, m, n, 1, up if up.length > .01 else (0, 0, 1), 1, False)

    def rock(self, c, r, skin="rock", sec="Body", m=False, rot=(0, 0, 0), cuts=9, seed=0, point=None):
        """Faceted boulder or armour chunk. point pulls the surface into a peak."""
        rng = random.Random(seed * 77 + 5)
        q = Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y") @ Matrix.Rotation(math.radians(rot[0]), 3, "X")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        for _ in range(cuts):
            d = V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            h = rng.uniform(.66, .88)
            for v in bm.verts:
                e = v.co.dot(d) - h
                if e > 0:
                    v.co -= d * e
        if point:
            d = V(point).normalized()
            for v in bm.verts:
                e = max(0, v.co.normalized().dot(d))
                v.co += V(point) * e ** 6
        bm.verts.index_update()
        verts = [V(c) + q @ V((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) for v in bm.verts]
        faces = [tuple(v.index for v in f.verts) for f in bm.faces]
        t = [(v.co.z + 1) / 2 for v in bm.verts]
        bm.free()
        self.add(sec, verts, faces, t, skin, m)

    def sheet(self, grid, thick=.08, skin="cloth", sec="Body", m=False):
        """Closed cloth or membrane from grid[u][v] of points. t runs along v."""
        nu, nv = len(grid), len(grid[0])
        g = [[V(p) for p in row] for row in grid]
        front, back, t = [], [], []
        for i in range(nu):
            for j in range(nv):
                du = g[min(i + 1, nu - 1)][j] - g[max(0, i - 1)][j]
                dv = g[i][min(j + 1, nv - 1)] - g[i][max(0, j - 1)]
                o = du.cross(dv)
                o = o.normalized() * thick / 2 if o.length > 1e-6 else V((0, 0, thick / 2))
                front.append(g[i][j] + o)
                back.append(g[i][j] - o)
                t.append(j / (nv - 1))
        k = nu * nv
        at = lambda i, j: i * nv + j
        faces = []
        for i in range(nu - 1):
            for j in range(nv - 1):
                q = (at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
                faces += [q, tuple(x + k for x in reversed(q))]
        loop = [at(i, 0) for i in range(nu)] + [at(nu - 1, j) for j in range(1, nv)] + [at(i, nv - 1) for i in range(nu - 2, -1, -1)] + [at(0, j) for j in range(nv - 2, 0, -1)]
        for a, b in zip(loop, loop[1:] + loop[:1]):
            faces.append((b, a, a + k, b + k))
        self.add(sec, front + back, faces, t + t, skin, m)


# ---------------------------------------------------------------- painting fields
def seeds_on(points, spacing, seed=0):
    """Poisson-like picks from an (N, 3) cloud."""
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(points))
    out = []
    for i in order:
        q = points[i]
        if all(np.linalg.norm(q - o) > spacing for o in out):
            out.append(q)
        if len(out) > 900:
            break
    return np.array(out)


def cells(p, seeds):
    """Distance to the nearest cell border, cell index and distance to the cell centre."""
    edge, idx, near = np.empty(len(p)), np.empty(len(p), int), np.empty(len(p))
    for a in range(0, len(p), 20000):
        q = p[a:a + 20000]
        d = ((q[:, None, :] - seeds[None]) ** 2).sum(-1)
        two = np.argpartition(d, 1, axis=1)[:, :2]
        da = np.take_along_axis(d, two, 1)
        flip = da[:, 0] > da[:, 1]
        i0 = np.where(flip, two[:, 1], two[:, 0])
        i1 = np.where(flip, two[:, 0], two[:, 1])
        gap = np.linalg.norm(seeds[i0] - seeds[i1], axis=1) + 1e-6
        edge[a:a + 20000] = np.abs(da[:, 0] - da[:, 1]) / (2 * gap)
        idx[a:a + 20000] = i0
        near[a:a + 20000] = np.sqrt(da.min(1))
    return edge, idx, near


LAVA = [(0, "fff27a"), (.3, "ffc21e"), (.6, "ff7a12"), (.85, "d8330f"), (1, "7a1a14")]


def lava(col, edge, width, strength=1.0):
    """Molten seam over col. edge = distance to the seam, width = half width (number or array)."""
    x = edge / np.maximum(width, 1e-4)
    a = np.clip((1.25 - x) / .25, 0, 1) * strength
    out = mix(col, ramp(LAVA, np.clip(x, 0, 1)), a)
    halo = np.exp(-np.maximum(x - 1, 0) * 1.1) * .5 * (x > 1) * strength * (np.asarray(width) > .004)
    return np.clip(mix(out, rgb("ff5a1c"), halo), 0, 1)
