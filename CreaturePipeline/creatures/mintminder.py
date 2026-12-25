"""Mintcrest (asset key Mintminder), the vault macaw of the Gilded Vault.

Emerald plumage, a fanned mint crest, a heavy gold beak and blue-shadowed wings held open as if presenting the treasure.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, oval, skin
from generators.blocks import P

PALETTE = {
    "emerald": "12a866", "emerald_light": "3fd58a", "emerald_dark": "0a7a55", "deep": "0b4f52", "mint": "a4ffd2", "mint_shade": "62e8b0",
    "blue": "1c7fd6", "blue_dark": "17509c", "gold": "ffb02a", "gold_light": "ffcb4e", "gold_dark": "d37c20", "beak_tip": "7a4320",
    "face": "fff8e8", "ink": "10202a", "eye": "ffffff", "iris": "e89a18", "iris_light": "ffe25e", "spark": "ffffff",
    "tongue": "ff8a8f", "foot": "4b5a78", "foot_dark": "2f3a55", "glow_mint": "6dffc4", "glow_ruby": "ff4668",
}
PIVOTS = {"Wing_L": P(1.75, -.2, 4.95), "Wing_R": P(-1.75, -.2, 4.95), "Leg_F_L": P(.85, .1, 1.7), "Leg_F_R": P(-.85, .1, 1.7)}
BODY = ((0, -.1, 3.75), (1.95, 1.7, 2.2), .88)
HEAD = ((0, .35, 6.7), (2.0, 1.8, 1.65), .84)


def build(b):
    a = Art(b)
    front = (0, 1, 0)
    a.blob("Body", *BODY[:2], "emerald", e=BODY[2], n=18, k=10, paint=lambda x, f, z: "emerald_dark" if f < -.4 else None)

    # Breast feathers run from mint at the throat to emerald at the belly.
    for z, count, w, tones in ((2.45, 4, .56, ("emerald", "emerald_dark", "deep")), (3.2, 5, .54, ("emerald_light", "emerald", "emerald_dark")), (3.95, 4, .56, ("mint_shade", "emerald_light", "emerald")), (4.65, 5, .5, ("mint", "mint_shade", "emerald_light"))):
        for i in range(count):
            p, n = skin(BODY, "f", (i - (count - 1) / 2) * w * 1.36, z)
            a.leaf("Body", p + n * .04 + Vector((0, 0, .45)), p + n * .28 + Vector((0, 0, -.62)), w, n, tones, .17, belly=.55)
    for z, xs in ((4.7, (0, 1.05)), (3.95, (.55,)), (3.2, (0, 1.05))):
        for x in xs:
            p, n = skin(BODY, "b", x, z)
            a.leaf("Body", p + n * .04 + Vector((0, 0, .5)), p + n * .3 + Vector((0, 0, -.75)), .6, n, ("emerald", "emerald_dark", "deep"), .18, x > 0, belly=.55)

    # Head: bare cream cheeks with quill lines, huge gold beak.
    a.blob("Head", *HEAD[:2], "emerald", e=HEAD[2], n=20, k=11, paint=lambda x, f, z: "emerald_light" if z > .7 else None)
    a.blob("Head", (.98, 1.12, 6.55), (.98, .92, 1.05), "face", True, .9, 14, 9)
    for i in range(3):
        a.sweep("Head", [(1.58 - .06 * i, 1.72 - .02 * i, 6.12 - .22 * i), (1.86 - .1 * i, 1.34, 6.05 - .22 * i), (1.95 - .13 * i, .95, 6.1 - .22 * i)], [.04, .07, .03], "emerald_dark", True, n=4, ends=(0, 0))
    a.eyes("Head", (1.14, 2.02, 6.95), (.5, 1, .08), .64, .7, skin="emerald", lid=.7, slope=.2, look=(-.12, -.02), n=13, e=.92)
    a.sweep("Head", [(0, 1.7, 7.2), (0, 2.7, 7.12), (0, 3.4, 6.55), (0, 3.45, 5.75), (0, 3.15, 5.25)], [(.72, .62), (.8, .66), (.62, .55), (.32, .32), (.04, .04)], "gold", e=.86, n=12, steps=2, ends=(0, 0),
            paint=lambda t, s, v: "beak_tip" if t > .82 else "gold_light" if v > .55 else "gold_dark" if v < -.8 else None)
    a.sweep("Head", [(0, 1.7, 6.05), (0, 2.45, 5.85), (0, 2.85, 5.98)], [(.62, .36), (.52, .3), (.2, .12)], "gold_dark", e=.86, n=10, ends=(0, 0))
    a.blob("Head", (0, 2.6, 6.15), (.36, .38, .16), "tongue", e=.9, n=8, k=4)
    a.sweep("Head", [(-.82, 1.86, 6.95), (-.72, 1.98, 7.5), (0, 2.06, 7.82), (.72, 1.98, 7.5), (.82, 1.86, 6.95)], [.05, .14, .18, .14, .05], "gold_light", n=6, steps=2, ends=(0, 0))
    a.tile("Head", (.3, 2.22, 7.6), (.3, 1, .6), oval(.12, .08, 1, 7), .04, "beak_tip", pair=True, wall=.1)

    # Nape feathers finish the back of the head.
    for z, xs, tones in ((7.35, (0, .95), ("emerald_light", "emerald", "emerald_dark")), (6.55, (.5, 1.4), ("emerald", "emerald_dark", "deep"))):
        for x in xs:
            p, n = skin(HEAD, "b", x, z)
            a.leaf("Head", p + n * .03 + Vector((0, 0, .5)), p + n * .26 + Vector((x * .1, 0, -.62)), .52, n, tones, .17, x > 0, belly=.55)

    # Mint crest: a proud fan, big plumes in the middle, each with a lit quill.
    for k, (q, l, f) in enumerate(((0, 3.0, .75), (.34, 2.65, .5), (-.34, 2.65, .5), (.7, 2.1, .2), (-.7, 2.1, .2))):
        base = Vector((sin(q) * .75, f, 8.0 - .35 * abs(q)))
        tip = base + Vector((sin(q) * l, -.95, cos(q) * l * .92))
        n = Vector((0, 1, .35))
        a.leaf("Head", base, tip, .5, n, ("mint", "mint_shade", "emerald_light"), .24, belly=.64, droop=-.18)
        a.leaf("Head", base + Vector((0, -.05, 0)), tip + Vector((0, -.05, 0)), .48, -n, ("mint_shade", "emerald_light", "emerald"), .2, belly=.64, droop=.18)
        a.sweep("Head", [base.lerp(tip, .1) + n * .3, base.lerp(tip, .5) + n * .5, base.lerp(tip, .88) + n * .2], [.05, .07, .02], "glow_mint", n=4, ends=(0, 0))
    for q in (.52, .17, -.17, -.52):
        base = Vector((sin(q) * .8, 1.15, 8.02 - .3 * abs(q)))
        a.leaf("Head", base, base + Vector((sin(q) * 1.6, -.35, 1.25)), .34, (0, 1, .4), ("emerald_light", "emerald", "emerald_dark"), .2, belly=.55)
    a.tile("Head", (0, 1.8, 8.12), (0, 1, .55), oval(.32, .36, 1, 6), .24, "glow_ruby", "gold", .34, .3)

    # Collar chain with a ruby drop.
    loop = [(1.62 * cos(2 * pi * i / 18), .08 + 1.5 * sin(2 * pi * i / 18), 5.42 - .3 * sin(2 * pi * i / 18)) for i in range(19)]
    a.sweep("Head", loop, [(.16, .2)] * 19, "gold", n=5, ends=(0, 0), paint=lambda t, s, v: "gold_light" if int(t * 18) % 2 else None)
    a.tile("Body", (0, 1.78, 4.72), (0, 1, .1), [(0, -.62), (.42, 0), (.26, .42), (-.26, .42), (-.42, 0)], .26, "glow_ruby", "gold_light", .3, .3)

    # Wings half open: blue flight feathers under emerald and mint coverts.
    root, wrist = Vector((1.7, -.2, 5.05)), Vector((3.5, -.35, 5.0))
    for i in range(7):
        t = i / 6
        c = wrist.lerp(root, max(0, t - .3) * 1.2)
        q = pi * (.02 - .47 * t)
        d = Vector((cos(q), -.12, sin(q)))
        l = 3.0 - .75 * t
        a.leaf("Wing_L", c + Vector((0, -.05 * i, 0)), c + d * l + Vector((0, -.05 * i, 0)), .5, front, ("blue", "blue_dark", "blue_dark"), .2, True, belly=.66)
        a.leaf("Wing_L", c + d * l * .74 + Vector((0, -.05 * i + .08, 0)), c + d * l * 1.05 + Vector((0, -.05 * i + .05, 0)), .24, front, ("gold_light", "gold", "gold"), .13, True)
    for sign, tones in ((1, ("emerald_light", "emerald", "emerald_dark")), (-1, ("emerald", "emerald_dark", "deep"))):
        for i in range(6):
            t = i / 5
            c = wrist.lerp(root, max(0, t - .22) * 1.15) + Vector((0, .1 * sign, .1))
            q = pi * (.08 - .5 * t)
            d = Vector((cos(q), 0, sin(q)))
            a.leaf("Wing_L", c, c + d * (1.95 - .35 * t) + Vector((0, .1 * sign, 0)), .46, (0, sign, 0), tones, .2, True, belly=.6)
    for i in range(4):
        t = i / 3
        c = wrist.lerp(root, max(0, t - .1)) + Vector((0, .3, .2))
        q = pi * (.1 - .5 * t)
        a.leaf("Wing_L", c, c + Vector((cos(q), .1, sin(q))) * 1.1, .4, front, ("mint", "mint_shade", "emerald_light"), .18, True, belly=.55)
    a.sweep("Wing_L", [root + Vector((-.4, 0, 0)), root.lerp(wrist, .5) + Vector((0, 0, .22)), wrist + Vector((.15, 0, .1))], [.62, .46, .3], "emerald", True, n=9, steps=2, paint=lambda t, s, v: "emerald_light" if v > .5 else None)

    # Long tail: emerald to gold, spread behind the feet.
    for x, l, w, tones in ((0, 3.6, .5, ("emerald_light", "emerald", "emerald_dark")), (.62, 3.1, .42, ("blue", "blue_dark", "blue_dark")), (1.15, 2.4, .36, ("emerald", "emerald_dark", "deep"))):
        base, tip = Vector((x * .4, -1.35, 2.6)), Vector((x * 1.35, -1.3 - l, 1.55 + .25 * x))
        for sign in (1, -1):
            a.leaf("Body", base, tip, w, (0, -.35 * sign, sign), tones, .2, x > 0, belly=.62)
        a.leaf("Body", base.lerp(tip, .76), base.lerp(tip, 1.08), w * .55, (0, -.35, 1), ("gold_light", "gold", "gold_dark"), .26, x > 0)

    # Feathered thighs, slate feet, gold anklets.
    a.sweep("Leg_F_L", [(.85, .1, 2.2), (.92, .2, 1.35), (.95, .15, .85)], [.82, .64, .34], "emerald_light", True, n=10, up=front, ends=(0, 0))
    a.sweep("Leg_F_L", [(.95, .15, .95), (.95, .2, .25)], [.24, .26], "foot", True, n=8, ends=(0, 0))
    a.ring("Leg_F_L", (.95, .16, .78), (0, 0, 1), .33, .12, "gold", 9, 4, True)
    for dx, df in ((-.42, .95), (.05, 1.15), (.5, .92), (0, -.8)):
        a.sweep("Leg_F_L", [(.95, .2, .24), (.95 + dx * .6, .2 + df * .6, .26), (.95 + dx, .2 + df, .16)], [.24, .23, .14], "foot", True, n=6, ends=(0, 0))
        a.horn("Leg_F_L", [(.95 + dx * .95, .2 + df * .95, .22), (.95 + dx * 1.35, .2 + df * 1.35, .03)], .14, ("foot_dark",), True, 5, 1)
    a.finish()
