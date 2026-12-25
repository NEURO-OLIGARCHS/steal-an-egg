"""Krampling, the horned spirit of midwinter. Rarest species of the Christmas Rush.

A young goat king: ringed ibex horns with frost growing on them, a fur-collared cloak, chains of bells and an ice lantern on a crook.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve, skin

PALETTE = {
    "coat": "3a3f66", "coat_light": "566094", "coat_dark": "252845", "muzzle": "8f9cc9", "muzzle_light": "bcc8ea", "ink": "15142a", "white": "ffffff",
    "fur": "eef5ff", "fur_mid": "c3d5f0", "fur_shade": "8fa8d6", "cloak": "8e1f3d", "cloak_light": "b8324c", "cloak_dark": "5a1230", "trim": "ffc64a", "trim_dark": "b97a2c", "trim_light": "ffeaa3",
    "horn": "463650", "horn_light": "7d6480", "horn_dark": "2c2138", "hoof": "1f1a30", "iris": "3fb4ff", "ice": "8be3ff", "ice_light": "d3f7ff", "ice_dark": "3b95e0",
    "wood": "6b4a3e", "wood_dark": "4a312f", "mouth": "2a1530", "blush": "7f86d6", "glow_ice": "8df1ff", "glow_core": "e6ffff", "glow_eye": "7fe9ff",
}
PIVOTS = {"Leg_F_L": P(.85, 0, 2.6), "Leg_F_R": P(-.85, 0, 2.6)}


def build(b):
    k = Kit(b)

    # Goat legs: shaggy thighs, bent hocks, cloven hooves and bell anklets.
    k.chunk("Leg_F_L", (.88, .05, 2.3), (.76, .86, .92), "coat", .8, n=11, k=6, pair=True)
    k.tube("Leg_F_L", [(.9, -.1, 1.75), (.94, -.32, 1.2), (.96, .02, .58), (.96, .08, .36)], [.52, .36, .32, .4], ["coat", "coat_dark", "coat_dark"], 8, True)
    for i in range(7):
        a = tau * i / 7
        k.leaf("Leg_F_L", (.9 + .52 * cos(a), -.02 + .56 * sin(a), 1.95), (.92 + .82 * cos(a), -.1 + .86 * sin(a), 1.02), .34, (cos(a), sin(a), .4), ("coat_light", "coat", "coat_dark"), .2, True)
    for o in (-.21, .21):
        k.chunk("Leg_F_L", (.96 + o, .24, .27), (.24, .52, .28), "hoof", .62, n=8, k=5, pair=True)
    k.ring("Leg_F_L", (.96, .02, .7), (0, 0, 1), .4, .09, "trim", 10, 4, True)
    k.ball("Leg_F_L", (.96, .5, .62), (.17, .17, .17), "trim_light", True, 7, 5)

    # Torso with a pale chest and a girdle.
    k.chunk("Body", (0, 0, 3.55), (1.42, 1.15, 1.5), "coat", .8, n=14, k=8)
    k.loft("Body", (0, 0, 2.62), [(0, 1.38, 1.18, "wood_dark"), (.34, 1.42, 1.22, "wood_dark")], n=14)
    k.jewel("Body", (0, 1.16, 2.8), (0, 1, 0), .34, "ice", "trim", n=6)
    for x, z, l in ((0, 4.5, 1.15), (.46, 4.42, .95), (-.46, 4.42, .95), (.24, 3.75, .95), (-.24, 3.75, .95)):
        k.leaf("Body", (x, 1.0, z), (x * 1.1, 1.24, z - l), .36, (x * .3, 1, .15), ("fur", "fur_mid", "fur_shade"), .24)

    # Cloak: a heavy bell that falls from the shoulders, open at the front, hemmed with gold and fur.
    A = [radians(-62 + 304 * i / 16 + 180) for i in range(17)]
    H = [4.95, 4.0, 2.9, 1.75, .85]
    R = [(1.35, 1.12), (1.95, 1.6), (2.25, 1.95), (2.5, 2.25), (2.72, 2.5)]

    def fold(i, j):
        a = radians(118 + 304 * i / 16)
        r = R[j]
        wave = 1 + (.07 * (j / 4)) * (1 if i % 2 else -1)
        return (r[0] * cos(a) * wave, r[1] * sin(a) * wave - .1 - .12 * j, H[j] + (.12 * (1 if i % 2 else -1) if j == 4 else 0))
    grid = [[fold(i, j) for j in range(5)] for i in range(17)]
    k.sheet("Body", grid, .2, lambda i, j, front: "cloak_dark" if i < 0 or not front else "cloak_light" if i % 2 else "cloak")
    hem = [Vector(fold(i, 4)) + Vector((0, 0, .02)) for i in range(17)]
    k.tube("Body", hem, [.3 if i % 2 else .24 for i in range(17)], ["fur", "fur_mid"], 6)
    for i in (0, 16):
        k.tube("Body", [Vector(fold(i, j)) for j in range(5)], [.12] * 5, ["trim"], 5)
    # Embroidered snow crystal and a gold band on the back.
    k.tube("Body", [Vector(fold(i, 3)) + Vector((fold(i, 3)[0], fold(i, 3)[1], 0)).normalized() * .1 for i in range(1, 16)], [.07] * 15, ["trim_dark", "trim"], 4)
    with k.at((0, -2.52, 2.72), (-21, 0, 0)):
        for r in range(6):
            t = tau * r / 6 + pi / 6
            d = lambda q, w=0: (cos(t + w) * q, 0, sin(t + w) * q)
            k.tube("Body", [d(.1), d(.88)], [.08, .06], ["trim"], 4)
            for w in (.42, -.42):
                k.tube("Body", [d(.5), d(.84, w)], [.06, .04], ["trim_light"], 3)
        k.jewel("Body", (0, 0, 0), (0, -1, 0), .24, "ice", "trim", n=6)

    # Fur mantle in two tiers over the shoulders.
    k.chunk("Body", (0, -.12, 4.85), (1.72, 1.45, .62), "fur_mid", .85, n=14, k=6)
    for r, count, length, width, z, drop, off in (((1.62, 1.35), 15, 1.15, .5, 4.75, 58, 0), ((1.2, 1.02), 12, 1.0, .46, 5.2, 42, 15)):
        k.ruff("Body", (0, -.12, z), r, count, length, width, (("fur", "fur_mid", "fur_shade"), ("fur", "fur", "fur_shade"), ("fur_mid", "fur_shade", "fur_shade")), drop, off, 360 + off, .3, stagger=.1)

    # Chain of sleigh bells across the chest.
    chain = [Vector((1.15 * cos(radians(t)), 1.62 + .34 * sin(radians(-t)) * -1 * .6, 4.55 + 1.0 * sin(radians(t)))) for t in range(200, 341, 14)]
    k.tube("Body", chain, [.07] * len(chain), ["trim_dark", "trim"], 4)
    for i in (1, 3, 5, 7, 9):
        p = chain[i]
        k.bell("Body", (p.x, p.y + .1, p.z - .24), .25 if i != 5 else .34, "trim", "trim_light", "ink")

    # Head.
    k.chunk("Body", (0, .5, 6.75), (1.5, 1.42, 1.3), "coat", .82, n=16, k=8, paint=lambda x, f, z: "coat_light" if z > .55 else None)
    k.tube("Body", [(0, 1.35, 6.5), (0, 2.2, 6.22), (0, 2.8, 6.02), (0, 3.08, 5.98)], [.94, .8, .72, .46], ["coat_light", "muzzle", "muzzle_light"], 11)
    k.chunk("Body", (0, 2.98, 6.3), (.46, .3, .26), "ink", .75, n=10, k=5)
    k.pad("Body", (-.14, 3.22, 6.42), (-.1, 1, .5), .26, .12, .04, "muzzle_light", 6, 1)
    k.rope("Body", curve([(-.62, 2.6, 5.82), (-.3, 2.98, 5.66), (0, 3.06, 5.78), (.3, 2.98, 5.66), (.7, 2.5, 5.92)], 2), .06, "mouth", 4)
    for side in (1, -1):
        k.tube("Body", [(side * .36, 2.92, 5.68), (side * .36, 2.96, 5.38)], [.09, .015], ["fur"], 4)
    k.eyes("Body", (.86, 1.6, 7.0), (.5, 1, .06), 1.0, .98, rim="ink", white="iris", iris="glow_eye", glow=None, pupil="ink", e=.86, n=12, pw=.62, ph=.3, iw=.8, ih=.8, lid="coat_dark", lid_drop=.24, lid_tilt=.3, tilt=.06)
    for side in (1, -1):
        k.tube("Body", curve([(side * .34, 2.02, 7.32), (side * .95, 1.86, 7.62), (side * 1.62, 1.3, 7.98)], 2), [.12, .19, .2, .14, .03], ["fur", "fur_mid"], 5)
        k.leaf("Body", (side * 1.3, .4, 7.0), (side * 2.75, .15, 6.6), .44, (0, 1, .4), ("coat_light", "coat", "coat_dark"), .28)
        k.leaf("Body", (side * 1.45, .62, 7.0), (side * 2.45, .4, 6.68), .22, (0, 1, .4), ("muzzle_light", "muzzle", "muzzle"), .12)
        k.ring("Body", (side * 2.38, .26, 6.62), (.3, 1, 0), .24, .06, "trim", 9, 4)
        # Cheek fur.
        for i, (dx, dz) in enumerate(((.62, -.62), (.8, -.15))):
            k.leaf("Body", (side * 1.15, 1.0, 6.3 + .25 * i), (side * (1.2 + dx), .9, 6.2 + .25 * i + dz), .3, (side * .3, 1, .2), ("fur", "fur_mid", "fur_shade"), .2)
    # Beard and forelock.
    for x, l, tx in ((0, 1.5, 0), (.28, 1.15, .4), (-.28, 1.15, -.4)):
        k.leaf("Body", (x, 2.55, 5.6), (tx, 2.72, 5.62 - l), .26, (x, 1, .1), ("fur", "fur_mid", "fur_shade"), .22)
    for x, tx, l in ((0, .12, 1.0), (.36, .72, .8), (-.36, -.62, .85)):
        k.leaf("Body", (x, .95, 7.85), (tx, 2.05, 7.95 - .1 * l), .32, (0, .3, 1), ("fur", "fur_mid", "fur_shade"), .24)

    # Crown of ice between the horns.
    k.loft("Body", (0, .45, 7.78), [(0, 1.05, .98, "trim"), (.2, 1.08, 1.0, "trim"), (.3, .98, .9, "trim_dark")], n=14)
    for x, f, h, w in ((0, 1.3, 1.3, .46), (.52, 1.18, .85, .36), (-.52, 1.18, .85, .36)):
        k.crystal("Body", (x, f, 7.9), (x * 1.35, f + .12, 7.9 + h), w, ["ice_dark", "ice", "glow_ice" if x == 0 else "ice_light"], 5)

    # Horns: thick ridged sweeps that rise, swing out and hook forward again.
    for side in (1, -1):
        path = curve([(side * .72, .3, 7.75, .52), (side * 1.12, -.35, 8.75, .5), (side * 2.0, -.95, 9.75, .43), (side * 3.15, -.85, 10.15, .34), (side * 3.75, -.05, 9.75, .24), (side * 3.62, .65, 9.15, .05)], 2)
        n = len(path)
        k.tube("Body", [p[:3] for p in path], [p[3] * (1.12 if i % 2 else .94) if i < n - 2 else p[3] for i, p in enumerate(path)], ["horn", "horn_light", "horn", "horn_dark"], 7)
        for i in (1, 4, 7):
            d = Vector(path[i + 1][:3]) - Vector(path[i - 1][:3])
            k.ring("Body", path[i][:3], d, path[i][3] * 1.05, .1, "trim", 10, 4, up=(0, 1, .01))
        for i, l, w in ((2, .6, .26), (3, .85, .32), (5, .85, .32), (6, .55, .24)):
            c = Vector(path[i][:3])
            up = Vector((side * .25 * (1 if i % 2 else -1), .1, 1)).normalized()
            k.crystal("Body", c + up * path[i][3] * .5, c + up * (path[i][3] * .8 + l), w, ["ice_dark", "ice", "ice_light"], 5)
        k.tube("Body", [(side * 3.28, -.75, 9.85), (side * 3.28, -.72, 9.38)], [.035, .035], ["trim_dark"], 3)
        k.bell("Body", (side * 3.28, -.72, 9.08), .26, "trim", "trim_light", "ink")

    # Right arm keeps to the cloak, left arm carries the crook with the lantern.
    k.tube("Body", [(-1.45, .5, 4.6), (-1.75, 1.2, 3.75), (-1.3, 1.75, 3.35)], [.46, .42, .36], ["coat", "coat_light"], 8)
    k.chunk("Body", (-1.15, 1.9, 3.28), (.4, .38, .34), "coat_dark", .8, n=8, k=5)
    k.tube("Body", [(1.5, .5, 4.6), (2.15, 1.25, 4.0), (2.5, 1.9, 4.05)], [.46, .42, .36], ["coat", "coat_light"], 8)
    k.ring("Body", (2.3, 1.55, 4.02), (.4, .8, .05), .4, .12, "fur", 9, 5)
    k.chunk("Body", (2.62, 2.05, 4.1), (.42, .42, .42), "coat_dark", .8, n=9, k=6)
    crook = curve([(2.62, 2.05, .12, .17), (2.56, 2.1, 2.2, .16), (2.68, 2.05, 4.4, .17), (2.62, 2.1, 6.4, .17), (2.95, 2.2, 7.35, .18), (3.75, 2.35, 7.5, .16), (4.15, 2.4, 6.95, .13), (3.9, 2.38, 6.62, .06)], 2)
    k.tube("Body", [p[:3] for p in crook], [p[3] for p in crook], ["wood", "wood_dark"], 7)
    for z in (3.62, 4.6):
        k.loft("Body", (2.62, 2.07, z), [(0, .23, .23, "trim"), (.16, .23, .23, "trim")], n=8)
    k.crystal("Body", (2.7, 2.1, 6.9), (2.3, 2.0, 7.9), .32, ["ice_dark", "ice", "ice_light"], 5)
    # Lantern.
    x, f, z = 3.92, 2.38, 5.35
    k.ring("Body", (x, f, 6.52), (0, 1, 0), .15, .045, "trim_dark", 8, 3)
    k.loft("Body", (x, f, z), [(.62, .62, .62, "trim_dark"), (.72, .62, .62, "trim"), (.95, .34, .34, "trim"), (1.05, .12, .12, "trim_light")], n=6)
    k.loft("Body", (x, f, z), [(-.76, .3, .3, "trim_dark"), (-.6, .58, .58, "trim_dark"), (-.46, .58, .58, "trim")], n=6)
    for i in range(6):
        a = tau * i / 6
        k.tube("Body", [(x + .5 * cos(a), f + .5 * sin(a), z - .5), (x + .5 * cos(a), f + .5 * sin(a), z + .66)], [.05, .05], ["trim"], 4)
    k.crystal("Body", (x, f, z - .48), (x, f, z + .62), .74, ["glow_ice", "glow_ice", "glow_core"], 6)
    for a in (40, 160, 280):
        dx, df = .26 * cos(radians(a)), .26 * sin(radians(a))
        k.crystal("Body", (x + dx, f + df, z - .5), (x + dx * 1.5, f + df * 1.5, z + .14), .28, ["glow_ice"], 5)
    k.ball("Body", (x, f, z - .92), (.13, .13, .16), "ice", False, 6, 4)
