"""Candymingo, a flamingo grown from a candy cane. Christmas Rush.

The hooked neck and the stilts are twisted peppermint, the plumage is piped frosting and the crest is a lollipop swirl.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve

PALETTE = {
    "pink": "ff8fb8", "pink_light": "ffb9d2", "pink_dark": "e85f97", "rose": "c93d78", "frost": "fff6f4", "frost_shade": "f7d9e2",
    "red": "ee2f49", "red_dark": "b81f3f", "white": "ffffff", "mint": "5fe0b4", "mint_dark": "2fae8c", "ink": "2b1530",
    "iris": "8a4be0", "glint": "e0a8ff", "beak": "ffd9a8", "beak_dark": "ff9f7a", "tip": "3a2038", "gold": "ffc94a", "gold_dark": "d08a2c",
    "blush": "ff6f9f", "yellow": "ffe07a",
}
PIVOTS = {"Leg_F_L": P(.78, -.1, 3.7), "Leg_F_R": P(-.78, -.1, 3.7), "Wing_L": P(1.35, .35, 5.3), "Wing_R": P(-1.35, .35, 5.3)}


def build(b):
    k = Kit(b)

    # Peppermint stilts with gumdrop knees and webbed sugar feet.
    k.chunk("Leg_F_L", (.8, -.1, 3.55), (.62, .66, .62), "pink_light", .85, n=10, k=6, pair=True)
    k.spiral("Leg_F_L", [(.8, -.1, 3.3 - .26 * i) for i in range(12)], [.27] * 12, ["red", "white", "red_dark", "white"], 8, .85, True)
    k.ball("Leg_F_L", (.8, -.08, 1.86), (.42, .42, .36), "mint", True, 10, 6)
    k.slab("Leg_F_L", [(.8, -.62, .17), (.44, -.2, .17), (.2, 1.0, .17), (.5, .84, .17), (.86, 1.4, .17), (1.26, .84, .17), (1.72, 1.04, .17), (1.26, -.2, .17)], .32, "mint", "mint_dark", True, (0, 0, 1), .12)
    for x, f in ((.24, 1.0), (.86, 1.38), (1.66, 1.04)):
        k.ball("Leg_F_L", (x, f, .19), (.17, .2, .17), "frost", True, 6, 4)

    # Body: a plump swirl of frosting with a paler breast.
    k.chunk("Body", (0, -.25, 5.0), (1.72, 2.15, 1.5), "pink", .86, n=14, k=8, rot=(10, 0, 0), paint=lambda x, f, z: "pink_dark" if z < -.55 else "pink_light" if f > .62 else None)
    for row, (f, z, r, count) in enumerate(((1.3, 4.7, 1.15, 7), (1.55, 5.2, .98, 6), (1.72, 5.72, .74, 5))):
        for i in range(count):
            a = radians(-80 + 160 * (i + .5) / count)
            base = Vector((r * sin(a), f - .5 * (1 - cos(a)) * 1.4, z))
            k.leaf("Body", base, base + Vector((.2 * sin(a), .3, -.72)), .32, (sin(a), 1, .3), ("frost", "frost_shade", "pink_light"), .2)

    # Candy-cane neck: up from the breast, back over the shoulders, then a hook into the head.
    neck = curve([(0, 1.25, 5.3, .68), (0, 1.95, 6.05, .58), (0, 1.75, 7.0, .53), (0, .95, 7.75, .52), (0, .6, 8.6, .52), (0, 1.15, 9.35, .55), (0, 2.0, 9.4, .6)], 3)
    k.spiral("Body", [p[:3] for p in neck], [p[3] for p in neck], ["red", "white", "white", "red_dark", "white", "white"], 12, 1.35)

    # Head, two-tone hooked bill and sleepy, very sure of itself eyes.
    k.chunk("Body", (0, 2.3, 9.2), (1.22, 1.3, 1.12), "pink", .85, n=14, k=8, paint=lambda x, f, z: "pink_light" if z > .5 else None)
    k.chunk("Body", (.78, 2.6, 8.72), (.46, .56, .42), "pink_light", .85, n=8, k=5, pair=True)
    bill = curve([(0, 3.25, 9.02, .66), (0, 3.95, 8.92, .56), (0, 4.45, 8.45, .42), (0, 4.5, 7.86, .2)], 2)
    k.tube("Body", [p[:3] for p in bill], [p[3] for p in bill], ["beak", "beak", "beak_dark", "tip", "tip", "tip"], 10)
    k.tube("Body", [(0, 3.2, 8.52), (0, 3.85, 8.36), (0, 4.18, 7.98)], [.44, .34, .1], ["beak_dark", "tip"], 8)
    for side in (1, -1):
        k.rope("Body", curve([(side * .62, 3.2, 8.74), (side * .52, 3.7, 8.62), (side * .3, 4.2, 8.28)], 2), .045, "rose", 4)
        k.box("Body", (side * .3, 3.92, 9.28), (.12, .24, .08), "rose", 0, (-20, 0, side * 14))
    k.eyes("Body", (.82, 3.02, 9.56), (.62, 1, .12), .92, 1.1, iris="iris", glow="glint", lid="pink_dark", lid_drop=.22, lid_tilt=.12, e=.9, n=12, tilt=-.06)
    for side in (1, -1):
        for i, (x, f, z) in enumerate(((1.45, 2.85, 10.1), (1.58, 2.7, 9.86), (1.62, 2.6, 9.6))):
            k.tube("Body", [(side * 1.18, 2.92, 9.92 - .16 * i), (side * (x + .1), f + .02, z + .12)], [.075, .015], ["ink"], 4)
        k.pad("Body", (side * 1.16, 2.86, 8.92), (side, .62, -.1), .5, .32, .08, "blush", 10, 1)

    # Lollipop crest with a frosting curl on either side.
    k.tube("Body", [(0, 1.95, 10.1), (0, 1.72, 10.75)], [.1, .09], ["white"], 6)
    with k.at((0, 1.62, 11.15), (-14, 0, 0)):
        for i in range(12):
            a, c = tau * i / 12, tau * (i + 1) / 12
            tone = ("mint", "white", "red")[i % 3]
            ring = lambda r, t: (r * cos(t + (1 - r / .74) * .9), 0, r * sin(t + (1 - r / .74) * .9))
            k.slab("Body", [ring(.02, a), ring(.4, a), ring(.74, a), ring(.74, c), ring(.4, c)], .3, tone, normal=(0, 1, 0))
        k.ring("Body", (0, 0, 0), (0, 1, 0), .74, .1, "gold", 14, 5)
    for side in (1, -1):
        k.tube("Body", [p[:3] for p in curve([(side * .25, 1.9, 10.12), (side * .62, 1.55, 10.52), (side * 1.02, 1.3, 10.42), (side * 1.0, 1.32, 10.08)], 2)],
               [.32, .3, .27, .23, .18, .12, .03], ["frost", "frost_shade"], 7)

    # Collar with a jingling bell.
    k.ring("Body", (0, 1.98, 6.12), (0, .28, 1), .66, .17, "mint", 14, 5)
    k.bow("Body", (0, 2.62, 6.0), (0, 1, .25), .62, "mint", "mint_dark", "gold")
    k.bell("Body", (0, 2.92, 5.52), .32, "gold", "yellow", "ink")

    # Wings: three scalloped layers of piped feathers.
    k.chunk("Wing_L", (1.62, -.1, 5.3), (.42, 1.15, .82), "pink", .85, n=12, k=6, pair=True, rot=(8, 0, -6))
    for row, (z, f0, count, length, tones) in enumerate(((5.0, .55, 5, 1.62, ("rose", "pink_dark", "rose")), (5.42, .72, 5, 1.3, ("pink_light", "pink", "pink_dark")), (5.86, .78, 4, .95, ("frost", "frost_shade", "pink_light")))):
        for i in range(count):
            f = f0 - i * .46
            base = (1.78 + .06 * row, f, z)
            tip = (2.32 + .1 * row - .06 * i, f - .62 - .24 * i, z - length + .2 * i)
            k.leaf("Wing_L", base, tip, .36, (1, -.1, .25), tones, .2, True)
    k.ball("Wing_L", (1.98, .74, 5.86), (.24, .22, .24), "red", True, 8, 5)

    # Tail fan with candy tips and a cherry on the frosting dollop.
    for i in range(7):
        a = radians(-66 + 22 * i)
        base = Vector((.5 * sin(a), -1.9, 5.35 + .2 * cos(a)))
        tip = base + Vector((1.75 * sin(a), -1.35 - .35 * cos(a), .5 + 1.3 * cos(a)))
        k.leaf("Body", base, tip, .44, (0, .7, 1), ("pink_light", "pink", "rose") if i % 2 else ("frost", "frost_shade", "pink_dark"), .24)
        k.ball("Body", tip, (.17, .17, .17), "red" if i % 2 else "mint", False, 5, 3)
    k.loft("Body", (0, -1.55, 5.75), [(0, .86, .8, "frost"), (.25, .92, .86, "frost_shade"), (.42, .62, .58, "frost"), (.62, .64, .6, "frost_shade"), (.8, .34, .32, "frost"), (1.12, .03, .03, "frost")], (0, -.25, 1), (0, 1, 0), 12)
    k.ball("Body", (.42, -1.55, 6.5), (.27, .27, .27), "red", False, 8, 6)
