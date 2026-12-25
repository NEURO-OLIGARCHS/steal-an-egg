"""Atrium Sphinx, a seated riddle keeper of the Marble Sanctum with a striped headdress, kohl eyes and lyre-shaped wings."""
from math import acos, sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    stone="fbe0b6", light="fff3da", shade="d9b896", deep="b0917f", gold="f2b233", gold_light="ffdf85", gold_deep="c67a1c", violet="7d63d8", violet_dark="553fae",
    lilac="b9a5f5", ivory="fffaf0", ivory_shade="d9d2ea", ink="201838", nose="b0667a", mouth="5b3550", iris="12a79b", glint="8bf7dc", spark="ffffff",
    glow_aqua="78f7e2", claw="f7cf72")

PIVOTS = {"Leg_F_L": P(1.05, 1.0, 4.1), "Leg_F_R": P(-1.05, 1.0, 4.1)}
GOLD = ("gold_light", "gold", "gold_deep")


def build(b):
    k = Kit(b)

    # Seated lion body: folded haunches, upright chest.
    k.sweep("Body", [((0, -2.9, 1.5), 1.6, 1.35), ((0, -1.9, 2.4), 1.95, 1.8), ((0, -.75, 3.7), 1.75, 1.65), ((0, .25, 4.9), 1.55, 1.45), ((0, .75, 5.9), 1.1, 1.1)], "stone", 12, 2.5,
            paint=lambda s, a: "light" if 220 < a < 320 else None, dome=(.7, 0))
    k.blob("Body", (1.65, -1.7, 1.85), (1.1, 1.85, 1.75), "stone", 2.5, 12, 8, (20, 0, 0), True, lambda d: "light" if d.z > .6 else None)
    k.blob("Body", (1.95, .15, .5), (.8, 1.35, .52), "light", 2.7, 10, 5, pair=True)
    k.toes("Body", (1.95, 1.2, .4), .48, .42, "light", 3, "claw", .24)
    # Straight forelegs with gold cuffs.
    leg, x, f = "Leg_F_L", 1.0, 1.15
    k.sweep(leg, [((x, f - .25, 4.2), .8, .95), ((x, f, 2.6), .62, .7), ((x, f + .05, .7), .6, .66)], "stone", 10, 2.4, pair=True, up=(0, 1, 0), dome=(.35, 0))
    k.blob(leg, (x, f + .35, .48), (.76, 1.0, .5), "light", 2.7, 10, 5, pair=True)
    k.toes(leg, (x, f + 1.1, .4), .47, .42, "light", 3, "claw", .26)
    k.sweep(leg, [((x, f + .04, 1.95), .74, .8), ((x, f + .05, 1.15), .72, .78)], "gold", 10, 2.4, pair=True, up=(0, 1, 0))
    k.ring(leg, (x, f + .04, 1.95), (0, 0, 1), .74, .12, "gold_light", 10, 4, True)
    k.disc(leg, (x, f + .8, 1.55), (0, 1, 0), .3, .3, .14, "glow_aqua", 4, 2, pair=True, rim="gold_light", turn=0)

    # Tail wraps the right haunch.
    k.sweep("Body", [((0, -3.4, .8), .3, .3), ((-1.6, -3.9, .45), .28, .28), ((-3.1, -2.9, .4), .26, .26), ((-3.5, -1.2, .42), .24, .24), ((-3.35, -.2, .6), .2, .2)], "stone", 8, 2)
    for s in (-1, 0, 1):
        k.lock("Body", (-3.36, -.4, .6), (-3.15 + .32 * s, .95, .75 + .3 * (s == 0)), .3, GOLD, (0, 0, 1), thick=.24)

    # Broad collar: three arcs of tiles.
    for row, (r, z, slot, rim) in enumerate(((2.02, 4.72, "violet", "gold"), (1.72, 5.12, "gold", "gold_light"),)):
        for i in range(7):
            a = radians(-66 + 22 * i)
            d = Vector((sin(a), cos(a), 0))
            c = Vector((0, .05 + .15 * row, z)) + d * r
            s = Vector((d.y, -d.x, 0))
            w = r * .19
            k.slate("Body", [c - s * w + Vector((0, 0, .3)), c + s * w + Vector((0, 0, .3)), c + s * w * 1.1 + d * .2 - Vector((0, 0, .28)), c + d * .27 - Vector((0, 0, .46)), c - s * w * 1.1 + d * .2 - Vector((0, 0, .28))],
                    .22, slot, rim, inset=.07, normal=d)
    k.jewel("Body", (0, 2.32, 4.5), (0, 1, .1), .42, "glow_aqua", "gold", False, 8)

    # Lyre wings: three feather ranks that sweep back and curl up.
    arm = [Vector((1.35, -.6, 4.5)), Vector((2.0, -1.45, 5.6)), Vector((2.2, -2.2, 6.8)), Vector((2.05, -2.6, 8.0))]
    k.sweep("Body", [(arm[0], .5, .6), (arm[1], .42, .5), (arm[2], .32, .38), (arm[3], .14, .18)], "gold", 8, 2.2, pair=True, up=(0, 1, 0), paint=lambda s, a: "gold_light" if a < 180 else None)
    def along(t):
        t *= 3
        i = min(2, int(t))
        return arm[i].lerp(arm[i + 1], t - i)
    for i in range(6):
        t = .1 + .9 * i / 5
        p = along(t)
        l = 2.5 + 1.0 * sin(pi * t * .8)
        d = Vector((.06, -.95 + .25 * t, -.25 + 1.0 * t)).normalized()
        k.plume("Body", p, p + d * l, .42, ("violet", "violet_dark", "violet_dark"), "gold", (1, .1, 0), True)
    for i in range(5):
        t = .08 + .84 * i / 4
        p = along(t) + Vector((.16, 0, 0))
        d = Vector((.05, -.95 + .25 * t, -.25 + 1.0 * t)).normalized()
        k.lock("Body", p, p + d * (1.55 + .4 * sin(pi * t)), .4, ("ivory", "ivory_shade", "ivory_shade"), (1, .1, 0), True, .2)
    k.jewel("Body", along(.36) + Vector((.42, .1, .05)), (1, .4, 0), .28, "glow_aqua", "gold_light", True, 6)

    # Head and headdress.
    with k.pose((0, .9, 6.0), 1.12, (0, 0, 0)):
        k.blob("Head", (0, .55, 7.35), (2.05, 1.6, 1.72), "violet", 2.5, 16, 11, paint=lambda d: "gold" if int(acos(max(-1, min(1, -d.z))) / pi * 11) % 2 else None)
        head = k.blob("Head", (0, 1.25, 7.0), (1.55, 1.42, 1.4), "stone", 2.6, 14, 8, paint=lambda d: "light" if d.z < -.2 and d.y > .3 else None)
        # Side lappets in stacked stripes.
        for i in range(6):
            z = 7.35 - .42 * i
            w = .52 + .06 * i
            k.box("Head", (1.92 + .07 * i, .95 + .09 * i, z), (w * 1.3, .55, .44), "gold" if i % 2 else "violet", .07, (0, -6, -10), True, .015)
        k.box("Head", (2.36, 1.5, 4.88), (1.02, .6, .26), "gold_light", .06, (0, -6, -10), True)
        # Bound tail of cloth at the back.
        for i in range(4):
            k.box("Head", (0, -1.0 - .1 * i, 6.6 - .5 * i), (1.5 - .2 * i, .62 - .05 * i, .5), "gold" if i % 2 else "violet_dark", .08, (8, 0, 0))
        # Brow band with a winged gem.
        band = [head.at((sin(radians(a)), cos(radians(a)), .62), .12)[0] for a in range(-80, 81, 20)]
        k.sweep("Head", [(q, .16, .13) for q in band], "gold_light", 6, 3)
        k.jewel("Head", head.at((0, 1, .72), .16)[0], (0, 1, .25), .34, "glow_aqua", "gold", False, 8, tall=1.25)
        # Cat ears pushed through the cloth.
        k.slate("Head", [(.85, .75, 8.75), (1.3, .6, 10.0), (1.95, .5, 8.3)], .4, "stone", "gold", "stone", .14, (0, 1, .1), True)
        k.slate("Head", [(1.1, 1.0, 8.75), (1.34, .9, 9.5), (1.68, .8, 8.5)], .12, "nose", "nose", inset=.05, normal=(0, 1, .1), pair=True)
        # Serene kohl-lined face.
        p, n = head.at((.56, 1, .06))
        k.eye("Head", p, (n.x * .75, n.y, .05), .5, .46, "iris", "glint", lid=(.2, -.1), skin="lilac", pupil=(.36, .72), turn=8, slit=True)
        k.sweep("Head", [((1.16, 2.38, 7.1), .12, .1), ((1.5, 2.1, 7.2), .09, .08), ((1.72, 1.75, 7.42), .03, .03)], "ink", 5, 2, pair=True)
        for i in (1, -1):
            k.sweep("Head", [((.36 * i, 2.68, 7.72), .08, .07), ((.8 * i, 2.6, 7.92 + .08 * i), .12, .08), ((1.25 * i, 2.3, 7.82 + .08 * i), .05, .04)], "gold_deep", 6)
        k.blob("Head", (.33, 2.6, 6.42), (.45, .4, .33), "light", 2.3, 10, 6, pair=True)
        k.sweep("Head", [((0, 2.55, 7.35), .24, .18), ((0, 2.85, 6.82), .27, .2)], "stone", 8, 2.6, up=(0, 1, 0))
        k.blob("Head", (0, 2.95, 6.72), (.25, .18, .16), "nose", 2.6, 8, 5)
        k.rope("Head", [(.7, 2.8, 6.42), (.36, 2.98, 6.24), (0, 2.96, 6.46)], .05, "mouth", 4, True)
        k.sweep("Head", [((0, 2.4, 6.1), .3, .26), ((0, 2.58, 5.7), .25, .22, "gold_light"), ((0, 2.7, 5.35), .24, .21, "violet"), ((0, 2.85, 4.95), .32, .25, "gold_light")], "gold", 8, 2.6, up=(0, 1, 0))
