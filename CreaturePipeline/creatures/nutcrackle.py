"""Nutcrackle, a squirrel on parade duty as a nutcracker guard. Christmas Rush.

Tall shako, fringed epaulettes, a hinged wooden jaw and a tail bigger than the rest of the soldier.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve, skin

PALETTE = {
    "fur": "d9682c", "fur_light": "f28d45", "fur_dark": "a8451d", "cream": "ffe3b8", "cream_shade": "eec48e", "ink": "261522", "white": "ffffff",
    "iris": "2f9e6e", "glint": "8ff0b8", "nose": "4a2028", "blush": "ff7f6c", "beard": "fdf6ec", "beard_shade": "dcd3dc",
    "coat": "2a55c8", "coat_light": "4a7cf0", "coat_dark": "1c3789", "sash": "f7f1e6", "trouser": "f1e7da", "boot": "2b2436", "boot_light": "4d4360",
    "gold": "ffc43d", "gold_light": "ffe58c", "gold_dark": "c67f27", "red": "e8344a", "red_dark": "a81f3c", "hat": "2d2540", "hat_light": "473c62",
    "wood": "b06a3a", "wood_dark": "7c4526", "tooth": "fff8e6", "nut": "c98a4e", "nut_dark": "8d5629", "mouth": "4b1626",
}
PIVOTS = {"Leg_F_L": P(.72, 0, 1.75), "Leg_F_R": P(-.72, 0, 1.75), "Wing_L": P(1.45, .05, 3.95), "Wing_R": P(-1.45, .05, 3.95)}


def build(b):
    k = Kit(b)

    # Parade boots and trousers with a red stripe.
    k.chunk("Leg_F_L", (.76, .02, 1.45), (.58, .62, .62), "trouser", .7, n=10, k=5, pair=True)
    k.box("Leg_F_L", (1.33, .02, 1.42), (.1, .3, .8), "red", 0, pair=True)
    k.chunk("Leg_F_L", (.8, .08, .72), (.62, .72, .62), "boot", .66, n=10, k=5, pair=True)
    k.chunk("Leg_F_L", (.82, .52, .34), (.66, .98, .36), "boot", .66, n=12, k=5, pair=True, paint=lambda x, f, z: "boot_light" if z > .3 else None)
    k.ring("Leg_F_L", (.8, .06, 1.16), (0, 0, 1), .62, .1, "gold", 10, 4, pair=True)

    # Coat: barrel chest, tails, cross belts and frogging.
    k.chunk("Body", (0, 0, 3.05), (1.5, 1.18, 1.42), "coat", .72, n=16, k=8, paint=lambda x, f, z: "coat_dark" if z < -.7 else None)
    k.loft("Body", (0, 0, 1.72), [(0, 1.62, 1.34, "gold"), (.16, 1.64, 1.36, "gold"), (.2, 1.56, 1.28, "coat_dark"), (.62, 1.48, 1.18, "coat")], n=16)
    chest, spine = [skin((0, 0, 3.05), (1.5, 1.18, 1.42), .72, front=q) for q in (1, -1)]
    for side in (1, -1):
        belt = [(side * (.16 + .29 * i), 4.12 - .42 * i) for i in range(5)]
        k.strap("Body", chest, belt, .36, "sash")
        k.strap("Body", spine, belt, .36, "sash", front=-1)
        k.slab("Body", [(side * .16, -1.22, 2.1), (side * 1.3, -1.02, 2.1), (side * 1.12, -1.5, .78), (side * .5, -1.62, .62)], .2, "coat_light", "gold", normal=(0, -1, .3))
    k.slab("Body", [(.36, 1.32, 3.26), (0, 1.36, 3.62), (-.36, 1.32, 3.26), (0, 1.36, 2.9)], .2, "gold", "gold_dark", normal=(0, 1, 0), bulge=.14)
    k.loft("Body", (0, 0, 2.18), [(0, 1.5, 1.2, "boot"), (.3, 1.54, 1.24, "boot")], n=16)
    k.box("Body", (0, 1.28, 2.33), (.5, .16, .42), "gold", 0)
    k.box("Body", (0, 1.34, 2.33), (.26, .14, .2), "boot", 0)
    k.loft("Body", (0, 0, 4.05), [(0, 1.02, .92, "gold"), (.2, 1.1, 1.0, "gold"), (.42, 1.02, .94, "red")], n=14)

    # Epaulettes and arms. The left paw holds a prize nut, the right one a candy-striped baton.
    for bone, side in (("Wing_L", 1), ("Wing_R", -1)):
        k.chunk(bone, (side * 1.62, .05, 4.12), (.62, .62, .24), "gold", .8, n=12, k=5, rot=(0, side * 18, 0))
        k.pad(bone, (side * 1.64, .05, 4.32), (side * .3, 0, 1), .62, .62, .1, "gold_light", 8, 1)
        for i in range(8):
            a = radians(-105 + 30 * i)
            x, f = side * (1.66 + .5 * cos(a)), .05 + .58 * sin(a)
            k.tube(bone, [(x, f, 4.02 - .14 * cos(a)), (x + side * .06 * cos(a), f, 3.62 - .12 * cos(a))], [.1, .075], ["gold_dark" if i % 2 else "gold"], 4)
        elbow = (side * 2.12, .3, 3.0)
        hand = (side * 1.78, 1.2, 2.92)
        k.tube(bone, [(side * 1.6, .05, 3.85), elbow, (side * 1.96, .74, 2.94)], [.46, .44, .42], ["coat", "coat_light"], 9)
        k.tube(bone, [(side * 2.02, .58, 2.96), (side * 1.92, .86, 2.94)], [.52, .5], ["red"], 9)
        k.chunk(bone, hand, (.44, .44, .4), "cream", .85, n=9, k=6)
        k.ball(bone, (side * 2.4, .7, 3.1), (.1, .1, .1), "gold", False, 6, 4)
    k.chunk("Wing_L", (1.62, 1.72, 3.1), (.6, .56, .6), "nut", .88, n=12, k=7)
    k.chunk("Wing_L", (1.62, 1.72, 3.5), (.62, .58, .3), "nut_dark", .85, n=12, k=5)
    k.tube("Wing_L", [(1.62, 1.72, 3.72), (1.72, 1.74, 4.02)], [.12, .08], ["nut_dark"], 5)
    k.spiral("Wing_R", [(-1.72, 1.36, 1.35 + .4 * i) for i in range(9)], [.13] * 9, ["red", "white"], 6, 1)
    k.ball("Wing_R", (-1.72, 1.36, 4.82), (.34, .34, .34), "gold", False, 10, 6)
    k.ball("Wing_R", (-1.72, 1.36, 1.25), (.2, .2, .2), "gold_dark", False, 7, 5)

    # Head with cream cheeks.
    k.chunk("Body", (0, .15, 5.95), (2.02, 1.72, 1.58), "fur", .78, n=16, k=8, paint=lambda x, f, z: "fur_light" if z > .35 else None)
    k.chunk("Body", (1.12, 1.12, 5.42), (.92, .8, .72), "cream", .82, n=10, k=6, pair=True)
    for side in (1, -1):
        k.leaf("Body", (side * 1.75, .7, 5.55), (side * 2.75, .3, 5.05), .42, (0, 1, .3), ("cream", "cream_shade", "cream_shade"), .28)
        k.leaf("Body", (side * 1.8, .6, 5.9), (side * 2.82, .1, 5.72), .36, (0, 1, .3), ("fur_light", "fur", "fur_dark"), .28)
        k.pad("Body", (side * 1.56, 1.76, 5.52), (side * .5, 1, 0), .56, .38, .09, "blush", 10, 1)
    k.chunk("Body", (0, 1.72, 5.72), (.72, .44, .42), "cream", .85, n=12, k=6)
    k.chunk("Body", (0, 2.14, 5.92), (.3, .22, .22), "nose", .75, n=8, k=5)
    k.eyes("Body", (.86, 1.72, 6.42), (.18, 1, .06), .94, 1.12, iris="iris", glow="glint", e=.86, n=12)
    for side in (1, -1):
        k.tube("Body", [(side * .38, 1.98, 7.02), (side * .9, 2.02, 7.2), (side * 1.44, 1.78, 6.98)], [.08, .17, .06], ["beard"], 5)
        # Waxed moustache.
        k.tube("Body", curve([(side * .08, 2.12, 5.56), (side * .56, 2.1, 5.42), (side * 1.05, 1.98, 5.5), (side * 1.36, 1.86, 5.84)], 2), [.13, .2, .21, .19, .15, .1, .02], ["beard"], 6)

    # The nutcracker jaw: square teeth above, a hinged wooden chin below and a beard under it.
    k.box("Body", (0, 1.62, 5.02), (1.34, .8, .62), "mouth", .08)
    for i in range(4):
        k.box("Body", (-.45 + .3 * i, 2.0, 5.2), (.27, .16, .3), "tooth", 0, jitter=.04)
        k.box("Body", (-.45 + .3 * i, 2.0, 4.84), (.27, .16, .24), "tooth", 0, jitter=.04)
    k.box("Body", (0, 1.6, 4.58), (1.52, .96, .36), "wood", .09)
    for side in (1, -1):
        k.box("Body", (side * .82, 1.62, 4.92), (.2, .84, 1.0), "wood", .06)
        k.pad("Body", (side * .92, 1.72, 5.18), (side, 0, 0), .32, .32, .09, "gold", 8, 1)
    for x, length, tone in ((0, 1.16, 0), (.42, .96, 1), (-.42, .96, 1), (.76, .7, 0), (-.76, .7, 0)):
        k.leaf("Body", (x, 1.96, 4.62), (x * 1.15, 1.92, 4.56 - length), .3, (x * .3, 1, .1), ("beard", "beard_shade", "beard_shade"), .22)

    # Ears stand on both sides of the shako.
    for side in (1, -1):
        k.leaf("Body", (side * 1.5, .2, 6.95), (side * 2.02, -.1, 8.72), .56, (side * .2, 1, 0), ("fur_light", "fur", "fur_dark"), .4)
        k.leaf("Body", (side * 1.56, .52, 7.05), (side * 1.94, .2, 8.2), .3, (side * .2, 1, 0), ("cream", "cream_shade", "cream_shade"), .12)
        k.tube("Body", [(side * 2.0, -.08, 8.55), (side * 2.12, -.16, 9.05)], [.13, .015], ["fur_dark"], 5)

    # Shako: visor, chain, badge and a feather plume.
    with k.at((0, .1, 7.18), (-5, 0, 0)):
        k.loft("Body", (0, 0, 0), [(0, 1.42, 1.32, "gold"), (.24, 1.44, 1.34, "gold"), (.3, 1.34, 1.24, "hat"), (1.0, 1.3, 1.2, "hat"), (1.75, 1.42, 1.32, "hat"), (1.82, 1.52, 1.42, "red"), (2.12, 1.54, 1.44, "red"),
                                  (2.2, 1.4, 1.3, "gold"), (2.3, .3, .3, "hat_light")], n=16)
        k.slab("Body", [(-1.2, .92, .06), (-.72, 1.78, -.06), (0, 2.02, -.1), (.72, 1.78, -.06), (1.2, .92, .06)], .16, "boot_light", "gold", normal=(0, .2, 1))
        k.star("Body", (0, 1.36, 1.08), (0, 1, 0), .52, "gold", .14, 8, .62, "gold_dark")
        k.jewel("Body", (0, 1.52, 1.08), (0, 1, 0), .2, "red", "gold_light", n=6)
        for side in (1, -1):
            k.rope("Body", curve([(side * 1.36, .5, 1.6), (side * .95, 1.12, 1.08), (side * .42, 1.42, .98)], 2), .07, "gold_light", 4)
        k.ball("Body", (0, 1.2, 2.18), (.26, .26, .26), "gold", False, 8, 5)
        for i, (x, z) in enumerate(((0, 1.3), (.26, 1.05), (-.26, 1.05))):
            k.leaf("Body", (x * .3, 1.16 - .1 * i, 2.2), (x * 1.6, .9 - .1 * i, 2.3 + z), .3, (0, 1, .2), ("red", "red_dark", "red_dark") if i else ("white", "beard_shade", "beard_shade"), .22)

    # The lever that works the jaw, polished by many paws.
    k.tube("Body", curve([(0, -1.35, 6.7), (0, -2.0, 6.75), (0, -2.35, 6.2), (0, -2.3, 5.35)], 2), [.24, .22, .21, .2, .19, .2, .28], ["wood", "wood", "wood_dark"], 7)
    k.ball("Body", (0, -2.3, 5.2), (.36, .36, .36), "gold", False, 9, 6)
    k.pad("Body", (0, -1.52, 6.7), (0, -1, 0), .8, .8, .14, "gold_dark", 8, 1)

    # Enormous tail: one S-curve with a pale stripe, broad enough to frame the guard from the front.
    path = curve([(.1, -1.0, 2.05, .5), (.5, -2.1, 1.75, .85), (1.35, -3.1, 2.5, 1.2), (1.75, -3.35, 4.1, 1.42), (1.55, -2.85, 5.75, 1.45), (1.75, -2.75, 7.2, 1.25), (2.5, -3.2, 8.1, .85), (3.2, -3.5, 7.95, .4)], 2)
    k.tube("Body", [p[:3] for p in path], [p[3] for p in path], ["fur", "fur_light", "fur", "fur_dark"], 10)
    for i, (u, w) in enumerate(((3, .6), (5, .75), (7, .8), (9, .72), (11, .55))):
        c, d = Vector(path[u][:3]), (Vector(path[min(u + 1, len(path) - 1)][:3]) - Vector(path[u - 1][:3])).normalized()
        back = Vector((.25, -1, 0))
        back = (back - d * back.dot(d)).normalized()
        base = c + back * path[u][3] * .8 - d * .5
        k.leaf("Body", base, base + d * 1.7 + back * .45, w, back, ("cream", "cream_shade", "fur_dark"), .3)
        for side in (1, -1):
            s = d.cross(back) * side
            q = c + s * path[u][3] * .78 - d * .3
            k.leaf("Body", q, q + d * 1.25 + s * .62, w * .6, s, ("fur_light", "fur", "fur_dark"), .3)
