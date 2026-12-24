"""Grand Morel rebuilt for the Oasis. The shaggy teal mushroom monarch with a rose spotted cap and gold regalia, now with frond fur,
glowing gills, cactus blossoms, a spring-water amulet and mushroom sprouts on its back."""
from math import sin, cos, pi, radians
import random
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Morelmonarch"
FAMILY = "chibi"
PALETTE = dict(cap="d9284f", rose="f0557a", wine="8f1c46", spot="fff0d6", gill="c78be6", violet="7d45b0", fur="24b09c", light="62ddc4", dark="13767c", deep="0d4f5c", face="ffe2ba", shade="e8b98a", cheek="ff84a8",
               gold="ffb72a", shine="ffe07c", amber="b86f1a", mouth="5a1838", tongue="ee5d7c", ivory="fff5dc", leaf="5bbf5a", moss="2f8a4c", ink="24123a", white="ffffff", glow_spore="5ffff0", glow_eye="ffe45a", glow_pink="ff86cf")
BODY = ((0, 0, 5.3), (3.35, 2.95, 3.0))
FACE = ((0, .55, 9.35), (3.05, 2.65, 2.4))
EYE = (1.3, 2.75, 9.75)
CAP = Vector((0, .1, 11.0))
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, 0, 3.6), Chest=(0, 0, 5.2), Neck1=(0, 0, 7.3), Neck2=(0, 0, 7.4), Head=(0, .1, 7.6), Jaw=(0, 1.9, 8.3), Crest=(0, 0, 11.0), Back=(0, -2.4, 6.4), Charm=(0, 2.7, 7.0),
              SpinA=(0, 0, 9), SpinB=(0, 0, 5), Tail1=(0, -2.6, 4.0), Ear1_L=(2.9, .4, 9.4), Ear2_L=(3.4, .3, 9.5), Lid_L=EYE, Arm_L=(3.05, .2, 7.0), Forearm_L=(4.2, .5, 5.6), Hand_L=(4.5, 1.0, 4.2),
              Thigh_L=(1.7, .05, 3.5), Shin_L=(1.8, .65, 2.35), Foot_L=(1.85, .15, 1.05))
MOTION = dict(gait="heavy", design_speed_walk=6, design_speed_run=22, stride_walk=3.0, stride_run=4.0, scale=.882, time_walk=22 / 30, time_run=14 / 30, lift=.85, toe=2.0, heel=1.0, roar=26, raise_=66, slam=104)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Crest", (0, 0, 15.9), (0, 0, 1)), ("Mouth", "Jaw", (0, 3.6, 8.5), (0, 1, 0)), ("FootL", "Foot_L", (1.85, .6, .1), (0, 0, 1)),
    ("FootR", "Foot_R", (-1.85, .6, .1), (0, 0, 1)), ("Back", "Back", (0, -3.6, 7.4), (0, -.4, 1)), ("Gem", "Charm", (0, 3.8, 6.3), (0, 1, 0)),
    ("TailTip", "Crest", (0, 0, 10.8), (0, 0, -1)), ("Impact", "Root", (0, 4.8, .2), (0, 0, 1))]]
CLEARANCE = [("Foot_L", "Foot_R")]
STYLE = dict(
    ambient=[dict(name="CapSpores", anchor="Crown", color="7dfff0", size=.6, speed=[.8, 2.4], spread=80, accel=[0, -.5, 0], life=[1, 2], rates=[4, 18, 16]),
             dict(name="PodSpores", anchor="Back", color="ff9ad8", size=.6, speed=[1, 3], spread=50, rates=[2.5, 12, 14]),
             dict(name="GillDust", anchor="TailTip", color="ffe9b0", size=.4, speed=[.5, 1.5], spread=85, accel=[0, -1.4, 0], life=[.9, 1.6], rates=[3, 14, 14])],
    dust=dict(color="ecd49a"), roar=dict(anchor="Mouth", color="9ffff0", ring="5ffff0", size=1.6),
    impact=dict(anchor="Impact", color="ff9ad8", ring="ffa8dc", size=1.5), light=dict(anchor="Gem", color="6ffbf0", range=14, levels=[.8, 2.8, 2.2]))


