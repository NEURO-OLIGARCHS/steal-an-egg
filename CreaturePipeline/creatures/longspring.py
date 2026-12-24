"""Longspring, guardian of the Monster Factory. The clockwork rabbit with one glass eye and one clock eye: riveted lacquer,
a spring neck, meshing gears, piston arms and a winding key that never stops."""
from math import sin, cos, pi, radians
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Longspring"
FAMILY = "chibi"
PALETTE = dict(gold="f0ad2e", brass="a3591f", bronze="6d3a22", ink="21183a", steel="8f93ad", teal="12868c", mint="4fd8c0", red="cf2f45", coral="ef5a4c", wine="7a1f35",
               cream="ffd58c", white="ffffff", blush="ee6a5e", glow_iris="35f0ea", glow_gauge="ffd24a", glow_core="ff7a3a")
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, 0, 2.5), Chest=(0, 0, 3.2), Neck1=(0, 0, 5.55), Neck2=(0, 0, 6.1), Head=(0, 0, 6.65), Jaw=(0, 2.7, 7.55), Crest=(0, .6, 11.6),
              Back=(0, -2.1, 4.6), Charm=(0, 2.0, 3.9), SpinA=(1.72, 3.85, 9.0), SpinB=(0, -2.7, 4.7), Tail1=(0, -2.0, 2.7),
              Ear1_L=(2.45, 0, 11.4), Ear2_L=(2.95, 0, 13.0), Lid_L=(1.72, 3.3, 9.0), Arm_L=(2.1, .1, 5.1), Forearm_L=(3.35, .4, 4.1), Hand_L=(3.85, .9, 2.95),
              Thigh_L=(1.35, .05, 2.6), Shin_L=(1.45, .5, 1.75), Foot_L=(1.5, .15, .85))
MOTION = dict(gait="tick", design_speed_walk=6, design_speed_run=26, stride_walk=2.3, stride_run=3.6, scale=1.25, time_walk=26 / 30, time_run=14 / 30,
              lift=.75, toe=1.8, heel=.9, roar=20, neck=.95)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Crest", (0, .5, 12.6), (0, 0, 1)), ("Mouth", "Jaw", (0, 4, 7.6), (0, 1, 0)), ("FootL", "Foot_L", (1.5, .6, .1), (0, 0, 1)),
    ("FootR", "Foot_R", (-1.5, .6, .1), (0, 0, 1)), ("Back", "Chest", (1.35, -2.4, 5.6), (0, -.3, 1)), ("Gem", "Charm", (0, 3.0, 3.9), (0, 1, 0)),
    ("TailTip", "Chest", (-1.35, -2.4, 5.6), (0, -.3, 1)), ("Impact", "Root", (0, 4.4, .2), (0, 0, 1))]]
CLEARANCE = [("Foot_L", "Foot_R")]
STYLE = dict(
    ambient=[dict(name="Steam", anchor="Back", color="dfe6ee", texture="smoke", glow=.1, size=1.1, speed=[2, 4], spread=14, life=[.7, 1.3], rates=[2.5, 16, 14]),
             dict(name="SteamR", anchor="TailTip", color="dfe6ee", texture="smoke", glow=.1, size=1.1, speed=[2, 4], spread=14, life=[.7, 1.3], rates=[2.5, 16, 14]),
             dict(name="Sparks", anchor="Crown", color="ffd24a", size=.45, speed=[2, 5], spread=70, accel=[0, -8, 0], life=[.4, .8], rates=[1.5, 18, 12])],
    dust=dict(color="b9a893"), roar=dict(anchor="Mouth", color="ffe07a", ring="35f0ea", size=1.4),
    impact=dict(anchor="Impact", color="ffc24a", ring="ff9a3d", size=1.5), light=dict(anchor="Gem", color="ff9a4a", range=13, levels=[.8, 2.6, 2]))
HEAD = ((0, 0, 9.0), (4.4, 3.5, 3.4))


