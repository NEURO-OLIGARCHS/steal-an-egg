"""Beveled-block geometry kit. Authoring frame: x lateral, f forward, z up, feet on z = 0.

P(x, f, z) converts an authoring point to Blender (forward = -Y). Sizes are (width_x, length_f, height_z).
Rotations are (pitch, roll, yaw) in degrees: pitch > 0 raises the forward end, yaw > 0 turns it toward +X.
Shapes belong to a bone. mirror=True also adds the x-mirrored shape to the "_R" twin of an "_L" bone.
Faces keep a material index into the creature slot list and a per-shape colour jitter.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

R = math.radians


def P(x, f, z):
    return Vector((x, -f, z))


def rot_matrix(pitch=0.0, roll=0.0, yaw=0.0):
    return (Matrix.Rotation(R(yaw), 4, "Z") @ Matrix.Rotation(R(roll), 4, "Y") @ Matrix.Rotation(R(-pitch), 4, "X"))


def mirror_bone(name):
    return name[:-2] + "_R" if name.endswith("_L") else name


class Builder:
    def __init__(self, slots, seed=11):
        self.slots = list(slots)
        self.bm = {}
        self.rng = random.Random(seed)
        self.shape_count = 0

    def _bmesh(self, bone):
        if bone not in self.bm:
            b = bmesh.new()
            b.faces.layers.float.new("jit")
            self.bm[bone] = b
        return self.bm[bone]

    def _commit(self, tb, bone, slot, jitter, mirror):
        idx = self.slots.index(slot)
        jit = 1.0 + self.rng.uniform(-jitter, jitter)
        self.shape_count += 1
        targets = [(bone, 1)]
        if mirror:
            targets.append((mirror_bone(bone), -1))
        for name, sx in targets:
            bm = self._bmesh(name)
            layer = bm.faces.layers.float["jit"]
            vmap = {v: bm.verts.new((v.co.x * sx, v.co.y, v.co.z)) for v in tb.verts}
            for f in tb.faces:
                vs = [vmap[v] for v in f.verts]
                if sx < 0:
                    vs.reverse()
                try:
                    nf = bm.faces.new(vs)
                except ValueError:
                    continue
                nf.material_index = idx
                nf[layer] = jit
        tb.free()

    # ---------- shapes ----------
    def box(self, bone, c, s, rot=(0, 0, 0), bevel=0.06, slot="body", jitter=0.035, mirror=False):
        tb = bmesh.new()
        m = Matrix.Translation(c) @ rot_matrix(*rot) @ Matrix.Diagonal((s[0], s[1], s[2], 1.0))
        r = bmesh.ops.create_cube(tb, size=1.0, matrix=m)
        b = min(bevel, min(s) * 0.45)
        if b > 0.004:
            edges = {e for v in r["verts"] for e in v.link_edges}
            bmesh.ops.bevel(tb, geom=list(edges), offset=b, segments=1, affect="EDGES")
        self._commit(tb, bone, slot, jitter, mirror)

    def prism(self, bone, c, base_len, top_len, height, thick, lean=0.0, rot=(0, 0, 0), bevel=0.0,
              slot="body", jitter=0.035, mirror=False):
        """Trapezoid fin standing on z = 0 of its own frame: base_len along f, top_len at height, extruded over x."""
        tb = bmesh.new()
        t = thick / 2
        prof = [(-base_len / 2, 0), (base_len / 2, 0), (lean + top_len / 2, height), (lean - top_len / 2, height)]
        ring0 = [tb.verts.new((-t, -f, z)) for f, z in prof]
        ring1 = [tb.verts.new((t, -f, z)) for f, z in prof]
        tb.faces.new(ring0[::-1])
        tb.faces.new(ring1)
        for i in range(4):
            j = (i + 1) % 4
            tb.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        bmesh.ops.remove_doubles(tb, verts=tb.verts[:], dist=1e-4)
        bmesh.ops.transform(tb, matrix=Matrix.Translation(c) @ rot_matrix(*rot), verts=tb.verts[:])
        if bevel > 0.004:
            bmesh.ops.bevel(tb, geom=list(tb.edges), offset=min(bevel, thick * 0.4), segments=1, affect="EDGES")
        self._commit(tb, bone, slot, jitter, mirror)

    def spike(self, bone, base, tip, width=0.5, sides=4, tip_width=0.0, slot="ivory", jitter=0.03, twist=45,
              mirror=False, cap=True):
        tb = bmesh.new()
        d = tip - base
        q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation((base + tip) / 2) @ q @ Matrix.Rotation(R(twist), 4, "Z")
        bmesh.ops.create_cone(tb, cap_ends=cap, cap_tris=False, segments=sides, radius1=width / 2,
                              radius2=tip_width / 2, depth=d.length, matrix=m)
        bmesh.ops.remove_doubles(tb, verts=tb.verts[:], dist=1e-4)
        self._commit(tb, bone, slot, jitter, mirror)

    def cyl(self, bone, c, axis, r, length, sides=12, r2=None, slot="gold", jitter=0.03, mirror=False):
        self.spike(bone, c - axis.normalized() * length / 2, c + axis.normalized() * length / 2, width=r * 2,
                   sides=sides, tip_width=(r if r2 is None else r2) * 2, slot=slot, jitter=jitter, twist=0,
                   mirror=mirror)

    def gem(self, bone, c, size, rot=(0, 0, 0), slot="glow_gem", jitter=0.0, mirror=False):
        tb = bmesh.new()
        m = Matrix.Translation(c) @ rot_matrix(*rot) @ Matrix.Diagonal((size[0] / 2, size[1] / 2, size[2] / 2, 1.0))
        bmesh.ops.create_uvsphere(tb, u_segments=4, v_segments=2, radius=1.0, matrix=m)
        self._commit(tb, bone, slot, jitter, mirror)

    def line(self, bone, pts, thick=0.14, slot="glow_vein", bevel=0.0, jitter=0.0, mirror=False):
        """Thin bars joining consecutive Blender-space points (glowing veins, trim lines)."""
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            if d.length < 1e-4:
                continue
            q = d.to_track_quat("Y", "Z").to_matrix().to_4x4()
            tb = bmesh.new()
            m = Matrix.Translation((a + b) / 2) @ q @ Matrix.Diagonal((thick, d.length + thick * 0.9, thick, 1.0))
            bmesh.ops.create_cube(tb, size=1.0, matrix=m)
            self._commit(tb, bone, slot, jitter, mirror)

    # ---------- composite helpers ----------
    def trim(self, bone, c, s, rot=(0, 0, 0), slot="gold", mirror=False):
        """Thin raised trim plate (gold edge) with a hard bevel."""
        self.box(bone, c, s, rot=rot, bevel=0.03, slot=slot, jitter=0.02, mirror=mirror)

    def bricks(self, bone, origin, cols, rows, step, size, depth, axis="f", slot="body", rot=(0, 0, 0),
               jitter=0.06, mirror=False, skip=None):
        """A small grid of raised bricks on a flat surface. axis names the surface normal: f (front), x, z."""
        for i in range(cols):
            for j in range(rows):
                if skip and (i, j) in skip:
                    continue
                u = (i - (cols - 1) / 2) * step
                v = (j - (rows - 1) / 2) * step
                if axis == "f":
                    c, s = origin + Vector((u, 0, v)), (size, depth, size)
                elif axis == "x":
                    c, s = origin + Vector((0, -u, v)), (depth, size, size)
                else:
                    c, s = origin + Vector((u, -v, 0)), (size, size, depth)
                self.box(bone, c, s, rot=rot, bevel=size * 0.16, slot=slot, jitter=jitter, mirror=mirror)
