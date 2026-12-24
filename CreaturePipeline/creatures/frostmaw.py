"""Frostmaw, guardian of Frostpine Hollow. The shaggy yeti cub with glacier horns, grown into a brawler: layered fur locks,
a tusked underbite, ice-plated shoulders, crystal back ridge and huge blue fists."""
from math import sin, cos, pi, radians
import random
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Frostmaw"
FAMILY = "chibi"
PALETTE = dict(fur="f1f6ff", shade="c6d4f7", deep="93a6e2", skin="5f8df0", dusk="3b5fc4", ice="7fd8f5", frost="c4f2ff", teal="2ea6cf", cream="fff0cf", rose="f07fae", leather="5a3b52", gold="f2bf4d",
               ink="141a3a", white="ffffff", glow_ice="4fe6ff", glow_eye="6df0ff")
BODY = ((0, -.1, 4.7), (4.0, 3.45, 3.5))
SKULL = ((0, .35, 8.9), (3.55, 3.15, 3.0))
EYE = (1.22, 3.35, 9.35)
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, 0, 3.4), Chest=(0, 0, 4.8), Neck1=(0, 0, 7.0), Neck2=(0, 0, 7.1), Head=(0, .1, 7.3), Jaw=(0, 1.9, 7.75), Crest=(0, 0, 11.4),
              Back=(0, -2.8, 6.2), Charm=(0, 3.0, 6.2), SpinA=(0, 0, 9), SpinB=(0, 0, 5), Tail1=(0, -3.1, 3.2),
              Ear1_L=(3.2, .1, 9.2), Ear2_L=(4.0, 0, 9.2), Lid_L=EYE, Arm_L=(3.5, .2, 6.6), Forearm_L=(4.85, .5, 4.95), Hand_L=(5.2, 1.0, 3.2),
              Thigh_L=(1.9, .1, 3.3), Shin_L=(2.0, .7, 2.15), Foot_L=(2.05, .15, 1.0))
MOTION = dict(gait="heavy", design_speed_walk=6, design_speed_run=26, stride_walk=2.7, stride_run=4.0, scale=1.232, time_walk=28 / 30, time_run=15 / 30,
              lift=.8, toe=2.1, heel=1.1, roar=30)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Crest", (0, 0, 13), (0, 0, 1)), ("Mouth", "Jaw", (0, 4.0, 7.8), (0, 1, .1)), ("FootL", "Foot_L", (2.05, .6, .1), (0, 0, 1)),
    ("FootR", "Foot_R", (-2.05, .6, .1), (0, 0, 1)), ("Back", "Back", (0, -3.6, 8), (0, 0, 1)), ("Gem", "Charm", (0, 4.2, 5.6), (0, 1, 0)),
    ("TailTip", "Chest", (0, 0, 6), (0, 0, 1)), ("Impact", "Root", (0, 5, .2), (0, 0, 1))]]
CLEARANCE = [("Foot_L", "Foot_R")]
STYLE = dict(
    ambient=[dict(name="Snow", anchor="Back", color="e9f7ff", size=.42, speed=[.8, 2.4], spread=80, accel=[0, -1.4, 0], life=[1.1, 2], glow=.5, rates=[6, 22, 20]),
             dict(name="Breath", anchor="Mouth", color="cfeeff", texture="smoke", glow=.3, size=1.1, speed=[1.5, 3], spread=16, life=[.6, 1.2], rates=[1.5, 14, 11])],
    dust=dict(color="eaf4ff"), roar=dict(anchor="Mouth", color="bff0ff", ring="4fe6ff", size=1.8),
    impact=dict(anchor="Impact", color="d6f6ff", ring="7fe3ff", size=1.6), light=dict(anchor="Gem", color="4fe6ff", range=14, levels=[.7, 2.6, 2]))


