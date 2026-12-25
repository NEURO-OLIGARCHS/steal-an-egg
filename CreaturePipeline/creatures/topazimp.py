"""Topaz Prince (asset key TopazImp), the jackal heir of the Gilded Vault.

Midnight fur under a striped royal headcloth, a three-tier collar, a pleated kilt and a sceptre that holds one burning topaz.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, oval
from generators.blocks import P

PALETTE = {
    "fur": "2f3a72", "fur_light": "4a5aa3", "fur_dark": "1e2550", "muzzle": "5a6dbb", "ink": "120f24",
    "gold": "ffb02a", "gold_light": "ffd35e", "gold_dark": "cf7a1c", "topaz": "ff8a1e", "topaz_light": "ffb64f", "topaz_dark": "c4561a",
    "linen": "fff0d6", "linen_shade": "ecc9a0", "teal": "18b7ae", "teal_dark": "0e7f86", "eye": "fff8ea", "iris": "f08a12", "iris_light": "ffe05a",
    "spark": "ffffff", "ear": "ffb37c", "mouth": "3a1638", "ivory": "fff4dc", "glow_topaz": "ff9a1f", "glow_hot": "ffe066",
}
PIVOTS = {"Leg_F_L": P(.82, -.1, 2.2), "Leg_F_R": P(-.82, -.1, 2.2)}
HEAD = ((0, .3, 6.75), (1.85, 1.6, 1.5), .76)
CHEST = ((0, -.1, 3.95), (1.5, 1.12, 1.35), .82)


def build(b):
    a = Art(b)
    a.blob("Body", *CHEST[:2], "fur", e=CHEST[2], n=16, k=9, taper=(.12, 0), paint=lambda x, f, z: "fur_light" if f > .55 and abs(x) < .5 else None)

    # Three-tier collar over the shoulders.
    for z, r, h, tone, tip in ((4.72, 1.98, .34, "gold", "gold_dark"), (4.95, 1.66, .34, "teal", "gold_light"), (5.16, 1.34, .34, "topaz", "gold_light")):
        n = 18
        ring = [Vector((cos(2 * pi * (i + .5) / n), sin(2 * pi * (i + .5) / n) * .84, 0)) for i in range(n)]
        vs = [q * r * s + Vector((0, -.05, z + dz)) for s, dz in ((.7, .32), (.72, .5), (1.0, .02), (.97, -.14)) for q in ring]
        fs = [((j - 1) * n + i, (j - 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(1, 4) for i in range(n)]
        cs = [tip if j == 3 else tone if j == 2 and i % 2 else {"gold": "gold_light", "teal": "teal_dark", "topaz": "topaz_light"}[tone] if j == 2 else tip for j in range(1, 4) for i in range(n)]
        a.mesh("Body", vs, fs + [tuple(range(n)), tuple(range(3 * n, 4 * n))], cs + [tip, tip])
    a.tile("Body", (0, 1.62, 4.55), (0, 1, .45), oval(.5, .56, 1, 8), .22, "gold", "gold_light", .16, .4)
    a.tile("Body", (0, 1.71, 4.6), (0, 1, .45), oval(.33, .39, 1, 6), .24, "glow_topaz", "glow_hot", .36)

    # Belted linen kilt with a topaz tabard and pleats.
    n = 20
    prof = ((3.2, 1.28, 0), (2.85, 1.42, 0), (2.1, 1.72, .07), (1.45, 1.95, .13))
    vs = [Vector((cos(2 * pi * i / n) * r * (1 + (w if i % 2 else -w)), -.1 + sin(2 * pi * i / n) * r * .82 * (1 + (w if i % 2 else -w)), z)) for z, r, w in prof for i in range(n)]
    vs += [Vector((v.x * .8, -.1 + (v.y + .1) * .8, 1.75)) for v in vs[-n:]]
    fs = [((j - 1) * n + i, (j - 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(1, 5) for i in range(n)]
    cs = ["linen_shade" if j == 4 else ("linen" if i % 2 else "linen_shade") for j in range(1, 5) for i in range(n)]
    a.mesh("Body", vs, fs + [tuple(range(n)), tuple(range(4 * n, 5 * n))], cs + ["linen", "linen_shade"])
    hem = [Vector((v.x * 1.02, -.1 + (v.y + .1) * 1.02, 1.5)) for v in vs[3 * n:4 * n]]
    a.sweep("Body", hem + hem[:1], [(.07, .13)] * (n + 1), "gold", n=4, ends=(0, 0))
    a.sweep("Body", [(1.5 * cos(2 * pi * i / 16), -.1 + 1.24 * sin(2 * pi * i / 16), 2.95) for i in range(17)], [(.13, .26)] * 17, "gold", n=5, ends=(0, 0), paint=lambda t, s, v: "gold_light" if v > .5 else None)
    a.tile("Body", (0, 1.42, 2.1), (0, 1, .32), [(-.46, .78), (.46, .78), (.6, -.72), (0, -1.05), (-.6, -.72)][::-1], .14, "topaz", "gold", .16, .2)
    for i in range(3):
        a.tile("Body", (0, 1.52 + .13 * i, 2.55 - .45 * i), (0, 1, .32), [(-.3, .06), (0, -.2), (.3, .06), (0, .2)][::-1], .1, "gold_light" if i % 2 == 0 else "teal", inset=.25)
    a.tile("Body", (0, 1.2, 2.98), (0, 1, .05), oval(.42, .34, .8, 8), .18, "gold_light", "gold_dark", .2, .2)

    # Head: long clever muzzle and kohl-lined eyes.
    a.sweep("Body", [(0, -.1, 4.9), (0, .1, 5.9)], [.92, .95], "fur", n=10, up=(0, 1, 0), ends=(0, 0))
    a.blob("Head", *HEAD[:2], "fur", e=HEAD[2], n=18, k=10, paint=lambda x, f, z: "fur_light" if z < -.4 and f > .1 else None)
    a.sweep("Head", [(0, 1.3, 6.4), (0, 2.2, 6.3), (0, 3.05, 6.2), (0, 3.4, 6.18)], [(1.12, .82), (.86, .62), (.56, .42), (.42, .32)], "muzzle", e=.8, n=12, paint=lambda t, s, v: "fur" if v > .6 else None)
    a.blob("Head", (0, 3.48, 6.42), (.38, .26, .27), "ink", e=.85, n=9, k=5)
    a.tile("Head", (-.1, 3.66, 6.55), (0, 1, .7), oval(.11, .05, 1, 6), .03, "spark", jitter=0)
    a.sweep("Head", [(-.78, 2.1, 5.98), (-.5, 2.95, 5.92), (0, 3.36, 5.96), (.42, 3.0, 5.98), (.72, 2.3, 6.16)], [.04, .08, .09, .08, .04], "mouth", n=5, steps=2, ends=(0, 0))
    a.horn("Head", [(.4, 3.02, 6.0), (.42, 3.08, 5.8), (.4, 3.02, 5.62)], .11, ("ivory",), True, 5, 1)
    a.eyes("Head", (.95, 1.82, 7.02), (.4, 1, .1), .64, .6, skin="fur_dark", lid=.42, slope=.3, look=(-.1, -.04), tilt=9, n=13, pupil=(.24, .5))
    a.sweep("Head", [(1.5, 1.52, 6.95), (1.85, 1.2, 6.82), (2.02, .85, 6.98)], [(.12, .1), (.11, .09), (.03, .03)], "gold", True, n=5, ends=(0, 0))
    a.sweep("Head", [(.62, 1.95, 6.5), (.78, 1.92, 6.12), (.98, 1.72, 5.85)], [(.1, .08), (.09, .07), (.03, .03)], "gold", True, n=5, up=(0, 1, 0), ends=(0, 0))

    # Tall ears with topaz studs.
    a.sweep("Head", [(1.0, .1, 7.7), (1.42, 0, 9.1), (1.5, -.25, 10.6)], [(.72, .3), (.62, .24), (.04, .04)], "fur", True, n=8, up=(0, 1, 0), steps=2, ends=(0, 0), paint=lambda t, s, v: "fur_dark" if t > .7 else None)
    a.sweep("Head", [(1.06, .3, 7.95), (1.42, .2, 9.05), (1.48, -.02, 10.05)], [(.44, .16), (.36, .14), (.03, .03)], "ear", True, n=6, up=(0, 1, 0), steps=1, ends=(0, 0))
    a.ring("Head", (1.24, .04, 8.42), (.22, -.05, 1), .62, .1, "gold", 10, 4, True, squash=.5)

    # Royal headcloth: brow band, striped cap, lappets in front and a tied queue behind.
    cap = ((0, .12, 6.95), (2.02, 1.6, 1.5), .8)
    a.blob("Head", *cap[:2], "topaz", e=cap[2], n=20, k=10, paint=lambda x, f, z: ("topaz" if int((z + 1) * 9) % 2 else "gold_light") if f < .5 else None)
    a.sweep("Head", [(-2.0, .55, 6.9), (-1.72, 1.3, 7.75), (-.8, 1.72, 8.12), (0, 1.82, 8.2), (.8, 1.72, 8.12), (1.72, 1.3, 7.75), (2.0, .55, 6.9)], [(.14, .24)] * 7, "gold", n=5, steps=2, up=(0, 1, .4), paint=lambda t, s, v: "gold_light" if v > .4 else None)
    a.horn("Head", [(0, 1.78, 8.2), (0, 2.15, 8.5), (0, 2.02, 9.05), (0, 2.3, 9.35)], .26, ("gold", "gold_light"), n=7, steps=2, tip=.1)
    a.tile("Head", (0, 1.96, 8.14), (0, 1, .3), oval(.3, .32, 1, 6), .2, "glow_topaz", "gold_light", .3, .1)
    for i in range(5):
        z, w = 6.35 - .46 * i, .5 + .05 * i
        a.b.box("Head", P(1.78 - .1 * i, .62 + .16 * i, z), (w, .34, .47), rot=(-10, 8, 0), bevel=.07, slot="gold_light" if i % 2 else "topaz", mirror=True, jitter=.02)
    a.b.box("Head", P(1.36, 1.3, 4.1), (.74, .36, .22), rot=(-10, 8, 0), bevel=.06, slot="gold", mirror=True)
    for i in range(5):
        a.b.box("Head", P(0, -1.5 - .05 * i, 6.3 - .48 * i), (1.7 - .22 * i, .42, .5), rot=(6, 0, 0), bevel=.08, slot="gold_light" if i % 2 else "topaz", jitter=.02)
    a.b.box("Head", P(0, -1.78, 3.98), (.74, .4, .3), bevel=.08, slot="gold")

    # Left arm on the hip, right hand on the sceptre.
    a.sweep("Body", [(1.35, -.05, 4.65), (2.3, -.25, 3.85), (2.15, .25, 3.05), (1.6, .75, 2.95)], [.44, .4, .34, .3], "fur", n=9, steps=2)
    a.blob("Body", (1.5, .85, 2.98), (.4, .36, .32), "fur_light", e=.85, n=9, k=5)
    a.sweep("Body", [(-1.35, -.05, 4.65), (-2.2, .25, 4.0), (-2.35, 1.15, 3.85), (-2.35, 1.6, 4.05)], [.44, .4, .34, .32], "fur", n=9, steps=2)
    a.blob("Body", (-2.36, 1.72, 4.1), (.42, .42, .42), "fur_light", e=.85, n=9, k=5)
    for c, d in (((2.2, .12, 3.25), (-.4, .6, -.6)), ((-2.35, 1.0, 3.87), (0, 1, .05))):
        a.sweep("Body", [Vector(c) - Vector(d).normalized() * .3, Vector(c) + Vector(d).normalized() * .3], [.5, .47], "gold", n=9, ends=(0, 0), paint=lambda t, *_: "gold_light")
        a.ring("Body", c, d, .48, .1, "topaz_dark", 9, 4)
    staff = Vector((-2.4, 1.95, 0))
    a.sweep("Body", [staff + Vector((0, 0, .12)), staff + Vector((0, 0, 3.4)), staff + Vector((0, 0, 7.0))], [.13, .14, .14], "gold_dark", n=7, ends=(0, 0))
    for z in (.3, 3.3, 5.0, 6.7):
        a.ring("Body", staff + Vector((0, 0, z)), (0, 0, 1), .17, .1, "gold_light", 8, 4)
    a.sweep("Body", [staff + Vector((1.0 * cos(q), 0, 7.95 + 1.0 * sin(q))) for q in [pi * (-.42 - 1.28 * i / 8) for i in range(9)]], [.05, .14, .19, .21, .21, .2, .18, .13, .04], "gold", n=6, ends=(0, 0), steps=1)
    a.b.gem("Body", P(*(staff + Vector((0, 0, 7.95)))), (1.0, .8, 1.35), slot="glow_topaz")
    a.b.gem("Body", P(*(staff + Vector((0, 0, 7.95)))), (.56, .92, .8), slot="glow_hot")

    # Sleek tail banded in gold.
    a.sweep("Body", [(0, -1.2, 2.7), (.3, -2.2, 2.2), (.9, -2.9, 2.6), (1.3, -2.95, 3.7), (1.2, -2.7, 4.5)], [.3, .34, .48, .4, .04], "fur", n=9, steps=2, paint=lambda t, *_: "gold" if .52 < t < .64 else "fur_dark" if t > .64 else None)

    # Legs with sandals and anklets.
    a.sweep("Leg_F_L", [(.8, -.1, 2.4), (.88, 0, 1.4), (.9, -.05, .5)], [.6, .5, .42], "fur", True, n=10, up=(0, 1, 0), ends=(0, 0))
    a.ring("Leg_F_L", (.9, -.03, .85), (0, 0, 1), .47, .13, "gold", 10, 5, True)
    a.blob("Leg_F_L", (.92, .38, .42), (.58, .88, .32), "fur_light", True, .74, 12, 5)
    a.b.box("Leg_F_L", P(.92, .38, .1), (1.24, 1.9, .2), bevel=.07, slot="gold_dark", mirror=True)
    a.b.box("Leg_F_L", P(.92, .72, .68), (1.18, .34, .2), rot=(-14, 0, 0), bevel=.06, slot="gold", mirror=True)
    a.finish()
