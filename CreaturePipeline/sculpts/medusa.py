"""Medusa, the rarest creature: a serpent queen with living hair, scale armour, a long cape and a serpent staff."""
import math
import random

import numpy as np
from generators.sculpt import V, mix, noise, ramp, rgb, step
from sculpts._medusa import PATHS, along, favour, fuse, loft_face, scales, sheet, snake, solid

SIZE, TRIS, AO, GLOSS = 1024, 18000, 1.3, .2
SHARP = {"gem"}
PIVOTS = {"Wing_L": (.35, -.1, 8.7), "Wing_R": (-.35, -.1, 8.7)}
HEAD, HS = (0, .30, 8.5), .80
EMBLEM, ES = (0, 1.13, 4.98), .27
STAFF = (V((-3.0, 1.45, 8.35)), V((-2.62, 1.45, 1.75)))
STAFF_AT = lambda z: STAFF[0].lerp(STAFF[1], (STAFF[0].z - z) / (STAFF[0].z - STAFF[1].z))


def hips(z):
    """Side radius, depth radius and forward centre of the skirt line."""
    return (float(np.interp(z, [2.4, 3.4, 4.4, 5.0, 5.4, 5.8], [1.16, 1.14, 1.06, .92, .72, .60])),
            float(np.interp(z, [2.4, 3.4, 4.4, 5.0, 5.4, 5.8], [1.12, 1.08, .96, .80, .62, .50])),
            float(np.interp(z, [2.4, 3.4, 4.4, 5.4], [.46, .30, .14, .02])))


# ---------------------------------------------------------------- cape as a function of (angle, drop)
def cape_edge(v):
    return math.radians(float(np.interp(v, [0, .3, 1], [78, 98, 118])))


def cape_hem(u):
    return 1.72 + .5 * abs(math.sin(u * 7.2)) - .25 * abs(u)


def cape_point(u, v):
    """u in -1..1 across, v in 0..1 down."""
    a = u * cape_edge(v)
    top = 7.05 + .12 * math.cos(a)
    z = top + (cape_hem(u) - top) * v
    rx = float(np.interp(v, [0, .12, .4, .75, 1], [.93, 1.02, 1.28, 1.75, 2.12]))
    ry = float(np.interp(v, [0, .12, .4, .75, 1], [.42, .58, .92, 1.32, 1.62]))
    fold = 1 + (.03 + .10 * v) * math.cos(u * 26) + .04 * v * math.cos(u * 11 + 1)
    return (rx * fold * math.sin(a), .05 - ry * fold * math.cos(a) + .25 * v * abs(u), z)


# ---------------------------------------------------------------- parts
def viper(s, tag, c, d, L, sec, up=(0, 0, 1), gape=.62, big=False):
    """Open-mouthed snake head. c = end of the neck, d = heading."""
    c, d = V(c), V(d).normalized()
    side = d.cross(V(up)).normalized()
    u = side.cross(d).normalized()
    hi = (d + u * .22).normalized()
    lo = (d - u * gape).normalized()
    n = 10 if big else 7
    top = [c - d * .12 * L, c + hi * .14 * L + u * .05 * L, c + hi * .4 * L + u * .07 * L, c + hi * .72 * L + u * .05 * L, c + hi * .98 * L]
    snake(s, "viper:" + tag, top, [(.19 * L, .19 * L), (.31 * L, .21 * L), (.31 * L, .18 * L), (.21 * L, .125 * L), (.09 * L, .05 * L)], sec, n, 7 if big else 5, tuple(-u), False)
    jaw = [c - u * .05 * L, c + lo * .3 * L - u * .04 * L, c + lo * .62 * L - u * .02 * L, c + lo * .86 * L]
    snake(s, "viper:" + tag + "j", jaw, [(.16 * L, .11 * L), (.24 * L, .075 * L), (.16 * L, .055 * L), (.05 * L, .03 * L)], sec, n - 1, 5 if big else 3, tuple(-u), False)
    m = (hi + lo).normalized()
    s.tube([c + hi * .1 * L, c + hi * .4 * L - u * .07 * L, c + hi * .8 * L - u * .03 * L], [(.2 * L, .1 * L), (.24 * L, .075 * L), (.12 * L, .05 * L)], "maw", sec, False, 6, 1, tuple(u), 1, False)
    s.tube([c + lo * .1 * L, c + lo * .4 * L + u * .02 * L, c + lo * .74 * L + u * .01 * L], [(.16 * L, .1 * L), (.18 * L, .06 * L), (.07 * L, .03 * L)], "maw", sec, False, 6, 1, tuple(u), 1, False)
    for q in (-1, 1):
        a = c + hi * .8 * L + side * q * .13 * L
        s.spike(a, a - u * .33 * L - d * .05 * L, .045 * L, "fang", sec, n=4, bend=tuple(d * .05 * L), rows=2)
        if big:
            a = c + lo * .74 * L + side * q * .08 * L
            s.spike(a, a + u * .2 * L, .03 * L, "fang", sec, n=4, rows=2)
        e = c + hi * .42 * L + side * q * .25 * L + u * .17 * L
        s.ball(e, .075 * L, "glint", sec, n=6, k=4)
        s.spike(e - d * .16 * L + u * .06 * L, e + d * .14 * L + u * .07 * L - side * q * .02 * L, .07 * L, "gold", sec, n=4, rows=2)
    a, b = c + m * .3 * L, c + m * .95 * L - u * .14 * L
    s.tube([a, a.lerp(b, .55) + u * .06 * L, b], [(.05 * L, .02 * L)] * 2 + [(.035 * L, .015 * L)], "tongue", sec, False, 4, 1, tuple(u), 1, False)
    for q in (-1, 1):
        s.spike(b - m * .02 * L, b + m * .2 * L + side * q * .1 * L - u * .16 * L, .025 * L, "tongue", sec, n=3, rows=2)


