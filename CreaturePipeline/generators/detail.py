"""Surface detail baked into vertex colours: palette x per-shape jitter x ambient occlusion x height gradient."""
import math, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from materials.library import hex_to_linear, is_glow

AO_RAYS = 22
AO_DIST = 1.5


def _hemisphere(n):
    out = []
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        u = (i + 0.5) / n
        r = math.sqrt(u)             # cosine weighted
        a = i * golden
        out.append(Vector((r * math.cos(a), r * math.sin(a), math.sqrt(max(0.0, 1 - u)))))
    return out


def build_bvh(objects):
    verts, tris = [], []
    for o in objects:
        me = o.data
        me.calc_loop_triangles()
        base = len(verts)
        verts.extend(v.co.copy() for v in me.vertices)
        tris.extend(tuple(base + i for i in t.vertices) for t in me.loop_triangles)
    return BVHTree.FromPolygons(verts, tris, all_triangles=True)


def bake_colors(objects, slots, palette, height, ao_strength=0.62):
    bvh = build_bvh(objects)
    dirs = _hemisphere(AO_RAYS)
    base_lin = {s: hex_to_linear(palette[s]) for s in slots}
    cache = {}
    for o in objects:
        me = o.data
        attr = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        jit = me.attributes.get("jit")
        normals = me.corner_normals
        for poly in me.polygons:
            slot = slots[o["cp_slot_map"][poly.material_index]]
            glow = is_glow(slot)
            j = jit.data[poly.index].value if jit else 1.0
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                n = Vector(normals[li].vector)
                if glow:
                    f = 1.0
                else:
                    key = (round(co.x, 2), round(co.y, 2), round(co.z, 2), round(n.x, 1), round(n.y, 1), round(n.z, 1))
                    ao = cache.get(key)
                    if ao is None:
                        q = n.to_track_quat("Z", "Y")
                        hit = 0
                        origin = co + n * 0.03
                        for d in dirs:
                            if bvh.ray_cast(origin, q @ d, AO_DIST)[0] is not None:
                                hit += 1
                        ao = 1.0 - hit / len(dirs)
                        cache[key] = ao
                    grad = 0.9 + 0.16 * max(0.0, min(1.0, co.z / height))
                    f = (1.0 - ao_strength + ao_strength * ao) * grad * j
                c = base_lin[slot]
                attr.data[li].color = (min(1, c[0] * f), min(1, c[1] * f), min(1, c[2] * f), 1.0)
        me.update()
