"""Fire Dragon: a red western dragon with cobbled scales, a cream banded belly, bone horns and orange bat wings."""
import numpy as np
from generators.sculpt import V, mix, noise, ramp, rgb, spline, step
from sculpts._atlas import better_atlas
from sculpts._fire import Curve, enlarge, eye, field

SIZE, TRIS, VOXEL, SMOOTH, GLOSS = 640, 13000, .09, 4, .2
SHARP = {"rock"}
PIVOTS = {"Leg_F_L": (1.7, 1.2, 4.4), "Leg_F_R": (-1.7, 1.2, 4.4), "Leg_B_L": (1.5, -2.9, 3.9), "Leg_B_R": (-1.5, -2.9, 3.9),
          "Wing_L": (1.0, .1, 5.7), "Wing_R": (-1.0, .1, 5.7)}
SPINE = [(0, -3.2, 4.3), (0, -1.4, 4.35), (0, .6, 4.5), (0, 1.9, 5.3), (0, 2.5, 6.5), (0, 2.9, 7.7)]
TAIL = [(0, -3.0, 4.2), (0, -4.6, 3.5), (.2, -6.0, 2.5), (.8, -7.2, 1.9), (1.7, -8.0, 2.1), (2.3, -8.2, 2.7)]
line = Curve(TAIL[::-1][:-1] + SPINE)
HUB, BIG = np.array([0, 3.0, 8.0]), 1.2
EYE, EYE_R = (.92, 4.5, 8.7), .46


def wing(s):
    sec = "Wing_L"
    root, elbow, wrist = (.9, .2, 5.5), (2.5, -1.3, 6.9), (3.2, -.3, 9.4)
    s.tube([root, (1.7, -.6, 6.0), elbow, (2.85, -.95, 8.1), wrist], [.62, .5, .42, .36, .4], sec=sec, m=True, n=12)
    s.ball(wrist, (.5, .5, .5), sec=sec, m=True)
    # Four fingers fan from the wrist; the first carries the leading edge.
    fingers = [[wrist, (5.6, -.7, 9.9), (8.0, -1.6, 9.1), (9.3, -2.3, 6.9), (9.4, -2.6, 5.6)],
               [wrist, (5.2, -1.3, 9.3), (6.9, -2.3, 8.0), (7.6, -3.0, 5.9), (7.6, -3.3, 4.6)],
               [wrist, (4.5, -1.7, 8.6), (5.5, -2.7, 7.2), (5.8, -3.4, 5.4), (5.8, -3.6, 4.3)],
               [wrist, (3.7, -1.7, 8.1), (4.1, -2.6, 6.7), (4.2, -3.2, 5.2), (4.2, -3.4, 4.3)]]
    for i, f in enumerate(fingers):
        r = (.33, .26, .2, .13, .03) if i == 0 else (.24, .17, .14, .1, .02)
        s.tube(f, r, "bone", sec, True, 8, per=3, round_=False)
    curves = [Curve(f) for f in fingers] + [Curve([wrist, (2.85, -1.0, 8.1), (2.4, -1.5, 6.6), (1.5, -1.7, 5.4), (.9, -2.0, 4.9)])]
    ends = (.86, .84, .84, .86, 1.0)
    grid = []
    for i in range(4):
        for k in range(5 if i < 3 else 6):
            u = k / (5 if i < 3 else 5)
            row = []
            for j in range(9):
                t = j / 8
                a = V(curves[i].at(.02 + t * (ends[i] - .02)))
                b = V(curves[i + 1].at(.02 + t * (ends[i + 1] - .02)))
                q = a.lerp(b, u)
                arch = 4 * u * (1 - u)
                q = q.lerp(V(wrist), .24 * arch * t ** 1.5)
                q += V((.0, -.38 * arch * np.sin(np.pi * min(1, t * 1.05)), 0))
                row.append(q)
            grid.append(row)
    s.sheet(grid, .07, "membrane", sec, True)
    # Wrist claws and leading edge thorns.
    s.spike((3.2, -.2, 9.65), (2.6, .1, 10.75), .27, sec=sec, m=True, bend=(-.05, -.25, .1))
    s.spike((3.45, -.35, 9.75), (3.35, -.5, 10.6), .2, sec=sec, m=True, bend=(.1, -.1, .1))
    s.spike((3.15, .1, 9.3), (3.0, .8, 8.45), .25, sec=sec, m=True, bend=(0, .35, .1))
    for t, k in ((.3, .34), (.44, .32), (.58, .28), (.7, .24)):
        q, d = V(curves[0].at(t)), V(curves[0].at(t + .06)) - V(curves[0].at(t))
        s.spike(q, q + d.normalized() * k * 1.4 + V((0, .05, k * 1.1)), .15, "thorn", sec, True, n=6, rows=2)


