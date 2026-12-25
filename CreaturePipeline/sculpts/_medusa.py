"""Private kit for Medusa: fused detail meshes, tubes with scale coordinates, sheets with edge distance, texel priority."""
import math
import sys

import bmesh
import bpy
import numpy as np
from generators.sculpt import Sculpt, V, spline

PATHS = {}


def fuse(s, sec, skin, voxel, smooth, tris, fill):
    """Melt the pieces made by fill(sculpt) into one mesh with its own resolution and triangle count."""
    tmp = Sculpt()
    fill(tmp)
    verts, faces = [], []
    for _, vs, fs, _, _ in tmp.pieces:
        k = len(verts)
        verts += [tuple(v) for v in vs]
        faces += [tuple(k + i for i in f) for f in fs]
    solid(s, sec, skin, verts, faces, tris, voxel, smooth)


def solid(s, sec, skin, verts, faces, tris, voxel=0, smooth=0):
    me = bpy.data.meshes.new("fuse")
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("fuse", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()

    def run(kind, **props):
        mod = ob.modifiers.new(kind, kind)
        for k, v in props.items():
            setattr(mod, k, v)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if voxel:
        run("REMESH", mode="VOXEL", voxel_size=voxel)
    if smooth:
        run("SMOOTH", factor=.5, iterations=smooth)
    count = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    run("DECIMATE", ratio=min(1, tris / count))
    out = [tuple(v.co) for v in ob.data.vertices]
    polys = [tuple(p.vertices) for p in ob.data.polygons]
    bpy.data.objects.remove(ob)
    s.add(sec, out, polys, [0.0] * len(out), skin, False)


def snake(s, name, points, radii, sec="Body", n=6, rows=10, belly=(0, 0, -1), cap=True):
    """Tube whose skin knows arc length and the angle from its belly. belly is a vector or f(point) -> vector."""
    raw = [tuple(p) + (r if isinstance(r, (tuple, list)) else (r, r)) for p, r in zip(points, radii)]
    dense = np.array(spline(raw, 24))
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(dense[:, :3], axis=0), axis=1))])
    at = np.linspace(0, arc[-1], rows + 1)
    q = np.stack([np.interp(at, arc, dense[:, i]) for i in range(5)], -1)
    s.tube([tuple(r[:3]) for r in q], [(r[3], r[4]) for r in q], name, sec, False, n, 1, (0, 0, 1) if not callable(belly) else (0, 1, 0), 1, cap)
    tan = np.gradient(q[:, :3], axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    b = np.array([belly(p) if callable(belly) else belly for p in q[:, :3]], float)
    b -= tan * (b * tan).sum(1, keepdims=True)
    b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-6
    PATHS[name] = (np.linspace(0, 1, rows + 1), q[:, :3], tan, b, at, q[:, 3])


def along(name, p, t):
    """Arc length, signed angle from the belly, total length and local radius for tube texels."""
    ts, c, tan, b, arc, rad = PATHS[name]
    pick = lambda a: np.stack([np.interp(t, ts, a[:, i]) for i in range(3)], -1)
    d, g = pick(tan), pick(b)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    g -= d * (g * d).sum(1, keepdims=True)
    g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
    r = p - pick(c)
    # Chord sag is removed so that scale rows stay straight around bends.
    move = np.clip((r * d).sum(1), -.12, .12)
    return np.interp(t, ts, arc) + move, np.arctan2((r * np.cross(d, g)).sum(1), (r * g).sum(1)), arc[-1], np.interp(t, ts, rad)


def scales(u, v):
    """Overlapping diamond scales with period 1 in u and v. Returns border distance, position to the tip, tip rim distance, id."""
    a, b = u + v, v - u
    fa, fb = a % 1, b % 1
    return np.minimum(np.minimum(fa, 1 - fa), np.minimum(fb, 1 - fb)), (fa + fb) / 2, np.minimum(1 - fa, 1 - fb), np.floor(a) * 37 + np.floor(b) * 91


def sheet(s, grid, thick, skin, sec, edge):
    """Sheet whose t is edge(i, j), usually the distance to the trimmed border."""
    s.sheet(grid, thick, skin, sec)
    sec_, verts, faces, _, skin_ = s.pieces.pop()
    t = [edge(i, j) for i in range(len(grid)) for j in range(len(grid[0]))]
    s.pieces.append((sec_, verts, faces, t + t, skin_))


class _Hook:
    def __init__(self, real, **swap):
        self.__dict__.update(swap)
        self._real = real

    def __getattr__(self, k):
        return getattr(self._real, k)


def favour(weight):
    """Give islands more texels: weight(authoring point) -> scale. Wraps the next atlas packing of the running builder."""
    g = sys._getframe(2).f_globals

    def pack(**args):
        g["bpy"] = bpy
        ob = bpy.context.edit_object
        bm = bmesh.from_edit_mesh(ob.data)
        uv = bm.loops.layers.uv.active
        seen = set()
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            if f.index in seen:
                continue
            island, stack = [], [f]
            seen.add(f.index)
            while stack:
                q = stack.pop()
                island.append(q)
                for l in q.loops:
                    for o in l.link_loops:
                        if o.face.index in seen:
                            continue
                        same = (l[uv].uv - o.link_loop_next[uv].uv).length + (l.link_loop_next[uv].uv - o[uv].uv).length
                        if same < 1e-6:
                            seen.add(o.face.index)
                            stack.append(o.face)
            area = sum(q.calc_area() for q in island) + 1e-9
            c = sum((q.calc_center_median() * q.calc_area() for q in island), V()) / area
            nrm = sum((q.normal * q.calc_area() for q in island), V()) / area
            k = weight((c.x, -c.y, c.z), (nrm.x, -nrm.y, nrm.z))
            for q in island:
                for l in q.loops:
                    l[uv].uv *= k
        bmesh.update_edit_mesh(ob.data)
        return bpy.ops.uv.pack_islands(**args)
    g["bpy"] = _Hook(bpy, ops=_Hook(bpy.ops, uv=_Hook(bpy.ops.uv, pack_islands=pack)))


def loft_face(scale, centre, rows=130, cols=150):
    """Head shell with modelled features. Local frame: chin at z = -1, crown at z = 1, face toward +f."""
    g = lambda x, a, w: np.exp(-((x - a) / w) ** 2)
    zs = -np.cos(np.linspace(.02, math.pi - .02, rows)) * .5 - .0
    zs = np.interp(np.linspace(0, 1, rows), [0, .06, .75, 1], [-1, -.95, .5, 1])
    wide = lambda z: np.interp(z, *zip(*[(q[0], q[1]) for q in spline([(-1, .13), (-.94, .24), (-.8, .36), (-.6, .49), (-.35, .605), (-.08, .68), (.2, .70), (.5, .66), (.78, .5), (.93, .28), (1, .06)], 8)]))
    deep = lambda z: np.interp(z, *zip(*[(q[0], q[1]) for q in spline([(-1, .56), (-.94, .66), (-.8, .69), (-.6, .68), (-.3, .70), (0, .72), (.25, .76), (.5, .72), (.78, .52), (.93, .26), (1, .04)], 8)]))
    back = lambda z: np.interp(z, [-1, -.8, -.4, 0, .5, .85, 1], [.05, .2, .5, .7, .72, .42, .04])
    verts, faces = [], []
    for z in zs:
        for j in range(cols):
            a = 2 * math.pi * j / cols
            a = a - .32 * math.sin(a)  # denser at the front
            c, n = math.cos(a), math.sin(a)
            x = wide(z) * math.copysign(abs(n) ** .92, n)
            y = deep(z) * c ** .8 if c > 0 else back(z) * c
            X, w = abs(x), max(0, c) ** .6
            y += w * feature(X, z, g)
            verts.append((centre[0] + x * scale, centre[1] + y * scale, centre[2] + z * scale))
    for i in range(rows - 1):
        for j in range(cols):
            k = (j + 1) % cols
            faces.append((i * cols + j, i * cols + k, i * cols + cols + k, i * cols + cols + j))
    faces += [tuple(range(cols)), tuple(range((rows - 1) * cols, rows * cols))]
    return verts, faces


def feature(X, z, g):
    q = 0
    q -= .115 * g(X, .30, .19) * g(z, .015, .13)                                   # sockets
    q += .062 * g(X, .30, .145) * g(z, .0, .085)                                    # eyeballs
    ridge = .165 + .2 * min(X, .42)
    q += .055 * g(z, ridge, .06) * g(X, .27, .27)                                   # brow bone
    nose = np.interp(z, [-.36, -.325, -.27, -.1, .08, .2, .36], [0, .10, .225, .135, .07, .045, 0])
    q += nose * math.exp(-(X / np.interp(z, [-.3, -.1, .1, .3], [.082, .06, .058, .12])) ** 2)
    q += .075 * g(X, .092, .042) * g(z, -.29, .042)                                  # nostrils
    q -= .02 * g(X, .15, .04) * g(z, -.28, .07)
    q += .055 * g(X, .50, .13) * g(z, -.13, .1)                                     # cheekbones
    q -= .055 * g(X, .43, .13) * g(z, -.42, .15)                                    # cheek hollows
    q += .05 * g(X, 0, .2) * g(z, -.52, .12)
    q += .05 * g(X, .045, .10) * g(z, -.475, .034) + .062 * g(X, 0, .115) * g(z, -.575, .042)
    q -= .045 * g(X, 0, .19) * g(z, -.522, .016)
    q -= .045 * g(X, 0, .15) * g(z, -.69, .05)
    q += .055 * g(X, 0, .13) * g(z, -.85, .1)
    return q
