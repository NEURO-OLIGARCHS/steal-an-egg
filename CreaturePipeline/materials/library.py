"""Material slots shared by every creature.

A creature supplies a palette {slot: "rrggbb"}. A slot whose name starts with "glow" is emissive: it exports to
Roblox as Neon and is never darkened by baked ambient occlusion. Every other slot exports as SmoothPlastic with its
colour carried by vertex colours (palette colour x per-shape jitter x ambient occlusion x height gradient).
"""
import bpy

ROBLOX_CLASS = {"glow": "Neon"}
DEFAULT_CLASS = "SmoothPlastic"


def is_glow(slot):
    return slot.startswith("glow")


def roblox_material(slot):
    return "Neon" if is_glow(slot) else DEFAULT_CLASS


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_linear(h):
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def make_blender_materials(palette):
    """One Blender material per slot. Colour comes from the Col vertex attribute so AO and jitter are visible."""
    mats = {}
    for slot, hexcolor in palette.items():
        name = "CP_" + slot
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        attr = nt.nodes.new("ShaderNodeVertexColor")
        attr.layer_name = "Col"
        nt.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.55
        if is_glow(slot):
            nt.links.new(attr.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1.6
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        m.diffuse_color = (*hex_to_linear(hexcolor), 1)
        m["cp_hex"] = hexcolor
        mats[slot] = m
    return mats
