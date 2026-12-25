"""Cindernewt, the smallest Volcanic Ascent hatchling: a wide-mouthed fire salamander kit.

Coral hide under a cooled charcoal saddle with amber blotches, and a crest of living flame plates from brow to tail tip.
"""
from math import cos, pi, sin


from creatures._volcano_kit import Art, oval, skin
from generators.blocks import P

PALETTE = {
    "coral": "f0553c", "coral_light": "ff7a55", "coral_dark": "c23a30", "peach": "ffd29a", "peach_shade": "f5a870",
    "char": "3b2f3c", "char_dark": "271f2b", "amber": "ff9a1f", "amber_light": "ffbe45",
    "ink": "1d1420", "eye": "fff8ea", "iris": "e08a12", "iris_light": "ffd84a", "spark": "ffffff",
    "blush": "ff8f86", "mouth": "5c1a26", "tongue": "ff8c92", "tooth": "fff3dc", "toe": "ffc163",
    "glow_flame": "ff7a1c", "glow_hot": "ffd83d",
}
PIVOTS = {
    "Leg_F_L": P(1.45, .75, 1.75), "Leg_F_R": P(-1.45, .75, 1.75),
    "Leg_B_L": P(1.45, -1.75, 1.75), "Leg_B_R": P(-1.45, -1.75, 1.75),
}
BODY = ((0, -.55, 2.3), (1.85, 2.5, 1.5), .72)
HEAD = ((0, 1.75, 4.75), (2.8, 2.0, 1.75), .66)


def blotch(w, h):
    """Lopsided salamander spot."""
    return [(w * cos(i * pi / 4) * q, h * sin(i * pi / 4) * q) for i, q in enumerate((1.1, .82, 1.0, 1.12, .9, 1.05, .8, .95))]