def gem(s, c, w, h, d=.5, sec="Body", face=(0, 1, 0)):
    """Cut emerald in a bronze bezel. face = outward direction."""
    c, o = V(c), V(face).normalized()
    x = V((0, 0, 1)).cross(o).normalized() if abs(o.z) < .95 else V((1, 0, 0))
    z = o.cross(x).normalized()
    ring = lambda k, off, kk: [c + o * off + x * w * k * math.cos(a) * kk[i % 2] + z * h * k * math.sin(a) * kk[i % 2] for i, a in enumerate(math.pi * 2 * i / 8 for i in range(8))]
    even = (1, .80)
    verts = ring(1, 0, even) + ring(.55, d * w, even)
    faces = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8, 16)), tuple(range(7, -1, -1))]
    s.add(sec, verts, faces, [0] * 8 + [1] * 8, "gem", False)
    verts = ring(1.42, -.12 * w, even) + ring(1.32, .22 * w, even) + ring(.98, .2 * w, even)
    faces = [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for k in range(2) for i in range(8)]
    s.add(sec, verts, faces + [tuple(range(7, -1, -1)), tuple(range(16, 24))], [0] * 24, "gold", False)


def petal(s, a, z0, length, half, lift, skin="petal", cols=5, rows=5):
    """Armour leaf hanging from the hips at angle a (0 = front)."""
    grid = []
    for i in range(cols):
        q = i / (cols - 1) * 2 - 1
        row = []
        for j in range(rows):
            t = j / (rows - 1)
            w = half * float(np.interp(t, [0, .3, .6, .85, 1], [.8, 1, .95, .55, .04]))
            z = z0 - length * t * (1 - .1 * q * q * (1 - t))
            rx, ry, c = hips(z)
            o = lift + .13 * t + .07 * (1 - q * q)
            b = a + w * q
            row.append(((rx + o) * math.sin(b), c + (ry + o) * math.cos(b), z))
        grid.append(row)
    if a > math.pi or a < 0:
        grid = grid
    sheet(s, grid, .05, skin, "Body", lambda i, j: 0 if j == rows - 1 else min(i, cols - 1 - i) / ((cols - 1) / 2))


