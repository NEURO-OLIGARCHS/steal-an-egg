"""Neonroo, a Neon Circuit prize fighter: a magenta kangaroo with oversized neon gloves, light strips and a power cell in its pouch."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    fur="d93cbb", fur_light="f274d6", fur_dark="8c2aa6", belly="ffd3f2", belly_shade="e7a3dd", night="1d1a52", night_light="3a3690", ink="120f33", nose="2a1450", mouth="4a1660",
    glove="ffc928", glove_light="ffe67a", glove_dark="e08a12", iris="1fc6ee", glint="c5fbff", spark="ffffff", white="ffffff", ear="ff8bd6", blush="ff7fb8", steel="8f97e6",
    glow_cyan="42ecff", glow_pink="ff62d8", glow_sun="fff07a")

PIVOTS = {"Leg_F_L": P(1.35, -.5, 3.0), "Leg_F_R": P(-1.35, -.5, 3.0)}


def build(b):
    k = Kit(b)

    # Pear-shaped body leaning into the fight.
    def coat(s, a):
        if 215 < a < 325:
            return "belly"
        return "fur_dark" if 65 < a < 115 else None
    k.sweep("Body", [((0, -1.25, 2.55), 1.35, 1.4), ((0, -.75, 3.4), 1.72, 1.65), ((0, -.1, 4.6), 1.5, 1.4), ((0, .45, 5.7), 1.28, 1.15), ((0, .85, 6.7), .95, .95)], "fur", 14, 2.4, paint=coat, dome=(.6, 0))
    # Pouch and power cell.
    k.sweep("Body", [((0, 1.05, 2.75), 1.05, .5), ((0, 1.2, 3.55), 1.2, .55), ((0, 1.28, 3.95), 1.16, .5)], "belly_shade", 12, 2.6, up=(0, 1, 0), dome=(.25, 0))
    k.sweep("Body", [((0, 1.28, 3.92), 1.24, .58), ((0, 1.3, 4.12), 1.24, .58)], "fur_light", 12, 2.6, up=(0, 1, 0))
    k.sweep("Body", [((.12, 1.35, 3.9), .48, .4), ((.2, 1.42, 4.55), .48, .4, "night"), ((.21, 1.43, 4.7), .5, .42, "steel"), ((.25, 1.46, 5.02), .42, .34, "glow_sun")], "night", 8, 2.4, up=(0, 1, 0))

    # Spring legs in light-soled trainers.
    leg = "Leg_F_L"
    k.blob(leg, (1.4, -.55, 2.75), (.92, 1.5, 1.4), "fur", 2.4, 10, 7, (-24, 0, 0), True, lambda d: "fur_light" if d.y > .6 else None)
    k.sweep(leg, [((1.5, .35, 1.95), .52, .55), ((1.52, -.75, 1.15), .4, .42), ((1.52, -.55, .62), .4, .42)], "fur_dark", 9, 2.2, pair=True, dome=(.2, 0))
    k.sweep(leg, [((1.5, -1.15, .56), .5, .42), ((1.52, .1, .6), .56, .46), ((1.54, 1.35, .5), .64, .38), ((1.55, 2.0, .42), .58, .28)], "night", 10, 2.6, pair=True, dome=(.2, .25), paint=lambda s, a: "night_light" if 40 < a < 140 else None)
    k.slate(leg, [(1.0, -1.4, .1), (1.98, -1.4, .1), (2.2, 1.0, .1), (2.12, 2.2, .1), (1.55, 2.5, .1), (.95, 2.2, .1), (.88, 1.0, .1)], .2, "glow_cyan", inset=.05, normal=(0, 0, 1), pair=True)
    for f, z in ((.35, 1.04), (.85, .96), (1.35, .87)):
        k.box(leg, (1.53, f, z), (.72, .16, .12), "glove", .03, (-9, 0, 0), True)
    k.ring(leg, (1.52, -.62, .98), (0, -.2, 1), .5, .13, "glow_pink", 9, 4, True)
    # Hip light strip.
    k.sweep(leg, [((2.32, -1.35, 2.35), .07, .13), ((2.36, -.7, 3.25), .07, .15), ((2.3, .1, 3.15), .07, .13), ((2.2, .5, 2.55), .06, .1)], "glow_cyan", 5, 2, pair=True, up=(1, 0, 0))

    # Spine light and shoulder chevrons on the back.
    k.rope("Body", [(0, -2.5, 3.6), (0, -2.02, 4.5), (0, -1.12, 5.6), (0, -.42, 6.3)], .11, "glow_cyan", 4)
    for z, f, w in ((3.55, -2.35, .95), (4.45, -1.85, .85), (5.35, -1.15, .7)):
        for s in (1, -1):
            k.rope("Body", [(.12 * s, f - .1, z + .02), (w * s, f + .32, z + .5)], .09, "glow_pink", 4, ends=.6)

    # Counterweight tail with rings.
    path = [((0, -1.9, 2.35), .95, .9), ((0, -3.0, 1.45), .78, .74), ((0, -4.2, .85), .62, .58), ((0, -5.4, .72), .5, .48), ((0, -6.4, 1.15), .4, .38), ((0, -6.9, 1.85), .28, .28)]
    k.sweep("Body", path, "fur", 11, 2.3, dome=(.3, .3), paint=lambda s, a: "fur_dark" if 50 < a < 130 else ("belly_shade" if 235 < a < 305 else None))
    for i, (j, r) in enumerate(((1, .82), (2, .67), (3, .55), (4, .45))):
        ax = Vector(path[j + 1][0]) - Vector(path[j - 1][0])
        k.ring("Body", path[j][0], ax, r, .1, ("glow_pink", "glow_cyan")[i % 2], 12, 4)

    # Guard up: one glove forward, one by the chin.
    for s, shoulder, elbow, wrist, glove, turn in ((1, (1.2, .8, 5.55), (2.25, .75, 4.35), (2.05, 1.95, 4.75), (1.95, 2.85, 5.15), -8), (-1, (-1.2, .8, 5.55), (-2.15, 1.35, 4.55), (-1.6, 2.7, 5.2), (-1.35, 3.7, 5.65), 10)):
        k.sweep("Body", [(shoulder, .5, .5), (elbow, .4, .4), (wrist, .36, .36, "fur_light")], "fur", 9, 2.2, dome=(.3, 0))
        g, w = Vector(glove), Vector(wrist)
        d = (g - w).normalized()
        k.sweep("Body", [(w - d * .08, .52, .52), (w + d * .32, .6, .6)], "night", 10, 2.4)
        k.ring("Body", w + d * .12, d, .6, .11, "glow_pink", 12, 4)
        k.blob("Body", g + d * .12, (1.16, 1.2, 1.1), "glove", 2.6, 12, 8, (12, 0, turn), paint=lambda q: "glove_light" if q.z > .5 else ("glove_dark" if q.z < -.55 else None))
        k.blob("Body", g + Vector((-.95 * s, .06, .3)), (.4, .7, .42), "glove_dark", 2.4, 9, 6, (14, 0, turn))
        k.slate("Body", [g + d * .12 + Vector((x * .62, 1.25 - .05 * z * z, z * .62)) for x, z in ((.25, 1.0), (-.6, -.1), (-.08, -.1), (-.3, -1.05), (.62, .2), (.08, .2))], .2, "night", inset=.03, normal=(0, 1, 0))

    # Head.
    def mask(d):
        if d.z < -.3:
            return "belly"
        return "fur_light" if d.z > .5 else None
    with k.pose((0, .9, 6.8), 1.16, (-4, -5, 0)):
        head = k.blob("Head", (0, 1.25, 7.5), (1.45, 1.45, 1.25), "fur", 2.4, 14, 8, paint=mask)
        k.sweep("Head", [((0, 2.2, 7.2), 1.02, .82), ((0, 3.1, 6.95), .74, .6), ((0, 3.6, 6.88), .6, .48)], "belly", 12, 2.5, dome=(0, .2), paint=lambda s, a: "fur" if 45 < a < 135 and s < 1 else None)
        k.blob("Head", (0, 3.78, 7.15), (.4, .28, .27), "nose", 2.6, 10, 6)
        k.box("Head", (-.11, 4.02, 7.26), (.17, .05, .07), "spark", 0, jitter=0)
        k.rope("Head", [(-.42, 3.62, 6.72), (0, 3.8, 6.6), (.4, 3.62, 6.68), (.72, 3.2, 6.92)], .06, "mouth", 4)
        p, n = head.at((.68, 1, .16))
        k.eye("Head", p, (n.x * .85, n.y, .1), .48, .56, "iris", "glint", white="white", lid=(.38, .3), skin="fur_dark", pupil=(.5, .6), turn=4)
        k.disc("Head", *head.at((1, .8, -.32)), .26, .16, .06, "blush", 8, pair=True)
        # Sweatband with loose ends, one plaster across the snout.
        k.sweep("Head", [((0, 1.12, 8.12), 1.42, 1.42), ((0, 1.06, 8.52), 1.3, 1.3)], "night", 16, 2.4, up=(0, 1, 0))
        k.ring("Head", (0, 1.09, 8.32), (0, -.12, 1), 1.41, .08, "glow_cyan", 16, 4)
        for x1, z1 in ((.75, 7.5), (.1, 7.2)):
            k.lock("Head", (.3, -.25, 8.3), (x1, -1.6, z1), .24, ("night_light", "night", "night"), (0, -.4, 1), thick=.1)
        k.box("Head", (.1, 3.0, 7.56), (.72, .3, .1), "glove_light", .03, (-14, 0, 14))
        # Long ears with neon piping.
        for s, lean in ((1, .55), (-1, 1.25)):
            ear = [(.45, .95, 8.4), (.32 + lean * .2, .6, 9.6), (.5 + lean * .6, .4, 10.75), (.78 + lean, .35, 11.35), (1.05 + lean * .85, .45, 10.6), (1.22 + lean * .4, .65, 9.4), (1.15, .95, 8.35)]
            k.slate("Head", [(x * s, f, z) for x, f, z in ear], .4, "fur", "fur_dark", "fur_dark", .12, (0, 1, .1), both=True)
            m = sum((Vector((x * s, f, z)) for x, f, z in ear), Vector()) / 7
            k.slate("Head", [m + (Vector((x * s, f, z)) - m) * .66 + Vector((0, .2, 0)) for x, f, z in ear], .12, "ear", "glow_pink", inset=.07, normal=(0, 1, .1))
