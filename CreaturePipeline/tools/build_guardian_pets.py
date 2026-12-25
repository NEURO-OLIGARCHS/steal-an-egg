"""Turn the twelve biome guardians into static ranch pets (collectible guardians, species 116-127).

Run inside Blender from the repo root, several keys may be comma-separated:
blender -b --factory-startup --python-exit-code 1 --python CreaturePipeline/tools/build_guardian_pets.py -- GuardRegent,GuardLocust|all [preview]

The guardian specs in creatures/ stay the only source. Each one is rebuilt in its rest pose with fewer segments per
round form, bones are merged into Body, Head, Leg_* and Wing_*, faces nobody can see are dropped and only the
remaining excess is decimated. Eyes keep their full detail. build_pets.py then bakes, exports and renders as usual.
"""
import functools
import importlib
import inspect
from pathlib import Path
import sys
from types import SimpleNamespace

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PIPELINE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PIPELINE), str(PIPELINE / "tools")]
import build_pets
import rigs
from generators.blocks import Builder, P
from generators.detail import _hemisphere
from generators.forms import Forms, Shapes
from materials.library import linear_to_srgb

HEIGHT = 9.2        # Same authoring height as the other pets, so occlusion and the head split behave the same.
SPLIT = 4.32
BUDGET = 5900
KEYS = ["Crowntyrant", "Morelmonarch", "Marshmallow", "Locust", "Longspring", "Solstice", "Sunshell", "Frostmaw", "Regent",
        "Overcharge", "Jadecolossus", "Pyrotusk"]
FRONT_LEG = ("Shoulder", "Elbow", "Palm", "FemurA", "TibiaA", "ClawA")
BACK_LEG = ("Thigh", "Shin", "Foot", "FemurC", "TibiaC", "ClawC")
JOINTS = {"Leg_F": ("Shoulder", "FemurA"), "Leg_B": ("Thigh", "FemurC"), "Wing": ("Wing1",)}
RAYS = _hemisphere(28)
GLIMPSE = 1         # A face that sees at most this many of its rays escape sits deep in a crevice.


# ---------- lighter primitives ----------
class Lighter:
    """Scales the segment counts of round forms while a guardian spec builds. Eyes are left alone."""
    FORMS = {"ball": ("n", "k"), "tube": ("n",), "ring": ("n", "m"), "cap": ("n", "k"), "jewel": ("n",), "loft": ("n",)}
    LEAST = {"ball": (7, 5), "tube": (5,), "ring": (8, 4), "cap": (9, 2), "jewel": (6,), "loft": (9,)}

    def __init__(self, factor):
        self.factor, self.saved, self.paused = factor, {}, 0

    def scaled(self, original, names, least):
        signature = inspect.signature(original)

        @functools.wraps(original)
        def call(*args, **kwargs):
            bound = signature.bind(*args, **kwargs)
            bound.apply_defaults()
            if not self.paused:
                for name, low in zip(names, least):
                    count = bound.arguments[name]
                    if count > low:
                        bound.arguments[name] = max(low, round(count * self.factor))
            return original(*bound.args, **bound.kwargs)
        return call

    def __enter__(self):
        for name, names in self.FORMS.items():
            owner = Forms if name in Forms.__dict__ else Shapes
            self.saved[name] = (owner, owner.__dict__[name])
            setattr(owner, name, self.scaled(owner.__dict__[name], names, self.LEAST[name]))
        eye = Shapes.__dict__["eye"]
        self.saved["eye"] = (Shapes, eye)

        def full(*args, **kwargs):
            self.paused += 1
            eye(*args, **kwargs)
            self.paused -= 1
        Shapes.eye = full

    def __exit__(self, *_):
        for name, (owner, function) in self.saved.items():
            setattr(owner, name, function)


# ---------- sections ----------
def section(bone, parents, quadruped):
    side = bone[-2:] if bone[-2:] in ("_L", "_R") else ""
    stem = bone[:-2] if side else bone
    if stem in FRONT_LEG:
        return "Leg_F" + side
    if stem in BACK_LEG:
        return ("Leg_B" if quadruped else "Leg_F") + side
    if stem in ("Wing1", "Wing2", "Wing3"):
        return "Wing" + side
    while bone:
        if bone == "Head":
            return "Head"
        bone = parents[bone]
    return "Body"