def sculpt(s):
    rng = random.Random(11)
    favour(lambda c, n: (3.6 if abs(c[0]) < .7 and c[1] > .45 and 7.6 < c[2] < 9.3 and n[1] > .1 else
                         2.2 if abs(c[0]) < .4 and c[1] > 1.0 and 4.6 < c[2] < 5.4 else 1.3 if c[2] > 5 else 1.0))
    # Serpent body: column under the skirt, one wide loop, front coil, folded tail.
    path = [(0, .02, 5.12), (.02, .12, 4.5), (-.06, .28, 3.5), (-.2, .46, 2.5), (-.05, .42, 1.6), (.8, -.1, 1.02), (2.0, -.62, .9), (2.95, -1.45, .88), (2.75, -2.65, .88),
            (1.25, -3.3, .88), (-.9, -3.2, .88), (-2.65, -2.3, .88), (-3.3, -.6, .88), (-2.75, 1.05, .88), (-1.3, 2.05, .88), (.6, 2.3, .87), (2.4, 1.95, .84),
            (3.75, 1.75, .76), (4.25, 2.6, .64), (3.5, 3.4, .53), (2.2, 3.62, .43), (1.0, 3.75, .33), (.25, 3.9, .26)]
    rad = [.6, .98, 1.08, 1.12, 1.1, .98, .9, .88, .88, .88, .88, .88, .88, .88, .88, .87, .84, .76, .64, .53, .42, .31, .22]

    def belly(p):
        k = float(step(1.0, 2.1, p[2]))
        return np.array([.25 * (1 - k), k, -(1 - k)]) + 1e-3
    snake(s, "serpent", path, rad, "Body", 14, 74, belly, False)
    # Tail blade.
    s.spike((.5, 3.84, .3), (-1.35, 4.05, .22), .2, "gold", bend=(0, .28, -.03), n=8, flat=.6, rows=6)
    for x, f, z, r in ((.95, 3.76, .34, .37), (.45, 3.86, .29, .31)):
        s.tube([(x + .16, f - .02, z + .01), (x, f, z), (x - .16, f + .03, z - .01)], [r * .9, r, r * .7], "gold", n=9, per=1, round_=False)
        for q in (-1, 1):
            s.spike((x, f + q * r * .7, z + .05), (x - .55, f + q * (r + .3), z + .12), .1, "gold", n=5, rows=2)
        s.spike((x, f, z + r * .7), (x - .5, f + .05, z + r + .3), .1, "gold", n=5, rows=2)
    gem(s, (.68, 4.17, .42), .11, .13, face=(0, .85, .5))

    # Head, neck.
    solid(s, "Body", "face", *loft_face(HS, HEAD), 1800)
    s.tube([(0, .0, 6.95), (0, .04, 7.5), (0, .14, 8.05)], [(.36, .33), (.255, .25), (.29, .27)], "neck", n=12, per=2, round_=False, up=(0, 1, 0))

    # Bodice.
    def torso(k):
        k.tube([(0, .02, 5.0), (0, .02, 5.35), (0, .0, 5.75), (0, .02, 6.2), (0, .02, 6.65), (0, -.02, 7.0), (0, -.02, 7.2)],
               [(.86, .72), (.70, .60), (.56, .46), (.68, .52), (.83, .54), (.86, .43), (.5, .36)], n=28, up=(0, 1, 0))
        k.ball((.34, .36, 6.52), (.37, .36, .35), m=True)
        k.ball((.92, -.02, 6.92), (.33, .33, .33), m=True)
    fuse(s, "Body", "bodice", .045, 5, 950, torso)
    s.tube([(0, -.02, 7.0), (0, 0, 7.2), (0, .02, 7.42), (0, .03, 7.56)], [(.56, .44), (.38, .35), (.31, .3), (.35, .34)], "collar", n=14, per=1, round_=False, up=(0, 1, 0))
    # Raised bronze on the chest and waist.
    for q in (-1, 1):
        s.tube([(q * .40, .40, 7.1), (q * .24, .56, 6.93), (q * .06, .66, 6.72), (0, .67, 6.62)], [(.07, .05), (.075, .05), (.07, .05), (.04, .04)], "gold", n=5, per=2, round_=False, up=(0, 1, 0))
        s.tube([(q * .06, .56, 6.12), (q * .3, .56, 6.02), (q * .22, .53, 5.86), (q * .1, .49, 5.72), (q * .22, .52, 5.55), (q * .34, .58, 5.36)], [.03, .045, .045, .045, .045, .04], "gold", n=5, per=2, round_=False, up=(0, 1, 0))
    gem(s, (0, .69, 6.80), .10, .16)
    # Belt, mask emblem, pendant.
    ring = []
    for i in range(25):
        a = math.pi * 2 * i / 24
        z = 5.22 - .22 * max(0, math.cos(a)) ** 6
        rx, ry, c = hips(z)
        ring.append((math.sin(a) * (rx + .1), c + math.cos(a) * (ry + .1), z))
    s.tube(ring, [(.075, .13)] * 25, "gold", n=6, per=1, round_=False, up=(0, 0, 1))
    solid(s, "Body", "emblem", *loft_face(ES, EMBLEM, 60, 70), 210)
    for i in range(9):
        a = math.radians(-112 + 28 * i)
        o = V((math.sin(a), 0, math.cos(a)))
        c = V((0, 1.17, 5.03))
        s.spike(c + o * .16, c + o * (.42 if i % 2 else .5) + V((0, -.04, 0)), .085, "gold", bend=(.09 * (1 if i % 2 else -1) * math.cos(a), .03, 0), n=5, rows=3)
    gem(s, (0, 1.36, 4.42), .10, .17, face=(0, 1, .05))
    # Skirt of layered leaves, open at the front.
    for z0, length, half, lift, spots in ((4.62, 2.0, .42, .03, (56, 100)), (4.95, 1.62, .40, .10, (38, 78)), (5.18, 1.05, .40, .18, (22, 60, 98))):
        for d in spots:
            for q in ((1, -1) if d < 180 else (1,)):
                petal(s, math.radians(q * d), z0, length * (1 if d > 30 else .78), half * (1 if d > 30 else .68), lift, cols=5, rows=4)
    # Cape.
    U, W = 35, 8
    grid = [[cape_point(i / (U - 1) * 2 - 1, (j / (W - 1))) for j in range(W)] for i in range(U)]
    sheet(s, grid, .06, "cape", "Body", lambda i, j: j / (W - 1))
    # Pauldrons: overlapping shells with a medallion.
    for q in (-1, 1):
        c = V((.98, -.02, 6.84))
        for k, (a0, a1, r) in enumerate(((88, 134, .47), (56, 108, .52), (22, 78, .57), (-32, 44, .62))):
            grid = []
            for i in range(7):
                b = -78 + 156 * i / 6
                row = []
                for j in range(4):
                    t = j / 3
                    peak = 1 - .30 * (b / 78) ** 2
                    a = math.radians(a0 + (a1 - a0) * t * peak)
                    rr = r + .07 * t * peak
                    p = c + V((math.sin(a) * math.cos(math.radians(b)), math.sin(math.radians(b)) * .92, math.cos(a) * math.cos(math.radians(b)) * .9)) * rr
                    row.append((q * p.x, p.y, p.z))
                grid.append(row)
            sheet(s, grid, .06, "shell", "Body", lambda i, j: 1 - j / 3)
        s.tube([(q * .66, .52, 7.02), (q * .68, .62, 7.05)], [.2, .15], "medal", n=12, per=1, round_=False)
        s.ball((q * .68, .62, 7.05), (.085, .05, .085), "glint", n=8, k=5)

    # Arms and hands.
    grip = STAFF_AT(6.25)

    def right(k):
        k.tube([(-.95, 0, 6.88), (-1.25, .05, 6.45), (-1.62, .18, 5.98), (-1.82, .38, 5.80), (-2.2, .78, 5.98), (-2.58, 1.17, 6.17)], [.27, .25, .2, .19, .2, .12], n=12)
        k.ball(grip + V((.19, -.12, 0)), (.16, .2, .24))
        for i in range(4):
            z = 6.42 - .115 * i
            g = STAFF_AT(z)
            pts = [g + V((math.cos(math.radians(a)) * .195, math.sin(math.radians(a)) * .195, .01 * i)) for a in (-20, 35, 90, 150, 205)]
            k.tube(pts, [.075, .078, .072, .066, .05], n=8)
        g = STAFF_AT(6.5)
        k.tube([grip + V((.2, -.18, .12)), g + V((.05, -.2, .06)), g + V((-.14, -.12, .09))], [.09, .08, .055], n=8)
    fuse(s, "Body", "arm", .034, 3, 640, right)
    palm = V((2.55, 1.12, 4.98))

    def left(k):
        k.tube([(.95, 0, 6.88), (1.28, .03, 6.4), (1.55, .1, 5.9), (1.68, .22, 5.68), (2.0, .56, 5.38), (2.36, .94, 5.10)], [.27, .25, .2, .19, .2, .12], n=12)
        k.ball(palm, (.21, .2, .1), rot=(-20, 25, -45))
        for a, b, c, r in FINGERS:
            k.tube([palm + V(a) * .6, palm + V(a), palm + V(b), palm + V(c)], [r * 1.05, r, r * .92, r * .7], n=8)
    fuse(s, "Body", "arm", .034, 3, 680, left)
    for a, b, c, r in FINGERS:
        d = (V(c) - V(b)).normalized()
        s.spike(palm + V(c) - d * .03, palm + V(c) + d * .24 + V((0, 0, .09)), r * .85, "claw", n=6, bend=(.03, .03, -.05), rows=3)
    # Bracers with fins.
    for tag, a, b, o in (("r", (-1.86, .42, 5.82), (-2.5, 1.09, 6.13), (-.5, -.4, .8)), ("l", (1.72, .26, 5.64), (2.32, .90, 5.13), (.75, -.25, .6))):
        a, b, o = V(a), V(b), V(o).normalized()
        s.tube([a.lerp(b, t) for t in (-.05, .06, .5, .92, 1.04)], [.30, .275, .245, .185, .215], "bracer:" + tag, n=12, per=1, round_=False)
        PATHS["bracer:" + tag] = (a, b)
        for t in (.1, .36, .62):
            c = a.lerp(b, t) + o * .2
            s.spike(c, c + o * .27 + (a - b).normalized() * .3, .1, "gold", n=5, rows=2, flat=.55)
        gem(s, a.lerp(b, .5) + V((.1, .75, .35)).normalized() * .24, .065, .1, face=(.1, .75, .35))

    # Staff.
    top, tip = STAFF
    zs = [8.3, 7.6, 6.2, 4.6, 3.35, 3.2, 3.0, 2.85]
    s.tube([STAFF_AT(z) for z in zs], [.12, .115, .105, .1, .1, .17, .19, .12], "shaft", n=8, per=1, round_=False)
    s.spike(STAFF_AT(2.9), STAFF_AT(1.62), .17, "gold", n=6, rows=4)
    for z, r in ((7.42, .2), (4.75, .17), (3.42, .17), (2.72, .19)):
        s.tube([STAFF_AT(z + .2), STAFF_AT(z + .08), STAFF_AT(z - .08), STAFF_AT(z - .2)], [r * .7, r, r, r * .7], "gold", n=8, per=1, round_=False)
        gem(s, STAFF_AT(z) + V((0, r * .92, 0)), .08, .15)
        for q in (-1, 1):
            s.spike(STAFF_AT(z - .05) + V((q * r * .7, 0, 0)), STAFF_AT(z + .32) + V((q * (r + .13), 0, 0)), .06, "gold", n=4, rows=2, bend=(q * .06, 0, -.04))
    coil = []
    for i in range(27):
        t = i / 26
        z = 3.65 + 4.75 * t
        a = t * math.pi * 2 * 4.0 + 2.4
        g = STAFF_AT(z)
        k = .175 if not 5.95 < z < 6.6 else .15
        coil.append((g.x + math.cos(a) * k, g.y + math.sin(a) * k, z))
    neck = [(-3.12, 1.42, 8.62), (-3.5, 1.38, 8.95), (-3.62, 1.38, 9.4), (-3.3, 1.42, 9.74), (-2.98, 1.5, 9.74)]
    snake(s, "coil", coil + neck, [.03, .05] + [.082] * 18 + [.09, .1, .12, .14, .16, .18, .2] + [.24, .27, .27, .25, .22], "Body", 6, 50, (0, -.3, -1))
    viper(s, "staff", (-3.0, 1.5, 9.72), (1, .32, -.12), .98, "Body", big=True)
    for i, (a, b, c, r) in enumerate((((-3.2, 1.4, 8.5), (-4.1, 1.35, 8.95), (-.18, 0, -.22), .17), ((-3.42, 1.38, 8.8), (-4.22, 1.32, 9.5), (-.22, 0, -.15), .17),
                                      ((-3.6, 1.38, 9.2), (-4.1, 1.32, 9.98), (-.2, 0, -.05), .15), ((-2.95, 1.45, 8.3), (-2.42, 1.5, 8.85), (.2, 0, -.12), .13), ((-3.1, 1.42, 8.2), (-3.62, 1.4, 8.42), (-.1, 0, -.12), .12))):
        s.spike(a, b, r, "gold", bend=c, n=6, flat=.45, up=(0, 1, 0), rows=5)

    # Hair: dark core, curls over the whole skull, ten striking snakes.
    core = V((0, -.18, 8.72))
    s.ball((0, -.24, 8.72), (.86, .78, .86), "core", n=10, k=7)
    count = 0
    for deg, off, length, wing in CURLS:
        for q in (-1, 1):
            a = math.radians(deg)
            b = math.radians(off)
            d = V((q * math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)))
            side = V((q * math.cos(a), 0, -math.sin(a)))
            ph = rng.uniform(0, 6.28)
            R = length * rng.uniform(.93, 1.07)
            pts = []
            for i in range(8):
                t = i / 7
                sway = math.sin(ph + t * 6.4) * .24 * min(1, t * 1.6 + .15)
                dip = math.cos(ph + t * 6.4) * .15 * t
                droop = -.42 * t * t * max(0, .25 - math.cos(a)) if deg > 60 else 0
                p = core + d * (.5 + (R - .5) * (1 - (1 - t) ** 1.25)) + side * sway + V((0, dip + (.22 if off > 20 else 0) * t, droop))
                pts.append(tuple(p))
            count += 1
            thick = rng.uniform(.15, .18)
            snake(s, "curl:%d" % count, pts, [thick * .9, thick, thick, thick * .95, thick * .88, thick * .74, thick * .82, thick * .5],
                  ("Wing_L" if q > 0 else "Wing_R") if wing else "Body", 5, 9, (0, -.4, -1), False)
    for i, (x, f, z, dx, df, dz, L, mid) in enumerate(HEADS):
        sec = "Wing_L" if x > 0 else "Wing_R"
        e = V((x, f, z))
        d = V((dx, df, dz)).normalized()
        a = core + (e - core).normalized() * .55 + V((0, .1, 0))
        m = a.lerp(e, .5)
        n = (e - a).normalized()
        w = V((-n.z, 0, n.x)) * mid
        snake(s, "curl:h%d" % i, [a, a.lerp(e, .28) + w, m + V((0, .1, 0)), a.lerp(e, .78) - w * .9 - d * .08, e - d * .06, e + d * .1],
              [.17, .18, .165, .15, .13, .12], sec, 7, 12, (0, -.3, -1), False)
        viper(s, "h%d" % i, e, d, L, sec)

    # Crown.
    band = [(math.sin(math.radians(a)) * .625, HEAD[1] - .12 + math.cos(math.radians(a)) * .76, 9.03 - .10 * abs(a) / 90 + .10 * math.exp(-(a / 20) ** 2)) for a in range(-100, 101, 20)]
    s.tube(band, [(.05, .085)] * len(band), "gold", n=6, per=1, round_=False)
    s.spike((0, .93, 9.02), (0, .86, 10.22), .2, "gold", bend=(0, .06, 0), n=6, flat=.42, up=(0, 1, 0), rows=5)
    gem(s, (0, 1.0, 9.38), .125, .22, face=(0, 1, .06))
    for q in (-1, 1):
        for x, f, z, dx, dz, r, c in ((.13, .92, 9.08, .20, .72, .12, .12), (.27, .87, 9.05, .30, .60, .11, .16), (.41, .76, 9.0, .36, .44, .10, .16), (.53, .58, 8.95, .34, .28, .09, .14), (.10, .95, 9.12, .34, .22, .07, .02)):
            s.spike((q * x, f, z), (q * (x + dx), f - .04 - dx * .25, z + dz), r, "gold", bend=(q * c, .05, -.06), n=5, flat=.5, up=(0, 1, 0), rows=4)
        s.spike((q * .05, 1.0, 9.02), (0, 1.03, 8.80), .06, "gold", n=4, rows=2)
        # Earrings.
        s.ball((q * .585, .42, 8.17), .055, "gold", n=6, k=4)
        gem(s, (q * .595, .50, 7.93), .065, .13, face=(q * .35, 1, 0))
        s.spike((q * .595, .45, 7.80), (q * .595, .45, 7.60), .035, "gold", n=4, rows=2)