def weight(c, skin):
    if skin == "eye":
        return 2.6
    if skin == "membrane":
        return .7
    if skin in ("claw", "tooth", "horn", "thorn", "bone", "mouth"):
        return .72
    return 1.35 if c[1] > 3.2 and c[2] > 6.5 else 1


def sculpt(s):
    better_atlas(weight)
    # Trunk, S neck and tail.
    s.tube(SPINE, [(1.2, 1.25), (1.35, 1.35), (1.6, 1.6), (1.42, 1.45), (1.12, 1.15), (1.15, 1.1)], n=20)
    s.ball((0, 1.5, 4.5), (1.45, 1.35, 1.5))
    s.tube(TAIL, [1.15, .85, .6, .42, .27, .1], n=14)
    s.spike((2.2, -8.15, 2.55), (2.75, -8.1, 3.75), .3, "thorn", bend=(.25, -.1, 0), flat=.5)
    start = len(s.pieces)
    # Skull, muzzle, nose bump, brows and cheeks.
    s.ball((0, 3.6, 8.45), (1.28, 1.3, 1.05))
    s.tube([(0, 3.8, 8.5), (0, 5.0, 8.4), (0, 6.1, 8.25), (0, 6.75, 8.2)], [(1.15, .85), (.95, .68), (.84, .56), (.72, .48)], n=18)
    s.ball((0, 6.6, 8.55), (.5, .5, .36))
    s.ball((.4, 6.85, 8.5), (.3, .34, .28), m=True)
    s.tube([(.4, 5.6, 8.95), (.85, 5.0, 9.12), (1.25, 4.3, 9.4), (1.5, 3.3, 9.55)], [(.22, .2), (.4, .27), (.44, .3), (.24, .2)], m=True)
    s.ball((1.05, 3.5, 7.95), (.5, .85, .62), m=True)
    # Roaring jaw.
    s.tube([(0, 3.3, 7.35), (0, 4.3, 6.9), (0, 5.3, 6.55), (0, 5.95, 6.55)], [(1.12, .5), (.95, .34), (.72, .27), (.48, .24)], "skin:jaw", n=18)
    s.tube([(0, 3.5, 7.95), (0, 4.6, 7.65), (0, 5.3, 7.4)], [(.95, .62), (.72, .6), (.4, .4)], "mouth", n=14)
    s.tube([(0, 4.0, 7.45), (0, 4.9, 7.2), (0, 5.6, 6.98), (0, 6.0, 7.15)], [(.5, .2), (.5, .18), (.38, .14), (.14, .07)], "tongue", n=12)
    for i, (x, f, z) in enumerate(((.24, 6.95, 7.92), (.52, 6.65, 7.92), (.64, 6.15, 7.95), (.72, 5.65, 7.98), (.8, 5.1, 8.0), (.9, 4.6, 8.0))):
        k = .62 if i == 1 else .3 if i else .24
        s.spike((x, f, z), (x * 1.02, f + .06, z - k), .16 if i == 1 else .12, "tooth", m=True, bend=(0, .05, 0), n=6, rows=3)
    for i, (x, f, z) in enumerate(((.2, 5.98, 6.7), (.45, 5.8, 6.7), (.6, 5.35, 6.75), (.72, 4.85, 6.9), (.82, 4.4, 7.05))):
        k = .55 if i == 1 else .3
        s.spike((x, f, z), (x * 1.05, f + .08, z + k), .15 if i == 1 else .11, "tooth", m=True, bend=(0, .05, 0), n=6, rows=3)
    s.ball(EYE, EYE_R, "eye", m=True, n=16, k=10)
    # Horn crown: long pair, second pair, cheek frills, chin.
    for a, b, r, bend in (((.6, 3.1, 9.2), (1.2, .5, 10.8), .4, (.1, -.2, -.35)), ((1.05, 2.9, 8.8), (2.35, .9, 9.6), .34, (.25, -.1, -.35)),
                          ((1.2, 3.0, 8.3), (2.35, 1.7, 8.35), .27, (.2, 0, -.15)), ((1.15, 3.2, 7.75), (2.0, 2.2, 7.25), .22, (.2, 0, -.05)),
                          ((.95, 4.2, 9.4), (1.3, 3.2, 10.1), .2, (0, 0, .12)), ((.95, 3.6, 7.0), (1.5, 2.8, 6.45), .18, (.1, 0, 0))):
        s.spike(a, b, r, "horn", m=True, bend=bend, n=9, rows=6)
    s.spike((0, 5.75, 6.4), (0, 5.95, 5.95), .15, "horn", n=6, rows=2)
    s.spike((.35, 5.35, 6.35), (.42, 5.3, 5.95), .13, "horn", m=True, n=6, rows=2)
    s.spike((0, 6.35, 8.8), (0, 6.35, 9.25), .15, "horn", n=6, rows=2)
    enlarge(s, start, HUB, BIG)
    # Spines down the neck, back and tail.
    back = Curve([(0, 2.6, 9.0), (0, 1.75, 8.1), (0, 1.3, 6.9), (0, .55, 6.2), (0, -1.2, 5.65), (0, -3.0, 5.4), (0, -4.5, 4.35), (.15, -5.8, 3.15), (.7, -7.0, 2.35), (1.5, -7.75, 2.35)])
    for i in range(17):
        t = .02 + i / 17 * .96
        q, d = V(back.at(t)), (V(back.at(min(1, t + .03))) - V(back.at(max(0, t - .03)))).normalized()
        k = (1.0 if 2 < i < 9 else .72) * (1 - .45 * max(0, t - .5) * 2)
        up = V((0, -d.z, d.y)) * (-1 if d.y > 0 else 1)
        up = V((0, d.z, -d.y))
        s.spike(q - up * .15, q + up * .95 * k + d * .5 * k, .24 * k, m=False, bend=-d * .12, n=7, flat=1, rows=3)
    # Front legs: big scaly shoulder, forearm, wide paw.
    s.ball((1.75, 1.2, 4.35), (.95, 1.15, 1.25), sec="Leg_F_L", m=True)
    s.tube([(1.95, 1.0, 3.9), (2.3, .7, 2.9), (2.35, 1.0, 1.9), (2.35, 1.35, .95)], [.8, .68, .6, .48], sec="Leg_F_L", m=True, n=14)
    s.ball((2.35, 1.6, .5), (.72, .8, .46), sec="Leg_F_L", m=True)
    for x, f in ((1.8, 2.15), (2.35, 2.4), (2.92, 2.12)):
        s.ball((x, f, .42), (.3, .48, .34), sec="Leg_F_L", m=True, rot=(0, 0, (2.35 - x) * 25))
        s.spike((x, f + .25, .45), (x + (x - 2.35) * .35, f + 1.1, .04), .24, sec="Leg_F_L", m=True, bend=(0, .15, .25), n=8)
    for z, k in ((3.05, 1), (2.4, .85), (1.8, .65)):
        s.spike((2.4, .35 + (3.05 - z) * .25, z - .1), (2.7, -.6 * k + .1, z + .55 * k), .22 * k, sec="Leg_F_L", m=True, bend=(0, -.12, -.1), n=7, rows=3)
    s.spike((2.35, 1.5, 4.95), (3.15, 1.1, 5.5), .24, sec="Leg_F_L", m=True, bend=(.1, .1, 0), n=7, rows=3)
    s.spike((1.9, .6, 5.35), (2.6, -.1, 5.9), .24, m=True, bend=(.1, .1, 0), n=7, rows=3)
    # Hind legs.
    s.ball((1.6, -2.85, 3.75), (.95, 1.4, 1.45), sec="Leg_B_L", m=True, rot=(-15, 0, 0))
    s.tube([(1.8, -2.4, 3.1), (2.0, -2.2, 2.4), (2.0, -3.1, 1.6), (2.0, -3.1, .8)], [.9, .72, .48, .44], sec="Leg_B_L", m=True, n=14)
    s.ball((2.0, -2.8, .42), (.62, .8, .4), sec="Leg_B_L", m=True)
    for x, f in ((1.55, -2.25), (2.0, -2.05), (2.48, -2.28)):
        s.ball((x, f, .36), (.26, .42, .29), sec="Leg_B_L", m=True, rot=(0, 0, (2 - x) * 25))
        s.spike((x, f + .2, .38), (x + (x - 2) * .35, f + .95, .04), .2, sec="Leg_B_L", m=True, bend=(0, .15, .2), n=8)
    s.spike((2.0, -3.4, 1.7), (2.15, -4.15, 2.15), .2, sec="Leg_B_L", m=True, bend=(0, -.1, -.1), n=7, rows=3)
    wing(s)


