"""Snowermine, a Frostpine Hollow ermine: noodle-long arched body, ink-dipped tail brush, knitted scarf and snow boots."""
from math import sin, cos, pi, radians

from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    fur="eef5fc", light="ffffff", shade="bfd4ec", deep="93b1d6", cream="fff0cc", ink="1b2140", tip="262c50", tip_light="3f487a",
    ear="f3a9b8", blush="f7b3c2", nose="2b2747", iris="3f7fe0", glint="8fe6ff", spark="ffffff", mouth="3a2748",
    boot="149a9c", boot_light="35c4bb", boot_dark="0c6b78", sole="1d2f55", gold="f2b941",
    knit="7a5be0", knit_dark="5a3fbd", knit_mint="7ff0c8", glow_ice="9fefff")

PIVOTS = {"Leg_F_L": P(.95, 1.45, 2.3), "Leg_F_R": P(-.95, 1.45, 2.3), "Leg_B_L": P(1.05, -3.6, 2.4), "Leg_B_R": P(-1.05, -3.6, 2.4)}


def build(b):
    k = Kit(b)

    # One continuous arched noodle from the rump over the hump to the raised neck.
    def coat(seg, a):
        if 225 < a < 315:
            return "cream"
        if 50 < a < 130 and seg in (1, 2, 3):
            return "light"
        return None
    k.sweep("Body", [((0, -4.0, 2.75), 1.08, 1.05), ((0, -3.2, 3.5), 1.28, 1.2), ((0, -1.9, 4.15), 1.22, 1.12), ((0, -.5, 3.85), 1.14, 1.05),
                     ((0, .8, 3.3), 1.16, 1.08), ((0, 1.8, 3.75), 1.1, 1.08), ((0, 2.1, 4.9), .92, .92), ((0, 2.25, 6.4), .86, .86)],
            "fur", 12, 2.3, paint=coat, dome=(.7, 0))
    # Fur ridge steps along the hump and soft chest locks.
    for i, (f, z) in enumerate(((-3.0, 4.72), (-2.0, 5.2), (-1.0, 5.1), (0, 4.68))):
        k.lock("Body", (0, f + .35, z - .12), (0, f - .75, z - .02 - .12 * (i == 0)), .42, ("light", "fur", "shade"), (0, 0, 1), belly=.45)
    for x, f, z in ((0, 2.42, 3.55), (.52, 2.2, 3.75), (-.52, 2.2, 3.75), (0, 2.62, 4.15)):
        k.lock("Body", (x, f + .1, z + .45), (x * 1.1, f + .32, z - .55), .4, ("cream", "cream", "shade"), (0, 1, .1))

    # Brush tail that sweeps up behind and ends in an ink tip.
    k.sweep("Body", [((0, -4.4, 2.95), .42, .42), ((0, -5.3, 3.0), .46, .46), ((.05, -6.05, 3.7), .5, .5), ((.12, -6.2, 4.8), .56, .56),
                     ((.2, -5.95, 5.85), .66, .66)], "fur", 9, 2.1, paint=lambda s, a: "shade" if 200 < a < 340 else None)
    k.sweep("Body", [((.18, -6.0, 5.55), .5, .5), ((.2, -5.95, 5.8), .84, .84), ((.26, -5.6, 6.8), .98, .98), ((.34, -5.05, 7.7), .74, .74),
                     ((.42, -4.35, 8.35), .22, .22)], "tip", 9, 2.1, paint=lambda s, a: "tip_light" if 50 < a < 130 else None)
    for i in range(5):
        x, y = cos(radians(72 * i + 20)), sin(radians(72 * i + 20))
        k.lock("Body", (.24 + x * .72, -5.8 + y * .74, 6.35), (.2 + x * .62, -6.02 + y * .62, 5.2), .34, ("tip_light", "tip", "tip"), (x, y, 0), thick=.16)

    # Snow boots with fleece cuffs.
    for leg, x, f in (("Leg_F_L", .95, 1.5), ("Leg_B_L", 1.05, -3.6)):
        back = leg == "Leg_B_L"
        if back:
            k.blob(leg, (x + .05, f + .1, 2.45), (.72, .98, 1.05), "fur", 2.3, 9, 6, pair=True)
        else:
            k.blob(leg, (x - .02, f + .08, 2.75), (.66, .84, .95), "fur", 2.3, 9, 5, pair=True)
        k.sweep(leg, [((x, f, 2.3), .52, .56), ((x, f + .02, 1.3), .5, .52)], "fur", 8, pair=True, up=(0, 1, 0))
        k.ring(leg, (x, f + .02, 1.42), (0, 0, 1), .56, .27, "light", 9, 4, True)
        k.sweep(leg, [((x, f + .04, 1.32), .6, .62), ((x, f + .06, .62), .64, .7)], "boot", 9, pair=True, up=(0, 1, 0))
        k.blob(leg, (x, f + .38, .52), (.76, 1.05, .5), "boot", 2.8, 10, 5, pair=True, paint=lambda d: "boot_light" if d.y > .6 and d.z > -.1 else None)
        k.blob(leg, (x, f + .36, .14), (.82, 1.12, .15), "sole", 3.2, 10, 3, pair=True)
        k.box(leg, (x, f + .8, .93), (.62, .2, .16), "gold", .04, (-28, 0, 0), True)
        k.box(leg, (x, f + .66, 1.09), (1.15, .16, .14), "boot_dark", .03, (-20, 0, 0), True)

    # Scarf: striped wrap, knot and two swinging ends.
    k.ring("Body", (0, 2.32, 5.12), (0, .22, 1), 1.05, .32, "knit", 14, 5)
    k.ring("Body", (0, 2.36, 4.72), (0, .22, 1), 1.12, .2, "knit_mint", 14, 4)
    k.box("Body", (-.55, 3.45, 4.78), (.62, .4, .55), "knit_dark", .14, (0, 12, 10))
    for x0, x1, z1, w in ((-.62, -.95, 3.05, .34), (-.4, -.2, 3.5, .3)):
        for i, slot in enumerate(("knit", "knit_mint", "knit")):
            t, u = i / 3, (i + 1) / 3
            p, q = (x0 + (x1 - x0) * t, 3.5 + .1 * i, 4.6 + (z1 - 4.6) * t), (x0 + (x1 - x0) * u, 3.55 + .1 * i, 4.6 + (z1 - 4.6) * u)
            k.sweep("Body", [(p, w, .13), (q, w * 1.06, .13)], slot, 6, 4, up=(0, 1, 0))

    # Flat wedge head on a long neck.
    def mask(d):
        if d.z < -.28 or (d.y > .55 and d.z < -.05):
            return "cream"
        return "light" if d.z > .55 else None
    with k.pose((0, 2.4, 6.4), .95, (4, 0, 0), (0, .05, .55)):
        head = k.blob("Head", (0, 2.7, 6.8), (1.72, 1.75, 1.24), "fur", 2.4, 14, 9, paint=mask)
        k.sweep("Head", [((0, 3.7, 6.48), 1.12, .78), ((0, 4.4, 6.36), .74, .52), ((0, 4.8, 6.34), .5, .38)], "cream", 10, 2.3, dome=(0, .16),
                paint=lambda s, a: "light" if 40 < a < 140 else None)
        k.blob("Head", (0, 5.0, 6.56), (.27, .2, .2), "nose", 2.3, 8, 5)
        k.box("Head", (-.07, 5.17, 6.65), (.12, .05, .07), "spark", 0, jitter=0)
        k.rope("Head", [(0, 5.04, 6.4), (0, 5.02, 6.2)], .045, "mouth", 4)
        for s in (1, -1):
            k.rope("Head", [(0, 5.03, 6.2), (.22 * s, 4.92, 6.08), (.5 * s, 4.6, 6.17 + .06 * s)], .06, "mouth", 4)
            for i in range(3):
                k.rope("Head", [(.5 * s, 4.62, 6.38 - .1 * i), (1.6 * s, 4.65 - .1 * i, 6.62 - .3 * i)], .035, "deep", 3, ends=.5)
        # Cheek ruffs.
        for i, (z, l) in enumerate(((6.7, .6), (6.3, .8), (5.95, .65))):
            k.lock("Head", (1.4 - .14 * i, 3.0, z), (1.45 + l * .75 - .16 * i, 2.3, z - .42), .38, ("light", "fur", "shade"), (.5, 1, .2), True)
        p, n = head.at((.5, 1, .2))
        k.eye("Head", p, (n.x * .75, n.y, .16), .47, .57, "iris", "glint", turn=-4, pupil=(.56, .64), white=None)
        k.disc("Head", *head.at((.95, 1, -.26)), .27, .15, .07, "blush", 8, pair=True)
        for s in (1, -1):
            k.sweep("Head", [((.4 * s, 4.02, 7.66 + .03 * s), .09, .07), ((.72 * s, 3.92, 7.8 + .06 * s), .14, .09), ((1.05 * s, 3.7, 7.7 + .06 * s), .07, .05)], "tip", 6)
        # Small round ears set wide on the crown.
        k.blob("Head", (1.36, 2.2, 7.68), (.54, .3, .52), "fur", 2.3, 10, 6, (0, 34, -8), True)
        k.blob("Head", (1.42, 2.4, 7.68), (.34, .18, .34), "ear", 2.3, 8, 5, (0, 34, -8), True)
        for x, f, h, lean in ((0, 2.6, .6, 0), (.3, 2.35, .42, .2), (-.3, 2.35, .46, -.2)):
            k.lock("Head", (x, f + .25, 7.92), (x + lean, f - .5, 7.92 + h), .22, ("light", "fur", "shade"), (0, -.4, 1))
