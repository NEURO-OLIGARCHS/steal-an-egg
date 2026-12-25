"""Grumble, an original Oasis hippo king: lotus crown, cracked sun-baked mud and turquoise jewels."""
import math
import random

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "hide": "7d5aa6", "hide_light": "9a74c2", "hide_dark": "5a3d80", "hide_deep": "432b63", "belly": "f0a3b4", "belly_light": "ffc4c6",
    "muzzle": "a47bc4", "muzzle_light": "bf98d8", "ink": "231433", "white": "fff6e6", "iris": "17b9b4", "iris_light": "8dfbe4", "spark": "ffffff",
    "mouth": "6b2347", "ivory": "fff0d0", "ivory_dark": "e2bd8c", "nail": "ecc79a",
    "mud": "d9a066", "mud_light": "f0c186", "mud_dark": "a86d49", "glow_crack": "38f0dc",
    "lotus": "ff7cba", "lotus_light": "ffb0d8", "lotus_deep": "ea559f", "lotus_white": "fff0f8", "pad": "37a873", "pad_dark": "237a5b",
    "gold": "ffbf3c", "gold_light": "ffe08a", "gold_dark": "c47e2a", "glow_jewel": "2ff2e0",
}
PIVOTS = {"Leg_F_L": P(1.4, .7, 2.1), "Leg_F_R": P(-1.4, .7, 2.1), "Leg_B_L": P(1.45, -2.35, 2.1), "Leg_B_R": P(-1.45, -2.35, 2.1)}