def build(b):
    a = Art(b)

    # Bean body: peach belly, coral flanks and a charcoal saddle.
    a.blob("Body", *BODY[:2], "coral", e=BODY[2], n=20, k=11,
           paint=lambda x, f, z: "peach" if z < -.3 and abs(x) < .72 else "char" if z > .62 else None)
    a.blob("Body", (0, .95, 3.0), (1.55, 1.25, 1.25), "coral", e=.8, n=14, k=8, paint=lambda x, f, z: "peach" if f > .35 and abs(x) < .7 else None)
    for i in range(3):
        w = .95 - .12 * i
        a.band("Body", BODY, "f", [(-w, 2.2 - .36 * i), (-w * .5, 2.12 - .36 * i), (0, 2.1 - .36 * i), (w * .5, 2.12 - .36 * i), (w, 2.2 - .36 * i)], .1, "peach_shade")
    for f, z, w, h, turn in ((.35, 3.0, .52, .34, 20), (-.95, 2.95, .62, .4, -12), (-2.1, 2.85, .45, .34, 25), (-.3, 2.1, .3, .22, 0), (-1.6, 2.0, .34, .24, 30)):
        p, n = skin(BODY, "s", f, z)
        a.tile("Body", p, n, blotch(w, h), .07, "amber" if z > 2.5 else "coral_dark", "amber_light" if z > 2.5 else None, .2, .12, turn=turn, pair=True)

    # Tail: thick root, high curl and an ember flame on the tip.
    tail = [(0, -2.2, 2.3), (.1, -3.5, 2.15), (.45, -4.7, 2.9), (.75, -5.0, 4.3), (.65, -4.55, 5.5)]
    a.sweep("Body", tail, [(1.25, 1.1), (1.05, .95), (.8, .75), (.58, .58), (.4, .4)], "coral", n=12, steps=4,
            paint=lambda t, s, v: "char" if v > .55 or t > .84 else "peach" if v < -.6 else None)
    for i, t in enumerate(((1.0, -3.2, 2.35), (1.0, -4.55, 3.05))):
        a.tile("Body", (t[0] + .02, t[1], t[2]), (1, -.2, .2), oval(.36, .24, .9, 8), .06, "amber", "amber_light", .2, .2)
    a.flame("Body", (.65, -4.55, 5.35), (.75, -4.15, 7.7), 1.5, (0, 1, .1), ("glow_flame", "glow_hot"), .4, .62, seg=3)
    a.flame("Body", (.65, -4.7, 5.35), (.85, -5.35, 6.65), .8, (0, 1, .1), ("glow_flame", "glow_hot"), -.4, .4)
    a.ring("Body", (.66, -4.55, 5.45), (0, .25, 1), .45, .13, "char_dark", 10, 5)

    # Flame crest: a fanned mohawk, then a ridge of plates over the back and down the tail.
    for x, f, h, w, lean in ((0, 1.9, 2.1, 1.3, 0), (.62, 1.6, 1.55, 1.05, .5), (0, .75, 1.75, 1.35, 0)):
        for sx in (1, -1) if x else (1,):
            tip = (sx * (x + lean), f - 1.0, 6.3 + h)
            a.flame("Head", (sx * x, f, 6.2), tip, w, (0, 1, .2), ("glow_flame", "glow_hot"), .3 if sx > 0 else .3, .62)
            a.blob("Head", (sx * x, f, 6.36), (.36, w * .56, .24), "char_dark", e=.7, n=8, k=5, rot=(-4, 0, 0))
    ridge = [((0, -.85, 3.7), 1.75, 1.45, -.5), ((0, -1.8, 3.6), 1.6, 1.35, -.6), ((0, -2.65, 3.25), 1.3, 1.15, -.65),
             ((.14, -3.5, 3.05), 1.05, .95, -.65), ((.36, -4.2, 3.45), .85, .75, -.95)]
    for (x, f, z), h, w, back in ridge:
        a.flame("Body", (x, f, z - .2), (x, f + back * h * .75, z + h), w, (0, 1, .25), ("glow_flame", "glow_hot"), .3, .56)
        a.blob("Body", (x, f - .02, z - .04), (.34, w * .56, .24), "char_dark", e=.7, n=8, k=5, rot=(-10, 0, 0))

    # Wide newt head: coral crown, peach jaw, charcoal brow stripe.
    a.blob("Head", *HEAD[:2], "coral", e=HEAD[2], n=20, k=10,
           paint=lambda x, f, z: "peach" if z < -.32 and f > -.35 else "char" if (z > .8 or f < -.6 and z > -.5) and abs(x) < .5 else None)
    a.blob("Head", (0, 2.35, 4.15), (2.35, 1.62, .95), "peach", e=.7, n=18, k=7, paint=lambda x, f, z: "coral_light" if z > .55 else None)
    for x, f, w, h, turn in ((.95, 1.3, .42, .32, 0), (1.75, .55, .5, .34, 30), (.75, .35, .3, .24, 10)):
        p, n = skin(HEAD, "t", x, f)
        a.tile("Head", p, n, blotch(w, h), .07, "amber", "amber_light", .2, .12, up=(0, 1, 0), turn=turn, pair=True)
    for x, z, w in ((1.75, 5.35, .4), (1.45, 4.35, .28)):
        p, n = skin(HEAD, "b", x, z)
        a.tile("Head", p, n, blotch(w, w * .8), .07, "amber", "amber_light", .2, .12, turn=30, pair=True)
    # Bulging eye domes keep the amphibian read.
    a.blob("Head", (1.62, 2.75, 5.95), (1.12, 1.0, 1.08), "coral", True, e=.8, n=14, k=8, paint=lambda x, f, z: "coral_light" if z > .7 else None)
    a.eyes("Head", (1.68, 3.7, 5.95), (.3, 1, .1), .82, .94, skin="coral_dark", lid=.62, slope=.18, look=(-.08, -.02), e=.88, n=14)
    a.tile("Head", (.34, 3.98, 4.72), (.1, 1, .3), oval(.11, .08, 1, 7), .03, "coral_dark", pair=True, wall=.1)
    # Lopsided grin with one snaggle tooth.
    lip = [(-2.02, 3.1, 4.55), (-1.4, 3.72, 4.18), (-.5, 4.02, 4.02), (.5, 4.02, 4.02), (1.4, 3.72, 4.2), (2.1, 3.02, 4.72)]
    a.sweep("Head", lip, [.03, .085, .1, .1, .085, .03], "mouth", n=6, steps=2, ends=(0, 0))
    a.tile("Head", (.35, 4.0, 3.82), (0, 1, -.2), [(-.42, .16), (.42, .16), (.34, -.2), (.12, -.38), (-.12, -.38), (-.34, -.2)], .1, "tongue", inset=.14, wall=.15)
    a.horn("Head", [(-1.05, 3.86, 4.16), (-1.07, 3.96, 4.42), (-1.05, 3.92, 4.64)], .14, ("tooth",), n=5, steps=1)
    a.horn("Head", [(1.45, 3.7, 4.24), (1.48, 3.78, 4.42), (1.46, 3.74, 4.56)], .1, ("tooth",), n=5, steps=1)
    a.tile("Head", (2.12, 3.02, 4.98), (.75, 1, .1), oval(.4, .22, .9, 10), .05, "blush", inset=.15, wall=.2, pair=True)

    # Splayed stubby legs with charcoal socks and round amber toes.
    for leg, f, out in (("Leg_F_L", .75, 1), ("Leg_B_L", -1.75, -1)):
        a.sweep(leg, [(1.35, f, 1.95), (2.0, f + .12 * out, 1.45), (2.15, f + .2 * out, .5)], [.72, .64, .55], "coral", True, .85, 10, (0, 1, 0), steps=2,
                paint=lambda t, s, v: "char" if t > .55 else None)
        a.blob(leg, (2.2, f + .35, .3), (.72, .72, .3), "char", True, .75, 12, 6)
        for i in (-1, 0, 1):
            a.blob(leg, (2.24 + i * .46, f + 1.02 - .16 * abs(i), .24), (.27, .32, .24), "toe", True, .9, 8, 5)
    a.finish()
