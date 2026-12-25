"""Build smooth textured pets: blender -b --factory-startup --python tools/build_sculpt.py -- Key[,Key] [fast]

Writes src/Content/PetMeshes/<Key>.luau (packed mesh, indexed image) and exports/pets/<Key>/preview.png.
"""
import base64
import importlib
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
import zstandard
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

PIPELINE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PIPELINE), str(PIPELINE / "tools")]
from assemble import clear_scene
from build_pets import join_views
from generators.sculpt import Sculpt, mix, ramp, rgb, step
from render import aim, render, setup_stage

LIMIT = 180000
to_b = lambda v: Vector((v[0], -v[1], v[2]))


def piece_mesh(name, items):
    me = bpy.data.meshes.new(name)
    verts, faces = [], []
    for _, vs, fs, _, _ in items:
        k = len(verts)
        verts += [to_b(v) for v in vs]
        faces += [tuple(k + i for i in reversed(f)) for f in fs]
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def apply(ob, kind, **props):
    mod = ob.modifiers.new(kind, kind)
    for k, v in props.items():
        setattr(mod, k, v)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=mod.name)


def outward(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


def organic(section, items, voxel, smooth):
    ob = piece_mesh("org_" + section, items)
    outward(ob)
    apply(ob, "REMESH", mode="VOXEL", voxel_size=voxel, use_smooth_shade=True)
    if smooth:
        apply(ob, "SMOOTH", factor=.5, iterations=smooth)
    return ob


def sample(values, tri, bary):
    return (values[tri] * bary[..., None]).sum(1) if values.ndim == 2 else (values[tri] * bary).sum(1)


def build(key, fast):
    clear_scene()
    spec = importlib.import_module("sculpts." + key.lower())
    s = Sculpt()
    spec.sculpt(s)
    size = getattr(spec, "SIZE", 512)
    budget = getattr(spec, "TRIS", 11000)
    organics, crisp = {}, []
    for item in s.pieces:
        if item[4] == "skin" or item[4].startswith("skin:"):
            organics.setdefault((item[0], item[4]), []).append(item)
        else:
            crisp.append(item)
    crisp_tris = sum(sum(len(f) - 2 for f in it[2]) for it in crisp)
    obs = []
    dense = 0
    for (section, skin), items in organics.items():
        ob = organic(section, items, getattr(spec, "VOXEL", .1), getattr(spec, "SMOOTH", 6))
        dense += len(ob.data.polygons) * 2
        obs.append((section, skin, ob))
    room = max(2500, budget - crisp_tris)
    # Low mesh: vertices, corner data and the owner piece of every triangle.
    P, N, T, S, Q, tris, own = [], [], [], [], [], [], []
    names, skins = [], []
    base = 0
    for section, skin, ob in obs:
        outward(ob)
        apply(ob, "DECIMATE", ratio=min(1, room / dense))
        ob.data.update()
        me = ob.data
        me.calc_loop_triangles()
        P += [tuple(v.co) for v in me.vertices]
        N += [tuple(v.normal) for v in me.vertices]
        T += [0.0] * len(me.vertices)
        for t in me.loop_triangles:
            tris.append(tuple(base + i for i in t.vertices))
            own.append((section, skin, -1))
        base += len(me.vertices)
    sharp = getattr(spec, "SHARP", {"rock"})
    for number, item in enumerate(crisp):
        ob = piece_mesh("crisp", [item])
        outward(ob)
        me = ob.data
        flat = item[4].split(":")[0] in sharp
        if flat:
            bm = bmesh.new()
            bm.from_mesh(me)
            lay = bm.verts.layers.float.new("t")
            bm.verts.ensure_lookup_table()
            for v, t in zip(bm.verts, item[3]):
                v[lay] = t
            bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .42])
            tv = None
            bm.verts.index_update()
            tv = [v[lay] for v in bm.verts]
            bm.to_mesh(me)
            bm.free()
        else:
            tv = item[3]
        me.update()
        me.calc_loop_triangles()
        P += [tuple(v.co) for v in me.vertices]
        N += [tuple(v.normal) for v in me.vertices]
        T += tv
        for t in me.loop_triangles:
            tris.append(tuple(base + i for i in t.vertices))
            own.append((item[0], item[4], number))
        base += len(me.vertices)
    P, N, T = np.array(P), np.array(N), np.array(T)
    tris = np.array(tris)
    P[:, 2] -= P[:, 2].min()
    # Occlusion per vertex.
    bvh = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(map(int, t)) for t in tris], all_triangles=True)
    rays = []
    count = 14 if fast else 36
    for i in range(count):
        u = (i + .5) / count
        a = i * 2.39996
        rays.append(Vector((math.sqrt(u) * math.cos(a), math.sqrt(u) * math.sin(a), math.sqrt(1 - u))))
    reach = getattr(spec, "AO", 1.8)
    ao = np.empty(len(P))
    for i, (p, n) in enumerate(zip(P, N)):
        n = Vector(n) if any(n) else Vector((0, 0, 1))
        q = n.to_track_quat("Z", "Y")
        o = Vector(p) + n * .05
        ao[i] = 1 - sum(bvh.ray_cast(o, q @ d, reach)[0] is not None for d in rays) / count
    # One atlas for everything.
    me = bpy.data.meshes.new("atlas")
    me.from_pydata([Vector(p) for p in P], [], [tuple(map(int, t)) for t in tris])
    me.update()
    atlas = bpy.data.objects.new("atlas", me)
    bpy.context.scene.collection.objects.link(atlas)
    bpy.ops.object.select_all(action="DESELECT")
    atlas.select_set(True)
    bpy.context.view_layer.objects.active = atlas
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=2.5 / size, area_weight=.3)
    bpy.ops.uv.pack_islands(margin=2.5 / size)
    bpy.ops.object.mode_set(mode="OBJECT")
    assert len(me.polygons) == len(tris), "The atlas lost faces"
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2)
    order = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", order)
    tris = order.reshape(-1, 3)
    # Rasterise.
    where = -np.ones((size, size), int)
    bary = np.zeros((size, size, 3))
    for k, q in enumerate(uv * size - .5):
        lo = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0)
        hi = np.minimum(np.ceil(q.max(0)).astype(int) + 2, size)
        xs, ys = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        a, b, c = q
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-9:
            continue
        l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / det
        l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / det
        l2 = 1 - l0 - l1
        inside = np.minimum(np.minimum(l0, l1), l2)
        ok = inside > -.02
        old = where[ys, xs] < 0
        ok &= old | (inside > .001)
        where[ys[ok], xs[ok]] = k
        bary[ys[ok], xs[ok]] = np.stack([l0[ok], l1[ok], l2[ok]], -1)
    # Slivers can miss every texel centre. Give each at least one, so their tips never sample black.
    seen = np.zeros(len(tris), bool)
    seen[where[where >= 0]] = True
    for k in np.nonzero(~seen)[0]:
        x, y = np.clip((uv[k].mean(0) * size).astype(int), 0, size - 1)
        if where[y, x] < 0:
            where[y, x] = k
            bary[y, x] = 1 / 3
    ty, tx = np.nonzero(where >= 0)
    face = where[ty, tx]
    w = np.clip(bary[ty, tx], 0, 1)
    w /= w.sum(1, keepdims=True)
    corner = tris[face]
    pos, nor, tt, occ = sample(P, corner, w), sample(N, corner, w), sample(T, corner, w), sample(ao, corner, w)
    nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-9
    flip = np.array([1, -1, 1])
    pos, nor = pos * flip, nor * flip
    col = np.zeros((len(pos), 3))
    lit = np.ones(len(pos))
    kinds = sorted({(o[1], o[0] if o[2] < 0 else "") for o in own})
    kind = np.array([kinds.index((o[1], o[0] if o[2] < 0 else "")) for o in own])[face]
    cloud = P * flip
    for i, (skin, section) in enumerate(kinds):
        at = np.nonzero(kind == i)[0]
        if not len(at):
            continue
        p, n = pos[at], nor[at]

        def shade(q):
            return spec.paint(q, n, tt[at], skin, section, cloud)
        c, h, glow = shade(p)
        # Painted relief: tilt the normal by the gradient of the height field.
        nn = n
        if h is not None:
            e = .035
            g = np.stack([(shade(p + np.eye(3)[a] * e)[1] - h) / e for a in range(3)], -1)
            g -= n * (g * n).sum(1, keepdims=True)
            nn = n - g
            nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        sun = np.array([-.35, .55, .76])
        sun = sun / np.linalg.norm(sun)
        side = np.array([.75, .1, .35])
        side = side / np.linalg.norm(side)
        light = .68 + .36 * np.clip(nn @ sun, 0, 1) + .1 * np.clip(nn @ side, 0, 1) - .1 * np.clip(-nn[:, 2], 0, 1)
        spec_ = np.clip(nn @ ((sun + np.array([0, .6, .3])) / np.linalg.norm(sun + np.array([0, .6, .3]))), 0, 1) ** 18 * getattr(spec, "GLOSS", .16)
        dark = .42 + .58 * occ[at] ** .9
        # Shadows keep some colour instead of going grey.
        k = light * dark
        body = np.clip(c * k[:, None] ** np.array([.92, 1.04, 1.0]) + spec_[:, None], 0, 1)
        g = glow if glow is not None else 0
        col[at] = mix(body, c, np.broadcast_to(g, len(at)))
    image = np.zeros((size, size, 3))
    image[ty, tx] = col
    filled = where >= 0
    for _ in range(14):
        total, hits = np.zeros_like(image), np.zeros((size, size))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            r = np.roll(filled, (dy, dx), (0, 1))
            total += np.roll(image, (dy, dx), (0, 1)) * r[..., None]
            hits += r
        new = ~filled & (hits > 0)
        image[new] = total[new] / hits[new][:, None]
        filled |= new
    # 256 colours, then one packed blob.
    flatc = (np.clip(image, 0, 1) * 255).round().astype(np.uint8).reshape(-1, 3)
    pal, idx = quantise(flatc, filled.reshape(-1))
    height = P[:, 2].max()
    export(key, spec, P / height, N, tris, uv, own, pal, idx.reshape(size, size)[::-1], size, height)
    show(key, P / height, N, tris, uv, pal[idx].reshape(size, size, 3), size)