def guardian(name, factor):
    """Section bmeshes, palette and joints of one guardian spec."""
    spec = importlib.import_module("creatures." + name.lower())
    parents = dict(rigs.family(spec.FAMILY)["bones"])
    quadruped = any(bone in parents for bone in ("Shoulder_L", "FemurA_L"))
    kit = Builder(list(spec.PALETTE))
    with Lighter(factor):
        spec.build(kit)
    merged, eyes = {}, []
    if "Lid_L" in spec.PIVOTS:
        x, f, z = spec.PIVOTS["Lid_L"]
        eyes = [P(x, f, z), P(-x, f, z)]
    for bone, source in kit.bm.items():
        bmesh.ops.recalc_face_normals(source, faces=source.faces[:])    # as assemble.py does for the rigs
        merge(merged, section(bone, parents, quadruped), source)
    pivots = {}
    for part, stems in JOINTS.items():
        for stem in stems:
            if stem + "_L" in spec.PIVOTS:
                label = "Leg_F" if part == "Leg_B" and not quadruped else part
                x, f, z = spec.PIVOTS[stem + "_L"]
                pivots[label + "_L"], pivots[label + "_R"] = P(x, f, z), P(-x, f, z)
    return merged, dict(spec.PALETTE), pivots, eyes


def merge(merged, part, source):
    target = merged.get(part)
    if target is None:
        target = merged[part] = bmesh.new()
        target.faces.layers.float.new("jit")
    layer, own = target.faces.layers.float["jit"], source.faces.layers.float["jit"]
    vmap = {v: target.verts.new(v.co) for v in source.verts}
    for face in source.faces:
        copy = target.faces.new([vmap[v] for v in face.verts])
        copy.material_index = face.material_index
        copy[layer] = face[own]
    source.free()


def locust(_name, _factor):
    """The plaza guardian lives in its own .blend with painted corners instead of palette slots."""
    path = PIPELINE.parent / "3d_models/Locust/Locust.blend"
    with bpy.data.libraries.load(str(path)) as (found, wanted):
        wanted.objects = [o for o in found.objects]
    palette, merged = {}, {}
    for obj in wanted.objects:
        if obj is None or obj.type != "MESH":
            continue
        stem = obj.name.split(".")[0]
        mesh, glow = obj.data, stem.endswith("_Glow")
        # Its left side is authored at -x, the pets keep the left side at +x.
        part = {"ThighR": "Leg_F_L", "ShinR": "Leg_F_L", "FootR": "Leg_F_L", "ThighL": "Leg_F_R", "ShinL": "Leg_F_R",
                "FootL": "Leg_F_R", "Head": "Head", "Head_Glow": "Head", "Neck": "Head"}.get(stem, "Body")
        target = merged.get(part)
        if target is None:
            target = merged[part] = bmesh.new()
            target.faces.layers.float.new("jit")
        layer = target.faces.layers.float["jit"]
        verts = [target.verts.new(obj.matrix_basis @ v.co) for v in mesh.vertices]
        paint = mesh.color_attributes["Pigment"]
        for poly in mesh.polygons:
            where = poly.loop_indices if paint.domain == "CORNER" else poly.vertices
            rgb = [sum(paint.data[i].color[c] for i in where) / len(poly.vertices) for c in range(3)]
            code = "".join("%02x" % min(255, round(linear_to_srgb(c) * 51) * 5) for c in rgb)
            slot = ("glow_" if glow else "paint_") + code
            palette[slot] = code
            face = target.faces.new([verts[i] for i in poly.vertices])
            face.material_index = list(palette).index(slot)
            face[layer] = 1
    pivots = {"Leg_F_L": Vector((.884, -.083, 10.228)), "Leg_F_R": Vector((-.884, .083, 10.228))}
    return merged, palette, pivots, []


# ---------- reduction ----------
def count(merged):
    return sum(len(f.verts) - 2 for bm in merged.values() for f in bm.faces)


def drop_hidden(merged):
    """Remove faces that are buried inside their own section. Moving sections never hide each other's faces."""
    for bm in merged.values():
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        bvh = BVHTree.FromBMesh(bm)
        buried = []
        for face in bm.faces:
            turn = face.normal.to_track_quat("Z", "Y")
            centre = face.calc_center_median()
            spots = [centre] + [v.co.lerp(centre, .12) for v in face.verts] + [(a.co + b.co).lerp(centre * 2, .12) / 2
                     for a, b in zip(face.verts, list(face.verts)[1:] + [face.verts[0]])]
            if all(sum(bvh.ray_cast(spot + face.normal * .012, turn @ ray)[0] is None for ray in RAYS) <= GLIMPSE for spot in spots):
                buried.append(face)
        bmesh.ops.delete(bm, geom=buried, context="FACES")


