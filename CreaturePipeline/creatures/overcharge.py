"""Overcharge, guardian of the Neon Circuit. The midnight storm fox with circuit stripes and a lightning tail, fitted with a tesla
harness, conductor fins, glowing paws and a five-part zigzag tail."""
from math import sin, cos, pi, radians
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Overcharge"
FAMILY = "feline"
PALETTE = dict(navy="24327e", deep="131a4a", royal="3b4fb4", steel="6d7bb8", ice="dff6ff", violet="6a35c9", ink="0a0c22", rose="ff5fc4", brass="f0a92e", white="ffffff",
               glow_cyan="28f0ff", glow_volt="ffe03a", glow_pink="ff4fd0")
RIB = ((0, 1.3, 5.5), (2.05, 2.55, 2.1))
RUMP = ((0, -1.9, 5.45), (1.95, 2.45, 1.95))
SKULL = ((0, 4.7, 8.8), (2.65, 2.25, 2.2))
EYE = (1.18, 6.4, 9.1)
TAIL = [(0, -4.1, 5.9), (1.3, -5.7, 6.5), (-.6, -6.5, 8.3), (1.5, -6.6, 9.9), (-.35, -6.2, 11.6), (1.0, -5.4, 13.9)]
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, -2.1, 5.4), Chest=(0, .4, 5.5), Neck1=(0, 2.9, 6.6), Head=(0, 3.7, 8.0), Jaw=(0, 5.4, 7.85), Mane=(0, 3.4, 7.4), Halo=(0, -.2, 9.9),
              Cloak1=(0, 1.0, 7.4), Cloak2=(0, -2.0, 7.2), Charm=(0, 3.9, 6.2), Ear_L=(1.55, 4.3, 10.4), Lid_L=EYE,
              Shoulder_L=(1.55, 2.2, 5.2), Elbow_L=(1.6, 1.75, 3.1), Palm_L=(1.6, 2.2, 1.0), Thigh_L=(1.5, -2.5, 5.0), Shin_L=(1.6, -1.85, 3.2), Foot_L=(1.6, -2.75, 1.0))
for i, q in enumerate(TAIL[:-1]):
    PIVOTS["Tail%d" % (i + 1)] = q
MOTION = dict(gait="volt", design_speed_walk=6, design_speed_run=34, stride_walk=2.5, stride_run=5.0, scale=1.266, time_walk=24 / 30, time_run=13 / 30, lift=.95, toe=1.3, heel=.8, roar=26)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Halo", (0, -.2, 10.4), (0, 0, 1)), ("Mouth", "Jaw", (0, 7.7, 7.9), (0, 1, .1)), ("FootL", "Palm_L", (1.6, 2.6, .1), (0, 0, 1)),
    ("FootR", "Palm_R", (-1.6, 2.6, .1), (0, 0, 1)), ("Back", "Chest", (0, 0, 7.8), (0, 0, 1)), ("Gem", "Charm", (0, 4.8, 5.8), (0, 1, 0)),
    ("TailTip", "Tail5", TAIL[-1], (0, 0, 1)), ("Impact", "Root", (0, 5.2, .2), (0, 0, 1))]]
CLEARANCE = [("Foot_L", "Foot_R"), ("Palm_L", "Palm_R")]
STYLE = dict(
    ambient=[dict(name="CoilSparks", anchor="Crown", color="28f0ff", size=.5, speed=[3, 8], spread=90, accel=[0, -4, 0], life=[.2, .5], rates=[7, 34, 26]),
             dict(name="TailArc", anchor="TailTip", color="ffe03a", size=.65, speed=[2, 6], spread=90, accel=[0, 0, 0], life=[.2, .5], rates=[6, 26, 30])],
    dust=dict(color="8f9be0"), roar=dict(anchor="Mouth", color="fff07a", ring="28f0ff", size=1.5),
    impact=dict(anchor="Impact", color="8ff8ff", ring="ff4fd0", size=1.6), light=dict(anchor="Crown", color="45e6ff", range=17, levels=[1, 3.4, 2.6]))


