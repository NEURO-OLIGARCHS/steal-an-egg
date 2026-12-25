"""Atrium Warden, the griffin sentinel of the Marble Sanctum: crested gold helm, breastplate, spaulders and raised three-rank wings."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    marble="f4eadc", light="fffaf1", shade="c9bfdb", stone="ab9fc6", gold="f0aa28", gold_light="ffdf85", gold_deep="b9691a", bronze="8a4a1c", violet="6a4bc4", violet_dark="452f8e", violet_light="9a7ff0",
    ink="1c1633", beak="f6b63c", beak_dark="c7781f", talon="3a2e58", iris="1fd0c4", glint="b5fff0", spark="ffffff", mouth="4a2450", glow_aqua="7dfbe6", crest="d8417c", crest_dark="9c2a62", crest_light="ff7ba6")

PIVOTS = {"Leg_F_L": P(1.35, 1.6, 4.0), "Leg_F_R": P(-1.35, 1.6, 4.0), "Leg_B_L": P(1.3, -2.3, 3.9), "Leg_B_R": P(-1.3, -2.3, 3.9),
          "Wing_L": P(1.5, -.2, 5.9), "Wing_R": P(-1.5, -.2, 5.9)}
GOLD = ("gold_light", "gold", "gold_deep")


def build(b):
    k = Kit(b)

    # Lion rear, feathered chest.
    k.sweep("Body", [((0, -3.0, 4.2), 1.3, 1.3), ((0, -2.1, 4.3), 1.62, 1.55), ((0, -.7, 4.4), 1.4, 1.35), ((0, .7, 4.7), 1.75, 1.8), ((0, 1.9, 5.1), 1.65, 1.8), ((0, 2.5, 5.9), 1.3, 1.4)], "marble", 14, 2.5,
            paint=lambda s, a: "shade" if 230 < a < 310 else None, dome=(.6, .3))
    # Tail with a violet spearhead brush.
    k.sweep("Body", [((0, -3.5, 4.6), .32, .32), ((0, -4.5, 4.6), .27, .27), ((0, -5.2, 5.4), .25, .25), ((0, -5.3, 6.5), .22, .22)], "marble", 7, 2)
    k.ring("Body", (0, -5.3, 6.4), (0, 0, 1), .3, .11, "gold", 8, 4)
    for a in range(5):
        d = Vector((cos(2 * pi * a / 5), sin(2 * pi * a / 5), 0))
        k.lock("Body", Vector((0, -5.3, 6.4)) + d * .1, Vector((0, -5.3, 7.9)) + d * .42, .34, ("violet_light", "violet", "violet_dark"), d, thick=.24)

    # Lion hind legs.
    leg, x, f = "Leg_B_L", 1.3, -2.35
    k.blob(leg, (x, f + .1, 3.7), (.88, 1.35, 1.35), "marble", 2.5, 10, 6, (15, 0, 0), True)
    k.sweep(leg, [((x + .05, f + .4, 2.9), .6, .72), ((x + .08, f - .45, 1.9), .42, .5), ((x + .08, f - .2, .7), .44, .46)], "marble", 9, pair=True, up=(0, 1, 0))
    k.blob(leg, (x + .1, f + .2, .42), (.68, .9, .43), "light", 2.6, 10, 5, pair=True)
    k.toes(leg, (x + .1, f + .9, .34), .42, .36, "light", 3, "talon", .24)
    k.ring(leg, (x + .08, f - .28, 1.25), (0, .15, 1), .52, .14, "gold", 10, 4, True)
    # Eagle forelegs in greaves with dark talons.
    leg, x, f = "Leg_F_L", 1.3, 1.75
    k.blob(leg, (x, f - .05, 3.85), (.78, .95, 1.1), "light", 2.4, 9, 5, pair=True)
    for i in range(3):
        a = radians(-40 + 60 * i)
        d = Vector((sin(a) * .6, cos(a) * .7, 0))
        k.lock(leg, Vector((x, f, 3.3)) + d * .9, Vector((x, f, 2.2)) + d * 1.25, .34, ("light", "marble", "shade"), d, True, .2)
    k.sweep(leg, [((x, f, 2.8), .42, .46), ((x, f + .02, .55), .34, .38)], "beak", 8, pair=True, up=(0, 1, 0))
    k.sweep(leg, [((x, f + .1, 2.15), .52, .52), ((x, f + .1, 1.4), .47, .47), ((x, f + .08, .85), .52, .52)], "gold", 8, 2.6, pair=True, up=(0, 1, 0), paint=lambda s, a: "gold_light" if 40 < a < 140 else None)
    k.lock(leg, (x, f + .6, 1.9), (x, f + .72, 2.85), .32, GOLD, (0, 1, 0), True)
    for dx, df in ((0, 1.25), (.62, .95), (-.58, .95), (0, -.75)):
        k.sweep(leg, [((x, f + .05, .42), .26, .24), ((x + dx * .7, f + df * .66, .36), .24, .22), ((x + dx * .95, f + df * .9, .24), .18, .18)], "beak", 6, 2, pair=True)
        b.spike(leg, P(x + dx * .95, f + df * .9, .26), P(x + dx * 1.2, f + df * 1.28, .04), width=.27, tip_width=.03, sides=5, slot="talon", mirror=True)

    # Breastplate, pteruges and spaulders.
    chest = [(0, 3.35, 6.25), (.75, 3.15, 6.45), (1.4, 2.45, 6.15), (1.55, 2.25, 5.2), (1.15, 2.75, 4.25), (.5, 3.05, 3.75), (0, 3.15, 3.6)]
    k.slate("Body", chest, .5, "gold", "gold_light", "gold_deep", .14, (.45, 1, 0), True)
    k.slate("Body", [(0, 3.66, 5.95), (.6, 3.5, 6.1), (1.05, 3.05, 5.75), (1.0, 3.05, 5.1), (.45, 3.42, 4.65), (0, 3.55, 4.5)], .18, "gold_light", "gold", "gold", .1, (.4, 1, 0), True)
    k.jewel("Body", (0, 3.72, 5.4), (0, 1, 0), .46, "glow_aqua", "gold_deep", False, 8, tall=1.25)
    for i in range(5):
        q = (i - 2) * .56
        k.slate("Body", [(q - .25, 2.95 - abs(q) * .3, 4.15), (q + .25, 2.95 - abs(q) * .3, 4.15), (q + .24, 3.05 - abs(q) * .3, 3.25), (q, 3.08 - abs(q) * .3, 3.02), (q - .24, 3.05 - abs(q) * .3, 3.25)], .2,
                "violet" if i % 2 else "violet_dark", "gold", inset=.07, normal=(0, 1, 0))
    for i, (r, z) in enumerate(((1.02, 5.3), (.88, 5.72), (.7, 6.08))):
        k.cap("Body", (1.52 - .06 * i, 1.1, z - .5), r, (.85, .15, .7), 62, "gold" if i % 2 else "gold_light", True, 10, 2, .12)
    # Saddle cloth with gold hem.
    rows = []
    for i in range(9):
        a = radians(-82 + 20.5 * i)
        rows.append([(sin(a) * (1.78 + .06 * j), -.1 - 1.15 * j, 4.4 + cos(a) * (1.62 + .05 * j)) for j in range(3)])
    k.sheet("Body", rows, .16, lambda i, j, front: "gold" if i in (-1, 0, 7) else ("violet" if (i + j) % 2 else "violet_dark"))

    # Raised wings: gold arm bones, marble coverts, violet primaries with gold rims.
    arm = [Vector((1.35, -.2, 5.8)), Vector((2.5, -.75, 7.2)), Vector((3.7, -1.15, 8.5)), Vector((4.7, -1.45, 9.1))]
    def along(t):
        t *= 3
        i = min(2, int(t))
        return arm[i].lerp(arm[i + 1], t - i)
    k.sweep("Wing_L", [(arm[0], .5, .5), (arm[1], .42, .42), (arm[2], .32, .32), (arm[3], .16, .16)], "gold", 8, 2.2, pair=True, up=(0, 1, 0), paint=lambda s, a: "gold_light" if 20 < a < 160 else None, dome=(.2, .2))
    for i in range(7):
        t = .12 + .88 * i / 6
        p = along(t) - Vector((0, .12, 0))
        a = radians(-66 + 92 * t)
        l = 2.6 + 1.5 * t
        k.plume("Wing_L", p, p + Vector((cos(a) * l, -.55 - .4 * t, sin(a) * l)), .46, ("violet_light", "violet", "violet_dark"), "gold", (0, 1, .1), True)
    for i in range(6):
        t = .08 + .86 * i / 5
        p = along(t) + Vector((0, .1, 0))
        a = radians(-70 + 88 * t)
        l = 1.75 + .7 * t
        k.lock("Wing_L", p, p + Vector((cos(a) * l, -.25, sin(a) * l)), .44, ("light", "marble", "shade"), (0, 1, .1), True, .2)
    for i in range(4):
        t = .1 + .8 * i / 3
        p = along(t) + Vector((0, .26, 0))
        a = radians(-72 + 84 * t)
        k.lock("Wing_L", p, p + Vector((cos(a), -.08, sin(a))) * 1.05, .34, GOLD, (0, 1, .1), True, .16)
    k.jewel("Wing_L", arm[2] + Vector((0, .3, 0)), (0, 1, .1), .32, "glow_aqua", "gold_light", True, 6)

    # Neck hackles.
    for row, (z, r, f) in enumerate(((6.35, 1.35, 1.95), (6.95, 1.2, 2.05))):
        for i in range(9):
            a = 2 * pi * (i + .5 * row) / 9
            d = Vector((sin(a), cos(a), 0))
            k.lock("Body", Vector((0, f, z + .5)) + d * r * .85, Vector((0, f, z - .75)) + d * r * 1.32, .46, ("light", "marble", "shade") if (i + row) % 2 else ("marble", "shade", "stone"), d + Vector((0, 0, .2)), thick=.24)

    # Eagle head in an open crested helm.
    with k.pose((0, 2.2, 7.2), 1.12, (-4, 0, 0)):
        head = k.blob("Head", (0, 2.6, 8.1), (1.5, 1.5, 1.4), "light", 2.5, 12, 7)
        k.blob("Head", (0, 2.35, 8.45), (1.68, 1.62, 1.3), "gold", 2.5, 14, 8, paint=lambda d: "gold_light" if abs(d.x) < .3 and d.z > .2 else ("gold_deep" if d.z < -.2 else None))
        k.sweep("Head", [((0, 3.75, 7.95), .66, .62), ((0, 4.6, 7.9), .5, .52), ((0, 5.15, 7.5), .32, .38), ((0, 5.3, 6.95), .07, .1)], "beak", 10, 2.3, paint=lambda s, a: "gold_light" if 60 < a < 120 else None)
        k.sweep("Head", [((0, 3.75, 7.42), .48, .24), ((0, 4.6, 7.3), .3, .16)], "beak_dark", 8, 2.3, dome=(0, .15))
        k.rope("Head", [(.62, 3.75, 7.62), (.46, 4.5, 7.56), (.3, 4.98, 7.32)], .05, "mouth", 4, True)
        k.disc("Head", (.3, 4.42, 8.2), (.7, .3, .7), .1, .15, .03, "ink", 6, up=(0, 1, 0), pair=True)
        p, n = head.at((.66, 1, .02))
        k.eye("Head", p, (n.x * .85, n.y, .05), .5, .47, "iris", "glint", lid=(.18, .42), skin="gold", pupil=(.42, .62), turn=10, slit=True)
        # Cheek guards and nose guard.
        k.slate("Head", [(1.42, 3.35, 8.2), (1.68, 2.3, 8.3), (1.72, 2.2, 7.1), (1.45, 2.85, 6.55), (1.22, 3.45, 6.75), (1.2, 3.62, 7.3)], .24, "gold", "gold_light", "gold_deep", .1, (1, .5, 0), True)
        k.slate("Head", [(-.2, 4.08, 9.1), (.2, 4.08, 9.1), (.22, 4.32, 8.45), (0, 4.42, 8.2), (-.22, 4.32, 8.45)], .2, "gold_light", "gold", inset=.05, normal=(0, 1, .3))
        k.jewel("Head", (0, 3.96, 9.3), (0, 1, .5), .27, "glow_aqua", "gold_deep", False, 6)
        # Ear plumes escape at the sides.
        for z1, w in ((9.6, .3), (8.9, .26)):
            k.lock("Head", (1.5, 1.9, 8.5), (2.45, .85, z1), w, ("light", "marble", "shade"), (.6, 1, 0), True, .18)
        # Brush crest from brow to nape on a gold rail.
        arc = [(3.75, 9.55), (3.15, 9.95), (2.4, 10.05), (1.65, 9.85), (1.05, 9.35), (.7, 8.65)]
        k.sweep("Head", [((0, f, z), .2, .16) for f, z in arc], "gold_deep", 6, 3)
        centre = Vector((0, 2.35, 8.5))
        for i in range(11):
            t = i / 10 * (len(arc) - 1)
            j = min(len(arc) - 2, int(t))
            p = Vector((0, *arc[j])).lerp(Vector((0, *arc[j + 1])), t - j)
            d = (p - centre).normalized()
            k.sweep("Head", [(p, .2, .2), (p + d * (1.18 + .14 * (i % 2)), .27, .25)], ("crest", "crest_light", "crest_dark")[i % 3], 6, 4, up=(1, 0, 0))