def build(b):
    k = Kit(b)
    rng = random.Random(4)
    for leg, f in (("Leg_F_L", .7), ("Leg_B_L", -2.35)):
        x = PIVOTS[leg].x
        k.soft(leg, (x, f, 1.3), (.82, .88, 1.25), "hide", 3.4, 3, pair=True)
        k.soft(leg, (x, f + .1, .36), (.9, .98, .37), "hide_dark", 3.6, 3, pair=True)
        for i in range(3):
            k.cone(leg, (x - .5 + i * .5, f + .7, .27), (x - .5 + i * .5, f + 1.2, .22), .56, .34, "nail", 6, True)
        k.band(leg, (x, f, .95), (0, 0, 1), "gold", .34, .15, 10, up=(0, 1, 0), pair=True, rim="gold_dark")
        k.jewel(leg, (x + .0, f + 1.02, .95), (0, 1, 0), .2, "glow_jewel", "gold_light", True, 6)

    # Tank of a body with a blush belly.
    k.soft("Body", (0, -.9, 3.45), (2.3, 2.95, 2.05), "hide", 3.2, 5, warp=lambda x, f, z: (x, f, z * (1 - .05 * f)),
           paint=lambda x, f, z: "belly" if z < -.62 else "hide_light" if z > .8 else None)
    k.soft("Body", (0, 1.2, 4.0), (2.0, 1.4, 1.75), "hide", 3, 3, paint=lambda x, f, z: "belly" if z < -.55 else None)

    # Cracked mud: jittered hexagons floating over a glowing bed.
    def mud(centre, normal, up, cols, rows, size, keep, pair):
        n = Vector(normal).normalized()
        s = n.cross(Vector(up)).normalized()
        u = s.cross(n)
        c = Vector(centre)
        nudge = {}

        def corner(x, y):
            key = (round(x, 2), round(y, 2))
            if key not in nudge:
                nudge[key] = (x + rng.uniform(-.24, .24) * size, y + rng.uniform(-.24, .24) * size)
            return nudge[key]
        for i in range(cols):
            for j in range(rows):
                if (i, j) not in keep:
                    continue
                cx, cy = (i - (cols - 1) / 2) * size * 1.5, (j - (rows - 1) / 2 + (.5 if i % 2 else 0)) * size * math.sqrt(3)
                pts = [corner(cx + size * math.cos(math.pi * q / 3), cy + size * math.sin(math.pi * q / 3)) for q in range(6)]
                flat = [c + s * x + u * y for x, y in pts]
                mid = sum(flat, Vector()) / 6
                falls = [k.cast("Body", p + n * 5, -n)[0] for p in flat + [mid]]
                if None in falls or max((falls[6] - q).dot(n) for q in falls) > .62:
                    continue
                k.cell("Body", [mid.lerp(p, 1.03) for p in flat], n, "glow_crack", .05, pair=pair, dome=0, flat=True)
                k.cell("Body", [mid.lerp(p, .88) for p in flat], n, ("mud", "mud_light", "mud")[(i * 2 + j) % 3], .2, "mud_dark", pair=pair, dome=.03, inset=.86)
    mud((0, -1.3, 5.5), (0, -.1, 1), (0, 1, 0), 5, 4, .56,
        {(0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2), (2, 3), (3, 0), (3, 1), (3, 2), (4, 1), (4, 2)}, False)
    mud((2.3, -2.3, 3.7), (1, -.1, .1), (0, 0, 1), 3, 3, .5, {(0, 1), (1, 0), (1, 1), (1, 2), (2, 1), (2, 2)}, True)
    mud((2.05, .4, 4.45), (1, .15, .35), (0, 0, 1), 3, 2, .5, {(0, 0), (1, 0), (1, 1), (2, 1), (0, 1)}, True)

    # Turquoise crystals break through the dried spine.
    for x, f, z, h, w, lean in ((0, -.35, 5.6, 1.0, .5, .1), (.5, -1.1, 5.55, .85, .42, .35), (-.42, -1.35, 5.6, 1.35, .55, -.2),
                               (.2, -2.2, 5.45, 1.15, .5, .15), (-.35, -3.0, 5.1, .8, .4, -.2)):
        k.tube("Body", [(x, f, z - .2), (x + lean * h * .6, f - .1, z + h * .7), (x + lean * h, f - .2, z + h)], [w * .42, w * .5, .03], ["glow_jewel"], 5)

    # Head: broad skull, boxy muzzle, jutting jaw with tusks.
    k.soft("Body", (0, 2.35, 5.45), (1.75, 1.45, 1.35), "hide", 3.2, 4, paint=lambda x, f, z: "hide_light" if z > .7 else None)
    k.soft("Body", (0, 3.55, 3.75), (1.8, 1.25, .8), "hide_dark", 3.2, 3, paint=lambda x, f, z: "belly" if z < -.3 else None)
    k.soft("Body", (0, 3.85, 4.72), (2.12, 1.4, .98), "muzzle", 3.2, 4, warp=lambda x, f, z: (x * (1 + .07 * f), f, z),
           paint=lambda x, f, z: "muzzle_light" if z > .62 else None)
    k.soft("Body", (.95, 4.85, 5.55), (.54, .48, .4), "muzzle_light", 2.8, 2, pair=True)
    k.disc("Body", (.98, 5.2, 5.66), (.12, 1, .45), .24, .17, "ink", .06, 8, pair=True, plain=True)
    k.crease("Body", [(-2.1, 3.7, 4.35), (-1.7, 4.9, 4.0), (-.7, 5.2, 4.2), (0, 5.25, 4.3), (.7, 5.2, 4.2), (1.7, 4.9, 4.0), (2.1, 3.7, 4.35)], .1, "mouth", .0, ends=1)
    for x, h, w in ((1.32, 1.35, .62), (.62, .62, .4)):
        k.tube("Body", [(x, 4.75, 3.75), (x + .1, 5.12, 4.1), (x + .16, 5.18, 4.0 + h * .55), (x + .02, 5.0, 4.0 + h)],
               [w * .5, w * .52, w * .38, .03], ["ivory_dark", "ivory", "ivory"], 7, True)
    k.band("Body", (1.42, 5.1, 4.22), (0, .1, 1), "gold", .2, .07, 8, up=(0, 1, 0), pair=True, rim="gold_dark", reach=.75)
    for x, z in ((1.7, 4.75), (1.45, 4.5), (1.75, 4.45)):
        p, n = k.front("Body", x, z)
        k.disc("Body", p, n, .07, .07, "hide_dark", .04, 5, pair=True, plain=True)

    # Glare: heavy lids and slab brows.
    p, n = k.on("Body", (0, 2.4, 5.95), (.75, 1, .05))
    k.eye("Body", (p.x - .08, p.y - .1, p.z), (.4, 1, .1), .52, .5, white="white", lid="hide_dark", lid_at=.18, tilt=14, look=(-.1, -.1), gaze=.68)
    k.brow("Body", (p.x - .04, p.y + .08, p.z + .55), (.4, 1, .15), .74, .21, "hide_deep", 22, snap=False)
    k.disc("Body", (p.x - .05, p.y - .14, p.z - .52), (.4, 1, -.1), .5, .14, "hide_dark", .12, 8, pair=True)
    for s in (1, -1):
        k.soft("Body", (1.72 * s, 1.7, 6.6), (.42, .26, .5), "hide", 2.8, 3, (0, 32 * s, 0))
        k.soft("Body", (1.76 * s, 1.88, 6.62), (.25, .16, .32), "belly", 2.8, 2, (0, 32 * s, 0))
    k.ring("Body", (2.08, 1.72, 6.75), (.5, 1, 0), .24, .06, "gold", 8, 4)

    # Lotus crown on a gold circlet.
    c = Vector((0, 2.15, 6.72))
    lean = Vector((0, .14, 1)).normalized()
    k.b.cyl("Body", P(*(c + lean * .02)), P(*lean), 1.22, .34, 14, 1.3, slot="gold")
    k.b.cyl("Body", P(*(c + lean * .22)), P(*lean), 1.36, .12, 14, 1.36, slot="gold_light")
    for i in range(7):
        a = math.pi * (i + .5) / 7
        d = Vector((math.cos(a), math.sin(a) * 1.0, 0))
        k.jewel("Body", c + d * 1.24 + lean * .02, d, .15 if i != 3 else .24, "glow_jewel" if i % 2 else "lotus_white", "gold_dark", n=6)
    side, fore = Vector((1, 0, 0)), Vector((0, 1, -.14)).normalized()
    for count, r0, r1, h, w, slots, turn in ((9, .95, 2.15, .62, .5, ("lotus", "lotus_deep", "lotus_deep"), 0), (8, .8, 1.55, 1.25, .46, ("lotus_light", "lotus", "lotus_deep"), .5),
                                             (6, .45, .85, 1.75, .42, ("lotus_white", "lotus_light", "lotus"), 0)):
        for i in range(count):
            a = 2 * math.pi * (i + turn) / count
            d = side * math.cos(a) + fore * math.sin(a)
            k.leaf("Body", c + lean * .3 + d * r0, c + lean * (.3 + h) + d * r1, w, lean - d * .55, slots, .12, belly=.5, droop=.12)
    k.soft("Body", c + lean * .95, (.42, .42, .5), "gold", 2.4, 3)
    k.b.gem("Body", P(*(c + lean * 1.75)), (.62, .62, 1.0), slot="glow_jewel")

    # Royal collar with a jewel drop, bead tassels and a stub tail.
    k.band("Body", (0, 1.62, 4.2), (0, 1, .12), "gold", .4, .16, 16, rim="gold_dark", arc=(-.54, .04))
    for s in (1, -1):
        for z in (4.3, 3.3):
            p, n = k.on("Body", (0, 1.62, z), (s, .02, 0))
            k.jewel("Body", p, (s, 0, 0), .2, "glow_jewel" if z > 4 else "lotus", "gold_light", n=6)
    k.tube("Body", [(0, -3.75, 4.1), (.1, -4.15, 3.9), (.25, -4.3, 3.4)], [.24, .17, .12], ["hide_dark"], 6)
    k.pom("Body", (.28, -4.33, 3.1), .34, ("hide_deep", "hide_dark"), s=2)
