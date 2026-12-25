"""Gingersnap, a gingerbread bear cub. Christmas Rush, the first species of the holiday set.

Thick baked slabs with a bitten ear, piped icing, gumdrop buttons and a swirl of frosting for a hat.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, curve, rounded

PALETTE = {
    "bake": "c9783a", "bake_light": "dd9450", "bake_dark": "9a5426", "crust": "7d3f1c", "crumb": "f0bd7c",
    "icing": "fffaf0", "icing_shade": "f1dfd3", "choco": "4a2415", "ink": "2a130d", "white": "ffffff", "iris": "8a4a1f",
    "glint": "e08a3a", "blush": "ff8f8a", "red": "e8323f", "red_light": "ff6a66", "green": "2fae5a", "green_light": "74dd84",
    "yellow": "ffc93c", "yellow_light": "ffe68a", "blue": "4aa8f0", "mouth": "6a2417",
}
PIVOTS = {"Leg_F_L": P(.95, 0, 1.75), "Leg_F_R": P(-.95, 0, 1.75), "Wing_L": P(1.45, 0, 3.75), "Wing_R": P(-1.45, 0, 3.75)}


def build(b):
    k = Kit(b)

    # Legs: standing cookies with piped cuffs and sugar toes.
    k.cookie("Leg_F_L", rounded(.82, 1.12, 18, .66, 1.0, 1.06), -.85, .95, "bake", "bake_light", "bake_dark", .26, True)
    k.chunk("Leg_F_L", (1.02, .42, .42), (.78, .98, .42), "bake_light", .7, n=14, k=6, pair=True)
    wave = [(.32 + 1.36 * i / 8, 1.0 + .03, 1.22 + (.15 if i % 2 else -.12)) for i in range(9)]
    k.rope("Leg_F_L", wave, .11, "icing", 5, True)
    for x in (.68, 1.02, 1.36):
        k.ball("Leg_F_L", (x, 1.3, .42), (.15, .14, .15), "icing", True, 6, 3)

    # Belly cookie, a softer front and the piped edge.
    k.cookie("Body", rounded(1.85, 1.72, 26, .8, 0, 3.05), -.85, .95, "bake", "bake_light", "bake_dark", .3)
    k.chunk("Body", (0, .62, 2.95), (1.3, .56, 1.2), "bake_light", .85, n=14, k=7)
    for i, (z, tone) in enumerate(((3.62, "red"), (2.86, "green"), (2.12, "yellow"))):
        f = 1.2 - .1 * abs(i - 1)
        k.loft("Body", (0, f - .12, z), [(0, .34, .34, tone), (.2, .34, .34, tone), (.38, .25, .25, tone + "_light"), (.46, .1, .1, tone + "_light")], (0, 1, 0), (0, 0, 1), 10)
    for side in (1, -1):
        edge = [(side * (1.42 * cos(a)), 1.0, 3.0 + 1.36 * sin(a)) for a in [radians(-62 + 18 * i) for i in range(7)]]
        k.rope("Body", edge, .085, "icing", 5)

    # Arms: the right one waves.
    for bone, side, lift in (("Wing_L", 1, -24), ("Wing_R", -1, 34)):
        with k.at((side * 1.4, 0, 3.75), (0, -side * lift, 0)):
            pts = [(side * x, z) for x, z in rounded(1.28, .68, 18, .7, .88, 0)]
            k.cookie(bone, pts, -.68, .74, "bake", "bake_light", "bake_dark", .24)
            cuff = [(side * (1.36 + (.13 if i % 2 else -.1)), .8, -.52 + 1.04 * i / 6) for i in range(7)]
            k.rope(bone, cuff, .11, "icing", 5)
            for z in (-.26, .06, .36):
                k.ball(bone, (side * 1.86, .72, z), (.13, .11, .13), "icing_shade", False, 6, 3)

    # Head cookie with round ears. The right ear has been tasted already.
    k.cookie("Body", rounded(2.72, 2.12, 28, .76, 0, 6.35), -.95, 1.05, "bake", "bake_light", "bake_dark", .36)
    ear = [(2.05 + 1.02 * cos(a), 8.05 + 1.02 * sin(a)) for a in [tau * i / 18 for i in range(18)]]
    k.cookie("Body", ear, -.55, .62, "bake", "bake_light", "bake_dark", .22)
    k.pad("Body", (2.1, .6, 8.1), (0, 1, 0), 1.16, 1.16, .14, "blush", 12, 1)
    k.rope("Body", [(2.1 + .68 * cos(a), .7, 8.1 + .68 * sin(a)) for a in [radians(-40 + 26 * i) for i in range(9)]], .08, "icing", 5)
    bitten = []
    for i in range(26):
        a = tau * i / 26
        turn = (a - radians(62)) / radians(118)
        r = 1.02 if not 0 <= turn <= 1 else .42 + .24 * abs(cos(turn * pi * 3)) ** .7
        bitten.append((-2.05 + r * cos(a), 8.05 + r * sin(a)))
    k.cookie("Body", bitten, -.55, .62, "bake", "crumb", "bake_dark", .1)
    k.pad("Body", (-2.16, .6, 7.78), (0, 1, 0), .8, .62, .14, "blush", 12, 1)
    for x, f, z in ((-2.42, .1, 8.6), (-1.98, -.2, 8.6), (-2.72, .3, 8.4)):
        k.box("Body", (x, f, z), (.16, .16, .14), "crumb", .03, (20, 30, 10))

    # Muzzle, chocolate nose and a crooked icing grin.
    k.chunk("Body", (0, 1.12, 5.62), (1.16, .62, .8), "crumb", .8, n=14, k=7)
    k.chunk("Body", (0, 1.72, 6.02), (.38, .24, .27), "choco", .75, n=12, k=6)
    k.pad("Body", (-.1, 1.93, 6.12), (0, 1, .3), .2, .1, .04, "white", 6, 1)
    k.rope("Body", curve([(-.72, 1.56, 5.52), (-.4, 1.72, 5.28), (0, 1.74, 5.46), (.4, 1.72, 5.26), (.78, 1.52, 5.6)], 3), .075, "mouth", 5)
    k.box("Body", (.33, 1.74, 5.16), (.2, .1, .2), "icing", .03, (0, 6, 0))
    k.eyes("Body", (1.18, 1.02, 6.72), (.1, 1, .04), 1.12, 1.36, rim="icing", white="ink", iris="iris", glow="glint", pupil="ink", lid=None, e=.9, iw=.86, ih=.88, n=12)
    for side, lift in ((1, .2), (-1, 0)):
        k.rope("Body", curve([(side * .62, 1.24, 7.62 + lift * .6), (side * 1.12, 1.26, 7.86 + lift), (side * 1.68, 1.2, 7.7 + lift)], 3), .13, "choco", 6)
        k.pad("Body", (side * 2.04, 1.0, 5.86), (.12 * side, 1, 0), .78, .5, .1, "blush", 12, 1)

    # Frosting cap: thick drips over the forehead, then a soft-serve swirl with sprinkles and a sugar cherry.
    drips = [(-1.72, 7.9), (-1.62, 7.52), (-1.3, 7.72), (-.98, 7.98), (-.66, 7.86), (-.36, 7.36), (-.02, 7.3), (.24, 7.84), (.56, 8.02), (.92, 7.86), (1.2, 7.66), (1.52, 7.6), (1.74, 7.95),
             (1.42, 8.5), (.7, 8.78), (-.7, 8.78), (-1.42, 8.5)]
    k.cookie("Body", drips, -1.12, 1.3, "icing", "icing", "icing_shade", .17)
    swirl = [(0, 1.1, 1.0, "icing")]
    for i, (r, z) in enumerate(((1.32, .1), (1.04, .5), (.74, .88), (.42, 1.22))):
        swirl += [(z, r, r, "icing_shade", .05 * i, 0), (z + .22, r * .98, r * .98, "icing", .05 * i, 0)]
    k.loft("Body", (0, 0, 8.5), swirl + [(1.7, .2, .2, "icing", .24, 0), (2.02, .02, .02, "icing", .42, 0)], n=12)
    k.ball("Body", (-.62, .62, 9.42), (.42, .42, .4), "red", False, 10, 6)
    k.rope("Body", curve([(-.62, .62, 9.76), (-.72, .56, 10.06), (-.95, .46, 10.28)], 2), .06, "green", 5)
    tones = ("red", "green", "yellow", "blue", "red_light")
    for i, (x, f, z, turn) in enumerate(((-1.25, 1.33, 8.12, 30), (-.72, 1.33, 8.3, -50), (-.1, 1.33, 7.86, 10), (.44, 1.33, 8.34, 65), (1.05, 1.33, 8.2, -20), (1.5, 1.32, 7.98, 45),
                                          (-.16, 1.33, 8.42, 80), (.86, 1.1, 8.72, 40), (.2, 1.36, 8.66, -30), (.62, .86, 9.1, 60))):
        k.box("Body", (x, f, z), (.27, .1, .1), tones[i % 5], .03, (0, turn, 0), jitter=0)

    # Peppermint bow tie.
    for side in (1, -1):
        k.slab("Body", [(side * .1, 1.26, 4.42), (side * .86, 1.3, 4.86), (side * 1.02, 1.3, 4.4), (side * .82, 1.28, 3.98)], .3, "red", "red_light", normal=(0, 1, 0), bulge=.1)
        k.slab("Body", [(side * .4, 1.44, 4.52), (side * .62, 1.46, 4.66), (side * .66, 1.45, 4.2), (side * .44, 1.44, 4.28)], .12, "icing", normal=(0, 1, 0))
    for i in range(8):
        a, c = tau * i / 8, tau * (i + 1) / 8
        k.slab("Body", [(0, 1.5, 4.42), (.36 * cos(a), 1.5, 4.42 + .36 * sin(a)), (.36 * cos(c), 1.5, 4.42 + .36 * sin(c))], .24, "red" if i % 2 else "icing", normal=(0, 1, 0))

    # Back: a piped snowflake, a baked seam and a gumdrop tail.
    for i in range(6):
        a = tau * i / 6 + pi / 6
        d = lambda r, t=0: (r * cos(a + t), -1.0, 6.2 + r * sin(a + t))
        k.rope("Body", [d(.12), d(1.42)], .1, "icing", 4)
        for r in (.62, 1.0):
            k.rope("Body", [d(r + .36, .32), d(r), d(r + .36, -.32)], .08, "icing", 3)
        k.ball("Body", d(1.55), (.14, .12, .14), "red" if i % 2 else "green", False, 6, 3)
    k.ball("Body", (0, -1.05, 6.2), (.24, .16, .24), "yellow", False, 8, 4)
    k.loft("Body", (0, -.8, 2.5), [(0, .56, .56, "red"), (.4, .56, .56, "red"), (.78, .42, .42, "red_light"), (.96, .16, .16, "red_light")], (0, -1, .12), (0, 0, 1), 12)
    k.rope("Body", curve([(-1.2, -.92, 4.02), (-.6, -.96, 3.72), (0, -.97, 4.02), (.6, -.96, 3.72), (1.2, -.92, 4.02)], 3), .09, "icing", 5)
