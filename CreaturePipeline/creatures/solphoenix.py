"""Solphoenix, the dawn bird of the Volcanic Ascent.

Four overlapping feather rows per wing run from crimson coverts to white-hot primaries, a cut sun rises behind the head and
five eye-marked plumes trail from the tail.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, oval, skin
from generators.blocks import P

PALETTE = {
    "scarlet": "e8332c", "scarlet_light": "ff6a3d", "crimson": "a81a3c", "wine": "6e1238", "orange": "ff8f2b", "amber": "ffb53a",
    "gold": "ffac2c", "gold_light": "ffd35c", "gold_dark": "dd7c22", "cream": "fff0c9", "cream_shade": "ffd58c", "white": "fffaf0",
    "violet": "7b2fb5", "violet_light": "b46cf0", "ink": "220d26", "eye": "fffaf0", "iris": "7b2fb5", "iris_light": "d98cff", "spark": "ffffff",
    "beak": "ffc247", "beak_dark": "c9782a", "glow_flame": "ff7a1a", "glow_hot": "ffd23c", "glow_core": "fff2ad",
}
PIVOTS = {"Wing_L": P(1.35, -.45, 5.15), "Wing_R": P(-1.35, -.45, 5.15)}
BODY = ((0, -.15, 4.1), (1.75, 1.6, 1.95), .92)
HEAD = ((0, .5, 7.15), (1.72, 1.55, 1.45), .84)


def build(b):
    a = Art(b)
    front, back = (0, 1, 0), (0, -1, 0)

    # Body with a breastplate of scalloped feathers, white at the throat and deepening to scarlet.
    a.blob("Body", *BODY[:2], "scarlet", e=BODY[2], n=15, k=9, taper=(.06, .04), paint=lambda x, f, z: "crimson" if f < -.35 else None)
    a.sweep("Body", [(0, -.15, 5.3), (0, .1, 6.2), (0, .35, 6.9)], [1.35, 1.2, 1.2], "scarlet", n=12, up=front, ends=(0, 0))
    rows = [(2.75, 3, .52, ("scarlet_light", "scarlet", "crimson")), (3.45, 4, .5, ("orange", "scarlet_light", "scarlet")), (4.15, 5, .48, ("amber", "orange", "scarlet_light")),
            (4.85, 4, .48, ("cream_shade", "amber", "orange")), (5.5, 5, .42, ("white", "cream", "cream_shade"))]
    for z, count, w, tones in rows:
        for i in range(count):
            x = (i - (count - 1) / 2) * w * 1.36
            p, n = skin(BODY, "f", x, z)
            a.leaf("Body", p + n * .06 + Vector((0, 0, .42)), p + n * .3 + Vector((x * .1, 0, -.62)), w, n, tones, .16, belly=.55)
    for i in range(3):
        for sx in (1, -1) if i else (1,):
            p, n = skin(BODY, "b", sx * i * .62, 4.7 - .3 * i)
            a.leaf("Body", p + n * .04 + Vector((0, 0, .7)), p + n * .3 + Vector((sx * .1, 0, -.9)), .5, n, ("scarlet", "crimson", "wine"), .18, belly=.55)

    # Throat ruff.
    for i in range(10):
        q = 2 * pi * (i + .5) / 10
        d = Vector((cos(q), sin(q), 0))
        a.leaf("Head", Vector((0, .25, 6.35)) + d * 1.02, Vector((0, .2, 5.55)) + d * 1.85, .46, d + Vector((0, 0, .6)), ("cream", "cream_shade", "amber") if d.y > -.2 else ("gold", "gold_dark", "gold_dark"), .2)

    # Head: proud eyes with violet liner, hooked golden beak.
    a.blob("Head", *HEAD[:2], "scarlet", e=HEAD[2], n=16, k=9, paint=lambda x, f, z: "cream" if z < -.05 and f > .15 else "scarlet_light" if z > .72 else None)
    a.eyes("Head", (.86, 1.8, 7.42), (.45, 1, .1), .62, .72, skin="crimson", lid=.55, slope=.36, look=(-.08, -.04), tilt=8, n=12)
    for x, f, z, dx, dz, w, tone in ((1.4, 1.5, 7.85, 1.0, .75, .3, "violet"), (1.5, 1.28, 7.45, 1.05, .3, .26, "violet_light")):
        a.leaf("Head", (x, f, z), (x + dx, f - 1.0, z + dz), w, (.5, 1, .1), (tone, "violet", "violet"), .16, True)
    a.sweep("Head", [(0, 1.8, 7.2), (0, 2.6, 7.12), (0, 3.05, 6.75), (0, 3.0, 6.25)], [(.58, .4), (.46, .36), (.27, .24), (.03, .03)], "beak", n=9, steps=2, ends=(0, 0), paint=lambda t, s, v: "beak_dark" if t > .72 else "gold_light" if v > .6 else None)
    a.sweep("Head", [(0, 1.75, 6.72), (0, 2.35, 6.62), (0, 2.62, 6.55)], [(.44, .2), (.3, .16), (.05, .05)], "beak_dark", n=8, ends=(0, 0))
    a.tile("Head", (.26, 2.36, 7.46), (.6, .6, .8), oval(.1, .06, 1, 6), .03, "ink", pair=True, wall=.08)

    # Sun crest: gold arc, alternating rays with burning hearts, and a brow stone.
    sun = Vector((0, -.05, 7.75))
    a.ring("Head", sun, front, 1.62, .15, "gold_light", 16, 5, arc=(-.02, .52))
    for i in range(9):
        q = pi * (i + .0) / 8
        d = Vector((cos(q), 0, sin(q)))
        big = i % 2 == 0
        tip = sun + d * (3.3 if big else 2.5) * (1 + .12 * sin(q))
        for y, sign in ((.02, 1), (-.02, -1)):
            a.leaf("Head", sun + d * 1.45 + Vector((0, y, 0)), tip + Vector((0, y, 0)), .4 if big else .28, (0, sign, 0), ("gold_light", "gold", "gold_dark") if big else ("glow_hot", "glow_flame", "glow_flame"), .2, belly=.32)
        if big:
            a.flame("Head", sun + d * 1.6, sun + d * 2.55, .34, d.cross(Vector((0, 1, 0))), ("glow_flame",), .1, .62, seg=1)
    a.tile("Head", sun + Vector((0, -.12, .15)), back, oval(1.5, 1.35, 1, 14), .22, "crimson", "gold", .12, .3)
    a.tile("Head", sun + Vector((0, -.34, .15)), back, oval(.75, .7, 1, 8), .16, "glow_hot", "gold_light", .22)
    p, n = skin(HEAD, "f", 0, 8.05)
    a.tile("Head", p, n, [(0, -.42), (.28, 0), (0, .5), (-.28, 0)], .2, "glow_core", "gold", .3, .2)

    # Wings. Rows are laid from the trailing feathers forward so each one overlaps the last.
    root, elbow, wrist = Vector((1.3, -.45, 5.2)), Vector((3.0, -.75, 6.15)), Vector((4.5, -.8, 7.6))

    def feather(base, d, length, w, tones, tip, lift, both=True):
        base, d = Vector(base), Vector(d).normalized()
        end = base + d * length + Vector((0, -.16 * length, 0))
        a.leaf("Wing_L", base + Vector((0, lift, 0)), end + Vector((0, lift, 0)), w, front, tones, .15, True, belly=.6)
        if tip:
            a.flame("Wing_L", base.lerp(end, .66) + Vector((0, lift, 0)), base.lerp(end, 1.07) + Vector((0, lift, 0)), w * 1.35, d.cross(Vector(front)), (tip,), .12, .44, True, seg=1)

    for i in range(6):
        q = pi * (.44 - .098 * i)
        feather(wrist + Vector((-.1 * i, 0, -.2 * i)), (cos(q), 0, sin(q)), 4.5 - .24 * abs(i - 1.4), .5, ("scarlet_light", "scarlet", "crimson"), "glow_hot" if i % 2 == 0 else "glow_flame", -.05 * i)
    for i in range(5):
        c = wrist.lerp(root, (i + .8) / 5.6)
        q = pi * (-.13 - .062 * i)
        feather(c, (cos(q), 0, sin(q)), 3.4 - .34 * i, .5, ("scarlet_light", "scarlet", "crimson"), "glow_flame" if i % 2 else "glow_hot", -.32)
    for sign, tones in ((1, ("amber", "orange", "scarlet")), (-1, ("scarlet", "crimson", "wine"))):
        for i in range(8):
            t = i / 7
            c = root.lerp(elbow, t * 2) if t < .5 else elbow.lerp(wrist, t * 2 - 1)
            q = pi * (-.32 + .62 * t)
            d = Vector((cos(q), -.1, sin(q)))
            a.leaf("Wing_L", c + Vector((0, .1 * sign, 0)), c + d * (1.75 + .35 * t) + Vector((0, .16 * sign, 0)), .44, (0, sign, 0), tones, .18, True, belly=.55)
    for i in range(6):
        t = (i + .2) / 5.4
        c = root.lerp(elbow, t * 2) if t < .5 else elbow.lerp(wrist, t * 2 - 1)
        q = pi * (-.3 + .6 * t)
        a.leaf("Wing_L", c + Vector((0, .3, .12)), c + Vector((cos(q), .1, sin(q))) * 1.05 + Vector((0, .3, 0)), .36, front, ("cream", "gold_light", "amber"), .18, True, belly=.55)
    a.sweep("Wing_L", [root - Vector((.35, 0, .1)), root.lerp(elbow, .5) + Vector((0, 0, .08)), elbow + Vector((-.05, .02, .12)), elbow.lerp(wrist, .5) + Vector((-.12, .02, .1)), wrist + Vector((.05, 0, .25))],
            [.62, .5, .42, .36, .2], "scarlet", True, n=7, steps=2, ends=(1, 1), paint=lambda t, s, v: "gold" if t > .82 else "scarlet_light" if v > .4 else None)
    a.jewel("Wing_L", wrist + Vector((-.22, .3, .05)), front, .34, "glow_core", "gold", True, 8)

    # Tail: five plumes sweep down and flick up, each with an eye of violet and gold.
    for x, reach, low, up in ((0, 5.0, 1.55, 3.6), (1.55, 4.3, 1.25, 2.6), (3.0, 3.1, 1.15, 1.75)):
        pts = [Vector((x * .12, -1.2, 3.2)), Vector((x * .42, -1.2 - reach * .3, 2.1)), Vector((x * .78, -1.2 - reach * .66, low)), Vector((x * 1.08, -1.2 - reach * .92, (low + up) / 2)), Vector((x * 1.2, -1.2 - reach, up))]
        pair = x > 0
        a.sweep("Body", pts, [(.42, .16), (.36, .13), (.3, .12), (.3, .1), (.16, .08)], "crimson", pair, n=5, steps=2, ends=(0, 0), paint=lambda t, s, v: "orange" if abs(s) > .6 else "scarlet" if v > 0 else None)
        d = (pts[4] - pts[3]).normalized()
        n = Vector((1, 0, 0)).cross(d).normalized()
        side = d.cross(n)
        a.flame("Body", pts[4] - d * .5, pts[4] + d * 1.75, 1.35, side, ("glow_flame",), .15, .3, pair, seg=1)
        for sign in (1, -1):
            c = pts[4] + d * .3 + n * sign * .1
            a.tile("Body", c, n * sign, oval(.46, .52, 1, 9), .1, "violet", "gold_light", .18, up=tuple(d), pair=pair)
            a.tile("Body", c + n * sign * .1, n * sign, oval(.2, .24, 1, 7), .06, "glow_core", up=tuple(d), pair=pair)
        for k in (1.5, 2.3):
            c = pts[int(k)].lerp(pts[int(k) + 1], k % 1)
            for g in (1, -1):
                a.leaf("Body", c, c + Vector((g * .85, -.35, .25)), .26, (0, .3, 1), ("orange", "amber", "scarlet"), .12, pair)

    # Feathered thighs and golden talons.
    a.sweep("Body", [(.78, .05, 3.0), (.86, .2, 2.2), (.88, .1, 1.45)], [.74, .6, .34], "scarlet_light", True, n=10, ends=(1, 0), paint=lambda t, s, v: "amber" if t > .6 else None)
    a.sweep("Body", [(.88, .1, 1.6), (.9, 0, .8), (.9, .08, .25)], [.2, .18, .22], "gold", True, n=7, ends=(0, 0))
    for dx, df, l in ((-.42, .95, 1), (0, 1.15, 1), (.42, .95, 1), (0, -.75, .8)):
        a.sweep("Body", [(.9, .08, .24), (.9 + dx * .6, .08 + df * .6, .24), (.9 + dx, .08 + df, .14)], [.2, .19, .12], "gold", True, n=6, ends=(0, 0))
        a.horn("Body", [(.9 + dx * .95, .08 + df * .95, .2), (.9 + dx * 1.2, .08 + df * 1.24, .24), (.9 + dx * 1.35, .08 + df * 1.4, .02)], .13, ("wine",), True, 5, 1)
    a.finish()
