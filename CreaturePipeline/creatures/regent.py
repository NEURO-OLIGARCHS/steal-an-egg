"""Regent, guardian of the Marble Sanctum. The marble lion with a sunburst mane and halo, now standing: gold-veined stone coat,
two rings of flame petals, laurel crown, fluted column legs with capitals and an ermine-trimmed sky mantle."""
from math import sin, cos, pi, radians
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Regent"
FAMILY = "feline"
PALETTE = dict(marble="ece7e0", vein="b9b0d0", stone="cfc8dc", dusk="8f86ad", gold="f3b02c", deep="d17f14", amber="a85a14", shine="ffe08a", cream="fff2d6", sky="2f8fd8", royal="1f5fb0", rose="ee7f9c",
               laurel="4f9f5c", ink="241a36", white="ffffff", glow_sky="5fd6ff", glow_sun="ffd45a")
RIB = ((0, 1.35, 5.75), (2.55, 2.75, 2.6))
RUMP = ((0, -2.0, 5.65), (2.4, 2.65, 2.35))
SKULL = ((0, 5.0, 9.15), (2.55, 2.35, 2.35))
EYE = (1.05, 6.78, 9.45)
TAIL = [(0, -4.3, 6.2), (0, -5.6, 6.5), (.1, -6.7, 7.4), (.3, -7.0, 8.7), (.55, -6.5, 9.9), (.7, -5.8, 10.6)]
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, -2.2, 5.7), Chest=(0, .4, 5.8), Neck1=(0, 3.1, 7.0), Head=(0, 4.0, 8.4), Jaw=(0, 5.6, 8.05), Mane=(0, 4.2, 9.0), Halo=(0, 4.4, 13.1),
              Cloak1=(0, 2.4, 8.2), Cloak2=(0, -1.2, 8.1), Charm=(0, 4.1, 6.4), Ear_L=(1.7, 4.8, 11.0), Lid_L=EYE,
              Shoulder_L=(1.85, 2.3, 5.5), Elbow_L=(1.9, 1.9, 3.2), Palm_L=(1.9, 2.35, 1.0), Thigh_L=(1.8, -2.6, 5.3), Shin_L=(1.85, -2.0, 3.2), Foot_L=(1.85, -2.75, 1.0))
for i, q in enumerate(TAIL[:-1]):
    PIVOTS["Tail%d" % (i + 1)] = q
MOTION = dict(gait="regal", design_speed_walk=6, design_speed_run=30, stride_walk=2.9, stride_run=4.8, scale=1.278, time_walk=29 / 30, time_run=15 / 30, lift=.8, toe=1.5, heel=.9, roar=38)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Halo", (0, 4.4, 13.3), (0, 0, 1)), ("Mouth", "Jaw", (0, 7.6, 8.1), (0, 1, .1)), ("FootL", "Palm_L", (1.9, 2.8, .1), (0, 0, 1)),
    ("FootR", "Palm_R", (-1.9, 2.8, .1), (0, 0, 1)), ("Back", "Chest", (0, 0, 8.6), (0, 0, 1)), ("Gem", "Charm", (0, 5.0, 5.9), (0, 1, 0)),
    ("TailTip", "Tail5", TAIL[-1], (0, 0, 1)), ("Impact", "Root", (0, 5.4, .2), (0, 0, 1))]]
CLEARANCE = [("Foot_L", "Foot_R"), ("Palm_L", "Palm_R")]
STYLE = dict(
    ambient=[dict(name="HaloDust", anchor="Crown", color="ffe08a", size=.6, speed=[.8, 2.4], spread=80, rates=[4, 16, 16]),
             dict(name="TailLight", anchor="TailTip", color="ffd45a", size=.55, speed=[.6, 1.8], spread=60, rates=[2, 8, 12])],
    dust=dict(color="efe6d2"), roar=dict(anchor="Mouth", color="ffe7a0", ring="ffc93c", size=1.7),
    impact=dict(anchor="Impact", color="fff0c4", ring="ffcf5a", size=1.6), light=dict(anchor="Crown", color="ffd98a", range=16, levels=[.8, 2.8, 2.2]))


