"""Snowbert, a living snowman. Christmas Rush.

Two packed snowballs with a dented tin bucket, a chunky knitted scarf, twig arms and a grin made of coal.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve

PALETTE = {
    "snow": "f4faff", "snow_mid": "d8eafb", "snow_deep": "a9cdf0", "ice": "7fd6ff", "ice_dark": "3f9fe0", "frost": "c4f1ff",
    "coal": "2c2f45", "coal_light": "4a5070", "ink": "1b1d30", "white": "ffffff", "iris": "2f8fe8", "glint": "8fe3ff",
    "carrot": "ff8a24", "carrot_dark": "d9621a", "twig": "7a4c32", "twig_dark": "57331f", "blush": "ffb3c4",
    "wool": "e23d4c", "wool_dark": "ab2440", "wool_light": "ff7a78", "cream": "fff0d2",
    "tin": "7f93b2", "tin_light": "aebfd8", "tin_dark": "56688a", "band": "ffc13d", "band_dark": "cf8a22",
    "leaf": "2f9e55", "leaf_dark": "1f7440", "berry": "ff4352",
}
PIVOTS = {"Leg_F_L": P(1.0, .1, 1.1), "Leg_F_R": P(-1.0, .1, 1.1), "Wing_L": P(2.0, .1, 3.5), "Wing_R": P(-2.0, .1, 3.5)}


def build(b):
    k = Kit(b)
    drift = lambda x, f, z: "snow_deep" if z < -.72 else "snow_mid" if z < -.3 else None

    # Boots of packed snow under a round belly.
    k.chunk("Leg_F_L", (1.08, .35, .58), (.95, 1.2, .6), "snow", .72, n=14, k=7, pair=True, paint=lambda x, f, z: "snow_deep" if z < -.4 else None)
    for x in (.62, 1.08, 1.54):
        k.chunk("Leg_F_L", (x, 1.5 - .12 * abs(x - 1.08), .36), (.21, .2, .24), "coal", .75, n=6, k=4, pair=True)
    k.chunk("Body", (0, 0, 2.72), (2.42, 2.2, 2.02), "snow", .86, n=18, k=9, paint=drift)
    for x, f, z, r in ((1.75, .95, 1.75, .62), (-1.62, 1.12, 1.62, .72), (.3, 1.75, 1.32, .66), (-1.9, -.75, 1.85, .72), (1.72, -1.0, 1.9, .74), (0, -1.75, 1.6, .8)):
        k.chunk("Body", (x, f, z), (r, r * .8, r * .62), "snow_mid", .85, n=8, k=4)
    for z, r in ((2.82, .26), (2.02, .28)):
        f = 2.2 * max(0, 1 - ((z - 2.72) / 2.02) ** 2) ** .5
        k.chunk("Body", (0, f + .06, z), (r, .2, r), "coal", .7, n=8, k=4, rot=(0, 20, 0))
        k.pad("Body", (-.06, f + .24, z + .07), (0, 1, .2), r * .5, r * .34, .04, "coal_light", 6, 1)

    # Knitted scarf: fat ribs around the neck and two swinging ends with fringe.
    path, radii = [], []
    for i in range(41):
        a = tau * i / 40 - pi / 2
        path.append((1.74 * cos(a), .1 + 1.6 * sin(a), 4.46 + .1 * sin(a * 2)))
        radii.append(.52 if i % 2 else .4)
    k.tube("Body", path, radii, ["wool", "wool", "cream", "cream", "wool_dark", "wool_dark", "cream", "cream"], 6)
    for x, f, z, turn, length, flip in ((.86, 1.78, 4.25, -9, 4, 1), (.3, 2.02, 4.2, 10, 3, 0)):
        with k.at((x, f, z), (9, turn, 0)):
            for j in range(length):
                tone = ("wool", "cream", "wool_dark", "cream")[(j + flip) % 4]
                k.chunk("Body", (0, .05 * j, -.22 - .46 * j), (.46, .2, .3), tone, .6, n=8, k=4)
            for q in (-.32, -.11, .11, .32):
                k.box("Body", (q, .05 * length, -.2 - .46 * length), (.13, .15, .42), "wool_light", 0)
    k.chunk("Body", (.62, 1.86, 4.42), (.52, .42, .48), "wool_dark", .7, n=10, k=6, rot=(0, 20, 0))

    # Twig arms. One hand is bare and waves, the other keeps its mitten.
    k.tube("Wing_R", [(-1.9, .1, 3.45), (-2.7, .25, 3.85), (-3.25, .3, 4.75), (-3.6, .35, 5.35)], [.2, .17, .15, .11], ["twig", "twig_dark", "twig"], 6)
    for a, c in (((-3.6, .35, 5.3), (-3.3, .5, 6.15)), ((-3.6, .35, 5.3), (-3.95, .4, 6.05)), ((-3.55, .35, 5.2), (-4.25, .35, 5.45)), ((-2.95, .28, 4.25), (-3.6, .1, 4.05))):
        k.tube("Wing_R", [a, c], [.1, .035], ["twig"], 5)
    k.chunk("Wing_R", (-2.82, .3, 4.08), (.26, .24, .2), "snow", .85, n=8, k=5)
    k.tube("Wing_L", [(1.9, .1, 3.45), (2.7, .3, 3.35), (3.25, .6, 2.85)], [.2, .17, .15], ["twig", "twig_dark"], 6)
    k.tube("Wing_L", [(2.6, .3, 3.36), (3.0, .1, 3.86)], [.09, .03], ["twig"], 5)
    k.chunk("Wing_L", (3.22, .58, 2.86), (.4, .4, .24), "cream", .7, n=10, k=5, rot=(0, 38, 0))
    k.chunk("Wing_L", (3.5, .76, 2.38), (.46, .5, .56), "wool", .74, n=12, k=7, rot=(10, 24, 0))
    k.chunk("Wing_L", (3.2, 1.18, 2.52), (.2, .3, .24), "wool_dark", .8, n=8, k=5, rot=(20, 0, -20))
    k.star("Wing_L", (3.92, .84, 2.44), (1, .25, .3), .27, "cream", .1, 6, .5)

    lifted = k.at((0, 0, .32))
    lifted.__enter__()
    # Head snowball.
    k.chunk("Body", (0, .12, 6.2), (2.32, 2.05, 1.9), "snow", .84, n=18, k=9, paint=lambda x, f, z: "snow_mid" if z < -.55 else None)
    k.chunk("Body", (1.42, 1.2, 5.55), (.72, .62, .56), "snow", .85, n=10, k=6, pair=True)
    k.pad("Body", (1.62, 1.72, 5.62), (.5, 1, .1), .78, .48, .09, "blush", 12, 1, pair=True)
    k.eyes("Body", (.92, 1.88, 6.7), (.2, 1, .1), 1.02, 1.24, rim="ink", white="white", iris="iris", glow="glint", look=(0, -.02), e=.88, n=12, lid="snow_mid", lid_drop=.13, lid_tilt=.1)
    for side, lift, roll in ((1, .22, -14), (-1, 0, 20)):
        k.tube("Body", [(side * .36, 2.14, 7.5 + lift * .4), (side * .92, 2.16, 7.74 + lift), (side * 1.5, 1.9, 7.52 + lift)], [.09, .15, .07], ["twig", "twig_dark"], 5)
    k.tube("Body", [(side_x, f, z) for side_x, f, z in ((-1.44, 1.9, 7.56), (-1.72, 1.86, 7.86))], [.08, .02], ["twig"], 4)

    # Carrot nose with a bent tip and growth rings.
    k.tube("Body", [(0, 1.8, 6.12), (.03, 2.35, 6.1), (.06, 2.8, 6.04), (.12, 3.25, 6.02), (.24, 3.62, 6.14)], [.42, .4, .3, .19, .03], ["carrot", "carrot_dark", "carrot", "carrot"], 9)
    # A lopsided grin of coal lumps with a gap.
    for i, a in enumerate((-60, -40, -20, 2, 22, 42, 60)):
        t = radians(a)
        x, z = 1.28 * sin(t), 5.78 - .62 * cos(t) + .12 * sin(t)
        f = .12 + 2.05 * max(.05, 1 - (x / 2.32) ** 2 - ((z - 6.2) / 1.9) ** 2) ** .5
        k.chunk("Body", (x, f + .07, z), (.19 + .03 * (i % 2), .19, .18), "coal", .65, n=6, k=4, rot=(0, 25 * i, 0))

    # Tin bucket hat, knocked to one side, with a rolled rim, a dent, snow on top and holly.
    with k.at((.1, -.02, 7.62), (-4, 9, 0)):
        k.loft("Body", (0, 0, 0), [(0, 1.98, 1.86, "tin_dark"), (.2, 2.06, 1.94, "tin_light"), (.4, 1.92, 1.8, "tin_light"), (.42, 1.72, 1.6, "tin"), (.62, 1.69, 1.57, "tin"), (1.02, 1.6, 1.48, "band"),
                                  (1.1, 1.56, 1.45, "tin"), (1.75, 1.42, 1.32, "tin"), (1.86, 1.44, 1.34, "tin_light"), (1.98, 1.36, 1.26, "tin_light"), (1.98, 1.1, 1.0, "tin_dark")], n=16)
        k.chunk("Body", (-.1, -.05, 2.0), (1.08, 1.0, .42), "snow", .85, n=12, k=6)
        k.chunk("Body", (.55, .5, 2.06), (.44, .42, .3), "snow_mid", .85, n=8, k=5)
        for side in (1, -1):
            k.pad("Body", (side * 1.64, 0, .82), (side, 0, .1), .5, .5, .16, "band_dark", 8, 1)
        k.rope("Body", curve([(-1.72, 0, .82), (-1.5, -1.12, .5), (0, -1.86, .3), (1.5, -1.12, .5), (1.72, 0, .82)], 3), .08, "tin_dark", 5, taper=False)
        for x in (-1.1, -.55, 0, .55):
            k.pad("Body", (x, 1.5 * (1 - (x / 1.62) ** 2) ** .5 + .03, .82), (x * .5, 1, .06), .13, .13, .06, "band_dark", 6, 1)
        k.holly("Body", (.98, 1.28, .92), (.55, 1, .15), .74)

    lifted.__exit__(None, None, None)

    # Back: knitted heart patch, stitches and a cluster of ice.
    heart = [(0, 3.12), (.26, 3.38), (.62, 3.42), (.86, 3.12), (.76, 2.72), (.4, 2.36), (0, 2.02), (-.4, 2.36), (-.76, 2.72), (-.86, 3.12), (-.62, 3.42), (-.26, 3.38)]
    k.cookie("Body", heart, -2.36, -1.9, "wool", "wool_dark", "wool", .1)
    for x, z, turn in ((.86, 3.36, -45), (.96, 2.78, 20), (.44, 2.2, 50), (-.86, 3.36, 45), (-.96, 2.78, -20), (-.44, 2.2, -50)):
        k.box("Body", (x, -2.24, z), (.34, .14, .1), "cream", 0, (0, turn, 0))
    for x, f, z, tx, tf, tz, w in ((-.55, -1.5, 4.7, -.95, -2.45, 5.95, .52), (.15, -1.6, 4.72, .22, -2.75, 5.6, .46), (-1.05, -1.35, 4.65, -1.8, -2.05, 5.45, .4), (.72, -1.5, 4.7, 1.2, -2.3, 5.3, .36)):
        k.crystal("Body", (x, f, z), (tx, tf, tz), w, ["ice_dark", "ice", "frost"], 6)

