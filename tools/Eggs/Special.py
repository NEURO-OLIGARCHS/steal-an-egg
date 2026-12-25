"""Event stones, the personal reward egg and the twelve anomaly stones.

Run from the repo root:
blender -b -P tools/Eggs/Special.py -- Golden Titan           exports the named designs
blender -b -P tools/Eggs/Special.py -- Golden --preview DIR   also renders a quick check
Same export format, group names and footprint as tools/Eggs/Biomes.py.
"""
import sys
from math import atan2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Kit import *


# Shared shapes ---------------------------------------------------------------
def rows(marks, n, pos, color, ang=60, loop=False):
    """Grid over explicit rows. Repeat a row with another colour for a hard painted edge."""
    m = len(marks) - (0 if loop else 1)
    grid(m, n, lambda t, a: pos(marks[round(t * m)], a), lambda t, a: color(marks[round(t * m)], a), ang, loop)


def circle(r, w, pal, p=(0, 0, 0), n=6, steps=28, thick=None, ang=80):
    """Ring in the XY plane."""
    tube(lambda t: (p[0] + r * sin(2 * pi * t), p[1] + r * cos(2 * pi * t), p[2]), w, pal, thick, n, steps, loop=True, ang=ang)


def rim(outer, inner, d, pal, ridge=.5, ang=20):
    """Ornate flat frame between two outlines with equal point counts, ridged on both faces."""
    m = len(outer)

    def pos(t, a):
        i, k = round(t * m) % m, round(a / (pi / 3)) % 6
        o, q = V((*outer[i], 0)), V((*inner[i], 0))
        c = o.lerp(q, ridge)
        p, z = [(o, -.35), (o, .35), (c, 1), (q, .35), (q, -.35), (c, -1)][k]
        return (p.x, p.y, z * d)
    grid(m, 6, pos, lambda t, a: shade(pal, (.35, .5, 1, .55, .2, .4)[round(a / (pi / 3)) % 6]), ang, True)


def cane(path, r, pals, count, n=8, slant=.35):
    """Candy striped tube along a curve in a plane that faces the viewer."""
    marks = [(0, 0, 0)]
    for i in range(count):
        marks += [((i + u) / count, i, 1) for u in (0, .5, 1)]
    marks += [(1, count - 1, 0)]

    def pos(q, a):
        t, _, w = q
        t = min(1, max(0, t + slant / count * sin(a) * min(1, 8 * t, 8 * (1 - t))))
        d = (V(path(min(1, t + .001))) - V(path(max(0, t - .001)))).normalized()
        return V(path(t)) + (V((-d.y, d.x, 0)) * cos(a) + V((0, 0, 1)) * sin(a)) * r * w
    rows(marks, n, pos, lambda q, a: shade(pals[q[1] % len(pals)], .5 + .3 * sin(a) + .2 * cos(a)), 70)


def chain(pts, size, pal, gap=1.18):
    """Interlocked links along a polyline."""
    pts = [V(p) for p in pts]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    count = max(1, round(total / (size * gap)))
    for i in range(count):
        want = total * (i + .5) / count
        for a, b in zip(pts, pts[1:]):
            l = (b - a).length
            if want <= l:
                break
            want -= l
        y = (b - a).normalized()
        x = y.cross(V((0, 0, 1)) if abs(y.z) < .9 else V((1, 0, 0))).normalized()
        m = Matrix((x, y, x.cross(y))).transposed().to_4x4()
        with at(m=Matrix.Translation(a.lerp(b, want / l)) @ m, ry=pi / 2 * (i % 2)):
            tube(lambda t: (size * .46 * sin(2 * pi * t), size * .78 * cos(2 * pi * t), 0), size * .17, pal, n=5, steps=11, loop=True)


def hollow(s, axis, edge, depth, paint, inner, n=26, bowl=4, back=9, wall=.12, lump=None, ang=55):
    """Shell with a clean opening. edge(a) is the half angle of the window around the axis."""
    c = V((0, s.cy, 0))
    z = V(axis).normalized()
    x = V((0, 1, 0)).cross(z).normalized()
    y = z.cross(x)

    def hit(q, a):
        d = z * cos(q) + (x * sin(a) + y * cos(a)) * sin(q)
        lo, hi = 0, 4
        for _ in range(22):
            m = (lo + hi) / 2
            p = d * m
            lo, hi = (m, hi) if abs(p.y) < s.h and hypot(p.x, p.z) < s.rad(p.y + s.cy) else (lo, m)
        return d * (lo + (lump(d) if lump else 0))
    total = bowl + 1 + back

    def pos(t, a):
        j = round(t * total)
        e = edge(a)
        if j <= bowl:
            p = hit(e, a) * (1 - wall)
            u = j / bowl
            axial = p.dot(z)
            side = p - z * axial
            return c + side * sin(pi * u / 2) + z * (axial - (axial + depth) * cos(pi * u / 2))
        return c + hit(e + (pi - e) * ((j - bowl - 1) / back) ** 1.15, a)

    def color(t, a):
        j = round(t * total)
        if j <= bowl:
            return inner(j / bowl, a)
        p = V(pos(t, a)) - c
        return paint(acos(max(-1, min(1, -p.y / s.h))) / pi, atan2(p.x, p.z))
    grid(total, n, pos, color, ang)


def crack(s, pts, w, pal, lift=.04, h=None, cut=2, swell=False):
    """Sharp fissure with straight runs. It thins out to a point, or at both ends when swell is set."""
    marks = []
    for (a, y), (b, z) in zip(pts, pts[1:]):
        marks += [(a + (b - a) * j / cut, y + (z - y) * j / cut) for j in range(cut)]
    marks.append(pts[-1])
    m = len(marks) - 1
    spots = [s.pt(a, y, lift) for a, y in marks]

    def pos(i, a):
        u = i / m
        k = w * (sin(pi * u) ** .6 if swell else (1 - u) ** .7) if 0 < i < m else 0
        up = s.normal(*marks[i])
        across = up.cross((spots[min(m, i + 1)] - spots[max(0, i - 1)]).normalized())
        return spots[i] + across * k * cos(a) + up * (h or w * .7) * (k / w) * sin(a)
    rows(range(m + 1), 4, pos, lambda i, a: shade(pal, .5 + .5 * sin(a)), 20)


def finger(s, tip, end, y0, y1, w, d, pal, seed, joints=3):
    """Stone finger bent around the shell, cut into phalanges by deep joints."""
    m = joints * 4

    def pos(i, a):
        u = i / m
        f = tip + (end - tip) * u
        y = y0 + (y1 - y0) * u
        x = (u * joints) % 1 if i < m else 1
        k = (.8 + .28 * abs(sin(pi * min(1, max(0, x)))) ** .5) * (.86 + .24 * u)
        if i == 1:
            k *= .92
        n = 1 + .07 * noise.noise(V((seed * 3.1 + i, cos(a) * 1.5, sin(a) * 1.5)))
        sq = lambda v: abs(v) ** .62 * (1 if v > 0 else -1)
        along = s.pt(f + .01 * (1 if end > tip else -1), y + (y1 - y0) / m * .1) - s.pt(f, y)
        up = s.normal(f, y)
        across = up.cross(along.normalized())
        if i in (0, m):
            return s.pt(f, y, d * .5)
        return s.pt(f, y, d * .55) + across * w * k * n * sq(cos(a)) + up * d * k * n * sq(sin(a))
    rows(range(m + 1), 8, pos, lambda i, a: shade(pal, .42 + .34 * sin(a) + .2 * cos(a) * (1 if end < tip else -1) - (.3 if i % 4 == 0 else 0)), 30)


def spikes(p, items, pal, n=6):
    """Cluster of crystals. Each item is x, z, height, radius, roll and optional pitch."""
    with at(p):
        for x, z, h, r, rz, *rx in items:
            crystal((x, 0, z), h, r, pal, rz, rx[0] if rx else 0, n=n)


def badge(poly, d, pal, dome=0):
    """Cheap thin emblem: one front and one back cap around a shared outline."""
    m = len(poly)
    lo, hi = min(p[1] for p in poly), max(p[1] for p in poly)
    tone = lambda y: shade(pal, (y - lo) / max(.001, hi - lo))
    vs = [(0, 0, -d), *((x, y, -d) for x, y in poly), *((x, y, d) for x, y in poly), (0, 0, d + dome)]
    fs = []
    for i in range(m):
        a, b = 1 + i, 1 + (i + 1) % m
        fs += [[0, b, a], [a, b, b + m, a + m], [a + m, b + m, 2 * m + 1]]
    add(vs, fs, [tone(v[1]) for v in vs], 30)


def slab(size, pal, side, seed=1, m=7, bevel=.1):
    """Broken plate standing on its lower edge. The front takes pal, the rest takes side."""
    rng = random.Random(seed)
    w, h, d = size
    pts = []
    for i in range(m):
        q = 2 * pi * (i + rng.uniform(-.22, .22)) / m
        k = rng.uniform(.82, 1.08)
        pts.append((w * k * sin(q), max(-h * .8, h * k * cos(q))))
    with at((0, h * .8, 0)):
        prism(pts[::-1], d, pal, bevel, side, ang=24)


def gem(p, r, pal, rx=0, rz=0):
    with at(p, rx, 0, rz):
        def pos(t, a):
            q, y = [(0, -.95), (1, .08), (1, .22), (.62, .58), (0, .58)][round(t * 4)]
            return (r * q * sin(a), r * y, r * q * cos(a))
        grid(4, 8, pos, lambda t, a: shade(pal, .25 + .6 * t + .25 * sin(2 * a)), 10)


def bauble(p, r, pal, tilt=0):
    with at(p, rz=tilt):
        ball(r, pal, n=13, k=9)
        lathe([(r * .3, r * .9), (r * .3, r * 1.16), (r * .2, r * 1.2)], GOLD, 8)
        circle(r * .16, r * .055, GOLD, (0, r * 1.34, 0), 5, 9)


