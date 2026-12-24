"""Marshmallow, guardian of Plush World. The original honey-and-jam teddy with a berry on its brow, rebuilt as a hand-sewn
toy: felt seams, cross stitches, a big belly button, satin bow, lace cuffs and a string of toasted marshmallows."""
from math import sin, cos, pi, radians
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Marshmallow"
FAMILY = "chibi"
PALETTE = dict(honey="f2a24c", toast="d9853a", jam="c93a5c", wine="962747", rose="ff7f94", cream="ffe9c0", thread="fff4dc", mint="58d6b4", teal="2fa88f",
               leaf="4db574", gold="ffbf3a", ink="321226", white="ffffff", glow_iris="ffd86b", glow_pink="ff9ed0")
HEAD = ((0, .1, 9.55), (5.15, 4.0, 4.25))
BODY = ((0, 0, 4.55), (3.55, 3.0, 3.3))
EYE = (1.95, 3.35, 9.8)
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, 0, 3.2), Chest=(0, 0, 4.6), Neck1=(0, 0, 6.4), Neck2=(0, 0, 6.6), Head=(0, 0, 6.9), Jaw=(0, 3.3, 8.45), Crest=(2.4, 1.6, 12.6),
              Back=(0, -2.3, 6.4), Charm=(0, 2.6, 6.5), SpinA=(0, 0, 9), SpinB=(0, 0, 5), Tail1=(0, -2.7, 3.6),
              Ear1_L=(3.3, 0, 11.9), Ear2_L=(4.2, 0, 13.0), Lid_L=EYE, Arm_L=(2.75, .5, 6.1), Forearm_L=(3.95, .95, 5.0), Hand_L=(4.55, 1.5, 3.95),
              Thigh_L=(1.75, .1, 3.0), Shin_L=(1.8, .75, 2.0), Foot_L=(1.85, .25, .95))
MOTION = dict(gait="hop", design_speed_walk=6, design_speed_run=24, stride_walk=2.4, stride_run=3.6, scale=1.058, time_walk=26 / 30, time_run=15 / 30,
              lift=1.05, toe=1.9, heel=.9, roar=22)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Crest", (2.6, 1.8, 14.3), (0, 0, 1)), ("Mouth", "Jaw", (0, 4.4, 8.3), (0, 1, 0)), ("FootL", "Foot_L", (1.9, .6, .1), (0, 0, 1)),
    ("FootR", "Foot_R", (-1.9, .6, .1), (0, 0, 1)), ("Back", "Chest", (0, -2.4, 7), (0, 0, 1)), ("Gem", "Charm", (0, 3.8, 5.9), (0, 1, 0)),
    ("TailTip", "Tail1", (0, -3.8, 3.8), (0, -1, 0)), ("Impact", "Root", (0, 4.6, .2), (0, 0, 1))]]
CLEARANCE = [("Foot_L", "Foot_R")]
STYLE = dict(
    ambient=[dict(name="SugarPuffs", anchor="Crown", color="ffc2dd", size=.6, speed=[.8, 2.2], spread=70, rates=[2.5, 14, 12]),
             dict(name="Fluff", anchor="Back", color="fff3dc", texture="smoke", glow=.2, size=.7, speed=[.6, 1.8], spread=80, accel=[0, -.8, 0], life=[1.1, 2], rates=[1.5, 6, 9])],
    dust=dict(color="ffd9ea"), roar=dict(anchor="Mouth", color="ffb3d6", ring="ff7fb2", size=1.5),
    impact=dict(anchor="Impact", color="fff0c9", ring="ff8fae", size=1.5), light=dict(anchor="Gem", color="ff9ec8", range=12, levels=[.5, 2, 1.5]))


