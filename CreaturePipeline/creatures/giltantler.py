"""Gilded Pangolin (asset key GiltAntler), a shy treasure keeper of the Gilded Vault.

Upright and hunched under rows of overlapping gold scales set with rubies, it cradles a ruby almost too big for its claws.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, basis, curve, oval
from generators.blocks import P

PALETTE = {
    "gold": "ffa524", "gold_light": "ffc548", "gold_dark": "ec8420", "bronze": "bf6420", "bronze_dark": "8a431c",
    "skin": "ffd9bd", "skin_shade": "f0b294", "blush": "ff9a96", "ruby": "e3264f", "ruby_light": "ff6078", "ruby_dark": "9c1540",
    "ink": "22121a", "eye": "fffaf2", "iris": "7d3a1c", "iris_light": "f0a24a", "spark": "ffffff", "nose": "7a3240", "mouth": "6e2434",
    "claw": "fff0d4", "claw_shade": "d9ae84", "glow_ruby": "ff3a5e", "glow_hot": "ff9aa6",
}
PIVOTS = {"Leg_F_L": P(1.25, -.1, 1.9), "Leg_F_R": P(-1.25, -.1, 1.9)}
BODY = ((0, -.25, 3.45), (2.05, 1.85, 2.2), .9)
HEAD = ((0, .75, 6.35), (1.7, 1.65, 1.4), .84)


def build(b):
    a = Art(b)
    a.blob("Body", *BODY[:2], "bronze", e=BODY[2], n=18, k=10, paint=lambda x, f, z: "skin" if f > .3 and abs(x) < .7 else None)
    for i in range(4):
        w = .95 - .06 * abs(i - 1)
        a.band("Body", BODY, "f", [(-w, 3.75 - .5 * i), (0, 3.6 - .5 * i), (w, 3.75 - .5 * i)], .1, "skin_shade", steps=3)

    def scale(p, n, down, w, l, tone, gem=False, pair=False, bone="Body", lift=.24):
        """Broad ridged scale lying on the skin, its tip lifted over the next row."""
        p, n, down = Vector(p), Vector(n).normalized(), Vector(down)
        down = (down - n * n.dot(down)).normalized()
        tones = (("gold_light", "gold", "bronze"), ("gold", "gold_dark", "bronze"), ("gold_light", "gold", "bronze_dark"))[tone % 3]
        a.leaf(bone, p - down * l * .42 + n * .03, p + down * l * .62 + n * lift, w, n, tones, .2, pair, belly=.5)
        if gem:
            a.tile(bone, p + down * l * .1 + n * (.17 + lift * .5), n + down * -.18, [(0, -.62 * w), (.4 * w, -.05 * w), (.24 * w, .42 * w), (-.24 * w, .42 * w), (-.4 * w, -.05 * w)], .17, "ruby_light", "ruby", .4, .12, up=tuple(-down), pair=pair)

    # Back mantle: staggered rows from the shoulders to the rump.
    for row, z in enumerate((1.75, 2.4, 3.05, 3.7, 4.35, 4.95)):
        r = 1 - ((z - 3.45) / 2.3) ** 2
        for k in range(4 if row % 2 else 5):
            t = (12 if row % 2 else 0) + 24 * k
            # angle around the vertical axis, measured from straight back towards +x
            q = t * pi / 180
            e = 2 / BODY[2]
            d = (sin(q), -cos(q))
            zz = abs((z - 3.45) / 2.2)
            m = ((1 - min(.97, zz) ** e) / (abs(d[0] / 2.05) ** e + abs(d[1] / 1.85) ** e)) ** (1 / e)
            p = Vector((d[0] * m, -.25 + d[1] * m, z))
            n = Vector((d[0], d[1], (z - 3.45) * .28))
            scale(p, n, (0, 0, -1), .66 * (.74 + .26 * r), 1.25, row, gem=(k, row) in ((1, 1), (1, 3), (0, 4), (1, 5), (2, 2)), pair=t > 0)

    # Tail: heavy, scaled along the top, resting on the ground and curling to one side.
    path = [(0, -1.35, 2.3), (0, -2.7, 1.45), (.45, -3.95, 1.0), (1.45, -4.75, .95), (2.45, -4.6, 1.35), (2.9, -3.95, 1.95)]
    radii = [1.35, 1.12, .9, .7, .5, .22]
    a.sweep("Body", path, radii, "bronze", n=11, steps=2, paint=lambda t, s, v: "skin" if v < -.55 else None)
    fine, rad = curve(path, 4), curve([(r,) for r in radii], 4)
    for i in range(2, 20, 2):
        c, r = Vector(fine[i]), rad[i][0]
        d = (Vector(fine[i + 1]) - Vector(fine[i - 1])).normalized()
        s, u, _ = basis(d)
        for k, q in enumerate((90, 38, 142) if i % 4 else (64, 116, 12, 168)):
            o = s * cos(q * pi / 180) + u * sin(q * pi / 180)
            scale(c + o * r * .96, o, d, .74 * max(.42, r / 1.2), 1.3 * max(.5, r / 1.2), i // 2, gem=q == 90 and i in (4, 8, 12, 16))
    a.horn("Body", [fine[19], Vector(fine[20]) + Vector((.1, .25, .35)), Vector(fine[20]) + Vector((.0, .55, .8))], .3, ("gold", "gold_light"), n=6, steps=1)

    # Head: soft tapered snout, scaled cap, shy smile.
    a.sweep("Body", [(0, -.1, 4.9), (0, .3, 5.9)], [1.3, 1.2], "skin", n=12, up=(0, 1, 0), ends=(0, 0), paint=lambda t, s, v: "bronze" if v < .2 else None)
    a.blob("Head", *HEAD[:2], "skin", e=HEAD[2], n=18, k=10, paint=lambda x, f, z: "bronze" if (z > .3 and f < .55) or f < -.1 else None)
    a.sweep("Head", [(0, 1.7, 6.1), (0, 2.65, 5.88), (0, 3.45, 5.72), (0, 3.75, 5.74)], [(1.2, .92), (.82, .66), (.48, .42), (.36, .32)], "skin", n=12, steps=2, e=.9)
    a.blob("Head", (0, 3.82, 5.86), (.34, .24, .26), "nose", e=.9, n=9, k=5)
    a.tile("Head", (-.09, 4.02, 5.96), (0, 1, .5), oval(.1, .05, 1, 6), .03, "spark", jitter=0)
    a.sweep("Head", [(-.92, 2.35, 5.55), (-.6, 2.95, 5.38), (0, 3.25, 5.36), (.6, 2.95, 5.38), (.92, 2.35, 5.55)], [.03, .07, .08, .07, .03], "mouth", n=5, steps=2, ends=(0, 0))
    a.eyes("Head", (.96, 2.13, 6.55), (.55, 1, .14), .56, .64, skin="skin_shade", lid=.78, slope=-.14, look=(-.1, 0), n=13, e=.92, pupil=(.38, .54), iris_size=(.72, .82))
    a.tile("Head", (1.24, 2.12, 5.86), (.8, 1, -.05), oval(.34, .2, .95, 9), .05, "blush", inset=.18, wall=.25, pair=True)
    a.blob("Head", (1.62, .75, 6.35), (.24, .34, .42), "skin_shade", True, .9, 9, 5)
    # Rows follow the skull from the brow over the crown and down the nape.
    for row, (q, xs) in enumerate(((62, (0, .78)), (88, (.42, 1.12)), (114, (0, .85)), (140, (.45, 1.2)), (166, (0, .9)), (190, (.48, 1.25)))):
        for x in xs:
            t, k = q * pi / 180, (1 - min(.9, abs(x) / 1.72) ** 2.2) ** .45
            p = Vector((x, .75 + 1.62 * cos(t) * k, 6.35 + 1.4 * sin(t) * k))
            n = Vector((x * .55, cos(t), sin(t) * 1.15))
            scale(p, n, (x * .12, -sin(t), cos(t)), .6, 1.05, row, gem=row == 0 and x == 0, pair=x > 0, bone="Head", lift=.13)

    # Arms hug the great ruby.
    for k, t in enumerate((.18, .5, .8)):
        c = Vector((1.75, .25, 4.45)).lerp(Vector((2.1, 1.35, 3.45)), t)
        scale(c + Vector((.42, 0, .28)), (1, 0, .7), (.1, .6, -.7), .4, .8, k + 1, gem=False, pair=True)
    a.sweep("Body", [(1.5, .1, 4.65), (2.05, .75, 3.95), (1.85, 1.75, 3.45), (1.3, 2.3, 3.55)], [.62, .55, .44, .38], "skin", True, n=10, steps=2, paint=lambda t, s, v: "bronze" if t < .5 else None)
    a.blob("Body", (1.24, 2.38, 3.6), (.42, .4, .42), "skin", True, .88, 10, 6)
    for i in range(3):
        a.horn("Body", [(1.12, 2.55, 3.85 - .26 * i), (.78, 2.98, 3.88 - .28 * i), (.42, 3.12, 3.8 - .28 * i)], .16, ("claw_shade", "claw"), True, 6, 1)
    # Ruby: table, crown and pavilion cut as one stone.
    c, r = Vector((0, 2.35, 3.62)), 1.02
    n = 8
    rings = [(.95, .45), (.55, .86), (.2, 1.0), (-.95, .06)]
    vs = [c + Vector((cos(2 * pi * (i + .5) / n) * r * q, sin(2 * pi * (i + .5) / n) * r * q * .72, h * r)) for h, q in rings for i in range(n)]
    fs = [((j - 1) * n + i, (j - 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(1, 4) for i in range(n)]
    cs = [("glow_ruby", "ruby_light", "ruby")[(i + j) % 3] if j < 3 else ("ruby", "ruby_dark", "glow_ruby", "ruby_light")[i % 4] for j in range(1, 4) for i in range(n)]
    a.mesh("Body", vs, fs + [tuple(range(n)), tuple(range(3 * n, 4 * n))], cs + ["glow_hot", "ruby_dark"], jitter=0)

    # Stout legs with a scale skirt and digging claws.
    a.sweep("Leg_F_L", [(1.15, -.1, 2.3), (1.4, .1, 1.35), (1.42, .1, .5)], [1.0, .9, .8], "skin", True, .92, 12, (0, 1, 0), ends=(0, 0), paint=lambda t, s, v: "bronze" if t < .45 else None)
    for k, (o, z, w) in enumerate((((1, 0, .25), 1.5, .52), ((.72, .72, .25), 1.42, .46), ((.72, -.72, .25), 1.42, .46), ((0, 1, .25), 1.45, .44))):
        o = Vector(o)
        scale(Vector((1.38, .05, z)) + Vector((o.x, o.y, 0)) * .92, o, (0, 0, -1), w, .85, k, pair=True, bone="Leg_F_L")
    a.blob("Leg_F_L", (1.45, .42, .34), (.86, 1.1, .34), "skin_shade", True, .76, 13, 5)
    for i in (-1, 0, 1):
        a.horn("Leg_F_L", [(1.45 + i * .5, 1.25 - .14 * abs(i), .36), (1.46 + i * .56, 1.72 - .16 * abs(i), .34), (1.47 + i * .58, 1.98 - .2 * abs(i), .05)], .23, ("claw_shade", "claw"), True, 6, 1)
    a.finish()