def build(b):
    f = Shapes(b)
    ball, tube, ring = f.ball, f.tube, f.ring
    rng = random.Random(8)

    def lock(bone, body, az, el, length, width, slots=("fur", "shade", "deep"), pair=False, flare=.34, lift=.0):
        """Fur lock hanging down the surface of an ellipsoid."""
        p, n = on_ball(body, az, el, lift)
        s = Vector((0, 0, 1)).cross(n)
        s = s.normalized() if s.length > .01 else Vector((1, 0, 0))
        down = -(n.cross(s)).normalized()
        jitter = rng.uniform(-.16, .16)
        f.leaf(bone, p - down * length * .15, p + (down + n * flare + s * jitter) * length, width, n, slots, .22, pair, .42, -.12)

    def crystal(bone, base, tip, r, slot="ice", pair=False, n=5, top="frost"):
        p, q = Vector(base), Vector(tip)
        tube(bone, [p, p.lerp(q, .18), p.lerp(q, .66), q], [r * .82, r, r * .62, .02], ["teal", slot, top], n, pair)

    # layered coat
    ball("Chest", *BODY, "shade", n=16, k=10, low=("deep", .3))
    ball("Hips", (0, 0, 2.9), (3.1, 2.7, 1.55), "deep", n=14, k=6)
    for row, (el, count, length, width) in enumerate([(-34, 13, 1.75, .74), (-8, 14, 1.9, .82), (20, 13, 1.9, .82), (46, 10, 1.7, .78)]):
        for i in range(count):
            az = 360 * (i + .5 * (row % 2)) / count + 90
            front = abs((az - 90 + 180) % 360 - 180)
            if row in (1, 2) and front < 24:
                continue
            lock("Chest", BODY, az, el, length * rng.uniform(.9, 1.12), width, ("fur", "shade", "deep") if row else ("shade", "deep", "deep"))
    ball("Chest", (0, 1.3, 4.7), (2.25, 2.35, 2.35), "skin", n=14, k=8)
    for z in (4.0, 4.9):
        tube("Chest", [(-1.0, 3.42 + (z - 4) * .1, z), (0, 3.68, z - .16), (1.0, 3.42 + (z - 4) * .1, z)], [.05, .1, .05], ["dusk"], 4)

    # head: fur hood around a blue face
    ball("Head", *SKULL, "shade", n=16, k=10)
    for row, (el, count, length, width) in enumerate([(-6, 15, 1.75, .74), (24, 14, 1.8, .78), (52, 10, 1.7, .76)]):
        for i in range(count):
            az = 360 * (i + .5 * (row % 2)) / count + 90
            front = abs((az - 90 + 180) % 360 - 180)
            if front < (46 if row == 0 else 34 if row == 1 else 0):
                continue
            lock("Head", SKULL, az, el, length * rng.uniform(.9, 1.1), width)
    for i in range(7):
        a = radians(-66 + i * 22)
        f.leaf("Head", (sin(a) * 1.3, 1.9 + .5 * cos(a), 11.6), (sin(a) * 2.35, 3.55, 10.9 - .35 * abs(sin(a)) - (.35 if i % 2 else 0)), .5, (0, .8, .6), ("fur", "shade", "shade"), .24, droop=-.2)
    face = ((0, 1.75, 8.95), (2.45, 1.75, 2.05))
    ball("Head", *face, "skin", n=16, k=9)
    ball("Head", (0, 3.2, 8.35), (1.25, .85, .62), "ice", n=12, k=6)
    ball("Head", (0, 3.95, 8.68), (.5, .34, .32), "ink", n=8, k=5)
    ball("Head", (-.15, 4.22, 8.8), (.14, .07, .08), "white", n=5, k=3)
    ball("Head", (1.95, 2.95, 8.4), (.42, .3, .28), "rose", True, 8, 5)
    look = (.16, 1, .02)
    f.cap("Head", EYE, .98, look, 74, "dusk", True, 14, 2)
    f.eye("Head", "Lid_L", Vector(EYE) + Vector((.02, .1, 0)), .94, look, "glow_eye", "skin", stern=.4, open_=54)
    tube("Head", [(.3, 4.1, 9.95), (1.05, 4.08, 10.32), (1.95, 3.6, 10.68), (2.5, 2.95, 10.6)], [.2, .36, .32, .08], ["fur", "shade"], 6, True)
    # tusked underbite
    ball("Jaw", (0, 2.75, 7.35), (1.72, 1.5, .78), "skin", n=14, k=7)
    ball("Jaw", (0, 3.05, 7.72), (1.3, 1.2, .42), "ink", n=12, k=5)
    ball("Jaw", (0, 3.35, 7.85), (.7, .8, .28), "rose", n=9, k=4)
    tube("Jaw", [(1.02, 3.85, 7.6), (1.12, 4.12, 8.2), (1.0, 4.1, 8.95)], [.3, .25, .02], ["cream"], 7, True)
    for x in (.18, .55):
        f.loft("Jaw", (x, 4.12 - x * .3, 7.68), [(0, .17, .13, "cream"), (.38, .02, .02, "cream")], n=5, pair=True)
    for i in range(5):
        a = radians(-56 + i * 28)
        f.leaf("Jaw", (sin(a) * 1.3, 2.6 + cos(a) * 1.05, 7.0), (sin(a) * 1.5, 2.9 + cos(a) * .95, 5.75 + .4 * abs(i - 2) * .6), .42, (sin(a), cos(a), 0), ("fur", "shade", "deep"), .2)
    for x in (.42, 1.1):
        crystal("Jaw", (x, 3.72 - .2 * x, 6.95), (x * 1.05, 3.9 - .2 * x, 6.0 + .2 * x), .16, "frost", True, 4)

    # small furred ears with ice studs
    ball("Ear1_L", (3.65, .2, 9.3), (.95, .55, .85), "shade", True, 10, 6)
    ball("Ear1_L", (3.75, .52, 9.3), (.62, .36, .55), "skin", True, 9, 5)
    for i in range(3):
        f.leaf("Ear2_L", (3.9, .1, 9.7 - .4 * i), (5.3 - .15 * i, -.1, 10.0 - .85 * i), .36, (0, 1, .2), ("fur", "shade", "deep"), .18, True)

    # glacier horns with frost bands
    path = [(1.7, .4, 11.0), (2.7, .3, 11.7), (3.75, .15, 12.45), (4.1, 0, 13.5), (3.75, -.1, 14.6)]
    tube("Head", path, [.95, .82, .62, .4, .02], ["teal", "ice", "ice", "frost"], 7, True)
    for i, r in ((0, 1.0), (1, .88), (2, .68)):
        d = Vector(path[i + 1]) - Vector(path[i])
        ring("Head", Vector(path[i]).lerp(Vector(path[i + 1]), .3), d, r * .93, .13, "frost" if i else "gold", 10, 4, True)
    for t, o, h in ((1, (.75, .5, .25), .9), (2, (.95, .2, -.1), .8)):
        p = Vector(path[t])
        crystal("Head", p, p + Vector(o) * h * 1.2, .24, "ice", True, 4)

    # crystal ridge down the back, and a small crown of ice
    for i, (y, z, h, r) in enumerate([(-2.7, 7.4, 2.4, .62), (-3.35, 6.2, 2.7, .72), (-3.5, 4.7, 2.2, .62)]):
        crystal("Back", (0, y, z), (0, y - h * .72, z + h * .8), r)
        crystal("Back", (1.15, y + .1, z - .2), (1.75, y - h * .5, z + h * .52), r * .72, "ice", True)
        if i < 2:
            crystal("Back", (2.1, y + .45, z - .4), (2.95, y - h * .22, z + h * .32), r * .52, "teal", True)
    for x, h in ((0, 1.5), (.75, 1.05)):
        crystal("Crest", (x, .3, 11.4), (x * 1.5, .15, 11.75 + h), .34, "ice", x > 0)
    ball("Back", (0, -2.85, 6.1), (1.5, .7, 1.7), "glow_ice", n=10, k=6)

    # arms: ice pauldrons, shaggy sleeves, leather wraps, heavy fists
    ball("Arm_L", (3.75, .2, 6.45), (1.45, 1.4, 1.5), "shade", True, 12, 7)
    arm = ((3.9, .25, 6.2), (1.5, 1.45, 1.5))
    for i in range(6):
        lock("Arm_L", arm, -105 + i * 42, -4, 1.7, .66, pair=True, flare=.2)
    for v in ((3.4, .1, 7.45, 3.75, -.1, 9.0, .58), (4.25, .5, 7.25, 5.35, .75, 8.5, .5), (4.2, -.45, 7.2, 5.15, -1.0, 8.35, .46)):
        crystal("Arm_L", v[:3], v[3:6], v[6], "ice", True)
    tube("Forearm_L", [(4.7, .45, 5.35), (4.95, .6, 4.6), (5.2, 1.0, 3.2)], [1.08, 1.28, 1.05], ["shade", "deep"], 10, True)
    fore = ((4.95, .6, 4.7), (1.25, 1.25, 1.3))
    for i in range(7):
        lock("Forearm_L", fore, i * 51, 0, 1.6, .62, pair=True, flare=.22)
    ring("Forearm_L", (5.18, .95, 3.35), (.15, .28, -1), 1.05, .28, "leather", 12, 4, True)
    ring("Forearm_L", (5.2, 1.0, 3.05), (.15, .28, -1), 1.02, .12, "gold", 12, 4, True)
    ball("Hand_L", (5.3, 1.2, 2.3), (1.45, 1.35, 1.25), "skin", True, 12, 8)
    for i, (x, y, z) in enumerate([(6.25, 1.85, 1.75), (5.55, 2.2, 1.6), (4.8, 2.1, 1.65)]):
        ball("Hand_L", (x, y, z), (.52, .55, .55), "skin", True, 8, 5)
        tube("Hand_L", [(x, y + .35, z), (x + .05, y + .95, z - .5)], [.26, .02], ["frost"], 5, True)
    ball("Hand_L", (4.3, 1.55, 2.4), (.48, .55, .5), "skin", True, 8, 5)
    for x, y, z in ((5.85, 1.35, 3.15), (5.2, 1.75, 3.2)):
        crystal("Hand_L", (x, y, z - .2), (x + .15, y + .35, z + .75), .24, "ice", True, 4)

    # legs and clawed feet
    ball("Thigh_L", (1.9, .1, 2.9), (1.6, 1.6, 1.4), "shade", True, 10, 6)
    leg = ((1.98, .4, 2.2), (1.5, 1.5, 1.2))
    ball("Shin_L", *leg, "shade", True, 10, 6)
    for i in range(8):
        lock("Shin_L", leg, i * 45, 0, 1.35, .6, pair=True, flare=.25)
    ball("Foot_L", (2.05, .95, .78), (1.62, 2.15, .8), "skin", True, 12, 7)
    for i in (-1, 0, 1):
        ball("Foot_L", (2.05 + i * .85, 2.65 - .25 * abs(i), .62), (.5, .55, .5), "skin", True, 8, 5)
        tube("Foot_L", [(2.05 + i * .85, 3.0 - .25 * abs(i), .62), (2.05 + i * .9, 3.75 - .25 * abs(i), .2)], [.24, .02], ["frost"], 5, True)

    # bone-and-crystal necklace
    ring("Chest", (0, .4, 6.75), (0, .3, 1), 3.05, .17, "leather", 20, 4, squash=.92)
    for i in range(4):
        a = radians(74 - i * 17)
        p = Vector((cos(a) * 3.1, .55 + sin(a) * 2.9, 6.0 - .08 * i))
        tube("Charm", [p + Vector((0, 0, .3)), p + Vector((cos(a) * .1, sin(a) * .15, -.75))], [.24, .03], ["cream"], 6, True)
    c = Vector((0, 3.62, 5.75))
    f.loft("Charm", c - Vector((0, 0, .85)), [(0, 0, 0, "glow_ice"), (.62, .5, .36, "glow_ice"), (1.15, .42, .32, "glow_ice"), (1.45, .1, .1, "glow_ice")], n=6)
    ring("Charm", c + Vector((0, 0, .32)), (0, .1, 1), .48, .13, "gold", 10, 4)
    # tail tuft
    for i in range(5):
        a = radians(i * 72)
        f.leaf("Tail1", (0, -3.0, 3.2), (sin(a) * .8, -4.3, 3.35 + cos(a) * .7), .42, (sin(a), .2, cos(a)), ("fur", "shade", "deep"), .2)