BONE = [(0, "8a4a26"), (.12, "c88a4e"), (.35, "efcf96"), (1, "fff6dc")]


def paint(p, n, t, skin, section, cloud):
    x, f, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    h = HUB + (p - HUB) / BIG
    hx, hf, hz = np.abs(h[:, 0]), h[:, 1], h[:, 2]
    if skin.startswith("skin"):
        big, tone, near = field(p, .46, "d1" + section + skin)
        small, tone2, _ = field(p, .27, "d2" + section + skin, .05)
        fine = np.zeros(len(p))
        if section == "Body":
            fine = step(6.8, 7.4, z) * step(2.0, 2.6, f)
        elif section.startswith("Leg"):
            fine = step(1.3, .9, z)
        else:
            fine = np.ones(len(p))
        e = big * (1 - fine) + small * fine * 1.3
        tn = tone * (1 - fine) + tone2 * fine * .75
        col = ramp([(0, "8f1420"), (.35, "c01f27"), (.65, "dc2f2a"), (1, "f2542c")], .5 + .3 * tn + .14 * noise(p, .6, 8))
        lucky = step(.62, .95, tn) * (1 - fine)
        col = mix(col, rgb("f98a35"), lucky * .55 * step(.05, .22, e))
        col = mix(col, rgb("f7793a"), step(.16, .08, e) * .35)
        col = mix(rgb("4d0a18"), col, step(.0, .06, e))
        relief = .1 * step(0, .16, e) + .015 * noise(p, 2.2, 5)
        if skin == "skin:jaw":
            u = step(.25, .6, -n[:, 2])
            band = np.abs((f * 2.1) % 1 - .5)
            col = mix(col, ramp([(0, "9c5a34"), (.2, "e2ae74"), (1, "f8dca6")], step(0, .3, .5 - band)), u)
            relief = relief * (1 - u)
        elif section == "Body":
            arc, off = line.near(p)
            # Belly shield: the lower or front side of the guide line.
            face_ = (off[:, 1] * .75 - off[:, 2] * .8)
            half = 1.0 * step(line.s[-1] * 1.02, line.s[-1] * .8, arc) * .35 + .62
            b = step(half + .08, half - .04, x) * step(.25, .45, face_) * step(7.5, 7.2, z)
            tail = step(-3.4, -4.2, f)
            b = np.where(f < -3.4, step(.1, .3, -off[:, 2] / (np.linalg.norm(off, axis=1) + .01) - .3), b)
            band = np.abs((arc * 1.75 - x * .25) % 1 - .5)
            shield = ramp([(0, "8a4a2a"), (.16, "d99a58"), (.6, "f3cd8c"), (1, "fbe2ae")], step(0, .34, .5 - band))
            rim = step(.35, .1, np.abs(x - half)) * (1 - b) * step(.0, .3, face_) * (f > -3)
            col = mix(col, rgb("f07a26"), rim * .7 * step(.03, .1, e))
            col = mix(col, shield, b)
            relief = relief * (1 - b) + b * .14 * step(0, .16, .5 - band)
            hole = step(.17, .1, np.sqrt((hx - .42) ** 2 + (hz - 8.58) ** 2 + (hf - 7.17) ** 2))
            col = mix(col, rgb("2a0610"), hole)
            col = mix(col, rgb("5a0d16"), step(.72, .5, np.sqrt((hx - .95) ** 2 + (hf - 4.52) ** 2 + (hz - 8.7) ** 2)) * .75)
        return col, relief, None
    if skin == "eye":
        return eye(h, EYE, EYE_R, (.62, .78, -.02), [(0, "ffef6a"), (20, "ffc81e"), (38, "f98a12"), (46, "6a1408"), (60, "240608")], slit=(6, 24), glint=(.55, .68, .5)), None, .7
    if skin == "membrane":
        front = step(-.2, .2, n[:, 1] - .3 * n[:, 2])
        d = np.sqrt((x - 3.2) ** 2 + (z - 9.4) ** 2) / 6
        glow_ = ramp([(0, "c92f14"), (.3, "f4581a"), (.65, "ff8418"), (.88, "ffa628"), (1, "ff7a1c")], t + .1 * noise(p, .8, 3))
        rear = ramp([(0, "8f1820"), (.5, "c2331f"), (.85, "e8671f"), (1, "c23d1c")], t + .1 * noise(p, .8, 3))
        ang = np.arctan2(9.6 - z, x - 2.4)
        vein = np.abs(np.sin(ang * 16 + 1.2 * noise(p, .7, 5)))
        col = mix(rear, glow_, front)
        col = mix(rgb("d0401a"), col, .5 + .5 * step(.0, .22, vein))
        return col, .03 * vein, .55 * front
    if skin == "bone":
        ring = step(.5, .95, np.abs(np.sin(t * 24)))
        col = ramp([(0, "c22a26"), (.5, "a81d22"), (.8, "7a1420"), (1, "4a0d16")], t + .06 * noise(p, 1.5, 3))
        return mix(col, rgb("f07a35"), step(.2, .8, n[:, 2]) * .3 + .12 * ring), .05 * ring, None
    if skin == "thorn":
        return ramp([(0, "a81d22"), (.45, "c8502c"), (1, "f6d08a")], t), None, None
    if skin == "horn":
        ring = np.abs(np.sin(t * 26 + noise(p, 2, 2) * .5))
        return mix(ramp(BONE, t + .1), rgb("a0683c"), step(.3, .0, ring) * .6 * (1 - t)), .035 * step(0, .4, ring) * (1 - t), None
    if skin == "claw":
        return ramp(BONE, t * 1.1), None, None
    flat = {"tooth": [(0, "e2b980"), (.4, "fff0cf"), (1, "fffaf0")], "mouth": [(0, "3a0810"), (1, "8a1a20")],
            "tongue": [(0, "a02a34"), (.6, "e0565a"), (1, "ff8a80")]}[skin]
    return ramp(flat, t), None, None