def build(b):
    f = Shapes(b)
    ball, tube, ring = f.ball, f.tube, f.ring

    def stitch(bone, body, pts, slot="thread", pair=False, size=.3, lift=.05):
        """Short dashes laid along (azimuth, elevation) points."""
        path = [on_ball(body, a, e, lift) for a, e in pts]
        for (p, n), (q, _) in zip(path[:-1], path[1:]):
            d = (q - p).normalized() * size
            tube(bone, [p.lerp(q, .5) - d, p.lerp(q, .5) + d], [.085, .085], [slot], 4, pair)

    def cross(bone, body, a, e, slot="thread", pair=False, r=.34):
        p, n = on_ball(body, a, e, .06)
        s = Vector((0, 0, 1)).cross(n).normalized()
        u = n.cross(s)
        for k in (-1, 1):
            tube(bone, [p - (s + u * k) * r, p + (s + u * k) * r], [.09, .09], [slot], 4, pair)

    def button(bone, p, n, r, slot, pair=False):
        n = Vector(n).normalized()
        p = Vector(p)
        tube(bone, [p - n * .1, p + n * .16, p + n * .24], [r, r, r * .86], [slot], 14, pair)
        ring(bone, p + n * .22, n, r * .8, r * .13, slot, 14, 4, pair)
        s = Vector((0, 0, 1)).cross(n).normalized()
        u = n.cross(s)
        for i in (-1, 1):
            tube(bone, [p + n * .27 + (s * i + u) * r * .28, p + n * .27 + (s * i - u) * r * .28], [r * .1, r * .1], ["thread"], 4, pair)

    # body and belly
    ball("Chest", *BODY, "jam", n=18, k=12, low=("wine", .3))
    belly = ((0, 1.35, 4.5), (2.6, 1.95, 2.55))
    ball("Chest", *belly, "cream", n=18, k=10)
    f.seam("Chest", BODY, belly, .15, "rose")
    ball("Hips", (0, 0, 2.75), (2.7, 2.35, 1.6), "wine", n=14, k=7)
    stitch("Chest", belly, [(a, e) for a, e in zip([90] * 9, range(-52, 60, 12))], "rose")
    stitch("Chest", BODY, [(a, 4 + 9 * sin(radians(a * 3))) for a in range(18, -200, -17)], "rose")
    button("Chest", (0, 3.22, 3.65), (0, 1, -.15), .62, "mint")
    button("Chest", (0, 3.28, 5.05), (0, 1, .12), .5, "gold")
    # sewn patches
    for body, az, el, slot, pair in ((BODY, -28, 14, "mint", False), (BODY, 214, 2, "gold", False), (BODY, -112, 2, "rose", False)):
        c, n = on_ball(body, az, el, .06)
        s = Vector((0, 0, 1)).cross(n).normalized()
        u = n.cross(s)
        f.slab("Chest", [c + (s * x + u * y) * .92 for x, y in ((-1, -.85), (.9, -1), (1, .85), (-.88, 1))], .16, slot, "thread", normal=n)
        for x, y in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            q = c + (s * x + u * y) * .92
            tube("Chest", [q - (s * x + u * y) * .22 + n * .1, q + (s * x + u * y) * .22 + n * .06], [.07, .07], ["ink"], 4)

    # legs: squat plush pads with sewn toes
    ball("Thigh_L", (1.75, .1, 2.75), (1.62, 1.6, 1.5), "honey", True, 12, 7)
    ball("Shin_L", (1.8, .55, 1.85), (1.42, 1.45, 1.2), "toast", True, 12, 6)
    foot = ((1.85, .85, 1.0), (1.62, 2.1, 1.0))
    ball("Foot_L", *foot, "honey", True, 14, 8)
    ball("Foot_L", (1.85, 2.42, 1.22), (.92, .62, .72), "rose", True, 10, 6)
    for i in (-1, 0, 1):
        ball("Foot_L", (1.85 + i * .78, 2.55 - .2 * abs(i), 1.86 - .3 * abs(i)), (.3, .3, .28), "rose", True, 7, 4)
    ring("Shin_L", (1.8, .5, 2.05), (0, .1, 1), 1.42, .24, "cream", 12, 4, True)
    for i in range(10):
        a = 2 * pi * i / 10
        ball("Shin_L", (1.8 + 1.62 * cos(a), .5 + 1.62 * sin(a), 1.95), (.34, .34, .24), "cream", True, 6, 4)
    stitch("Foot_L", foot, [(a, 12) for a in range(-150, 60, 24)], "thread", True, .24)

    # arms with lace cuffs and paw pads
    tube("Arm_L", [(2.5, .4, 6.35), (3.2, .6, 5.75), (4.0, .95, 4.95)], [1.05, 1.22, 1.1], ["jam", "jam"], 12, True)
    ball("Arm_L", (2.7, .45, 6.2), (1.2, 1.15, 1.15), "jam", True, 12, 7)
    ball("Forearm_L", (3.98, .95, 5.0), (1.12, 1.1, 1.08), "honey", True, 12, 7)
    tube("Forearm_L", [(3.95, .95, 5.0), (4.55, 1.5, 3.95)], [1.08, 1.02], ["honey"], 12, True)
    ring("Forearm_L", (3.85, .88, 5.2), (.5, .3, -.85), 1.12, .22, "cream", 12, 4, True)
    for i in range(9):
        a = 2 * pi * i / 9
        ax = Vector((.5, .3, -.85)).normalized()
        s = ax.cross(Vector((0, 1, 0))).normalized()
        ball("Forearm_L", Vector((3.92, .92, 5.08)) + (s * cos(a) + ax.cross(s) * sin(a)) * 1.3, (.31, .31, .31), "cream", True, 6, 4)
    ball("Hand_L", (4.72, 1.72, 3.6), (1.28, 1.3, 1.22), "honey", True, 12, 8)
    ball("Hand_L", (4.62, 2.72, 3.5), (.72, .4, .62), "rose", True, 9, 5)
    for i in (-1, 0, 1):
        ball("Hand_L", (4.72 + i * .6, 2.6 - .1 * abs(i), 4.28 - .2 * abs(i)), (.24, .24, .22), "rose", True, 6, 4)
    cross("Arm_L", ((2.7, .45, 6.2), (1.2, 1.15, 1.15)), 10, 18, "thread", True, .26)

    # cotton tail
    for d in ((0, 0, 0, 1.0), (.55, -.1, .25, .6), (-.5, -.15, .3, .6), (0, -.3, .65, .6), (.1, -.3, -.5, .58)):
        ball("Tail1", (d[0], -3.35 + d[1], 3.75 + d[2]), (d[3],) * 3, "cream", n=9, k=6)

    # head, muzzle, seams
    ball("Head", *HEAD, "honey", n=22, k=14, low=("toast", .22))
    stitch("Head", HEAD, [(90, e) for e in range(16, 84, 9)] + [(270, e) for e in range(80, -40, -11)], "thread")
    for side in (1,):
        stitch("Head", HEAD, [(a, 47 - 14 * cos(radians((a - 35) * 3))) for a in range(-52, 28, 11)], "thread", True, .26)
    ball("Head", (.98, 3.72, 8.75), (1.28, .92, 1.05), "cream", True, 12, 7)
    ball("Head", (0, 3.9, 8.6), (.9, .7, .8), "cream", n=10, k=6)
    ball("Head", (0, 4.62, 9.22), (.66, .42, .46), "ink", n=10, k=6)
    ball("Head", (-.18, 4.95, 9.4), (.17, .09, .1), "white", n=6, k=4)
    tube("Head", [(0, 4.68, 8.85), (0, 4.66, 8.42)], [.08, .08], ["ink"], 4)
    tube("Head", [(0, 4.66, 8.42), (.45, 4.62, 8.14), (.95, 4.46, 8.12), (1.36, 4.2, 8.42)], [.09, .11, .11, .04], ["ink"], 5, True)
    ball("Jaw", (0, 3.75, 7.72), (1.05, .85, .52), "cream", n=12, k=6)
    ball("Jaw", (0, 3.95, 7.98), (.78, .72, .36), "wine", n=10, k=5)
    ball("Jaw", (0, 4.12, 8.1), (.46, .5, .26), "rose", n=8, k=4)
    ball("Head", (3.42, 3.12, 8.62), (.72, .32, .44), "rose", True, 9, 5)
    look = (.22, 1, .02)
    f.cap("Head", EYE, 1.16, look, 70, "toast", True, 14, 2)
    f.eye("Head", "Lid_L", Vector(EYE) + Vector((.03, .1, 0)), 1.12, look, "glow_iris", "honey", stern=.34, open_=50)
    tube("Head", [(.95, 4.2, 10.95), (1.7, 4.12, 11.35), (2.6, 3.7, 11.6), (3.2, 3.1, 11.5)], [.09, .18, .16, .04], ["wine"], 6, True)

    # layered round ears
    ball("Ear1_L", (3.75, 0, 12.35), (1.5, 1.05, 1.35), "jam", True, 12, 7)
    ball("Ear2_L", (4.25, 0, 13.05), (2.05, 1.3, 2.0), "jam", True, 14, 9)
    ball("Ear2_L", (4.28, .62, 13.08), (1.62, .98, 1.58), "honey", True, 14, 7)
    ball("Ear2_L", (4.28, 1.22, 13.05), (1.05, .62, 1.02), "rose", True, 12, 6)
    ring("Ear2_L", (4.26, .35, 13.06), (0, 1, 0), 2.0, .13, "thread", 18, 4, True)
    cross("Ear2_L", ((4.28, 1.22, 13.05), (1.05, .62, 1.02)), 90, 8, "wine", True, .3)

    cross("Head", HEAD, 236, 24, "wine", True, .5)
    cross("Head", HEAD, 252, -8, "wine", True, .42)
    f.leaf("Back", (.2, -2.75, 6.35), (2.3, -3.2, 6.7), .7, (0, -1, .1), ("mint", "teal", "teal"), .34, True, .6)
    f.leaf("Back", (.15, -2.85, 6.2), (1.25, -3.6, 4.5), .42, (0, -1, .1), ("mint", "teal", "teal"), .16, True, .6)
    ball("Back", (0, -2.95, 6.3), (.5, .45, .48), "mint", n=9, k=6)
    # berry with seeds, leaves and a blossom
    c = Vector((2.45, 2.15, 13.25))
    f.loft("Crest", c - Vector((0, 0, 1.25)), [(0, 0, 0, "wine"), (.25, .62, .6, "wine"), (.85, 1.18, 1.12, "jam"), (1.5, 1.32, 1.25, "jam"), (2.0, .98, .92, "rose"), (2.2, 0, 0, "rose")], n=12)
    for i in range(12):
        a, z = 2 * pi * i / 6 + (i // 6) * .52, .75 + .62 * (i // 6)
        r = 1.13 if i < 6 else 1.3
        ball("Crest", c + Vector((cos(a) * r, sin(a) * r * .95, z - 1.25)), (.11, .11, .17), "gold", n=5, k=3)
    for i in range(6):
        a = 2 * pi * i / 6
        d = Vector((cos(a), sin(a), 0))
        f.leaf("Crest", c + Vector((0, 0, .9)) + d * .2, c + Vector((0, 0, .52)) + d * 1.5, .36, (0, 0, 1), ("leaf", "teal", "teal"), .12, droop=-.25)
    tube("Crest", [c + Vector((0, 0, .85)), c + Vector((.1, -.1, 1.4)), c + Vector((.4, -.15, 1.65))], [.16, .13, .1], ["teal"], 6)
    e = c + Vector((-1.5, .75, .35))
    for i in range(5):
        a = 2 * pi * i / 5
        ball("Crest", e + Vector((cos(a) * .42, .1, sin(a) * .42)), (.32, .2, .32), "white", n=7, k=4)
    ball("Crest", e + Vector((0, .26, 0)), (.24, .17, .24), "glow_iris", n=7, k=4)

    # satin bow, heart lock and a string of toasted marshmallows
    ring("Chest", (0, .15, 6.75), (0, .12, 1), 2.55, .34, "mint", 18, 5, squash=.86)
    for x in (1,):
        f.leaf("Charm", (.2, 2.75, 6.65), (2.35, 2.75, 7.15), .72, (0, 1, .15), ("mint", "teal", "teal"), .34, True, .6)
        f.leaf("Charm", (.15, 2.78, 6.5), (1.3, 3.15, 4.9), .42, (0, 1, .1), ("mint", "teal", "teal"), .16, True, .6)
    ball("Charm", (0, 2.95, 6.6), (.52, .46, .5), "mint", n=9, k=6)
    ball("Charm", (.24, 3.42, 5.95), (.36, .3, .36), "glow_pink", True, 8, 5)
    f.loft("Charm", (0, 3.42, 5.32), [(0, 0, 0, "glow_pink"), (.62, .52, .28, "glow_pink"), (.72, .3, .2, "glow_pink")], n=8)
    for i in range(7):
        a = radians(205 + i * 21.5)
        p = Vector((cos(a) * 2.95, sin(a) * 2.62, 6.15 - .55 * sin(pi * i / 6)))
        d = Vector((cos(a), sin(a), 0))
        tube("Back", [p - Vector((0, 0, .34)), p - Vector((0, 0, .2)), p + Vector((0, 0, .2)), p + Vector((0, 0, .34))], [.34, .42, .42, .34], ["toast" if i % 2 else "thread", "white", "toast" if i % 2 else "thread"], 9)