def decimate(merged, budget, eyes):
    """Collapse the remaining excess, sparing the eyes and the smallest forms."""
    total = count(merged)
    if total <= budget:
        return merged
    loose, kept = {}, 0
    for part, bm in merged.items():
        bm.verts.ensure_lookup_table()
        seen = set()
        spare = set()
        for start in bm.faces:
            if start in seen:
                continue
            island, queue = [], [start]
            seen.add(start)
            while queue:
                face = queue.pop()
                island.append(face)
                for vert in face.verts:
                    for other in vert.link_faces:
                        if other not in seen:
                            seen.add(other)
                            queue.append(other)
            centre = sum((f.calc_center_median() for f in island), Vector()) / len(island)
            if len(island) < 16 or any((centre - eye).length < 1.5 for eye in eyes):
                spare.update(island)
        loose[part] = spare
        kept += len(spare)
    ratio = max(.3, (budget - kept) / max(1, total - kept))
    print(f"  decimate {total} -> {budget}, ratio {ratio:.2f} on {total - kept} faces")
    out = {}
    for part, bm in merged.items():
        free = [f for f in bm.faces if f not in loose[part]]
        work = bm.copy()
        work.faces.ensure_lookup_table()
        indices = {f.index for f in free}
        bmesh.ops.delete(work, geom=[f for f in work.faces if f.index not in indices], context="FACES")
        bmesh.ops.delete(bm, geom=free, context="FACES")
        if work.faces:
            slots = max(f.material_index for f in work.faces) + 1
            mesh = bpy.data.meshes.new("Reduce")
            for _ in range(slots):
                mesh.materials.append(None)
            work.to_mesh(mesh)
            obj = bpy.data.objects.new("Reduce", mesh)
            bpy.context.scene.collection.objects.link(obj)
            modifier = obj.modifiers.new("Budget", "DECIMATE")
            modifier.ratio = ratio
            graph = bpy.context.evaluated_depsgraph_get()
            reduced = obj.evaluated_get(graph).to_mesh()
            extra = bmesh.new()
            extra.from_mesh(reduced)
            if "jit" not in extra.faces.layers.float:
                layer = extra.faces.layers.float.new("jit")
                for f in extra.faces:
                    f[layer] = 1
            obj.evaluated_get(graph).to_mesh_clear()
            bpy.data.objects.remove(obj)
            work.free()
            holder = {part: bm}
            merge(holder, part, extra)
        out[part] = bm
    return out


def prepare(name):
    source = locust if name == "Locust" else guardian
    for factor in (1, .88, .78, .7, .62, .55):
        build_pets.clear_scene()
        merged, palette, pivots, eyes = source(name, factor)
        raw = count(merged)
        if factor > .55 and raw * .7 > BUDGET * 1.06:
            continue        # Hidden faces are never more than about a third, so skip the slow test.
        drop_hidden(merged)
        if count(merged) <= BUDGET * 1.06:
            break
    print(f"GUARD {name}: segments x{factor}, {raw} built, {count(merged)} visible")
    merged = decimate(merged, BUDGET, eyes)
    top = max(v.co.z for bm in merged.values() for v in bm.verts)
    low = min(v.co.z for bm in merged.values() for f in bm.faces for v in f.verts)
    # build_pets moves everything on Body above SPLIT to the Head mesh. A smaller figure keeps that mesh within one module.
    for height in (HEIGHT, 8.6, 8, 7.4, 6.8):
        scale = height / (top - min(0, low))
        upper = len(merged["Head"].faces) if "Head" in merged else 0
        upper += sum((f.calc_center_median().z - min(0, low)) * scale > SPLIT for f in merged["Body"].faces)
        if upper <= 4200:
            break
    for bm in merged.values():
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        for v in bm.verts:
            v.co = Vector((v.co.x, v.co.y, v.co.z - min(0, low))) * scale

    def build(kit):
        kit.bm = merged
    pivots = {key: Vector((p.x, p.y, p.z - min(0, low))) * scale for key, p in pivots.items() if key in merged}
    return SimpleNamespace(PALETTE=palette, PIVOTS=pivots, build=build)


def run(name, scratch, previews):
    key = "Guard" + name
    # build_pets looks its artists up by module name, so the prepared guardian is registered as one.
    sys.modules["creatures." + key.lower()] = prepare(name)
    build_pets.DESIGNS[key] = {"original": True}
    build_pets.build(key, Path("none"), scratch, previews)


if __name__ == "__main__":
    import os
    selection, *flags = sys.argv[sys.argv.index("--") + 1:]
    scratch = Path(os.environ["TEMP"]) / "steal-egg-pet-previews"
    scratch.mkdir(exist_ok=True)
    for name in KEYS if selection == "all" else [key.removeprefix("Guard") for key in selection.split(",")]:
        run(name, scratch, "preview" in flags)