FINGERS = [((.16, .20, .03), (.38, .34, .02), (.55, .40, .13), .062), ((.23, .13, .0), (.48, .22, -.03), (.68, .27, .08), .064),
           ((.26, .03, -.03), (.50, .06, -.08), (.70, .09, .02), .062), ((.23, -.08, -.05), (.43, -.10, -.12), (.60, -.09, -.04), .054),
           ((.0, .20, .10), (.06, .36, .28), (.16, .42, .44), .066)]
# (angle from the crown, forward lean, length, moves with the side snakes)
CURLS = [(16, 8, 1.22, 0), (44, 14, 1.45, 0), (68, 20, 1.5, 0), (92, 24, 1.5, 0), (116, 24, 1.58, 0), (140, 20, 1.62, 0),
         (30, -28, 1.38, 0), (62, -22, 1.62, 1), (88, -18, 1.68, 1), (112, -18, 1.7, 1), (138, -14, 1.72, 0),
         (20, -62, 1.32, 0), (75, -55, 1.45, 0), (122, -48, 1.6, 0), (158, -40, 1.62, 0),
         (35, -80, 1.3, 0), (100, -72, 1.42, 0), (150, -64, 1.5, 0)]
HEADS = [(-1.45, .15, 10.0, -.8, .5, .12, .56, .28), (-2.08, .35, 9.42, -1, .5, -.1, .64, -.3), (-2.15, .5, 8.62, -.9, .6, -.12, .66, .3), (-1.75, .62, 7.92, -.8, .6, -.35, .5, -.24),
         (1.55, .15, 10.0, .85, .5, .05, .64, -.28), (2.15, .4, 9.38, 1, .5, -.1, .6, .3), (2.2, .5, 8.65, .9, .6, -.12, .66, -.3), (1.8, .62, 7.95, .8, .6, -.3, .54, .24),
         (-1.7, -.9, 8.95, -.7, -.75, .05, .56, .25), (1.7, -.9, 9.05, .7, -.75, .05, .56, -.25)]


