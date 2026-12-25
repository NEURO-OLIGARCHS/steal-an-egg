"""Laurelphant, an elephant calf of the Marble Sanctum: carved ivory marble, kintsugi seams, a gold laurel and a sprig in its trunk."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    marble="f3ece1", light="fffaf2", shade="cdc3dd", deep="a596c8", vein="b7abd6", gold="f4b534", gold_light="ffe08c", gold_deep="c97f1e",
    ear="b79cf0", ear_light="d6c4ff", ink="211a3a", mouth="5a3a5e", blush="f5a3b8", iris="18a5a0", glint="8ff5df", spark="ffffff",
    glow_aqua="7ff5e2", leaf="58b98f", leaf_dark="2f8f74")

PIVOTS = {"Leg_F_L": P(1.35, .9, 2.7), "Leg_F_R": P(-1.35, .9, 2.7), "Leg_B_L": P(1.4, -2.2, 2.7), "Leg_B_R": P(-1.4, -2.2, 2.7)}
GOLD = ("gold_light", "gold", "gold_deep")


def build(b):
    k = Kit(b)
    body = k.blob("Body", (0, -.85, 3.65), (2.35, 2.75, 2.15), "marble", 2.45, 16, 9, paint=lambda d: "shade" if d.z < -.5 else ("light" if d.z > .7 else None))
    for ds, slot, w in (([(1, .1, .45), (1, -.35, .25), (1, -.2, -.25)], "gold", .075), ([(1, -.35, .25), (.9, -.9, .35), (.75, -1, .8)], "gold", .06),
                        ([(-1, .2, .9), (-1, -.2, .5), (-1, -.05, .1), (-1, -.5, -.2)], "gold", .075), ([(-1, -.2, .5), (-.8, -.9, .6)], "gold", .06),
                        ([(.2, -1, .9), (-.15, -1, .5), (.25, -1, .1), (0, -1, -.4)], "gold", .075), ([(-.15, -1, .5), (-.6, -1, .2)], "vein", .06),
                        ([(1, .1, .45), (1, .5, .55), (.9, .7, .2)], "vein", .06)):
        k.rope("Body", body.path(ds, .02), w, slot, 3)

    # Stubby stone legs with gold anklets and toenails.
    for leg, x, f in (("Leg_F_L", 1.38, .95), ("Leg_B_L", 1.42, -2.25)):
        k.sweep(leg, [((x, f, 2.9), 1.0, 1.1), ((x, f, 1.7), .92, .96), ((x, f + .03, .8), .95, .98), ((x, f + .05, 0), 1.12, 1.16, "shade")], "marble", 11, 2.3, pair=True, up=(0, 1, 0), dome=(.7, 0))
        k.ring(leg, (x, f + .02, 1.12), (0, 0, 1), .98, .17, "gold", 10, 4, True)
        k.jewel(leg, (x + .3, f + 1.08, 1.12), (.25, 1, 0), .22, "glow_aqua", "gold_light", True, 4)
        for i in (-1, 0, 1):
            k.disc(leg, (x + .56 * i, f + 1.13 - .2 * abs(i), .28), (.55 * i, 1, .15), .25, .23, .12, "gold_light", 6, 2.2, pair=True)

    # Tail with a gold tassel.
    k.sweep("Body", [((0, -3.45, 4.1), .2, .2), ((.1, -4.15, 3.7), .15, .15), ((.25, -4.4, 2.8), .12, .12)], "marble", 6)
    for a in range(3):
        k.lock("Body", (.25, -4.4, 2.95), (.25 + .3 * (a - 1), -4.55, 2.0), .24, GOLD, (0, -1, 0))

    # Head: heavy dome, bright cheeks.
    with k.pose((0, .8, 4.6), 1.0, (3, 5, 0)):
        head = k.blob("Head", (0, 1.95, 5.95), (2.2, 1.95, 2.05), "marble", 2.4, 16, 10, paint=lambda d: "light" if d.z > .55 else ("shade" if d.z < -.72 else None))
        # Trunk curls up in a greeting and carries a laurel sprig.
        path = [((0, 3.35, 5.45), .98, .95), ((0, 4.05, 4.45), .84, .82), ((0, 4.7, 3.65), .72, .7), ((0, 5.55, 3.35), .62, .6), ((0, 6.3, 3.75), .54, .52), ((0, 6.55, 4.45), .48, .46), ((0, 6.35, 5.0), .43, .41)]
        k.sweep("Head", path, "marble", 12, 2.2, dome=(.3, .05), paint=lambda s, a: "shade" if 230 < a < 310 and s % 2 == 0 else ("light" if s % 2 else None))
        for i, r in ((1, .84), (3, .62)):
            c = Vector(path[i][0])
            ax = Vector(path[i + 1][0]) - Vector(path[i - 1][0])
            k.ring("Head", c, ax, r, .1, "gold", 10, 4)
        k.disc("Head", (0, 6.27, 5.12), (0, -.35, 1), .26, .22, .05, "blush", 8, up=(0, 1, 0))
        k.rope("Head", [(0, 6.35, 4.9), (.08, 6.2, 5.6), (0, 6.0, 6.25)], .08, "leaf_dark", 4)
        for i, (z, f, l) in enumerate(((5.35, 6.27, .85), (5.72, 6.2, .75), (6.05, 6.1, .58))):
            for s in (1, -1):
                k.lock("Head", (.06, f, z), (.06 + s * l, f - .1, z + .38), .2, ("leaf", "leaf_dark", "leaf_dark") if (i + (s > 0)) % 2 else GOLD, (0, 1, .2), thick=.12)
        k.lock("Head", (0, 6.05, 6.15), (0, 5.95, 6.75), .19, ("leaf", "leaf_dark", "leaf_dark"), (0, 1, .2), thick=.12)
        for ds, slot, w in (([(.75, 1, .75), (.95, .6, .55), (1, .75, .2)], "gold", .07), ([(.95, .6, .55), (1, .15, .7)], "vein", .055),
                            ([(-.35, 1, .85), (-.75, 1, .7), (-.7, 1, .42)], "gold", .07), ([(.5, -1, .4), (.1, -1, .1), (.35, -1, -.25)], "gold", .07), ([(.1, -1, .1), (-.4, -1, .15)], "vein", .055)):
            k.rope("Head", head.path(ds, .02), w, slot, 3)
        # Tusks and smile.
        k.sweep("Head", [((1.0, 3.35, 4.95), .27, .27, "gold"), ((1.18, 3.85, 4.6), .25, .25, "gold"), ((1.28, 4.35, 4.6), .19, .19), ((1.3, 4.75, 4.85), .06, .06)], "light", 7, 2, pair=True)
        k.rope("Head", [(.55, 3.62, 4.62), (.95, 3.4, 4.42), (1.5, 2.95, 4.75), (1.62, 2.85, 5.0)], .06, "mouth", 4, True)
        p, n = head.at((.66, 1, .12))
        k.eye("Head", p, (n.x * .8, n.y, .08), .54, .66, "iris", "glint", pupil=(.52, .6), turn=-5)
        k.disc("Head", *head.at((1, .86, -.35)), .36, .22, .08, "blush", 8, pair=True)
        for s in (1, -1):
            k.sweep("Head", [((.62 * s, 3.62, 7.3 + .02 * s), .1, .08), ((1.05 * s, 3.4, 7.5 + .05 * s), .17, .1), ((1.5 * s, 3.05, 7.38 + .05 * s), .08, .05)], "gold_deep", 6)

        # Fan ears with a scalloped gold hem and lilac lining.
        ear = [(1.75, 1.9, 7.2), (2.7, 1.6, 7.95), (3.75, 1.2, 7.85), (4.5, .95, 6.95), (4.6, .95, 5.8), (4.1, 1.1, 4.75), (3.3, 1.35, 4.15), (2.5, 1.65, 4.35), (1.85, 1.95, 5.2)]
        k.slate("Head", ear, .42, "marble", "gold", "marble", .16, (.3, 1, 0), True)
        c = sum((Vector(q) for q in ear), Vector()) / len(ear)
        k.slate("Head", [c + (Vector(q) - c) * .76 + Vector((.06, .24, 0)) for q in ear], .12, "ear", "ear_light", inset=.1, normal=(.3, 1, 0), pair=True)
        for tip in ((3.95, 1.45, 6.95), (4.05, 1.4, 5.9), (3.5, 1.55, 4.95)):
            k.rope("Head", [(2.15, 2.18, 6.1), mix3((2.15, 2.18, 6.1), tip, .55), tip], .07, "ear_light", 4, True)
        k.jewel("Head", (3.3, 1.55, 4.3), (.3, 1, 0), .2, "glow_aqua", "gold", True, 6)

        # Laurel crown: two gold branches that meet at an aqua cabochon.
        ring = Vector((0, 1.75, 7.35))
        for i in range(7):
            a = radians(76 - i * 28)
            d = Vector((cos(a), sin(a), 0))
            t = Vector((sin(a), -cos(a), 0))
            q = ring + Vector((d.x * 1.78, d.y * 1.62, .28 - .06 * i))
            for up, tones in ((.62, GOLD), (-.12, ("gold", "gold_deep", "gold_deep"))):
                k.lock("Head", q, q + t * .95 + d * .3 + Vector((0, 0, up)), .28, tones, d + Vector((0, 0, .2)), True, .14)
            if i % 2:
                k.blob("Head", q + d * .2 + Vector((0, 0, .2)), (.14, .14, .14), "ear", 2, 6, 4, pair=True)
        k.jewel("Head", head.at((0, 1, .95), .02)[0], (0, 1, .8), .34, "glow_aqua", "gold", False, 8)


def mix3(a, b, t):
    return Vector(a).lerp(Vector(b), t) + Vector((0, .04, 0))
