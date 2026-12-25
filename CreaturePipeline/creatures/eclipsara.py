"""Eclipsara, moth queen of the Void Eclipse and its rarest creature.

A total eclipse burns behind her crown. Four layered wings carry the same dark sun, and she keeps a small one between her hands.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve

PALETTE = {
    "night": "1c1233", "night_mid": "2e1d52", "night_light": "4a2f7d", "velvet": "6b3f9e", "velvet_light": "9660c4", "fluff": "e9dcff", "fluff_mid": "c0a6ea", "fluff_shade": "8a6cc0",
    "plum": "7a2472", "rose": "b5388f", "face": "f3e4ff", "face_shade": "cdb3ec", "ink": "0d0819", "white": "ffffff", "iris": "18b9d8", "iris_low": "a8fbff", "blush": "ee86cf", "mouth": "5a1f5c",
    "silver": "c9c4ea", "silver_dark": "7f78b4", "disc": "0b0716", "glow_corona": "ff6ae0", "glow_flare": "ffc6f4", "glow_cyan": "5ff0ff", "glow_core": "e6fdff",
}
PIVOTS = {"Wing_L": P(.75, -.75, 5.5), "Wing_R": P(-.75, -.75, 5.5)}


def eclipse(k, bone, c, normal, r, pair=False, rays=0):
    """Dark sun: glowing rim, black disc and an offset inner crescent."""
    k.pad(bone, c, normal, r * 2.3, r * 2.3, .08, "glow_corona", 14, 1, .92, pair=pair)
    k.pad(bone, Vector(c) + Vector(normal).normalized() * .07, normal, r * 1.8, r * 1.8, .08, "disc", 14, 1, .92, pair=pair)
    k.pad(bone, Vector(c) + Vector(normal).normalized() * .13, normal, r * .72, r * .72, .06, "glow_cyan", 9, 1, .85, pair=pair)


def build(b):
    k = Kit(b)

    def wing(root, start, end, reach, rows, tone, lift, thick, scallop, eye=None, back=0):
        """Fan-shaped wing. Angles are measured in the x/z plane from +x upwards."""
        n = len(reach)
        root = Vector(root)

        def at(i, v):
            a = radians(start + (end - start) * i / (n - 1))
            j = min(int(i), n - 2)
            r = (reach[j] + (reach[j + 1] - reach[j]) * (i - j)) * v * (1 - (scallop if i % 2 == 1 and v > .9 else 0))
            curl = -.95 * v * v + .35 * sin(pi * v) + back
            return root + Vector((r * cos(a), curl + lift * sin(a) * v, r * sin(a)))
        grid = [[at(i, v) for v in rows] for i in range(n)]
        k.sheet("Wing_L", grid, lambda i, j: thick * (1.5 - rows[j]), tone, True)
        k.tube("Wing_L", [at(i, 1) for i in range(n)], [.05] + [.11] * (n - 2) + [.05], ["silver", "velvet_light"], 4, True)
        for i in range(0, n, 2):
            k.tube("Wing_L", [at(i, v) + Vector((0, .06 + thick * .6, 0)) for v in (.12, .45, .8)], [.13, .09, .03], ["velvet_light"], 4, True)
        return at

    # Hind wings with long tails, then the great forewings in front of them.
    def hind(i, j, front):
        return "silver_dark" if i < 0 else ("night", "night_mid", "plum", "rose", "night_light")[min(4, j)] if front else ("night", "night", "night_mid", "plum", "night_mid")[min(4, j)]

    def fore(i, j, front):
        if i < 0:
            return "silver"
        return ("night", "night_mid", "night_light", "velvet", "night_light", "night")[min(5, j)] if front else ("night", "night", "night_mid", "plum", "night_mid", "night")[min(5, j)]
    low = wing((.7, -.95, 5.0), -72, 6, (3.2, 4.5, 4.4, 4.1, 3.9, 3.9, 3.6), (.1, .35, .58, .78, .92, 1), hind, .1, .13, .08, back=-.25)
    high = wing((.7, -.72, 5.4), -12, 55, (4.5, 5.0, 5.4, 5.9, 6.4, 6.5, 5.5), (.1, .32, .54, .74, .9, 1), fore, .15, .15, .07)
    n = (-.12, 1, -.02)
    eclipse(k, "Wing_L", high(3.6, .66) + Vector((0, .1, 0)), n, .72, True)
    eclipse(k, "Wing_L", low(3, .7) + Vector((0, .2, 0)), n, .46, True)
    k.pad("Wing_L", high(3.6, .66) + Vector((0, -.12, 0)), (0, -1, 0), 1.5, 1.5, .08, "glow_corona", 12, 1, .9, pair=True)
    k.pad("Wing_L", high(3.6, .66) + Vector((0, -.19, 0)), (0, -1, 0), 1.16, 1.16, .08, "disc", 12, 1, .9, pair=True)
    for i, v, r in ((1, .84, .2), (2, .84, .17), (5, .84, .2), (5.6, .62, .15), (5, .4, .13), (1.6, .5, .13)):
        k.star("Wing_L", high(i, v) + Vector((0, .13, 0)), (0, 1, 0), r, "glow_flare", .06, 4, .36, pair=True)
    tip = low(1, 1)
    k.leaf("Wing_L", tip + Vector((-.12, 0, .5)), tip + Vector((.32, -.1, -.85)), .4, (0, 1, 0), ("rose", "plum", "night_mid"), .16, True)
    k.leaf("Wing_L", tip + Vector((.3, -.06, -.7)), tip + Vector((1.0, -.05, -1.5)), .26, (0, 1, 0), ("velvet_light", "velvet", "night_mid"), .14, True)
    k.gem("Wing_L", tip + Vector((1.0, -.05, -1.5)), .16, "glow_cyan", True)

    # Abdomen as a layered gown.
    k.loft("Body", (0, -.25, 0), [(.62, .12, .12, "glow_corona"), (1.1, .42, .44, "night_mid"), (1.7, .8, .82, "night"), (1.78, .92, .95, "silver_dark"), (2.45, 1.12, 1.12, "night_mid"), (2.53, 1.22, 1.22, "silver_dark"),
                                 (3.2, 1.3, 1.26, "night"), (3.28, 1.38, 1.34, "silver_dark"), (4.0, 1.22, 1.14, "night_mid"), (4.7, .86, .8, "night_light")], n=14)
    for i in range(7):
        a = radians(-90 + 360 * i / 7)
        o = Vector((cos(a), sin(a), 0))
        k.leaf("Body", Vector((0, -.25, 4.1)) + o * 1.05, Vector((0, -.25, 2.15 + .3 * (i % 2))) + o * 1.75, .5, o + Vector((0, 0, .3)), ("velvet", "night_light", "night"), .18)
    for z, r in ((3.62, 1.36), (2.82, 1.3), (2.05, 1.05)):
        k.jewel("Body", (0, r - .2, z), (0, 1, -.1), .2, "glow_cyan", "silver", n=6)

    # Chest and the great fur collar.
    k.chunk("Body", (0, -.1, 4.95), (1.12, .95, .85), "velvet", .85, n=12, k=6)
    fur = (("fluff", "fluff_mid", "fluff_shade"), ("fluff", "fluff", "fluff_shade"), ("fluff_mid", "fluff_shade", "fluff_shade"))
    k.ruff("Body", (0, -.05, 5.45), (1.0, .9), 14, 1.25, .5, fur, 50, 0, 360, .28, stagger=.12)
    k.ruff("Body", (0, -.05, 5.85), (.85, .75), 11, 1.0, .46, fur, 28, 16, 376, .28, stagger=.1)

    # Hands around a small captive eclipse.
    for side in (1, -1):
        k.tube("Body", [(side * .95, .35, 4.95), (side * 1.35, 1.05, 4.2), (side * .82, 1.72, 3.98)], [.24, .22, .17], ["night_light", "velvet"], 7)
        k.ring("Body", (side * 1.0, 1.5, 4.04), (side * -.6, .75, -.1), .2, .07, "silver", 8, 3)
        for z in (-.14, .08):
            k.tube("Body", [(side * .82, 1.72, 3.98), (side * .56, 1.98, 3.95 + z)], [.12, .04], ["velvet_light"], 4)
    k.ball("Body", (0, 1.98, 4.1), (.44, .44, .44), "disc", False, 10, 7)
    k.ring("Body", (0, 1.98, 4.1), (0, 1, .1), .52, .09, "glow_corona", 14, 4)
    k.pad("Body", (.12, 2.38, 4.24), (.2, 1, .2), .3, .3, .05, "glow_core", 8, 1)

    # Head.
    k.chunk("Body", (0, .3, 7.15), (1.62, 1.4, 1.36), "night_light", .86, n=16, k=9)
    k.chunk("Body", (0, .72, 6.98), (1.4, 1.12, 1.1), "face", .86, n=16, k=8, paint=lambda x, f, z: "face_shade" if z < -.6 else None)
    k.eyes("Body", (.72, 1.72, 7.02), (.28, 1, .02), .98, 1.3, iris="iris", glow="iris_low", e=.92, n=13, tilt=-.12, lid="velvet", lid_drop=.16, lid_tilt=.12)
    for side in (1, -1):
        for x, z in ((.52, .52), (.7, .26)):
            k.tube("Body", [(side * 1.16, 1.68, 7.12 + z * .6), (side * (1.16 + x), 1.5, 7.18 + z * 1.4)], [.09, .012], ["ink"], 4)
        k.pad("Body", (side * 1.14, 1.55, 6.38), (side * .55, 1, -.15), .5, .3, .08, "blush", 9, 1)
        k.gem("Body", (side * .22, 1.72, 7.98), .1, "glow_cyan")
    k.rope("Body", curve([(-.26, 1.8, 6.36), (0, 1.86, 6.26), (.3, 1.78, 6.4)], 2), .05, "mouth", 4)
    k.chunk("Body", (0, 1.82, 6.62), (.12, .1, .09), "blush", .9, n=6, k=4)
    # Forehead fur and crown.
    for x, tx, l in ((0, 0, .75), (.42, .62, .62), (-.42, -.62, .62), (.82, 1.2, .55), (-.82, -1.2, .55)):
        k.leaf("Body", (x, .95, 8.38 - .22 * abs(x)), (tx, 1.78 - .3 * abs(x), 8.3 - l * .75 - .1 * abs(x)), .3, (0, 1, .6), ("fluff", "fluff_mid", "fluff_shade"), .22)
    k.loft("Body", (0, .28, 8.18), [(0, 1.1, 1.0, "silver_dark"), (.12, 1.14, 1.04, "silver"), (.3, 1.06, .96, "silver_dark")], n=14)
    for i, (deg, h) in enumerate(((90, 1.35), (52, .95), (128, .95), (14, .7), (166, .7))):
        a = radians(deg)
        base = Vector((1.0 * cos(a), .28 + .92 * sin(a), 8.36))
        k.crystal("Body", base, base + Vector((.28 * cos(a), .1, h)), .4 if i else .5, ["silver_dark", "silver", "glow_cyan" if i == 0 else "glow_flare"], 5)

    # Feathered antennae.
    for side in (1, -1):
        stem = curve([(side * .62, .75, 8.4, .12), (side * 1.25, .95, 9.35, .11), (side * 2.25, 1.0, 9.85, .09), (side * 3.05, 1.05, 9.5, .03)], 3)
        k.tube("Body", [p[:3] for p in stem], [p[3] for p in stem], ["velvet_light"], 4)
        for i in range(2, len(stem) - 1):
            c = Vector(stem[i][:3])
            d = (Vector(stem[i + 1][:3]) - Vector(stem[i - 1][:3])).normalized()
            up = Vector((-d.z, 0, d.x))
            for w in (1, -1):
                k.leaf("Body", c, c + up * w * (.62 - .05 * abs(i - 4)) + d * .34, .12, (0, 1, 0), ("fluff_mid", "velvet_light", "velvet"), .08)

    # The eclipse behind her head: black disc, burning rim, long and short flares.
    c, tilt = Vector((0, -1.15, 8.05)), Vector((0, 1, .06))
    k.loft("Body", c, [(-.12, 2.05, 2.05, "disc"), (.12, 2.05, 2.05, "disc")], tilt, (0, 0, 1), 24)
    k.ring("Body", c, tilt, 2.12, .15, "glow_corona", 24, 5)
    k.ring("Body", c, tilt, 2.62, .045, "silver", 24, 3)
    for i in range(20):
        a = tau * i / 20 + pi / 2
        o = Vector((cos(a), 0, sin(a)))
        s = Vector((-sin(a), 0, cos(a)))
        l = (1.5, .55, .85, .55)[i % 4]
        k.slab("Body", [c + o * 2.18 - s * .2, c + o * (2.3 + l * .5) - s * .08, c + o * (2.25 + l), c + o * (2.3 + l * .4) + s * .12, c + o * 2.18 + s * .2], .12, "glow_corona" if i % 2 else "glow_flare", normal=(0, 1, 0))
    for i in range(8):
        a = tau * (i + .5) / 8
        k.star("Body", c + Vector((cos(a) * 1.5, -.16, sin(a) * 1.5)), (0, -1, 0), .2, "glow_flare", .06, 4, .36)
    eclipse(k, "Body", c + Vector((0, -.14, 0)), (0, -1, 0), .62)
    # Mantle seam and tufts down the spine.
    for i, z in enumerate((5.3, 4.6, 3.9)):
        k.leaf("Body", (0, -.95 - .08 * i, z + .3), (0, -1.75 + .1 * i, z - .75), .5 - .06 * i, (0, -1, .4), ("fluff", "fluff_mid", "fluff_shade"), .24)
