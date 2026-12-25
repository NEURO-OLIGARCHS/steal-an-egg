"""Sandglass Giraffe (asset key SandglassFox), a giraffe calf whose horns carry a glowing hourglass."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit, oval

PALETTE = {
    "coat": "ffc24f", "coat_light": "ffd981", "coat_shade": "eb9a35", "patch": "c45a2c", "patch_dark": "96401f", "cream": "fff2d4", "cream_shade": "f2d3a0",
    "hoof": "5b2f33", "hoof_dark": "3f2028", "mane": "a8432a", "mane_light": "d96a38", "ear": "ff9f82", "nose": "4b2630",
    "teal": "19aaa4", "teal_light": "55dccb", "teal_dark": "107579", "clay": "d44f32", "thread": "fff0c8",
    "gold": "f0ae34", "gold_light": "ffe085", "gold_dark": "b26f22", "glass": "c5f6f0", "glass_light": "f0fffb", "glow_sand": "ffc845", "glow_grain": "fff0a8",
    "ink": "271a29", "white": "ffffff", "iris": "13908f", "iris_light": "7ff0d4", "spark": "ffffff", "cheek": "ff8d70",
}
PIVOTS = {"Leg_F_L": (.95, 1.15, 2.9), "Leg_F_R": (-.95, 1.15, 2.9), "Leg_B_L": (.95, -1.55, 2.7), "Leg_B_R": (-.95, -1.55, 2.7)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))
SPOTS = ([(-.46, -.2), (-.12, -.5), (.4, -.4), (.52, .1), (.16, .48), (-.36, .36)], [(-.5, .05), (-.24, -.46), (.3, -.48), (.5, -.02), (.26, .42), (-.22, .46)],
         [(-.4, -.38), (.22, -.5), (.5, -.12), (.36, .38), (-.16, .5), (-.5, .12)])


def build(b):
    k = Kit(b)
    B = "Body"

    def spot(point, normal, s, i, bone=B, pair=True):
        with k.on(point, normal):
            k.panel(bone, [(x * s, z * s) for x, z in SPOTS[i % 3]], .2, "patch", "patch_dark", .06, pair, f=.045)

    # Sloping calf body.
    k.block(B, (0, .35, 3.85), (3.0, 2.7, 2.8), "coat", .75, 2, bands=((.28, "coat_shade"),))
    k.block(B, (0, -1.25, 3.55), (2.85, 2.5, 2.45), "coat", .75, 2, (9, 0, 0), bands=((.28, "coat_shade"),))
    k.block(B, (0, -.3, 2.62), (1.9, 3.3, .6), "cream", .26, 1)
    k.block(B, (0, 1.55, 3.85), (1.9, .8, 2.0), "cream", .38, 2, (-8, 0, 0))
    for i, (f, z, s) in enumerate(((1.0, 4.35, .85), (1.05, 3.35, .8), (-1.75, 3.85, .95), (-1.55, 2.95, .75), (-2.2, 3.1, .5))):
        spot((1.5 if f > 0 else 1.4, f, z), (1, 0, .08), s, i)
    for i, (x, z, s) in enumerate(((.45, 3.95, .85), (-.5, 3.7, .75), (.35, 3.05, .7), (-.45, 2.95, .55))):
        spot((x, -2.5 + (.12 if z < 3.2 else 0), z), (0, -1, .15), s, i, pair=False)

    # Woven saddle cloth with a gold hem and tassels.
    wrap = [(0, .3, 4.24), (0, -1.25, 4.1)]
    k.limb(B, wrap, [(1.62, 1.13), (1.62, 1.1)], ["teal"], 2, corner=.7, tip=0)
    for f, z in ((.27, 4.26), (-1.1, 4.12)):
        k.limb(B, [(0, f, z), (0, f - .18, z)], [(1.67, 1.17), (1.67, 1.17)], ["gold"], 2, corner=.7, tip=0)
    with k.on((1.6, -.48, 4.2), (1, 0, 0)):
        k.chip(B, [(-.46, 0), (0, -.44), (.46, 0), (0, .44)], .16, "clay", .03, .06, True)
        k.chip(B, [(-.24, 0), (0, -.23), (.24, 0), (0, .23)], .1, "thread", .03, .11, True)
    k.block(B, (1.52, -.48, 3.2), (.34, 1.75, .26), "gold", .08, 0, pair=True)
    for i in range(4):
        f = -1.12 + .43 * i
        k.tube(B, [(1.54, f, 3.12), (1.56, f, 2.7)], [.1, .17], ["clay" if i % 2 else "teal_light"], 5, True)

    # Tall neck with patches, a cropped mane and a bead collar.
    neck = [Vector((0, 1.0, 4.6)), Vector((0, 1.62, 5.6)), Vector((0, 1.85, 6.7)), Vector((0, 1.95, 7.9))]
    k.limb(B, neck, [(1.12, 1.1), (.9, .9), (.76, .78), (.74, .76)], ["coat"], 2, corner=.6)
    for i, (f, z, x, s) in enumerate(((1.3, 5.15, .99, .72), (1.75, 5.95, .85, .68), (1.75, 6.75, .75, .62), (1.5, 6.3, .79, .4))):
        spot((x, f, z), (1, 0, .12), s, i + 1)
    for i, (x, z, s) in enumerate(((.25, 5.95, .5), (-.22, 6.6, .46))):
        spot((x, 2.56 if z < 6.3 else 2.6, z), (0, 1, .1), s, i, pair=False)
    for i in range(6):
        t = i / 5
        with k.at((0, .28 + .92 * t ** .7, 5.55 + 2.75 * t), (-62 + 34 * t, 0, 0)):
            k.block(B, (0, 0, .12), (.42, .62, .75), "mane" if i % 2 else "mane_light", .12, 1, top=(.6, .75))
    for z, r, tone in ((5.32, 1.24, "teal"), (5.56, 1.16, "gold"), (5.78, 1.08, "clay")):
        k.collar(B, (0, 1.35 + (z - 5.32) * .45, z), (0, .5, 1), r, .2, tone, 14)

    # Head.
    with k.at((0, 2.35, 8.5), (-4, 0, 0), 1.1):
        k.block(B, (0, 0, 0), (2.85, 2.45, 2.35), "coat", .75, 2, top=.92, bands=((.26, "coat_light"),))
        k.block(B, (0, 1.4, -.52), (2.0, 1.6, 1.3), "cream", .5, 2, top=.86, bands=((.35, "cream_shade"),))
        k.dot(B, (.44, 2.17, -.3), (.1, 1, .2), (.24, .3), "nose", .03, pair=True)
        k.smile(B, (0, 2.14, -.86), 1.05, .22, .055, "nose", .08)
        k.eyes(B, (.94, 1.1, .36), 1.08, 1.2, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=17, pitch=4, look=(-.07, -.02), lid="coat_shade", cover=.16,
               slope=-.1, iris=.82, pupil=.46, rim=.11, lash="ink")
        for z, l in ((.52, .4), (.3, .46)):
            k.limb(B, [(1.5, 1.05, z), (1.55 + l * .7, 1.1, z + l * .5)], [.07, .02], ["ink"], 0, True, tip=0)
        k.dot(B, (1.27, .98, -.42), (.7, 1, 0), (.48, .34), "cheek", .06, pair=True)
        spot((0, 1.2, .82), (0, 1, .25), .6, 0, pair=False)
        spot((1.4, -.45, .1), (1, 0, .05), .75, 1)
        spot((.35, -1.2, .1), (0, -1, 0), .75, 2, pair=False)
        for s in (1, -1):
            with k.at((1.32 * s, -.35, .62), (4, 72 * s, 10 * s)):
                shape = [(-.26, -.2), (.26, -.2), (.46, .5), (.32, 1.05), (0, 1.38), (-.32, 1.05), (-.46, .5)]
                k.panel(B, shape, .32, "coat", "coat_shade", .1, f=.14)
                k.panel(B, [(x * .58, .12 + z * .72) for x, z in shape], .12, "ear", bevel=.04, f=.18)
        # Horns curve in like two hands and grip the hourglass by its waist rings.
        k.limb(B, [(.72, -.15, .95), (1.02, -.15, 1.65), (1.0, -.15, 2.45), (.72, -.15, 2.85)], [.3, .25, .24, .24], ["coat", "coat_shade", "patch"], 1, True)
        k.block(B, (.74, -.15, 2.72), (.56, .62, .56), "patch_dark", .2, 1, (0, -20, 0), pair=True)
        k.block(B, (0, -.15, 1.2), (1.7, .9, .3), "gold_dark", .12, 1)
        with k.at((0, -.15, 1.28)):
            k.stack(B, [(0, .72, .72, .5), (.08, .82, .82, .55), (.24, .82, .82, .55), (.32, .7, .7, .48)], "gold", 2)
            k.tube(B, [(0, 0, .3), (0, 0, .62), (0, 0, 1.02), (0, 0, 1.42), (0, 0, 1.55), (0, 0, 1.95), (0, 0, 2.35), (0, 0, 2.66)], [.56, .62, .5, .16, .16, .5, .62, .56],
                   ["glow_sand", "glow_sand", "glass", "glass_light", "glow_grain", "glow_sand", "glass_light"], 10)
            k.collar(B, (0, 0, 1.485), (0, 0, 1), .27, .16, "gold_light", 8)
            k.stack(B, [(2.62, .7, .7, .48), (2.7, .82, .82, .55), (2.86, .82, .82, .55), (2.94, .6, .6, .42)], "gold", 2)
            for i in range(4):
                a = pi / 4 + pi / 2 * i
                k.tube(B, [(.7 * cos(a), .7 * sin(a), .28), (.7 * cos(a), .7 * sin(a), 2.68)], [.075, .075], ["gold_dark"], 5)
            k.block(B, (0, 0, 3.05), (.42, .42, .36), "teal_light", .15, 1)

    # Knobbly legs with cream socks.
    for leg, x, f, top in (("Leg_F_L", .95, 1.15, 3.25), ("Leg_B_L", .95, -1.6, 3.0)):
        k.limb(leg, [(x, f, top), (x + .03, f, 1.95), (x + .05, f + .04, 1.55), (x + .06, f, .6)], [(.62, .72), (.46, .5), (.52, .54), (.46, .48)], ["coat", "coat_shade", "cream"], 1, True, corner=.7)
        k.block(leg, (x + .07, f + .1, .34), (1.08, 1.2, .68), "hoof", .22, 1, top=.84, pair=True, bands=((.3, "hoof_dark"),))
        k.dot(leg, (x + .07, f + .66, .38), (0, 1, .2), (.18, .4), "hoof_dark", .03, 4, True)
        with k.on((x + .54, f, 2.45), (1, 0, .12)):
            k.panel(leg, [(a * .62, c * .72) for a, c in SPOTS[1]], .2, "patch", "patch_dark", .06, True, f=.02)
        k.collar(leg, (x + .06, f, .84), (0, 0, 1), .56, .16, "teal", 8, True)

    # Tail with a braided cord and dark tuft.
    tail = [Vector((0, -2.45, 4.25)), Vector((.05, -2.95, 4.0)), Vector((.18, -3.15, 3.3)), Vector((.2, -3.15, 2.75))]
    k.limb(B, tail, [.2, .16, .13, .13], ["coat", "coat_shade", "coat"], 1, tip=0)
    k.collar(B, tail[-1], (0, 0, 1), .24, .2, "gold", 6)
    for dx, df in ((0, -.3), (.26, .05), (-.24, .05)):
        k.leaf(B, tail[-1] - Vector((0, 0, .05)), tail[-1] + Vector((dx, df, -1.15)), .24, (dx, df, .1), ("mane_light", "mane", "patch_dark"), .15)
    k.report()