def build(b):
    f = Shapes(b)
    ball, tube, ring, leaf = f.ball, f.tube, f.ring, f.leaf

    # stone body with inlaid veins
    ball("Chest", *RIB, "marble", n=18, k=11, low=("stone", .28))
    ball("Hips", *RUMP, "marble", n=18, k=11, low=("stone", .28))
    ball("Neck1", (0, 3.4, 7.3), (1.85, 1.9, 1.9), "marble", n=14, k=8)
    veins = [("Chest", RIB, [(2.4, .6, 5.2), (2.5, 1.4, 5.8), (2.5, 2.0, 5.3), (2.4, 2.8, 5.7)], "gold"), ("Chest", RIB, [(2.5, 1.4, 5.8), (2.4, 1.1, 6.6), (2.1, 1.6, 7.3)], "vein"),
             ("Hips", RUMP, [(2.4, -.9, 5.0), (2.4, -1.7, 5.5), (2.4, -2.3, 5.0), (2.3, -3.0, 5.4), (2.0, -3.7, 5.0)], "gold"), ("Hips", RUMP, [(2.4, -2.3, 5.0), (2.3, -2.5, 4.3)], "vein"),
             ("Hips", RUMP, [(.3, -4.5, 5.0), (.9, -4.4, 5.6), (1.2, -4.2, 5.2), (1.8, -3.8, 5.9)], "gold")]
    for bone, body, pts, slot in veins:
        f.vein(bone, body, pts, .075, slot, True)

    # legs as fluted columns with gold capitals and lion paws
    for stems, bone, front in ((("Shoulder_L", "Elbow_L", "Palm_L"), RIB, True), (("Thigh_L", "Shin_L", "Foot_L"), RUMP, False)):
        t, k, a = (Vector(PIVOTS[n]) for n in stems)
        ball(stems[0], t + Vector((.1, .05, -.55)), (1.18, 1.35 if front else 1.55, 1.75), "marble", True, 12, 8)
        f.plate(stems[0], t + Vector((1.05, .05, -.1)), (0, -.85, 0), (.06, 0, -1.0), (.34, 0, .06), ("shine", "gold", "deep"), "shine")
        f.jewel(stems[0], t + Vector((1.36, .05, -.15)), (1, 0, .05), .3, "glow_sky", "gold", True, 6)
        ball(stems[1], k, (.95, .98, .95), "marble", True, 10, 6)
        ring(stems[1], k + Vector((0, 0, -.42)), (0, (a.y - k.y) * -.3, 1), .98, .2, "gold", 12, 4, True)
        for x in (-1, 1):
            f.ring(stems[1], k + Vector((x * .72, .82, -.42)), (0, 1, 0), .24, .1, "shine", 8, 4, True)
        lo, hi = a + Vector((0, 0, .1)), k + Vector((0, 0, -.55))
        tube(stems[1], [hi, hi.lerp(lo, .5), lo], [.8, .74, .82], ["stone", "stone"], 12, True)
        for i in range(8):
            q = 2 * pi * i / 8
            d = Vector((cos(q), sin(q), 0))
            tube(stems[1], [hi + d * .82, lo + d * .82], [.13, .13], ["marble"], 4, True)
        ring(stems[2], a + Vector((0, 0, .02)), (0, 0, 1), .92, .19, "gold", 12, 4, True)
        ball(stems[2], a + Vector((0, .42, -.42)), (1.12, 1.4, .62), "cream", True, 12, 6)
        for i in (-1, 0, 1):
            c = a + Vector((i * .62, 1.48 - .18 * abs(i), -.55))
            ball(stems[2], c, (.4, .5, .42), "cream", True, 8, 5)
            tube(stems[2], [c + Vector((0, .3, .02)), c + Vector((0, .78, -.3))], [.15, .02], ["gold"], 4, True)

    # mantle: sky cloth with gold hem and ermine collar
    def cloth(bone, y0, y1, reachz, steps):
        rows = []
        for i in range(steps + 1):
            a = radians(-104 + 208 * i / steps)
            row = []
            for j in range(4):
                y = y0 + (y1 - y0) * j / 3
                w = 2.68 * (1 - ((y - .2) / 8.6) ** 2) ** .5
                drop = max(0, abs(a) - radians(66)) * reachz
                row.append((sin(a) * (w + .12 * drop), y, 5.85 + cos(a) * w - drop * .9))
            rows.append(row)
        n = steps
        f.sheet(bone, rows, .18, lambda i, j, front: "gold" if i in (-1, 0, n - 1) else ("sky" if front == (i >= 0) and i % 4 in (1, 2) else "royal"))
    cloth("Cloak1", 2.35, -.75, 1.2, 14)
    cloth("Cloak2", -.55, -4.35, 1.5, 14)
    for x in (.0, 1.2, 2.05):
        z = 5.85 + (2.55 ** 2 - x * x) ** .5
        f.star("Cloak2", (x, -2.4 - .5 * (x > 1.5), z + .06), (x * .5, 0, 1.2), .5, "shine", .1, 6, .4, pair=x > 0, up=(0, 1, 0))
    for i in range(9):
        a = radians(-92 + 23 * i)
        ball("Cloak1", (sin(a) * 2.75, 2.45, 5.95 + cos(a) * 2.55), (.55, .55, .55), "cream", n=8, k=5)
        if i % 2:
            leaf("Cloak1", (sin(a) * 3.0, 2.75, 6.1 + cos(a) * 2.9), (sin(a) * 2.95, 3.25, 5.55 + cos(a) * 2.8), .13, (sin(a), 1, cos(a)), ("ink",) * 3, .1)
    f.jewel("Charm", (0, 4.95, 5.95), (0, 1, -.1), .62, "glow_sky", "gold", n=8)
    for i in range(3):
        a = radians(62 - i * 20)
        f.jewel("Charm", (cos(a) * 2.2, 2.9 + sin(a) * 1.95, 6.2 + .32 * i), (cos(a), sin(a), 0), .34, "shine", "gold", True, 8)

    # sunburst mane: two rings of flame petals and an inner ruff
    c = Vector((0, 4.35, 9.05))
    for row, (count, r0, r1, w, y, tones) in enumerate([(16, 2.0, 4.35, .8, -.55, ("deep", "amber", "amber")), (16, 1.95, 3.75, .74, .15, ("gold", "deep", "amber")), (14, 1.9, 3.05, .56, .8, ("shine", "gold", "deep"))]):
        for i in range(count):
            a = 2 * pi * (i + .5 * (row % 2)) / count
            d = Vector((sin(a), 0, cos(a)))
            k = 1.1 if d.z < -.3 else 1
            leaf("Mane", c + d * r0 + Vector((0, y, 0)), c + d * r1 * k * (1 if i % 2 else .92) + Vector((0, y - .95, 0)), w, (0, 1, 0), tones, .24, belly=.4, droop=-.2)
    for row, (count, r0, r1, y0, y1) in enumerate([(13, 1.9, 3.5, 3.5, 2.75), (9, 1.05, 2.5, 3.0, 2.15), (6, .2, 1.5, 2.75, 1.85)]):
        for i in range(count):
            a = 2 * pi * (i + .5 * (row % 2)) / count
            d = Vector((sin(a), 0, cos(a)))
            leaf("Mane", Vector((0, y0, 9.05)) + d * r0, Vector((0, y1, 9.0)) + d * r1, .74, (0, -1, 0), (("deep", "amber", "amber"), ("gold", "deep", "amber"), ("shine", "gold", "deep"))[row], .22, belly=.45)
    ball("Mane", (0, 3.85, 9.0), (2.75, 1.5, 2.7), "deep", n=14, k=8)

    # head
    ball("Head", *SKULL, "marble", n=18, k=11)
    ball("Head", (.62, 6.95, 8.45), (.86, .85, .66), "cream", True, 10, 6)
    ball("Head", (0, 6.9, 8.95), (.62, 1.05, .6), "marble", n=10, k=6)
    ball("Head", (0, 7.78, 8.95), (.46, .3, .3), "rose", n=8, k=5)
    tube("Head", [(0, 7.82, 8.72), (0, 7.8, 8.4)], [.06, .06], ["ink"], 4)
    tube("Head", [(0, 7.8, 8.4), (.45, 7.66, 8.18), (.98, 7.36, 8.32)], [.07, .09, .03], ["ink"], 4, True)
    for z in (0, 1):
        ball("Head", (.85 + .3 * z, 7.65 - .2 * z, 8.62 - .16 * z), (.07, .06, .07), "dusk", True, 5, 3)
    ball("Jaw", (0, 6.4, 7.7), (1.05, 1.15, .5), "cream", n=12, k=6)
    ball("Jaw", (0, 6.62, 7.95), (.78, .92, .3), "ink", n=10, k=4)
    ball("Jaw", (0, 6.75, 8.05), (.42, .65, .2), "rose", n=8, k=4)
    tube("Head", [(.72, 7.4, 8.2), (.72, 7.45, 7.62)], [.15, .02], ["white"], 5, True)
    tube("Jaw", [(.52, 7.35, 7.85), (.52, 7.42, 8.25)], [.11, .02], ["white"], 5, True)
    for i in (-1, 0, 1):
        leaf("Jaw", (i * .4, 6.9, 7.35), (i * .55, 7.0 - .1 * abs(i), 6.2 + .3 * abs(i)), .32, (0, 1, 0), ("gold", "deep", "amber"), .2)
    ball("Head", (1.85, 6.45, 8.55), (.36, .22, .22), "rose", True, 8, 5)
    look = (.2, 1, .02)
    f.cap("Head", EYE, .86, look, 74, "stone", True, 14, 2)
    f.eye("Head", "Lid_L", Vector(EYE) + Vector((.02, .1, 0)), .88, look, "glow_sky", "marble", stern=.32, open_=52)
    tube("Head", [(.42, 7.62, 10.05), (1.0, 7.55, 10.35), (1.75, 7.05, 10.55), (2.2, 6.45, 10.4)], [.09, .2, .18, .05], ["gold", "shine"], 6, True)
    ball("Ear_L", (1.95, 4.95, 11.35), (.82, .5, .85), "marble", True, 10, 6)
    ball("Ear_L", (1.98, 5.28, 11.35), (.5, .32, .55), "gold", True, 8, 5)

    # laurel crown and star
    ring("Head", (0, 5.15, 10.85), (0, .32, 1), 1.72, .15, "gold", 18, 5)
    for i in range(5):
        a = radians(74 - i * 27)
        p = Vector((cos(a) * 1.8, 5.2 + sin(a) * 1.75, 10.9 - sin(a) * .5))
        d = Vector((sin(a), -cos(a), 0))
        leaf("Head", p, p + d * .75 + Vector((.25, .1, .62)), .24, (cos(a), sin(a), .2), ("laurel", "laurel", "laurel") if i % 2 else ("shine", "gold", "deep"), .1, True)
    f.star("Head", (0, 7.12, 10.85), (0, 1, .35), .72, "glow_sun", .18, 5, .45, "gold")
    f.star("Head", (0, 7.04, 10.85), (0, 1, .35), .98, "gold", .16, 5, .5)

    # halo: rayed ring that turns slowly
    h = Vector((0, 4.4, 13.1))
    ring("Halo", h, (0, 0, 1), 2.05, .2, "glow_sun", 24, 6)
    ring("Halo", h, (0, 0, 1), 1.55, .09, "gold", 20, 4)
    for i in range(12):
        a = 2 * pi * i / 12
        d = Vector((cos(a), sin(a), 0))
        leaf("Halo", h + d * 2.2, h + d * (3.05 if i % 2 else 2.72), .2, (0, 0, 1), ("shine", "gold", "deep"), .1)
        if i % 3 == 0:
            tube("Halo", [h + d * 1.5, h + d * 2.0], [.07, .07], ["gold"], 4)

    # tail with a gold flame tuft
    for i in range(5):
        p, q = map(Vector, TAIL[i:i + 2])
        r = .5 - .055 * i
        tube("Tail%d" % (i + 1), [p.lerp(q, -.1), p.lerp(q, .5), p.lerp(q, 1.08)], [r, r * .95, r * .88], ["marble", "stone"], 9)
        ball("Tail%d" % (i + 1), p, (r * 1.02,) * 3, "marble", n=8, k=5)
        if i in (1, 3):
            ring("Tail%d" % (i + 1), p.lerp(q, .5), q - p, r + .02, .11, "gold", 10, 4)
    e = Vector(TAIL[-1])
    for i in range(7):
        a = 2 * pi * i / 7
        o = Vector((cos(a) * .55, sin(a) * .4, .1))
        leaf("Tail5", e - Vector((0, 0, .2)) + o * .3, e + o * 1.7 + Vector((.1, .5, 1.35)), .4, o + Vector((0, 0, .1)), ("shine", "gold", "deep") if i % 2 else ("gold", "deep", "amber"), .2, belly=.35)
    ball("Tail5", e + Vector((0, .2, .5)), (.34, .34, .6), "glow_sun", n=7, k=5)
