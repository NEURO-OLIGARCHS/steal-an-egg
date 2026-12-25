"""Shared stone and magma helpers for LavaGolem, LavaWolf, LavaSnake and FireMonkey."""
import bmesh
import numpy as np
from generators.sculpt import V, cells, mix, noise, ramp, rgb, seeds_on, step

cache = {}
HOT = [(0, "ffc23c"), (.3, "ff8a1f"), (.65, "f04c18"), (1, "94240f")]


def hull(s, points, skin="rock", sec="Body", m=False, bevel=.09):
    """Chamfered convex boulder from a few corner points."""
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    out = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=.12, verts=bm.verts[:], edges=bm.edges[:])
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.index_update()
    verts = [v.co.copy() for v in bm.verts]
    z = [v.z for v in verts]
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    s.add(sec, verts, faces, [(q - min(z)) / (max(z) - min(z) + 1e-6) for q in z], skin, m)


def sym(p):
    return np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)


def plates(p, cloud, spacing, tag, warp=.14, stretch=(1, 1, 1), tilt=.16):
    """Mirrored broken-stone cells: edge distance, per-plate tone -1..1 and chiselled height."""
    k = np.array(stretch, float)
    q = sym(p)
    if tag not in cache:
        cache[tag] = seeds_on(sym(cloud) * k, spacing, 4)
    s = cache[tag]
    w = q + warp * np.stack([noise(q, 1.3, i) for i in range(3)], -1) + warp * .3 * np.stack([noise(q, 4.5, i + 5) for i in range(3)], -1)
    e, i, _ = cells(w * k, s)
    rng = np.random.default_rng(3)
    tone = rng.uniform(-1, 1, len(s))[i]
    lean = rng.normal(size=(len(s), 3))
    lean /= np.linalg.norm(lean, axis=1, keepdims=True)
    h = tilt * (lean[i] * (w * k - s[i])).sum(1) + .13 * spacing * step(0, .13 * spacing, e)
    return e, tone, h


def line(a, b, *paths):
    """Distance in the (a, b) plane to polylines [(a, b), ...]."""
    out = np.full(len(a), 9.0)
    q = np.stack([a, b], -1)
    for path in paths:
        for u, v in zip(path, path[1:]):
            u, v = np.array(u, float), np.array(v, float)
            d = v - u
            t = np.clip(((q - u) @ d) / (d @ d), 0, 1)
            out = np.minimum(out, np.linalg.norm(q - u - t[:, None] * d, axis=1))
    return out


def magma(col, e, width, halo=.55, reach=2.2):
    """Molten seam over col. Returns colour and glow."""
    width = np.broadcast_to(np.asarray(width, float), e.shape)
    x = e / np.maximum(width, 1e-4)
    on = width > .006
    a = np.clip((1.15 - x) / .3, 0, 1) * on
    out = mix(col, ramp(HOT, np.clip(x, 0, 1)), a)
    h = np.exp(-np.maximum(x - 1, 0) * reach) * halo * (x > .9) * on * (1 - a)
    out = np.clip(mix(out, rgb("e8431a"), h), 0, 1)
    return out, np.clip(a + h * .7, 0, 1)


def ball_eye(p, c, r, look, stops, shine=(.25, .8, .55), shine_size=11):
    d = (sym(p) - np.array(c)) / r
    look = np.array(look, float) / np.linalg.norm(look)
    a = np.degrees(np.arccos(np.clip(d @ look, -1, 1)))
    k = np.array(shine, float) / np.linalg.norm(shine)
    b = np.degrees(np.arccos(np.clip(d @ k, -1, 1)))
    return mix(ramp(stops, a), rgb("ffffff"), step(shine_size, shine_size - 3, b))


def lock(s, a, b, w, skin="lock", sec="Body", m=False, lift=.5, wave=.18, side=(1, 0, 0), thick=.45, n=7, rows=7, start=.75):
    """Wavy hair strand: thick at the root, waving, running into a flicked point. lift bows it along the hair normal."""
    a, b = V(a), V(b)
    d = (b - a)
    up = V(side).cross(d).normalized()
    path, rad = [], []
    for i in range(rows + 1):
        t = i / rows
        q = a + d * t + up * (lift * 4 * t * (1 - t) * .5 + wave * np.sin(t * 7.5) * t)
        k = (start + 1.1 * t) * (1 - t) ** .75 if t < 1 else 0
        path.append(q)
        rad.append((w * k * thick + .012, w * k + .012))
    s.tube(path, rad, skin, sec, m, n, 1, up, 1, False)
