"""Capcub, an original Oasis capybara fresh from the hot spring: lily pad, yuzu and a striped towel."""
import math

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "coat": "b5703c", "coat_light": "d6924e", "coat_dark": "8d4d2b", "coat_deep": "613528", "muzzle": "9a5b35", "muzzle_light": "c68350",
    "nose": "472834", "ink": "2a1a28", "white": "fff8ec", "iris": "3a2230", "iris_light": "8a5236", "spark": "ffffff", "mouth": "4a2230",
    "blush": "ef8d74", "nail": "4b2c34", "tooth": "fff1d6",
    "pad": "3fb06b", "pad_light": "6fd487", "pad_dark": "26805a", "yuzu": "ffc62e", "yuzu_light": "ffe06a", "yuzu_dark": "eb9d1c", "leaf": "7adf7a",
    "towel": "2cc4c0", "towel_white": "f4fffb", "towel_dark": "168c94", "lotus": "ff86c0", "lotus_light": "ffc3e0", "gold": "ffd257",
}
PIVOTS = {"Leg_F_L": P(1.05, 1.0, 1.5), "Leg_F_R": P(-1.05, 1.0, 1.5), "Leg_B_L": P(1.1, -1.85, 1.5), "Leg_B_R": P(-1.1, -1.85, 1.5)}