# ---------------------------------------------------------------- paint
METAL = [(0, "2e1c10"), (.3, "6b4520"), (.55, "a8742f"), (.78, "dda94e"), (1, "ffe9a6")]


def metal(p, n, lift=0):
    return ramp(METAL, .46 + .30 * n[:, 2] + .12 * n[:, 1] + .10 * noise(p, 3.0, 4) + lift)


def hide(u, v, p, dark="0c2a22", mid="1c5a41", lite="3f9660", rim="c9a245", gold=.55):
    """Emerald scales: colour and relief."""
    e, w, r, i = scales(u, v)
    tone = np.sin(i * 12.99) * .5
    col = ramp([(0, dark), (.45, mid), (1, lite)], np.clip(.18 + .62 * w + .14 * tone + .16 * noise(p, .8, 3), 0, 1))
    col = mix(col, rgb("06140f"), step(.13, .03, e) * step(.5, .2, w) * .85)
    col = mix(col, rgb(rim), step(.17, .06, r) * step(.42, .8, w) * gold)
    return col, .05 * step(0, .2, e) + .05 * w


def plates(v, w):
    """Belly plates with a warm rim."""
    k = v % 1
    col = ramp([(0, "8d7a4e"), (.12, "b8a878"), (.55, "e2d6ae"), (.86, "f3e9c6"), (.93, "c39a4c"), (1, "5d4522")], k)
    return col, .07 * k * step(1, .93, k)


