"""Slagback, the living blast furnace: an ankylosaur in slabs of cooled slag.

Ochre hide, blue-black armour with molten light between the slabs, shoulder spikes and a mace tail held high.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, basis, oval, skin
from generators.blocks import P

PALETTE = {
    "hide": "f0a038", "hide_light": "ffc968", "hide_dark": "b56426", "belly": "ffd596", "slag": "363b4a", "slag_light": "565e72",
    "slag_edge": "7c879d", "slag_dark": "23262f", "ivory": "fdeccb", "ivory_shade": "d8b98a",
    "ink": "17131c", "eye": "fff8e8", "iris": "cf4a1e", "iris_light": "ffab3a", "spark": "ffffff", "mouth": "4a1a1c", "beak": "8d6a4c", "beak_dark": "5d4438",
    "glow_lava": "ff6418", 
}
PIVOTS = {
    "Leg_F_L": P(1.95, 1.2, 2.2), "Leg_F_R": P(-1.95, 1.2, 2.2),
    "Leg_B_L": P(1.95, -2.2, 2.2), "Leg_B_R": P(-1.95, -2.2, 2.2),
}
BODY = ((0, -.55, 3.0), (2.75, 3.1, 1.7), .78)
CORE = ((0, -.6, 3.45), (2.72, 2.95, 1.85), .85)
HEAD = ((0, 3.25, 4.35), (1.95, 1.85, 1.55), .7)


def slab(w, h, k=0):
    """Uneven hexagonal slab outline."""
    j = [(1, .97, 1.04), (.96, 1.05, 1), (1.04, .98, .95)][k % 3]
    return [(-w * j[0], -h * .35), (-w * .5, -h * j[1]), (w * .55, -h), (w * j[2], -h * .3), (w * .8 * j[1], h * .62), (w * .1, h * j[0]), (-w * .82, h * .66)]


def build(b):
    a = Art(b)
    a.blob("Body", *BODY[:2], "hide", e=BODY[2], n=18, k=8, paint=lambda x, f, z: "belly" if z < -.45 else None)
    a.blob("Body", *CORE[:2], "glow_lava", e=CORE[2], n=14, k=8, paint=lambda x, f, z: "slag_dark" if z < -.15 else None)

    # Slag armour: heavy slabs with worn steel rims, each keeled, light leaking between them.
    rows = [(1.35, 1.0, .62), (.1, 1.14, .66), (-1.25, 1.12, .66), (-2.5, .92, .56)]
    for i, (f, w, h) in enumerate(rows):
        p, n = skin(CORE, "t", 0, f)
        a.tile("Body", p, n, slab(w, h, i), .34, "slag_light", "slag", .2, .25, up=(0, 1, 0), dome=.12)
        a.horn("Body", [p + n * .25, p + n * .95 + Vector((0, -.25, 0)), p + n * 1.45 + Vector((0, -.75, 0))], .42 - .03 * i, ("slag", "slag_edge", "ivory"), n=6, steps=1)
        g = f - .1
        q, m = skin(CORE, "t", 1.72 if i < 3 else 1.5, g)
        a.tile("Body", q, m, slab(.68, .56, i + 1), .36, "slag", "slag_dark" if i % 2 else "slag_light", .22, .3, up=(0, 1, 0), turn=6, pair=True, dome=.14)
        q, m = skin(CORE, "s", f - .55 if i < 3 else f + .1, 4.42)
        a.tile("Body", q, m, slab(.56, .4, i + 2), .32, "slag_light" if i % 2 else "slag", "slag_dark", .22, .3, turn=-8, pair=True)
    # Flank skirt and spikes.
    for i, f in enumerate((1.55, .3, -1.0, -2.25)):
        p, n = skin(CORE, "s", f, 3.45)
        a.tile("Body", p, n, slab(.62, .5, i), .32, "slag_light" if i % 2 else "slag", "slag_dark", .2, .3, pair=True)
        big = 1.55 if i == 0 else 1.05
        a.horn("Body", [p + n * .15, p + n * big * .6 + Vector((0, .1, .02)), p + n * big + Vector((0, .5 if i == 0 else -.3, .28))], .46 if i == 0 else .34,
               ("slag_dark", "ivory_shade", "ivory"), True, 7, 2)
    for f, z in ((.9, 2.1), (-.7, 2.0), (.1, 1.75)):
        p, n = skin(BODY, "s", f, z)
        a.tile("Body", p, n, oval(.3, .22, .9, 7), .1, "hide_dark", "hide", .25, .15, pair=True)

    for i, (x, z) in enumerate(((0, 4.25), (1.35, 4.2), (.75, 3.5))):
        p, n = skin(CORE, "b", x, z)
        a.tile("Body", p, n, slab(.7, .42, i), .3, "slag" if i else "slag_light", "slag_dark", .22, .3, pair=x > 0)

    # Tail and molten mace.
    tail = [(0, -2.7, 3.0), (0, -3.9, 2.75), (.15, -5.0, 3.3), (.4, -5.65, 4.6), (.55, -5.5, 5.9)]
    a.sweep("Body", tail, [(1.4, 1.1), (1.0, .85), (.72, .65), (.55, .52), (.5, .5)], "hide", n=10, steps=2, paint=lambda t, s, v: "belly" if v < -.55 else None)
    for i, (c, d, r) in enumerate((((0, -3.7, 2.82), (0, 1, .15), 1.12), ((.08, -4.55, 3.02), (-.1, 1, -.35), .9), ((.28, -5.35, 3.9), (-.2, .55, -1), .72))):
        s, u, n = basis(d)
        for q in range(-2, 3):
            t = pi / 2 + q * .62
            o = s * cos(t) + u * sin(t)
            a.tile("Body", Vector(c) + o * r * (.92 if i else .88), o, slab(.42 - .06 * i, .5 - .05 * i, q + 2), .22, "slag" if q % 2 else "slag_light", "slag_dark", .22, .2, up=n)
    mace = Vector((.6, -5.35, 7.0))
    a.blob("Body", mace, (1.08, 1.08, 1.02), "glow_lava", e=.95, n=10, k=6)
    for i, (az, el, w) in enumerate([(0, 20, .72), (72, 5, .7), (144, 25, .72), (216, 0, .7), (288, 18, .72), (36, -38, .58), (110, -42, .58), (180, -36, .58), (252, -42, .58), (325, -36, .58), (20, 78, .62), (108, 52, .5), (250, 55, .5)]):
        z, t = el * pi / 180, az * pi / 180
        o = Vector((cos(t) * cos(z), sin(t) * cos(z), sin(z)))
        a.tile("Body", mace + o * .98, o, slab(w * .86, w * .8, i), .36, "slag_light" if i % 3 == 0 else "slag", "slag_dark", .26, .2, turn=i * 37, dome=.16)
        if i in (0, 1, 2, 3, 4, 10):
            a.horn("Body", [mace + o * 1.3, mace + o * 1.62, mace + o * 2.0], .27, ("slag_edge", "ivory"), n=6, steps=1)

    # Head: grumpy beaked face under a riveted skullcap.
    a.sweep("Body", [(0, 1.4, 3.6), (0, 2.6, 4.0)], [(1.5, 1.2), (1.4, 1.15)], "hide", n=14, ends=(0, 0), paint=lambda t, s, v: "belly" if v < -.5 else None)
    a.blob("Head", *HEAD[:2], "hide", e=HEAD[2], n=18, k=9, taper=(.04, 0), paint=lambda x, f, z: "belly" if z < -.45 else "hide_light" if z > .3 and f > .5 else None)
    a.blob("Head", (0, 4.75, 3.85), (1.35, 1.0, .92), "hide_light", e=.7, n=16, k=8, paint=lambda x, f, z: "belly" if z < -.3 else None)
    # Hooked parrot beak caps the muzzle.
    a.sweep("Head", [(0, 4.75, 4.62), (0, 5.5, 4.42), (0, 6.0, 3.95), (0, 6.12, 3.42), (0, 5.95, 3.1)], [(.62, .3), (1.08, .5), (.86, .46), (.42, .28), (.06, .06)], "beak", n=12, steps=2, up=(0, 1, .6), e=.8,
            paint=lambda t, s, v: "beak_dark" if t > .62 else None, ends=(0, 0))
    a.tile("Head", (.42, 5.62, 4.78), (.35, .7, 1), oval(.15, .1, 1, 7), .04, "ink", pair=True, wall=.1)
    a.sweep("Head", [(-1.38, 4.55, 4.02), (-1.05, 5.25, 3.62), (-.4, 5.72, 3.5), (.4, 5.72, 3.5), (1.05, 5.25, 3.62), (1.38, 4.55, 4.02)], [.05, .1, .1, .1, .1, .05], "mouth", n=6, steps=2, ends=(0, 0))
    a.eyes("Head", (1.2, 4.93, 4.98), (.42, 1, .14), .62, .66, n=12, skin="slag", lid=.36, slope=.32, look=(-.1, -.06), tilt=4)
    # Skullcap slabs, brow studs, cheek and crown horns.
    for i, (x, f, w, h) in enumerate(((0, 4.15, .72, .5), (0, 3.1, .85, .58), (1.25, 3.35, .55, .62), (1.05, 2.2, .6, .5), (0, 2.05, .55, .45))):
        p, n = skin(HEAD, "t", x, f)
        a.tile("Head", p, n, slab(w, h, i), .28, "slag_light" if i in (0, 3) else "slag", "slag_dark" if i in (0, 3) else "slag_edge", .2, .3, up=(0, 1, 0), pair=x > 0)
    a.horn("Head", [(1.65, 2.6, 5.3), (2.35, 2.3, 5.85), (2.75, 1.75, 6.6)], .5, ("slag", "slag_edge", "ivory"), True, 7, 2)
    a.horn("Head", [(1.75, 3.3, 3.7), (2.45, 3.4, 3.35), (2.95, 3.0, 3.25)], .42, ("slag", "ivory_shade", "ivory"), True, 7, 2)
    a.horn("Head", [(0, 4.9, 4.9), (0, 5.2, 5.45), (0, 5.15, 5.9)], .34, ("slag", "ivory"), n=6, steps=2)
    for x, z in ((1.88, 4.3), (1.75, 4.75)):
        a.tile("Head", (x + .06, 3.9 - (4.75 - z) * .4, z - .35), (1, .3, 0), oval(.16, .16, 1, 6), .1, "hide_dark", pair=True, wall=.1)

    # Pillar legs with slag kneecaps and blunt claws.
    for leg, f, k in (("Leg_F_L", 1.2, 1), ("Leg_B_L", -2.2, 1.08)):
        a.sweep(leg, [(1.85, f, 2.6), (2.1, f + .05, 1.5), (2.12, f + .08, .55)], [.98 * k, .86 * k, .88 * k], "hide", True, .85, 12, (0, 1, 0), paint=lambda t, s, v: "hide_dark" if t > .75 else None)
        a.blob(leg, (2.14, f + .22, .32), (.98 * k, 1.0 * k, .32), "hide_dark", True, .72, 12, 5)
        a.tile(leg, (2.95 * (1 + .02 * k), f + .1, 1.45), (1, .1, .1), slab(.5, .5, 1), .22, "slag_light", "slag_dark", .22, .25, pair=True)
        for i in (-1, 0, 1):
            a.blob(leg, (2.14 + i * .56, f + 1.06 * k - .14 * abs(i), .26), (.29, .34, .26), "ivory", True, .8, 8, 5)
    a.finish()
