"""Gemhorn, the crystal hercules beetle of the Gilded Vault.

Brilliant-cut amethyst wing cases in a gold setting, a sweeping crystal upper horn that meets a gold lower horn, and a very
serious little face between them.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, oval, skin
from generators.blocks import P

PALETTE = {
    "shell": "4d30a6", "shell_light": "7550d6", "shell_dark": "33207a", "cut_a": "8a3ff0", "cut_b": "6a28cf", "cut_c": "b06bff", "cut_d": "5420a8", "cut_e": "d9a0ff",
    "gold": "ffb02a", "gold_light": "ffcb4e", "gold_dark": "cf7a20", "cyan": "4fe0ff", "cyan_dark": "2a9fe0", "ice": "c9f6ff",
    "face": "a184f0", "ink": "150c28", "eye": "fdf6ff", "iris": "18a8d8", "iris_light": "7dfbff", "spark": "ffffff", "blush": "ff7fc0", "mouth": "2a0f3c",
    "glow_crystal": "5ff0ff", "glow_core": "d8ffff", "glow_pink": "ff6ad5",
}
PIVOTS = {
    "Leg_F_L": P(1.8, 1.6, 1.75), "Leg_F_R": P(-1.8, 1.6, 1.75),
    "Leg_B_L": P(1.9, -1.8, 1.75), "Leg_B_R": P(-1.9, -1.8, 1.75),
}
THORAX = ((0, 1.35, 3.75), (2.3, 1.55, 1.8), .84)
HEAD = ((0, 2.95, 3.45), (1.7, 1.3, 1.35), .8)

SINK = .65  # the hull rides low between its knees


def build(b):
    a = Art(b)
    # Belly pan and gold setting rail.
    a.blob("Body", (0, -1.35, 2.55), (2.45, 2.7, .95), "shell", e=.85, n=18, k=7, paint=lambda x, f, z: "shell_dark" if z < 0 else None)
    rail = [(2.72 * cos(2 * pi * i / 20), -1.35 + 2.95 * sin(2 * pi * i / 20), 2.85) for i in range(21)]
    a.sweep("Body", rail, [(.2, .26)] * 21, "gold", n=5, ends=(0, 0), paint=lambda t, s, v: "gold_light" if v > .4 else None)

    # Wing cases: two brilliant-cut halves. Rings alternate so every facet is a flat triangle.
    rings = [(2.85, 1.0), (3.75, .97), (4.75, .78), (5.45, .47)]
    n = 7
    for side in (1, -1):
        vs, index = [], {}
        for j, (z, q) in enumerate(rings):
            for i in range(n + 1):
                t = pi * (-.5 + (i + (.5 if j % 2 and 0 < i < n else 0) * .8) / n)
                vs.append(Vector((max(.07, 2.6 * cos(t) * q + .07) * side, -1.45 + 2.85 * sin(t) * q, z)))
                index[j, i] = len(vs) - 1
        fs, cs = [], []
        tone = ("cut_a", "cut_b", "cut_c", "cut_d")
        for j in range(3):
            for i in range(n):
                k, m, o, p = index[j, i], index[j, i + 1], index[j + 1, i + 1], index[j + 1, i]
                tris = ((k, m, p), (m, o, p)) if j % 2 == 0 else ((k, m, o), (k, o, p))
                for t, tri in enumerate(tris):
                    fs.append(tri)
                    cs.append("cut_e" if (i * 3 + j * 2 + t) % 11 == 0 else tone[(i + 2 * j + 3 * t) % 4])
        top = [index[3, i] for i in range(n + 1)]
        fs.append(tuple(top))
        cs.append("cut_c" if side > 0 else "cut_a")
        for j in range(3):
            fs.append((index[j, 0], index[j + 1, 0], index[j + 1, n], index[j, n]))
            cs.append("cut_d")
        fs.append(tuple(index[0, i] for i in range(n + 1)))
        cs.append("cut_d")
        a.mesh("Body", vs, fs, cs, jitter=.05)
    # Gold seam, prongs and lit stones along the setting.
    a.sweep("Body", [(0, 1.1, 4.3), (0, .35, 5.0), (0, -.2, 5.5), (0, -1.45, 5.56), (0, -2.75, 5.5), (0, -3.7, 4.8), (0, -4.25, 3.75), (0, -4.35, 2.9)], [(.17, .13)] * 8, "gold", n=5, ends=(0, 0), paint=lambda t, s, v: "gold_light" if v > .4 else None)
    for q in (-.36, -.12, .14, .36):
        c = Vector((2.62 * cos(pi * q), -1.4 + 2.86 * sin(pi * q), 3.0))
        o = Vector((cos(pi * q), sin(pi * q), 0))
        a.horn("Body", [c + o * .12, c + o * .1 + Vector((0, 0, .6)), c - o * .22 + Vector((0, 0, 1.15))], .24, ("gold", "gold_light"), True, 6, 2, tip=.07)
    for f, r in ((-.95, .32), (-1.95, .26)):
        a.tile("Body", (0, f, 5.55), (0, 0, 1), oval(r, r * 1.35, 1, 6), .24, "glow_crystal", "gold_light", .35, .1, up=(0, 1, 0))
    for q in (-.24, .02, .27):
        o = Vector((cos(pi * q), sin(pi * q) * 1.05, 0))
        a.tile("Body", Vector((2.86 * cos(pi * q), -1.35 + 3.08 * sin(pi * q), 2.85)), o, oval(.24, .2, 1, 6), .16, "glow_pink", "gold_dark", .35, .12, pair=True)

    # Thorax shield with facets of its own.
    a.blob("Body", *THORAX[:2], "shell", e=THORAX[2], n=18, k=10, paint=lambda x, f, z: "shell_light" if z > .55 else None)
    a.sweep("Body", [(2.36 * cos(pi * i / 14) * 1.02, .32 - .28 * sin(pi * i / 14), 2.9 + 2.35 * sin(pi * i / 14)) for i in range(15)], [(.17, .22)] * 15, "gold", n=5, up=(0, 1, 0), ends=(0, 0), paint=lambda t, s, v: "gold_light" if v > .3 else None)
    for x, f, w, h, slot in ((1.05, 1.35, .62, .5, "cut_a"), (1.55, .75, .5, .42, "cut_b"), (.6, .62, .42, .4, "cut_c")):
        p, m = skin(THORAX, "t", x, f)
        a.tile("Body", p, m, [(-w, 0), (-w * .5, -h), (w * .5, -h), (w, 0), (w * .5, h), (-w * .5, h)], .2, slot, "cut_d", .3, .2, up=(0, 1, 0), pair=True)
    a.horn("Body", [(1.95, 1.9, 4.6), (2.45, 2.2, 4.95), (2.65, 2.55, 5.45)], .36, ("gold", "gold_light"), True, 6, 2)

    # Upper horn: faceted crystal, lit core, gold collar, side tines.
    up = [Vector(q) for q in ((0, 1.35, 5.1), (0, 1.75, 6.5), (0, 2.75, 7.65), (0, 4.15, 8.05), (0, 5.35, 7.55))]
    a.sweep("Body", up, [(.78, .86), (.62, .7), (.5, .55), (.36, .4), (.03, .03)], "cyan", n=6, steps=2, ends=(0, 0),
            paint=lambda t, s, v: "glow_crystal" if t > .78 else "ice" if v > .6 else "cyan_dark" if s * v < -.3 else None)
    a.ring("Body", (0, 1.38, 5.35), (0, .22, 1), .82, .2, "gold", 12, 5)
    a.ring("Body", (0, 1.75, 6.5), (0, .5, 1), .66, .13, "gold_light", 10, 4)
    for k, x in ((1, .0), (2, .0)):
        c = up[k].lerp(up[k + 1], .55)
        d = (up[k + 1] - up[k]).normalized()
        w = Vector((0, -d.z, d.y))
        a.horn("Body", [c + Vector((.3, 0, 0)), c + Vector((.72, 0, 0)) - w * .15, c + Vector((.95, 0, 0)) - w * .75 + d * .2], .24, ("cyan", "glow_crystal"), True, 5, 1)
    for x, f, z, h, lean in ((.82, .95, 5.15, 1.35, .45), (.55, .35, 5.3, 1.0, .3)):
        a.horn("Body", [(x, f, z - .3), (x + lean * .6, f - .1, z + h * .55), (x + lean, f - .15, z + h)], .3, ("cyan_dark", "cyan", "glow_core"), True, 5, 1)

    # Head: small, round, extremely determined.
    a.blob("Head", *HEAD[:2], "shell_light", e=HEAD[2], n=18, k=10, paint=lambda x, f, z: "face" if f > .35 and z < .5 else None)
    a.eyes("Head", (.94, 4.0, 3.72), (.48, 1, .12), .66, .74, skin="shell", lid=.42, slope=.34, look=(-.1, -.04), tilt=4, n=13, e=.9)
    a.sweep("Head", [(-.5, 4.22, 2.88), (-.24, 4.3, 2.76), (0, 4.31, 2.8), (.24, 4.3, 2.76), (.5, 4.22, 2.9)], [.04, .08, .08, .08, .04], "mouth", n=5, steps=1, ends=(0, 0))
    for sx in (1, -1):
        p, m = skin(HEAD, "f", 1.12 * sx, 2.92)
        a.tile("Head", p, m, oval(.28, .16, .95, 8), .05, "blush", inset=.18, wall=.15)
    # Lower horn rises to meet the crystal; mandibles frame the smile.
    a.sweep("Head", [(0, 3.75, 4.35), (0, 4.65, 4.55), (0, 5.55, 5.1), (0, 6.0, 6.0)], [(.5, .46), (.42, .4), (.3, .3), (.03, .03)], "gold", n=7, steps=2, ends=(0, 0), paint=lambda t, s, v: "gold_light" if v > .5 else "gold_dark" if v < -.6 else None)
    a.horn("Head", [(0, 4.95, 4.75), (0, 4.95, 5.2), (0, 5.15, 5.6)], .2, ("gold_light",), n=5, steps=1)
    a.ring("Head", (0, 4.02, 4.4), (0, 1, .15), .5, .12, "gold_light", 10, 4)
    a.horn("Head", [(.62, 4.0, 2.62), (1.0, 4.65, 2.45), (.72, 5.15, 2.5), (.3, 5.2, 2.6)], .24, ("gold", "gold_light"), True, 6, 2)
    # Fan antennae.
    a.sweep("Head", [(1.35, 3.35, 4.45), (2.1, 3.75, 5.1), (2.5, 4.0, 5.75)], [.12, .1, .1], "shell_light", True, n=5, ends=(0, 0))
    for i in range(3):
        a.blob("Head", (2.42 + .13 * i, 3.95 + .06 * i, 5.72 + .27 * i), (.34 - .05 * i, .3 - .04 * i, .17), ("gold", "gold_light", "gold")[i], True, .85, 8, 4)
    a.b.gem("Head", P(2.8, 4.12, 6.62), (.3, .3, .5), slot="glow_crystal", mirror=True)

    # Six armoured legs. The middle pair belongs to the hull.
    for bone, hip, knee, foot, d in (("Leg_F_L", (1.6, 1.5, 1.75), (2.85, 2.4, 2.35), (3.2, 3.0, .32), (.3, 1)), ("Body", (1.9, -.2, 1.75), (3.35, -.1, 2.4), (3.8, .1, .32), (1, .25)), ("Leg_B_L", (1.8, -1.8, 1.75), (3.0, -2.75, 2.35), (3.4, -3.3, .32), (.6, -1))):
        h, k, t = (Vector(q) + Vector((0, 0, SINK if bone == "Body" else 0)) for q in (hip, knee, foot))
        a.sweep(bone, [h, h.lerp(k, .55) + Vector((0, 0, .12)), k], [.58, .62, .42], "shell", True, n=8, ends=(0, 0), paint=lambda t, s, v: "shell_light" if v > .4 else None)
        a.blob(bone, k, (.5, .5, .48), "gold", True, .95, 9, 5)
        a.sweep(bone, [k, k.lerp(t, .5), t], [.42, .5, .36], "shell_light", True, n=8, up=(0, 1, 0), ends=(0, 0), paint=lambda q, s, v: "gold" if q > .8 else None)
        o = Vector((d[0], d[1], 0)).normalized()
        w = Vector((-o.y, o.x, 0))
        a.blob(bone, t + o * .15 - Vector((0, 0, .08)), (.42, .42, .22), "shell_dark", True, .85, 8, 4)
        for g in (1, -1):
            a.horn(bone, [t + o * .25 + w * .18 * g, t + o * .75 + w * .34 * g + Vector((0, 0, .02)), t + o * 1.02 + w * .4 * g - Vector((0, 0, .24))], .17, ("gold", "gold_light"), True, 5, 1)
    a.lower(SINK)
    a.finish()
