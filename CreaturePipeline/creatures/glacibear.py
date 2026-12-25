"""Glacibear, a full-grown polar bear of Frostpine Hollow with a living glacier, pines included, on its shoulders."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    fur="fff0d2", light="fffbf0", shade="d3cbd0", deep="a9aabf", ink="1a1b30", nose="23233b", mouth="4a2f45", tongue="e58a98", ear="caa9a6", pad="55597a",
    iris="2c6fc4", glint="8fdcff", spark="ffffff", claw="3a3f5c", ice="4fb4ea", ice_light="93dcfa", ice_deep="2a7cc8", ice_dark="1f5da6",
    snow="ffffff", snow_shade="d8ecfb", glow_ice="8df0ff", pine="2f7d6b", pine_light="4da588", trunk="5d4638")

PIVOTS = {"Leg_F_L": P(1.75, 1.7, 3.4), "Leg_F_R": P(-1.75, 1.7, 3.4), "Leg_B_L": P(1.7, -2.9, 3.4), "Leg_B_R": P(-1.7, -2.9, 3.4)}


def build(b):
    k = Kit(b)

    def coat(s, a):
        return "shade" if 225 < a < 315 else ("light" if 40 < a < 140 else None)
    k.sweep("Body", [((0, -4.2, 3.9), 1.75, 1.7), ((0, -3.1, 4.1), 2.4, 2.25), ((0, -1.2, 4.2), 2.35, 2.15), ((0, .7, 4.55), 2.55, 2.4),
                     ((0, 2.0, 4.75), 2.2, 2.1), ((0, 3.0, 5.0), 1.65, 1.6)], "fur", 16, 2.7, paint=coat, dome=(.6, .5))
    k.lock("Body", (0, -4.75, 4.9), (0, -5.35, 3.6), .5, ("light", "fur", "shade"), (0, -1, .3), thick=.4)

    # Pillar legs, wide snowshoe paws.
    for leg, x, f in (("Leg_F_L", 1.75, 1.75), ("Leg_B_L", 1.7, -2.9)):
        k.blob(leg, (x + .1, f, 3.35), (1.1, 1.35, 1.5), "fur", 2.6, 12, 7, pair=True)
        k.sweep(leg, [((x + .1, f, 2.6), .98, 1.08), ((x + .12, f + .05, 1.5), .9, .98), ((x + .12, f + .1, .6), .98, 1.05, "light")], "fur", 10, 2.6, pair=True, up=(0, 1, 0))
        k.blob(leg, (x + .14, f + .42, .55), (1.18, 1.35, .56), "light", 2.7, 12, 6, pair=True)
        k.toes(leg, (x + .14, f + 1.45, .42), .56, .46, "light", 4, "claw", .32, spread=1.0)
    for x, f, z in ((0, 3.35, 4.2), (.75, 3.15, 4.3), (-.75, 3.15, 4.3), (.38, 3.3, 3.7), (-.38, 3.3, 3.7)):
        k.lock("Body", (x, f - .1, z + .5), (x * 1.05, f + .05, z - .95), .5, ("light", "fur", "shade"), (0, 1, 0))

    # Broad low head with a long roman muzzle.
    with k.pose((0, 3.2, 5.4), 1.2, (-3, 0, 0)):
        head = k.blob("Head", (0, 4.35, 6.05), (1.85, 1.6, 1.5), "fur", 2.6, 16, 9, paint=lambda d: "light" if d.z > .5 else ("shade" if d.z < -.6 else None))
        k.sweep("Head", [((0, 5.4, 5.65), 1.12, .88), ((0, 6.3, 5.5), .92, .72), ((0, 7.0, 5.45), .78, .58)], "light", 12, 2.8, dome=(0, .25), paint=lambda s, a: "shade" if 230 < a < 310 else None)
        k.blob("Head", (0, 7.22, 5.82), (.52, .32, .32), "nose", 2.6, 10, 6)
        k.box("Head", (-.15, 7.5, 5.95), (.22, .05, .08), "spark", 0, jitter=0)
        k.rope("Head", [(0, 7.32, 5.5), (0, 7.3, 5.2)], .055, "mouth", 4)
        k.rope("Head", [(0, 7.3, 5.22), (.42, 7.16, 5.03), (.82, 6.72, 5.16), (.98, 6.2, 5.34)], .07, "mouth", 4, True)
        k.sweep("Head", [((0, 5.4, 4.92), .82, .32), ((0, 6.7, 4.86), .6, .26)], "fur", 10, 2.6, dome=(0, .2))
        b.spike("Head", P(.5, 7.0, 5.12), P(.52, 7.02, 4.72), width=.2, tip_width=.03, sides=5, slot="spark", mirror=True)
        p, n = head.at((.6, 1, .16))
        k.eye("Head", p, (n.x * .7, n.y, .14), .45, .46, "iris", "glint", lid=(.42, .3), skin="fur", pupil=(.5, .6))
        for i in (1, -1):
            k.sweep("Head", [((.42 * i, 6.0, 6.82), .09, .08), ((.95 * i, 5.88, 7.02 + .05 * i), .16, .11), ((1.45 * i, 5.55, 6.98), .08, .06)], "deep", 6)
        for i, (z, l) in enumerate(((6.1, .7), (5.6, .85), (5.1, .75))):
            k.lock("Head", (1.6 - .12 * i, 4.9, z), (1.75 + l * .6 - .15 * i, 4.2, z - .5), .46, ("light", "fur", "shade"), (.7, 1, .1), True, .28)
        k.blob("Head", (1.35, 3.95, 7.4), (.58, .36, .56), "fur", 2.4, 10, 7, (0, 18, 0), True)
        k.blob("Head", (1.4, 4.2, 7.4), (.36, .2, .36), "ear", 2.3, 8, 5, (0, 18, 0), True)
        k.disc("Head", (0, 5.72, 7.15), (0, .55, 1), .3, .42, .1, "glow_ice", 4, 2, up=(0, 1, 0), sink=.2)

    # Glacier: snow saddle, stepped ice shelves, pinnacles, a frozen fall and three pines.
    k.blob("Body", (0, -.9, 6.35), (2.35, 3.0, .75), "snow", 2.5, 16, 6, paint=lambda d: "snow_shade" if d.z < .1 else None)
    ice, cold = ("ice", "ice_light", "ice_deep"), ("ice_deep", "ice", "ice_dark")
    for base, tip, w, tones, line in (((-.15, -.6, 6.2), (-.35, -1.1, 11.0), 1.02, ice, .64), ((.85, .3, 6.2), (1.35, .1, 9.6), .78, ice, .66), ((-1.15, .35, 6.2), (-1.75, .2, 9.1), .72, cold, .64),
                                      ((.75, -1.9, 6.2), (1.15, -2.6, 9.3), .8, cold, .64), ((-1.0, -1.9, 6.1), (-1.5, -2.6, 8.7), .74, ice, .62), ((0, 1.2, 6.2), (0, 1.55, 8.2), .56, cold, .62)):
        k.peak("Body", base, tip, w, tones, "snow", 6, line)
    for base, tip, w in (((1.55, -.7, 6.2), (2.5, -.8, 7.7), .36), ((-1.75, -.8, 6.2), (-2.6, -.95, 7.5), .34), ((0, -3.2, 5.9), (0, -4.3, 7.2), .42)):
        k.shard("Body", base, tip, w, ("glow_ice",), 5, .4, .8)
    for i, (f, z, l) in enumerate(((1.15, 6.2, 1.0), (.55, 6.2, 1.7), (-.15, 6.25, 1.25), (-.9, 6.25, 1.9), (-1.6, 6.2, 1.2), (-2.3, 6.1, 1.6), (-2.95, 5.9, .9))):
        for s in (1, -1):
            k.shard("Body", (2.12 * s, f + .1 * s, z), (2.62 * s, f + .1 * s, z - l * (1 if (i + (s > 0)) % 2 else .75)), .25, ("ice_light", "snow_shade", "ice"), 5, .2, .9)
    for x, f, z, h in ((1.7, 1.2, 6.65, 1.5), (-1.75, -1.5, 6.6, 1.7), (1.85, -1.6, 6.6, 1.25)):
        k.sweep("Body", [((x, f, z - .2), .12, .12), ((x, f, z + .3), .1, .1)], "trunk", 5, 2, up=(0, 1, 0))
        for j in range(3):
            z0 = z + .22 + j * h * .26
            k.sweep("Body", [((x, f, z0), .52 - .13 * j, .52 - .13 * j), ((x, f, z0 + h * .4), .05, .05)], "pine" if j < 2 else "snow", 6, 2, up=(0, 1, 0), paint=lambda s, a: "pine_light" if j < 2 and a < 130 else None)