def build(b):
    k = Kit(b)
    for leg, f in (("Leg_F_L", 1.0), ("Leg_B_L", -1.85)):
        x = PIVOTS[leg].x
        k.soft(leg, (x, f, 1.0), (.6, .68, .95), "coat_dark", 3.2, 3, pair=True)
        k.soft(leg, (x + .03, f + .22, .26), (.6, .78, .27), "coat_deep", 3.4, 2, pair=True)
        for i in range(3):
            k.soft(leg, (x - .33 + i * .34, f + .95, .17), (.15, .2, .16), "nail", 3, 2, pair=True)

    # Loaf body with a pale belly line and a brushed coat.
    k.soft("Body", (0, -.5, 2.75), (1.85, 2.65, 1.72), "coat", 3.6, 5, warp=lambda x, f, z: (x * (1 - .06 * f), f, z * (1 - .05 * f)),
           paint=lambda x, f, z: "coat_light" if z > .8 else "coat_dark" if z < -.72 else None)
    k.soft("Body", (0, -3.1, 2.7), (.42, .3, .4), "coat_dark", 2.6, 2)

    # Brick-shaped head: deep square muzzle, sleepy lids and a content smile.
    k.soft("Body", (0, 1.95, 4.5), (1.55, 1.5, 1.5), "coat", 3.8, 5, paint=lambda x, f, z: "coat_light" if z > .8 else None)
    k.soft("Body", (0, 3.1, 4.0), (1.18, 1.1, 1.02), "muzzle_light", 4, 4, warp=lambda x, f, z: (x * (1 - .06 * f), f, z * (1 - .05 * f)),
           paint=lambda x, f, z: "muzzle" if z > .8 else None)
    k.soft("Body", (0, 4.08, 4.6), (.74, .2, .36), "nose", 3.4, 3)
    k.disc("Body", (.32, 4.24, 4.58), (.3, 1, 0), .13, .18, "ink", .04, 6, pair=True, plain=True)
    k.bx("Body", (0, 4.24, 4.84), (.5, .08, .1), "coat_dark", .03)
    k.crease("Body", [(0, 4.2, 4.3), (0, 4.2, 3.78)], .06, "mouth", .02, ends=1)
    k.crease("Body", [(-1.0, 3.8, 3.92), (-.55, 4.15, 3.58), (0, 4.2, 3.76), (.55, 4.15, 3.58), (1.0, 3.8, 3.92)], .065, "mouth", .02)
    k.bx("Body", (0, 4.14, 3.5), (.46, .16, .32), "tooth", .05)
    for z, x in ((4.02, .62), (3.86, .8), (4.2, .8)):
        p, n = k.front("Body", x, z)
        k.disc("Body", p, n, .05, .05, "coat_deep", .04, 5, pair=True, plain=True)
    p, n = k.front("Body", 1.0, 5.38)
    k.eye("Body", (p.x, p.y - .12, p.z), (.34, 1, .1), .44, .44, lid="coat_dark", lid_at=-.02, tilt=-8, look=(0, -.14), n=12)
    k.brow("Body", (p.x + .04, p.y - .1, p.z + .5), (.34, 1, .3), .34, .09, "coat_deep", -16)
    q, m = k.on("Body", (0, 2.2, 4.15), (1, .35, 0))
    k.disc("Body", q, m, .34, .22, "blush", .05, 8, pair=True, plain=True)
    k.soft("Body", (1.42, 1.0, 5.75), (.36, .24, .42), "coat_dark", 2.8, 3, (0, 24, 25), True)
    k.soft("Body", (1.47, 1.17, 5.75), (.2, .14, .26), "blush", 2.6, 2, (0, 24, 25), True)

    # Lily pad with its notch, folded over the brow, and a yuzu balancing on top.
    c, z0 = (0, 1.85), 5.98

    def pad(u, a):
        r = u * 1.75
        return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z0 + .16 - .28 * max(0, u - .55) * (1 + .6 * math.sin(3 * a)) + .16 * (u > .95))
    turns = [math.radians(-62 + 13.6 * i) for i in range(25)]
    grid = [[pad(u, a) for a in turns] for u in (.1, .5, .86, 1.0)]
    k.sheet("Body", grid, .12, lambda i, j, top: "pad_dark" if i < 0 else "pad_light" if i == 2 else ("pad" if j % 4 < 3 else "pad_light"))
    k.soft("Body", (.05, 1.85, 6.92), (.92, .92, .8), "yuzu", 2.4, 5, paint=lambda x, f, z: "yuzu_light" if z > .55 and x < .3 else "yuzu_dark" if z < -.6 else None)
    for x, f, z in ((.62, .6, .2), (-.5, .75, -.1), (.2, .85, .35), (-.75, .3, .3), (.8, -.2, .1), (-.2, -.85, .2), (.4, -.75, .4)):
        p, n = k.on("Body", (.05, 1.85, 6.92), (x, f, z))
        k.disc("Body", p, n, .07, .07, "yuzu_dark", .015, 5, plain=True)
    k.disc("Body", (.05, 1.85, 7.7), (0, 0, 1), .26, .26, "pad_dark", .08, 6, (0, 1, 0), shape=lambda a: 1 + .3 * math.cos(3 * a), plain=True)
    k.tube("Body", [(.05, 1.85, 7.68), (.1, 1.8, 7.98), (.22, 1.75, 8.18)], [.1, .08, .1], ["coat_deep"], 5)
    k.leaf("Body", (.12, 1.8, 7.92), (1.12, 2.05, 8.25), .3, (0, .2, 1), ("leaf", "pad", "pad_dark"), .1)
    k.flower("Body", (-1.12, 2.6, 6.12), (-.3, .4, 1), .62, ("lotus_light", "lotus", "gold"), 7, layers=2, lift=.5, core=.25)

    # Folded bath towel with a fringe.
    def stripe(i, j):
        if i < 0:
            return "towel_dark"
        return "towel_white" if i in (1, 4) else "towel"
    rows = k.drape("Body", "Body", 2.4, -2.15, -.35, -86, 86, 6, 12, stripe, .16)
    for i in range(7):
        x, f, z = rows[i][-1]
        k.cone("Body", (x, f, z + .06), (x + .06, f, z - .34), .13, .2, "towel_white" if i % 2 else "towel", 4, True)
    k.soft("Body", (0, -1.25, 4.85), (1.02, .7, .28), "towel", 4, 3, paint=lambda x, f, z: "towel_white" if abs(x) > .45 and abs(x) < .8 else None)
    k.soft("Body", (0, -1.22, 5.28), (.86, .56, .22), "towel_white", 4, 3, paint=lambda x, f, z: "towel" if abs(x) < .4 else None)
