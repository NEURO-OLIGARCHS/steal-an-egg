"""Starstitch, an original Plush World stegosaurus: star-spangled velvet with a double ridge of satin star plates."""
import math

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit, basis

PALETTE = {
    "velvet": "6d7bee", "velvet_light": "93a2ff", "velvet_dark": "4d56c4", "velvet_deep": "363c94", "mint": "9cf0d4", "mint_shade": "6fd2b6",
    "cream": "fff4dc", "blush": "ff9cc0", "pink": "ff7fb4", "pink_light": "ffb3d3", "pink_dark": "dd5593", "gold": "ffc84a", "gold_light": "ffe48c", "gold_dark": "d6923a",
    "ink": "231a48", "white": "fffaf6", "iris": "e0559a", "iris_light": "ffb0cf", "spark": "ffffff", "mouth": "3b2a78", "thread": "fff4dc", "glow_star": "fff2a0",
}
PIVOTS = {"Leg_F_L": P(1.15, .95, 1.9), "Leg_F_R": P(-1.15, .95, 1.9), "Leg_B_L": P(1.2, -1.75, 1.9), "Leg_B_R": P(-1.2, -1.75, 1.9)}


def build(b):
    k = Kit(b)

    def star(bone, c, normal, r, slot, rim, thick, up=(0, 0, 1), bulge=.16, inner=.52):
        """Puffy two-sided satin star."""
        s, u, m = basis(normal, up)
        c = Vector(c)
        ring = []
        for i in range(10):
            a = math.pi * i / 5 + math.pi / 2
            q = r if i % 2 == 0 else r * inner
            ring.append(c + (s * math.cos(a) + u * math.sin(a)) * q)
        vs = [p + m * thick / 2 for p in ring] + [p - m * thick / 2 for p in ring] + [c + m * (thick / 2 + bulge), c - m * (thick / 2 + bulge)]
        fs = [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)] + [(i, (i + 1) % 10, 20) for i in range(10)] + [(10 + i, 10 + (i + 1) % 10, 21) for i in range(10)]
        k.put(bone, vs, fs, [rim] * 10 + [slot] * 20)

    def spangle(c, normal, r, slot, turn=0, up=(0, 0, 1)):
        s, u, m = basis(normal, up)
        pts = []
        for i in range(10):
            a = math.pi * i / 5 + math.pi / 2 + turn
            q = r if i % 2 == 0 else r * .5
            pts.append(Vector(c) + (s * math.cos(a) + u * math.sin(a)) * q)
        k.cell("Body", pts, normal, slot, .07, dome=.05, inset=.93)

    for leg, f in (("Leg_F_L", .95), ("Leg_B_L", -1.75)):
        x = PIVOTS[leg].x
        q = 1 if f > 0 else 1.12
        k.soft(leg, (x, f, 1.2), (.66 * q, .74 * q, 1.15), "velvet", 2.8, 3, pair=True)
        k.soft(leg, (x, f + .1, .34), (.72 * q, .8 * q, .35), "velvet_dark", 3, 3, pair=True)
        k.band(leg, (x, f + .03, .82), (0, 0, 1), "gold", .14, .08, 10, up=(0, 1, 0), pair=True)
        for i in range(3):
            k.cone(leg, (x + (-.38 + i * .38) * q, f + .62 * q, .26), (x + (-.4 + i * .4) * q, f + 1.08 * q, .2), .4, .24, "cream", 6, True)

    # Arched body, mint belly and a tail that ends in star spikes.
    k.soft("Body", (0, -.45, 3.05), (1.85, 2.5, 1.65), "velvet", 2.5, 6, warp=lambda x, f, z: (x, f, z + .16 * (1 - 2 * f * f)),
           paint=lambda x, f, z: "mint" if z < -.55 else "velvet_light" if z > .8 else None)
    k.tube("Body", [(0, -2.2, 3.25), (0, -2.95, 3.1), (0, -3.65, 3.2), (0, -4.2, 3.65), (0, -4.5, 4.3)], [1.2, .92, .66, .46, .3],
           ["velvet", "velvet", "velvet_dark", "velvet_dark"], 10)
    k.tube("Body", [(0, 1.3, 3.1), (0, 2.2, 3.5), (0, 2.8, 4.05)], [1.3, 1.08, .95], ["velvet"], 10)
    k.stitches("Body", [(1.75 * math.cos(a), -.45 + 2.4 * math.sin(a), 2.2) for a in [math.radians(-80 + 160 * i / 16) for i in range(17)]], "thread",
               None, (.26, .08), .18, centre=(0, -.45, 2.3), pair=True)

    # Head: soft beak-like muzzle, huge starry eyes, freckles.
    k.soft("Body", (0, 3.05, 4.7), (1.38, 1.25, 1.2), "velvet", 2.7, 5, paint=lambda x, f, z: "velvet_light" if z > .7 else None)
    k.soft("Body", (0, 4.05, 4.25), (.98, .8, .68), "velvet_light", 2.6, 4, warp=lambda x, f, z: (x * (1 - .1 * f), f, z), paint=lambda x, f, z: "mint" if z < -.45 else None)
    k.disc("Body", (.3, 4.76, 4.52), (.25, 1, .35), .1, .08, "mouth", .05, 7, pair=True, plain=True)
    k.crease("Body", [(-.86, 4.2, 4.12), (-.45, 4.8, 3.95), (0, 4.85, 4.0), (.45, 4.8, 3.93), (.92, 4.1, 4.2)], .06, "mouth", .02)
    p, n = k.on("Body", (0, 3.1, 5.0), (.85, 1, 0))
    k.eye("Body", (p.x, p.y - .12, p.z), (.5, 1, .05), .52, .6, white="white", tilt=4, look=(-.05, 0), gaze=.8, lash=.7)
    k.brow("Body", (p.x + .04, p.y - .1, p.z + .82), (.5, 1, .3), .36, .1, "velvet_deep", -8)
    q, m = k.on("Body", (0, 3.2, 4.4), (1, .75, 0))
    star("Body", q + m * .02, m, .3, "blush", "blush", .1, bulge=.03)
    star("Body", (-q.x - m.x * .02, q.y + m.y * .02, q.z), (-m.x, m.y, m.z), .3, "blush", "blush", .1, bulge=.03)
    # Satin frill collar behind the jaw.
    for i in range(9):
        a = math.radians(-120 + 30 * i)
        d = Vector((math.sin(a), 0, math.cos(a)))
        o = Vector((0, 2.35, 4.3))
        k.leaf("Body", o + d * .8, o + d * 1.75 + Vector((0, -.35, 0)), .46, (0, 1, .3), ("pink_light", "pink", "pink_dark"), .12, belly=.6)

    # Two staggered rows of star plates, biggest over the hips.
    row = ((2.95, .55), (2.15, .8), (1.3, 1.08), (.35, 1.38), (-.7, 1.55), (-1.7, 1.32), (-2.6, .98), (-3.35, .66))
    for i, (f, r) in enumerate(row):
        s = 1 if i % 2 else -1
        top, _ = k.cast("Body", (.3 * s if i else 0, f, 12), (0, 0, -1))
        lean = .34 * s if i else 0
        up = Vector((lean, -.12, 1)).normalized()
        c = top + up * r * .66
        face = Vector((1, .28 * s, -lean)).normalized()
        big = r > .8
        star("Body", c, face, r, ("gold", "pink")[i % 2], ("gold_light", "pink_light")[i % 2], .2, up, .1)
        star("Body", c, face, r * .56, ("pink", "gold")[i % 2], ("pink_dark", "gold_dark")[i % 2], .42, up, .06)
        if big:
            k.b.gem("Body", P(*c), (.72, .3 * r, .34 * r), slot="glow_star")
    for s in (1, -1):
        for f, z, tilt in ((-3.85, 3.5, .5), (-4.3, 4.0, .8)):
            k.cone("Body", (.2 * s, f, z), (1.2 * s, f - .35, z + tilt), .42, .05, "cream", 6)
            k.cone("Body", (.2 * s, f, z), (.62 * s, f - .15, z + tilt * .42), .5, .3, "gold", 6)
    star("Body", (0, -4.62, 4.8), (1, 0, 0), .66, "gold", "gold_light", .24, (0, -.4, 1), .12)

    # Spangles scattered over the flanks, brow star.
    for x, f, z, r, slot, turn in ((1, 1.0, 3.7, .3, "gold_light", .2), (1, .1, 3.1, .42, "cream", -.15), (1, -.75, 3.85, .28, "pink_light", .3), (1, -1.55, 3.05, .4, "gold_light", .1),
                                   (1, -2.2, 3.7, .26, "cream", 0), (1, 1.05, 2.75, .22, "cream", .4), (1, -.7, 2.7, .2, "pink_light", 0)):
        for s in (1, -1):
            q, m = k.on("Body", (0, f, z), (s, 0, 0))
            spangle(q, m, r, slot, turn * s)
    q, m = k.on("Body", (0, 3.1, 5.0), (0, .9, 1))
    star("Body", q + m * .03, m, .38, "gold", "gold_light", .14, (0, -.6, 1), .06)