# Event stones ----------------------------------------------------------------
def golden():
    s = Shell(3.8, 2.55, 2.12, .15)
    nugget = "7a2f04 c2650a fba312 ffcf38 fff0a0"
    rock = "24121f 482733 7d4a3c b9824c"
    off = V((4.2, 1.7, 9.1))

    def lump(t, a):
        d = V((sin(pi * t) * sin(a), -cos(pi * t), sin(pi * t) * cos(a)))
        return .42 * noise.noise(d * 1.7 + off) + .2 * noise.noise(d * 3.9 + off)
    s.draw(lambda t, a: shade(nugget, .14 + .7 * t + .75 * lump(t, a)), 14, 19, lump, 12)
    # A molten seam splits the front.
    melt = "ff7a0a ffc22a fffbd0"
    with group("Glow"):
        crack(s, [(.5, 5.85), (.16, 5.3), (.4, 4.75), (-.1, 4.2), (.16, 3.55), (-.3, 2.95), (-.14, 2.3), (-.4, 1.8)], .26, melt, .2, .16, 2, True)
        for pts in ([(.38, 4.72), (.7, 4.95), (.95, 4.65), (1.3, 4.9)], [(-.08, 4.2), (-.5, 4.45), (-.8, 4.1), (-1.15, 4.3)], [(.14, 3.55), (.5, 3.4), (.78, 3.7)], [(-.28, 2.95), (-.62, 2.8), (-.85, 3.1)], [(.18, 5.3), (-.15, 5.6), (-.3, 5.95)]):
            crack(s, pts, .15, melt, .2, .12)
    # Quartz and cube crystals grow out of the metal.
    quartz = "ff9a2a ffd070 fff0c8 ffffff"
    for a, y, h, r, q in ((-1.0, 5.1, 1.0, .27, .25), (-.75, 5.35, .7, .2, -.2), (1.25, 3.5, .95, .27, -.2), (1.05, 3.15, .65, .2, .3), (-1.35, 3.1, .8, .24, 0)):
        with s.on(a, y, -.1):
            crystal((0, 0, 0), h, r, quartz, q, pi / 2 - .5)
    for a, y, k, q in ((-.62, 2.75, .52, .4), (.95, 5.55, .5, .7), (-1.15, 4.2, .42, .2), (1.6, 4.5, .55, .5), (2.7, 4.3, .8, .4), (-2.4, 4.8, .7, .9)):
        with s.on(a, y, .06, q):
            box((0, 0, 0), (k, k, k), "c06a08 ffb81f ffee90", .05, rx=q, ry=.5)
    for x, z, h, r, rz, rx in ((0, 0, 1.45, .36, .06, 0), (-.42, .12, 1.0, .28, .5, .1), (.44, .1, 1.1, .3, -.46, .1), (.05, .42, .8, .24, -.1, .6)):
        crystal((x, 5.98, z), h, r, "c06a08 ffb81f ffe875 fffbdc", rz, rx, n=4, tip=.5)
    # Torn rock plates lean away, their inner faces plated with ore.
    ore = "b05c06 ffae1a ffe97e"
    for i, (q, h, w, lean) in enumerate(((.62, .72, .82, .8), (1.3, 1.3, 1.0, .55), (2.0, 1.75, 1.05, .36), (2.75, 1.95, 1.1, .24), (-2.8, 1.75, 1.05, .28), (-2.05, 2.0, 1.1, .34), (-1.35, 1.3, 1.0, .55), (-.6, .76, .85, .8))):
        with group("Mossy" + str(1 + i // 2)), at((2.85 * sin(q), .2, 2.6 * cos(q)), ry=q + pi), at(rx=-lean):
            slab((w, h, .32), "e88c10 ffbf2c ffeb8a", rock, i + 3, 7, .15)
            rng = random.Random(i)
            for j in range(4):
                k = rng.uniform(.2, .34)
                box((rng.uniform(-.5, .5) * w, h * .8 + rng.uniform(-.2, .7) * h, .36), (k, k, k), ore, .05, rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 1))
    with group("Mossy5"):
        boulder((0, .28, 0), (4.05, .62, 3.7), rock, 5, 17, 6, .13, 30)
        for x, z, k, sd in ((-3.25, 1.75, .72, 2), (3.3, 1.65, .8, 4), (1.15, 3.35, .55, 8)):
            boulder((x, .4, z), (k, k * .72, k * .9), rock, sd, 9, 6, .2)
        # Broken matrix hugs the nugget.
        for i in range(9):
            q = 2 * pi * (i + .5) / 9
            boulder((2.02 * sin(q), .98, 1.95 * cos(q)), (.62, .5, .5), rock if i % 3 else "8f3d04 e08a10 ffc43a ffe98a", 30 + i, 8, 6, .22)
    with group("Ice"):
        # Veins run out through the rock like roots.
        for q, l, y in ((.15, 4.0, .72), (-.32, 3.9, .7), (.95, 4.1, .7), (-1.0, 4.1, .72)):
            pts = [V((r * sin(q + d), y + .32 * (1 - j / 4) - .02 * j, r * .93 * cos(q + d))) for j, (r, d) in enumerate(((1.9, 0), (2.45, .1), (2.95, -.05), (3.45, .08), (l, 0)))]
            tube(pts, lambda t: .24 * (1 - t) ** .6 if t > 0 else 0, melt, .12, 5, 8, lambda t: (0, 1, .35), ang=30)
    # Ore cubes and spilled coins.
    with group("Mossy6"):
        for x, y, z, k, a, b in ((-2.65, 1.05, 2.05, .95, .3, .25), (-3.35, .85, 1.2, .7, .9, -.2), (-2.05, .75, 2.75, .55, .6, .4), (2.75, .95, 2.0, .8, .5, -.3), (3.45, .8, .9, .62, .2, .2)):
            box((x, y, z), (k, k, k), ore, .07, b, a, b)
        rng = random.Random(3)
        for x, z, n in ((.35, 3.3, 3), (3.0, 2.95, 5), (-3.35, 2.75, 4)):
            for j in range(n):
                coin((x + rng.uniform(-.06, .06), .55 + j * .17, z + rng.uniform(-.06, .06)), .47, GOLD, n=10)
        for x, y, z, a, b in ((-.6, .72, 3.5, .5, .2), (1.75, .7, 3.35, .7, -.4), (-1.95, .55, 3.6, .3, .5)):
            coin((x, y, z), .45, GOLD, a, 0, b, 10)
        gem((1.05, .75, 3.6), .36, "a80f3a ff3f68 ffc8d2", .5)
        gem((-1.3, .7, 3.55), .3, "0a50c8 2fa8ff c8f0ff", .5, .3)


BASALT = "141a2c 2f3d58 5a7390 9fbccb"
RUNE = "ff4a10 ff9a24 fff0a0"


def titan():
    s = Shell(4.6, 2.65, 2.2, .14)
    granite = "4a2c2a 8c5d44 cb9560 efca8c fff0c8"
    off = V((2.2, 8.7, 3.1))

    def lump(t, a):
        d = V((sin(pi * t) * sin(a), -cos(pi * t), sin(pi * t) * cos(a)))
        return .26 * noise.noise(d * 1.8 + off) + .1 * noise.noise(d * 4.3 + off)
    s.draw(lambda t, a: shade(granite, .1 + .8 * t + .8 * lump(t, a)), 15, 20, lump, 15)
    with group("Glow"):
        # Rune seal on the exposed crown.
        with s.on(0, 5.75, .2):
            circle(.62, .075, RUNE, steps=24, thick=.06)
            for a, b, w, h, q in ((0, .02, .13, .8, 0), (-.17, .2, .13, .42, -.8), (.17, .2, .13, .42, .8), (-.17, -.2, .13, .42, .8), (.17, -.2, .13, .42, -.8)):
                box((a, b, 0), (w, h, .12), RUNE, .03, rz=q)
        for pts in ([(.4, 5.9), (.72, 6.2), (1.0, 5.85), (1.4, 6.15), (1.75, 5.8)], [(-.4, 5.6), (-.72, 5.2), (-.5, 4.75), (-.85, 4.35)], [(-.3, 6.25), (-.8, 6.55), (-1.3, 6.25), (-1.7, 6.5)],
                    [(.3, 5.25), (.42, 4.95), (.2, 4.6)], [(-.95, 5.5), (-1.45, 5.7), (-1.7, 5.25)], [(2.4, 5.9), (2.8, 5.4), (3.3, 5.7), (3.7, 5.2)]):
            crack(s, pts, .13, RUNE, .13, .1)
    # Four fingers close from the right, the thumb from the left.
    for i, (y, tip, w) in enumerate(((2.55, .12, .4), (3.34, -.18, .43), (4.15, -.1, .43), (4.92, .32, .38))):
        with group("Mossy" + str(1 + i)):
            finger(s, tip, 2.35, y, y * .86 + .5, w, .5, BASALT, 5 + i)
            with s.on(tip + .16, y, .7):
                ball((.24, .25, .07), "8fb0c4 d8ecee ffffff", n=9, k=4)
            for j, l in ((.98, .78), (1.72, .84)):
                with s.on(tip + j * (2.35 - tip) / 2.4, y - (y * .14 - .5) * -.36, l):
                    for q in (-1, 1):
                        box((q * .11, 0, 0), (.1, .42, .1), RUNE, .03, rz=q * .55)
    with group("Mossy5"):
        finger(s, -.62, -2.2, 4.55, 2.5, .5, .56, BASALT, 21)
        with s.on(-.74, 4.4, .8, -.6):
            ball((.27, .3, .07), "8fb0c4 d8ecee ffffff", n=9, k=4)
        with s.on(-1.2, 3.8, .88, .9):
            for q in (-1, 1):
                box((q * .11, 0, 0), (.1, .42, .1), RUNE, .03, rz=q * .55)
    # Palm, wrist and a bronze cuff.
    with group("Mossy6"):
        boulder((.35, 3.55, -2.0), (2.3, 1.95, 1.0), BASALT, 51, 13, 8, .1, 30)
        boulder((0, 1.75, -.1), (2.15, .62, 1.8), BASALT, 52, 13, 6, .08, 30)
        lathe([(2.1, 0), (1.95, .5), (1.62, 1.0), (1.72, 1.7)], BASALT, 11, 20)
    with group("Pad"):
        with at((0, .98, 0)):
            lathe([(1.86, -.36), (2.06, -.3), (2.06, .3), (1.86, .36)], "5a2410 b05a1e f0a840 ffe49a", 22, 24)
        for i in range(11):
            q = 2 * pi * (i + .5) / 11
            ball((.11, .11, .08), GOLD, (2.08 * sin(q), 1.22, 2.08 * cos(q)), n=6, k=4)
    with group("Ice"):
        for i in range(-2, 3):
            q = i * .5
            with at((2.1 * sin(q), .93, 2.1 * cos(q)), ry=q):
                for a, b, w, h, r in (((0, 0, .1, .42, 0), (.1, .08, .09, .26, -.8)), ((-.09, 0, .09, .4, .3), (.09, 0, .09, .4, -.3)), ((0, 0, .1, .44, 0), (0, .12, .3, .09, 0), (0, -.1, .22, .09, 0)))[(i + 2) % 3]:
                    box((a, b, 0), (w, h, .1), RUNE, .02, rz=r)
    # Upheaved ground with mossy crowns.
    soil = "3a2a2e 7c5c4c c09a6c"
    with group("Mossy7"):
        boulder((0, .12, 0), (4.0, .45, 3.7), "3a2a2e 6c5048 a8845e", 6, 17, 5, .12, 30)
    for i, (x, z, w, h, sd) in enumerate(((-3.0, 1.3, 1.0, .95, 61), (3.05, 1.2, 1.0, 1.05, 62), (-3.1, -1.2, 1.0, 1.5, 63), (3.1, -1.3, 1.0, 1.4, 64), (-1.65, 2.95, .8, .66, 65), (1.7, 3.0, .75, .58, 66), (.1, 3.4, .55, .4, 67))):
        with group("Mossy" + str(8 + i % 2)):
            pal = BASALT if i % 2 else soil
            top = "2c5c2a 6fae3c c4e86a"
            boulder((x, .35, z), (w, h, w * .9), pal, sd, 10, 7, .2,
                    tint=lambda t, a: shade(top, t + .1 * sin(3 * a)) if t > (.62 if h > .6 else 2) else shade(pal, t * 1.1 + .1 * sin(2 * a)))
    with group("Ice"):
        for x, y, z, h, q in ((-2.2, .5, 2.55, .85, .3), (-1.95, .5, 2.75, .55, -.1), (2.35, .5, 2.5, .8, -.25), (2.6, .45, 2.2, .55, -.6)):
            crystal((x, y, z), h, .17, RUNE, q, .15, n=5)


def meteor():
    s = Shell(4.0, 2.45, 2.12, .13)
    iron = "120b16 2e1f2b 5e434a 99756a"
    fire = "ff3a0a ff8a18 ffe25a fffbd0"
    off = V((7.2, 2.4, 5.5))

    def lump(d):
        return .3 * noise.noise(d * 1.9 + off) + .12 * noise.noise(d * 4.6 + off)

    def edge(a):
        i = round(a / (2 * pi) * 26)
        return .56 + .1 * abs(sin(a)) + (.09 if i % 2 else -.05) + .04 * sin(3 * a)
    with at((0, 4.0, 0), rz=-.14, rx=.04), at((0, -4.0, 0)):
        def paint(t, a):
            heat = exp(-(max(0, abs(a) - .62) * 2.6) ** 2) * exp(-((t - .5) * 3.6) ** 2)
            return shade(iron, .08 + .72 * t + .25 * sin(5 * a + 9 * t) * .3).lerp(shade("c02a0c ff7a1c", .5), .75 * heat)
        hollow(s, (0, .1, 1), edge, .55, paint, lambda u, a: shade("ffe98a ffb02c f0560f a81c12 ffd98a", u), 26, 4, 9, .13, lump, 24)
        # Twin yolks: two small shells rest in the glowing hollow.
        for k, pal, dots in ((-1, "f0a45a ffe8b8 ffffff", "0f9aa8 3fe0d0"), (1, "e88aa0 ffe0d8 ffffff", "a81a70 ff5fae")):
            with at((k * .56, 3.82 - k * .04, 1.02), rz=-k * .2, s=.41):
                q = Shell(0, 1.75, 1.42, .17)
                q.draw(lambda t, a: shade(pal, .1 + t), 16, 20)
                for a, y, r in ((0, .3, .36), (.7, -.5, .3), (-.75, -.35, .32), (-.55, .95, .22), (.6, 1.0, .24), (.05, -.95, .22)):
                    q.stud(a, y, r, dots, 8, 4, .3)
        with group("Glow"):
            ball((.95, .7, .12), fire, (0, 3.95, -.12), n=14, k=5)
            for i in range(9):
                a = 2 * pi * (i + .35) / 9
                l = 1.45 + .5 * (i % 3) / 2
                path = [(max(-2.9, min(2.9, sin(a + w) * r * 1.1)), 4.15 + cos(a + w) * r * 1.32) for r, w in ((.68, 0), (.95, .14), (1.2, -.1), (l, .1))]
                crack(s, path, .17, fire, .13, .12)
                if i % 2:
                    x, y = path[2]
                    crack(s, [(x, y), (x + .3 * sin(a + 1.1), y + .42 * cos(a + 1.1)), (x + .4 * sin(a + .5), y + .75 * cos(a + .5))], .1, fire, .13, .08)
        # Impact pits.
        for a, y, r in ((-1.25, 5.2, .36), (1.3, 5.0, .3), (1.35, 2.95, .4), (-1.4, 3.1, .32), (.25, 6.0, .26), (2.6, 4.4, .5), (-2.5, 4.0, .44)):
            with s.on(a, y, .1):
                circle(r, r * .3, "2e1f2b 6e5054 b08a78", steps=12, n=6)
                ball((r * .85, r * .85, .05), "0a0610 1c1018", n=8, k=4)
    # Flames trail toward the sky it came from.
    for i, (pts, w) in enumerate(((((-.9, 5.5, -1.0), (-.6, 6.6, -1.2), (.4, 7.3, -1.3), (.9, 8.1, -1.4)), .62), (((.5, 5.6, -1.1), (1.2, 6.5, -1.3), (2.1, 6.8, -1.4), (3.0, 7.6, -1.5)), .66),
                                  (((1.6, 4.4, -1.0), (2.4, 5.0, -1.2), (2.9, 5.1, -1.3), (3.75, 5.9, -1.3)), .5), (((-1.7, 4.6, -1.0), (-2.2, 5.4, -1.1), (-1.9, 6.1, -1.2), (-2.3, 6.9, -1.3)), .42))):
        with group("Lotus" + str(1 + i)):
            tube(pts, lambda t, w=w: w * sin(pi * min(1, .28 + t * .72)) ** .9 if 0 < t < 1 else 0, fire, .26, 7, 14,
                 tint=lambda t, a: shade("ffe25a ff9a1e ff3f14 b8143c 5a1650", t * .95 + .1 * abs(cos(a))))
            with at((0, 0, .22)):
                tube([V(p).lerp(V(pts[0]), .32) for p in pts], lambda t, w=w: w * .5 * sin(pi * min(1, .28 + t * .72)) if 0 < t < 1 else 0, "fff6b0 ffdc50 ff9a1e", .16, 6, 10,
                     tint=lambda t, a: shade("fffbd8 ffe45a ff9a1e", t))
    # Crater: thrown soil, tilted plates and a lava pool.
    with group("Mossy1"):
        soil = "3a1820 74352c b5633c e89a5a"
        prof = [(0, 0), (4.15, 0), (3.95, .5), (3.35, 1.0), (2.85, 1.05), (2.35, .55), (0, .5)]

        def pos(j, a):
            r, y = prof[j]
            f = 1 + .06 * sin(5 * a + j) + .03 * sin(9 * a)
            return (r * f * sin(a), y * (1 + .14 * sin(7 * a + 2 * j)), r * f * cos(a) * .94)
        rows(range(7), 22, pos, lambda j, a: shade(("3a1820", "3a1820", soil, "e89a5a", "ff9a3c", "ff5a14", "ff5a14")[j], .5 + .4 * sin(5 * a)), 28)
    for i in range(10):
        q = 2 * pi * (i + .5) / 10
        h = (.42, .55, .8, .95, 1.0)[min(i, 9 - i)]
        with group("Mossy" + str(2 + i % 5)), at((3.1 * sin(q), .72, 2.95 * cos(q)), ry=q + pi), at(rx=-.62 + .06 * (i % 3)):
            slab((.62 + .08 * (i % 2), h, .22), "a83a18 f07a2c ffc070", "24121f 5a2c30 8a4a3c", 20 + i, 6)
    with group("Ice"):
        ball((2.5, .16, 2.4), "e02a04 ff6a10 ffb428", (0, .66, 0), n=22, k=5)
        for x, y, z, r in ((-1.7, .78, 1.5, .26), (1.55, .76, 1.7, .2), (.35, .76, 2.1, .17)):
            ball((r, r * .7, r), "ffb02c fff0a0", (x, y, z), n=9, k=5)
    with group("Mossy7"):
        for x, y, z, k, sd in ((-3.6, 2.6, .5, .36, 1), (3.55, 3.2, .4, .32, 2), (-3.2, 3.7, -.4, .24, 3), (3.75, 2.2, .9, .22, 4)):
            boulder((x, y, z), (k, k, k), iron, sd, 8, 6, .25)
        for x, z, k, sd in ((-1.4, 3.65, .42, 5), (1.7, 3.6, .5, 6), (3.7, 1.9, .4, 7), (-3.7, 1.8, .45, 8)):
            boulder((x, .3, z), (k, k * .8, k), iron, sd, 8, 6, .22)


OBSIDIAN = "07040f 1a1030 3c2468 7a55b8 c8b0ff"
RIFT = "5a10d8 a83cff ff8cff fff0ff"


def void():
    s = Shell(4.1, 2.55, 2.0, .16)

    def zig(y):
        u = (y - s.cy) / s.h
        k = ((u + 1) * 4.5) % 2
        return .34 * (abs(k - 1) * 2 - 1) * max(0, 1 - u * u) ** .4
    # Two obsidian halves drift apart around the rift.
    m = 15
    for k in (-1, 1):
        def pos(t, a):
            y = s.cy - s.h * cos(pi * t)
            r = s.rad(y)
            i = round(a / (2 * pi) * m)
            f = 1 + .05 * sin(3.1 * i + 5 * round(t * 13))
            z0 = zig(y)
            if i <= 9:
                q = pi * i / 9
                return (z0 + k * (r - k * z0) * sin(q) * f, y, r * cos(q))
            return (z0 * (1 if i in (10, 14) else .8) + k * .16 * sin(pi * (i - 9) / 6), y, -r * cos(pi * (i - 9) / 6))

        def color(t, a):
            i = round(a / (2 * pi) * m)
            if i > 9:
                return shade("8a2cf0 e070ff", t)
            return shade(OBSIDIAN, .1 + .62 * t + .16 * sin(2.3 * i + 7 * t)).lerp(shade("b050ff", 0), .6 if i in (0, 9) else 0)
        with at((k * .3, k * .1, 0), rz=-k * .075):
            grid(13, m, pos, color, 12)
    with group("Glow"):
        ball((.5, 2.2, 1.45), RIFT, (0, 4.1, 0), taper=.12, n=12, k=10)
        for y, q in ((2.9, .3), (4.35, -.34), (5.5, .26)):
            pts = [(-.95, y - q, 1.6), (-.45, y + q * .8, 1.92), (-.12, y - q * .5, 2.0), (.22, y + q * .7, 2.0), (.55, y - q * .6, 1.88), (1.0, y + q * .9, 1.55)]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                a, b = (V((p[0], p[1], p[2] - .12 * abs(p[1] - 4))) for p in (a, b))
                tube(lambda t, a=a, b=b: a.lerp(b, t), lambda t, i=i: (.03, .055, .07, .055, .03)[i] if 0 < t < 1 else 0, "ffb0ff fff0ff", n=5, steps=4)
    # Eclipse: a black ring with a burning edge turns behind the egg.
    with group("SpinZ1"), at((0, 4.3, -1.5)):
        circle(2.85, .42, "05030a 120a22 2c1a50", n=8, steps=40, thick=.2)
        for i in range(16):
            a = 2 * pi * i / 16
            l = (1.05, .42, .66, .42)[i % 4]
            with at((3.16 * sin(a), 3.16 * cos(a), 0), rz=-a):
                prism([(-.2, -.1), (.2, -.1), (.05, l * .5), (0, l), (-.05, l * .5)], .08, "7a24e8 c45cff ffd8ff", .04)
    with group("Ice"):
        circle(2.45, .075, RIFT, (0, 4.3, -1.32), 5, 40)
        ball((2.3, .12, 2.1), "2a0870 7a24e8 d07cff", (0, .92, 0), n=20, k=5)
        for x, z, l, q in ((-1.2, 2.5, 1.0, .5), (1.4, 2.6, .9, -.5), (0, 2.75, 1.1, 0)):
            tube([(x * .8, .86, z * .75), (x, .86, z * .95), (x * 1.15, .55, z * 1.2), (x * 1.3, .3, z * 1.34)], lambda t: .16 * (1 - t) ** .5 if t > 0 else 0, RIFT, .08, 5, 9, lambda t: (0, 1, .4))
    # Claws of black glass around a torn plinth.
    with group("Mossy1"):
        for j, (r, y, h) in enumerate(((3.9, 0, .52), (3.0, .5, .42))):
            with at((0, y, 0), ry=j * .3):
                lathe([(r * .94, 0), (r, h * .3), (r, h * .75), (r * .93, h)], "0b0716 2a1a4a 53357e", 9, 20)
    for i, (q, h, r) in enumerate(((.95, 1.9, .48), (1.6, 3.0, .56), (2.35, 3.9, .6), (-.95, 1.7, .48), (-1.6, 3.3, .56), (-2.35, 3.6, .6))):
        with group("Mossy" + str(2 + i)), at((2.95 * sin(q), .55, 2.8 * cos(q)), ry=q):
            crystal((0, 0, 0), h, r, OBSIDIAN, 0, .16 if h > 2 else .34, n=5, tip=.6)
            crystal((.45, 0, .25), h * .52, r * .7, OBSIDIAN, -.3, .4, n=5, tip=.6)
            crystal((-.42, 0, .3), h * .36, r * .6, "3c1090 9a40f0 f0b0ff", .35, .45, n=5)
    for g, items in (("Lotus1", ((-.55, 7.05, .2, .42, .5), (-1.35, 6.5, .5, .26, -.4), (-2.6, 5.6, .9, .3, .8))), ("Lotus2", ((.65, 7.25, 0, .36, -.5), (1.5, 6.6, .4, .3, .5), (2.55, 5.3, 1.0, .26, -.7)))):
        with group(g):
            for x, y, z, k, q in items:
                with at((x, y, z), rz=q, rx=.3):
                    prism([(0, -k * 1.3), (k * .75, -.1 * k), (k * .3, k * 1.2), (-k * .55, k * .4)], k * .3, "3c2468 8a5ad0 e0c8ff", k * .16, "0b0716 3c2468", ang=15)


def gift():
    s = Shell(3.95, 2.5, 2.1, .15)
    paper = "7d0c22 c4152f f23a48 ff8078"
    s.draw(lambda t, a: shade(paper, .08 + .8 * t + .05 * cos(8 * a)), 24, 38)
    rng = random.Random(6)
    # Paper snowflakes and dots.
    for j, (y, m, sh) in enumerate(((2.55, 4, .5), (3.35, 4, 0), (4.2, 4, .5), (5.05, 4, 0), (5.7, 4, .5))):
        for i in range(m * 2):
            a = pi * (i + .5) / m + (sh - .25) * .5 * (1 if i % 2 else -1)
            with s.on(a, y, .015, rng.uniform(0, 1)):
                if (i + j) % 2:
                    badge(star(5, .29, .12), .05, "ffe3da ffffff")
                else:
                    ball((.1, .1, .04), GOLD, n=7, k=4)
    ribbon = "0b5a34 149a50 4fe08a c4ffd6"
    for i in range(4):
        a = pi * i / 2
        path = [(a, 1.62), (a, 2.4), (a, 3.4), (a, 4.4), (a, 5.4), (a, 6.3)]
        s.line(path, lambda t: .34 if 0 < t < 1 else 0, GOLD, .035, .07, 4, 12, dense=2)
        s.line(path, lambda t: .25 if 0 < t < 1 else 0, ribbon, .07, .08, 5, 12, dense=2)
    s.band(4.05, .075, GOLD, .34)
    s.band(4.05, .1, ribbon, .25, lift=.04)
    # Star clasp and the great bow.
    with s.on(0, 4.05, .16):
        prism(star(8, .66, .46), .13, GOLD, .08)
        with group("Glow"), at((0, 0, .13)):
            prism(star(5, .4, .18), .09, "ffb52a fff0a0 ffffff", .06, dome=.06)
    with at((0, 6.36, .1)):
        # Rear loops stand up, the front pair spreads wide with a dark fold inside.
        for k in (-1, 1):
            for x, y, z, w, h, q, r in ((.5, .78, -.3, .66, .4, .95, 0), (1.02, .34, .1, .98, .58, .16, .2)):
                with at((k * x, y, z), rz=k * q, ry=k * r):
                    ball((w, h, .36), ribbon, n=14, k=8, tint=lambda t, a: shade(ribbon, .12 + .85 * t))
                    if r:
                        ball((w * .56, h * .5, .16), "04301c 0b5a34", (k * .2, 0, .26), n=11, k=6)
                        for j in (-1, 1):
                            tube([(-k * w * .72, 0, .2), (-k * w * .3, j * h * .42, .33), (k * w * .3, j * h * .74, .27), (k * w * .86, j * h * .3, .16)], .05, GOLD, n=5, steps=6)
        ball((.34, .36, .34), GOLD, (0, .2, .22), n=11, k=7)
        for k in (-1, 1):
            tube([(k * .1, .05, .35), (k * .5, -.1, .98), (k * .74, -.6, 1.5), (k * .72, -1.15, 1.78), (k * 1.05, -1.6, 1.85)], lambda t: .16 + .13 * t if 0 < t < 1 else 0, ribbon, .06, 6, 9, lambda t: (0, .6, .8))
    # Snow drifts.
    snow = "94bdf2 dcefff ffffff"
    with group("Mossy1"):
        boulder((0, .42, 0), (3.95, .95, 3.55), snow, 3, 18, 7, .09, 80)
        ball((2.3, .75, 2.2), snow, (0, 1.05, 0), n=18, k=7)
    with group("Mossy2"):
        for x, z, k in ((-3.0, 1.5, .95), (3.05, 1.4, 1.0), (-1.5, 2.95, .75), (1.7, 2.95, .72), (0, -2.6, 1.3)):
            ball((k, k * .62, k * .9), snow, (x, .4, z), n=12, k=7)
    # Candy canes.
    for g, x, z, k, rz in (("Mossy3", -3.05, -.35, 1, .2), ("Mossy4", 3.0, -.45, .88, -.22), ("Mossy4", 2.35, .35, .55, .12)):
        with group(g), at((x, .5, z), rz=rz, s=(k * (1 if x < 0 else -1), k, k)):
            def hook(t):
                if t < .62:
                    return (0, 5.6 * t, 0)
                u = pi * 1.05 * (t - .62) / .38
                return (-.72 + .72 * cos(u), 3.47 + .72 * sin(u), 0)
            cane(hook, .27, ("ffdfe0 ffffff ffffff", "9c0f28 e8203c ff7a80"), 13)
    # Small presents.
    for g, p, k, q, pal, tie in (("Mossy5", (-2.75, .55, 1.85), 1.2, .4, "0a4f9c 1f8fe8 8fdcff", "ffe3da ffffff"), ("Mossy6", (2.8, .52, 1.95), 1.05, -.45, "5a1c9c 9a4de8 d8aaff", GOLD)):
        with group(g), at(p, ry=q, s=k):
            box((0, .42, 0), (1.0, .84, 1.0), pal, .06)
            box((0, .84, 0), (1.12, .2, 1.12), pal, .05)
            for w, d in ((.24, 1.16), (1.16, .24)):
                box((0, .48, 0), (w, .97, d), tie, .03)
            for r in (.6, -.6, pi - .6, pi + .6):
                with at((0, 1.02, 0), ry=r), at((.24, .08, 0), rz=.35):
                    ball((.27, .12, .15), tie, n=8, k=5)
    with group("Mossy7"):
        bauble((-1.15, 1.02, 2.95), .47, "8a5a0a f0a820 fff0a0", .3)
        bauble((-.2, .82, 3.35), .4, "0a5aa8 2fb0ff d0f6ff", -.2)
        bauble((1.1, .98, 3.0), .45, "a01030 ff3f58 ffd0d0", -.35)
        for k in (-1, 1):
            with at((k * .16 + .38, .95, 3.02), rz=-k * .95 - .1, rx=.5):
                leaf(.85, .3, "0b5a34 1faa58 90f0a8", .07, .16, 6, 6)
        for x, y in ((.3, 1.0), (.52, 1.04), (.4, 1.2)):
            ball(.13, "a01030 ff3f58 ffd0d0", (x, y, 3.2), n=8, k=5)
    # Fairy lights along the drift.
    with group("Pad"):
        wire = lambda t: (3.75 * sin(-1.35 + 2.7 * t), .82 - .16 * abs(sin(9 * pi * t)), 3.42 * cos(-1.35 + 2.7 * t))
        tube(wire, .04, "0b3a2a 1c6a48", n=5, steps=40)
    with group("Ice"):
        for i in range(10):
            p = V(wire((i + .5) / 10))
            ball((.11, .17, .11), ("ffb01f fff0a0", "ff2f48 ffb0b0", "1fd06a c0ffd0", "1f9aff c0ecff")[i % 4], p - V((0, .12, -.04)), n=7, k=5)


def power():
    s = Shell(4.15, 2.3, 1.72, .15)
    prism_pal = "4a10d0 1f6aff 12cff0 5affc0 fff07a ff8ad8 fff0ff"

    def cut(t, a):
        j = round(t * 8)
        return s.pt(a + (pi / 10 if j % 2 else 0), s.cy - s.h * cos(pi * t))
    grid(8, 10, cut, lambda t, a: shade(prism_pal, .03 + .9 * t + .1 * sin(2 * a + 5 * t)), 8)
    # Gold cage bars meet in jewelled caps.
    for y, k in ((6.3, 1), (2.0, -1)):
        with at((0, y, 0), rx=0 if k > 0 else pi):
            lathe([(.78, -.12), (.86, .02), (.6, .2), (.34, .3), (.26, .55), (.38, .66), (.16, .82)], GOLD, 14, 30)
    with group("Glow"):
        with s.on(0, 4.15, .1):
            prism(star(4, 1.0, .24), .1, "8af4ff ffffff", .1, dome=.14, ang=15)
            with at(rz=pi / 4):
                prism(star(4, .58, .2), .08, "fff0a0 ffffff", .08, dome=.1, ang=15)
        ball((.24, .4, .24), "27e0f0 e8ffff", (0, 7.35, 0), n=6, k=4, ang=15)
        for i in range(5):
            a = 2 * pi * (i + .5) / 5
            s.line([(a, 2.6), (a, 3.4), (a, 4.4), (a, 5.7)], lambda t: .05 * sin(pi * t) ** .5, "8af4ff ffffff", .02, .05, 4, 8)
    # Eight point star frame. Its bounds are symmetric, so it can turn in place.
    with group("SpinZ1"), at((0, 4.15, 0)):
        outer, inner = [], []
        for i in range(16):
            a = pi * i / 8
            r = (3.85, 2.62, 3.05, 2.62)[i % 4]
            q = (2.62, 2.28, 2.5, 2.28)[i % 4]
            outer.append((r * sin(a), r * cos(a)))
            inner.append((q * sin(a), q * cos(a)))
        rim(outer, inner, .34, "a04a08 f59a1c ffc83c ffe98a")
        circle(2.36, .1, "fff0b8 ffffff", steps=32)
        # Needle rays fill the eight notches.
        for i in range(8):
            a = pi * (i + .5) / 4
            with at(rz=-a):
                for q, l, w in ((-.13, .62, .1), (.13, .62, .1), (0, 1.0, .13)):
                    with at((0, 2.5, -.02), rz=q):
                        prism([(-w, 0), (w, 0), (0, l)], .09, GOLD, .04)
                ball((.13, .13, .1), "ff4fb0 ffd0ee", (0, 2.72, .24), n=7, k=5)
        for i in range(8):
            a = pi * i / 4
            r = 2.98 if i % 2 == 0 else 2.72
            with at((r * sin(a), r * cos(a), .27), rz=-a):
                k = 1 if i % 2 == 0 else .72
                prism([(0, -.32 * k), (.2 * k, 0), (0, .5 * k), (-.2 * k, 0)], .1, "0a6ad8 27c8ff e0ffff" if i % 2 == 0 else "b0148a ff5fc8 ffe0f6", .07, dome=.08, ang=15)
            with at(((r + (1.02 if i % 2 == 0 else .42)) * sin(a), (r + (1.02 if i % 2 == 0 else .42)) * cos(a), 0)):
                ball(.15 if i % 2 == 0 else .12, "fff0b8 ffffff", n=8, k=5)
    # Orbiting satellites.
    with group("SpinY2"), at((0, 4.15, 0)):
        for i in range(6):
            a = pi * i / 3
            with at((2.5 * sin(a), .55 * (1 if i % 2 else -1), 2.5 * cos(a)), ry=a):
                crystal((0, -.26, 0), .52, .17, "2f7dff 8affff ffffff" if i % 2 else "e0389c ffb0e8 ffffff", n=4, tip=1)
    # Royal dais with rising light shards.
    royal = "0c1450 1f34a8 3f78f0 a8dcff"
    with group("Mossy1"):
        lathe([(3.85, 0), (3.95, .12), (3.95, .42), (3.7, .56)], royal, 8, 20)
        ring(.5, 3.72, .09, GOLD, steps=36, n=5)
    with group("Mossy2"):
        lathe([(2.95, .5), (3.0, .6), (2.9, .92), (2.5, 1.02)], "e8dcc8 fffaf0 ffffff", 16, 24)
    with group("Mossy3"):
        lathe([(2.0, .95), (2.05, 1.05), (1.75, 1.2), (1.05, 1.3), (.75, 1.45), (.9, 1.55), (.7, 1.62)], "d9780e ffb52a ffe27a fff8d0", 18, 30)
    for i, q in enumerate((.0, .75, 1.5, 2.3, pi, -2.3, -1.5, -.75)):
        with group("Mossy" + str(4 + i % 4)), at((3.35 * sin(q), .5, 3.3 * cos(q)), ry=q):
            h = .55 + .5 * (1 - cos(q)) / 2 * 2.2
            lathe([(.42, 0), (.44, .12), (.3, .24)], GOLD, 8, 30)
            crystal((0, .1, 0), h + .35, .27, "2f7dff 27e0f0 c8ffff ffffff" if i % 2 else "7a1ae0 d85cff ffd0ff ffffff", 0, .1, n=6)
    with group("Ice"):
        ring(1.06, 2.42, .07, "27c8ff d8ffff", steps=32)
        for i in range(8):
            q = pi * i / 4 + pi / 8
            with at((3.68 * sin(q), .28, 3.68 * cos(q)), ry=q):
                prism([(0, -.15), (.42, 0), (0, .15), (-.42, 0)], .1, "27c8ff d8ffff", .04)


# Anomaly stones --------------------------------------------------------------
def mawbloom():
    """Jungle: a stone idol overgrown by a carnivorous bloom."""
    s = Shell(3.55, 2.3, 2.05, .08)
    stone = "2c3a36 58705f 96ab87 d9e2b8"
    moss = "1c5a2c 4fa436 a8e05a"

    def paint(t, a):
        n = noise.noise(V((2.4 * sin(a), 5 * t, 2.4 * cos(a))))
        return shade(stone, .1 + .75 * t + .35 * n).lerp(shade(moss, .5 + n), max(0, min(1, (t - .72 + .3 * n) * 7)))
    s.draw(paint, 24, 34, lambda t, a: .05 * noise.noise(V((3 * sin(a), 7 * t, 3 * cos(a)))))
    # Heavy carved face with ember eyes.
    with s.on(0, 3.5, 0):
        for k in (-1, 1):
            tube([(k * .14, .62, .3), (k * .6, .8, .3), (k * 1.15, .66, .02), (k * 1.5, .2, -.42)], lambda t: .25 * sin(pi * min(1, t + .12)) ** .5 if 0 < t < 1 else 0, stone, .24, 7)
            with at((k * .66, .24, .1), ry=k * .3):
                prism([(.52 * sin(a), .3 * cos(a)) for a in (2 * pi * i / 14 for i in range(14))][::-1], .1, "101c18 22352c", .05)
                with group("Glow"):
                    tube([(-.36, .02, .12), (0, -.13, .15), (.36, .02, .12)], lambda t: .13 * sin(pi * t) ** .5, "c4f01a f2ff9a", .06, 6, 9)
            circle(.24, .075, "58705f a8bb94", (k * 1.12, -.52, -.16), 5, 13)
        prism([(-.17, .55), (.17, .55), (.36, -.32), (0, -.46), (-.36, -.32)], .42, stone, .12)
        prism([(1.0 * sin(a), -.98 + .3 * cos(a)) for a in (2 * pi * i / 16 for i in range(16))][::-1], .01, "101c18", .005) if False else None
        with at((0, -.98, .08)):
            prism(rect(.82, .3, .14), .2, "58705f 96ab87 c5d3a4", .1)
            prism(rect(.64, .17, .06), .25, "101c18 22352c", .02)
            for i in range(4):
                box(((i - 1.5) * .3, 0, .24), (.24, .28, .1), "96ab87 d9e2b8", .03)
    # Bloom: toothed petals around a glowing throat, turned to the viewer.
    petal = "4a0a52 a8146e f0308c ff7ab0 ffd0c0"
    ivory = "f0c890 fffbe8"
    with at((0, 5.55, .25), rx=.5):
        ball((1.25, .55, 1.25), "1c5a2c 3f9a3a 8cdc58", (0, 0, 0), n=16, k=6)
        for i in range(7):
            a = 2 * pi * (i + .5) / 7
            with at((0, .1, 0), ry=a), at((0, 0, .55), rx=.92 if abs(a - pi) > .9 else .5):
                l, w = 2.15, .82
                tube(lambda t: (0, l * t, -.55 * sin(pi * t * .9) + .25 * t), lambda t: w * max(0, sin(pi * t ** .75)) ** .7, petal, .13, 7, 10,
                     tint=lambda t, a: shade(petal, .1 + .8 * t + .1 * sin(a)))
                for u, y in ((.42, .3), (.62, .55), (.8, .85)):
                    for k in (-1, 1):
                        x = w * sin(pi * u ** .75) ** .7
                        crystal((k * x * .9, l * u, -.55 * sin(pi * u * .9) + .25 * u), .36, .085, ivory, -k * y * .9, -.35, n=5)
                crystal((0, l * .95, -.1), .42, .1, ivory, 0, -.4, n=5)
                for u, x in ((.3, .2), (.45, -.26), (.6, .12)):
                    ball((.12, .15, .05), "ffb0c8 fff0d8", (x, l * u, -.55 * sin(pi * u * .9) + .25 * u - .14), n=7, k=4)
        with group("Glow"):
            ball((.72, .42, .72), "8fe01a e6ff4a fbffc8", (0, .42, 0), n=16, k=6)
            for i in range(5):
                a = 2 * pi * i / 5
                tube([(.3 * sin(a), .6, .3 * cos(a)), (.42 * sin(a + .4), 1.1, .42 * cos(a + .4)), (.62 * sin(a + .5), 1.42, .62 * cos(a + .5))], .05, "e6ff4a fbffc8", n=5, steps=6)
                ball(.12, "e6ff4a ffffff", (.62 * sin(a + .5), 1.46, .62 * cos(a + .5)), n=7, k=5)
        ring(.5, .82, .16, "6a0c4c c81e7a ff6aa8", n=6, steps=22)
    # Creepers bite into the stone.
    vine = "14482a 2f8a3a 86d255"
    for pts in ([(-.5, 5.5), (-.95, 4.9), (-1.15, 4.0), (-.95, 3.2), (-1.2, 2.3)], [(.55, 5.45), (1.05, 5.0), (1.35, 4.2), (1.15, 3.3), (1.45, 2.4)], [(2.6, 5.4), (2.2, 4.4), (2.7, 3.4), (2.3, 2.4)]):
        s.line(pts, lambda t: .16 - .08 * t if 0 < t < 1 else 0, vine, .06, .13, 6)
        for j, (a, y) in enumerate(pts[1:]):
            with s.on(a, y, .12, .9 * (1 if j % 2 else -1)):
                leaf(.62, .22, "1c7a34 5cc845 c8f58a", .06, .16, 5, 5)
    # Snapping traps on stalks sway beside the idol.
    for k, h, g in ((-1, 3.6, "Lotus1"), (1, 2.8, "Lotus2")):
        with group(g):
            tube([(k * 2.5, .6, .7), (k * 3.3, 1.2, .8), (k * 3.35, h * .7, .7), (k * 3.0, h, .95)], lambda t: .2 - .06 * t if 0 < t < 1 else 0, vine, n=7, steps=10)
            with at((k * 3.0, h + .15, 1.0), ry=-k * .3, rx=.25):
                for q in (-1, 1):
                    with at(rx=-q * .52):
                        ball((.74, .24, .86), petal if q > 0 else "2f8a3a 86d255", (0, q * .16, .62), n=12, k=6)
                        ball((.6, .1, .7), "ff5fa0 ffb0b8", (0, -q * .04 + q * .05, .66), n=10, k=5)
                        for i in range(5):
                            b = (i - 2) * .55
                            crystal((.68 * sin(b), 0, .64 + .78 * cos(b)), .34, .07, ivory, 0, 0 if q < 0 else pi, n=4)
    # Overgrown ruin.
    with group("Mossy1"):
        for w, y, h, r in ((7.2, .32, .64, .06), ):
            box((0, y, 0), (w, h, 6.4), stone, .12, ry=r, corner=.5)
        for x, z, w, q in ((-2.2, 3.05, 1.5, .1), (.2, 3.2, 1.7, -.04), (2.4, 3.0, 1.4, -.12)):
            box((x, .4, z), (w, .56, .5), "58705f 96ab87 c5d3a4", .08, ry=q)
    with group("Mossy2"):
        box((0, .92, -.05), (5.3, .6, 4.7), "3b4d45 71896f b2c29a", .12, ry=-.05, corner=.4)
        for x, z, k, sd in ((-2.5, 2.0, .62, 3), (2.55, 1.9, .55, 5), (-3.0, -1.6, 1.0, 7), (3.0, -1.7, 1.1, 9)):
            boulder((x, .75, z), (k, k * .8, k), stone, sd, 9, 6, .2, tint=lambda t, a: shade(moss, t) if t > .6 else shade(stone, t))
    with group("Mossy3"):
        for x, z, m, l in ((-1.75, 2.75, 6, 1.0), (3.1, 2.5, 6, 1.15), (-3.3, .6, 5, 1.2)):
            for i in range(m):
                with at((x, .75, z), ry=2 * pi * i / m + x), at(rx=.85):
                    leaf(l, .2, "125a34 36a844 b8f070", .06, -.25, 5, 6)
    with group("Ice"):
        for x, y, z, r in ((1.5, .68, 3.1, .34), (1.95, .64, 3.3, .22), (-2.95, .66, 2.75, .3), (-.6, .66, 3.35, .22)):
            ball((r, r * .55, r), "7ad81a e0ff6a", (x, y + r * 1.1, z), n=10, k=5)
    with group("Mossy3"):
        for x, y, z, r in ((1.5, .68, 3.1, .34), (1.95, .64, 3.3, .22), (-2.95, .66, 2.75, .3), (-.6, .66, 3.35, .22)):
            with at((x, y, z)):
                lathe([(r * .4, -.1), (r * .28, r * 1.1)], "d8c8a0 fff8e0", 7)


def wellspring():
    """Oasis: a lamp shaped geode that keeps a spring inside."""
    s = Shell(3.75, 1.95, 2.35, .02)
    crust = "6a2f1c b06535 e79c58 ffd595"
    aqua = "046a9c 0cb8d4 6ff0e4 e4fff8"
    off = V((3.3, 8.1, 1.2))
    edge = lambda a: .58 + .07 * abs(sin(a)) + (.05 if round(a / (2 * pi) * 28) % 2 else -.03)

    def band(t, a):
        f = (t * 6.5 + .16 * sin(4 * a)) % 1
        return shade(crust, .08 + .85 * t + .18 * noise.noise(V((3 * sin(a), 5 * t, 3 * cos(a))))).lerp(shade("0f9aa0", 0), .5 if f > .8 and t < .5 else 0)
    hollow(s, (0, .08, 1), edge, .7, band, lambda u, a: shade("8ffff0 18c0d0 0a6fa8 0d4a86 fff4dc", u), 28, 4, 9, .16,
           lambda d: .16 * noise.noise(d * 2.4 + off) + .05 * noise.noise(d * 6 + off), 30)
    # Agate lip, crystal teeth and the captive spring.
    for r, w, pal in ((1.52, .1, "fff0d0 ffffff"), (1.68, .07, "0f9aa0 4fe8dc"), (1.82, .07, GOLD)):
        pts = []
        for i in range(24):
            a = 2 * pi * i / 24
            x, y = r * 1.02 * sin(a), 3.85 + r * .92 * cos(a)
            pts.append((asinq(x / max(.2, s.rad(y))), y))
        s.line(pts, w, pal, .09, loop=True, n=5, dense=1)
    for i in range(13):
        a = 2 * pi * i / 13
        with at((1.28 * sin(a), 3.85 + 1.18 * cos(a), 1.12), rz=-a), at(rx=pi / 2 + .75):
            crystal((0, -.25, 0), .8 + .28 * (i % 3), .2, "0a7fc0 1fd8e0 c0fff4 ffffff", .1 * (i % 2), 0, n=5)
    with group("Glow"):
        tube([(0, 2.95, .55), (.22, 3.35, .75), (-.16, 3.8, .8), (.14, 4.25, .75), (0, 4.6, .6)], lambda t: .52 - .36 * t if 0 < t < 1 else 0, aqua, n=9, steps=14)
        ball((.95, .13, .62), aqua, (0, 2.98, .75), n=14, k=5)
        for x, y, z, r in ((-.55, 3.75, 1.1, .11), (.55, 4.15, 1.05, .13), (.42, 3.5, 1.2, .08), (-.4, 4.4, 1.0, .09)):
            ball((r, r * 1.25, r), "1fd8e0 ffffff", (x, y, z), n=7, k=5)
    # Spout, handle, foot and lid make the lamp.
    tube([(1.6, 3.1, 0), (2.5, 3.0, 0), (3.1, 3.5, 0), (3.3, 4.3, 0), (3.75, 4.75, 0)], lambda t: .85 - .5 * t if 0 < t < 1 else 0, crust, n=11, steps=14, flow=.3)
    with at((3.72, 4.74, 0), rz=-.75):
        lathe([(.36, -.16), (.5, .1), (.55, .22), (.42, .26)], GOLD, 14)
        ball((.4, .1, .4), aqua, (0, .22, 0), n=10, k=4)
    tube([(-1.9, 4.5, 0), (-2.8, 4.95, 0), (-3.5, 4.4, 0), (-3.4, 3.4, 0), (-2.7, 2.75, 0), (-2.0, 2.95, 0)], .2, GOLD, n=8, steps=18)
    ball((.3, .34, .3), GOLD, (-3.05, 5.05, 0), n=9, k=6)
    ball((.19, .22, .19), "0a7fc0 7ff4f0", (-3.05, 5.42, 0), n=8, k=5)
    with at((0, 5.45, 0)):
        lathe([(1.3, -.12), (1.36, .05), (1.2, .18), (.95, .5), (.5, .8), (.24, .95), (.2, 1.15), (.36, 1.28), (.34, 1.42)], "8a3f10 e08a22 ffc84a fff2b0", 18, 30)
        for i in range(8):
            a = 2 * pi * i / 8
            ball((.14, .14, .1), "0a7fc0 7ff4f0" if i % 2 else "a01a50 ff6a9c", (1.24 * sin(a), .12, 1.24 * cos(a)), n=7, k=5)
        with group("Glow"):
            ball((.3, .46, .3), "0cb8d4 e4fff8", (0, 1.72, 0), taper=.45, n=9, k=7)
    s.band(2.35, .1, GOLD, wave=.05, freq=10)
    with group("Mossy1"):
        with at((0, .95, 0)):
            lathe([(1.7, -.3), (1.75, -.12), (1.2, .1), (.8, .45), (1.05, .8), (1.5, 1.05)], "8a3f10 e08a22 ffc84a fff2b0", 18, 30)
    # Dune, pool and palm.
    sand = "b06535 efae68 ffdc9c fff4cc"
    with group("Mossy2"):
        boulder((0, .25, 0), (4.0, .62, 3.65), sand, 4, 20, 7, .1, 70)
        for x, z, k, sd in ((-3.1, 1.6, .85, 1), (-1.9, 2.9, .6, 2), (.3, 3.4, .42, 3), (3.5, -.9, .8, 4)):
            boulder((x, .35, z), (k, k * .75, k * .9), crust, sd, 9, 6, .2)
    with group("Pad"):
        with at((2.75, .62, 1.75)):
            lathe([(1.25, -.4), (1.32, .0), (1.12, .16), (.98, .02)], "0f7f86 2fc8c0 c8fff0", 18, 30)
            ball((1.04, .1, 1.04), aqua, (0, .04, 0), n=16, k=4)
        tube([(3.86, 4.92, .02), (4.02, 4.6, .3), (3.7, 2.8, 1.1), (3.2, .7, 1.7)], lambda t: .2 + .14 * t if 0 < t < 1 else 0, "18b4e0 9ff6ff ffffff", .13, 7, 12, lambda t: (.3, 0, 1))
        for x, z, r in ((3.2, 1.75, .34), (2.95, 2.1, .2), (3.5, 2.05, .2)):
            ball((r, r * .4, r), "9ff6ff ffffff", (x, .72, z), n=8, k=4)
    with group("Lotus"):
        with at((-2.75, .5, -1.6)):
            trunk = lambda t: (-.75 * sin(1.3 * t), 5.6 * t, 0)
            marks = [(0, 0)] + [(i / 9 + u / 9 * .98, u) for i in range(9) for u in (0, 1)] + [(1, 0)]
            rows(marks, 8, lambda q, a: V(trunk(q[0])) + V((sin(a), 0, cos(a))) * ((.24 + .09 * q[1] - .06 * q[0]) if 0 < q[0] < 1 else 0), lambda q, a: shade("5a2f1a 9c5f2c d89a50", .2 + .6 * q[1] + .2 * cos(a)), 40)
            with at(trunk(1)):
                for i in range(8):
                    with at(ry=2 * pi * i / 8 + .2), at(rx=.75):
                        tube(lambda t: (0, 1.95 * t, -.9 * t * t), lambda t: .34 * max(0, sin(pi * t ** .7)) ** .7, "0b6a50 2fb868 b8f07a", .07, 5, 8, lambda t: (0, .2, 1))
                for a in (.3, 2.2, 4.4):
                    ball(.2, "a04a10 f09a30 ffd890", (.26 * sin(a), -.18, .26 * cos(a)), n=7, k=5)
    with group("Ice"):
        for x, z, h, q in ((-2.45, 2.4, 1.25, .25), (-2.05, 2.55, .8, -.15), (-2.85, 2.25, .75, .6), (1.35, 3.0, .7, -.2)):
            crystal((x, .45, z), h, .22, "0a7fc0 1fd8e0 c0fff4", q, .12, n=6)


def asinq(v):
    return atan2(v, sqrt(max(1e-6, 1 - min(1, abs(v)) ** 2))) if abs(v) < 1 else (pi / 2 if v > 0 else -pi / 2)


def lullaby():
    """Plush World: a music box with a sleeping plush on its turntable."""
    s = Shell(4.05, 2.2, 1.85, .1)
    cream = "e0b48c ffe2c0 fff4e2 ffffff"
    night = "3b2a8c 6a4fd0 a78cf5 dccfff"
    marks = [0, .06, .14, .22, .3, .38, .44, .44, .5, .58, .66, .74, .82, .9, .96, 1]

    def body(q, a):
        i, t = q
        y = s.cy - s.h * cos(pi * t)
        return s.pt(a, y, (.06 * abs(sin(4 * a)) ** .5 + .05) if i < 7 and 0 < i else 0)
    rows(list(enumerate(marks)), 28, body, lambda q, a: shade(night, .1 + 1.5 * q[1]) if q[0] < 7 else shade(cream, .15 + .9 * q[1]), 70)
    s.band(3.62, .12, GOLD, .1, .04, 12)
    for a, y, r in ((-.75, 3.0, .2), (.8, 2.95, .2), (1.6, 3.1, .22), (-1.6, 3.0, .22), (2.5, 2.9, .2), (-2.5, 3.0, .2), (-1.15, 2.45, .16), (1.2, 2.5, .16)):
        with s.on(a, y, .1, a):
            badge(star(5, r, r * .45), .05, "ffd45a fffbd8", .03)
    # Sleeping face.
    for k in (-1, 1):
        s.line([(k * .62, 4.62), (k * .43, 4.44), (k * .24, 4.6)], .06, "4a2a5a 6a3a70", .04, n=5)
        for q in (.3, .43, .56):
            s.line([(k * q, 4.47), (k * (q + .04), 4.36), (k * (q + .08), 4.3)], .035, "4a2a5a 6a3a70", .04, n=4, steps=3, dense=1)
        with s.on(k * .72, 4.22, .02):
            ball((.24, .17, .07), "ff7fa8 ffb8cc", n=10, k=5)
    s.line([(-.13, 4.22), (0, 4.12), (.13, 4.22)], .05, "4a2a5a 6a3a70", .04, n=5)
    s.stud(0, 4.36, .1, "ff6f9c ffc0d0", 8, 5)
    # Arms hold a glowing star.
    for k in (-1, 1):
        with s.on(k * .78, 3.5, .2, k * 1.05):
            ball((.33, .72, .32), cream, n=11, k=7)
    with s.on(0, 3.42, .52):
        with group("Glow"):
            prism(star(5, .66, .34), .17, "ffb01f ffe36a fffbd8", .14, dome=.08)
    # Nightcap with a pompon.
    with at((0, 5.35, 0)):
        ring(0, 1.42, .28, "e6d8ff ffffff", .24, .03, 9, 7, 26)
        cap = lambda t: (1.75 * t ** 1.7, .1 + 2.3 * sin(pi * .62 * t) - .55 * t ** 3, .25 * t)
        tube(cap, lambda t: 1.35 * (1 - t) ** .8 + .12 if t < 1 else 0, night, n=16, steps=14, flow=.3,
             tint=lambda t, a: shade(night, .2 + .6 * t + .18 * sin(a)))
        ball(.38, "ffd98a fff6d0 ffffff", V(cap(1)) + V((.08, -.12, 0)), n=11, k=7)
        for a, t in ((.2, .2), (-.5, .33), (.75, .36), (0, .52)):
            c = V(cap(t))
            r = 1.35 * (1 - t) ** .8 + .14
            with at(c + V((r * sin(a), .1, r * cos(a))), ry=a, rx=-.45, rz=a):
                badge(star(5, .22, .1), .05, "ffd45a fffbd8", .03)
    # Turntable and a winding key that keeps turning.
    with group("SpinY1"), at((0, 1.78, 0)):
        lathe([(1.95, -.14), (2.02, 0), (1.95, .1), (1.5, .16), (1.2, .1)], GOLD, 26, 30)
        for i in range(12):
            a = pi * i / 6
            ball((.14, .1, .14), "ff7fb4 ffd8e8" if i % 2 else "4fd0e0 d8ffff", (1.75 * sin(a), .14, 1.75 * cos(a)), n=6, k=4)
    with group("SpinZ1"), at((0, .92, 3.05)):
        prism(disc(.24, 12), .34, GOLD, .06)
        for k in (-1, 1):
            with at((k * .74, 0, .16), rz=k * pi / 2):
                circle(.46, .15, GOLD, n=7, steps=18)
                ball((.16, .2, .1), "ff5f9c ffd0e0", (0, 0, 0), n=8, k=5)
            box((k * .24, 0, .16), (.3, .26, .22), GOLD, .05)
    # Cushioned box with gold piping and an open mirrored lid.
    teal = "0a5a78 1590a8 58d4d0 c4fff0"
    with group("Mossy1"):
        ball((3.55, .82, 2.55), teal, (0, .88, 0), n=36, k=10, power=.34)
        for y in (.24, 1.52):
            f = lambda v: abs(v) ** .34 * (1 if v > 0 else -1)
            w = .95
            tube(lambda t: (3.55 * w * f(sin(2 * pi * t)), y, 2.55 * w * f(cos(2 * pi * t))), .1, GOLD, n=5, steps=36, loop=True, normal=lambda t: (0, 1, 0))
        for k in (-1, 1):
            for x, r in ((1.75, .42), (2.75, .3)):
                with at((k * x, .88, 2.52), rz=k * .2):
                    prism(star(5, r, r * .48), .1, "ffd45a fffbd8", .06, dome=.04)
        with at((0, .92, 2.52)):
            prism(disc(.62, 18), .1, GOLD, .06)
    with group("Mossy2"), at((0, 1.55, -2.25), rx=-.2):
        ball((3.3, 2.15, .36), "4a2a9c 7d58dc b89cff e8dcff", (0, 2.1, 0), n=34, k=12, power=.4)
        with at((0, 2.1, .34)):
            for w, h, pal, d in ((2.75, 1.7, GOLD, .12), (2.5, 1.46, "4a9ce0 a8e4ff f4ffff", .18)):
                prism([(w * abs(sin(a)) ** .5 * (1 if sin(a) > 0 else -1), h * abs(cos(a)) ** .5 * (1 if cos(a) > 0 else -1)) for a in (2 * pi * (i + .5) / 28 for i in range(28))][::-1], d, pal, .06)
            for x, y, l in ((-1.9, .55, .9), (-1.55, .45, .6), (1.95, -.3, .7)):
                box((x, y, .19), (.13, l, .04), "ffffff", .01, rz=-.6)
    for k in (-1, 1):
        with group("Mossy1"):
            ball(.42, "ff6f9c ffb0c8 ffe4ec", (k * 3.1, .3, 2.1), n=10, k=6)
    # Notes drift up from the box.
    for g, items in (("Lotus1", ((-3.1, 3.2, 1.1, .8, 0, "ff5f9c ffc0d8"), (-3.5, 5.0, .4, .62, 1, "3fc8e0 d0ffff"))), ("Lotus2", ((3.15, 3.6, 1.0, .72, 1, "ffb52a fff0a8"), (3.5, 5.3, .3, .8, 0, "9a6cf5 e6d8ff")))):
        with group(g):
            for x, y, z, k, twin, pal in items:
                with at((x, y, z), s=k, rz=-.12):
                    for q in (0, .72)[:1 + twin]:
                        ball((.3, .22, .16), pal, (q, 0, 0), n=9, k=5, rz=.4)
                        box((q + .24, .6, 0), (.1, 1.2, .1), pal, .02)
                    if twin:
                        box((.6, 1.16, 0), (.82, .2, .11), pal, .03, rz=.12)
                    else:
                        prism([(.0, .3), (.42, -.12), (.3, -.42), (.24, -.1), (0, 0)], .06, pal, .02) if False else tube([(.24, 1.18, 0), (.5, .9, 0), (.56, .55, 0)], lambda t: .13 * (1 - t) if t > 0 else 0, pal, .06, 5, 6)


def sarcophagus():
    """Cursed: a chained cocoon inside an upright sarcophagus."""
    s = Shell(3.6, 2.15, 1.72, .12)
    linen = "3a2830 84685c cbb08c f2e2bc"
    # Each bandage turn overlaps the one below it.
    turns = 11
    marks = [(0, 0)] + [((i + u) / turns, u) for i in range(turns) for u in (.02, .98)][1:-1] + [(1, 0)]

    def wrap(q, a):
        t, u = q
        w = .045 * sin(2 * a + 1.7 * int(t * turns)) * (1 if 0 < t < 1 else 0)
        y = s.cy - s.h * cos(pi * min(.985, max(.015, t + w))) if 0 < t < 1 else s.cy - s.h * cos(pi * t)
        return s.pt(a, y, .13 * (1 - u) if 0 < t < 1 else 0)
    rows(marks, 28, wrap, lambda q, a: shade(linen, .2 + .5 * q[0] + .32 * (1 - q[1]) + .07 * sin(3 * a + 40 * q[0])), 38)
    for pts in ([(-1.5, 5.0), (-.6, 4.5), (.2, 3.4), (1.1, 2.6)], [(1.6, 5.1), (.9, 4.9), (.1, 5.2), (-.7, 5.45)], [(-1.6, 2.6), (-.8, 2.2), (0, 2.3), (.9, 2.0)]):
        s.line(pts, lambda t: .2 if 0 < t < 1 else 0, linen, .14, .07, 5, 10)
    # Something looks out through a gap in the wrappings.
    with s.on(0, 4.3, .1):
        prism([(.92 * sin(a) , .34 * cos(a) * abs(cos(a)) ** .3) for a in (2 * pi * i / 18 for i in range(18))][::-1], .1, "12040c 2a0814", .05)
        with group("Glow"):
            for k in (-1, 1):
                with at((k * .36, 0, .1), rz=k * .22):
                    prism([(.24 * sin(a), .13 * cos(a)) for a in (2 * pi * i / 10 for i in range(10))][::-1], .07, "ff1030 ff6a4a ffe0a0", .04, dome=.05)
    # Chains cross over the cocoon and meet in a padlock.
    iron = "1e1a2c 4d4a66 9490b0 dcd8f0"
    for k in (-1, 1):
        for pts in ([(k * 1.95, 5.1), (k * 1.2, 4.6), (k * .55, 3.75), (0, 3.15)], [(k * 1.95, 2.0), (k * 1.2, 2.15), (k * .5, 2.6), (0, 3.0)]):
            chain([s.pt(a, y, .3) for a, y in pts], .4, iron)
    with s.on(0, 3.0, .5):
        circle(.3, .085, iron, (0, .36, 0), 6, 14)
        prism([(-.52, .3), (.52, .3), (.58, -.1), (.34, -.5), (0, -.66), (-.34, -.5), (-.58, -.1)][::-1], .2, "6a2c10 c8741c ffc84a fff0a8", .1)
        with group("Glow"):
            ball((.13, .13, .06), "ff1030 ffb0a0", (0, .02, .2), n=8, k=4)
            prism([(-.05, .1), (.05, .1), (.1, -.26), (-.1, -.26)], .05, "ff1030 ff6a4a", .02) if False else box((0, -.18, .2), (.1, .3, .08), "ff1030 ff6a4a", .02)
    # Sarcophagus tray, ribbed frame and hooded mask.
    ebony = "0c0612 26122a 4c2448 7e4a6c"
    shape = [(0, 7.35), (.75, 7.2), (1.2, 6.7), (1.32, 6.0), (2.2, 5.6), (2.62, 4.9), (2.5, 3.6), (2.1, 2.2), (1.6, .75), (0, .7)]
    full = [(x, y - 3.9) for x, y in shape] + [(-x, y - 3.9) for x, y in shape[-2:0:-1]]
    with group("Pad"), at((0, 3.9, -1.35)):
        prism(full[::-1], .3, "2a0818 5c1030 9c1c40", .1, ebony)
        rim([(x * 1.13, y * 1.05) for x, y in full], [(x * .84, y * .9) for x, y in full], .85, ebony, .5, 24)
        with at((0, 0, .75)):
            rim([(x * 1.03, y * 1.0) for x, y in full], [(x * .93, y * .955) for x, y in full], .16, GOLD, .5, 24)
        # Death mask at the head of the tray.
        with at((0, 2.72, .75), rx=.12):
            ball((.68, .8, .42), "a0500e f0a024 ffd860 fff6c0", n=14, k=9)
            for k in (-1, 1):
                for i in range(4):
                    box((k * (.78 + .05 * i), .42 - .32 * i, -.02), (.42, .2, .3), GOLD if i % 2 else "14307a 2f6ae0", .05, rz=-k * .16)
                tube([(k * .1, .16, .42), (k * .28, .24, .39), (k * .5, .16, .28)], .06, "3a0c18 5c1424", .05, 5, 6)
            tube([(0, .2, .42), (0, -.12, .52)], .08, GOLD, n=6, steps=4)
            tube([(-.2, -.34, .4), (0, -.38, .44), (.2, -.34, .4)], .05, "3a0c18 5c1424", n=5, steps=5)
            with at((0, .82, .2)):
                prism([(-.3, -.14), (.3, -.14), (.2, .3), (0, .46), (-.2, .3)], .1, GOLD, .05)
    with group("Ice"), at((0, 3.9, -1.35)):
        for k in (-1, 1):
            with at((k * .24, 2.72 + .03, 1.16), rz=k * .2):
                ball((.14, .07, .05), "ff1030 ffb0a0", n=8, k=4)
            for y in (1.1, .2, -.7, -1.6):
                x = (2.42 if y > .5 else 2.36 + y * .24)
                with at((k * x, y, .86), rz=k * .15):
                    prism([(0, -.24), (.13, 0), (0, .24), (-.13, 0)], .1, "ff1030 ff8a6a", .04)
    # Loose chains drop to iron pegs.
    for k, g in ((-1, "Ivy1"), (1, "Ivy2")):
        with group(g):
            chain([(k * 2.7, 5.0, -.7), (k * 3.2, 3.6, .1), (k * 3.4, 2.2, .8), (k * 3.35, .8, 1.5)], .46, iron, 1.25)
    with group("Mossy1"):
        lathe([(3.95, 0), (4.0, .1), (3.85, .5), (3.6, .6)], ebony, 8, 20)
        ring(.55, 3.62, .07, "8a4a10 e0a030 ffe08a", steps=24, n=5)
        for k in (-1, 1):
            with at((k * 3.3, .55, 1.55)):
                lathe([(.34, 0), (.34, .2), (.2, .3), (.16, .5), (.3, .6), (.2, .75)], iron, 9)
    with group("Mossy2"):
        lathe([(2.9, .55), (2.95, .7), (2.7, 1.1), (2.4, 1.2)], "1a0c1e 3c1c3a 6e3a60", 8, 20)
        for i in range(8):
            a = pi * (i + .5) / 4
            with at((2.75 * sin(a) * .95, .88, 2.75 * cos(a) * .95), ry=a, rx=-.2):
                box((0, 0, 0), (1.2, .22, .1), "8a4a10 e0a030 ffe08a", .04)
    # Jars and candles.
    for g, x, z, k, pal in (("Mossy3", -2.6, 2.35, 1, "14307a 2f6ae0 a8d0ff"), ("Mossy4", 2.7, 2.2, 1.1, "6a1030 c02850 ffa0a8")):
        with group(g), at((x, .55, z), s=k):
            lathe([(.34, 0), (.52, .3), (.56, .7), (.4, 1.05), (.44, 1.12), (.44, 1.22), (.3, 1.3), (.26, 1.55), (.12, 1.7)], pal, 14, 40)
            ring(.86, .53, .06, GOLD, steps=16, n=5)
            ring(1.16, .44, .05, GOLD, steps=14, n=5)
    with group("Mossy4"):
        for x, z, h in ((-1.5, 3.05, .6), (-1.0, 3.3, .38), (1.35, 3.15, .5), (.85, 3.35, .3)):
            with at((x, .5, z)):
                lathe([(.24, 0), (.22, h), (.14, h + .04)], "c8a888 fff0d8", 9)
    with group("Ice"):
        for x, z, h in ((-1.5, 3.05, .6), (-1.0, 3.3, .38), (1.35, 3.15, .5), (.85, 3.35, .3)):
            ball((.12, .24, .12), "ff1a2a ff8a4a fff0b0", (x, .5 + h + .25, z), taper=.5, n=7, k=6)


def reactor():
    """Monster Factory: an overloaded containment core."""
    s = Shell(4.0, 2.25, 1.75, .12)
    steel = "1c2238 414e70 8494b8 d4e0f4"
    copper = "6b2415 c0551f f59a48 ffdcA8"
    plasma = "3a0ad0 1f8cff 30f0ff e8ffff"

    def paint(t, a):
        n = noise.noise(V((2.2 * sin(a), 4.5 * t, 2.2 * cos(a))))
        return shade("2a0c8c 3a2ff0 1fa8ff 6ff8ff ffffff", .12 + .55 * t + .6 * n)
    s.draw(paint, 26, 34)
    with group("Glow"):
        for i, (a, y) in enumerate(((0, 5.1), (1.3, 4.9), (-1.3, 4.7), (2.5, 5.0), (-2.5, 5.0))):
            crack(s, [(a, y), (a + .3, y - .55), (a - .05, y - .95), (a + .25, y - 1.5), (a - .1, y - 2.0)], .15, "9ff8ff ffffff", .05, .1, 2, True)
            crack(s, [(a + .28, y - .55), (a + .62, y - .7), (a + .7, y - 1.05)], .08, "9ff8ff ffffff", .05, .07)
            crack(s, [(a - .04, y - .95), (a - .4, y - .85), (a - .55, y - 1.25)], .08, "9ff8ff ffffff", .05, .07)
    for y, q in ((2.3, pi), (5.65, 0)):
        with at((0, y, 0), rx=q):
            lathe([(1.32, -.25), (1.4, -.05), (1.3, .15), (.95, .25), (.9, .5), (.55, .6)], steel, 18, 30)
            for i in range(8):
                a = pi * i / 4
                ball((.12, .1, .12), "ffc21a fff0a0", (1.3 * sin(a), .1, 1.3 * cos(a)), n=6, k=4)
    # Emitter ring turns around the core.
    with group("SpinY1"), at((0, 4.0, 0)):
        ring(0, 2.24, .13, steel, .2, n=6, steps=34)
        for i in range(8):
            a = pi * i / 4
            with at((2.24 * sin(a), 0, 2.24 * cos(a)), ry=a):
                box((0, 0, .02), (.52, .5, .42), "ffb81a ffe45a" if i % 2 else "232a44 5a6a90", .08)
                box((0, 0, .24), (.26, .22, .08), "7ff4ff ffffff", .03)
    # Magnet ribs with copper windings close over the top.
    for i, a in enumerate((.88, 1.75, 2.65, -2.65, -1.75, -.88)):
        with group("Mossy" + str(1 + i % 3)), at(ry=a):
            path = [(0, .9, 2.75), (0, 1.7, 3.25), (0, 3.2, 3.5), (0, 4.9, 3.2), (0, 6.2, 2.2), (0, 6.95, .95)]
            tube(path, lambda t: .3 if 0 < t < 1 else 0, steel, .22, 6, 16, lambda t: (1, 0, 0), ang=40)
            for y, z, q in ((1.75, 3.22, -.25), (2.6, 3.46, -.13), (3.5, 3.52, .06), (4.4, 3.38, .28), (5.25, 3.02, .55)):
                with at((0, y, z), rx=-q):
                    for j in (-.17, 0, .17):
                        lathe([(.44, j - .07), (.47, j), (.44, j + .07)], copper, 8, 40)
            box((0, .95, 2.75), (.95, .6, .9), "ffb81a ffe45a", .1)
    with at((0, 7.05, 0)):
        with group("Mossy4"):
            lathe([(1.35, -.3), (1.5, -.1), (1.45, .15), (1.0, .32), (.95, .55), (.55, .68), (.5, .85), (.2, .9)], steel, 16, 30)
            ring(-.02, 1.5, .09, "ffb81a ffe45a", steps=22, n=5)
    with group("Ice"):
        ring(7.45, .98, .07, "1f9cff a8f8ff", steps=20)
        ring(1.32, 2.15, .09, "1f9cff a8f8ff", steps=28)
        # Discharge between the coil heads.
        for k in (-1, 1):
            pts = [(k * 2.85, 3.0, 2.2), (k * 2.35, 3.25, 2.15), (k * 2.45, 3.55, 2.0), (k * 1.75, 3.6, 1.6)]
            for a, b in zip(pts, pts[1:]):
                tube(lambda t, a=V(a), b=V(b): a.lerp(b, t), lambda t: .06 if 0 < t < 1 else 0, "7ff4ff ffffff", n=5, steps=4)
    # Coil towers.
    for k in (-1, 1):
        with group("Mossy5"), at((k * 2.95, .62, 2.25)):
            lathe([(.62, 0), (.64, .14), (.42, .24), (.34, 1.7)], steel, 12, 30)
            for j in range(5):
                ring(.46 + j * .27, .42 - .02 * j, .11, copper, steps=14, n=6)
            ball((.52, .4, .52), "8494b8 d4e0f4 ffffff", (0, 2.12, 0), n=14, k=8)
            ring(2.12, .5, .08, "ffb81a ffe45a", steps=16, n=5)
    # Hazard plinth.
    with group("Mossy6"):
        m = 32
        lathe([(3.85, 0), (4.0, .12), (4.0, .2)], steel, m, 20)

        def stripe(q, a):
            r, y = q
            return (r * sin(a), y, r * cos(a))
        for i in range(m // 2):
            a = 2 * pi * i / (m // 2)
            with at((3.93 * sin(a), .4, 3.93 * cos(a)), ry=a):
                prism([(-.62, -.24), (.2, -.24), (.62, .24), (-.2, .24)], .09, "ffb81a ffe45a" if i % 2 else "15131f 343044", .03)
        lathe([(3.9, .16), (3.9, .64), (3.7, .74)], "232a44 5a6a90", m, 20)
    with group("Mossy7"):
        lathe([(2.7, .7), (2.7, 1.1), (2.4, 1.25), (1.5, 1.35), (1.3, 1.65)], steel, 16, 20)
        for i in range(-1, 2):
            with at((i * .95, .86, 3.2 - .15 * abs(i)), rx=-.4, ry=i * .28):
                box((0, 0, 0), (.8, .5, .3), "232a44 5a6a90", .06)
                if i:
                    for x in (-.2, 0, .2):
                        ball((.07, .07, .05), ("ff3a3a ffb0a0", "ffc21a fff0a0", "3fe06a d0ffd8")[round(x * 5) + 1], (x, .05, .16), n=6, k=4)
                else:
                    circle(.17, .045, "ffc21a fff0a0", (0, 0, .16), 5, 12)
                    box((.04, .05, .17), (.05, .18, .04), "ff3a3a", .01, rz=-.6)


def armillary():
    """Celestial Kingdom: a star globe inside turning armillary rings."""
    s = Shell(4.15, 1.95, 1.62, .13)
    sky = "050a30 0d2a78 1c5cc0 3fa8f0 b0f0ff"

    def paint(t, a):
        n = noise.noise(V((1.8 * sin(a), 4 * t, 1.8 * cos(a))))
        return shade(sky, .08 + .6 * t + .4 * max(0, n + .15))
    s.draw(paint, 24, 32)
    # Constellations in gold wire with lit stars.
    stars = [(-.55, 5.0), (-.2, 4.75), (.05, 5.15), (.42, 4.85), (.3, 4.3), (-.1, 3.95), (-.5, 4.2), (.55, 3.6), (.1, 3.2), (-.45, 3.35)]
    links = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (4, 7), (7, 8), (8, 9)]
    for turn in (0, 2.1, -2.1):
        for i, j in links:
            (a, y), (b, z) = stars[i], stars[j]
            crack(s, [(a + turn, y), (b + turn, z)], .035, GOLD, .03, .03, 2, True)
        with group("Glow"):
            for i, (a, y) in enumerate(stars):
                with s.on(a + turn, y, .06, i):
                    badge(star(4, .2 if i % 3 == 0 else .13, .05), .03, "fff0a0 ffffff", .03)
    for y, q in ((2.3, pi), (6.0, 0)):
        with at((0, y, 0), rx=q):
            lathe([(.62, -.1), (.66, .02), (.42, .12), (.18, .22), (.14, .8)], GOLD, 14, 30)
    with at((0, 6.95, 0)):
        with group("Glow"):
            prism(star(5, .42, .19), .12, "ffd45a fffbe0", .1, dome=.08)
    brass = "7a3208 d98414 ffc23a ffe98a fffbe0"

    def hoop(r, w, d, pal=brass, steps=40):
        """Flat hoop in the XY plane with raised edges."""
        tube(lambda t: (r * sin(2 * pi * t), r * cos(2 * pi * t), 0), d, pal, w, 6, steps, lambda t: (sin(2 * pi * t), cos(2 * pi * t), 0), True, 30,
             tint=lambda t, a: shade(pal, .5 + .42 * sin(a) + .1 * (round(t * steps * .74) % 2)))
    with group("SpinY1"), at((0, 4.15, 0)):
        hoop(2.62, .1, .24)
        for i in range(12):
            a = pi * i / 6
            for z in (-1, 1):
                ball((.09, .09, .06), "0d2a78 3fa8f0" if i % 3 else "fffbe0", (2.62 * sin(a), 2.62 * cos(a), z * .23), n=6, k=4)
        for k, pal in ((-1, "c4300a ff8a24 ffe08a"), (1, "7a8cc0 dce8ff ffffff")):
            ball(.36, pal, (k * 2.62, 0, 0), n=12, k=8)
    with group("SpinY2"), at((0, 4.15, 0), rz=.42):
        with at(rx=pi / 2):
            hoop(2.28, .08, .2, "0a5a78 18a8b8 8ff4ea ffffff")
        for a, pal, r in ((.4, "b0207a ff6cc0 ffe0f0", .27), (.4 + pi, "1f8a4a 6fe08a e8ffe0", .27)):
            with at((2.28 * sin(a), 0, 2.28 * cos(a))):
                ball(r, pal, n=10, k=7)
    # Fixed horizon on four scrolled legs.
    with group("Pad"), at((0, 3.55, 0)):
        with at(rx=pi / 2):
            hoop(3.18, .09, .3)
        for i in range(24):
            a = 2 * pi * i / 24
            with at((3.18 * sin(a), .1, 3.18 * cos(a)), ry=a):
                box((0, .02, 0), (.07, .08, .38 if i % 3 == 0 else .2), "0d2a78 1c5cc0", .01)
    for i, a in enumerate((pi / 4, -pi / 4, 3 * pi / 4, -3 * pi / 4)):
        with group("Mossy" + str(1 + i // 2)), at(ry=a):
            tube([(0, .75, 2.2), (0, 1.0, 3.15), (0, 1.9, 3.35), (0, 2.7, 2.85), (0, 3.4, 3.15)], lambda t: .2 if 0 < t < 1 else 0, brass, .2, 8, 14, lambda t: (1, 0, 0))
            ball((.3, .3, .3), "0d2a78 3fa8f0 d0f8ff", (0, 1.95, 3.42), n=9, k=6)
            tube([(0, 2.6, 2.9), (0, 2.25, 2.45), (0, 2.6, 2.15), (0, 2.85, 2.4)], lambda t: .12 * (1 - .4 * t) if 0 < t < 1 else 0, brass, n=6, steps=8, normal=lambda t: (1, 0, 0))
    # Star chart plinth with moon phases.
    with group("Mossy3"):
        lathe([(3.85, 0), (3.95, .1), (3.95, .4), (3.75, .52)], "070c34 14307a 2f6ad0", 32, 20)
        ring(.5, 3.75, .09, brass, steps=36, n=5)
        ring(.06, 3.95, .08, brass, steps=36, n=5)
    with group("Mossy4"):
        lathe([(3.0, .48), (3.05, .58), (2.9, .82), (2.1, .92), (1.2, 1.0), (.8, 1.3), (.95, 1.55), (.5, 1.75), (.3, 2.2)], "0a1450 1c48a8 4f9cf0", 24, 24)
        ring(.86, 2.85, .07, brass, steps=30, n=5)
        ring(1.55, .95, .1, brass, steps=18, n=6)
    with group("Ice"):
        for i in range(9):
            a = (i - 4) * .3
            r = .2 + .07 * (4 - abs(i - 4)) / 4
            with at((3.98 * sin(a), .26, 3.98 * cos(a)), ry=a):
                k = (i - 4) / 4
                if i == 4:
                    badge(disc(r, 12), .05, "ffe9a0 ffffff")
                else:
                    # Crescents grow toward the full moon.
                    c = [(r * sin(q), r * cos(q)) for q in (pi * j / 6 for j in range(7))]
                    d = [(-r * (1 - 1.7 * abs(k)) * sin(q), r * cos(q)) for q in (pi * j / 6 for j in range(5, 0, -1))]
                    sign = 1 if k < 0 else -1
                    pts = [(sign * x, y) for x, y in c + d]
                    mid = sum(x for x, y in pts) / len(pts)
                    with at((mid, 0, 0)):
                        badge([(x - mid, y) for x, y in pts], .05, "ffe9a0 ffffff")


def sunhorn():
    """Savanna: a masked totem that carries the sun between its horns."""
    s = Shell(4.05, 2.45, 1.9, .1)
    wood = "2a100c 5a2414 98451f d07a38"
    ivory = "e8c088 fff2cc ffffff"
    ochre = "b83c0c f27a1a ffb93a ffe88a"
    teal = "0a6a72 1cc0b8 a4fff0"
    s.draw(lambda t, a: shade(wood, .12 + .55 * t + .14 * sin(11 * a + 2 * sin(6 * t)) + .06 * sin(23 * a)), 22, 44, lambda t, a: .03 * sin(11 * a))
    # Long mask: painted stripes, ringed eyes, ridge nose, toothed mouth.
    with s.on(0, 4.1, -.1):
        outline = [(1.28 * sin(a) * (1 - .16 * cos(a - pi)) * (1.05 if cos(a) > 0 else .92), 2.02 * cos(a)) for a in (2 * pi * i / 24 for i in range(24))][::-1]
        prism(outline, .34, "7a3014 b85822 e8904a", .2, wood, dome=.3)
        for k in (-1, 1):
            for r, pal, z in ((.5, ivory, .44), (.37, "3a100c 5a2414", .5)):
                with at((k * .56, .42, z - .18), ry=k * .32):
                    prism(disc(r, 16), .2, pal, .06)
            with group("Glow"), at((k * .56, .42, .52), ry=k * .32):
                prism(disc(.22, 12), .1, "ff8a14 ffe06a ffffff", .06, dome=.05)
            for y, x, l in ((-.42, .72, .5), (-.68, .64, .42), (-.94, .54, .34)):
                with at((k * x, y, .37 + .03 * y), ry=k * .42, rz=k * .3):
                    box((0, 0, 0), (l, .13, .16), ivory if y != -.68 else teal, .03)
            tube([(k * .12, 1.0, .5), (k * .5, 1.18, .42), (k * .98, .92, .16)], lambda t: .13 * sin(pi * t) ** .4 if 0 < t < 1 else 0, ochre, .1, 6, 8)
        prism([(-.12, 1.0), (.12, 1.0), (.26, -.5), (0, -.68), (-.26, -.5)], .72, "98451f d07a38 ffc080", .12)
        for y in (.75, .45, .15):
            box((0, y, .74), (.17, .12, .06), ivory, .02)
        prism([(.5 * sin(a), -1.18 + .27 * cos(a)) for a in (2 * pi * i / 12 for i in range(12))][::-1], .1, "200a08", .03) if False else None
        with at((0, -1.16, .34)):
            prism([(.48 * sin(a), .25 * cos(a)) for a in (2 * pi * i / 12 for i in range(12))][::-1], .16, "200a08 3a100c", .04)
            circle(.36, .07, ochre, n=5, steps=14) if False else tube(lambda t: (.48 * sin(2 * pi * t), .25 * cos(2 * pi * t), .14), .07, ochre, n=5, steps=16, loop=True)
            for i in range(4):
                for q in (-1, 1):
                    crystal(((i - 1.5) * .19, q * .22, .14), .2, .065, ivory, pi if q > 0 else 0, n=4)
        with at((0, 1.5, .38), rx=-.2):
            prism([(0, -.32), (.24, 0), (0, .32), (-.24, 0)], .1, teal, .06, dome=.06)
    # Lyre horns hold the sun.
    for k in (-1, 1):
        horn = lambda t: (k * (.55 + 1.35 * sin(pi * min(1, t * 1.15) * .62) - .75 * max(0, t - .45) * 1.2 + .5 * max(0, t - .75)), 5.85 + 2.25 * t, -.15)
        marks = [(0, 0)] + [((i + u) / 10, u) for i in range(10) for u in (.05, .9)] + [(1, 0)]
        rows(marks, 8, lambda q, a: V(horn(q[0])) + V((sin(a), .15 * k * sin(a), cos(a))) * ((.36 * (1 - q[0]) ** .7 + .03) * (.86 + .2 * q[1]) if 0 < q[0] < 1 else 0),
             lambda q, a: shade("1c0c10 4a2a28 b8875a ffe8b8", .15 + .8 * q[0] + .15 * q[1]), 40)
        # Ears with rings.
        with at((k * 1.75, 5.0, -.1), rz=-k * 1.15, ry=k * .3):
            leaf(1.15, .36, "5a2414 98451f d07a38", .14, .1, 6, 6)
            circle(.24, .06, GOLD, (0, 1.2, .1), 5, 12)
    with at((0, 7.12, -.12)):
        prism(star(12, .98, .66), .1, ochre, .06)
        circle(.62, .08, GOLD, (0, 0, .1), 5, 20)
        with group("Glow"):
            prism(disc(.52, 18), .17, "ff7a10 ffc83a fff8c0", .1, dome=.1)
    # Raffia mane.
    with group("Pad"):
        for m, r, y, l, w, tilt, pal in ((18, 1.62, 2.75, 1.75, .26, .5, "8a5a1c d8a23a ffe08a"), (14, 1.35, 2.95, 1.35, .24, .72, ochre)):
            for i in range(m):
                with at((0, y, 0), ry=2 * pi * (i + (m == 14) * .5) / m), at((0, 0, r), rx=pi - tilt):
                    leaf(l, w, pal, .06, -.14, 4, 5)
        ring(2.86, 1.72, .15, teal, steps=26, n=6)
    # Stacked drums.
    hide = "d89a58 ffe0ac fff8e4"
    for g, y, r, h, pal in (("Mossy1", .4, 2.6, .95, wood), ("Mossy2", 1.3, 1.95, .75, "7a1c10 c0381a f0703a")):
        with group(g), at((0, y, 0)):
            lathe([(r * .94, 0), (r, .08), (r * .93, h * .5), (r, h - .08), (r * .94, h)], pal, 22, 30)
            for v in (.06, h - .04):
                ring(v, r, .08, hide, steps=26, n=5)
            m = 11
            for i in range(m * 2):
                a, b = pi * i / m, pi * (i + 1) / m
                f = r * .965
                p, q = (V((f * sin(x), v, f * cos(x))) for x, v in ((a, .14 if i % 2 else h - .14), (b, h - .14 if i % 2 else .14)))
                tube(lambda t, p=p, q=q: p.lerp(q, t) * 1.0, lambda t: .06 if 0 < t < 1 else 0, hide if g == "Mossy1" else teal, n=5, steps=4)
    # Shields and crossed spears behind.
    for k, g in ((-1, "Mossy3"), (1, "Mossy4")):
        with group(g):
            with at((k * 3.05, 1.85, .85), ry=k * .35, rz=k * .1):
                oval = [(.8 * sin(a) * (1 - .22 * abs(cos(a))), 1.5 * cos(a)) for a in (2 * pi * i / 18 for i in range(18))][::-1]
                prism(oval, .13, "7a1c10 c0381a f0703a" if k < 0 else teal, .1, wood, dome=.18)
                prism([(x * .62, y * .66) for x, y in oval], .2, ivory, .05, dome=.16)
                prism([(x * .36, y * .42) for x, y in oval], .27, ochre if k > 0 else "2a100c 5a2414", .05, dome=.16)
                for y in (1.05, -1.05):
                    ball((.12, .12, .08), GOLD, (0, y, .24), n=6, k=4)
            with at((k * 2.1, .4, -1.35), rz=k * .3 - k * .72):
                tube([(0, 0, 0), (0, 3, 0), (0, 6.0, 0)], .085, wood, n=6, steps=5)
                with at((0, 5.9, 0)):
                    prism([(0, -.2), (.28, .25), (0, 1.15), (-.28, .25)], .08, "7a8cb0 dce8ff ffffff", .05)
                    ring(-.12, .12, .07, ochre, steps=10, n=5)
                    for q in (-.7, 0, .7):
                        with at((0, -.2, .05), rz=pi + q):
                            leaf(.72, .13, "c0381a ffb0a0" if k < 0 else teal, .04, .1, 4, 4)
    with group("Mossy5"):
        boulder((0, .12, 0), (3.95, .5, 3.6), "6a2414 b5522a e88a4c ffc88a", 9, 18, 6, .11, 34)
        for x, z, l, m in ((-2.2, 2.7, .95, 6), (2.35, 2.75, 1.05, 6), (3.3, -.6, 1.1, 5), (-3.4, -.4, 1.1, 5)):
            for i in range(m):
                with at((x, .42, z), ry=2 * pi * i / m), at(rx=.42):
                    leaf(l, .11, "8a6a1c d8b83a fff0a0", .04, -.12, 4, 4)
    with group("Ice"):
        for x, z in ((-.9, 3.2), (0, 3.38), (.9, 3.2)):
            with at((x, .56, z), rx=-.5):
                prism(star(8, .3, .17), .08, "ff8a14 ffe06a", .05)


def aurora():
    """Frostpine Hollow: an ice throne under a curtain of northern light."""
    s = Shell(4.15, 2.15, 1.72, .15)
    ice = "0e3a9c 2f8cf0 9ae6ff f2ffff"
    deep = "0a1f66 1a56c4 5ab4ff d8f6ff"
    glow = "0fd88a 3ff5b8 6fc8ff a86cff f07cff"

    def paint(t, a):
        u = .5 + .5 * sin(2.2 * a + 7 * t + 1.5 * sin(3 * a))
        return shade("a8c4f4 dceeff ffffff", .2 + .8 * t).lerp(shade(glow, t + .12 * sin(2 * a)), .78 * u * u)
    s.draw(paint, 28, 38)
    # Silver frost filigree and a diadem.
    silver = "7a94c8 d0e2ff ffffff"
    for i in range(6):
        a = pi * i / 3
        s.line([(a, 2.35), (a + .16, 2.9), (a, 3.4), (a - .16, 2.9), (a, 2.35)], .05, silver, .04, n=5, dense=2)
        s.line([(a, 3.4), (a, 3.85)], .045, silver, .04, n=4, steps=4, dense=2)
        s.stud(a, 3.92, .1, silver, 7, 4, lift=.04)
    s.band(2.3, .1, silver, wave=.04, freq=12)
    s.band(5.3, .1, silver)
    for i in range(7):
        a = (i - 3) * .36
        with s.on(a, 5.3, .06, 0):
            crystal((0, 0, .05), (1.5, .95, .62, .4)[abs(i - 3)], .19, ice, 0, .12, n=5, tip=.7)
    with s.on(0, 5.15, .14):
        prism([(0, -.42), (.28, 0), (0, .42), (-.28, 0)], .12, silver, .07)
        with group("Glow"), at((0, 0, .1)):
            prism([(0, -.3), (.19, 0), (0, .3), (-.19, 0)], .09, "0fd88a b8ffe8", .06, dome=.08)
    # Throne back: a fan of shards around a taller spire.
    with group("Mossy1"):
        for x, h, r, q, z in ((0, 6.6, .85, 0, -1.95), (-1.15, 5.9, .68, .11, -1.8), (1.15, 5.7, .68, -.11, -1.8), (-2.1, 4.9, .6, .22, -1.55), (2.1, 5.1, .6, -.22, -1.55)):
            crystal((x, 1.1, z), h, r, deep if abs(x) < 2 else ice, q, -.06, n=6, tip=.75)
    with group("Mossy2"):
        for k in (-1, 1):
            crystal((k * 2.75, .9, -1.1), 3.6, .5, ice, -k * .36, -.05, n=6, tip=.7)
            crystal((k * 3.2, .7, -.5), 2.2, .4, deep, -k * .55, 0, n=6, tip=.7)
    # Seat, arms and steps.
    with group("Mossy3"):
        box((0, 1.35, -.1), (4.4, 1.0, 3.9), deep, .2, corner=.22)
        box((0, 1.86, -.1), (4.6, .22, 4.1), "9ac8f8 e8f8ff ffffff", .08, corner=.15)
        for k in (-1, 1):
            box((k * 2.3, 2.45, .15), (.75, 1.4, 3.1), deep, .16, corner=.14)
            box((k * 2.3, 3.16, .2), (.95, .26, 3.4), "9ac8f8 e8f8ff ffffff", .08, corner=.08)
            with at((k * 2.3, 2.7, 1.85)):
                prism([(.42 * sin(pi * i / 3), .52 * cos(pi * i / 3)) for i in range(6)][::-1], .16, silver, .08)
                prism([(.28 * sin(pi * i / 3), .36 * cos(pi * i / 3)) for i in range(6)][::-1], .22, "1a56c4 5ab4ff d8f6ff", .08, dome=.08)
    with group("Mossy4"):
        for w, y, z, d in ((3.4, .92, 2.35, .7), (4.2, .56, 2.95, .8)):
            box((0, y, z), (w, .42, d), "2f6ad0 8cccff f2ffff", .1, corner=.08)
        boulder((0, .32, -.1), (4.0, .62, 3.55), "7aa6ee d0e8ff ffffff", 3, 20, 7, .09, 75)
        for x, z, k in ((-3.0, 1.9, .8), (3.05, 1.8, .85), (-2.3, 2.95, .5), (2.4, 2.95, .55)):
            ball((k, k * .6, k * .9), "7aa6ee d0e8ff ffffff", (x, .45, z), n=11, k=6)
    # Icicles hang from the arms and shards lean at the feet.
    with group("Mossy5"):
        for k in (-1, 1):
            for z, l in ((1.7, .7), (1.2, .45), (.75, .6), (.3, .4)):
                crystal((k * 2.76, 3.08, z), l, .1, ice, pi, n=5, tip=.9)
            for x, z, h, q in ((2.75, 2.35, 1.5, -.25), (3.15, 2.1, 1.0, -.55), (2.35, 2.55, .85, .15)):
                crystal((k * x, .6, z), h, .27, ice, k * q, .12, n=6, tip=.6)
    # Light curtains drift behind and beside the throne.
    for g, k, x0, y0, z0, l, h in (("Ivy1", -1, -1.0, 5.75, -2.5, 2.9, 1.35), ("Ivy2", 1, 1.0, 5.95, -2.5, 2.9, 1.25), ("Ivy3", -1, -2.55, 3.9, -1.9, 1.5, 1.0), ("Ivy4", 1, 2.55, 4.1, -1.9, 1.5, 1.0)):
        with group(g):
            def sheet(j, a, k=k, x0=x0, y0=y0, z0=z0, l=l, h=h):
                u = j / 14
                side = 1 if a < pi - .01 else -1
                x = x0 + k * l * u
                z = z0 + .42 * sin(7 * u + k) + .9 * u
                v = (0, 1, 2, 3, 3, 2, 1, 0)[round(a / (pi / 4)) % 8] / 3
                edge = .25 * sin(5 * u * pi) * (1 - v) + .3 * sin(3 * u * pi + 1) * v
                f = sin(pi * min(1, max(0, .08 + .84 * u))) ** .4
                if j in (0, 14):
                    return (x, y0 + h * .1, z)
                return (x + k * .12 * (v - .5), y0 + (v * 2 - .8) * h * f + edge, z + side * .035)
            rows(range(15), 8, sheet, lambda j, a: shade("1ff0a0 5fffc0 7ac0ff a86cff e86cff", (0, 1, 2, 3, 3, 2, 1, 0)[round(a / (pi / 4)) % 8] / 3 * .95 + .1 * sin(j)), 60)
    with group("Ice"):
        ring(1.98, 1.35, .07, "3ff5b8 d8fff0", steps=24)
        for x in (-1.1, 0, 1.1):
            with at((x, .56, 3.37)):
                for i in range(3):
                    with at(rz=pi * i / 3):
                        box((0, 0, 0), (.07, .42, .06), "3ff5b8 d8fff0", .01)


def rotunda():
    """Marble Sanctum: a ruined round temple with an egg afloat inside."""
    s = Shell(3.95, 1.95, 1.58, .14)
    marble = "a89cc0 e4dcec fffdfa"
    azure = "0a2a9c 1a62e0 3fb0ff b0ecff ffffff"

    def paint(t, a):
        n = noise.noise(V((1.7 * sin(a) + 3, 5 * t + .7 * sin(2 * a), 1.7 * cos(a))))
        return shade(azure, .1 + .5 * t).lerp(V((255, 255, 255)), max(0, min(.92, (n - .02) * 3.2)))
    s.draw(paint, 28, 36)
    s.band(2.75, .11, GOLD, wave=.06, freq=10)
    s.band(5.05, .1, GOLD)
    for i in range(10):
        a = 2 * pi * i / 10
        with s.on(a, 5.2, .04):
            badge([(-.18, 0), (.18, 0), (0, .5)][::-1], .05, GOLD, .03) if False else prism([(-.18, -.05), (.18, -.05), (0, .42)], .05, GOLD, .03)
    with s.on(0, 3.95, .1):
        prism([(.62 * sin(pi * i / 8) * (1 if i % 2 else 1.18), .62 * cos(pi * i / 8) * (1 if i % 2 else 1.18)) for i in range(16)][::-1], .13, GOLD, .08)
        with group("Glow"), at((0, 0, .12)):
            prism(disc(.42, 14), .1, "ffb82a fff0a0 ffffff", .08, dome=.1)
    # Small wings carry it.
    for k in (-1, 1):
        with at((k * 1.45, 4.1, -.35), ry=k * .35):
            for i, (q, l, w) in enumerate(((.55, 1.75, .34), (.88, 1.6, .32), (1.2, 1.35, .3), (1.52, 1.05, .27))):
                with at((0, -.12 * i, .05 * i), rz=-k * q):
                    leaf(l, w, "b8c8f0 ffffff ffffff", .08, .12, 6, 6)
            for i, (q, l) in enumerate(((.6, .85), (.95, .8), (1.3, .7))):
                with at((0, -.1 * i, .2 + .03 * i), rz=-k * q):
                    leaf(l, .22, GOLD, .07, .1, 5, 5)
            ball((.24, .28, .2), GOLD, (0, -.1, .22), n=9, k=6)
    # Round steps.
    with group("Mossy1"):
        lathe([(4.05, 0), (4.1, .08), (4.1, .38), (3.98, .46)], marble, 36, 24)
        ring(.43, 4.02, .06, GOLD, steps=40, n=5)
    with group("Mossy2"):
        lathe([(3.6, .42), (3.65, .5), (3.65, .8), (3.55, .88)], marble, 34, 24)
        lathe([(1.4, .85), (1.45, .92), (1.1, 1.05), (.85, 1.3), (1.05, 1.5), (.8, 1.55)], GOLD, 18, 30)
        lathe([(3.1, .84), (3.15, .92), (3.15, 1.1), (3.05, 1.16)], "7a6ab0 c0b0e0 f0e8ff", 32, 24)
    # Fluted columns. The front pair is broken off.
    spots = ((.95, 0), (1.75, 1), (2.6, 1), (-2.6, 1), (-1.75, 1), (-.95, 0))
    for i, (a, tall) in enumerate(spots):
        h = 4.35 if tall else (1.25 if a > 0 else 2.0)
        with group("Mossy" + str(3 + i % 3)), at((2.72 * sin(a), 1.12, 2.72 * cos(a))):
            box((0, .1, 0), (.98, .2, .98), marble, .04, ry=a)
            lathe([(.42, .18), (.46, .3), (.36, .42), (.34, h * .6), (.31, h)], marble, 20, 24, flute=.055, count=5)
            ring(.36, .39, .06, GOLD, steps=14, n=5)
            if tall:
                ring(h - .06, .33, .07, GOLD, steps=14, n=5)
                lathe([(.32, h - .02), (.5, h + .16), (.54, h + .28)], marble, 14, 30)
            else:
                boulder((0, h + .02, 0), (.33, .2, .33), marble, 3 + i, 8, 5, .3)
    # Entablature and half dome open to the front.
    with group("Mossy6"):
        lo, hi = 1.32, 2 * pi - 1.32

        def arc(prof, m, pal, tint=None, ang=30):
            k = len(prof)

            def pos(j, i):
                a = lo + (hi - lo) * j / m
                r, y = prof[round(i / (2 * pi) * k) % k]
                r0 = sum(p[0] for p in prof) / k
                y0 = sum(p[1] for p in prof) / k
                return (r0 * sin(a), y0, r0 * cos(a))if j < 0 or j > m else (r * sin(a), y, r * cos(a))
            rows([-1e-4, *range(m + 1), m + 1e-4], k, lambda j, i: pos(j, i), lambda j, i: shade(pal, (.2, .5, .9, 1, .7, .35, .5, .6)[round(i / (2 * pi) * k) % k]), ang)
        arc([(3.12, 5.72), (3.16, 6.0), (3.3, 6.05), (3.34, 6.28), (2.45, 6.28), (2.4, 5.72)], 22, marble)
        arc([(3.4, 6.12), (3.42, 6.2), (3.3, 6.24), (3.28, 6.1)], 22, GOLD)
        arc([(3.2, 5.8), (3.22, 5.88), (3.1, 5.9), (3.1, 5.78)], 22, GOLD)
    with group("Mossy7"):
        # Dome panels between gold ribs.
        m = 12

        def dome(q, a):
            u, side = q
            b = 1.55 + (2 * pi - 3.1) * u
            v = a / pi if a <= pi else (2 * pi - a) / pi
            r = 2.92 if a <= pi else 2.76
            e = v * 1.28
            return (r * cos(e) * sin(b), 6.24 + 1.55 * (r / 2.92) * sin(e), r * cos(e) * cos(b))
        n = 12
        ends = [((0, 0))] + [(j / m, 1) for j in range(m + 1)] + [(1, 0)]

        def shellpos(q, a):
            if q[1] == 0:
                p, w = V(dome((q[0], 1), pi * .5)), V(dome((q[0], 1), pi * 1.5))
                return (p + w) / 2
            return dome(q, a)
        rows(ends, n, shellpos, lambda q, a: shade("5a7ae0 a8c8ff f0f8ff", (a / pi if a <= pi else (2 * pi - a) / pi) * .9), 40)
        for j in range(7):
            b = 1.55 + (2 * pi - 3.1) * j / 6
            tube(lambda t: (3.0 * cos(1.3 * t) * sin(b), 6.24 + 1.62 * sin(1.3 * t), 3.0 * cos(1.3 * t) * cos(b)), lambda t: .11 if 0 < t < 1 else 0, GOLD, n=6, steps=9, normal=lambda t: (cos(b), 0, -sin(b)))
        with at((0, 7.72, 0)):
            lathe([(.95, -.08), (1.0, .06), (.7, .16), (.3, .24), (.22, .5), (.1, .62)], GOLD, 16, 30)
    # Fallen drum and ivy.
    with group("Mossy5"):
        with at((-1.75, .72, 3.0), rz=pi / 2, ry=.35):
            lathe([(.34, -.6), (.38, -.45), (.36, .5), (.3, .62)], marble, 18, 24, flute=.055, count=5)
        for x, z, k, sd in ((2.0, 3.15, .36, 2), (2.6, 2.9, .24, 3), (-2.75, 2.75, .26, 4), (1.4, 3.5, .2, 5)):
            boulder((x, .5 + k * .5, z), (k, k * .8, k), marble, sd, 8, 5, .25)
    with group("Ivy"):
        for a, y in ((1.75, 5.7), (-1.75, 5.7), (2.15, 5.7), (-2.15, 5.7)):
            pts = [((3.25 + .1 * sin(3 * t)) * sin(a + .08 * sin(4 * t)), y - 1.5 * t, 3.25 * cos(a + .08 * sin(4 * t))) for t in (0, .33, .66, 1)]
            tube(pts, .05, "1c6a3c 4fb85a", n=5, steps=8)
            for j in range(5):
                p = V(pts[0]).lerp(V(pts[-1]), (j + .5) / 5)
                with at(p, ry=a, rz=.8 * (1 if j % 2 else -1)):
                    leaf(.42, .16, "1c7a44 5cd070 c8ffb0", .04, .1, 4, 4)
    with group("Ice"):
        ring(1.17, 2.2, .06, "3fb0ff d8f8ff", steps=32)
        for i in range(-3, 4):
            a = i * .33
            with at((3.68 * sin(a), .64, 3.68 * cos(a)), ry=a):
                prism([(0, -.13), (.3, 0), (0, .13), (-.3, 0)], .06, "3fb0ff d8f8ff", .03)


def arcade():
    """Neon Circuit: a cabinet that projects a voxel egg."""
    cyan, pink, lime, gold = "0aa8f0 4ff0ff e8ffff", "e01a9c ff5fd0 ffe0f8", "3fc81a a8ff4a f4ffd0", "ff9a14 ffd84a fff8c0"
    night = "0d0b2a 1f1c56 3c3a92 6a6ac8"
    c = .47
    cy, z0 = 4.35, .35
    body = Shell(cy, 2.35, 1.95, .16)
    tones = ("5a14c8", "7a1cd8", "a024e0", "c82ce0", "f03cd0", "ff5fb0", "ff8a90", "ffb070", "ffd45a", "fff08a")

    def disk(r):
        """Pixel circle outline, counter clockwise."""
        m = max(1, int(r / c + .5))
        wide = [max(0, int(sqrt(max(0, (r / c + .2) ** 2 - j * j)) + .5)) + .5 for j in range(m + 1)]
        wide = [w for w in wide if w > .5] or [.5]
        half = []
        for j, w in enumerate(wide):
            half += [(w, j - .5 if j else 0), (w, j + .5)]
        half = half[1:]
        clean = []
        for p in half:
            if len(clean) > 1 and clean[-1][0] == clean[-2][0] == p[0]:
                clean.pop()
            clean.append(p)
        up = clean + [(-x, y) for x, y in clean[::-1]]
        loop = up + [(-x, -y) for x, y in up]
        return [(x * c, y * c) for i, (x, y) in enumerate(loop)]
    # Voxel shell in ten layers.
    layers = 10
    for i in range(layers):
        y = cy + (i - (layers - 1) / 2) * c
        r = body.rad(y)
        poly = disk(r)
        m = len(poly)
        vs, fs = [(0, y - c / 2, z0)], []
        dark, light = V(tuple(bytes.fromhex(tones[i]))) * .82, V(tuple(bytes.fromhex(tones[i])))
        cs = [dark]
        for h, tone in ((-c / 2, dark), (c / 2, light)):
            for x, z in poly:
                vs.append((x, y + h, z0 + z))
                cs.append(tone)
        vs.append((0, y + c / 2, z0))
        cs.append(light.lerp(V((255, 255, 255)), .35))
        for j in range(m):
            a, b = 1 + j, 1 + (j + 1) % m
            fs += [[0, a, b], [a, a + m, b + m, b], [a + m, 2 * m + 1, b + m]]
        add(vs, fs, cs, 20)
    front = z0 + body.r + .12
    with group("Glow"):
        # Pixel face: visor eyes and a heart.
        for x, y in ((-1.5, 1.5), (-1.5, .5), (1.5, 1.5), (1.5, .5)):
            box((x * c, cy + (y - .5) * c + .2, front), (c * .9, c * .98, .16), cyan, .02)
        for x, y in ((-1, 0), (1, 0), (-1.5, .5), (-.5, .5), (.5, .5), (1.5, .5), (0, -1), (-1, -.5), (1, -.5), (0, 0)):
            pass
        for x, y in ((-1.5, -1.5), (-.5, -2.0), (.5, -2.0), (1.5, -1.5)):
            box((x * c, cy + (y + .3) * c, front), (c * .9, c * .5, .16), cyan, .02)
    # Loose voxels break away on both sides.
    for g, k in (("Lotus1", -1), ("Lotus2", 1)):
        with group(g):
            for x, y, z, r, i in ((2.35, 5.55, .5, .36, 8), (2.75, 6.1, .2, .24, 9), (2.45, 4.6, 1.0, .28, 5), (2.8, 3.6, .7, .22, 3)):
                box((k * x, y - .25 * (k > 0), z), (r, r, r), tones[i] + " ffffff", .03)
    # Projector lens under the egg.
    with group("Mossy1"):
        with at((0, 1.35, z0)):
            lathe([(1.75, -.4), (1.8, -.1), (1.55, .1), (1.3, .16), (1.15, .02)], "2a2a6a 6a78c8 d0dcff", 20, 24)
        box((0, .55, 0), (6.3, 1.1, 4.6), night, .14, corner=.14)
    with group("Ice"):
        with at((0, 1.36, z0)):
            ball((1.15, .16, 1.15), cyan, n=18, k=5)
            for i in range(8):
                a = pi * i / 4
                tube([(1.0 * sin(a), .1, 1.0 * cos(a)), (1.35 * sin(a), .75, 1.35 * cos(a))], lambda t: .05 * (1 - t) if t > 0 else 0, cyan, n=4, steps=4)
    # Cabinet: back screen, side panels, marquee.
    with group("Mossy2"):
        box((0, 3.7, -1.75), (5.4, 5.6, .5), night, .1, corner=.1)
        box((0, 3.75, -1.48), (4.7, 4.9, .12), "0a0626 180c48 3a1478", .05, corner=.1)
    for k, g in ((-1, "Mossy3"), (1, "Mossy4")):
        with group(g), at((k * 2.95, 0, 0), ry=pi / 2):
            # Profile runs along the depth: +x here is away from the viewer.
            with at((.1, 1.45, 0)):
                prism([(-2.6, -1.45), (2.1, -1.45), (2.1, 1.6), (-1.1, 1.6), (-2.5, .75), (-2.75, .3)], .24, night, .1)
            with at((1.0, 4.4, 0)):
                prism([(-1.0, -1.6), (1.1, -1.6), (1.1, 2.9), (-1.55, 2.9), (-1.75, 2.0), (-.55, 1.2)], .24, night, .1)
    with group("Mossy5"):
        box((0, 6.75, -.55), (6.0, 1.15, 1.7), night, .12, rx=.12, corner=.12)
        box((0, 6.78, .36), (5.3, .82, .14), "3a0c78 8a1cc0 e03cc8", .05, rx=.12, corner=.1)
        # Control deck.
        with at((0, 1.42, 2.75), rx=.32):
            box((0, 0, 0), (5.7, .5, 1.75), "2a2a6a 5058b0 98a4e8", .12, corner=.1)
            box((0, .27, 0), (5.2, .08, 1.35), "0d0b2a 1f1c56", .03)
            with at((-1.6, .3, 0)):
                lathe([(.42, 0), (.4, .1), (.16, .16), (.1, .3), (.1, .8)], "6a78c8 d0dcff ffffff", 12, 30)
                ball(.32, "a00c2c ff2f50 ffb0b8", (0, 1.0, 0), n=12, k=8)
            for i, (x, z, pal) in enumerate(((.3, .2, lime), (1.0, .0, gold), (1.7, .0, pink), (.3, -.42, cyan), (1.0, -.6, "a00c2c ff2f50 ffb0b8"), (1.7, -.6, lime))):
                with at((x, .3, z + .15)):
                    lathe([(.27, 0), (.27, .06), (.2, .08), (.2, .2), (.13, .25)], pal, 11, 30)
        box((0, .6, 2.45), (4.6, 1.0, .5), night, .08)
    with group("Ice"):
        # Marquee pixels, coin slots and tube light along the panels.
        with at((0, 6.78, .46), rx=.12):
            for i, (x, y) in enumerate(((-2.1, 0), (-1.4, 0), (1.4, 0), (2.1, 0))):
                badge(star(4, .3, .12), .05, gold if i in (0, 3) else cyan, .03)if False else None
            for dx, pal in ((-1.75, gold), (1.75, cyan)):
                for x, y in ((0, 1), (-1, 0), (0, 0), (1, 0), (0, -1)):
                    box((dx + x * .21, y * .21, 0), (.2, .2, .08), pal, .01)
            for x, y in ((-1, 1), (1, 1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, -1), (0, -1), (1, -1), (0, -2)):
                box((x * .17, y * .17 + .08, 0), (.165, .165, .08), pink, .01)
        for k in (-1, 1):
            for q in (.2,):
                tube([(k * 3.22, .35, 2.4), (k * 3.22, 1.75, 2.62), (k * 3.22, 2.2, 2.35), (k * 3.22, 3.0, .95), (k * 3.22, 5.5, -.45), (k * 3.22, 6.4, .7), (k * 3.22, 7.15, .5)], .065, pink if k < 0 else cyan, n=5, steps=18)
            box((k * .6, .55, 2.72), (.5, .55, .07), "ff9a14 ffd84a" if k < 0 else "0aa8f0 4ff0ff", .02)
        # Retro sun on the back screen.
        for i in range(6):
            y = 4.0 + i * .38
            w = sqrt(max(.02, 1 - ((y - 4.3) / 1.9) ** 2)) * 2.05
            box((0, y, -1.38), (w * 2, .26, .05), tones[4 + i // 2 + i % 2 + 1], .01)


def vault():
    """Gilded Vault: the round safe door gave way to the hoard behind it."""
    s = Shell(4.2, 2.3, 1.82, .15)
    velvet = "1c0a4a 4a1ca8 8a3cf0 d8a8ff"
    steel = "2a3048 5f6c90 a8b8d8 f0f8ff"
    gems = ("067a48 14d87c c0ffdc", "a80f3a ff3f68 ffc8d2", "0a50c8 2fa8ff c8f0ff", "c85a08 ffb52a fff0a8")
    s.draw(lambda t, a: shade(velvet, .1 + .72 * t + .06 * sin(6 * a)), 24, 36)
    # Diagonal gold lattice with a stone in every cell.
    for k in (-1, 1):
        for i in range(8):
            a = 2 * pi * i / 8
            s.line([(a, 2.3), (a + k * .36, 3.15), (a + k * .78, 4.2), (a + k * 1.18, 5.2), (a + k * 1.5, 5.95)], .055, GOLD, .02, n=4, dense=2)
    for j, y in enumerate((3.05, 5.2)):
        for i in range(8):
            a = 2 * pi * (i + .5) / 8
            if abs(sin(a / 2)) > .28:
                s.stud(a, y, .17 if j == 0 else .13, gems[(i + j) % 4], 7, 4, .8, .04)
    s.band(2.3, .12, GOLD)
    s.band(5.95, .1, GOLD)
    with s.on(0, 4.2, .1):
        prism(star(8, 1.02, .72), .16, GOLD, .1)
        circle(.66, .07, "fff0b8 ffffff", (0, 0, .16), 5, 20)
        with group("Glow"), at((0, 0, .15)):
            prism([(.52 * sin(pi * i / 4 + pi / 8), .52 * cos(pi * i / 4 + pi / 8)) for i in range(8)][::-1], .12, "ffb01f fff0a0 ffffff", .2, dome=.14, ang=15)
    with at((0, 6.42, 0)):
        lathe([(.5, -.1), (.55, .05), (.3, .15), (.22, .35), (.34, .45)], GOLD, 14, 30)
        gem((0, .92, 0), .42, gems[1], 0, 0)
    # Vault frame stands behind. Its door hangs open on the left.
    with group("Pad"), at((0, 3.75, -1.55)):
        ringshape = lambda r, m=24: [(r * sin(2 * pi * i / m), r * cos(2 * pi * i / m)) for i in range(m)]
        rim(ringshape(3.62), ringshape(2.62), .55, steel, .5, 24)
        with at((0, 0, .34)):
            rim(ringshape(3.18), ringshape(2.86), .2, GOLD, .5, 24)
        for i in range(12):
            a = pi * (i + .5) / 6
            with at((3.42 * sin(a), 3.42 * cos(a), .34)):
                ball((.16, .16, .12), GOLD, n=7, k=4)
        with at((0, 0, -.3)):
            prism(disc(2.75, 22), .12, "5a2408 a8560c e8a020", .05)
    with group("Lotus"), at((-3.05, 3.75, -.7), ry=.95), at((-.1, 0, 0)):
        with at((-.05, 0, .75), ry=0):
            prism(disc(1.95, 26), .32, steel, .14)
            with at((0, 0, .3)):
                prism(disc(1.5, 24), .12, "3a4468 7484ac c8d8f4", .06)
                circle(1.62, .1, GOLD, n=6, steps=28)
                circle(.72, .1, GOLD, (0, 0, .34), 6, 18)
                for i in range(3):
                    with at(rz=pi * i / 3 + .2):
                        box((0, 0, .32), (.16, 1.75, .16), GOLD, .04)
                        for q in (-1, 1):
                            ball((.15, .15, .13), "a80f3a ff3f68 ffc8d2", (0, q * .9, .32), n=7, k=5)
                prism(disc(.26, 12), .46, GOLD, .08)
            # Bolts slide out of the door edge.
            for i in range(10):
                with at(rz=2 * pi * i / 10), at((0, 2.05, 0)):
                    box((0, 0, 0), (.36, .42, .3), "a8b8d8 f0f8ff", .05)
    # Treasure floods out.
    rng = random.Random(12)
    with group("Mossy1"):
        def heap(t, a):
            r = sin(pi * t / 2) if t < 1 else 1
            f = 1 + .07 * sin(4 * a) + .05 * sin(7 * a + 1)
            y = 1.75 * cos(pi * t / 2) ** 1.1 + .12 if t < 1 else 0
            return (3.75 * r * f * sin(a), y, .1 + 3.45 * r * f * cos(a))
        rows([0, .2, .4, .6, .8, 1, 1.0001], 22, lambda t, a: heap(t, a) if t <= 1 else (0, 0, 0), lambda t, a: shade("ffd64a f5a41c b8620c", min(1, t) + .12 * sin(5 * a)), 40)
    with group("Mossy2"):
        for i in range(24):
            a = rng.uniform(-1.9, 1.9)
            t = rng.uniform(.5, .97)
            p = V(heap(t, a))
            coin(p + V((0, .07, 0)), rng.uniform(.34, .46), GOLD, rng.uniform(.1, .6) * cos(a), 0, -rng.uniform(.1, .6) * sin(a), 9)
    with group("Mossy3"):
        # Stacked bars.
        for x, y, z, q in ((2.55, .55, 1.95, .35), (3.15, .55, 1.6, .35), (2.85, .92, 1.78, .35), (-2.35, .5, 2.4, -.5), (-2.9, .5, 2.05, -.5)):
            with at((x, y, z), ry=q):
                with at(rx=0):
                    prism([(-.27, -.18), (.27, -.18), (.19, .18), (-.19, .18)], .62, "b8640c ffb52a ffe884 fffbdc", .05, ang=20)
        for x, z, n in ((-3.35, .9, 5), (3.6, .55, 4), (.1, 3.5, 2)):
            for j in range(n):
                coin((x, .14 + j * .16, z), .46, GOLD, n=10)
    with group("Mossy4"):
        for i, (x, y, z, r) in enumerate(((-1.35, 1.0, 2.6, .48), (1.45, 1.05, 2.45, .44), (-.45, .72, 3.2, .36), (.75, .75, 3.1, .33), (-2.1, 1.15, 1.75, .34), (2.0, 1.25, 1.5, .36))):
            gem((x, y, z), r, gems[i % 4], .5, -x * .15)
        # Goblet and pearl string.
        with at((-1.95, .62, 3.0), rz=.3, rx=.15):
            lathe([(.3, 0), (.3, .06), (.08, .14), (.07, .42), (.3, .6), (.36, .95), (.28, .95), (.2, .7)], GOLD, 12, 30)
        for i in range(12):
            t = i / 11
            ball(.12, "e8d4ff ffffff", (1.0 + 1.7 * t, .92 - .5 * t + .12 * sin(5 * t), 2.95 + .32 * sin(4 * t)), n=6, k=4)
    with group("Ice"):
        for x, y, z, k in ((-.05, 1.05, 3.0, .32), (2.3, 1.55, 1.75, .26), (-2.75, 1.05, 1.95, .26)):
            with at((x, y, z)):
                prism(star(4, k, k * .25), .06, "ffd45a fffbe0", .04)
    with group("Mossy5"):
        lathe([(4.05, 0), (4.1, .05), (3.95, .14)], "2a1c4a 4f3a80 8064b8", 30, 30)


def viper(path, r, pal, look, k=1, gaze="16d868 d8ffd0", light="Ice", steps=30, n=9, jaw=.42, belly=None):
    """Stone snake: a tapering body, then a wedge head aimed with look=(pitch, yaw)."""
    tube(path, lambda t: r * min(1, .12 + 3.2 * t) * (1 - .22 * max(0, t - .8) * 5) if 0 < t < 1 else 0, pal, n=n, steps=steps, ang=60,
         tint=lambda t, a: shade(pal, .5 + .34 * sin(a) + (.2 if (round(t * steps * .74) + round(a * n / (2 * pi))) % 2 else -.1)))
    end = V(path(1)) if callable(path) else V(path[-1])
    with at(end, rx=look[0], ry=look[1], s=r * k):
        # Upper skull, brow plates, jaw, fangs and tongue.
        prism_pts = [(-.9, -.2), (.9, -.2), (1.25, .8), (.72, 2.25), (0, 2.55), (-.72, 2.25), (-1.25, .8)]
        with at((0, .28, -.35), rx=pi / 2 - .1), at((0, 1.0, 0)):
            prism([(x, y - 1.0) for x, y in prism_pts], .42, pal, .3, dome=.12, ang=40)
        with at((0, -.32, -.2), rx=pi / 2 + jaw), at((0, 1.0, 0)):
            prism([(x * .82, y * .9 - 1.0) for x, y in prism_pts], .24, pal, .18, ang=40)
        ball((.62, .16, .95), "6a1020 d8384c", (0, -.1, 1.1), n=8, k=5)
        for q in (-1, 1):
            with at((q * .72, .72, .95), ry=q * .5, rz=-q * .35):
                box((0, .16, 0), (.72, .24, 1.0), pal, .08)
                with group(light):
                    ball((.27, .24, .36), gaze, (0, -.12, .16), n=8, k=5)
            crystal((q * .42, .08, 1.95), .75, .13, "f0dca8 ffffff", pi, .15, n=5)
        if belly:
            tube([(0, -.15, 1.8), (0, -.25, 2.8), (0, -.1, 3.4)], .1, "a80f2a ff4f60", n=5, steps=5)


def gorgon():
    """Volcanic Ascent: serpents of stone guard the egg on a burning altar."""
    s = Shell(4.1, 2.4, 1.85, .14)
    ash = "3a3440 77707c b8b0b4 f0e8e0"
    jade = "0a3a34 1f7a5c 6fcf94 dcffd0"
    lava = "e02a04 ff7a14 ffd84a"
    basalt = "0f0a14 281c28 4d3a42 806a68"

    def scale(t, a):
        u, v = 14 * a / (2 * pi), t * 14
        return abs(sin((u + v) * pi / 2) * sin((u - v) * pi / 2)) ** .6
    s.draw(lambda t, a: shade(jade, .02 + .6 * t + .4 * scale(t, a) - .06), 30, 42, lambda t, a: .09 * scale(t, a) - .03)
    # Gorgon eye behind heavy lids.
    with s.on(0, 4.1, .02):
        lid = [(1.12 * sin(a), .8 * cos(a) * (.62 + .38 * abs(cos(a)))) for a in (2 * pi * i / 24 for i in range(24))][::-1]
        prism(lid, .2, "7a3208 d98414 ffc23a ffe98a", .12)
        ball((.86, .56, .3), "f4ffd0 ffffff", (0, 0, .1), n=18, k=9)
        with group("Glow"):
            ball((.46, .5, .17), "0fc060 6fff8a f4ffb0", (0, 0, .32), n=16, k=7)
        ball((.12, .43, .1), "04120c", (0, 0, .45), n=9, k=7)
        ball((.09, .1, .05), "ffffff", (-.2, .22, .5), n=6, k=4)
        for k in (-1, 1):
            tube(lambda t: (1.1 * -cos(pi * t), k * (.1 + .56 * sin(pi * t)), .16 + .26 * sin(pi * t)), lambda t: .2 * sin(pi * t) ** .5, jade, .16, 7, 14)
        for i in range(5):
            q = (i - 2) * .42
            with at((1.12 * sin(q), .78 * cos(q) + .02, .12), rz=-q):
                crystal((0, 0, 0), .36, .1, GOLD, 0, .2, n=4)
    s.band(2.2, .13, GOLD, wave=.05, freq=10)
    # A crown of small serpents.
    for i in range(8):
        a = 2 * pi * i / 8 + .2
        f = .92 + .16 * (i % 2)
        x, z = sin(a), cos(a)
        rise = 1.0 + .5 * (i % 2) + .35 * (1 - z)
        pts = [(.35 * x, 5.95, .35 * z), (.95 * f * x, 6.35, .95 * f * z), (1.05 * f * x + .2 * z, 6.4 + rise * .5, 1.05 * f * z - .2 * x), (1.55 * f * x - .1 * z, 6.3 + rise * .95, 1.55 * f * z + .1 * x), (1.95 * f * x, 6.15 + rise, 1.95 * f * z)]
        viper(pts, .19, jade if i % 2 else ash, (.15, a), .92, "ffb01f fff0a0", "Glow", 14, 7, .5)
    # Two great serpents of ash wind up from the altar.
    def climb(a0, a1, y0, y1, out, tail):
        def path(t):
            a = a0 + (a1 - a0) * t
            y = y0 + (y1 - y0) * t ** 1.25
            r = 2.36 + tail * (1 - t) ** 2 + out * max(0, (t - .82) / .18) ** 1.5
            return (r * sin(a), y, r * cos(a))
        return path
    with group("Mossy1"):
        path = climb(-1.1 - 2 * pi * .98, -1.02, 1.3, 4.55, .35, .75)
        viper(path, .4, ash, (.12, -.55), 1.0, steps=52, n=10, belly=True)
    with group("Mossy2"):
        path = climb(1.35 + 2 * pi * .72, 1.0, 1.45, 3.1, .45, .8)
        viper(path, .4, ash, (.05, .5), 1.0, steps=42, n=10, belly=True)
    # Altar tiers in burnt stone with lava in the joints.
    with group("Mossy3"):
        lathe([(3.95, 0), (4.05, .12), (4.05, .52), (3.85, .66)], basalt, 8, 20)
        for i in range(8):
            a = pi * (i + .5) / 4
            with at((3.78 * sin(a), .34, 3.78 * cos(a)), ry=a):
                # Meander frieze.
                for x in (-.85, 0, .85):
                    for q, b, w, h in ((-.24, 0, .08, .3), (0, .12, .5, .08), (.24, .02, .08, .26), (.08, -.09, .3, .07)):
                        box((x + q, b, 0), (w, h, .08), GOLD, .01)
    with group("Mossy4"):
        lathe([(3.1, .62), (3.18, .74), (3.1, 1.12), (2.85, 1.22)], basalt, 8, 20)
        lathe([(1.5, 1.2), (1.55, 1.35), (1.2, 1.6), (1.35, 1.85)], "281c28 6e4a48 b08070", 14, 24)
    with group("Ice"):
        ring(1.2, 2.55, .13, lava, .09, .03, 7, 6, 30)
        for i in range(8):
            a = pi * i / 4
            tube([(2.7 * sin(a), 1.24, 2.7 * cos(a)), (3.12 * sin(a + .03), 1.1, 3.12 * cos(a + .03)), (3.2 * sin(a - .03), .72, 3.2 * cos(a - .03)), (3.75 * sin(a + .04), .7, 3.75 * cos(a + .04)), (4.02 * sin(a), .5, 4.02 * cos(a)), (4.08 * sin(a), .1, 4.08 * cos(a))],
                 lambda t: .12 * (1 - .5 * t) if 0 < t < 1 else 0, lava, .07, 4, 10, lambda t, a=a: (sin(a) * (.3 + t), 1 - .6 * t, cos(a) * (.3 + t)))
    # Fire bowls and petrified shards.
    for k in (-1, 1):
        with group("Mossy5"), at((k * 2.75, .6, 2.45)):
            lathe([(.4, 0), (.42, .1), (.18, .22), (.16, .6), (.3, .7), (.72, 1.0), (.8, 1.2), (.66, 1.22), (.5, 1.05)], "5a2410 b05a1e f0a840 ffe49a", 14, 30)
        with group("Lotus1" if k < 0 else "Lotus2"):
            for x, z, h, r in ((0, 0, .72, .34), (-.26, .1, .46, .22), (.27, -.05, .5, .22)):
                ball((r, h, r), "ffe86a ffa01f ff4a10 c01a20", (k * 2.75 + x, 1.72 + h * .8, 2.45 + z), taper=.5, n=9, k=8)
    with group("Mossy5"):
        for x, z, h, r, q in ((-3.3, -1.3, 2.6, .5, .2), (-2.6, -2.1, 3.3, .55, .1), (3.35, -1.2, 2.3, .5, -.2), (2.6, -2.1, 3.0, .55, -.1), (-3.75, -.3, 1.4, .36, .35), (3.75, -.3, 1.3, .36, -.35)):
            crystal((x, .4, z), h, r, basalt, q, -.08, n=5, tip=.5)


DESIGNS = {
    "Golden": golden, "Titan": titan, "Meteor": meteor, "Void": void, "Gift": gift, "Power": power,
    "Anomaly1": mawbloom, "Anomaly2": wellspring, "Anomaly3": lullaby, "Anomaly4": sarcophagus,
    "Anomaly5": reactor, "Anomaly6": armillary, "Anomaly7": sunhorn, "Anomaly8": aurora,
    "Anomaly9": rotunda, "Anomaly10": arcade, "Anomaly11": vault, "Anomaly12": gorgon,
}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    shots = None
    if "--preview" in args:
        i = args.index("--preview")
        shots = Path(args[i + 1])
        del args[i:i + 2]
    for key in args or DESIGNS:
        groups.clear()
        DESIGNS[key]()
        data = finish(key)
        if shots:
            preview(data, shots / (key + ".jpg"))
