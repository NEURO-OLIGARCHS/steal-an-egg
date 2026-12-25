"""Magmole, a stout star-nosed digger of the Volcanic Ascent.

Cocoa fur with a sand belly, twisted drill claws with molten flutes, copper goggles with obsidian lenses and a crust of
cooled lava slabs across the back.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, basis, oval, skin
from generators.blocks import P

PALETTE = {
    "fur": "9a5a40", "fur_light": "c98a5e", "fur_dark": "633a34", "sand": "f0c795", "sand_shade": "d29a6c",
    "copper": "d9783a", "copper_light": "ffb277", "copper_dark": "8f4527", "lens": "2a2038", "lens_light": "4b3a66",
    "strap": "3a2630", "rock": "3d3542", "rock_light": "5a4e5e", "rock_dark": "28222e",
    "steel": "5b5266", "steel_light": "857a92", "pink": "ff7d8f", "pink_dark": "d1506c", "ink": "1c1320",
    "tooth": "fff4df", "mouth": "4d1826", "spark": "ffffff", "pad": "e58a7c",
    "glow_lava": "ff6a1a", "glow_hot": "ffd23a", "glow_nose": "ff5d7a", "glow_eye": "ffb52e",
}
PIVOTS = {"Leg_F_L": P(1.15, -.1, 1.35), "Leg_F_R": P(-1.15, -.1, 1.35)}
BODY = ((0, -.35, 3.05), (2.45, 2.15, 2.35), .74)
HEAD = ((0, .45, 6.1), (2.45, 2.05, 1.75), .72)


def build(b):
    a = Art(b)

    # Pear body and a big soft head.
    a.blob("Body", *BODY[:2], "fur", e=BODY[2], n=20, k=11, paint=lambda x, f, z: "sand" if f > .35 and abs(x) < .68 and z < .7 else "fur_dark" if f < -.55 else None)
    a.blob("Head", *HEAD[:2], "fur", e=HEAD[2], n=20, k=10, paint=lambda x, f, z: "fur_light" if z > .68 else None)
    for x, z, r in ((0, 4.75, .85), (.78, 4.55, .72), (.4, 4.05, .62), (1.35, 4.2, .55)):
        a.blob("Body", (x, 1.5 - .22 * x, z), (r, .55, r * .72), "sand", x > 0, .8, 10, 6)
    for i in range(3):
        w = .9 - .16 * i
        a.band("Body", BODY, "f", [(-w, 3.0 - .5 * i), (0, 2.84 - .5 * i), (w, 3.0 - .5 * i)], .09, "sand_shade", steps=3)

    # Snout, buck teeth and the glowing star.
    a.sweep("Head", [(0, 1.6, 5.75), (0, 2.8, 5.7), (0, 3.75, 5.62), (0, 4.25, 5.62)], [(1.5, 1.05), (1.15, .85), (.72, .6), (.42, .4)], "fur_light", e=.85, n=14, steps=2,
            paint=lambda t, s, v: "sand" if v < .1 else None)
    a.blob("Head", (1.05, 2.2, 5.3), (.85, .75, .62), "sand", True, .8, 12, 7)
    centre, tilt = Vector((0, 4.42, 5.66)), Vector((0, 1, .12)).normalized()
    s, u, n = basis(tilt)
    for i in range(10):
        q = 2 * pi * (i + .5) / 10
        d = s * cos(q) + u * sin(q)
        k = 1.24 if i % 2 else 1.02
        a.sweep("Head", [centre + d * .2, centre + d * .62 * k + n * .02, centre + d * k + n * .3], [.2, .17, .09], "glow_nose", n=5, up=tuple(n), ends=(0, 1),
                paint=lambda t, *_: "pink" if t > .6 else None)
    a.blob("Head", centre + n * .1, (.42, .32, .4), "pink", e=.9, n=10, k=6)
    a.blob("Head", centre + n * .32 + Vector((-.14, 0, .15)), (.11, .1, .11), "spark", e=1, n=6, k=4)
    a.sweep("Head", [(-1.15, 2.85, 5.0), (-.6, 3.0, 4.72), (0, 3.05, 4.66), (.6, 3.0, 4.72), (1.15, 2.85, 5.0)], [.05, .1, .12, .1, .05], "mouth", n=6, steps=2, ends=(0, 0))
    a.blob("Head", (0, 2.2, 4.72), (1.05, .8, .42), "sand", e=.75, n=14, k=6)
    for x in (-.2, .2):
        a.b.box("Head", P(x, 3.1, 4.5), (.36, .16, .52), bevel=.05, slot="tooth", jitter=0)
    for x, z in ((1.0, 5.5), (1.15, 5.25)):
        a.sweep("Head", [(x, 3.0, z), (x + .9, 3.2, z + (z - 5.3) * .9)], [.05, .02], "ink", True, n=4, ends=(0, 0))

    # Obsidian goggles. The heat of the eyes shows through the lens.
    for sx in (1, -1):
        c, look = Vector((1.18 * sx, 2.28, 6.85)), Vector((.3 * sx, 1, .16))
        s, u, n = basis(look)
        a.tile("Head", c, look, oval(1.12, 1.08, 1, 14), .34, "copper", "copper_dark", .1, .9)
        a.ring("Head", c + n * .34, look, .95, .15, "copper_light", 14, 5)
        a.tile("Head", c + n * .32, look, oval(.88, .84, 1, 12), .08, "lens", inset=.1)
        a.tile("Head", c + n * .4 + u * -.02 - s * sx * .06, look, oval(.55, .62, .85, 10), .05, "glow_eye", inset=.1)
        a.tile("Head", c + n * .45 + u * -.02 - s * sx * .06, look, oval(.3, .42, .85, 8), .05, "ink", inset=.1)
        a.tile("Head", c + n * .5 + u * .22 - s * .2, look, oval(.17, .17, 1, 7), .04, "spark", inset=.1)
        a.tile("Head", c + n * .41 + u * -.56 + s * .42, look, [(-.2, -.02), (.16, .16), (.24, .1), (-.1, -.12)], .03, "lens_light")
        # heavy brow of fur keeps the look determined
        a.sweep("Head", [c + n * .42 + u * .58 - s * sx * .85, c + n * .46 + u * .88, c + n * .28 + u * 1.1 + s * sx * .85], [(.2, .16), (.32, .22), (.12, .1)], "fur_dark", n=7, up=tuple(n), steps=2)
        for i in range(4):
            q = pi * (.25 + i * .5)
            a.tile("Head", c + n * .47 + (s * cos(q) + u * sin(q)) * .97, look, oval(.11, .11, 1, 6), .06, "copper_dark")
    a.b.box("Head", P(0, 2.55, 6.85), (.5, .3, .34), bevel=.08, slot="copper", jitter=0)
    strap = []
    for t in range(17):
        q = .22 * pi - (pi * 1.44) * t / 16
        strap.append((2.55 * abs(cos(q)) ** .72 * (1 if cos(q) > 0 else -1), .45 + 2.12 * (abs(sin(q)) ** .72 * (1 if sin(q) > 0 else -1)), 6.74 + .1 * sin(q)))
    a.sweep("Head", strap, [(.11, .34)] * 17, "strap", n=6, ends=(0, 0))
    a.b.box("Head", P(0, -1.78, 6.62), (.75, .22, .85), bevel=.08, slot="copper", jitter=0)
    a.b.box("Head", P(0, -1.88, 6.62), (.4, .16, .48), bevel=.04, slot="strap", jitter=0)
    # Little ears and a singed tuft.
    a.blob("Head", (2.05, -.1, 7.35), (.5, .3, .52), "fur_dark", True, .85, 10, 6, rot=(0, 30, 0))
    a.blob("Head", (2.12, .14, 7.4), (.3, .16, .33), "pad", True, .85, 8, 5, rot=(0, 30, 0))
    for x, f, h, w in ((0, .9, 1.15, .5), (.4, .6, .85, .42), (-.42, .65, .9, .42), (.1, .2, .8, .45)):
        a.leaf("Head", (x * .7, f, 7.65), (x * 1.7, f - .35, 7.75 + h), w * .6, (0, 1, .4), ("fur_light", "fur", "fur_dark"), .22)

    # Cooled crust over the back with lava showing between the slabs.
    a.blob("Body", (0, -1.75, 3.65), (1.75, .75, 1.75), "glow_lava", e=.75, n=14, k=8)
    slabs = [(0, 4.75, .8, .55, 0), (1.05, 4.6, .62, .5, -14), (.62, 3.7, .6, .52, 6), (-.62, 3.62, .62, .55, -5), (1.72, 3.55, .5, .55, -10), (0, 2.75, .68, .48, 4), (1.2, 2.7, .55, .45, 12)]
    for i, (x, z, w, h, turn) in enumerate(slabs):
        hull = ((0, -1.75, 3.65), (1.8, .8, 1.8), .75)
        p, n = skin(hull, "b", x, z)
        pts = [(-w, -h * .5), (-w * .55, -h), (w * .5, -h * .95), (w, -h * .3), (w * .85, h * .65), (w * .2, h), (-w * .75, h * .75)]
        a.tile("Body", p, n, pts, .34, "rock_light" if i % 3 == 0 else "rock", "rock_dark", .24, .3, turn=turn, pair=x > 1, dome=.1)
    a.sweep("Body", [(0, -2.2, 1.6), (0, -3.0, 1.45), (0, -3.6, 1.8), (0, -3.95, 2.35)], [.42, .36, .28, .2], "pad", n=9, steps=2, paint=lambda t, s, v: "pink_dark" if int(t * 7) % 2 else None)

    # Belt with an ore buckle.
    ring = [(2.5 * abs(cos(q)) ** .74 * (1 if cos(q) > 0 else -1), -.35 + 2.2 * abs(sin(q)) ** .74 * (1 if sin(q) > 0 else -1), 1.95) for q in [2 * pi * i / 16 for i in range(17)]]
    a.sweep("Body", ring, [(.12, .26)] * 17, "strap", n=5, ends=(0, 0))
    a.tile("Body", (0, 1.86, 1.95), (0, 1, 0), oval(.62, .48, .7, 10), .16, "copper", "copper_light", .16, .2)
    a.tile("Body", (0, 2.0, 1.95), (0, 1, 0), [(-.3, -.1), (0, -.3), (.3, -.1), (.2, .24), (-.2, .24)], .14, "glow_hot", inset=.3)

    # Raised digger arms: huge palms with three molten drills each.
    a.sweep("Body", [(1.9, .1, 4.25), (3.0, .45, 3.85), (3.35, 1.35, 3.8), (3.2, 2.1, 4.15)], [.72, .74, .7, .78], "fur", True, .9, 12, steps=2, paint=lambda t, s, v: "fur_dark" if t > .6 else None)
    a.blob("Body", (3.2, 2.35, 4.3), (.98, .68, .92), "fur_dark", True, .8, 14, 8)
    a.blob("Body", (3.1, 2.75, 4.05), (.62, .45, .55), "pad", True, .85, 10, 6)
    a.ring("Body", (3.3, 1.72, 4.0), (-.1, 1, .3), .86, .17, "copper", 14, 5, True)
    for dx, dz, r, size, sx in ((0, .5, .52, 2.5, 0), (-.72, .08, .4, 1.75, -.35), (.74, .1, .4, 1.8, .35)):
        base = Vector((3.2 + dx, 2.7, 4.3 + dz))
        a.ring("Body", base + Vector((0, .02, .02)), (sx * .4, 1, .32), r * .98, .12, "steel_light", 9, 4, True)
        a.drill("Body", base, base + Vector((sx * .55 - .1, 1, .34)).normalized() * size, r, ("steel", "glow_lava", "glow_hot"), True)

    # Short digging feet.
    a.sweep("Leg_F_L", [(1.15, -.1, 1.6), (1.3, .05, .9), (1.32, .1, .4)], [.88, .8, .72], "fur_dark", True, .9, 12)
    a.blob("Leg_F_L", (1.35, .55, .36), (.85, 1.15, .36), "pad", True, .75, 14, 6)
    for i in (-1, 0, 1):
        a.horn("Leg_F_L", [(1.35 + i * .5, 1.35 - .12 * abs(i), .4), (1.36 + i * .56, 1.85 - .15 * abs(i), .36), (1.37 + i * .6, 2.15 - .18 * abs(i), .12)], .24, ("steel", "steel_light"), True, 6, 1)
    a.finish()
