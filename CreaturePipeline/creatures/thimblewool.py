"""Thimblewool, an original Plush World lamb wound from yarn, with a thimble hat and a needle through its fleece."""
import math

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit, basis

PALETTE = {
    "yarn": "fff0dc", "yarn_shade": "f3d9bd", "mint": "86e0c4", "mint_deep": "55c2a6", "blush": "ffa3bd", "blush_deep": "f47c9f",
    "felt": "9c6078", "felt_light": "b87a90", "felt_dark": "77455e", "hoof": "4f2f49", "ink": "26182e", "white": "fffaf5",
    "iris": "35a894", "iris_light": "96f0cf", "spark": "ffffff", "mouth": "4d2740", "nose": "ffb3c2",
    "thimble": "c9d3ec", "thimble_light": "eef3ff", "thimble_dark": "8b97bd", "gold": "ffc652", "gold_dark": "cf8c32", "steel": "dfe7f7",
}
PIVOTS = {"Leg_F_L": P(.92, .55, 1.9), "Leg_F_R": P(-.92, .55, 1.9), "Leg_B_L": P(.95, -1.65, 1.9), "Leg_B_R": P(-.95, -1.65, 1.9)}


def build(b):
    k = Kit(b)
    for leg, f in (("Leg_F_L", .55), ("Leg_B_L", -1.65)):
        x = PIVOTS[leg].x
        k.tube(leg, [(x, f, 2.2), (x, f, 1.2), (x, f + .02, .5)], [.46, .4, .42], ["felt"], 8, True)
        k.soft(leg, (x, f + .1, .26), (.48, .56, .27), "hoof", 3.2, 3, pair=True)
        k.ring(leg, (x, f, .68), (0, 0, 1), .43, .13, "blush", 8, 3, True)
        k.ring(leg, (x, f, .88), (0, 0, 1), .41, .12, "yarn", 8, 3, True)

    # The ball of yarn: a wound core and three crossing skeins.
    core, r = (0, -.55, 3.45), (1.95, 2.15, 1.85)
    k.wound("Body", core, r, (.2, 1, .35), ("yarn", "yarn_shade"), strands=11, n=18, ridge=.055)
    k.wound("Body", core, r, (1, .25, -.35), ("mint", "mint_deep"), (-22, 22), 4, 18, .05, .07)
    k.wound("Body", core, r, (-.75, .55, .75), ("blush", "blush_deep"), (8, 36), 3, 18, .05, .125)
    k.wound("Body", core, r, (.35, -.55, 1), ("yarn", "yarn_shade"), (18, 44), 3, 18, .05, .165)

    # Loose end wanders off behind, and a wound bobble for a tail.
    k.wound("Body", (0, -2.8, 3.9), .52, (.4, .5, 1), ("blush", "blush_deep"), strands=5, n=10, ridge=.12)
    k.tube("Body", [(.1, -3.1, 3.55), (.25, -3.5, 2.6), (.1, -3.55, 1.4), (-.35, -3.4, .45), (-.95, -3.3, .12), (-1.35, -3.7, .11), (-.9, -4.1, .11), (-.5, -3.8, .11)],
           [.1] * 8, ["blush"], 5)

    # Felt face, floppy ears, curls and a bright stare.
    k.soft("Body", (0, 1.75, 4.55), (1.22, 1.12, 1.32), "felt", 2.9, 5, warp=lambda x, f, z: (x * (1 + .1 * z), f, z),
           paint=lambda x, f, z: "felt_light" if z < -.3 and f > .45 else None)
    k.soft("Body", (0, 2.72, 4.05), (.72, .45, .52), "felt_light", 2.6, 4)
    k.soft("Body", (0, 3.1, 4.28), (.28, .16, .18), "nose", 2.6, 2)
    k.crease("Body", [(0, 3.1, 4.15), (0, 3.1, 3.92)], .045, "mouth", .02, ends=1)
    k.crease("Body", [(-.42, 2.9, 3.95), (-.2, 3.1, 3.8), (0, 3.1, 3.92), (.2, 3.1, 3.8), (.48, 2.9, 4.0)], .05, "mouth", .02)
    p, n = k.on("Body", (0, 1.75, 4.95), (.72, 1, 0))
    k.eye("Body", (p.x, p.y - .12, p.z), (.42, 1, .04), .48, .55, white="white", tilt=2, look=(-.06, -.04), gaze=.8, lash=.8, lid="felt_dark", lid_at=.52)
    q, m = k.on("Body", (0, 1.8, 4.2), (1, .85, 0))
    k.disc("Body", q, m, .3, .19, "blush", .05, 10, pair=True, plain=True)
    for s, drop in ((1, 14), (-1, 30)):
        z = 5.0 - drop * .012
        k.soft("Body", (1.72 * s, 1.35, z), (.86, .24, .42), "felt", 2.5, 3, (0, drop * s, 14 * s))
        k.soft("Body", (1.8 * s, 1.55, z - .03), (.6, .12, .25), "blush", 2.5, 2, (0, drop * s, 14 * s))
    for x, f, z, size, slot in ((0, 2.3, 5.85, .46, "yarn"), (.62, 2.1, 5.8, .42, "mint"), (-.62, 2.1, 5.8, .42, "blush"), (1.1, 1.45, 5.75, .42, "yarn"), (-1.1, 1.45, 5.75, .42, "yarn")):
        k.wound("Body", (x, f, z), size, (x + .3, .9, .5), (slot, {"yarn": "yarn_shade", "mint": "mint_deep", "blush": "blush_deep"}[slot]), strands=3, n=7, ridge=.14)

    # Thimble hat, tipped over one ear.
    base, axis = Vector((.12, 1.45, 5.85)), Vector((.2, -.1, 1)).normalized()
    k.loft("Body", base, [(0, 1.0, 1.0, "gold"), (.05, 1.09, 1.09, "gold_dark"), (.24, 1.09, 1.09, "gold"), (.29, .97, .97, "gold_dark"), (1.35, .8, .8, "thimble"),
                          (1.42, .82, .82, "gold"), (1.52, .8, .8, "gold"), (1.72, .55, .55, "thimble_light"), (1.78, .02, .02, "thimble_light")], axis, (0, 1, 0), 14)
    s, u, w = basis(axis, (0, 1, 0))
    for row, high in enumerate((.5, .8, 1.1)):
        radius = .97 - (high - .29) * .16
        for i in range(7):
            a = 2 * math.pi * (i + .5 * (row % 2)) / 7
            d = s * math.cos(a) + u * math.sin(a)
            k.disc("Body", base + axis * high + d * (radius * .985), d, .105, .105, "thimble_dark", .025, 5, axis, plain=True)

    # Needle with a threaded eye.
    a, c = Vector((-2.35, -1.9, 4.2)), Vector((1.0, -.55, 6.35))
    d = (c - a).normalized()
    k.tube("Body", [a, a + d * .5, c - d * .5], [.02, .1, .11], ["steel"], 6)
    k.ring("Body", c - d * .2, (0, 1, .1), .24, .08, "steel", 10, 4, squash=1.5, up=d)
    k.tube("Body", [c - d * .15, c + Vector((.35, .1, .1)), c + Vector((.7, -.1, -.6)), k.on("Body", (0, -.6, 3.4), (.75, .1, .75), .1)[0], k.on("Body", (0, -.6, 3.4), (1, -.1, .3), .06)[0], k.on("Body", (0, -.6, 3.4), (1, -.4, -.1), -.05)[0]], [.075] * 6, ["mint_deep"], 5)
