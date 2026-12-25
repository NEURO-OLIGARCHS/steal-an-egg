"""Adapt licensed low-poly pets in Blender and export compact vertex-coloured Roblox meshes.

Run inside Blender: blender -b --python tools/build_pets.py -- <asset directory> <key|all>.
The authoring frame and bevel kit match the guardian pipeline. No asset upload is required.
"""
import math
import importlib
import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PIPELINE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PIPELINE), str(PIPELINE / "tools")]
from assemble import clear_scene
from export_all import group_modules, lua, rb
from generators.blocks import Builder, P
from generators.detail import bake_colors
from materials.library import hex_to_linear, is_glow, linear_to_srgb, make_blender_materials
from pet_designs import DESIGNS, decorate
from render import aim, render, setup_stage


def add_triangle(groups, section, positions, color, rgb):
    group = groups.setdefault(section, {"bone": section[0], "cls": section[1], "pos": {}, "pl": [],
                                        "nor": {}, "nl": [], "col": {}, "cl": [], "tris": [], "rgb": []})
    a, b, c = positions
    normal = (b - a).cross(c - a)
    if normal.length_squared < 1e-12:
        return
    normal = tuple(round(v, 2) for v in rb(normal.normalized()))
    if normal not in group["nor"]:
        group["nor"][normal] = len(group["nl"]) + 1
        group["nl"].append(normal)
    if color not in group["col"]:
        group["col"][color] = len(group["cl"]) + 1
        group["cl"].append(color)
        group["rgb"].append(rgb)
    tri = []
    for pos in positions:
        key = tuple(round(v, 3) for v in rb(pos))
        if key not in group["pos"]:
            group["pos"][key] = len(group["pl"]) + 1
            group["pl"].append(key)
        tri.append((group["pos"][key], group["nor"][normal], group["col"][color]))
    if len({corner[0] for corner in tri}) == 3:
        group["tris"].extend(tri)


def color_hex(rgb):
    return "".join(f"{round(255 * linear_to_srgb(channel)):02x}" for channel in rgb)


def texel(texture, uv):
    width, height, pixels = texture
    x = int(uv.x * width) % width
    y = int(uv.y * height) % height
    start = 4 * (y * width + x)
    return tuple(pixels[start:start + 3])


def painted_triangle(groups, key, points, uv, texture, recolor, depth):
    center = (uv[0] + uv[1] + uv[2]) / 3
    rgb = texel(texture, center)
    if depth and any(max(abs(a - b) for a, b in zip(rgb, texel(texture, probe.lerp(center, .2)))) > .11 for probe in uv):
        a,b,c = points
        u,v,w = uv
        ab,bc,ca = (a+b)/2,(b+c)/2,(c+a)/2
        uv_ab,uv_bc,uv_ca = (u+v)/2,(v+w)/2,(w+u)/2
        for p,q in (((a,ab,ca),(u,uv_ab,uv_ca)), ((ab,b,bc),(uv_ab,v,uv_bc)),
                    ((ca,bc,c),(uv_ca,uv_bc,w)), ((ab,bc,ca),(uv_ab,uv_bc,uv_ca))):
            painted_triangle(groups, key, p, q, texture, recolor, depth-1)
        return
    if recolor:
        luma = rgb[0]*.2126 + rgb[1]*.7152 + rgb[2]*.0722
        if .025 < luma < .78:
            blend=.69 if luma<.61 else .36
            rgb=tuple((1-blend)*a+blend*b*(.62+1.12*luma) for a,b in zip(rgb,recolor))
    add_triangle(groups, key, points, color_hex(rgb), rgb)