def build(b):
    f = Shapes(b)
    ball, tube, ring = f.ball, f.tube, f.ring

    def rivets(bone, c, axis, r, count, size=.13, slot="gold", squash=1, pair=False, turn=0):
        s = Vector((1, 0, 0)) if abs(axis[0]) < .9 else Vector((0, 1, 0))
        a = Vector(axis).normalized()
        s = (s - a * s.dot(a)).normalized()
        u = a.cross(s)
        for i in range(count):
            t = 2 * pi * (i + turn) / count
            ball(bone, Vector(c) + (s * cos(t) + u * sin(t) * squash) * r, (size,) * 3, slot, pair, 5, 3)

    # bell chassis: riveted bands, scalloped collar, furnace window
    f.loft("Chest", (0, 0, 2.05), [(0, 1.7, 1.45, "ink"), (.12, 2.35, 2.05, "bronze"), (.35, 2.72, 2.36, "brass"), (.62, 2.78, 2.42, "gold"), (.86, 2.6, 2.26, "ink"),
                                   (1.05, 2.5, 2.18, "teal"), (1.7, 2.36, 2.06, "teal"), (2.5, 2.02, 1.78, "mint"), (2.72, 1.98, 1.74, "gold"), (3.0, 1.75, 1.52, "gold"), (3.35, 1.2, 1.05, "brass")], n=20)
    rivets("Chest", (0, 0, 2.55), (0, 0, 1), 2.82, 16, .14, "shine" if "shine" in PALETTE else "cream", .87)
    for i in range(12):
        a = 2 * pi * i / 12
        d = Vector((cos(a), sin(a) * .88, 0))
        f.leaf("Chest", Vector((0, 0, 5.5)) + d * 1.1, Vector((0, 0, 4.75)) + d * 2.32, .52, d + Vector((0, 0, .9)), ("red" if i % 2 else "gold", "wine" if i % 2 else "brass", "bronze"), .14, droop=-.12)
    ring("Chest", (0, 0, 5.45), (0, 0, 1), 1.32, .2, "gold", 16, 5, squash=.9)
    ball("Hips", (0, 0, 2.3), (2.1, 1.85, .85), "ink", n=14, k=6)
    # gauge heart with a glowing core and a star bezel
    ring("Charm", (0, 2.34, 3.9), (0, 1, .06), 1.02, .2, "gold", 18, 5)
    tube("Charm", [(0, 2.1, 3.9), (0, 2.36, 3.92)], [.98, .94], ["ink"], 16)
    f.star("Charm", (0, 2.46, 3.93), (0, 1, .06), .82, "glow_core", .16, 5, .5)
    rivets("Charm", (0, 2.5, 3.92), (0, 1, .06), 1.02, 10, .1, "cream")
    for x, z, r, slot in ((1.72, 3.35, .52, "brass"), (1.45, 4.35, .4, "gold")):
        y = 2.0 * (1 - (x / 2.7) ** 2) ** .5 + .22
        f.gear("Chest", (x, y, z), (x * .55, 1, 0), r, .2, slot, 8, "bronze", True)
        ball("Chest", (x + .05, y + .12, z), (.16, .16, .16), "cream", True, 6, 4)

    # twin steam stacks and the winding key
    for z0 in (0,):
        tube("Chest", [(1.2, -1.7, 4.1), (1.35, -2.2, 4.6), (1.35, -2.35, 5.4)], [.3, .32, .34], ["brass", "steel"], 9, True)
        ring("Chest", (1.35, -2.36, 5.35), (0, -.1, 1), .36, .11, "gold", 10, 4, True)
    tube("Chest", [(0, -1.8, 4.7), (0, -2.5, 4.7)], [.62, .55], ["bronze"], 12)
    ring("Chest", (0, -2.15, 4.7), (0, -1, 0), .74, .15, "gold", 14, 4)
    tube("SpinB", [(0, -2.4, 4.7), (0, -3.5, 4.7)], [.24, .24], ["gold"], 8)
    ball("SpinB", (0, -3.45, 4.7), (.36, .3, .36), "brass", n=8, k=5)
    ring("SpinB", (1.0, -3.5, 4.7), (0, 1, 0), .74, .22, "gold", 14, 5)
    ring("SpinB", (-1.0, -3.5, 4.7), (0, 1, 0), .74, .22, "gold", 14, 5)

    # spring neck
    f.coil("Neck1", (0, 0, 5.25), (0, 0, 6.05), 1.02, .15, "steel", 2, 12)
    f.coil("Neck2", (0, 0, 5.98), (0, 0, 6.75), 1.02, .15, "steel", 2, 12)
    tube("Neck1", [(0, 0, 5.2), (0, 0, 6.1)], [.55, .55], ["bronze"], 8)
    tube("Neck2", [(0, 0, 5.95), (0, 0, 6.8)], [.5, .5], ["ink"], 8)

    # legs: springs in the knees, big capped boots
    ball("Thigh_L", (1.35, .1, 2.35), (.92, .9, .85), "brass", True, 10, 6)
    f.coil("Shin_L", (1.42, .4, 2.1), (1.5, .2, 1.15), .62, .14, "steel", 3, 10, True)
    tube("Shin_L", [(1.4, .4, 2.1), (1.5, .2, 1.1)], [.36, .36], ["ink"], 7, True)
    f.loft("Foot_L", (1.55, .55, 0), [(0, 1.3, 1.82, "ink"), (.3, 1.42, 1.95, "ink"), (.42, 1.34, 1.86, "gold"), (.85, 1.24, 1.68, "red"), (1.2, .98, 1.12, "red", 0, -.3), (1.42, .82, .82, "wine", 0, -.42)], n=16, pair=True)
    ring("Foot_L", (1.55, .15, 1.38), (0, 0, 1), .84, .17, "gold", 12, 4, True)
    ball("Foot_L", (1.55, 1.72, .72), (.95, .82, .55), "gold", True, 10, 6)
    rivets("Foot_L", (1.55, .55, .42), (0, 0, 1), 1.42, 8, .1, "cream", 1.36, True, .5)

    # arms: gold shoulder caps, spring sleeves, big teal gloves
    ball("Arm_L", (2.2, .1, 5.05), (.82, .8, .8), "gold", True, 10, 6)
    f.coil("Arm_L", (2.4, .15, 4.95), (3.35, .4, 4.1), .52, .13, "steel", 4, 9, True)
    tube("Arm_L", [(2.2, .1, 5.05), (3.35, .4, 4.1)], [.3, .3], ["ink"], 7, True)
    ball("Forearm_L", (3.35, .4, 4.1), (.55, .55, .55), "brass", True, 9, 5)
    f.loft("Forearm_L", (3.38, .42, 4.05), [(0, .4, .4, "bronze"), (.25, .55, .55, "gold"), (.75, .72, .72, "red"), (1.05, .92, .92, "gold"), (1.18, .92, .92, "cream")], axis=(.38, .4, -.95), n=12, pair=True)
    ball("Hand_L", (3.98, 1.02, 2.5), (1.08, 1.05, .98), "teal", True, 12, 8)
    for x, y, z, r in ((4.55, 1.55, 1.9, .5), (3.95, 1.78, 1.8, .52), (3.35, 1.5, 1.95, .48), (3.12, 1.25, 2.72, .46)):
        ball("Hand_L", (x, y, z), (r, r, r * 1.12), "teal", True, 8, 5)
    f.star("Hand_L", (4.2, 1.62, 3.1), (.35, .8, .5), .42, "gold", .12, pair=True)

    # lacquered head: riveted bands, cream enamel face
    f.loft("Head", (0, 0, 5.95), [(0, 1.9, 1.65, "ink"), (.22, 2.7, 2.25, "bronze"), (.55, 3.65, 2.8, "brass"), (.92, 4.05, 3.08, "gold"), (1.2, 4.18, 3.2, "wine"), (1.9, 4.42, 3.42, "red"),
                                  (3.2, 4.52, 3.5, "red"), (4.4, 4.2, 3.25, "coral"), (5.25, 3.45, 2.7, "coral"), (5.8, 2.3, 1.95, "red"), (6.05, 1.1, .95, "gold"), (6.12, 0, 0, "gold")], n=24)
    rivets("Head", (0, 0, 6.72), (0, 0, 1), 4.05, 18, .16, "cream", .765)
    face = ((0, 2.05, 8.75), (3.95, 1.72, 2.55))
    ball("Head", (0, 1.95, 8.75), (4.1, 1.7, 2.72), "ink", n=22, k=10)
    ball("Head", *face, "cream", n=22, k=10)
    tube("Head", [(0, 1.6, 12.0), (0, 2.75, 11.2)], [.12, .12], ["gold"], 5)
    for i in range(5):
        tube("Head", [(-1.3 + i * .65, 2.78 - .1 * abs(i - 2), 11.2), (-1.3 + i * .65, 2.52 - .1 * abs(i - 2), 11.75)], [.11, .08], ["gold"], 5)
    ball("Head", (2.95, 3.0, 7.75), (.62, .3, .36), "blush", True, 8, 5)
    # side drums with gears
    for x in (1,):
        tube("Head", [(4.1, 0, 8.9), (4.72, 0, 8.9)], [1.55, 1.45], ["ink"], 16, True)
        f.gear("Head", (4.85, 0, 8.9), (1, 0, 0), 1.72, .3, "gold", 12, "brass", True)
        f.gear("Head", (5.08, .15, 9.0), (1, 0, 0), .95, .26, "brass", 8, "bronze", True)
        ball("Head", (5.2, .15, 9.0), (.3, .34, .34), "glow_gauge", True, 8, 5)
    # glass eye (left of the face) and clock eye (right)
    look = Vector((-.2, 1, .02))
    e = Vector((-1.72, 3.32, 9.0))
    f.cap("Head", e - Vector((0, .42, 0)), 1.36, look, 76, "gold", False, 14, 2)
    f.eye("Head", "Lid_R", e, 1.14, look, "glow_iris", "red", stern=-.34, open_=50, pair=False)
    c = Vector((1.72, 3.5, 9.0))
    n = Vector((.2, 1, .02)).normalized()
    tube("Head", [c - n * .5, c + n * .12], [1.36, 1.28], ["bronze"], 18)
    ring("Head", c + n * .12, n, 1.22, .17, "gold", 20, 5)
    tube("Head", [c + n * .05, c + n * .16], [1.12, 1.1], ["ink"], 18)
    rivets("Head", c + n * .2, n, .88, 12, .085, "glow_gauge")
    f.cap("Lid_L", c - n * .55, 1.55, (-.3, .36, .95), 44, "red", False, 12, 3, .06)
    s = Vector((0, 0, 1)).cross(n).normalized()
    u = n.cross(s)
    p = c + n * .3
    f.slab("SpinA", [p - s * .09 - u * .16, p + s * .09 - u * .16, p + s * .06 + u * .78, p - s * .06 + u * .78], .09, "mint", normal=n)
    f.slab("SpinA", [p + u * .1 - s * .14, p - u * .1 - s * .14, p - u * .07 + s * .55, p + u * .07 + s * .55], .09, "coral", normal=n)
    ball("SpinA", p + n * .08, (.16, .14, .16), "glow_core", n=6, k=4)
    # brow plates, nose, whisker wires, grin
    tube("Head", [(.62, 3.85, 9.95), (1.4, 3.95, 10.5), (2.4, 3.55, 10.78), (3.1, 2.9, 10.5)], [.12, .24, .22, .06], ["brass", "gold"], 6, True)
    ball("Head", (0, 3.92, 8.25), (.36, .26, .24), "red", n=8, k=5)
    tube("Head", [(0, 3.86, 7.98), (.42, 3.82, 7.68), (.9, 3.68, 7.72), (1.2, 3.52, 8.0)], [.09, .11, .1, .04], ["ink"], 5, True)
    for k in (0, 1):
        tube("Head", [(1.3, 3.62, 7.95 - .28 * k), (2.6, 3.75, 7.9 - .42 * k), (3.7, 3.3, 7.95 - .6 * k)], [.05, .05, .03], ["steel"], 4, True)
    ball("Jaw", (0, 2.9, 7.0), (1.15, .9, .42), "gold", n=12, k=5)
    ball("Jaw", (0, 3.1, 7.22), (.85, .75, .28), "wine", n=10, k=4)
    f.slab("Jaw", [(-.34, 3.72, 7.2), (.34, 3.72, 7.2), (.34, 3.72, 7.72), (-.34, 3.72, 7.72)], .16, "white", normal=(0, 1, 0))

    # articulated ears: collars, louvres, glowing tips; the right one is bent like the original
    for side in ("L", "R"):
        x = 1 if side == "L" else -1
        axis = Vector((.26 * x, 0, 1)).normalized()
        o = Vector((2.45 * x, 0, 11.1))
        h = 2.0
        f.loft("Ear1_" + side, o, [(0, .92, .8, "ink"), (.3, 1.12, .94, "brass"), (.55, 1.18, .9, "gold"), (.8, 1.08, .8, "teal"), (h, 1.02, .7, "teal")], axis, (0, 1, 0), 14)
        q = o + axis * h
        axis2 = axis if side == "R" else (axis + Vector((.55, .1, 0))).normalized()
        long = 2.5 if side == "R" else 1.7
        ball("Ear1_" + side, q, (.8, .62, .8), "ink", n=10, k=6)
        f.loft("Ear2_" + side, q, [(0, .95, .66, "brass"), (.22, 1.05, .7, "gold"), (.4, 1.0, .66, "mint"), (long * .7, .88, .58, "mint"), (long, .5, .38, "teal"), (long + .3, 0, 0, "gold")], axis2, (0, 1, 0), 14)
        for i in range(4):
            z = o + axis * (.95 + i * .27)
            tube("Ear1_" + side, [z + Vector((-.5, .78, 0)), z + Vector((.5, .78, 0))], [.09, .09], ["gold"], 4)
        z = q + axis2 * long * .45
        f.leaf("Ear2_" + side, z - axis2 * long * .32 + Vector((0, .5, 0)), z + axis2 * long * .42 + Vector((0, .42, 0)), .42, (0, 1, 0), ("ink", "ink", "ink"), .14)
        ball("Ear2_" + side, q + axis2 * (long + .32), (.24, .24, .24), "glow_gauge", n=7, k=4)

    # crown gear with an antenna bulb
    f.gear("Crest", (0, .3, 12.05), (0, 0, 1), 1.05, .26, "gold", 10, "brass")
    f.coil("Crest", (0, .3, 12.15), (0, .3, 12.9), .3, .09, "steel", 3, 8)
    ball("Crest", (0, .3, 13.15), (.4, .4, .42), "glow_core", n=9, k=6)

    # bob tail: a ball gear
    ball("Tail1", (0, -2.55, 2.75), (.6, .6, .6), "gold", n=9, k=6)
    f.gear("Tail1", (0, -2.6, 2.75), (0, 1, .3), .82, .22, "brass", 8, "bronze")