def build(b):
    f = Shapes(b)
    ball, tube, ring, leaf = f.ball, f.tube, f.ring, f.leaf

    def circuit(bone, body, pts, slot="glow_cyan", pair=True, r=.075, node=True):
        f.vein(bone, body, pts, r, slot, pair, .05)
        if node:
            c, q = Vector(body[0]), Vector(body[1])
            d = Vector(pts[-1]) - c
            p = c + d / sum((d[i] / q[i]) ** 2 for i in range(3)) ** .5
            ball(bone, p, (.19, .19, .19), slot, pair, 6, 4)

    ball("Chest", *RIB, "navy", n=18, k=11, low=("deep", .3))
    ball("Hips", *RUMP, "navy", n=18, k=11, low=("deep", .3))
    ball("Neck1", (0, 3.2, 7.0), (1.5, 1.65, 1.7), "navy", n=14, k=8)
    for pts in ([(1.9, .2, 5.0), (2, .9, 5.0), (2, 1.3, 5.6), (2, 2.1, 5.6)], [(1.9, .4, 5.9), (1.9, 1.0, 5.9), (1.7, 1.5, 6.6)], [(1.9, .9, 5.0), (1.9, 1.3, 4.4), (1.9, 1.9, 4.4)]):
        circuit("Chest", RIB, pts)
    for pts in ([(1.9, -1.0, 5.1), (1.95, -1.7, 5.1), (1.95, -2.1, 5.7), (1.8, -3.0, 5.7)], [(1.9, -1.7, 5.1), (1.9, -2.1, 4.5), (1.7, -2.9, 4.5)], [(.4, -4.2, 5.2), (.9, -4.1, 5.2), (1.3, -3.9, 5.7)]):
        circuit("Hips", RUMP, pts, "glow_pink")
    # overlapping conductor plates along the ribs
    for i in range(3):
        for body, bone, az in ((RIB, "Chest", 6 + 26 * i), (RUMP, "Hips", -58 + 26 * i)):
            p, n = on_ball(body, az, 33, .06)
            s = Vector((0, 0, 1)).cross(n).normalized()
            f.plate(bone, p, s * .62, -(n.cross(s)) * .72 + n * .05, n * .24, ("royal", "steel", "deep"), "glow_cyan" if i == 1 else "steel")

    # harness: brass bands, battery cells and a floating tesla ring
    for bone, body, y in (("Chest", RIB, .55), ("Hips", RUMP, -1.55)):
        c, q = body
        k = (1 - ((y - c[1]) / q[1]) ** 2) ** .5
        ring(bone, (0, y, c[2]), (0, 1, 0), q[0] * k + .06, .2, "brass", 20, 4, squash=q[2] / q[0])
    ball("Cloak1", (0, -.3, 7.35), (1.05, 1.55, .55), "deep", n=14, k=6)
    for x in (.62,):
        tube("Cloak1", [(x, -1.5, 7.75), (x, -1.3, 7.75), (x, .85, 7.75), (x, 1.05, 7.75)], [.42, .5, .5, .42], ["brass", "royal", "brass"], 10, True)
        for y in (-.85, -.3, .25):
            ring("Cloak1", (x, y, 7.75), (0, 1, 0), .5, .09, "glow_cyan", 12, 4, True)
    tube("Cloak1", [(0, -.2, 7.6), (0, -.2, 8.35), (0, -.2, 9.05)], [.4, .32, .22], ["steel", "deep"], 8)
    f.coil("Cloak1", (0, -.2, 7.95), (0, -.2, 8.95), .46, .1, "brass", 4, 10, r2=.32)
    ball("Halo", (0, -.2, 9.75), (.62, .62, .62), "glow_volt", n=10, k=7)
    ring("Halo", (0, -.2, 9.75), (.25, 0, 1), 1.2, .11, "glow_cyan", 18, 4)
    for i in range(3):
        a = 2 * pi * i / 3
        d = Vector((cos(a), sin(a), -.25 * cos(a)))
        f.star("Halo", Vector((0, -.2, 9.75)) + d * 1.2, d, .3, "glow_pink", .12, 4, .4)
    for i, (y, z, h) in enumerate(((-2.0, 7.25, 1.5), (-2.95, 7.0, 1.3), (-3.65, 6.5, 1.0))):
        f.slab("Cloak2", [(0, y + .5, z - .3), (0, y - .1, z + h), (0, y - .5, z + h * .52), (0, y - .85, z + h * .62), (0, y - .55, z - .4)], .24, "royal", "glow_cyan", normal=(1, 0, 0))

    # legs: armoured upper limbs, tech cuffs, neon paws
    for stems, front in ((("Shoulder_L", "Elbow_L", "Palm_L"), True), (("Thigh_L", "Shin_L", "Foot_L"), False)):
        t, k, a = (Vector(PIVOTS[n]) for n in stems)
        ball(stems[0], t + Vector((.08, .05 if front else .15, -.55)), (.98, 1.12 if front else 1.42, 1.65), "navy", True, 12, 8)
        o = t + Vector((1.02, .1, -.3))
        f.star(stems[0], o, (1, 0, .08), .72, "glow_volt", .16, 4, .42, "brass", True)
        ball(stems[1], k, (.72, .78, .78), "deep", True, 10, 6)
        tube(stems[1], [k, k.lerp(a, .5), a + Vector((0, 0, .1))], [.7, .58, .6], ["deep", "navy"], 10, True)
        for h, slot in ((.38, "steel"), (.62, "glow_cyan")):
            ring(stems[1], k.lerp(a, h), a - k, .64, .12 if slot == "steel" else .1, slot, 10, 4, True)
        if not front:
            f.leaf(stems[1], k + Vector((.1, -.5, .1)), k + Vector((.25, -1.55, .75)), .3, (1, 0, 0), ("glow_pink", "glow_pink", "violet"), .14, True)
        ring(stems[2], a + Vector((0, 0, .05)), (0, 0, 1), .68, .16, "steel", 10, 4, True)
        ball(stems[2], a + Vector((0, .38, -.44)), (.9, 1.2, .58), "deep", True, 12, 6)
        for i in (-1, 0, 1):
            c = a + Vector((i * .5, 1.24 - .14 * abs(i), -.58))
            ball(stems[2], c, (.33, .42, .38), "royal", True, 7, 5)
            tube(stems[2], [c + Vector((0, .25, .05)), c + Vector((0, .72, -.28))], [.14, .02], ["glow_cyan"], 4, True)

    # storm ruff
    for row, (count, r1, w, y, tones) in enumerate([(13, 2.55, .56, 3.0, ("navy", "deep", "deep")), (12, 2.1, .5, 3.65, ("royal", "navy", "deep")), (9, 1.75, .42, 4.2, ("ice", "steel", "royal"))]):
        for i in range(count):
            a = 2 * pi * (i + .5 * (row % 2)) / count
            if row == 2:
                a = pi + (i - 4) * .38
            d = Vector((sin(a), 0, cos(a)))
            c = Vector((0, y, 7.15 - .25 * row))
            leaf("Mane", c + d * 1.0, c + d * r1 + Vector((0, -.75 + .3 * row, -.55)), w, (0, 1, .1), tones, .2, belly=.4, droop=-.16)
    ring("Neck1", (0, 3.75, 6.75), (0, .75, 1), 1.62, .2, "brass", 18, 4)
    f.jewel("Charm", (0, 4.85, 5.75), (0, 1, -.15), .72, "glow_volt", "brass", n=6)
    f.slab("Charm", [(.06, 5.2, 6.12), (-.26, 5.2, 5.72), (-.02, 5.2, 5.72), (-.1, 5.2, 5.34), (.26, 5.2, 5.82), (.03, 5.2, 5.82)], .1, "ink", normal=(0, 1, -.1))

    # head: wide fox mask, long muzzle
    ball("Head", *SKULL, "navy", n=18, k=11)
    ball("Head", (1.55, 5.35, 8.15), (1.25, 1.2, 1.05), "ice", True, 12, 7)
    for i in range(3):
        leaf("Head", (2.1, 5.2, 8.5 - .4 * i), (3.75 - .3 * i, 4.35, 8.5 - .75 * i), .42, (.3, 1, .1), ("ice", "steel", "royal"), .2, True)
    f.loft("Head", (0, 5.6, 8.35), [(0, 1.35, 1.05, "navy"), (.7, 1.1, .85, "royal"), (1.5, .72, .56, "ice", 0, -.05), (2.1, .44, .38, "ice", 0, -.08), (2.35, .2, .2, "ice", 0, -.08)], (0, 1, 0), (0, 0, 1), 14)
    ball("Head", (0, 7.95, 8.42), (.34, .28, .26), "ink", n=8, k=5)
    ball("Jaw", (0, 6.25, 7.62), (.82, 1.35, .38), "ice", n=12, k=6)
    ball("Jaw", (0, 6.42, 7.84), (.6, 1.1, .22), "ink", n=10, k=4)
    ball("Jaw", (0, 6.6, 7.92), (.34, .85, .14), "rose", n=8, k=4)
    for x, y in ((.42, 7.2), (.56, 6.65)):
        tube("Head", [(x, y, 7.98), (x, y + .05, 7.55)], [.12, .02], ["white"], 4, True)
    look = (.24, 1, .02)
    f.cap("Head", EYE, .9, look, 74, "deep", True, 14, 2)
    f.eye("Head", "Lid_L", Vector(EYE) + Vector((.02, .1, 0)), .92, look, "glow_volt", "navy", stern=.42, open_=54)
    tube("Head", [(.35, 6.95, 9.75), (1.05, 7.0, 10.05), (1.95, 6.5, 10.4), (2.6, 5.7, 10.55)], [.07, .17, .15, .03], ["glow_cyan"], 5, True)
    f.slab("Head", [(.1, 6.55, 10.95), (-.42, 6.62, 10.3), (-.04, 6.68, 10.3), (-.18, 6.75, 9.65), (.42, 6.66, 10.45), (.06, 6.6, 10.45)], .2, "glow_volt", normal=(0, 1, .35))
    circuit("Head", SKULL, [(2.2, 5.5, 7.4), (2.5, 5.2, 7.9), (2.6, 4.6, 7.9), (2.6, 4.2, 8.5)], "glow_pink", True, .06)
    circuit("Head", SKULL, [(.5, 3.2, 10.6), (.9, 3.0, 10.2), (.9, 2.8, 9.4), (1.5, 2.8, 8.9)], "glow_cyan", True, .06)

    # tall ears with lit cores and cut tips
    e0, e1 = Vector((1.62, 4.35, 10.2)), Vector((2.75, 3.85, 14.2))
    d = (e1 - e0).normalized()
    f.loft("Ear_L", e0, [(0, 1.0, .72, "navy"), (1.1, 1.08, .6, "navy"), (2.3, .78, .42, "navy"), (3.3, .4, .24, "deep"), (4.2, .02, .02, "deep")], d, (0, 1, 0), 12, True)
    leaf("Ear_L", e0 + Vector((.05, .5, .3)), e0.lerp(e1, .82) + Vector((0, .28, 0)), .52, (0, 1, .15), ("glow_cyan", "glow_cyan", "royal"), .14, True, .35)
    for t in (.36, .6):
        ring("Ear_L", e0.lerp(e1, t), d, .98 - .9 * (t - .1), .09, "brass", 12, 4, True, squash=.6, up=(0, 1, 0))

    # zigzag tail: each joint is a faceted bolt segment, edges lit
    for i in range(5):
        p, q = map(Vector, TAIL[i:i + 2])
        bone = "Tail%d" % (i + 1)
        d = (q - p).normalized()
        s = d.cross(Vector((0, 1, 0))).normalized()
        w = (.55, .95, 1.05, .95, .7)[i]
        slot, rim = (("royal", "glow_cyan"), ("glow_volt", "brass"))[i % 2]
        a, z = p - d * .28, q + d * (.3 if i < 4 else .1)
        if i < 4:
            pts = [a - s * w * .75, a + s * w * .75, z + s * w, z - s * w]
        else:
            pts = [a - s * w, a + s * w, p.lerp(q, .45) + s * w * .8, z, p.lerp(q, .4) - s * w * .7]
        f.slab(bone, pts, .62, slot, rim, normal=(0, 1, 0), bulge=.25)
        if i in (1, 3):
            ring(bone, p.lerp(q, .5), d, w * .92, .13, "steel", 10, 4, squash=.6, up=(0, 1, 0))
        ball(bone, p, (.5, .5, .5), "deep", n=8, k=5)
