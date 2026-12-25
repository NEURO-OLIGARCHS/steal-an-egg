"""Gloomhorn, an original Cursed Lands spider: moon-marked velvet, bone horns and far too many lovely eyes."""
import math

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "velvet": "4b3a94", "velvet_light": "6a55c2", "velvet_dark": "33276b", "velvet_deep": "211846", "fluff": "8d74dd", "fluff_light": "b7a2f5",
    "bone": "f2e4c8", "bone_shade": "cfb994", "bone_dark": "9c8468", "ink": "140e28", "white": "f6f1ff", "iris": "25cfd6", "iris_light": "b6fff2", "spark": "ffffff",
    "blush": "c65fae", "mouth": "2a1236", "moon": "e6dcff", "gold": "eab654", "gold_dark": "a87338", "glow_moon": "6ff7ea", "glow_dim": "3fd0d8",
}
PIVOTS = {"Leg_F_L": P(1.25, 1.0, 2.9), "Leg_F_R": P(-1.25, 1.0, 2.9), "Leg_B_L": P(1.2, -.35, 2.9), "Leg_B_R": P(-1.2, -.35, 2.9)}


def build(b):
    k = Kit(b)
    # Eight bent legs: velvet thighs, bone cuffs and tapered boots.
    for bone, base, legs in (("Leg_F_L", Vector((1.2, 1.0, 2.9)), ((52, 3.55, 4.7), (14, 3.95, 5.0))), ("Leg_B_L", Vector((1.15, -.35, 2.9)), ((-20, 4.0, 5.1), (-54, 3.85, 4.9)))):
        for deg, reach, high in legs:
            a = math.radians(deg)
            d = Vector((math.cos(a), math.sin(a), 0))
            o = base + d * .1 + Vector((0, .25 if deg > 30 else -.3 if deg < -30 else 0, 0))

            def at(r, z):
                p = o + d * r
                return (p.x, p.y, z)
            k.tube(bone, [at(0, 2.9), at(.85, 3.75), at(1.75, high - .35), at(2.15, high - .32)], [.36, .46, .42, .3], ["velvet", "velvet_light", "velvet"], 7, True)
            k.soft(bone, at(2.12, high - .3), (.42, .42, .4), "fluff", 2.3, 2, pair=True)
            k.tube(bone, [at(2.12, high - .3), at(2.5, 3.2), at(2.62, 2.9), at(2.85, 1.6), at(2.92, 1.32), at(reach - .75, 0)], [.31, .3, .33, .25, .27, .07],
                   ["velvet_dark", "bone", "velvet_dark", "glow_dim", "velvet_deep"], 7, True)
            for turn in (-.5, .5):
                side = Vector((-d.y, d.x, 0)) * turn
                k.leaf(bone, Vector(at(2.05, high - .1)) + side * .3, Vector(at(2.35, high + .55)) + side * 1.1, .2, d + Vector((0, 0, .6)), ("fluff_light", "fluff", "velvet_light"), .1, True)

    # Raised velvet abdomen carrying a moon and its phases.
    belly, r = (0, -2.05, 4.2), (2.05, 2.15, 1.85)
    k.soft("Body", belly, r, "velvet", 2.4, 5, rot=(-14, 0, 0), warp=lambda x, f, z: (x * (1 + .08 * f), f, z),
           paint=lambda x, f, z: "velvet_dark" if z < -.45 else "velvet_light" if z > .86 else None)
    q, m = k.on("Body", belly, (0, -.62, 1))
    k.decal("Body", q, m, 1.05, 1.05, "velvet_deep", .05, 14)
    k.crescent("Body", q, m, .84, "glow_moon", 205, .6, .06, 10)
    q, m = k.on("Body", (.28, -2.5, 4.6), (.12, -.62, 1))
    k.star("Body", q + m * .04, m, .27, "moon", .1, 4, .38)
    for i, (deg, turn, bite) in enumerate(((24, 180, .45), (48, 180, .75), (74, 180, 1.05))):
        a = math.radians(deg)
        for s in (1, -1):
            q, m = k.on("Body", (0, -1.75, 4.35), (math.sin(a) * s, .18, math.cos(a)))
            k.crescent("Body", q, m, .36 - i * .03, "moon", 0 if s > 0 else 180, bite, .07, 6)
    for x, f, z, w in ((1, -.7, .45, .13), (.8, -1, .1, .17), (1, -.35, -.15, .11), (.45, -1, -.35, .15), (.25, -1, .32, .1), (.95, -.9, -.3, .1), (.6, .1, 1, .1)):
        for s in (1, -1):
            q, m = k.on("Body", belly, (x * s, f, z))
            k.star("Body", q + m * .01, m, w * 1.5, "moon" if w < .14 else "glow_moon", .07, 4, .42)
    k.cone("Body", (0, -3.75, 3.35), (0, -4.35, 3.2), .55, .2, "velvet_deep", 7)
    k.tube("Body", [(0, -4.3, 3.2), (0, -4.55, 2.6), (0, -4.5, 1.9)], [.035, .035, .035], ["moon"], 4)
    k.crescent("Body", (0, -4.5, 1.58), (0, -1, 0), .34, "gold", 180, .62, .1, 7, project=False)
    k.crescent("Body", (0, -4.5, 1.58), (0, 1, 0), .34, "gold_dark", 0, .62, .0, 7, project=False)

    # Head with a velvet ruff, long bone horns and a shy fanged smile.
    k.soft("Body", (0, .75, 3.25), (1.75, 1.5, 1.45), "velvet", 2.6, 5, paint=lambda x, f, z: "velvet_light" if z > .8 else "velvet_dark" if z < -.7 else None)
    for i in range(11):
        a = math.radians(-125 + 25 * i)
        d = Vector((math.sin(a), 0, math.cos(a)))
        o = Vector((0, -.05, 3.35))
        k.leaf("Body", o + Vector((d.x * 1.25, 0, d.z * 1.0)), o + Vector((d.x * 2.2, -.45, d.z * 1.85)), .46, (0, 1, .15) if d.z > -.3 else (0, 1, -.1),
               ("fluff_light", "fluff", "velvet_light") if i % 2 else ("fluff", "velvet_light", "velvet"), .16, belly=.55)
    for s in (1, -1):
        path = [(.85 * s, .55, 4.3), (1.25 * s, .35, 5.15), (1.95 * s, .15, 5.75), (2.45 * s, .1, 6.4), (2.55 * s, .25, 7.05), (2.3 * s, .5, 7.65)]
        k.tube("Body", path, [.46, .4, .34, .27, .17, .03], ["bone_dark", "bone_shade", "bone", "bone", "bone"], 8)
        for i in (1, 2, 3):
            d = Vector(path[i + 1]) - Vector(path[i - 1])
            k.ring("Body", path[i], d, .43 - i * .06, .07, "bone_shade" if i > 1 else "gold", 8, 4)
    k.crescent("Body", (0, 1.55, 4.42), (0, .7, 1), .34, "glow_moon", 90, .6, .07, 8)

    # Two huge eyes, two worried ones and a sprinkling of beads.
    p, n = k.front("Body", .78, 3.42)
    k.eye("Body", (p.x, p.y - .12, p.z), (.22, 1, .06), .72, .8, "iris", "iris_light", white="white", tilt=2, look=(-.06, -.03), gaze=.8, n=14)
    q, m = k.on("Body", (0, .75, 3.7), (1, .62, .2))
    k.eye("Body", (q.x - .05, q.y - .02, q.z), (1, .75, .15), .3, .34, "iris", None, pupil=(.5, .6), n=8)
    q, m = k.front("Body", .42, 4.38)
    k.eye("Body", (q.x, q.y - .02, q.z), (.12, 1, .5), .23, .25, "iris", None, pupil=(.5, .6), n=8)
    k.brow("Body", (.86, p.y, 4.28), (.25, 1, .4), .42, .1, "fluff", -16)
    k.disc("Body", (1.34, 1.82, 2.62), (.65, 1, -.1), .28, .16, "blush", .05, 8, pair=True, plain=True)
    k.crease("Body", [(-.56, 2.2, 2.62), (-.28, 2.3, 2.43), (0, 2.3, 2.38), (.28, 2.3, 2.43), (.6, 2.2, 2.66)], .06, "mouth", .02)
    for x in (.27,):
        k.tube("Body", [(x, 2.16, 2.5), (x + .02, 2.34, 2.25), (x - .06, 2.3, 1.95)], [.15, .13, .02], ["bone"], 6, True)
    k.tube("Body", [(.62, 1.75, 2.15), (.82, 2.35, 1.95), (.72, 2.75, 1.45)], [.24, .22, .18], ["velvet_light", "velvet"], 6, True)
    k.soft("Body", (.7, 2.8, 1.32), (.25, .25, .23), "fluff_light", 2.3, 2, pair=True)