def adapt(source, spec, groups):
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH" and obj.vertex_groups]
    assert meshes, f"No licensed pet mesh in {source}"
    pack, model = spec["source"].split("/")
    cube_walkers = pack == "cube" and model != "Hedgehog"
    cube_bipeds = {"Demon", "Giant", "Goblin", "Skeleton", "Skeleton_Armor", "Yeti"}
    stand = pack == "mech" or (cube_walkers and model in cube_bipeds)
    idle = bpy.data.actions.get("Idle") if stand else None
    for armature in [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]:
        armature.data.pose_position = "POSE" if idle else "REST"
        if idle:
            armature.animation_data.action = idle
            armature.animation_data.action_slot = idle.slots[0]
    if idle:
        bpy.context.scene.frame_set(0)
    for obj in meshes:
        mesh = obj.data
        mesh.calc_loop_triangles()
        budget = 3700 // len(meshes)
        if len(mesh.loop_triangles) > budget:
            reduction = obj.modifiers.new("Ranch triangle budget", "DECIMATE")
            reduction.ratio = budget / len(mesh.loop_triangles)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    evaluated = [obj.evaluated_get(graph) for obj in meshes]
    baked = [(obj,obj.to_mesh(preserve_all_data_layers=True,depsgraph=graph)) for obj in evaluated]
    raw = [obj.matrix_world @ v.co for obj,mesh in baked for v in mesh.vertices]
    low = Vector(tuple(min(v[i] for v in raw) for i in range(3)))
    high = Vector(tuple(max(v[i] for v in raw) for i in range(3)))
    origin = Vector(((low.x+high.x)/2, (low.y+high.y)/2, low.z))
    height = high.z-low.z
    size = (high-low) / height
    images = {}
    limbs = {}
    vertices, faces = [], []
    for obj,mesh in baked:
        mesh.calc_loop_triangles()
        coords = [(obj.matrix_world @ vertex.co-origin)/height for vertex in mesh.vertices]
        offset = len(vertices)
        vertices.extend(coords)
        faces.extend(tuple(offset+i for i in tri.vertices) for tri in mesh.loop_triangles)
        names = {group.index: group.name for group in obj.vertex_groups}
        uvmap = mesh.uv_layers.active
        mats = []
        for mat in mesh.materials:
            nodes = mat.node_tree.nodes
            surface = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"),None)
            image = next((node.image for node in nodes if node.type == "TEX_IMAGE" and node.image), None)
            if image and image.name not in images:
                images[image.name] = (*image.size, image.pixels[:])
            color = spec.get("material", {}).get(mat.name.split(".")[0])
            base = surface.inputs["Base Color"].default_value if surface else mat.diffuse_color
            mats.append((images.get(image.name) if image else None, hex_to_linear(color) if color else tuple(base)[:3]))
        for tri in mesh.loop_triangles:
            points = tuple(coords[index] for index in tri.vertices)
            strongest = {}
            for index in tri.vertices:
                for influence in mesh.vertices[index].groups:
                    group = names[influence.group]
                    if group[-2:] not in (".L", ".R"):
                        continue
                    side = group[-1]
                    section = None
                    if spec["wings"] and "Wing" in group:
                        section = "Wing_" + side
                    elif cube_walkers and "Leg" in group:
                        section = ("Leg_B_" if "Back" in group else "Leg_F_") + side
                    if section:
                        strongest[section] = strongest.get(section, 0) + influence.weight
            section = max(strongest,key=strongest.get) if strongest else "Body"
            if strongest.get(section,0) < 1.5:
                section = "Body"
            key = (section, "matte")
            if section != "Body":
                limbs.setdefault(section, []).extend(points)
            material = mesh.polygons[tri.polygon_index].material_index
            texture, rgb = mats[material]
            if texture and uvmap:
                uv = tuple(uvmap.data[i].uv.copy() for i in tri.loops)
                tint = spec.get("wing_tint",spec.get("tint")) if section.startswith("Wing_") else spec.get("tint")
                painted_triangle(groups, key, points, uv, texture, hex_to_linear(tint) if tint else None,
                                 spec.get("texture_depth", 2))
            else:
                add_triangle(groups, key, points, color_hex(rgb), rgb)
        obj.to_mesh_clear()
    clear_scene()
    pivots = {}
    for section, points in limbs.items():
        anchor = (lambda point: -point.z) if section.startswith("Leg_") else (lambda point: abs(point.x))
        inner = sorted(points, key=anchor)[:max(3,len(points)//12)]
        pivots[section] = sum(inner, Vector()) / len(inner)
    return size, pivots, BVHTree.FromPolygons(vertices,faces,all_triangles=True)


def details(groups, spec, size, surface, pivots):
    palette = spec["palette"]
    kit = Builder(palette)
    decorate(kit, spec, size, surface, pivots)
    for section, bm in kit.bm.items():
        for a,b,c in bm.calc_loop_triangles():
            slot = kit.slots[a.face.material_index]
            rgb = hex_to_linear(palette[slot])
            cls = "glow" if is_glow(slot) else "matte"
            add_triangle(groups, (section, cls), (a.vert.co, b.vert.co, c.vert.co), palette[slot], rgb)
        bm.free()


def original(name, groups):
    artist=importlib.import_module("creatures."+name.lower())
    slots=list(artist.PALETTE)
    material=make_blender_materials(artist.PALETTE)
    kit=Builder(slots)
    artist.build(kit)
    objects=[]
    for section,bm in kit.bm.items():
        mesh=bpy.data.meshes.new(section)
        bm.to_mesh(mesh)
        bm.free()
        for slot in slots:
            mesh.materials.append(material[slot])
        obj=bpy.data.objects.new(section,mesh)
        obj["cp_slot_map"]=list(range(len(slots)))
        bpy.context.scene.collection.objects.link(obj)
        objects.append(obj)
    height=max(v.co.z for obj in objects for v in obj.data.vertices)
    bake_colors(objects,slots,artist.PALETTE,height,ao_strength=.39)
    for obj in objects:
        mesh=obj.data
        mesh.calc_loop_triangles()
        colors=mesh.color_attributes["Col"].data
        for tri in mesh.loop_triangles:
            raw=[mesh.vertices[i].co for i in tri.vertices]
            part=obj.name
            if part=="Body" and sum(v.z for v in raw)/3>4.32:
                part="Head"
            slot=slots[mesh.polygons[tri.polygon_index].material_index]
            rgb=tuple(sum(colors[loop].color[i] for loop in tri.loops)/3 for i in range(3))
            add_triangle(groups,(part,"glow" if is_glow(slot) else "matte"),
                         [v/height for v in raw],color_hex(rgb),rgb)
    # The Python spec is the source. Set CP_BLEND=1 to also keep an editable scene.
    if os.environ.get("CP_BLEND"):
        bpy.ops.wm.save_as_mainfile(filepath=str(PIPELINE / "creatures" / (name.lower()+".blend")))
    clear_scene()
    return {name:p/height for name,p in artist.PIVOTS.items()}


def preview(groups, name, center, size, path):
    materials = make_blender_materials({"pet": "ffffff", "glow_pet": "ffffff"})
    for key, group in groups.items():
        corners = group["tris"]
        triangles = [tuple(corner[0]-1 for corner in corners[i:i+3]) for i in range(0,len(corners),3)]
        mesh = bpy.data.meshes.new("_".join(key))
        mesh.from_pydata([(x,-z,y) for x,y,z in group["pl"]], [], triangles)
        mesh.materials.append(materials["glow_pet" if key[1]=="glow" else "pet"])
        colors = mesh.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
        for loop, corner in enumerate(corners):
            colors.data[loop].color = (*group["rgb"][corner[2]-1],1)
        obj = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
    camera = setup_stage(size.y)
    ground=bpy.data.materials["PV_GroundMat"].node_tree.nodes["Principled BSDF"]
    ground.inputs["Base Color"].default_value=(.105,.142,.19,1)
    bpy.data.lights["PV_Sun"].energy=2.85
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(size.x,size.y,size.z)*1.25
    target = (center.x, -center.z, center.y)
    for view, at in (("front",(2,-3,1.52)),("back",(-2,3,1.51))):
        aim(camera, at, target)
        render(camera, str(path / (name+"-"+view+".png")), (440, 440))
    join_views(name, path)


def join_views(name, path):
    """One tracked front/back image per species."""
    import numpy
    sides = []
    for view in ("front","back"):
        image = bpy.data.images.load(str(path / (name+"-"+view+".png")), check_existing=False)
        sides.append(numpy.array(image.pixels[:]).reshape(image.size[1], image.size[0], 4))
        bpy.data.images.remove(image)
    both = numpy.concatenate(sides, axis=1)
    target = PIPELINE / "exports/pets" / name
    target.mkdir(parents=True, exist_ok=True)
    sheet = bpy.data.images.new("PV_Sheet", both.shape[1], both.shape[0], alpha=False)
    sheet.pixels = both.ravel().tolist()
    sheet.filepath_raw = str(target / "preview.png")
    sheet.file_format = "PNG"
    sheet.save()
    bpy.data.images.remove(sheet)


def build(name, pool, scratch, previews, depth=None):
    # Species with their own module in creatures/ need no registry entry.
    spec = {"original": True} if (PIPELINE / "creatures" / (name.lower()+".py")).exists() else dict(DESIGNS[name])
    if depth is not None:
        spec["texture_depth"] = depth
    clear_scene()
    groups = {}
    if spec.get("original"):
        pivots=original(name,groups)
    else:
        size,pivots,surface=adapt(pool / (spec["source"]+".gltf"),spec,groups)
        details(groups,spec,size,surface,pivots)
    groups = {key: group for key, group in groups.items() if group["tris"]}
    positions = [pos for group in groups.values() for pos in group["pl"]]
    low = Vector(tuple(min(v[i] for v in positions) for i in range(3)))
    high = Vector(tuple(max(v[i] for v in positions) for i in range(3)))
    center = (low+high)/2
    modules, parts = group_modules(name, groups, center, None, flat=True)
    triangle_count = sum(part["tris"] for part in parts)
    module_size=sum(len(body) for module in modules for body in module)
    if spec.get("texture_depth",0)>0 and (triangle_count>5400 or module_size>=180000):
        return build(name,pool,scratch,previews,spec["texture_depth"]-1)
    assert 60<=triangle_count<=(9500 if spec.get("original") else 6000), (name,triangle_count)
    assert all(part["tris"]<=6000 for part in parts), (name, parts)
    height=high.y-low.y
    footprint=max(math.hypot(x-center.x,z-center.z) for x,_,z in positions)/height
    header = dict(height=height, footprint=footprint, pivots={k:list(rb(p)-center) for k,p in pivots.items()})
    dest = PIPELINE.parent / "src/Content/PetMeshes" / (name+".luau")
    dest.parent.mkdir(exist_ok=True)
    generated="-- Generated by CreaturePipeline/tools/build_pets.py.\n"
    if module_size<185000:
        source="return "+lua(header)[:-1]+",parts={\n"+"\n".join(body for module in modules for body in module)+"\n}}\n"
    else:
        folder=dest.with_suffix("")
        folder.mkdir(exist_ok=True)
        source="local parts={}\n"
        for index,module in enumerate(modules,1):
            body="\n".join(module)
            assert len(body)<185000,(name,index,len(body))
            (folder/f"Mesh{index}.luau").write_text(generated+"return {\n"+body+"\n}\n",encoding="utf-8")
            source+=f"for _,part in require(script.Mesh{index}) do table.insert(parts,part) end\n"
        source+="return "+lua(header)[:-1]+",parts=parts}\n"
    dest.write_text(generated+source,encoding="utf-8")
    print(f"PET {name}: {triangle_count} triangles, {len(parts)} meshes, footprint {footprint:.3f}")
    if previews:
        preview(groups, name, center, high-low, scratch)


if __name__ == "__main__":
    pool, selection, *flags = sys.argv[sys.argv.index("--")+1:]
    scratch = Path(os.environ["TEMP"]) / "steal-egg-pet-previews"
    scratch.mkdir(exist_ok=True)
    for name in DESIGNS if selection == "all" else selection.split(","):
        build(name, Path(pool), scratch, "preview" in flags)
