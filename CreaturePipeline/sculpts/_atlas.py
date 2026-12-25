"""Tighter unwrap for one build: call better_atlas(weight) inside sculpt().

Crisp pieces become two smooth halves instead of many slivers, buried faces shrink, and weight(centre, skin) enlarges
what the eye reads first. The build script's own smart_project and pack_islands calls are redirected once, then restored.
"""
import math
import sys

import bpy
import numpy as np
from bpy_extras.mesh_utils import mesh_linked_uv_islands


class _Redirect:
    def __init__(self, real, **swap):
        self._real, self._swap = real, swap

    def __getattr__(self, name):
        return self._swap[name] if name in self._swap else getattr(self._real, name)


def better_atlas(weight=lambda c, skin: 1, sharp=("rock",), angle=70):
    main = sys.modules["__main__"]

    def project(**kw):
        frame = sys._getframe(1).f_locals
        me, own, ao = frame["me"], frame["own"], frame["ao"]
        margin = kw["island_margin"]
        bpy.ops.object.mode_set(mode="OBJECT")
        n = len(me.polygons)
        cen, nor, area = np.empty(n * 3), np.empty(n * 3), np.empty(n)
        me.polygons.foreach_get("center", cen)
        me.polygons.foreach_get("normal", nor)
        me.polygons.foreach_get("area", area)
        cen, nor = cen.reshape(-1, 3), nor.reshape(-1, 3)
        corner = np.empty(n * 3, int)
        me.loops.foreach_get("vertex_index", corner)
        corner = corner.reshape(-1, 3)
        buried = ao[corner].max(1) < .04
        piece = np.array([o[2] if o[1].split(":")[0] not in sharp else -1 for o in own])
        group = np.zeros(n, int)  # 0 = smart project
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        for k in np.unique(piece[piece >= 0]):
            at = np.nonzero((piece == k) & ~buried)[0]
            if not len(at):
                continue
            skin = own[at[0]][1]
            if skin == "eye":
                axis = np.array([np.sign(cen[at, 0].mean()) * .75, -.65, .05])
            else:
                q = co[corner[at].ravel()]
                axis = np.linalg.eigh(np.cov((q - q.mean(0)).T))[1][:, 0]
            group[at] = 2 * (k + 1) + (nor[at] @ axis > 0)
        # Seams wherever the group changes.
        edges = {}
        for f, c in enumerate(corner):
            for i in range(3):
                e = (int(c[i]), int(c[(i + 1) % 3]))
                edges.setdefault((min(e), max(e)), []).append(f)
        for e in me.edges:
            a = edges.get(tuple(sorted(e.vertices)), [])
            e.use_seam = len({(group[f], bool(buried[f])) for f in a}) > 1

        def pick(mask):
            bpy.ops.object.mode_set(mode="OBJECT")
            me.vertices.foreach_set("select", np.zeros(len(me.vertices), bool))
            me.edges.foreach_set("select", np.zeros(len(me.edges), bool))
            me.polygons.foreach_set("select", mask)
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        if (group == 0).any():
            pick(group == 0)
            real_uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=.3)
        if (group > 0).any():
            pick(group > 0)
            real_uv.unwrap(method="CONFORMAL", margin=margin)
        pick(np.ones(n, bool))
        real_uv.select_all(action="SELECT")
        bpy.ops.object.mode_set(mode="OBJECT")
        # Every island gets the density of its true surface times its weight.
        uv = np.empty(len(me.loops) * 2)
        lay = me.uv_layers.active.data
        lay.foreach_get("uv", uv)
        uv = uv.reshape(-1, 3, 2)
        for isle in mesh_linked_uv_islands(me):
            isle = np.array(isle)
            q = uv[isle]
            d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
            flat = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2
            c = (cen[isle] * area[isle, None]).sum(0) / max(area[isle].sum(), 1e-9)
            w = weight(np.array([c[0], -c[1], c[2]]), own[isle[0]][1])
            if buried[isle].mean() > .9:
                w *= .3
            uv[isle] = (q - q.mean((0, 1))) * math.sqrt(area[isle].sum() / max(flat, 1e-12)) * w * .02 + .5
        lay.foreach_set("uv", uv.ravel())
        me.update()
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")

    def pack(**kw):
        real_uv.pack_islands(margin=kw["margin"], margin_method="FRACTION", shape_method="CONCAVE", rotate=True, scale=True)
        main.bpy = bpy
    real_uv = bpy.ops.uv
    main.bpy = _Redirect(bpy, ops=_Redirect(bpy.ops, uv=_Redirect(real_uv, smart_project=project, pack_islands=pack)))
