"""Coin Koi (asset key Coincub), a prosperous Gilded Vault carp that strolls about on its fins.

Pearl face with a vermilion brow mark, a coat of overlapping gold coins and a veil tail held up like a fan.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, oval, skin, wrap
from generators.blocks import P

PALETTE = {
    "pearl": "fff4e6", "pearl_shade": "f3d3c0", "red": "f0452f", "red_light": "ff7a4c", "red_dark": "b82432",
    "gold": "ffb22e", "gold_light": "ffcb4e", "gold_dark": "d67f22", "gold_deep": "96501c", "blush": "ff9d93",
    "ink": "22101c", "eye": "ffffff", "iris": "d0402c", "iris_light": "ffb84a", "spark": "ffffff", "mouth": "701c2c",
    
}
PIVOTS = {
    "Leg_F_L": P(1.45, .95, 2.5), "Leg_F_R": P(-1.45, .95, 2.5),
    "Leg_B_L": P(1.25, -1.35, 2.5), "Leg_B_R": P(-1.25, -1.35, 2.5),
}
BODY = ((0, .1, 3.95), (2.15, 2.75, 2.25), .86)


def build(b):
    a = Art(b)
    a.blob("Body", *BODY[:2], "red", e=BODY[2], n=18, k=10, paint=lambda x, f, z: "pearl" if f > .34 or z < -.45 else "gold_dark" if z < .55 else None)

    def coin(p, n, r, tilt=.24):
        """Round scale: struck rim, bright face and a square hole."""
        m = (n + Vector((0, tilt, 0))).normalized()
        a.tile("Body", p - m * .04, m, oval(r, r, 1, 9), .13, "gold", "gold_dark", .16, up=(0, 1, 0), pair=abs(p.x) > .2)
        a.tile("Body", p + m * .085, m, oval(r * .64, r * .64, 1, 7), .06, "gold_light", "gold", .14, up=(0, 1, 0), pair=abs(p.x) > .2)
        a.tile("Body", p + m * .145, m, [(-r * .2, -r * .2), (r * .2, -r * .2), (r * .2, r * .2), (-r * .2, r * .2)], .03, "gold_deep", up=(0, 1, 0), pair=abs(p.x) > .2)
    for row, f in enumerate((-2.0, -1.3, -.55, .2)):
        for k in range(4 if row % 2 else 5):
            t = (4 if row % 2 else -10) + 26 * k
            if t < 90:
                coin(*wrap(BODY, f, t), .62 if row else .52)

    # Peduncle and a tall veil tail facing the viewer.
    a.sweep("Body", [(0, -1.9, 4.2), (0, -3.1, 4.75), (0, -3.75, 5.75)], [(1.4, 1.45), (.95, 1.0), (.62, .5)], "red", n=12, steps=2, paint=lambda t, s, v: "pearl" if v < -.4 else "gold" if t > .8 else None)
    for z, f, r in ((5.45, -2.55, .5), (5.95, -3.2, .38)):
        coin(Vector((0, f + .1, z + .12)), Vector((0, .3, 1)).normalized(), r)
        coin(Vector((.95 * r / .5, f - .1, z - .45)), Vector((1, 0, .5)).normalized(), r * .9)
    count, steps = 15, 5

    def veil(u, v):
        q = u * 1.42
        reach = 2.9 * (.66 + .46 * abs(u) ** .9 - .07 * cos(u * 22)) * v
        return Vector((sin(q) * reach * 1.12, -3.8 - .95 * v ** 1.5 + .16 * sin(u * 14) * v, 5.55 + cos(q) * reach * (1 + .1 * v)))
    us = [-1 + 2 * i / (count - 1) for i in range(count)]
    a.sheet("Body", [[veil(u, j / steps) for j in range(steps + 1)] for u in us], lambda i, j: .3 - .036 * j,
            lambda i, j, _: "gold" if i < 0 else "pearl" if j == steps - 1 else "gold_light" if j == steps - 2 else ("red" if i % 2 else "red_light"))
    for i in range(1, count - 1, 2):
        a.sweep("Body", [veil(us[i], v) + Vector((0, 0, 0)) for v in (.05, .4, .78)], [(.13, .2), (.1, .18), (.03, .1)], "gold", n=4, up=(0, 1, 0), ends=(0, 0))
    a.ring("Body", (0, -3.78, 5.72), (0, -.45, 1), .62, .15, "gold_light", 12, 5)

    # Dorsal sail.
    def sail(u, v):
        f = 1.15 - 3.3 * u
        h = 1.75 * sin(pi * min(1, .16 + u * .86)) ** .7 * (1 + .1 * cos(u * 31))
        return Vector((.05 * sin(u * 9) * v, f - .95 * v * h / 1.5, wrap(BODY, max(-2.3, f), 90)[0].z - .15 + h * v))
    a.sheet("Body", [[sail(i / 10, j / 3) for j in range(4)] for i in range(11)], lambda i, j: .28 - .06 * j, lambda i, j, _: "gold" if i < 0 else "gold_light" if j == 2 else ("red" if i % 2 else "red_light"))

    # Pearl face: brow mark, cheeks, puckered smile, curling barbels.
    p, n = skin(BODY, "t", 0, 1.75)
    a.tile("Head", p - n * .06, n, oval(.86, .7, 1, 14), .13, "red", "red_light", .12, .3, up=(0, 1, 0), dome=.07)
    a.eyes("Head", (1.36, 2.3, 4.55), (.62, 1, .14), .74, .84, skin="red", lid=.74, slope=.12, look=(-.14, -.02), n=12, e=.9)
    for sx in (1, -1):
        p, n = skin(BODY, "f", 1.52 * sx, 3.35)
        a.tile("Head", p, n, oval(.38, .22, .95, 9), .06, "blush", inset=.18, wall=.15)
    a.blob("Head", (0, 2.72, 3.3), (.82, .42, .5), "pearl_shade", e=.9, n=12, k=6)
    a.blob("Head", (0, 3.02, 3.32), (.42, .16, .22), "mouth", e=.9, n=10, k=4)
    a.sweep("Head", [(-.72, 2.88, 3.5), (-.36, 3.08, 3.52), (0, 3.12, 3.46), (.36, 3.08, 3.52), (.72, 2.88, 3.5)], [.08, .15, .13, .15, .08], "red_light", n=7, steps=2)
    a.sweep("Head", [(-.62, 2.88, 3.36), (-.32, 3.06, 3.12), (0, 3.1, 3.04), (.32, 3.06, 3.12), (.62, 2.88, 3.36)], [.07, .13, .15, .13, .07], "red_light", n=7, steps=2)
    a.horn("Head", [(.72, 2.8, 3.42), (1.35, 3.2, 3.0), (1.95, 3.1, 3.05), (2.25, 2.85, 3.5), (2.05, 2.75, 3.85)], .13, ("gold", "gold_light"), True, 6, 2, tip=.05)
    a.horn("Head", [(.6, 2.85, 3.1), (.98, 3.15, 2.55), (1.45, 3.1, 2.4), (1.7, 2.9, 2.65)], .11, ("gold", "gold_light"), True, 6, 2, tip=.04)
    a.tile("Head", (.26, 2.9, 3.86), (.2, 1, .25), oval(.08, .06, 1, 6), .03, "red_dark", pair=True, wall=.08)
    # Gill cover: a gold crescent behind the cheek.
    gill = [wrap(BODY, .95 - .22 * cos(q * pi / 180 * 1.6), q, .05)[0] for q in (52, 34, 14, -6, -26)]
    a.sweep("Body", gill, [.05, .14, .18, .15, .05], "gold", True, n=6, steps=2, ends=(0, 0))

    # Fins as feet: a fleshy scaled stub flaring into a pleated web.
    for leg, x, f, k, a0 in (("Leg_F_L", 1.45, .95, 1, -.12), ("Leg_B_L", 1.25, -1.35, .88, -.3)):
        a.sweep(leg, [(x - .2, f, 3.3), (x + .2, f + .05, 2.3), (x + .38, f + .12, 1.35)], [.95 * k, .74 * k, .46 * k], "red", True, n=10, up=(0, 1, 0), paint=lambda t, s, v: "red_light" if t > .55 else None)
        rays = 9
        web = []
        for i in range(rays):
            q = pi * (a0 + .82 * i / (rays - 1))
            d = Vector((cos(q), sin(q), 0))
            r = (1.75 if i % 2 == 0 else 1.5) * k
            lift = .1 if i % 2 == 0 else 0
            c = Vector((x + .36, f + .12, 0))
            web.append([c + d * .2 + Vector((0, 0, 1.4)), c + d * r * .5 + Vector((0, 0, .72 + lift)), c + d * r * .82 + Vector((0, 0, .24 + lift)), c + d * r * 1.12 + Vector((0, 0, .08 + lift * .4))])
        a.sheet(leg, web, lambda i, j: .3 - .05 * j, lambda i, j, _: "gold" if i < 0 or j == 2 else ("red" if i % 2 else "red_light"), True)
    a.lower(.72)
    a.finish()
