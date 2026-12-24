"""Crownfang rebuilt for the Primal Jungle. The scarlet tyrant king keeps its mango horn crown, leaf cape, gold seams and ember tail,
now with carved scales, a full skull, a layered leaf mane, vine wraps, bracers and an amber heart."""
from math import sin, cos, pi, radians
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Crowntyrant"
FAMILY = "tyrant"
PALETTE = dict(body="cf3820", light="ef5e36", dark="942330", plum="4a1d42", night="2f132d", belly="f7dfae", sand="dcae72", horn="f58a1f", amber="b9591a", gold="ffbb2c", shine="ffe07c",
               leaf="4fbd3a", moss="2c8a38", lime="9be04a", mouth="54152a", tongue="ea5a72", ivory="fff1d2", ink="1f1020", white="ffffff", glow_amber="ffb02e", glow_ember="ff6a1c", glow_eye="ffe04a")
RUMP = ((0, -1.0, 6.35), (2.75, 3.1, 2.7))
RIB = ((0, 1.35, 7.75), (2.65, 2.65, 2.6))
SKULL = ((0, 4.3, 11.15), (2.55, 2.45, 2.15))
EYE = (1.5, 5.95, 11.95)
TAIL = [(0, -3.2, 6.1), (0, -5.0, 5.3), (0, -6.8, 4.9), (0, -8.5, 5.2), (0, -9.8, 6.2), (0, -10.4, 7.6)]
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, -.9, 6.2), Chest=(0, .6, 7.3), Neck1=(0, 2.5, 9.0), Head=(0, 3.5, 10.3), Jaw=(0, 4.6, 10.0), Mane=(0, 2.9, 9.7), Cape1=(0, 1.4, 10.0), Cape2=(0, -.6, 8.7), Charm=(0, 3.7, 8.4),
              Lid_L=EYE, Arm_L=(2.35, 2.2, 8.0), Forearm_L=(3.1, 2.9, 6.9), Hand_L=(3.0, 4.0, 6.5), Thigh_L=(1.95, -.8, 6.0), Shin_L=(2.15, .35, 3.7), Foot_L=(2.1, -.45, 1.45))
for i, q in enumerate(TAIL[:-1]):
    PIVOTS["Tail%d" % (i + 1)] = q
MOTION = dict(gait="tyrant", design_speed_walk=6, design_speed_run=22, stride_walk=3.2, stride_run=4.4, scale=.928, time_walk=27 / 30, time_run=16 / 30, lift=1.0, toe=2.2, heel=1.0, roar=36)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Head", (0, 4.2, 14.6), (0, 0, 1)), ("Mouth", "Jaw", (0, 8.6, 10.0), (0, 1, .1)), ("FootL", "Foot_L", (2.1, .3, .1), (0, 0, 1)),
    ("FootR", "Foot_R", (-2.1, .3, .1), (0, 0, 1)), ("Back", "Chest", (0, 0, 10.4), (0, 0, 1)), ("Gem", "Charm", (0, 4.5, 7.7), (0, 1, 0)),
    ("TailTip", "Tail5", (0, -10.5, 8.6), (0, 0, 1)), ("Impact", "Root", (0, 7.6, .2), (0, 0, 1))]]
CLEARANCE = [("Foot_L", "Foot_R")]
STYLE = dict(
    ambient=[dict(name="CrownEmbers", anchor="Crown", color="ffb534", size=.7, speed=[1.5, 4], spread=50, rates=[4, 14, 14]),
             dict(name="TailEmbers", anchor="TailTip", color="ff7a1f", size=.95, speed=[2, 5], spread=30, rates=[8, 14, 26]),
             dict(name="Leaves", anchor="Back", color="8fd94a", size=.55, speed=[1, 3], spread=80, accel=[0, -2.4, 0], glow=.1, life=[1, 1.9], rates=[1.5, 16, 12])],
    dust=dict(color="c9b98a"), roar=dict(anchor="Mouth", color="ffcf5a", ring="ffb534", size=1.6),
    impact=dict(anchor="Impact", color="ffb534", ring="ff8a3a", size=1.4), light=dict(anchor="Gem", color="ffb04a", range=14, levels=[.8, 3, 2.3]))


