"""Yarnbear, an original Plush World hamster with stuffed cheeks, hugging a ball of yarn it will not give back."""
import math

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "plush": "ffb85e", "plush_light": "ffd290", "plush_dark": "ee9444", "stripe": "c9703a", "cream": "fff6e4", "cream_shade": "f3dfc2",
    "blush": "ff9fae", "pink": "ffb7bd", "pink_dark": "ec8293", "ink": "2b1730", "iris": "4a2442", "iris_light": "9c4f7a", "spark": "ffffff", "white": "fffaf4",
    "mouth": "7a2d44", "thread": "a3542f", "yarn": "9b8cf2", "yarn_dark": "7564d6", "mint": "86e6c8", "mint_dark": "52bf9f", "rose": "ff86a8", "rose_dark": "e45f87",
    "needle": "f0c27a", "needle_dark": "c98b47", "bead": "ff6f91",
}
PIVOTS = {"Leg_F_L": P(1.05, .5, .75), "Leg_F_R": P(-1.05, .5, .75)}


def build(b):
    k = Kit(b)
    k.soft("Leg_F_L", (1.08, .95, .36), (.62, 1.0, .37), "pink", 2.8, 3, (0, 0, 10), True)
    for i in range(3):
        k.soft("Leg_F_L", (.86 + i * .3, 1.86 - i * .06, .32), (.18, .22, .2), "pink_dark", 2.4, 2, pair=True)

    # One big dumpling of a body with a cream front and a dorsal stripe.
    k.soft("Body", (0, -.15, 2.5), (2.2, 1.95, 2.3), "plush", 2.5, 6, warp=lambda x, f, z: (x * (1 - .1 * z), f * (1 - .06 * z), z),
           paint=lambda x, f, z: "cream" if f > .52 and z < .75 else None)
    k.soft("Body", (0, .1, 5.05), (2.15, 1.75, 1.72), "plush", 2.6, 6, warp=lambda x, f, z: (x * (1 - .12 * z), f, z),
           paint=lambda x, f, z: "cream" if f > .6 and z < -.2 else "cream" if f > .3 and z < -.55 else None)
    for z0, z1, w in ((5.0, 6.35, .44), (3.4, 4.6, .5), (1.4, 3.1, .52)):
        k.decal("Body", (0, -1.6, (z0 + z1) / 2), (0, -1, .1 if z0 >= 5 else 0), w, (z1 - z0) / 2 + .15, "stripe", .06, 10)
    k.stitches("Body", [(-.62, -1.8, 1.1 + i * .27) for i in range(21)], "thread", (-.1, -1, 0), (.22, .07), .16, pair=True)
    k.decal("Body", (0, 1.35, 6.4), (0, 1, .75), .3, .72, "cream", .06, 10)

    # Overfull cheeks, tiny nose, two proud teeth.
    k.soft("Body", (1.42, 1.0, 4.42), (1.05, .95, .95), "cream", 2.4, 4, pair=True, paint=lambda x, f, z: "plush_light" if z > .55 else None)
    q, m = k.on("Body", (1.42, 1.0, 4.4), (.42, 1, .02))
    k.disc("Body", q - m * .03, m, .4, .27, "blush", .07, 10, pair=True)
    k.soft("Body", (0, 1.75, 4.85), (.62, .42, .44), "cream", 2.5, 3)
    k.soft("Body", (0, 2.14, 5.06), (.25, .16, .17), "pink_dark", 2.5, 2)
    k.crease("Body", [(0, 2.2, 4.94), (0, 2.2, 4.7)], .045, "mouth", .02, ends=1)
    k.crease("Body", [(-.46, 2, 4.72), (-.22, 2.2, 4.58), (0, 2.2, 4.7), (.22, 2.2, 4.58), (.46, 2, 4.72)], .055, "mouth", .02)
    for x in (-.13, .13):
        k.bx("Body", (x, 2.1, 4.44), (.23, .13, .32), "white", .04)
    p, n = k.on("Body", (0, .2, 5.6), (.62, 1, .05))
    k.eye("Body", (p.x, p.y - .13, p.z), (.36, 1, .06), .54, .62, "iris", "iris_light", tilt=0, pupil=(.56, .62))
    k.brow("Body", (p.x + .02, p.y - .12, p.z + .82), (.36, 1, .35), .3, .1, "stripe", 14)
    for s in (1, -1):
        k.soft("Body", (1.5 * s, -.05, 6.6), (.66, .3, .68), "plush_dark", 2.3, 4, (0, 16 * s, -10 * s))
        k.soft("Body", (1.52 * s, .18, 6.6), (.44, .16, .46), "pink", 2.3, 3, (0, 16 * s, -10 * s))
    for x, dx in ((-.22, -.4), (0, .08), (.24, .5)):
        k.leaf("Body", (x, .5, 6.6), (x + dx, .95, 7.5 - abs(dx) * .5), .27, (0, 1, .4), ("plush_light", "plush_dark", "plush_dark"), .17)

    # The precious ball: a wound core, two crossing skeins and needles.
    c = Vector((0, 2.3, 2.35))
    k.wound("Body", c, 1.38, (.5, .8, .5), ("yarn", "yarn_dark"), strands=8, n=16, ridge=.06)
    k.wound("Body", c, 1.38, (-.8, .15, .55), ("mint", "mint_dark"), (-26, 26), 4, 18, .05, .075)
    k.wound("Body", c, 1.38, (.45, -.35, 1), ("rose", "rose_dark"), (4, 32), 3, 18, .05, .13)
    for s, tip in ((1, (2.45, 2.75, 3.95)), (-1, (-2.4, 2.95, 3.75))):
        k.tube("Body", [c + Vector((.2 * s, .1, .2)), tip], [.1, .1], ["needle"], 6)
        k.soft("Body", tip, (.24, .24, .24), "bead" if s > 0 else "mint", 2, 2)

    # Short arms with grabby paws keep it close.
    k.tube("Body", [(1.75, .35, 3.55), (2.15, .95, 2.95), (1.85, 1.95, 2.6), (1.28, 2.75, 2.72)], [.52, .52, .44, .34], ["plush"], 8, True)
    k.soft("Body", (1.12, 2.98, 2.76), (.36, .34, .34), "pink", 2.5, 3, pair=True)
    for i in range(3):
        k.cone("Body", (1.02, 3.05, 2.94 - i * .19), (.74, 3.32, 2.98 - i * .23), .2, .1, "pink_dark", 5, True)

    # Loose strands tangled round the hips.
    k.band("Body", (0, -.1, 1.75), (.22, .1, 1), "yarn", .17, .12, 20, up=(0, 1, 0), rim="yarn_dark", reach=2.7)
    k.band("Body", (0, -.1, 2.35), (-.3, .05, 1), "mint", .17, .12, 20, up=(0, 1, 0), rim="mint_dark", reach=2.7)
    k.soft("Body", (0, -2.1, 1.25), (.36, .32, .34), "cream", 2.3, 2)
