"""Cerbrand, the three-headed gate hound of the Volcanic Ascent.

Wine-dark coat with ember-tan points. The middle head commands, the left one is delighted to see you, the right one would rather
sleep. Each wears a burning iron collar chained to one ring on the chest.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, basis, oval
from generators.blocks import P

PALETTE = {
    "coat": "a82c49", "coat_dark": "6b1c38", "soot": "33212f", "soot_light": "4e3546",
    "tan": "f59a55", "tan_light": "ffc385", "tan_shade": "cc6d3a", "iron": "5c5f73", "iron_light": "9298ae", "iron_dark": "363848",
    "ink": "180e1a", "eye": "fff4e2", "iris": "e8671c", "iris_light": "ffd04a", "spark": "ffffff", "nose": "24141f",
    "mouth": "4d1226", "tongue": "ff7f93", "tongue_shade": "d95673", "ivory": "fff2da", "ear": "f0806a",
    "glow_flame": "ff6a18", "glow_hot": "ffd23c",
}
PIVOTS = {
    "Leg_F_L": P(1.3, .85, 2.35), "Leg_F_R": P(-1.3, .85, 2.35),
    "Leg_B_L": P(1.15, -2.35, 2.35), "Leg_B_R": P(-1.15, -2.35, 2.35),
    # The outer heads are rigid sections of their own, which also keeps every mesh within the module budget.
    "Wing_L": P(1.0, .6, 4.0), "Wing_R": P(-1.0, .6, 4.0),
}
CHEST = ((0, .45, 3.85), (2.0, 1.75, 1.7), .8)
SKULL = ((0, .55, .65), (1.32, 1.18, 1.08), .72)


def hound(mood):
    """One head around its neck joint, facing forward. mood: 'command', 'joy' or 'doze'."""
    def make(a):
        a.blob("Body", *SKULL[:2], "coat", e=SKULL[2], n=12, k=7, paint=lambda x, f, z: "soot" if z > .55 and abs(x) < .5 else "tan" if z < -.35 else None)
        jaw = {"command": -.34, "joy": -.6, "doze": -.24}[mood]
        a.blob("Body", (0, 1.85, .38), (.72, .95, .5), "tan", e=.72, n=9, k=6, taper=(-.06, 0), paint=lambda x, f, z: "coat" if z > .55 and abs(x) < .6 else "tan_light" if z < .1 else None)
        a.blob("Body", (0, 1.62, jaw), (.6, .85, .27), "tan_shade", e=.72, n=8, k=5, rot=(-14 if mood == "joy" else 0, 0, 0))
        a.blob("Body", (0, 2.72, .66), (.34, .24, .25), "nose", e=.8, n=8, k=5)
        a.tile("Body", (-.1, 2.9, .78), (0, 1, .5), oval(.1, .05, 1, 6), .03, "spark", jitter=0)
        # eyes: same build, three tempers
        lid, slope, low = {"command": (.2, .42, None), "joy": (.95, -.1, (-.72, 0)), "doze": (-.1, -.12, None)}[mood]
        a.eyes("Body", (.62, 1.62, 1.02), (.36, 1, .16), .46, .5, skin="soot" if mood == "command" else "coat_dark", lid=lid, slope=slope, low=low,
               look={"command": (-.08, -.06), "joy": (0, .04), "doze": (.05, -.26)}[mood], n=10 if mood == "command" else 9, pupil=(.28, .42) if mood != "joy" else (.38, .52), tilt=5 if mood == "command" else 0)
        for sx in (1, -1):
            inner, outer = {"command": (1.42, 1.56), "joy": (1.6, 1.52), "doze": (1.5, 1.3)}[mood]
            a.band("Body", SKULL, "f", [(.2 * sx, inner), (.55 * sx, (inner + outer) / 2 + .05), (.98 * sx, outer)], .15, "tan", lift=.05, flat=.8)
        # ears: pricked, flopped or drooping
        ears = {"command": [((.82, .3, 1.45), (1.2, .1, 2.35), (1.25, -.15, 3.1))] * 2,
                "joy": [((.85, .3, 1.45), (1.35, .15, 2.2), (1.55, .0, 2.85)), ((.85, .3, 1.45), (1.45, .35, 2.15), (2.0, .75, 1.95))],
                "doze": [((.9, .3, 1.35), (1.6, .3, 1.65), (2.2, .35, 1.2))] * 2}[mood]
        for sx, e in zip((1, -1), ears):
            pts = [Vector((x * sx, f, z)) for x, f, z in e]
            a.sweep("Body", pts, [(.5, .2), (.42, .16), (.04, .04)], "coat_dark", n=6, up=(0, 1, 0), steps=1, ends=(0, 0))
            a.sweep("Body", [p + Vector((0, .13, 0)) for p in (pts[0].lerp(pts[1], .1), pts[1], pts[1].lerp(pts[2], .62))], [(.3, .1), (.26, .1), (.04, .04)], "ear", n=4, up=(0, 1, 0), steps=1, ends=(0, 0))
        # mouths
        if mood == "command":
            a.blob("Body", (0, 1.75, -.06), (.6, .85, .2), "mouth", e=.7, n=12, k=4)
            for x, f, h, up in ((.42, 2.5, .5, -1), (.2, 2.68, .24, -1), (.5, 2.05, .26, -1), (.34, 2.42, .42, 1)):
                z = .1 if up < 0 else -.2
                a.horn("Body", [(x, f, z), (x * 1.02, f + .05, z + up * h * .5), (x, f, z + up * h)], .13 if h > .3 else .1, ("ivory",), True, 5, 1)
        elif mood == "joy":
            a.blob("Body", (0, 1.6, -.2), (.58, .85, .38), "mouth", e=.7, n=9, k=5)
            a.sweep("Body", [(.05, 1.6, -.3), (.1, 2.4, -.28), (.14, 2.72, -.62), (.16, 2.68, -1.15)], [(.36, .1), (.38, .1), (.36, .09), (.22, .07)], "tongue", n=8, steps=2, up=(0, 0, 1), paint=lambda t, s, v: "tongue_shade" if abs(s) < .3 and v > 0 and t < .8 else None)
            a.horn("Body", [(.42, 2.42, .1), (.43, 2.46, -.1), (.42, 2.42, -.28)], .11, ("ivory",), True, 5, 1)
        else:
            a.sweep("Body", [(-.66, 1.75, -.02), (-.4, 2.45, .02), (0, 2.68, .1), (.4, 2.45, .02), (.66, 1.75, -.02)], [.03, .07, .08, .07, .03], "mouth", n=5, steps=2, ends=(0, 0))
            a.horn("Body", [(-.4, 2.42, -.06), (-.42, 2.55, .14), (-.4, 2.52, .32)], .11, ("ivory",), n=5, steps=1)
        # crest of the pack leader
        if mood == "command":
            for x, f, h, w in ((0, .95, 1.35, .62), (0, .25, 1.6, .75), (0, -.4, 1.2, .62)):
                a.flame("Body", (x, f, 1.6), (x, f - .75, 1.6 + h), w, (0, 1, .2), ("glow_flame", "glow_hot"), .3, .4, seg=1)
        else:
            for x, f, h in ((0, .75, .55), (.22, .35, .5), (-.22, .3, .5)):
                a.leaf("Body", (x * .6, f, 1.62), (x * 1.6, f - .5, 1.75 + h), .22, (0, 1, .6), ("soot_light", "soot", "soot"), .16)
    return make


def collar(a, bone, c, d, r, fires):
    """Iron band with a white-hot channel, spikes and flames streaming off the nape."""
    c = Vector(c)
    s, u, n = basis(d, (0, 1, 0))
    for q, w, h, slot in ((0, .14, .36, "iron"), (.05, .15, .15, "glow_hot")):
        loop = [c + (s * cos(2 * pi * i / 9) + u * sin(2 * pi * i / 9)) * (r + q) for i in range(10)]
        a.sweep(bone, loop, [(w, h)] * 10, slot, n=4, e=.5, up=tuple(n), ends=(0, 0))
    for i in range(6):
        q = 2 * pi * (i + .5) / 6
        o = s * cos(q) + u * sin(q)
        a.horn(bone, [c + o * (r + .08), c + o * (r + .66)], .19, ("iron_light",), n=4, steps=1)
    for x, h, w in ((0, 1.25, .7), (.95, 1.0, .55), (-.95, 1.0, .55))[:fires]:
        o = (s * sin(x) - u * cos(x))
        a.flame(bone, c + o * r, c + o * (r + .75 * h) - n * h * .75, w, tuple(o), ("glow_flame", "glow_hot")[:1 if x else 2], .35, .3, seg=1)


def chain(a, points, size=.27):
    """Alternating iron links along a sagging line."""
    pts = [Vector(p) for p in points]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        d = (q - p).normalized()
        s, u, n = basis(d, (0, 1, .02))
        a.ring("Body", (p + q) / 2, s if i % 2 else u, size, .1, "iron_light" if i % 2 else "iron", 6, 3, up=tuple(d))


def build(b):
    a = Art(b)
    # Deep chest, tucked waist, strong haunches.
    a.blob("Body", *CHEST[:2], "coat", e=CHEST[2], n=14, k=8, paint=lambda x, f, z: "tan" if f > .35 and abs(x) < .55 and z < .45 else "soot" if z > .7 else None)
    a.sweep("Body", [(0, .2, 3.85), (0, -1.1, 3.8), (0, -2.3, 3.75)], [(1.7, 1.45), (1.35, 1.2), (1.45, 1.35)], "coat", n=14, steps=2, paint=lambda t, s, v: "soot" if v > .75 else "coat_dark" if v < -.6 else None)
    a.blob("Body", (0, -2.35, 3.7), (1.62, 1.35, 1.45), "coat", e=.85, n=13, k=8, paint=lambda x, f, z: "soot" if z > .72 else None)

    # Three necks and three opinions.
    for bone, at, neck, rot, size, mood in (("Head", (0, 1.35, 6.55), [(0, .2, 4.4), (0, .75, 5.6), (0, 1.35, 6.7)], (0, 0, 0), 1.18, "command"),
                                            ("Wing_L", (2.2, 1.2, 5.55), [(.75, .5, 4.3), (1.45, .8, 4.9), (2.2, 1.15, 5.7)], (2, 10, 30), .98, "joy"),
                                            ("Wing_R", (-2.2, 1.2, 5.45), [(-.75, .5, 4.3), (-1.45, .8, 4.9), (-2.2, 1.15, 5.6)], (-6, -13, -30), .98, "doze")):
        a.sweep("Body", neck, [1.12, .98, .9] if mood == "command" else [1.0, .88, .8], "coat", n=12, up=(0, 1, 0), steps=2, ends=(0, 0), paint=lambda t, s, v: "tan" if v > .6 else "soot" if v < -.6 else None)
        a.place(hound(mood), bone, at, rot, size, 7)
        d = Vector(neck[1]) - Vector(neck[2])
        collar(a, "Body", Vector(neck[1]).lerp(Vector(neck[2]), .42), d, 1.02 if mood == "command" else .9, 3 if mood == "command" else 1)

    # Chains meet at a heavy ring on the breastbone.
    hub = Vector((0, 2.42, 3.6))
    a.ring("Body", hub, (0, 1, .1), .48, .13, "iron_light", 10, 4)
    a.tile("Body", hub + Vector((0, -.16, 0)), (0, 1, .1), oval(.34, .34, 1, 8), .14, "glow_hot", "iron_dark", .25, .3)
    chain(a, [(0, 1.95, 5.35), (0, 2.12, 4.95), (0, 2.28, 4.52), (0, 2.4, 4.08)])
    for sx in (1, -1):
        chain(a, [(1.72 * sx, 1.72, 4.62), (1.42 * sx, 2.0, 4.25), (1.02 * sx, 2.18, 3.98), (.55 * sx, 2.32, 3.78)])

    # Ragged soot mantle with a burning spine.
    for f, z, count, r, h in ((-.2, 4.75, 5, 1.6, 1.25), (-1.35, 4.45, 4, 1.32, 1.15)):
        for i in range(count):
            q = pi * (.1 + .8 * i / (count - 1))
            o = Vector((cos(q), 0, sin(q)))
            base = Vector((o.x * r, f, 3.75 + o.z * 1.42))
            a.leaf("Body", base, base + o * .34 * h + Vector((0, -1.2 * h, -.05)), .46, o, ("soot_light", "soot", "soot"), .3)
    for f, z, h, w in ((-.95, 5.1, 1.3, 1.0), (-1.9, 4.95, 1.15, .95), (-2.75, 4.7, .9, .8)):
        a.flame("Body", (0, f, z), (0, f - h * .6, z + h), w, (0, 1, .3), ("glow_flame", "glow_hot"), .3, .42, seg=1)

    # Whip tail ending in a torch.
    a.sweep("Body", [(0, -3.3, 4.1), (0, -4.2, 4.3), (.2, -4.9, 5.2), (.4, -4.85, 6.3)], [.52, .4, .32, .3], "coat", n=6, steps=2, paint=lambda t, s, v: "soot" if v > .5 or t > .75 else None)
    a.ring("Body", (.4, -4.85, 6.15), (0, 0, 1), .38, .12, "iron_light", 9, 4)
    a.flame("Body", (.4, -4.85, 6.2), (.4, -4.6, 8.5), 1.35, (0, 1, 0), ("glow_flame", "glow_hot"), .4, .62, seg=1)
    a.flame("Body", (.4, -5.0, 6.2), (.45, -5.7, 7.5), .75, (0, 1, 0), ("glow_flame", "glow_hot"), -.4, .45, seg=1)

    # Legs with tan points, iron shackles and blunt claws.
    for leg, x, f, front in (("Leg_F_L", 1.32, .85, True), ("Leg_B_L", 1.2, -2.35, False)):
        path = [(x - .1, f, 2.95), (x + .12, f - .05, 1.9), (x + .1, f - (0 if front else .28), 1.1), (x + .1, f + .1, .5)]
        a.sweep(leg, path, [(.86, 1.0 if front else 1.2), (.72, .84 if front else 1.0), (.52, .56), (.56, .6)], "coat", True, .9, 9, (0, 1, 0), steps=1, ends=(1, 0), paint=lambda t, s, v: "tan" if t > .7 else "tan_shade" if t > .6 else None)
        a.blob(leg, (x + .1, f + .34, .36), (.74, .92, .36), "tan", True, .72, 9, 5)
        for i in (-1, 0, 1):
            a.horn(leg, [(x + .1 + i * .38, f + 1.0 - .08 * abs(i), .36), (x + .1 + i * .41, f + 1.55 - .12 * abs(i), .1)], .2, ("nose",), True, 5, 1)
        if front:  # one broken shackle
            chain_at = [(x + .82, f + .35, .95), (x + 1.0, f + .6, .62), (x + 1.02, f + .95, .3)]
            for i, (p, q) in enumerate(zip(chain_at, chain_at[1:])):
                a.ring(leg, (Vector(p) + Vector(q)) / 2, (1, .2, 0) if i else (0, 1, .3), .24, .09, "iron_light", 6, 3)
            a.sweep(leg, [(x + .1 + .66 * cos(q), f + .02 + .7 * sin(q), .98) for q in [2 * pi * i / 10 for i in range(11)]], [(.1, .18)] * 11, "iron", n=4, ends=(0, 0), paint=lambda t, s_, v: "iron_light" if v > .5 else None)
    a.lower(.55)
    a.finish()
