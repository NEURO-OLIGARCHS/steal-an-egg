"""Vulkaiju, the walking eruption: a stocky kaiju of the Volcanic Ascent with a live volcano on its back.

Deep teal hide, basalt plating with lava dripping between the slabs, an underbite full of ivory and a crater that never sleeps.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, basis, oval, skin
from generators.blocks import P

PALETTE = {
    "hide": "1f8a86", "hide_light": "3fb8a8", "hide_dark": "14595f", "belly": "d6ecb4", "belly_shade": "9fcf9c",
    "rock": "3b3444", "rock_light": "5f5468", "rock_dark": "261f2d", "ash": "8f8395", "ivory": "fff1d2", "ivory_shade": "d9b98c",
    "ink": "14101a", "eye": "fff6df", "iris": "e2401e", "iris_light": "ffb63a", "spark": "ffffff", "mouth": "5a1522", 
    "glow_lava": "ff5a14", "glow_hot": "ffc42e", "glow_core": "fff0a0",
}
PIVOTS = {"Leg_F_L": P(1.5, -.1, 2.1), "Leg_F_R": P(-1.5, -.1, 2.1)}
BODY = ((0, -.1, 3.85), (2.65, 2.15, 2.45), .78)
HEAD = ((0, 1.55, 6.95), (2.0, 1.85, 1.5), .7)


def chunk(w, h, k=0):
    j = [(1, .92, 1.08), (.94, 1.06, 1), (1.06, .96, .92)][k % 3]
    return [(-w * j[0], -h * .3), (-w * .45, -h * j[1]), (w * .6, -h * .95), (w * j[2], -h * .15), (w * .7 * j[1], h * .7), (-w * .1, h * j[0]), (-w * .85, h * .55)]


def build(b):
    a = Art(b)

    # Barrel torso with broad belly scutes.
    a.blob("Body", *BODY[:2], "hide", e=BODY[2], n=20, k=10, taper=(-.08, -.04), paint=lambda x, f, z: "hide_dark" if f < -.5 else "belly" if f > .3 and abs(x) < .62 and z < .62 else None)
    for i in range(5):
        z, w = 5.0 - .62 * i, 1.2 + .28 * sin(pi * (i + .6) / 5)
        a.band("Body", BODY, "f", [(-w, z + .12), (-w * .5, z), (0, z - .05), (w * .5, z), (w, z + .12)], .17, "belly_shade", n=5, flat=.7, lift=-.03)
    # Lava seeps from a split breastplate.
    for i, (x, z, w, h, turn) in enumerate(((.78, 5.42, .82, .5, -12), (1.92, 4.95, .6, .62, -20), (2.15, 3.75, .5, .55, 4))):
        p, n = skin(BODY, "f", x, z)
        a.tile("Body", p - n * .1, n, [(q[0] * 1.17, q[1] * 1.2) for q in chunk(w, h, i)], .2, "glow_lava", inset=.05, wall=.3, turn=turn, pair=True)
        a.tile("Body", p + n * .02, n, chunk(w, h, i), .36, "rock_light" if i == 1 else "rock", "rock_dark", .22, .1, turn=turn, pair=True, dome=.1)
    for x, z0, z1 in ((.42, 5.0, 3.95), (1.32, 4.75, 3.35), (-.95, 4.9, 4.15), (-1.72, 4.45, 3.1)):
        pts = [skin(BODY, "f", x, z0 + (z1 - z0) * t / 3, .08)[0] for t in range(4)]
        a.sweep("Body", pts, [.13, .12, .11, .2], "glow_lava", n=6, up=(0, 1, 0))

    # The volcano: flared cone, broken rim, molten throat, rivers down each face.
    foot, rim = Vector((0, -1.25, 3.9)), Vector((0, -2.35, 8.55))
    d = (rim - foot).normalized()
    s, u, _ = basis(d, (0, 1, 0))
    prof = [(0, 1.55), (.2, 2.0), (.45, 1.75), (.72, 1.42), (.93, 1.24), (1.0, 1.3)]

    def slope(q, t, lift=0):
        k = next(i for i in range(5) if t <= prof[i + 1][0] + 1e-6)
        (t0, r0), (t1, r1) = prof[k], prof[k + 1]
        r = r0 + (r1 - r0) * (t - t0) / (t1 - t0) + lift
        return foot.lerp(rim, t) + (s * cos(q) + u * sin(q)) * r * (1 + .06 * cos(5 * q))
    n = 15
    vs = [slope(2 * pi * i / n, t) for t, _ in prof for i in range(n)]
    vs += [rim - d * .1 + (s * cos(2 * pi * i / n) + u * sin(2 * pi * i / n)) * .92 for i in range(n)]
    vs += [rim - d * .55 + (s * cos(2 * pi * i / n) + u * sin(2 * pi * i / n)) * .8 for i in range(n)]
    fs, cs = [], []
    for j in range(7):
        for i in range(n):
            k, m = j * n + i, j * n + (i + 1) % n
            fs.append((k, m, m + n, k + n))
            cs.append("glow_lava" if j == 6 else "ash" if j == 5 else ("rock", "rock_light", "rock_dark", "rock", "rock_light")[j] if (i + j) % 4 else "rock_dark")
    fs += [tuple(range(n)), tuple(range(7 * n, 8 * n))]
    a.mesh("Body", vs, fs, cs + ["rock_dark", "glow_hot"])
    for i in range(7):
        q = 2 * pi * (i + .3) / 7
        c = rim + (s * cos(q) + u * sin(q)) * 1.22
        a.rock("Body", c + d * .04, (.48, .42, .34 + .16 * (i % 3)), "ash" if i % 2 else "rock_light", n=6, k=4, seed=i + 3)
    for q, ends, w in ((-.5, (.98, .3), .26), (-1.15, (.98, .52), .2), (-1.95, (.98, .12), .3), (-2.75, (.98, .45), .2), (.55, (.98, .5), .22), (2.6, (.98, .55), .2)):
        pts = [slope(q + .12 * sin(5 * t), ends[0] + (ends[1] - ends[0]) * t / 4, .07) for t in range(5)]
        mid = pts[2] - foot.lerp(rim, .6)
        a.sweep("Body", pts, [(w, .12), (w * .8, .12), (w, .13), (w * .75, .13), (w * 1.05, .2)], "glow_lava", n=6, up=tuple(mid))
        a.sweep("Body", [p + mid.normalized() * .1 for p in pts[:3]], [(w * .45, .08), (w * .4, .08), (w * .15, .05)], "glow_hot", n=4, up=tuple(mid), ends=(0, 0))
    for i, (q, r) in enumerate(((-.35, .62), (-1.0, .5), (-1.6, .66), (-2.2, .52), (-2.85, .6))):
        a.rock("Body", slope(q, .16, -.12), (r, r * .85, r * .72), "rock_light" if i % 2 else "rock", n=7, k=5, seed=i + 20, paint=lambda x_, f_, z_: "ash" if z_ > .75 else None)
    # Eruption column with flung embers.
    a.flame("Body", rim - d * .3, rim + d * 2.6, 1.5, s, ("glow_lava", "glow_hot", "glow_core"), .28, .95)
    a.flame("Body", rim - d * .3 + s * .5, rim + d * 1.5 + s * 1.05, .85, s, ("glow_lava", "glow_hot"), -.4, .55, seg=1)
    a.flame("Body", rim - d * .3 - s * .5, rim + d * 1.75 - s * .95, .85, s, ("glow_lava", "glow_hot"), .4, .55, seg=1)

    # Kaiju head: heavy brow, square jaw, underbite.
    a.sweep("Body", [(0, .1, 5.3), (0, 1.0, 6.4)], [(1.9, 1.7), (1.75, 1.45)], "hide", n=14, ends=(0, 0), up=(0, 1, 0))
    a.blob("Head", *HEAD[:2], "hide", e=HEAD[2], n=20, k=10, paint=lambda x, f, z: "hide_light" if z > .62 else None)
    a.blob("Head", (0, 2.85, 6.7), (1.5, 1.05, .72), "hide_light", e=.68, n=16, k=7)
    a.blob("Head", (0, 2.6, 5.95), (1.68, 1.3, .55), "belly", e=.66, n=16, k=6, paint=lambda x, f, z: "hide" if f < -.1 else None)
    a.sweep("Head", [(-1.5, 2.75, 6.42), (-1.05, 3.6, 6.3), (0, 3.86, 6.26), (1.05, 3.6, 6.3), (1.5, 2.75, 6.42)], [.06, .13, .14, .13, .06], "mouth", n=6, steps=2, ends=(0, 0))
    for x, f, h, r in ((1.12, 3.5, .78, .24), (.66, 3.72, .42, .17), (.24, 3.8, .36, .15), (1.42, 2.95, .4, .16)):
        a.horn("Head", [(x, f, 6.2), (x * 1.03, f + .08, 6.2 + h * .55), (x, f, 6.2 + h)], r, ("ivory",), True, 6, 1)
    a.tile("Head", (.4, 3.82, 6.98), (.25, 1, .45), oval(.16, .11, 1, 7), .05, "ink", pair=True, wall=.15)
    a.eyes("Head", (1.12, 3.12, 7.62), (.32, 1, .14), .64, .62, skin="rock", lid=.3, slope=.44, look=(-.12, -.06), tilt=5, n=13, pupil=(.2, .52))
    for x, f, w, h, k in ((0, 2.5, .7, .5, 0), (0, 1.5, .82, .55, 1), (1.05, 1.95, .55, .55, 2), (.95, .95, .5, .5, 0)):
        p, m = skin(HEAD, "t", x, f)
        a.tile("Head", p, m, chunk(w, h, k), .26, "rock_light" if k == 0 else "rock", "rock_dark", .22, .25, up=(0, 1, 0), pair=x > 0)
    a.horn("Head", [(1.5, 1.35, 7.75), (2.2, 1.0, 8.3), (2.5, 1.2, 9.2)], .46, ("rock", "ivory_shade", "ivory"), True, 7, 2)
    a.horn("Head", [(0, 3.35, 7.3), (0, 3.6, 7.75), (0, 3.5, 8.2)], .3, ("rock", "ivory_shade", "ivory"), n=6, steps=1)
    a.horn("Head", [(1.75, 1.7, 6.3), (2.4, 1.55, 6.1), (2.85, 1.15, 6.25)], .34, ("rock", "ivory"), True, 6, 1)

    # Shoulder boulders over hot joints, thick arms ready to grab.
    a.blob("Body", (2.45, .15, 5.15), (.95, .95, .75), "glow_lava", True, .85, 9, 6)
    for x, f, z, r, k in ((2.75, .0, 5.55, .82, 1), (3.2, .62, 5.1, .55, 2), (2.35, -.75, 5.65, .55, 4)):
        a.rock("Body", (x, f, z), (r, r, r * .72), "rock_light" if k == 1 else "rock", True, 7, 5, seed=k, paint=lambda x_, f_, z_: "ash" if z_ > .7 else None)
    a.sweep("Body", [(2.4, .3, 4.85), (3.35, .75, 4.1), (3.35, 1.75, 3.65), (3.1, 2.4, 3.9)], [.82, .8, .72, .74], "hide", True, .9, 11, steps=2, paint=lambda t, s_, v: "hide_dark" if v < -.7 else "hide_light" if t > .7 and v > .3 else None)
    a.blob("Body", (3.05, 2.55, 3.95), (.88, .66, .74), "hide_light", True, .75, 12, 6)
    p = Vector((3.72, 1.2, 4.1))
    a.tile("Body", p + Vector((.2, 0, 0)), (1, .1, .25), chunk(.55, .45, 1), .24, "rock_light", "rock_dark", .22, .3, pair=True)
    for dx, dz in ((-.55, .25), (0, .42), (.55, .25)):
        a.horn("Body", [(3.05 + dx, 3.0, 3.95 + dz), (3.05 + dx * 1.15, 3.5, 4.0 + dz), (3.05 + dx * 1.1, 3.85, 3.65 + dz)], .26, ("ivory_shade", "ivory"), True, 6, 1)

    # Tail curls round to the side under a ridge of slabs.
    tail = [(0, -1.5, 2.3), (.3, -2.9, 1.45), (1.3, -4.1, 1.0), (2.8, -4.3, 1.05), (3.8, -3.6, 1.7)]
    a.sweep("Body", tail, [1.45, 1.12, .82, .56, .3], "hide", n=12, steps=3, paint=lambda t, s_, v: "belly" if v < -.6 else "hide_dark" if v > .75 else None)
    for (x, f, z), h, w in (((.15, -2.35, 2.95), .9, .55), ((.75, -3.5, 2.05), .8, .48), ((1.75, -4.2, 1.72), .65, .4), ((2.75, -4.3, 1.5), .5, .32)):
        a.horn("Body", [(x, f, z - .2), (x, f - .1, z + h * .5), (x + .1, f - .25, z + h)], w, ("glow_lava", "rock", "ash"), n=6, steps=1, tip=.05)
    a.horn("Body", [(3.65, -3.75, 1.55), (4.05, -3.35, 2.0), (4.1, -3.1, 2.65)], .36, ("rock", "ivory_shade", "ivory"), n=6, steps=2)

    # Elephantine legs with slab knees.
    a.sweep("Leg_F_L", [(1.45, -.1, 2.5), (1.65, .05, 1.5), (1.7, .05, .55)], [1.2, 1.12, 1.1], "hide", True, .85, 12, (0, 1, 0), paint=lambda t, s_, v: "hide_dark" if t > .7 else None)
    a.blob("Leg_F_L", (1.72, .35, .4), (1.18, 1.35, .4), "hide_dark", True, .72, 14, 6)
    a.tile("Leg_F_L", (1.75, 1.08, 1.5), (.1, 1, .15), chunk(.68, .5, 2), .26, "rock_light", "rock_dark", .22, .3, pair=True)
    a.tile("Leg_F_L", (2.68, .1, 1.35), (1, .1, .1), chunk(.55, .45, 0), .22, "rock", "rock_dark", .22, .3, pair=True)
    for i in (-1, 0, 1):
        a.horn("Leg_F_L", [(1.72 + i * .7, 1.3 - .16 * abs(i), .42), (1.73 + i * .78, 1.85 - .2 * abs(i), .4), (1.74 + i * .82, 2.15 - .24 * abs(i), .06)], .32, ("ivory_shade", "ivory"), True, 6, 1)
    a.finish()