def build(b):
    f = Shapes(b)
    ball, tube, ring, leaf = f.ball, f.tube, f.ring, f.leaf

    # torso with plated belly
    ball("Hips", *RUMP, "body", n=18, k=11, low=("dark", .26))
    ball("Chest", *RIB, "body", n=18, k=11)
    ball("Neck1", (0, 2.9, 9.4), (1.75, 1.75, 1.9), "body", n=14, k=8)
    chest, gut = ((0, 2.0, 7.35), (1.95, 2.3, 2.35)), ((0, .25, 5.75), (2.0, 2.35, 2.1))
    ball("Chest", *chest, "belly", n=16, k=10)
    ball("Hips", *gut, "belly", n=16, k=9)
    f.seam("Chest", RIB, chest, .13, "gold", 26, cut=5.9)
    for bone, body, els in (("Chest", chest, (22, 2, -18, -36)), ("Hips", gut, (-4, -26))):
        for el in els:
            pts = [on_ball(body, az, el, .02)[0] for az in range(38, 143, 15)]
            tube(bone, pts, [.03] + [.1] * (len(pts) - 2) + [.03], ["sand"], 4)

    def scale(bone, body, az, el, w, h, slots=("light", "body", "dark"), edge="gold", pair=True, lift=.05):
        p, n = on_ball(body, az, el, lift)
        s = Vector((0, 0, 1)).cross(n).normalized()
        f.plate(bone, p, s * w, -(n.cross(s)) * h + n * .1, n * .3, slots, edge, pair)
    for row, (el, count) in enumerate(((34, 4), (10, 4))):
        for i in range(count):
            scale("Hips", RUMP, -112 + 26 * i + 10 * row, el, .78, .95)
    for row, el in enumerate((30, 6)):
        for i in range(3):
            scale("Chest", RIB, -28 + 30 * i + 8 * row, el, .74, .9)
    for pts in ([(2.7, -.2, 5.6), (2.75, -.9, 6.2), (2.75, -1.4, 5.6), (2.6, -2.2, 6.0)], [(2.75, -.9, 6.2), (2.7, -.8, 7.0)]):
        f.vein("Hips", RUMP, pts, .09, "glow_amber", True, .06)

    # legs: scaled thighs, plum greaves, gold knee guards, clawed feet
    t, k, a = (Vector(PIVOTS[n]) for n in ("Thigh_L", "Shin_L", "Foot_L"))
    thigh = ((2.1, -.45, 5.15), (1.45, 1.85, 2.05))
    ball("Thigh_L", *thigh, "body", True, 14, 9)
    for az, el in ((-20, 26), (18, 20), (-2, -6)):
        scale("Thigh_L", thigh, az, el, .66, .84)
    ball("Shin_L", k, (.98, 1.05, .98), "plum", True, 10, 6)
    f.plate("Shin_L", k + Vector((0, 1.0, .25)), (.82, 0, 0), (0, .02, -.95), (0, .4, 0), ("shine", "gold", "amber"), "shine")
    tube("Shin_L", [k, k.lerp(a, .5), a + Vector((0, 0, .1))], [.98, .8, .72], ["plum", "night"], 11, True)
    ring("Shin_L", k.lerp(a, .62), a - k, .86, .17, "gold", 12, 4, True)
    for u in (.2, .42):
        leaf("Shin_L", k.lerp(a, u) + Vector((.1, -.7, .15)), k.lerp(a, u) + Vector((.3, -1.75, .65)), .3, (0, 0, 1), ("shine", "horn", "amber"), .2, True)
    ball("Foot_L", a, (.86, .86, .8), "dark", True, 10, 6)
    ball("Foot_L", (2.1, .55, .72), (1.3, 1.75, .74), "body", True, 12, 6, low=("dark", .4))
    for i in (-1, 0, 1):
        c = Vector((2.1 + i * .78, 1.95 - .22 * abs(i), .52))
        ball("Foot_L", c, (.48, .72, .5), "light", True, 8, 5)
        tube("Foot_L", [c + Vector((0, .45, .1)), c + Vector((i * .06, 1.35, -.35))], [.28, .02], ["ivory"], 6, True)
    tube("Foot_L", [(2.1, -1.0, .75), (2.1, -1.75, .25)], [.26, .02], ["ivory"], 5, True)

    # arms with gold bracers and amber studs
    s, e, h = (Vector(PIVOTS[n]) for n in ("Arm_L", "Forearm_L", "Hand_L"))
    ball("Arm_L", s + Vector((.1, 0, 0)), (1.0, 1.0, 1.05), "body", True, 11, 7)
    tube("Arm_L", [s, s.lerp(e, .5), e], [.85, .74, .6], ["body", "light"], 10, True)
    f.plate("Arm_L", s + Vector((.98, .1, .35)), (0, -.85, 0), (.25, 0, -.95), (.4, 0, .15), ("light", "body", "dark"), "gold")
    tube("Arm_L", [s + Vector((.75, -.1, .75)), s + Vector((1.5, -.35, 1.9))], [.34, .02], ["horn", "horn"], 6, True)
    ball("Forearm_L", e, (.62, .62, .62), "dark", True, 9, 5)
    tube("Forearm_L", [e, e.lerp(h, .3), e.lerp(h, .8), h], [.58, .7, .66, .5], ["dark", "gold", "dark"], 9, True)
    f.jewel("Forearm_L", e.lerp(h, .55) + Vector((.68, 0, .05)), (1, 0, .1), .3, "glow_amber", "shine", True, 6)
    ball("Hand_L", h + Vector((0, .3, -.05)), (.6, .66, .5), "body", True, 9, 6)
    for i in (-1, 0, 1):
        c = h + Vector((i * .36, .75, -.1))
        tube("Hand_L", [c, c + Vector((i * .1, .5, -.05)), c + Vector((i * .14, 1.15, -.5))], [.26, .22, .02], ["body", "ivory"], 6, True)

    # skull: heavy brow, square muzzle, full teeth
    ball("Head", *SKULL, "body", n=18, k=11)
    f.loft("Head", (0, 5.2, 11.0), [(0, 2.1, 1.35, "body"), (1.0, 1.92, 1.12, "body"), (2.2, 1.72, .98, "light"), (3.2, 1.5, .86, "light", 0, -.04), (3.65, 1.05, .55, "light", 0, -.1)], (0, 1, -.06), (0, 0, 1), 14)
    ball("Head", (.72, 8.3, 11.42), (.46, .62, .34), "light", True, 9, 5)
    ball("Head", (.86, 8.74, 11.5), (.2, .2, .13), "ink", True, 6, 4)
    tube("Head", [(0, 5.9, 12.35), (0, 7.2, 12.15), (0, 8.3, 11.85)], [.42, .36, .16], ["horn", "gold"], 6)
    for i in range(3):
        leaf("Head", (0, 6.1 + .85 * i, 12.4 - .14 * i), (0, 5.75 + .85 * i, 13.15 - .2 * i), .26, (0, -1, .3), ("shine", "horn", "amber"), .16)
    for i in range(5):
        y = 5.9 + .62 * i
        w = 1.88 - .11 * i
        long = (.62, .8, .55, .95, .7)[i]
        tube("Head", [(w, y, 10.25), (w + .02, y + .05, 10.2 - long)], [.24, .02], ["ivory"], 5, True)
    tube("Head", [(.5, 8.75, 10.3), (.5, 8.8, 9.65)], [.2, .02], ["ivory"], 5, True)
    tube("Head", [(2.05, 5.3, 10.35), (1.95, 6.8, 10.3), (1.65, 8.2, 10.32), (.9, 8.95, 10.35), (0, 9.05, 10.38)], [.14, .16, .16, .14, .12], ["dark"], 5, True)
    f.loft("Jaw", (0, 4.7, 9.75), [(0, 1.75, .62, "dark"), (1.2, 1.7, .66, "dark"), (2.6, 1.45, .58, "body"), (3.5, 1.05, .42, "body"), (3.75, .6, .25, "body")], (0, 1, -.02), (0, 0, 1), 12)
    f.loft("Jaw", (0, 4.9, 10.12), [(0, 1.4, .3, "mouth"), (1.2, 1.42, .34, "mouth"), (2.5, 1.18, .3, "mouth"), (3.35, .75, .2, "mouth")], (0, 1, -.02), (0, 0, 1), 10)
    ball("Jaw", (0, 6.5, 10.3), (.72, 1.5, .26), "tongue", n=10, k=5)
    for i in range(4):
        y = 6.1 + .68 * i
        w = 1.5 - .14 * i
        tube("Jaw", [(w, y, 9.95), (w + .02, y + .05, 10.62 + .12 * (i % 2))], [.2, .02], ["ivory"], 5, True)
    for i in range(3):
        leaf("Jaw", (0, 7.6 - 1.0 * i, 9.25), (0, 7.1 - 1.0 * i, 8.35 + .15 * i), .32, (0, 1, .2), ("horn", "amber", "amber"), .18)
    # eyes and brows
    look = (.45, 1, .02)
    f.cap("Head", EYE, .9, look, 74, "plum", True, 14, 2)
    f.eye("Head", "Lid_L", Vector(EYE) + Vector((.04, .1, 0)), .88, look, "glow_eye", "body", stern=.42, open_=54, pupil=22)
    tube("Head", [(.62, 6.85, 12.45), (1.3, 6.85, 12.85), (2.15, 6.1, 13.2), (2.75, 5.0, 13.25)], [.16, .4, .38, .1], ["dark", "gold"], 6, True)
    # cheek frill plates
    for i, (az, el) in enumerate(((-8, 18), (-10, -10), (-34, 4))):
        p, n = on_ball(SKULL, az, el, .05)
        f.plate("Head", p, (0, -.8, .1), (.1, -.25, -.72), n * .36, ("light", "body", "dark"), "gold")
    for i in range(3):
        leaf("Head", (2.2, 3.4, 11.5 - .65 * i), (3.7 - .25 * i, 2.2, 12.2 - 1.05 * i), .36, (.4, 1, .2), ("shine", "horn", "amber"), .24, True)

    # crown: gold band, mango horns with lit tips
    ring("Head", (0, 4.0, 12.75), (0, -.18, 1), 1.95, .2, "gold", 20, 5, squash=.94)
    for i in range(7):
        a = radians(90 - 180 * i / 6)
        d = Vector((sin(a) * -1, cos(a) * .92, 0))
        o = Vector((0, 4.0, 12.78)) + d * 1.9 - Vector((0, 0, .32 * cos(a) * -.18))
        high = 2.5 - .24 * abs(i - 3) - (.35 if i % 2 else 0)
        tip = o + d * .55 + Vector((0, -.15, high))
        tube("Head", [o, o.lerp(tip, .62)], [.42, .27], ["horn"], 7)
        tube("Head", [o.lerp(tip, .58), tip], [.27, .02], ["glow_amber"], 7)
        ring("Head", o.lerp(tip, .1), tip - o, .44, .09, "shine", 9, 4)
        if i % 2 == 0:
            f.jewel("Head", o + d * .2 - Vector((0, 0, .02)), d, .24, "glow_ember", "shine", n=6)
    tube("Head", [(1.7, 2.9, 12.3), (2.5, 1.7, 12.9), (2.9, .5, 13.0), (2.9, -.5, 13.6)], [.6, .46, .3, .02], ["horn", "horn", "shine"], 8, True)
    ring("Head", (2.05, 2.35, 12.6), (.6, -.9, .4), .56, .1, "gold", 9, 4, True)

    # leaf mane: three collars of jungle leaves with blossoms
    c = Vector((0, 2.75, 9.75))
    for row, (count, r0, r1, w, tones) in enumerate([(13, 1.3, 3.75, .68, ("leaf", "moss", "moss")), (12, 1.35, 3.1, .62, ("lime", "leaf", "moss")), (10, 1.4, 2.5, .48, ("lime", "lime", "leaf"))]):
        for i in range(count):
            a = 2 * pi * (i + .5 * (row % 2)) / count
            d = Vector((sin(a), 0, cos(a)))
            if d.z < -.72 and row == 0:
                continue
            leaf("Mane", c + d * r0 + Vector((0, .35 * row, 0)), c + d * r1 * (1 if i % 2 else .88) + Vector((0, .35 * row - 1.35, -.1)), w, (0, 1, .2), tones, .13, belly=.45, droop=-.22)
    for x, z in ((1.7, 11.2), (2.1, 9.4)):
        for i in range(5):
            a = 2 * pi * i / 5
            ball("Mane", (x + .3 * cos(a), 3.35, z + .3 * sin(a)), (.23, .14, .23), "tongue", True, 6, 3)
        ball("Mane", (x, 3.5, z), (.17, .14, .17), "glow_eye", True, 6, 3)

    # leaf cape: overlapping fronds down the back
    for bone, rows in (("Cape1", ((1.0, 10.1), (-.1, 9.75))), ("Cape2", ((-1.2, 9.15), (-2.3, 8.45)))):
        for j, (y, z) in enumerate(rows):
            for i in range(5):
                x = (i - 2) * 1.12
                drop = .32 * (i - 2) ** 2
                o = Vector((x, y + .1 * abs(i - 2), z - drop * .75))
                leaf(bone, o, o + Vector((x * .5, -2.4, -.75 - drop * .5)), .78, (x * .3, .35, 1), (("lime", "leaf", "moss"), ("leaf", "moss", "moss"))[(i + j) % 2], .13, belly=.45, droop=-.25)
    f.jewel("Cape1", (0, 1.35, 10.45), (0, -.1, 1), .5, "glow_amber", "gold", n=6, up=(0, 1, 0))
    # dorsal spikes break through the leaves
    for bone, y, z, h in (("Chest", .55, 10.1, 1.7), ("Chest", -.55, 9.6, 1.8), ("Hips", -1.75, 8.8, 1.7), ("Hips", -2.85, 8.0, 1.5)):
        o, tip = Vector((0, y, z)), Vector((0, y - .7, z + h))
        tube(bone, [o, o.lerp(tip, .6)], [.46, .3], ["horn"], 6)
        tube(bone, [o.lerp(tip, .55), tip], [.3, .02], ["glow_amber"], 6)

    # amber heart
    tube("Charm", [(1.75, 3.3, 9.3), (1.05, 3.95, 8.55), (0, 4.25, 8.15)], [.12, .14, .14], ["moss"], 5, True)
    f.star("Charm", (0, 4.2, 7.75), (0, 1, .15), 1.05, "gold", .2, 6, .62, "shine")
    f.jewel("Charm", (0, 4.4, 7.77), (0, 1, .15), .56, "glow_amber", "shine", n=6)

    # tail: plated segments, vine wraps, ember torch
    rad = [1.85, 1.4, 1.08, .82, .6, .42]
    up = Vector((0, 0, 1))
    for i in range(5):
        bone = "Tail%d" % (i + 1)
        p, q = map(Vector, TAIL[i:i + 2])
        d = (q - p).normalized()
        n = (up - d * d.z).normalized()
        ball(bone, p, (rad[i],) * 3, "body", n=12, k=7)
        tube(bone, [p.lerp(q, -.1), p.lerp(q, .5), p.lerp(q, 1.06)], [rad[i] * .94, (rad[i] + rad[i + 1]) * .52, rad[i + 1] * .94], ["body", "light" if i % 2 else "body"], 12)
        tube(bone, [p.lerp(q, 0) - n * rad[i] * .42, p.lerp(q, 1) - n * rad[i + 1] * .42], [rad[i] * .72, rad[i + 1] * .72], ["sand" if i % 2 else "belly"], 10)
        o = p.lerp(q, .55) + n * (rad[i] + rad[i + 1]) * .46
        tip = o + n * (1.35 - .16 * i) - d * -.55
        tube(bone, [o, o.lerp(tip, .58)], [.4 - .04 * i, .25], ["horn"], 6)
        tube(bone, [o.lerp(tip, .52), tip], [.25, .02], ["glow_amber"], 6)
        for x in (-1, 1):
            f.plate(bone, p.lerp(q, .5) + Vector((x * (rad[i] + rad[i + 1]) * .47, 0, 0)) + n * .1, d * .75, -n * .62, (x * .26, 0, 0), ("light", "body", "dark"), "gold", False)
        if i in (0, 2):
            ring(bone, p.lerp(q, .85), d + n * .35, rad[i + 1] * 1.04, .13, "moss", 14, 4)
            leaf(bone, p.lerp(q, .85) + Vector((rad[i + 1], 0, .2)), p.lerp(q, .85) + Vector((rad[i + 1] + 1.0, -.5, .9)), .3, (0, 0, 1), ("lime", "leaf", "moss"), .1, True)
    e = Vector(TAIL[-1])
    ring("Tail5", e, (0, -.4, 1), .5, .16, "gold", 12, 5)
    for i in range(6):
        a = 2 * pi * i / 6
        o = Vector((cos(a), sin(a), 0))
        leaf("Tail5", e + o * .35, e + o * .85 + Vector((0, -.35, 1.45 + .35 * (i % 2))), .32, o, ("horn", "amber", "amber"), .16, belly=.35)
    f.loft("Tail5", e, [(0, .32, .32, "glow_ember"), (.55, .5, .5, "glow_ember"), (1.3, .32, .32, "glow_amber"), (2.2, .02, .02, "glow_amber")], (0, -.18, 1), (0, 1, 0), 8)
