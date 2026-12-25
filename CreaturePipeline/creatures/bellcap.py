"""Bellcap, an original Oasis meerkat sentry that wears a drooping bellflower as a hood."""
import math

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "coat": "e09a55", "coat_light": "f8c181", "coat_dark": "b46d38", "mask": "5b3340", "mask_light": "7a4850",
    "cream": "ffeccd", "cream_shade": "eccfa4", "ink": "281a30", "white": "fffaf2", "iris": "e0862a", "iris_light": "ffd15a",
    "spark": "ffffff", "mouth": "6f2c3c", "tongue": "f27f8f", "blush": "f28d78", "claw": "4a2c3a",
    "petal": "8a5cf2", "petal_light": "b08aff", "petal_deep": "5e36c4", "petal_in": "ff9fd6", "petal_edge": "f3c9ff",
    "stem": "3fae7c", "stem_dark": "26805f", "leaf": "68d197", "stamen": "ffd257", "glow_dew": "7dfff0",
}
PIVOTS = {"Leg_F_L": P(.62, .05, 1.25), "Leg_F_R": P(-.62, .05, 1.25)}


def build(b):
    k = Kit(b)
    k.soft("Leg_F_L", (.62, .0, .85), (.52, .62, .75), "coat", 3, 3, pair=True)
    k.soft("Leg_F_L", (.66, .5, .24), (.42, .82, .24), "coat_light", 3.2, 3, (0, 0, 8), True)
    for i in range(3):
        k.cone("Leg_F_L", (.42 + i * .26, 1.2, .24), (.44 + i * .28, 1.52, .1), .2, .05, "claw", 5, True)

    # Tall pear torso with a cream bib, dorsal stripes and folded arms.
    k.soft("Body", (0, -.12, 2.75), (1.2, 1.05, 2.05), "coat", 2.8, 5,
           warp=lambda x, f, z: (x * (1 - .16 * z), f * (1 - .1 * z), z))
    k.decal("Body", (0, .8, 2.55), (0, 1, 0), .78, 1.5, "cream", .07, 12, rim="cream_shade")
    for i in range(5):
        z = 1.9 + i * .52
        k.decal("Body", (0, -1.1, z), (0, -1, .1), .78 - .05 * i, .13, "mask_light" if i % 2 else "coat_dark", .06, 8, rings=(1, .7))
    for x, z, s in ((-.3, 4.0, .75), (.3, 4.0, .75), (0, 3.85, .9), (-.55, 4.2, .6), (.55, 4.2, .6)):
        k.leaf("Body", (x, .72, z + .35), (x * 1.15, 1.2, z - s * .7), .32, (0, 1, .2), ("cream", "cream_shade", "cream_shade"), .16)
    k.tube("Body", [(.95, .0, 4.05), (1.42, .35, 3.4), (1.18, 1.0, 2.95), (.42, 1.28, 3.08)], [.38, .37, .32, .27], ["coat"], 8, True)
    k.soft("Body", (.3, 1.36, 3.08), (.34, .27, .27), "mask", 3, 2, (0, 0, -18), True)
    for i in range(3):
        k.cone("Body", (.14 + i * .15, 1.52, 3.0), (.12 + i * .15, 1.76, 2.8), .12, .03, "claw", 4, True)

    # Prop tail.
    k.tube("Body", [(0, -.75, 1.5), (0, -1.5, .8), (.15, -2.35, .36), (.5, -3.2, .4), (.85, -3.7, .85)], [.4, .36, .3, .25, .16],
           ["coat", "coat", "coat_dark", "mask"], 7)

    # Head: low wedge muzzle, dark eye mask and alert eyes.
    k.soft("Body", (0, .3, 5.75), (1.42, 1.22, 1.15), "coat", 3, 5, warp=lambda x, f, z: (x * (1 - .1 * f), f, z * (1 - .08 * f)))
    k.soft("Body", (0, 1.62, 5.35), (.62, .85, .5), "cream", 2.8, 4, warp=lambda x, f, z: (x * (1 - .28 * f), f, z * (1 - .22 * f)))
    k.soft("Body", (0, 2.42, 5.55), (.27, .22, .21), "ink", 2.8, 2)
    k.disc("Body", (-.08, 2.63, 5.64), (0, 1, .5), .07, .05, "spark", .03, 6, plain=True)
    k.crease("Body", [(-.5, 2.0, 5.2), (-.24, 2.3, 5.04), (0, 2.45, 5.14), (.26, 2.3, 5.02), (.6, 1.85, 5.28)], .055, "mouth", .03)
    k.bx("Body", (.02, 2.26, 5.0), (.26, .14, .22), "white", .03)
    k.decal("Body", (.72, 1.4, 5.92), (.5, 1, .05), .68, .62, "mask", .06, 12, pair=True, shape=lambda a: 1 + .16 * math.cos(a) * (math.sin(a) < 0))
    p, n = k.on("Body", (0, .4, 5.95), (.52, 1, .04))
    k.eye("Body", (p.x, p.y - .08, p.z), (.46, 1, .04), .5, .55, white="white", tilt=6, look=(-.04, .02), gaze=.74, n=12)
    k.brow("Body", (p.x + .02, p.y + .02, p.z + .68), (.46, 1, .1), .42, .1, "mask", 12)
    q, m = k.on("Body", (0, .4, 5.3), (1, .75, 0))
    k.disc("Body", q, m, .26, .16, "blush", .05, 8, pair=True, plain=True)
    k.soft("Body", (1.48, .0, 5.55), (.24, .36, .42), "mask", 2.6, 2, (0, 18, 20), True)
    for i in range(3):
        k.leaf("Body", (1.18, .85, 5.2 - i * .16), (1.72, .8, 4.95 - i * .24), .16, (.4, 1, 0), ("coat_light", "coat", "coat"), .1, True)

    # Bellflower hood: a tilted bell whose five petal tips flare out round the face.
    tilt = math.radians(17)
    base = (0, .05, 5.95)

    def bell(u, t):
        a = 2 * math.pi * t
        tip = .5 + .5 * math.cos(5 * (a - math.pi / 2) + math.pi)
        h = 2.75 * (1 - u ** 1.3)
        r = 1.95 * (1 - (1 - min(1, u * 1.12)) ** 2.3) ** .62 + .12
        if u > .7:
            q = (u - .7) / .3
            r += q ** 1.6 * (.2 + 1.2 * tip)
            h += .62 * q * (1 - tip) - (.5 * q if math.sin(a) < .2 else .1 * q) * tip + .25 * q * q * tip
        x, f = r * math.cos(a), r * math.sin(a) * .96
        z = h + .1
        f, z = f * math.cos(tilt) - z * math.sin(tilt), f * math.sin(tilt) + z * math.cos(tilt)
        return base[0] + x, base[1] + f + .35, base[2] + z

    def tint(u, t, outside):
        if not outside:
            return "petal_in"
        if u >= 7:
            return "petal_edge"
        return ("petal_light" if (t % 4) in (1, 2) else "petal") if u > 2 else "petal_deep"
    k.shell("Body", bell, 8, 20, tint, .16)
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.pi / 2
        s = [bell(u, (a / (2 * math.pi)) % 1) for u in (.18, .4, .62, .82)]
        k.tube("Body", s, [.07, .09, .08, .04], ["petal_deep"], 4)
    top = bell(0, 0)
    c = (0, top[1], top[2] - .02)
    for i in range(6):
        a = 2 * math.pi * i / 6 + .3
        d = (math.cos(a), math.sin(a))
        k.leaf("Body", (d[0] * .1, c[1] + d[1] * .1, c[2] + .12), (d[0] * 1.15, c[1] + d[1] * 1.15 - .1, c[2] - .5), .3,
               (d[0] * .5, d[1] * .5, 1), ("leaf", "stem", "stem_dark"), .12)
    k.tube("Body", [(0, c[1], c[2]), (.05, c[1] - .15, c[2] + .5), (.3, c[1] - .55, c[2] + .95), (.75, c[1] - .75, c[2] + 1.0), (1.0, c[1] - .6, c[2] + .7)],
           [.26, .17, .14, .12, .08], ["stem"], 6)
    k.leaf("Body", (.28, c[1] - .5, c[2] + .95), (-.75, c[1] - .75, c[2] + 1.4), .3, (0, -.2, 1), ("leaf", "stem", "stem_dark"), .1)
    k.b.gem("Body", P(1.02, c[1] - .55, c[2] + .42), (.26, .26, .42), slot="glow_dew")