def quantise(c, used):
    """Median cut plus a few k-means rounds."""
    data = c[used].astype(float)
    pick = data[np.random.default_rng(1).permutation(len(data))[:40000]]
    boxes = [pick]
    while len(boxes) < 256:
        i = max(range(len(boxes)), key=lambda k: (np.ptp(boxes[k], 0).max() * len(boxes[k]) ** .35) if len(boxes[k]) > 1 else 0)
        b = boxes.pop(i)
        axis = np.ptp(b, 0).argmax()
        b = b[b[:, axis].argsort()]
        boxes += [b[:len(b) // 2], b[len(b) // 2:]]
    pal = np.array([b.mean(0) for b in boxes])
    near = lambda q: np.concatenate([((q[a:a + 20000, None] - pal[None]) ** 2).sum(-1).argmin(1) for a in range(0, len(q), 20000)])
    for _ in range(4):
        i = near(pick)
        for k in range(256):
            if (i == k).any():
                pal[k] = pick[i == k].mean(0)
    pal = pal[np.argsort(pal @ [.3, .59, .11])]
    return pal.round().astype(np.uint8), near(c.astype(float)).astype(np.uint8)


def rb(v):
    return (v[0], v[2], -v[1])


def export(key, spec, P, N, tris, uv, own, pal, idx, size, height):
    lo, hi = P.min(0), P.max(0)
    centre = (lo + hi) / 2
    sections = {}
    for k, o in enumerate(own):
        sections.setdefault(o[0], []).append(k)
    blob, rows = bytearray(), []
    blob += pal.tobytes() + idx.tobytes()
    for name, faces in sorted(sections.items()):
        look, verts, index = {}, [], []
        for k in faces:
            for j in range(3):
                v = int(tris[k][j])
                u = uv[k][j]
                tag = (v, round(u[0] * 4096), round(u[1] * 4096))
                if tag not in look:
                    look[tag] = len(verts)
                    verts.append((v, u))
                index.append(look[tag])
        if len(verts) >= 60000 or len(faces) > 19000:
            count = {}
            for k in faces:
                count[own[k][1].split(":")[0]] = count.get(own[k][1].split(":")[0], 0) + 1
            raise SystemExit(f"{key} {name}: {len(faces)} triangles, limit 19000. {count}")
        pts = np.array([P[v] for v, _ in verts])
        c = (pts.min(0) + pts.max(0)) / 2
        q = (pts - c) * 16000
        n = np.array([N[v] for v, _ in verts])
        t = np.array([u for _, u in verts])
        blob += np.stack([q[:, 0], q[:, 2], -q[:, 1]], -1).round().astype("<i2").tobytes()
        blob += (np.stack([n[:, 0], n[:, 2], -n[:, 1]], -1) * 120).round().astype(np.int8).tobytes()
        blob += (np.clip(np.stack([t[:, 0], 1 - t[:, 1]], -1), 0, 1) * 65535).round().astype("<u2").tobytes()
        blob += np.array(index, "<u2").tobytes()
        m = rb(c - centre)
        rows.append('{id="%s",bone="%s",center={%.4f,%.4f,%.4f},v=%d,t=%d}' % (name, name, *m, len(verts), len(faces)))
    code = base64.b64encode(zstandard.ZstdCompressor(level=22).compress(bytes(blob))).decode()
    flat = (P - centre)[:, :2]
    foot = np.linalg.norm(flat, axis=1).max()
    pivots = ",".join("%s={%.4f,%.4f,%.4f}" % (k, *rb(np.array([p[0], -p[1], p[2]]) / height - centre)) for k, p in spec.PIVOTS.items())
    note = "-- Generated by CreaturePipeline/tools/build_sculpt.py. Decoded by Content/SculptPack.luau.\n"
    chunks = [code[i:i + LIMIT] for i in range(0, len(code), LIMIT)]
    dest = PIPELINE.parent / "src/Content/PetMeshes" / (key + ".luau")
    folder = dest.with_suffix("")
    if folder.is_dir():
        for f in folder.glob("*.luau"):
            f.unlink()
        folder.rmdir()
    text = note + 'return {sculpt=%d,height=1,footprint=%.3f,pivots={%s},raw=%d,parts={\n    %s},\npack="%s"%s}\n' % (
        size, foot, pivots, len(blob), ",\n    ".join(rows), chunks[0], ",more=%d" % (len(chunks) - 1) if len(chunks) > 1 else "")
    dest.write_text(text, encoding="utf-8", newline="\n")
    for i, c in enumerate(chunks[1:], 2):
        folder.mkdir(exist_ok=True)
        (folder / f"Pack{i}.luau").write_text(note + 'return "' + c + '"\n', encoding="utf-8", newline="\n")
    print(f"PET {key}: {len(own)} triangles, {len(rows)} sections, footprint {foot:.3f}, {len(code) // 1024} KB")


def show(key, P, N, tris, uv, image, size):
    clear_scene()
    me = bpy.data.meshes.new(key)
    me.from_pydata([Vector(p) for p in P], [], [tuple(map(int, t)) for t in tris])
    lay = me.uv_layers.new(name="uv")
    lay.data.foreach_set("uv", uv.reshape(-1))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set_from_vertices([Vector(n) for n in N])
    img = bpy.data.images.new("tex", size, size)
    px = np.ones((size, size, 4), np.float32)
    px[..., :3] = image / 255
    img.pixels.foreach_set(px.reshape(-1))
    img.update()
    m = bpy.data.materials.new("tex")
    m.use_nodes = True
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = .7
    nt.links.new(tex.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs[0], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = .22
    me.materials.append(m)
    ob = bpy.data.objects.new(key, me)
    bpy.context.scene.collection.objects.link(ob)
    cam = setup_stage(1)
    bpy.data.materials["PV_GroundMat"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.105, .142, .19, 1)
    bpy.data.lights["PV_Sun"].energy = 2.6
    cam.data.type = "ORTHO"
    span = np.ptp(P, 0)
    cam.data.ortho_scale = max(span[0], span[1], span[2]) * 1.2
    mid = (P.max(0) + P.min(0)) / 2
    scratch = Path(os.environ["TEMP"]) / "steal-egg-pet-previews"
    scratch.mkdir(exist_ok=True)
    res = 720
    for view, at in (("front", (1.7, -3, 1.05)), ("back", (-2, 3, 1.3)), ("face", (.35, -3, .5)), ("side", (3, -.2, .5))):
        aim(cam, tuple(Vector(mid) + Vector(at)), tuple(mid))
        render(cam, str(scratch / f"{key}-{view}.png"), (res, res))
    join_views(key, scratch)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    for name in args[0].split(","):
        build(name, "fast" in args)