def greek(u, v):
    """Greek key band: u along the hem in key units, v in 0..1 across. Returns a gold mask."""
    x, y = (u % 1) * 7, np.clip(v, 0, .999) * 7
    art = np.array([[1, 1, 1, 1, 1, 1, 1], [0, 0, 0, 0, 0, 0, 0], [1, 1, 1, 1, 1, 0, 1], [1, 0, 0, 0, 1, 0, 1], [1, 0, 1, 1, 1, 0, 1], [1, 0, 0, 0, 0, 0, 1], [1, 1, 1, 1, 1, 1, 1]])
    return art[y.astype(int), x.astype(int)] * 1.0 * (v >= 0) * (v <= 1)


def paint_face(p, n, centre, k):
    X, Z = np.abs(p[:, 0]) / k, (p[:, 2] - centre[2]) / k
    front = step(-.05, .3, n[:, 1])
    col = ramp([(0, "8f9070"), (.45, "c4b896"), (1, "ead9b8")], np.clip(.62 + .5 * (n[:, 1] - .6) + .06 * noise(p, 2, 3), 0, 1))
    g = lambda x, a, w: np.exp(-((x - a) / w) ** 2)
    # Cheek contour, warm centre, green temples with scales.
    col = mix(col, rgb("8b8a63"), np.clip(g(X, .50, .13) * g(Z, -.40, .17), 0, 1) * .6)
    col = mix(col, rgb("d59a78"), g(X, .36, .13) * g(Z, -.2, .1) * .30)
    e, w, r, _ = scales(np.arctan2(p[:, 0], p[:, 1] - centre[1] + .2) * 6.5, Z * 8)
    side = np.clip(step(.44, .62, X + .12 * np.abs(Z - .02)) + step(.36, .55, Z), 0, 1)
    col = mix(col, ramp([(0, "1f4a34"), (.6, "4f8a5c"), (1, "a9b56e")], w * step(0, .12, e)), side * .85 * step(.02, .16, e + .12 * side))
    # Eye socket shade.
    q = (X - .31) / .205
    mid = -.012 + .052 * q
    bow = np.clip(1 - np.abs(q) ** 2.3, 0, 1)
    hi, lo = mid + .092 * bow, mid - .062 * bow
    col = mix(col, rgb("1d3a2b"), np.clip(g(X, .33, .21) * step(-.03, .06, Z - mid) * step(.23, .10, Z - mid), 0, 1) * front * .82)
    col = mix(col, rgb("6e6a4c"), np.clip(g(X, .31, .19) * g(Z - mid, -.10, .035), 0, 1) * front * .55)
    # Eyes.
    inside = step(-.004, .008, np.minimum(hi - Z, Z - lo)) * (np.abs(q) < 1) * front
    d = np.sqrt((X - .305) ** 2 + (Z - .008) ** 2)
    ball = ramp([(0, "ffe45a"), (.045, "ffc020"), (.075, "ff8a0c"), (.090, "8a3006"), (.10, "ffdf8c"), (.2, "f0b850")], d)
    ball = mix(ball, rgb("190906"), step(1.15, .85, np.sqrt(((X - .305) / .019) ** 2 + ((Z - .008) / .068) ** 2)))
    ball = mix(ball, rgb("7a3a08"), step(.03, .0, hi - Z) * .75)
    shine = step(.022, .014, np.sqrt((p[:, 0] / k - np.sign(p[:, 0]) * .305 + .035) ** 2 + (Z - .045) ** 2))
    ball = mix(ball, rgb("ffffff"), shine)
    # Liner with a wing, then brows.
    wing = np.clip((X - .42) / .2, 0, 1)
    up = np.where(q < 1, hi, mid + .02) - Z
    liner = step(.034, .022, np.abs(up + .012)) * (np.abs(q) < 1.02)
    tail = step(.024, .010, np.abs(Z - (.045 + .42 * (X - .5)) ) + .02 * wing) * (X > .47) * (X < .62)
    under = step(.016, .008, np.abs(Z - lo + .006)) * (np.abs(q) < 1)
    col = mix(col, rgb("0f0c0a"), np.clip(np.maximum(np.maximum(liner, tail), under * .85), 0, 1) * front)
    line = np.interp(X, [.06, .16, .42, .62], [.125, .165, .285, .235])
    wide = np.interp(X, [.055, .08, .2, .45, .64], [0, .034, .036, .024, 0])
    col = mix(col, rgb("14120e"), step(1.15, .8, np.abs(Z - line) / np.maximum(wide, 1e-3)) * (X > .055) * (X < .64) * front)
    col = mix(col, ball, inside)
    # Nose and mouth.
    col = mix(col, rgb("6b4a38"), step(.034, .016, np.sqrt((X - .062) ** 2 + ((Z + .335) * 1.7) ** 2)) * .9 * front)
    col = mix(col, rgb("fff3d6"), g(X, 0, .028) * step(-.3, -.2, Z) * step(.1, 0, Z) * .5)
    m = np.clip(X / .20, 0, 1)
    top = -.522 + (.072 - .016 * np.exp(-(X / .03) ** 2)) * (1 - m ** 1.6) - .012 * m
    bot = -.527 - .098 * (1 - m ** 2.2) - .010 * m
    lips = step(-.004, .010, np.minimum(top - Z, Z - bot)) * (X < .2) * front
    tint = ramp([(0, "4c1c22"), (.35, "7a2f34"), (.6, "a34c48"), (1, "5a2228")], (Z + .63) / .18)
    col = mix(col, tint, lips)
    col = mix(col, rgb("1f090c"), step(.012, .005, np.abs(Z + .524 + .012 * m)) * (X < .205) * front)
    # A few loose scale marks on the forehead and cheeks.
    glow = inside * step(.03, .1, d + .06) * .85
    return col, None, np.maximum(glow, inside * .55)