def build(b):
    f = Shapes(b)
    ball, tube, ring, leaf = f.ball, f.tube, f.ring, f.leaf
    rng = random.Random(21)

    def lock(bone, body, az, el, length, width, slots, pair=False, flare=.3):
        p, n = on_ball(body, az, el)
        s = Vector((0, 0, 1)).cross(n).normalized()
        down = -(n.cross(s)).normalized()
        leaf(bone, p - down * length * .15, p + (down + n * flare + s * rng.uniform(-.14, .14)) * length, width, n, slots, .18, pair, .42, -.1)

    # frond fur over a round body, cream waistcoat
    ball("Chest", *BODY, "dark", n=16, k=10, low=("deep", .3))
    ball("Hips", (0, 0, 3.35), (2.7, 2.4, 1.4), "deep", n=14, k=6)
    for row, (el, count, length, width) in enumerate([(-34, 12, 1.5, .62), (-8, 13, 1.6, .7), (18, 12, 1.6, .7), (42, 10, 1.4, .64)]):
        for i in range(count):
            az = 360 * (i + .5 * (row % 2)) / count + 90
            front = abs((az - 90 + 180) % 360 - 180)
            if row in (0, 1, 2) and front < 27:
                continue
            lock("Chest", BODY, az, el, length * rng.uniform(.9, 1.1), width, ("light", "fur", "dark") if (i + row) % 3 else ("fur", "dark", "deep"))
    vest = ((0, 1.05, 5.15), (2.05, 2.15, 2.35))
    ball("Chest", *vest, "face", n=16, k=9)
    f.seam("Chest", BODY, vest, .16, "gold", 26)
    for z in (4.2, 5.05, 5.9):
        f.jewel("Chest", (0, 1.05 + 2.15 * (1 - ((z - 5.15) / 2.35) ** 2) ** .5 + .02, z), (0, 1, (z - 5.15) * .25), .28, "shine", "gold", n=8)
    ring("Chest", (0, 0, 3.75), (0, 0, 1), 2.72, .26, "gold", 20, 5, squash=.9)
    f.jewel("Chest", (0, 2.62, 3.72), (0, 1, -.1), .5, "glow_spore", "gold", n=4, tall=1.25)

    # legs: shaggy knees, gold boots with curled toes
    ball("Thigh_L", (1.72, .05, 3.15), (1.35, 1.35, 1.15), "dark", True, 10, 6)
    knee = ((1.8, .4, 2.35), (1.18, 1.2, .95))
    ball("Shin_L", *knee, "dark", True, 10, 6)
    for i in range(7):
        lock("Shin_L", knee, i * 51.4, 6, 1.05, .5, ("light", "fur", "dark") if i % 2 else ("fur", "dark", "deep"), True, .3)
    ring("Foot_L", (1.85, .2, 1.38), (0, 0, 1), 1.12, .24, "shine", 14, 5, True)
    f.loft("Foot_L", (1.85, .6, 0), [(0, 1.3, 1.85, "amber"), (.28, 1.42, 1.98, "amber"), (.42, 1.36, 1.92, "shine"), (.85, 1.24, 1.68, "gold"), (1.25, 1.0, 1.12, "gold", 0, -.34)], (0, 0, 1), (0, 1, 0), 16, True)
    tube("Foot_L", [(1.85, 2.2, .62), (1.85, 2.85, .8), (1.85, 3.1, 1.35), (1.85, 2.75, 1.7)], [.6, .42, .28, .16], ["gold", "shine"], 9, True)
    ball("Foot_L", (1.85, 2.65, 1.75), (.26, .26, .26), "glow_spore", True, 7, 5)

    # arms: pauldrons, sleeves, gauntlets, paws
    a, e, h = (Vector(PIVOTS[n]) for n in ("Arm_L", "Forearm_L", "Hand_L"))
    ball("Arm_L", a + Vector((.2, 0, -.1)), (1.15, 1.15, 1.2), "dark", True, 11, 7)
    arm = ((3.5, .28, 6.55), (1.2, 1.2, 1.25))
    for i in range(6):
        lock("Arm_L", arm, -100 + 42 * i, -4, 1.35, .56, ("light", "fur", "dark") if i % 2 else ("fur", "dark", "deep"), True, .22)
    for j in range(3):
        f.plate("Arm_L", (3.35 + .42 * j, .2, 8.0 - .42 * j), (0, -1.12 + .1 * j, 0), (.62, 0, -.72), (.24, 0, .34), ("shine", "gold", "amber"), "shine")
    f.jewel("Arm_L", (3.42, .2, 8.28), (.4, 0, 1), .34, "glow_pink", "shine", True, 6, up=(0, 1, 0))
    tube("Forearm_L", [e, e.lerp(h, .5), h], [.92, .98, .8], ["dark", "deep"], 10, True)
    f.loft("Forearm_L", e.lerp(h, .28), [(0, .98, .98, "amber"), (.12, 1.1, 1.1, "shine"), (.7, 1.0, 1.0, "gold"), (.84, 1.06, 1.06, "shine")], tuple(h - e), (0, 1, 0), 12, True)
    f.jewel("Forearm_L", e.lerp(h, .52) + Vector((1.0, .1, .1)), (1, .1, .2), .32, "glow_spore", "shine", True, 6)
    ball("Hand_L", (4.6, 1.2, 3.55), (1.08, 1.05, .95), "light", True, 11, 7)
    for x, y, z in ((5.25, 1.75, 3.1), (4.65, 2.0, 2.95), (4.05, 1.85, 3.05)):
        ball("Hand_L", (x, y, z), (.4, .42, .42), "light", True, 7, 5)
        tube("Hand_L", [(x, y + .2, z - .05), (x, y + .75, z - .45)], [.18, .02], ["ivory"], 5, True)
    ball("Hand_L", (3.75, 1.45, 3.75), (.38, .42, .4), "light", True, 7, 5)

    # collar of gold leaves and the spring amulet
    ring("Chest", (0, .1, 7.35), (0, .1, 1), 2.35, .28, "gold", 20, 5, squash=.92)
    for i in range(12):
        q = 2 * pi * i / 12
        d = Vector((cos(q), sin(q) * .92, 0))
        leaf("Chest", Vector((0, .1, 7.45)) + d * 2.1, Vector((0, .1, 6.75)) + d * 3.35, .5, d + Vector((0, 0, .9)), ("shine", "gold", "amber") if i % 2 else ("rose", "cap", "wine"), .14, droop=-.12)
    c = Vector((0, 3.4, 6.45))
    f.star("Charm", c, (0, 1, .1), 1.02, "gold", .2, 8, .72, "shine")
    f.jewel("Charm", c + Vector((0, .16, .02)), (0, 1, .1), .66, "glow_spore", "shine", n=4, tall=1.35)

    # head: wide cream face with a proud nose, moustache and beard fronds
    ball("Head", *FACE, "face", n=18, k=11)
    ball("Head", (0, -.55, 9.2), (3.15, 2.35, 2.35), "dark", n=14, k=8)
    back = ((0, -.5, 9.4), (3.15, 2.4, 2.3))
    for row, (el, count) in enumerate(((22, 9), (-8, 9))):
        for i in range(count):
            az = 170 + 200 * (i + .5 * row) / count
            lock("Head", back, az, el, 1.55, .66, ("light", "fur", "dark") if (i + row) % 2 else ("fur", "dark", "deep"), False, .28)
    ball("Ear1_L", (3.15, .5, 9.25), (.75, .5, .85), "face", True, 9, 6)
    ball("Ear1_L", (3.3, .8, 9.25), (.45, .3, .52), "shade", True, 8, 5)
    ring("Ear2_L", (3.55, .5, 8.25), (0, 1, 0), .3, .09, "gold", 10, 4, True)
    ball("Head", (0, 3.45, 9.15), (.62, .55, .5), "shade", n=10, k=6)
    ball("Head", (2.3, 2.45, 8.75), (.55, .32, .4), "cheek", True, 8, 5)
    look = (.2, 1, .03)
    f.cap("Head", EYE, 1.04, look, 76, "shade", True, 14, 2)
    f.eye("Head", "Lid_L", Vector(EYE) + Vector((.03, .1, 0)), 1.08, look, "glow_eye", "shade", stern=.34, open_=48)
    tube("Head", [(.35, 3.85, 10.55), (1.1, 3.85, 10.9), (2.1, 3.3, 11.15), (2.85, 2.4, 11.0)], [.14, .36, .34, .08], ["fur", "light"], 6, True)
    for i in range(2):
        leaf("Head", (.25, 3.45, 8.6 - .12 * i), (2.5 - .5 * i, 3.0, 8.35 - .75 * i), .42 - .08 * i, (0, 1, .25), ("light", "fur", "dark"), .22, True, .4, -.1)
    ball("Jaw", (0, 2.2, 7.75), (1.55, 1.25, .7), "face", n=12, k=6)
    ball("Jaw", (0, 2.45, 8.1), (1.2, 1.05, .36), "mouth", n=10, k=5)
    ball("Jaw", (0, 2.6, 8.2), (.7, .8, .24), "tongue", n=8, k=4)
    f.slab("Jaw", [(.28, 3.38, 8.1), (.82, 3.3, 8.1), (.8, 3.3, 8.72), (.3, 3.38, 8.72)], .22, "ivory", normal=(.1, 1, 0))
    for i in range(5):
        q = radians(-50 + 25 * i)
        leaf("Jaw", (sin(q) * 1.1, 2.3 + cos(q) * .85, 7.45), (sin(q) * 1.35, 2.7 + cos(q) * .85, 5.95 + .5 * abs(i - 2)), .4, (sin(q), cos(q), 0), ("light", "fur", "dark") if i % 2 else ("fur", "dark", "deep"), .18)

    # cap: deep dome, rolled gold rim, lit gills and raised spots
    prof = [(0, 5.35, 5.05), (.55, 5.5, 5.2), (1.35, 5.2, 4.95), (2.3, 4.35, 4.15), (3.2, 3.1, 2.95), (3.9, 1.7, 1.65), (4.25, .75, .75), (4.35, 0, 0)]
    tones = ["wine", "wine", "cap", "cap", "rose", "rose", "rose", "rose"]
    f.loft("Crest", CAP + Vector((0, 0, .35)), [(z, x, y, s) for (z, x, y), s in zip(prof, tones)], (0, 0, 1), (0, 1, 0), 24)
    f.loft("Crest", CAP - Vector((0, 0, .15)), [(0, 2.6, 2.4, "violet"), (.3, 4.6, 4.35, "gill"), (.55, 5.3, 5.0, "gill")], (0, 0, 1), (0, 1, 0), 20)
    for i in range(18):
        q = 2 * pi * i / 18
        d = Vector((cos(q), sin(q) * .95, 0))
        tube("Crest", [CAP + d * 2.6 + Vector((0, 0, -.12)), CAP + d * 5.0 + Vector((0, 0, .22))], [.08, .12], ["glow_spore" if i % 3 == 0 else "violet"], 4)
    ring("Crest", CAP + Vector((0, 0, .5)), (0, 0, 1), 5.4, .24, "gold", 28, 5, squash=.95)
    for i in range(14):
        q = 2 * pi * (i + .5) / 14
        d = Vector((cos(q) * 5.45, sin(q) * 5.18, 0))
        f.loft("Crest", CAP + d + Vector((0, 0, -.35)), [(0, 0, 0, "shine"), (.3, .2, .2, "shine"), (.65, .1, .1, "gold")], n=6)
    dome = (CAP + Vector((0, 0, .7)), Vector((5.35, 5.05, 4.0)))
    for az, el, r, slot in ((62, 24, .95, "spot"), (108, 18, .7, "spot"), (88, 50, .85, "spot"), (130, 44, .5, "glow_spore"), (40, 52, .55, "spot"), (12, 22, .85, "spot"), (-22, 42, .7, "glow_spore"),
                            (-40, 16, .6, "spot"), (165, 26, .9, "spot"), (190, 50, .6, "spot"), (212, 18, .55, "glow_spore"), (240, 38, .95, "spot"), (278, 18, .75, "spot"), (300, 48, .65, "spot"), (322, 20, .45, "glow_spore"), (0, 72, .6, "spot"), (180, 74, .5, "spot")):
        p, n = on_ball(dome, az, el, -.02)
        s = Vector((0, 0, 1)).cross(n).normalized()
        u = n.cross(s)
        k = 9
        rim = [p + (s * cos(2 * pi * i / k) + u * sin(2 * pi * i / k)) * r for i in range(k)]
        f.slab("Crest", rim, .22, slot, slot, normal=n, bulge=.16)
    # crown on the cap: gold spires around a spring crystal
    t = CAP + Vector((0, 0, 4.45))
    ring("Crest", t, (0, 0, 1), 1.0, .19, "gold", 16, 5)
    for i in range(6):
        q = 2 * pi * i / 6
        d = Vector((cos(q), sin(q), 0))
        leaf("Crest", t + d * .95, t + d * 1.35 + Vector((0, 0, 1.1 if i % 2 else .8)), .3, d, ("shine", "gold", "amber"), .12, belly=.35)
    f.loft("Crest", t, [(0, .3, .3, "glow_pink"), (.6, .5, .5, "glow_pink"), (1.55, .02, .02, "glow_pink")], n=6)
    # cactus blossoms on the rim
    for az, r in ((52, .5), (150, .42), (262, .5)):
        o = CAP + Vector((cos(radians(az)) * 5.2, sin(radians(az)) * 4.95, .95))
        n = Vector((cos(radians(az)), sin(radians(az)), .8)).normalized()
        s = Vector((0, 0, 1)).cross(n).normalized()
        u = n.cross(s)
        for i in range(6):
            q = 2 * pi * i / 6
            d = s * cos(q) + u * sin(q)
            leaf("Crest", o + n * .1, o + d * r * 1.7 + n * .35, r * .5, n, ("cheek", "rose", "cap"), .1)
        ball("Crest", o + n * .28, (.24,) * 3, "glow_eye", n=6, k=4)
        for g in (-1, 1):
            leaf("Crest", o, o + s * g * 1.25 - u * .25, .3, n, ("leaf", "moss", "moss"), .1)

    # mushroom sprouts and spore pods on the back
    for x, y, z, k in ((0, -3.0, 7.0, 1.0), (1.35, -2.7, 6.1, .72), (-1.3, -2.75, 6.25, .78), (.75, -2.95, 5.0, .55), (-.6, -3.05, 5.2, .6)):
        o = Vector((x, y, z))
        n = Vector((x * .35, -1, .75)).normalized()
        tube("Back", [o - n * .6, o + n * .75 * k], [.3 * k, .36 * k], ["face"], 7)
        f.loft("Back", o + n * .7 * k, [(0, .5 * k, .5 * k, "gill"), (.1 * k, .98 * k, .98 * k, "gill"), (.4 * k, .92 * k, .92 * k, "cap"), (.75 * k, .5 * k, .5 * k, "rose"), (.88 * k, 0, 0, "rose")], tuple(n), (0, 0, 1), 11)
        ball("Back", o + n * 1.55 * k, (.24 * k,) * 3, "glow_spore", n=6, k=4)
    # tail: one big sprout
    tube("Tail1", [(0, -2.4, 4.0), (0, -3.3, 4.0), (0, -3.9, 4.6)], [.62, .55, .42], ["dark", "fur"], 9)
    f.loft("Tail1", (0, -3.95, 4.55), [(0, .6, .6, "gill"), (.12, 1.2, 1.2, "gill"), (.5, 1.12, 1.12, "cap"), (.95, .62, .62, "rose"), (1.12, 0, 0, "rose")], (0, -.45, 1), (0, 1, 0), 13)
    ball("Tail1", (0, -4.45, 5.72), (.34, .34, .34), "glow_spore", n=8, k=5)
