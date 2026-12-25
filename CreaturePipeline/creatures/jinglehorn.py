"""Jinglehorn, the lead reindeer. Christmas Rush.

Silver-grey coat, a thick cream mane, branching gold antlers hung with bells, a woven blanket and the famous lamp of a nose.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve

PALETTE = {
    "coat": "8d93ab", "coat_light": "b4b9cc", "coat_dark": "646a86", "sock": "3d4058", "hoof": "2a2738", "mane": "fff4e2", "mane_shade": "ddd2d6", "mane_dark": "b9b0c4",
    "ink": "221b2c", "white": "ffffff", "iris": "a4602a", "glint": "ffc873", "muzzle": "e9dfe2", "mouth": "5d3a4a", "blush": "ff9aa6", "ear": "f0b3b6",
    "gold": "ffc23a", "gold_light": "ffe68f", "gold_dark": "c8832b", "red": "d52c45", "red_dark": "98203f", "teal": "1f8f8c", "teal_light": "46c4b4", "cream": "fff0cf", "navy": "2b3568",
    "leather": "8a4a30", "glow_nose": "ff4444", "glow_nose_hot": "ff9c84",
}
PIVOTS = {"Leg_F_L": P(.95, 1.25, 3.1), "Leg_F_R": P(-.95, 1.25, 3.1), "Leg_B_L": P(1.0, -1.75, 3.1), "Leg_B_R": P(-1.0, -1.75, 3.1)}


def build(b):
    k = Kit(b)

    # Legs with dark socks, split hooves and a fluff of fur over each hoof.
    for bone, x, f, bend in (("Leg_F_L", .98, 1.25, .1), ("Leg_B_L", 1.05, -1.75, -.22)):
        k.tube(bone, [(x, f, 3.3), (x + .02, f + bend * .6, 2.4), (x + .02, f + bend, 1.55), (x + .02, f, .72), (x + .02, f + .04, .42)], [.66, .52, .4, .36, .4], ["coat", "coat", "sock", "sock"], 9, True)
        for o in (-.2, .2):
            k.chunk(bone, (x + .02 + o, f + .14, .24), (.23, .46, .25), "hoof", .6, n=8, k=5, pair=True)
        k.loft(bone, (x + .02, f + .04, .46), [(0, .5, .52, "mane_shade"), (.18, .52, .54, "mane"), (.5, .34, .35, "mane")], n=8, pair=True)

    # Body.
    k.chunk("Body", (0, -.25, 3.95), (1.55, 2.5, 1.45), "coat", .8, n=16, k=9, paint=lambda x, f, z: "coat_light" if z < -.5 else "coat_dark" if z > .72 else None)
    k.chunk("Body", (0, -1.7, 3.85), (1.6, 1.15, 1.35), "coat", .84, n=14, k=7)
    for i, (z, t, w) in enumerate(((4.5, .95, .34), (4.75, 1.15, .3), (4.85, .8, .24))):
        for side in ((0,) if i == 0 else (1, -1)):
            k.leaf("Body", (side * .15, -2.65, z - .1), (side * .42, -2.95 - .25 * t, z + t * .75), w, (0, -1, .5), ("mane", "mane_shade", "mane_dark"), .22)

    # Woven blanket: stepped diamonds in four colours, gold hems and tassels.
    A = [radians(-104 + 208 * i / 12) for i in range(13)]
    cloth = lambda a, f, up=.12: ((1.62 + up) * sin(a) * (1 + .03 * cos(a)), f, 3.92 + (1.52 + up) * cos(a) if abs(a) < pi / 2 else 3.92 + (1.52 + up) * cos(a) * 1.1)
    F = [.92 - .34 * j for j in range(8)]

    def weave(i, j, front):
        if i < 0:
            return "gold"
        if j in (0, 6) or i in (0, 11):
            return "gold"
        u, v = abs((i - 1) % 5 - 2), abs(j - 3)
        step = int(u + v)
        return ("cream", "red", "teal", "red_dark", "navy", "red", "cream")[min(6, step)]
    k.sheet("Body", [[cloth(a, f) for f in F] for a in A], .14, weave)
    for end in (0, 12):
        for j in range(8):
            x, f, z = cloth(A[end], F[j])
            k.tube("Body", [(x, f, z + .05), (x * 1.03, f, z - .42)], [.09, .06], ["red" if j % 2 else "cream"], 4)
    # Saddle pad and girth.
    k.chunk("Body", (0, -.3, 5.5), (.86, .82, .24), "leather", .75, n=12, k=5)
    k.chunk("Body", (0, .34, 5.68), (.5, .2, .24), "gold", .8, n=8, k=5)
    k.chunk("Body", (0, -1.0, 5.72), (.72, .2, .3), "gold", .8, n=8, k=5)
    k.loft("Body", (0, -.3, 3.92), [(-.17, 1.64, 1.55, "leather"), (.17, 1.64, 1.55, "leather")], (0, 1, 0), (0, 0, 1), 16)

    # Neck and the layered mane.
    k.tube("Body", [(0, 1.2, 4.2), (0, 1.95, 5.05), (0, 2.2, 5.95)], [1.25, 1.02, .9], ["coat", "coat"], 8)
    for r, count, length, width, c, start, end in (((1.18, 1.1), 11, 1.5, .52, (0, 1.62, 4.72), -35, 215), ((1.05, 1.02), 10, 1.3, .48, (0, 1.85, 5.25), -40, 220), ((.92, .92), 9, 1.05, .44, (0, 2.0, 5.75), -50, 230)):
        k.ruff("Body", c, r, count, length, width, (("mane", "mane_shade", "mane_dark"), ("mane", "mane", "mane_dark")), 62, start, end, .24, stagger=.12)
    for i in range(4):
        k.leaf("Body", (0, 1.55 - .34 * i, 6.5 - .42 * i), (0, .75 - .3 * i, 6.35 - .5 * i), .42, (0, -.4, 1), ("mane", "mane_shade", "mane_dark"), .22)

    # Head, muzzle and the lamp.
    k.chunk("Body", (0, 2.5, 6.85), (1.42, 1.45, 1.28), "coat", .82, n=14, k=8, paint=lambda x, f, z: "coat_light" if z < -.35 else None)
    k.tube("Body", [(0, 3.2, 6.6), (0, 4.0, 6.4), (0, 4.62, 6.32), (0, 4.95, 6.3)], [1.02, .88, .86, .56], ["coat_light", "muzzle", "muzzle"], 12)
    k.ball("Body", (0, 5.02, 6.72), (.5, .46, .46), "glow_nose", False, 10, 7)
    k.pad("Body", (-.16, 5.4, 6.92), (-.25, 1, .55), .24, .16, .05, "glow_nose_hot", 7, 1)
    k.rope("Body", curve([(-.62, 4.72, 6.02), (-.3, 5.05, 5.88), (0, 5.12, 6.02), (.3, 5.05, 5.88), (.74, 4.6, 6.14)], 2), .055, "mouth", 4)
    k.eyes("Body", (.96, 3.42, 7.18), (.72, 1, .1), .94, 1.14, iris="iris", glow="glint", e=.88, n=12, lid="coat_dark", lid_drop=.16, lid_tilt=.08)
    for side in (1, -1):
        for i in range(2):
            k.tube("Body", [(side * (1.42 + .1 * i), 3.02 - .1 * i, 7.5 - .2 * i), (side * (1.82 + .08 * i), 3.0 - .1 * i, 7.72 - .2 * i)], [.07, .015], ["ink"], 4)
        k.pad("Body", (side * 1.06, 3.75, 6.46), (side, .55, 0), .52, .36, .09, "blush", 10, 1)
        k.leaf("Body", (side * 1.25, 2.15, 7.3), (side * 2.6, 1.85, 7.28), .46, (0, 1, .35), ("coat_light", "coat", "coat_dark"), .3, droop=-.05)
        k.leaf("Body", (side * 1.4, 2.36, 7.32), (side * 2.36, 2.06, 7.31), .26, (0, 1, .35), ("ear", "ear", "ear"), .12)
    for x, tx, l in ((0, .1, .95), (.3, .55, .75), (-.3, -.5, .72)):
        k.leaf("Body", (x, 2.7, 8.02), (tx, 3.5, 8.0 + .1 * l), .3, (0, .2, 1), ("mane", "mane_shade", "mane_dark"), .22)

    # Bridle with small bells.
    k.loft("Body", (0, 4.1, 6.4), [(-.09, .96, .94, "red"), (.09, .94, .92, "red")], (0, 1, -.05), (0, 0, 1), 14)
    for side in (1, -1):
        k.tube("Body", [(side * .96, 4.05, 6.45), (side * 1.2, 3.2, 6.3), (side * 1.32, 2.4, 6.2)], [.08, .08, .08], ["red"], 4)
        k.ball("Body", (side * .98, 4.1, 6.4), (.15, .17, .17), "gold", False, 7, 5)

    # Antlers: forward brow tines, a sweeping beam and a fan of points, all gold with darker collars.
    for side in (1, -1):
        beam = curve([(side * .55, 2.2, 7.9, .27), (side * .95, 1.75, 8.6, .25), (side * 1.85, 1.3, 9.1, .23), (side * 2.75, 1.25, 9.85, .19), (side * 2.95, 1.55, 10.85, .05)], 2)
        k.tube("Body", [p[:3] for p in beam], [p[3] for p in beam], ["gold", "gold", "gold_light"], 6)
        k.loft("Body", (side * .55, 2.2, 7.82), [(0, .38, .38, "gold_dark"), (.2, .34, .34, "gold_dark")], (side * .4, -.3, 1), (0, 1, 0), 8)
        for a, m, c, w in (((.8, 1.92, 8.35), (.95, 2.65, 8.62), (.82, 3.05, 9.15), .17), ((1.35, 1.5, 8.88), (1.2, 1.45, 9.6), (1.42, 1.6, 10.25), .17), ((2.05, 1.27, 9.22), (1.98, 1.25, 10.0), (2.2, 1.4, 10.75), .17),
                           ((2.62, 1.24, 9.68), (3.2, 1.05, 9.95), (3.62, 1.1, 10.45), .15)):
            k.tube("Body", [(side * a[0], *a[1:]), (side * m[0], *m[1:]), (side * c[0], *c[1:])], [w, w * .8, .03], ["gold", "gold_light"], 5)
        k.tube("Body", [(side * 2.05, 1.27, 9.1), (side * 2.05, 1.3, 8.72)], [.035, .035], ["red"], 3)
        k.bell("Body", (side * 2.05, 1.3, 8.4), .27, "gold", "gold_light", "ink")
        k.tube("Body", [(side * 3.02, 1.15, 9.8), (side * 3.05, 1.2, 9.32)], [.035, .035], ["teal"], 3)
        k.ball("Body", (side * 3.05, 1.2, 9.1), (.25, .25, .25), "red", False, 8, 6)

    # Harness bells across the chest and one large bell in the mane.
    k.bow("Body", (0, 3.0, 5.1), (0, 1, .3), .78, "red", "red_dark", "gold")
    k.bell("Body", (0, 3.12, 4.42), .5, "gold", "gold_light", "ink")