def paint(p, n, t, skin, section, cloud):
    x, f, z = p[:, 0], p[:, 1], p[:, 2]
    if skin == "serpent":
        s, a, total, r = along(skin, p, t)
        A = np.abs(a)
        up = step(1.1, 2.6, z)
        col, h = hide(a * 7 / math.pi, s / .52, p, "0d2b25", "1f6148", "55a869", "d8b24e")
        # Darker spine, brighter flanks.
        col = mix(col, rgb("0a1d1b"), step(2.0, 3.0, A) * .38)
        half = 1.12 - .30 * up
        pl, ph = plates((s + .16 * A * up) / .40, A)
        seam = A - half - .07 * np.abs(((s / .40) % 1) - .5)
        k = step(.03, -.03, seam)
        col, h = mix(col, pl, k), h * (1 - k) + ph * k
        col = mix(col, rgb("c4973f"), step(.07, .03, np.abs(seam)) * .8)
        # Bronze thorn line along both shoulders of the coil.
        w = (s / 1.5) % 1
        line = 2.12 + .10 * np.sin(s * 4.2)
        barb = .045 + .13 * np.clip(1 - np.abs(w - .5) * 7, 0, 1) + .05 * np.clip(1 - np.abs(w - .15) * 12, 0, 1)
        g = step(1.1, .8, np.abs(A - line) / barb) * step(2.2, 1.7, z)
        col, h = mix(col, metal(p, n, .1), g), h * (1 - g) + .1 * g
        return col, h, 0
    if skin.startswith(("curl", "coil")):
        s, a, total, r = along(skin, p, t)
        tone = (hash(skin) % 7) / 7 if False else (sum(map(ord, skin)) * 37 % 100) / 100
        light = "4f9a55" if tone < .6 else "7d9a45"
        col, h = hide(a * 3 / math.pi, s / .21, p, "0a241b", "1c5638", light, "e0b850", .7)
        k = step(.95, .7, np.abs(a))
        pl, _ = plates(s / .12, a)
        col = mix(col, pl * rgb("c9c08a"), k * .9)
        col = mix(col, rgb("06150f"), step(.35, 0, s) * .7 * (skin != "coil"))
        if skin[5:].isdigit():
            eye = step(.05, .03, np.sqrt((s - total + .17) ** 2 + ((np.abs(a) - 2.0) * .13) ** 2))
            col = mix(col, rgb("a8ff3a"), eye)
        return col, h * .5, 0
    if skin.startswith("viper"):
        s, a, total, r = along(skin, p, t)
        big = total > .8
        col, h = hide(a * (5 if big else 3) / math.pi, s / (.17 if big else .13), p, "10301f", "2d6a3a", "7fa04a", "ecc45a", .8)
        A = np.abs(a)
        if skin.endswith("j"):
            col = mix(col, rgb("d9cc98"), step(1.3, .8, A) * .9)
            lip = step(.45, .2, np.abs(A - 1.75))
        else:
            col = mix(col, metal(p, n, .06), step(2.1, 2.7, A) * step(.25, .5, t) * .75)
            lip = step(.4, .15, np.abs(A - 1.3))
        return mix(col, rgb("e3b95a"), lip * .75), h * .4, 0
    if skin == "face":
        return paint_face(p, n, HEAD, HS)
    if skin == "emblem":
        X, Z = np.abs(x) / ES, (z - EMBLEM[2]) / ES
        col = metal(p, n, .1)
        ink = np.maximum(step(.10, .05, np.abs(Z - .02 - .15 * (X - .3))) * (np.abs(X - .31) < .2), step(.035, .02, np.abs(Z + .53)) * (X < .2))
        ink = np.maximum(ink, step(.05, .025, np.abs(Z - np.interp(X, [.06, .42, .62], [.15, .29, .24]))) * (X > .06) * (X < .62))
        return mix(col, rgb("3a2210"), ink * .8 * step(0, .3, n[:, 1])), None, 0
    if skin == "neck":
        e, w, r, _ = scales(np.arctan2(x, f) * 3, z * 5)
        col = ramp([(0, "8d8a68"), (1, "dccbaa")], step(-.4, .9, n[:, 1]))
        return mix(col, rgb("4b7c55"), step(.5, 1, np.abs(x) / .27) * .6 * step(.04, .12, e)), None, 0
    if skin == "arm":
        col = ramp([(0, "a39a78"), (.5, "cdbf9c"), (1, "ecdcbb")], .55 + .3 * n[:, 2] + .12 * noise(p, 1.6, 7))
        e, w, r, _ = scales(np.arctan2(f - .1, np.abs(x) - 1.3 + .6 * (6.5 - z)) * 2.5, z * 5)
        k = step(5.95, 6.45, z + .25 * noise(p, 2.4, 2)) * step(2.0, 1.7, np.abs(x))
        c = ramp([(0, "1d4a35"), (.6, "4a8a58"), (1, "b5a850")], w)
        col = mix(col, c, k * .9 * step(.02, .14, e))
        return col, .03 * k * step(0, .2, e), 0
    if skin == "cape":
        u = np.arctan2(x, .05 - f)
        v = t
        edge = np.radians(np.interp(v, [0, .3, 1], [78, 98, 118]))
        q = np.arctan2(x / np.interp(v, [0, .12, .4, .75, 1], [.93, 1.02, 1.28, 1.75, 2.12]), (.05 - f + .25 * v * np.abs(np.clip(u / edge, -1, 1))) / np.interp(v, [0, .12, .4, .75, 1], [.42, .58, .92, 1.32, 1.62])) / edge
        fold = np.cos(q * 26)
        col = ramp([(0, "082a22"), (.5, "11493a"), (1, "237a5c")], .5 + .34 * fold * (.4 + .6 * v) + .12 * noise(p, 1.2, 5))
        length = 5.3
        up = (1 - v) * length
        side = (1 - np.abs(q)) * edge * np.interp(v, [0, .4, 1], [.7, 1.1, 1.85])
        inner = np.minimum(up, side)
        band = step(.60, .57, inner)
        run = np.where(up < side, q * edge * 1.85 / .52, up / .52)
        key = greek(run, (inner - .10) / .40)
        lines = np.maximum(step(.085, .07, inner), step(.035, .02, np.abs(inner - .57)))
        col = mix(col, rgb("0b3328"), band * .8)
        gold = ramp([(0, "8a6428"), (1, "f0cd77")], .5 + .4 * fold + .2 * n[:, 2])
        k = np.maximum(key * band, lines)
        return mix(col, gold, k), .03 * k + .012 * noise(p, 5, 3), 0
    if skin in ("petal", "shell"):
        a = np.arctan2(x, f) if skin == "petal" else np.arctan2(f, z - 6.4) * .8
        col, h = hide(a * 26 / math.pi / 2 * 1.0, z / .24 if skin == "petal" else np.abs(x) / .22, p, "15302a", "2a5a45", "6f9a5c", "c9a245", .6)
        k = step(.30, .22, t)
        col = mix(col, rgb("07150f"), step(.40, .30, t) * .8)
        return mix(col, metal(p, n, .06), k), h * (1 - k) + .08 * k, 0
    if skin in ("bodice", "collar"):
        a = np.arctan2(x, f + .1)
        col, h = hide(a * 11 / math.pi, z / -.235, p, "10302a", "24604a", "6aa267", "c9a245", .6)
        X = np.abs(x)
        if skin == "collar":
            g = np.maximum(step(7.47, 7.50, z), step(.05, .03, np.abs(X)))
        else:
            under = 6.52 - np.sqrt(np.clip(.40 ** 2 - (X - .34) ** 2, 0, 1))
            g = step(.05, .035, np.abs(z - under)) * (np.abs(X - .34) < .4) * (n[:, 1] > 0)
            g = np.maximum(g, step(.045, .03, X) * (z < 6.3) * (n[:, 1] > 0))
            g = np.maximum(g, step(.05, .03, np.abs(z - (6.98 - .1 * X))) * (X > .3) * (n[:, 1] > 0))
            g = np.maximum(g, step(.05, .035, np.abs(X - .60 - .16 * (z - 5.8) ** 2)) * (z < 6.4))
        col = mix(col, metal(p, n, .1), g)
        return col, h * (1 - g) + .1 * g, 0
    if skin.startswith("bracer"):
        a, b = PATHS[skin]
        d = np.array(b - a)
        L = np.linalg.norm(d)
        d /= L
        r = p - np.array(a)
        s = r @ d
        side = np.cross(d, [0, 0, 1])
        side /= np.linalg.norm(side)
        ang = np.arctan2(r @ np.cross(side, d), r @ side)
        col, h = hide(ang * 5 / math.pi, s / .2, p, "15302a", "2a5a45", "6f9a5c", "c9a245", .7)
        g = np.maximum(step(.10, .07, s), step(L - .12, L - .09, s))
        return mix(col, metal(p, n, .08), g), h * (1 - g) + .09 * g, 0
    if skin == "shaft":
        w = np.sin(z * 9 + np.arctan2(f - 1.45, x + 2.8))
        return mix(metal(p, n, -.12), rgb("20352a"), step(.1, .5, w) * .8), .03 * w, 0
    if skin == "gold":
        return metal(p, n), None, 0
    if skin == "medal":
        return metal(p, n, .08), None, 0
    if skin == "gem":
        k = np.clip(.35 + .4 * n[:, 2] + .25 * n[:, 0] + .25 * t, 0, 1)
        return ramp([(0, "04351c"), (.4, "0c8a3c"), (.7, "2fe06a"), (1, "c8ffd2")], k), None, .6
    if skin == "glint":
        return ramp([(0, "4ec41e"), (.6, "a8ff3a"), (1, "f0ffb0")], .5 + .5 * n[:, 2]), None, .8
    if skin == "core":
        # Reads as more snakes behind the curls.
        col, h = hide(np.arctan2(x, f + .24) * 4 + z * .8, z / .22, p, "081a13", "12402c", "2f6b40", "a98a3a", .5)
        return col, h, 0
    flat = {"fang": [(0, "d8c48e"), (1, "fff9e6")], "claw": [(0, "3a2c20"), (.5, "1d1613"), (1, "5a4a3a")],
            "maw": [(0, "3a0a12"), (1, "a8383c")], "tongue": [(0, "a02438"), (1, "f0607a")]}[skin]
    return ramp(flat, t), None, 0
