"""Original eggs for biomes 3 and 5 to 11. Glacier Heart keeps its earlier art.

Run from the repo root:
blender -b -P tools/Eggs/Biomes.py -- Velvet Dune           exports the named designs
blender -b -P tools/Eggs/Biomes.py -- Velvet --preview DIR  also renders a quick check
Exports land in TEMP as <Name>Study.json for tools/Eggs/Import.py --file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Kit import *

# Group names drive motion in OreVisuals: Heart is the shell and Glow its neon trim,
# Ice is neon on the pedestal, MossyN crumbles, SpinY and SpinZ turn, Ivy and Lotus sway.
E = Shell()


# Plush World ---------------------------------------------------------------
def pillow(p, size, pal, trim, yaw=0, tilt=0):
    with at(p, ry=yaw, rz=tilt):
        ball(size, pal, n=16, k=7, power=.52)
        w, h, d = size

        def edge(t):
            a = 2 * pi * t
            f = lambda v: abs(v) ** .52 * (1 if v > 0 else -1)
            return (w * 1.0 * f(sin(a)), 0, d * 1.0 * f(cos(a)))
        tube(edge, .085, trim, n=5, steps=20, loop=True, normal=lambda t: (0, 1, 0))
        for sx in (-1, 1):
            q = (sx * w * .97, 0, d * .97)
            ball(.16, trim, q, n=7, k=5)
            with at(q, rz=sx * .5, rx=-.35):
                ball((.13, .3, .13), trim, (0, -.34, 0), taper=.5, n=7, k=5)


def velvet():
    s = Shell(3.95, 2.55, 2.12)
    pal = "7d1464 c42389 f0489f ff86b8 ffc2d6"

    def quilt(t, a):
        u, v = 6 * a / pi * .5 * 2, t * 11
        return abs(sin((u + v) * pi / 2) * sin((u - v) * pi / 2)) ** .5
    s.draw(lambda t, a: shade(pal, .06 + .72 * t + .24 * quilt(t, a) - .1), 28, 40, lambda t, a: .15 * quilt(t, a) - .06)
    for j, y in enumerate((2.55, 3.45, 4.4, 5.3)):
        for i in range(6):
            a = (i + (.5 if j % 2 else 0)) * pi / 3
            s.stud(a, y, .115, GOLD, 6, 4, lift=.03)
    # Satin bow with a glowing heart brooch.
    satin = "0a7fae 19c3dd 86fff2 e2fffb"
    with s.on(0, 4.3, .22):
        for k in (-1, 1):
            with at((k * .8, .16, .05), rz=-k * .22, ry=k * .25):
                ball((.86, .56, .3), satin, taper=0, n=14, k=9, tint=lambda t, a: shade(satin, t * .8 + .2 * abs(sin(a))))
                for q in (-1, 0, 1):
                    tube([(-k * .62, 0, .16), (-k * .2, q * .16, .3), (k * .3, q * .27, .27)], .055, "0a7fae 19b4d4", .05, 5, 6)
            tube([(k * .1, -.1, .1), (k * .48, -.75, .1), (k * .4, -1.3, .12), (k * .86, -1.86, -.05)],
                 lambda t: .17 + .15 * t if t < .999 else 0, satin, .09)
        with at((0, .08, .32)):
            prism(heart(.5), .16, GOLD, .1, dome=.05)
            with group("Glow"), at((0, 0, .15)):
                prism(heart(.36), .13, "ff2f7d ff8ebb fff0f6", .12, dome=.1)
    # Ruffled lace collars and a crown pompon.
    for y, w, r in ((1.98, .34, .1), (1.72, .3, .14)):
        s.band(y, w, "ffe0c0 fff6e4 ffffff", .13, r, 14, .1, 56, 4)
    s.band(5.98, .15, GOLD, .1)
    s.band(5.86, .26, "ffd9ea ffffff", .1, .06, 10, .06, 40, 4)
    for i in range(7):
        a = 2 * pi * i / 6
        c = (.3 * sin(a), 6.62, .3 * cos(a)) if i < 6 else (0, 6.86, 0)
        ball(.36, "ff9cc9 ffe1ef ffffff", c, n=9, k=6)
    with group("Mossy1"):
        pillow((0, .5, 0), (3.5, .56, 3.0), "6b3fbf 9a6df0 cda9ff e9d8ff", GOLD, .12)
    with group("Mossy2"):
        pillow((0, 1.22, 0), (2.65, .46, 2.4), "12a39a 47e3cc b9fff0", GOLD, -.22)
    with group("Mossy3"):
        pillow((-3.1, .95, 1.15), (1.25, .5, 1.1), "e2811f ffc04f fff0b0", "ffffff ffd8ea", .55, .42)
    with group("Mossy4"):
        pillow((3.15, .9, 1.0), (1.2, .5, 1.1), "d83f8f ff83bb ffd6e8", GOLD, -.5, -.42)
    with group("Lotus"):
        for x, y, z, r in ((-1.5, .72, 3.2, .3), (1.75, .66, 3.1, .34), (.15, .58, 3.5, .26)):
            with at((x, y, z), rx=-.25, rz=x * .2):
                prism(star(5, r * 1.5, r * .82), .15, "ffb21c ffe45c fffbd0", .13, dome=.1)


def button():
    s = Shell(3.8, 2.5, 2.1)
    patches = ("43cbb0 8ff2d2 d6fff0", "ff9a6b ffc493 ffe9cc", "a77be8 cfaaff eedfff", "ffcf4d ffe58e fff8d0", "f2719f ffa6c4 ffdce8")

    def paint(t, a):
        i = int((a / (2 * pi) * 6 + .5) % 6)
        j = 0 if t < .36 else 1 if t < .64 else 2
        return shade(patches[(i * 2 + j * 3) % 5], .12 + t * .8)
    s.draw(paint, 24, 42, lambda t, a: .07 * abs(cos(3 * a)) ** .4 - .03)
    thread = "fff3dc ffffff"
    for i in range(6):
        a = (i + .5) * pi / 3
        for j in range(9):
            y = 1.95 + j * .46
            s.line([(a - .13 / s.rad(y), y - .05), (a, y), (a + .13 / s.rad(y), y + .05)], .05, thread, .04, .04, 4, 2, dense=0)
    for y in (3.05, 4.52):
        for i in range(24):
            a = 2 * pi * i / 24
            s.line([(a - .02, y - .13), (a, y), (a + .02, y + .13)], .05, thread, .04, .04, 4, 2, dense=0)
    # Bear ears.
    for k in (-1, 1):
        with at((k * 1.28, 5.92, 0), rz=-k * .45):
            ball((.72, .78, .4), "d9786a ffab86 ffd5ae", n=14, k=9)
            ball((.44, .48, .16), "ff7fae ffc4da", (0, -.02, .32), n=12, k=7)
    # Button daisy.
    with s.on(0, 4.0, .14):
        for i in range(9):
            with at(rz=2 * pi * i / 9):
                ball((.36, .62, .17), "ff4f92 ff8fbd ffe3ee", (0, .95, .02 + .05 * (i % 2)), n=10, k=7)
        with at((0, 0, .2)):
            prism(disc(.74, 22), .19, "f08a12 ffc22e fff09a", .12)
            tube(lambda t: (.57 * sin(2 * pi * t), .57 * cos(2 * pi * t), .2), .1, "ffb01f fff2a4", n=6, steps=22, loop=True)
        for x, y in ((-.19, -.19), (.19, -.19), (.19, .19), (-.19, .19)):
            ball((.105, .105, .06), "5a2410 8a3a12", (x, y, .39), n=8, k=4)
        with group("Glow"):
            for q in (-1, 1):
                tube([(q * .19, -.19, .4), (0, 0, .5), (-q * .19, .19, .4)], .055, "ff3f8e ff9cc4", n=5, steps=6)
    for k in (-1, 1):
        for q, l in ((.95, 1.15), (1.45, .95)):
            with s.on(k * .52, 3.45, .1, -k * (q + .5)):
                leaf(l, .3, "0c8d6c 34cf7e b8ffa0", .09, .25)
    for x, z, y, r, pal, tw in ((-2.95, .55, 1.15, 1.2, "c9306f ff6d9f ffc2d6", .5), (2.95, .3, 1.05, 1.14, "1b8fc4 4fd0f5 c9f7ff", -.6),
                                (-1.5, 2.6, .82, .86, "e08a17 ffc83f fff3ae", -.3), (1.62, 2.65, .76, .8, "7d47d0 b283ff ead9ff", .8)):
        with group("Mossy" + str(1 + (x > 0) + 2 * (z > 1))), at((x, y, z), rx=tw, rz=tw * .8):
            ball(r, pal, n=12, k=7)
            for j in range(5):
                v = -.62 + j * .32
                ring(r * v, r * sqrt(1 - v * v) + .01, .12 * r, pal, n=4, steps=16)
            for j in range(3):
                with at(rx=pi / 2, rz=.5 + j * .3):
                    ring(0, r * 1.03, .1 * r, pal, n=4, steps=18)
    with group("Mossy5"):
        cloud((0, .62, 0), 1.75, "ffb7d5 ffe3ee ffffff", 3, 1.05)
        cloud((-3.1, .3, -1.6), .95, "ffb7d5 ffe3ee ffffff", 4)
        cloud((3.2, .3, -1.6), .95, "ffb7d5 ffe3ee ffffff", 5)
        cloud((.05, .3, 3.35), .7, "ffb7d5 ffe3ee ffffff", 6)
        for k in (-1, 1):
            tube([(k * 2.2, .9, -.3), (k * 3.3, 2.9, -.5), (k * 4.0, 4.4, -.6)], .1, GOLD, n=6)
            ball(.24, "ff5b98 ffd3e3", (k * 4.0, 4.42, -.6), n=9, k=6)


# Monster Factory -------------------------------------------------------------
COPPER = "6b2415 b9502a f0914a ffd2a0"
STEEL = "232a44 46567d 8aa0c4 dbe8f7"


def rivet_ring(s, y, n, r=.09, pal=GOLD, start=0):
    for i in range(n):
        s.stud(start + 2 * pi * i / n, y, r, pal, 6, 4, lift=.03)


def pipe(pts, r, pal, flange=True):
    tube(pts, lambda t: r if 0 < t < 1 else 0, pal, n=9, normal=lambda t: (.3, .2, 1), steps=14)
    if flange:
        for q in (pts[0], pts[-1]):
            ball((r * 1.45, r * .55, r * 1.45), GOLD, q, n=10, k=5)


def clockwork():
    s = Shell(3.95, 2.5, 2.08)

    def paint(t, a):
        plate = shade("5e1e16 a8432a e0783a ffbd72", t + .07 * sin(4 * a))
        return plate if .3 < t < .74 else shade("142c52 2360a0 4fb0e0", t)
    s.draw(paint, 26, 36)
    for y, w in ((2.86, .13), (5.13, .13)):
        s.band(y, w, GOLD, .11)
        rivet_ring(s, y, 16, .085, "ffdf7a fffbe0")
    for a in (pi / 2, -pi / 2, 2.4, -2.4):
        s.line([(a, 2.9), (a, 3.6), (a, 4.4), (a, 5.1)], .1, GOLD, .03)
    # Clock face with a glowing rim.
    with s.on(0, 4.0, .08):
        prism(disc(1.32, 28), .26, GOLD, .12)
        with at((0, 0, .2)):
            prism(disc(1.06, 26), .12, "fff0cf fffaf0", .06)
        with group("Glow"):
            tube(lambda t: (1.09 * sin(2 * pi * t), 1.09 * cos(2 * pi * t), .27), .075, "19d3ff a9f6ff", n=6, steps=30, loop=True)
            ball(.16, "1fd9ff d9fcff", (0, 0, .4), n=10, k=6)
        for i in range(12):
            with at(rz=pi * i / 6):
                box((0, .83, .33), (.09 if i % 3 else .15, .17 if i % 3 else .28, .06), "3a2030 6b3038", .02)
        for l, w, r in ((.52, .13, .9), (.78, .095, -.62)):
            with at((0, 0, .36), rz=r):
                prism([(-w, -.12), (w, -.12), (w * .8, l * .7), (0, l), (-w * .8, l * .7)], .035, "8a1c2a d8413a", .02)
    # Winding key.
    with at((0, 6.4, 0)):
        lathe([(.42, -.2), (.42, 0), (.2, .1), (.17, .62), (.24, .72)], GOLD, 14)
        for k in (-1, 1):
            tube(lambda t: (k * (.55 + .42 * cos(2 * pi * t)), 1.08 + .38 * sin(2 * pi * t), 0), .135, GOLD, n=8, steps=18, loop=True)
        ball((.25, .27, .2), GOLD, (0, .95, 0), n=9, k=6)
    # Interlocked wheels behind the body turn in Studio.
    for name, x, y, r, teeth, pal in (("SpinZ1", 2.35, 4.75, 1.62, 14, COPPER), ("SpinZ2", -2.62, 3.72, 1.28, 12, GOLD)):
        with group(name), at((x, y, -1.05)):
            prism(gear(teeth, r), .2, pal, .08)
            for i in range(6):
                with at(rz=pi * i / 3):
                    ball((r * .15, r * .15, .08), INK, (0, r * .5, .2), n=9, k=4)
            prism(disc(r * .24, 14), .34, STEEL, .06)
    with group("Mossy1"), at((0, .34, 0), rx=-pi / 2):
        prism(gear(18, 3.75, .12), .34, COPPER, .12, "4a1a14 8f3b22")
    with group("Mossy2"), at((0, .95, 0)):
        lathe([(2.95, -.3), (3.0, .05), (2.7, .22), (2.1, .3), (1.7, .62)], STEEL, 30)
        for i in range(14):
            a = 2 * pi * i / 14
            ball((.13, .09, .13), GOLD, (2.62 * sin(a), .26, 2.62 * cos(a)), n=6, k=4)
    for k, h in ((-1, 2.4), (1, 1.75)):
        with group("Mossy3" if k < 0 else "Mossy4"):
            with at((k * 3.35, .5, .35)):
                lathe([(.62, 0), (.62, h * .7), (.5, h * .82), (.5, h), (.68, h + .06), (.68, h + .3), (.46, h + .3), (.4, h + .1)], COPPER, 16)
                ring(h * .35, .64, .08, GOLD, steps=18)
            pipe([(k * 3.2, .55, 1.2), (k * 3.1, .7, 2.3), (k * 2.0, .6, 2.9), (k * 1.2, .9, 2.35)], .24, STEEL)
    with group("Ice"):
        for k, h in ((-1, 2.4), (1, 1.75)):
            ball((.42, .12, .42), "ff7a18 ffe27a", (k * 3.35, h + .72, .35), n=10, k=4)
        for i in (-1, 0, 1):
            box((i * .8, .42, 3.62 - abs(i) * .1), (.36, .2, .2), "ff9a1f ffe98a", .04, ry=i * .22)


def vat():
    s = Shell(3.8, 2.45, 2.14)

    def paint(t, a):
        drip = .73 + .06 * sin(5 * a + .6) + .04 * sin(9 * a)
        if t > drip:
            return shade("3fae12 8df02a e4ff7a", (t - .66) / .34)
        return shade("2a0f5c 5a22a8 7f35d0 8f45e0", .1 + t * 1.05 + .07 * sin(7 * a + 9 * t))
    s.draw(paint, 36, 40, lambda t, a: .07 if t > .73 + .06 * sin(5 * a + .6) + .04 * sin(9 * a) else 0)
    # Single big eye.
    with s.on(0, 4.35, -.1):
        tube(lambda t: (.98 * sin(2 * pi * t), .98 * cos(2 * pi * t), .22), .15, "2c1158 6d2fc4 b46cff", n=7, steps=26, loop=True)
        ball((.9, .9, .62), "cfe6ff ffffff", n=18, k=12)
        with at((.06, -.02, .5)):
            ball((.5, .5, .2), "ff9d14 ffd83a fff7a0", n=18, k=9)
            ball((.25, .33, .12), "14061f 32104a", (0, 0, .14), n=12, k=7)
        with group("Glow"):
            ball((.13, .15, .06), "ffffff", (-.2, .24, .82), n=8, k=5)
        with at((0, .1, .02), rx=.1):
            tube(lambda t: (1.0 * -cos(pi * t), .25 + .62 * sin(pi * t), .5 + .24 * sin(pi * t)), lambda t: .3 * sin(pi * t) ** .5,
                 "3c1676 7a35cf a95cf2", .16, 8, 18)
    # Grin.
    smile = lambda t: (-.92 + 1.84 * t, 3.04 - .34 * sin(pi * t))
    s.line([smile(i / 8) for i in range(9)], lambda t: .3 * sin(pi * t) ** .45, "18052c 3b0a3e", .03, .09, 8, 22)
    for i in range(7):
        a, y = smile((i + .75) / 7.5)
        with s.on(a, y + .15, .1):
            prism([(-.15, .1), (.15, .1), (.03, -.27 if i % 2 else -.2), (-.03, -.27 if i % 2 else -.2)], .06, "fff2cc ffffff", .03)
    for i in range(4):
        a, y = smile((i + 1.3) / 5.6)
        with s.on(a, y - .2, .1):
            prism([(-.12, -.07), (-.03, .2), (.03, .2), (.12, -.07)], .055, "fff2cc ffffff", .03)
    for k in (-1, 1):
        # Banded horns and ear bolts.
        def horn(t):
            return (k * (.95 + 1.0 * t + .16 * sin(pi * t)), 5.45 + 1.65 * t ** .9, 0)
        tube(horn, lambda t: .38 * (1 - t) ** .75 if t > 0 else 0, "e0742a ffb84a fff2b8", n=9, steps=14,
             tint=lambda t, a: shade("8a3a1c ffb23c ffe89a fffbe0", .35 + .5 * (int(t * 8) % 2) + .15 * sin(a)))
        with at((k * 2.0, 3.9, 0), rz=-k * pi / 2):
            lathe([(.52, 0), (.52, .22), (.3, .3), (.26, .62), (.46, .66), (.46, .86), (.3, .95)], STEEL, 12)
    # Hazard belt.
    y0 = 2.24
    grid(40, 5, lambda t, a: tuple(V(((s.rad(y0 + .2 * sin(a)) + .05 + .09 * cos(a)) * sin(2 * pi * t), y0 + .2 * sin(a), (s.rad(y0 + .2 * sin(a)) + .05 + .09 * cos(a)) * cos(2 * pi * t)))),
         lambda t, a: shade("ffc21a ffe25a", .5 + .5 * sin(a)) if int(t * 20) % 2 else shade("1d1a2e 3a3650", .5 + .5 * sin(a)), 80, True)
    # Vat rim, glowing slime and drips.
    with group("Pad"):
        with at((0, 0, 0)):
            lathe([(3.0, .1), (3.2, .3), (3.0, 1.0), (3.25, 1.12), (3.25, 1.42), (2.85, 1.42), (2.7, 1.1)], STEEL, 32)
        for i in range(16):
            a = 2 * pi * i / 16
            ball((.12, .12, .1), GOLD, (3.26 * sin(a), 1.27, 3.26 * cos(a)), n=6, k=4)
    with group("Ice"):
        ball((2.82, .2, 2.82), "59d81a a8ff36 eaff9a", (0, 1.24, 0), n=28, k=6)
        for a, l in ((-.75, .75), (.1, .95), (.82, .62)):
            x, z = 3.22 * sin(a), 3.22 * cos(a)
            tube([(x * .86, 1.36, z * .86), (x * 1.03, 1.44, z * 1.03), (x * 1.05, 1.1, z * 1.05), (x * 1.06, 1.42 - l, z * 1.06)],
                 lambda t: .2 + .09 * t if 0 < t < 1 else 0, "59d81a a8ff36 eaff9a", n=8, normal=lambda t, x=x, z=z: (z, 0, -x))
        for x, y, z, r in ((-1.9, 1.45, 1.6, .3), (1.7, 1.46, 1.75, .24), (2.3, 1.4, .8, .18)):
            ball(r, "7bea25 eaff9a", (x, y, z), n=10, k=6)
    for k in (-1, 1):
        with group("Mossy1" if k < 0 else "Mossy2"):
            with at((k * 3.75, 0, -.4)):
                lathe([(.8, .05), (.86, .15), (.8, .85), (.86, .95), (.8, 1.05), (.8, 1.75), (.86, 1.85), (.72, 2.0)], "8f2a12 e0641c ffb03a" if k > 0 else STEEL, 18)
            pipe([(k * 3.7, 1.9, -.4), (k * 3.6, 3.0, -.5), (k * 2.7, 3.3, -.4), (k * 2.1, 2.9, -.2)], .22, COPPER)
    with group("Mossy3"):
        for x, z, k, r in ((-2.4, 3.1, .85, .3), (2.5, 3.0, .95, -.35), (3.25, 2.1, .62, .5)):
            box((x, k * .5, z), (k, k, k), "7a4a18 d98a28 ffd060", .1, ry=r, corner=.05)
            with at((x, k * .5, z), ry=r):
                box((0, 0, k * .5), (k * .66, k * .2, .09), INK, .03, rz=.75)
        with at((0, .12, 0)):
            lathe([(4.05, -.12), (4.15, .02), (3.6, .12)], "2b2442 4a4168 746a94", 30)


# Celestial Kingdom ------------------------------------------------------------
CLOUD = "8f9ff0 cfdcff ffffff"


def nebula():
    s = Shell(3.95, 2.5, 2.02)

    def paint(t, a):
        n = noise.noise(V((1.5 * sin(a), 4 * t + .5 * sin(a), 1.5 * cos(a))))
        u = .5 + .5 * sin(2 * a + 8 * t + 3 * n)
        return shade("120a4a 2b17a0 6a2be0 d04bf0 ff8fd8 7fe9ff", .1 + .5 * u * u + .28 * t + .25 * n)
    s.draw(paint, 30, 40)
    rng = random.Random(4)
    with group("Glow"):
        for i in range(20):
            a, y = rng.uniform(-pi, pi), rng.uniform(2.3, 5.8)
            if abs(a) < .55 and 3.0 < y < 5:
                continue
            with s.on(a, y, .03):
                prism(star(4, rng.uniform(.1, .2), .045), .03, "fff4b0 ffffff", .02)
        # Spiral galaxy on the front.
        with s.on(0, 4.05, .1):
            ball((.3, .3, .2), "ffe08a ffffff", n=12, k=7)
            for i in range(3):
                def arm(t, i=i):
                    q = 2 * pi * i / 3 + 3.6 * t
                    r = .24 + .92 * t
                    return (r * cos(q), r * sin(q) * .86, .05 - .1 * t * t)
                tube(arm, lambda t: .15 * (1 - t) ** .5 * min(1, 8 * t) ** .5, "63f0ff e8fdff ffffff", .07, 6, 16)
    # Gold crescent finial.
    with at((0, 6.75, 0)):
        tube(lambda t: (.52 * cos(.6 + 5.1 * t), .52 * sin(.6 + 5.1 * t), 0), lambda t: .2 * sin(pi * t) ** .8, GOLD, .15, 8, 18)
        lathe([(.36, -.62), (.3, -.5), (.12, -.42), (.1, -.3)], GOLD, 12)
        with group("Glow"), at((.12, .02, 0)):
            prism(star(5, .3, .13), .07, "ffe15c fffbd8", .05)
    s.band(2.22, .11, GOLD, wave=.07, freq=8)
    # Tilted planetary rings share one turning group.
    with group("SpinY1"), at((0, 3.95, 0), rz=.3, rx=.16):
        ring(0, 3.2, .3, "b45cff ff9de8 ffe9a8 ffffff", .055, steps=40, tint=lambda t, a: shade("7a3df0 ff7edc ffd36a fff6d0", .5 + .5 * cos(a)))
        ring(0, 3.72, .09, "35d8ff c8fbff", .06, n=5, steps=40)
        for k, pal in ((-1, "0c6fae 21c9e8 a8fff0"), (1, "d0480f ff9a2e ffe28a")):
            with at((k * 3.72, 0, 0)):
                ball(.46, pal, n=14, k=10)
                ring(0, .66, .07, GOLD, .03, steps=20)
    for name, p, k, sd in (("Mossy1", (0, .8, .1), 1.95, 1), ("Mossy2", (-3.0, .62, .95), 1.12, 2), ("Mossy3", (3.05, .6, .9), 1.08, 3), ("Mossy4", (.35, .5, 2.75), 1.0, 7)):
        with group(name):
            cloud(p, k, CLOUD, sd)
    with group("Mossy5"):
        for x, z, h, r in ((-2.9, -.7, 2.3, .22), (-3.55, -.4, 1.5, .5), (2.95, -.7, 2.0, -.24), (3.6, -.4, 1.3, -.55)):
            crystal((x, .7, z), h, .42, "3b1cc0 8a4bff f0a0ff ffffff", r)


def crown():
    s = Shell(4.05, 2.3, 1.92)

    def paint(t, a):
        base = shade("2f5fd8 6fb2ff cfeaff ffffff fff3cf", .08 + t)
        g = max(0, cos(4 * a)) ** 14 * max(0, .5 - abs(t - .32)) * 1.6
        return base.lerp(shade("ffc83c", 0), min(.85, g))
    s.draw(paint, 26, 40)
    for i in range(8):
        a = i * pi / 4
        s.line([(a, 2.45), (a + .2, 2.95), (a + pi / 8, 3.2), (a + pi / 4 - .2, 2.95), (a + pi / 4, 2.45)], .07, GOLD, .03, n=5, dense=2)
    s.band(2.4, .1, GOLD)
    s.band(5.42, .1, GOLD)
    # Star gem.
    with s.on(0, 4.15, .1):
        prism(star(5, 1.22, .58), .2, GOLD, .15, dome=.06)
        with group("Glow"), at((0, 0, .17)):
            prism(star(5, .84, .4), .12, "18a9ff 6fe3ff f2ffff", .16, dome=.24, ang=20)
    # Five-point crown.
    with at((0, 5.92, 0)):
        for y, w in ((0, .17), (.3, .09)):
            ring(y, 1.02, w, GOLD, steps=30)
        ball((.95, .5, .95), "4b22b8 8a4df5 cda2ff", (0, .12, 0), n=16, k=8)
        for i in range(7):
            a = 2 * pi * i / 7
            with at((1.02 * sin(a), .28, 1.02 * cos(a)), ry=a, rx=.14):
                prism([(-.36, 0), (.36, 0), (0, .98)], .1, GOLD, .06)
                ball(.17, "ff4f92 ffd3e3" if i % 2 else "22c8f2 dcffff", (0, 1.06, 0), n=9, k=6)
                ball((.11, .15, .08), "22c8f2 dcffff" if i % 2 else "ff4f92 ffd3e3", (0, .3, .1), n=8, k=5)
    # The egg rests in a golden crescent.
    with group("Pad"):
        c = lambda t: -pi / 2 + (t - .5) * 4.05
        tube(lambda t: (3.15 * cos(c(t)), 4.35 + 3.15 * sin(c(t)), 0), lambda t: .98 * sin(pi * t) ** .8, GOLD, .8, 10, 40,
             tint=lambda t, a: shade("b8560f ffae24 ffdc62 fff8c8", .42 - .36 * cos(a) + .2 * sin(a)))
        for k in (-1, 1):
            for i in range(3):
                q = -pi / 2 + k * (.55 + i * .36)
                with at((3.15 * cos(q), 4.35 + 3.15 * sin(q), .74 - i * .13)):
                    prism(star(5, .27 - i * .035, .12), .09, "fff0a0 ffffff", .06)
    # Star charms hang from the crescent tips.
    for k in (-1, 1):
        with group("Ivy1" if k < 0 else "Ivy2"), at((k * 3.0, 5.35, .18)):
            tube([(0, 0, 0), (k * .03, -.5, .02), (0, -1.0, 0)], .035, GOLD, n=5, steps=5)
            with at((0, -1.28, 0)):
                prism(star(5, .42, .19), .11, "ffb52a ffe880 ffffff", .08, dome=.05)
    for name, p, k, sd in (("Mossy1", (0, .62, .3), 1.75, 11), ("Mossy2", (-2.75, .55, 1.1), 1.1, 12), ("Mossy3", (2.8, .55, 1.0), 1.12, 13), ("Mossy4", (-.3, .42, 2.7), .85, 14)):
        with group(name):
            cloud(p, k, "ffcf9a fff0d4 ffffff", sd)


# Sunbaked Savanna -------------------------------------------------------------
SAND = "7a2f1c b8552f e58a45 ffc67c ffe9b4"


def slab(p, size, seed, pal=SAND, yaw=0):
    boulder(p, size, pal, seed, 12, 7, .16, 30)


def dune():
    s = Shell(3.95, 2.5, 2.04)

    s.draw(lambda t, a: shade("8a2c1a c94f26 f08a3c ffc873 ffeebc", .02 + .95 * t + .05 * sin(3 * a + 5 * t)), 24, 36)
    # Wind-cut dune lines wrap the shell in enamel and gold.
    for y, w, pal, wave, f in ((2.72, .2, "0b8078 1fc4b4 9ff5e2", .13, 4), (3.05, .07, GOLD, .13, 4), (4.95, .17, "c03a1e f2743a ffb978", .11, 5),
                               (5.22, .07, GOLD, .11, 5), (5.6, .13, "0b8078 1fc4b4 9ff5e2", .07, 5)):
        s.band(y, .09, pal, w, wave, f, .0, 40, 6)
    # Teardrop turquoise in a gold mount.
    with s.on(0, 4.15, .08):
        drop = [(.72 * sin(a) * (1 - .3 * cos(a)), .98 * cos(a) + .1) for a in (2 * pi * i / 24 for i in range(24))][::-1]
        prism(drop, .22, GOLD, .12)
        with group("Glow"), at((0, 0, .15)):
            prism([(x * .74, y * .74) for x, y in drop], .13, "0a9aa6 2ce6d2 d2fff4", .2, dome=.2)
        for i in range(9):
            q = -pi * .72 + i * pi * .18
            ball(.09, GOLD, (1.0 * sin(q), 1.12 * cos(q) + .1, .06), n=7, k=4)
    # Aloe crown.
    with at((0, 6.2, 0)):
        for r, m, l, w in ((.95, 8, 1.1, .24), (.5, 6, 1.15, .22), (.12, 3, 1.05, .18)):
            for i in range(m):
                with at(ry=2 * pi * i / m + r), at(rx=r):
                    leaf(l, w, "0b6d5e 2bb37a 9df08a ff9a5c", .09, -.18)
    # Desert bloom around the base, two rows of pointed petals.
    with group("Pad"):
        for m, tilt, l, w, y, pal in ((10, 1.12, 2.7, .82, 1.15, "8c1550 e02c6a ff6f5a ffc35a"), (9, .62, 2.0, .68, 1.2, "c8255a ff5f4d ffa83f fff0a0")):
            for i in range(m):
                with at((0, y, 0), ry=2 * pi * i / m), at((0, 0, 1.15), rx=tilt):
                    leaf(l, w, pal, .13, -.38, 6, 7)
        ball((1.7, .5, 1.7), "0b6d5e 2bb37a", (0, 1.0, 0), n=18, k=6)
    for name, p, size, sd in (("Mossy1", (0, .32, 0), (4.1, .56, 3.7), 2), ("Mossy2", (-3.15, .7, -1.1), (1.35, 1.35, 1.2), 5), ("Mossy3", (3.2, .8, -1.0), (1.25, 1.65, 1.2), 8)):
        with group(name):
            slab(p, size, sd)
    with group("Mossy2"):
        slab((-3.6, .4, .8), (.95, .62, .9), 15)
        # Barrel cactus.
        with at((-3.35, 1.35, 1.15)):
            ball((.72, .74, .72), "0a5e4a 1fa05c 8fe262", n=32, k=10, tint=lambda t, a: shade("0a5e4a 1fa05c 8fe262", t * .7 + .3 * cos(8 * a)))
            for i in range(6):
                with at((0, .66, 0), ry=pi * i / 3), at(rx=.95):
                    leaf(.5, .15, "e02c6a ff8a5a ffe08a", .06, 0, 5, 4)
            ball(.14, "ffc22e fff09a", (0, .78, 0), n=7, k=4)
    with group("Mossy3"):
        slab((3.45, .45, 1.2), (1.0, .66, .95), 21)
        with at((3.3, .95, 1.3)):
            for r, m, l in ((1.05, 8, 1.25), (.5, 6, 1.3)):
                for i in range(m):
                    with at(ry=2 * pi * i / m + r), at(rx=r):
                        leaf(l, .2, "0d7a72 3fc9a0 d6ffb0", .08, -.15, 5, 5)
    with group("Mossy4"):
        for x, z, k, sd in ((-1.9, 3.25, .6, 31), (1.8, 3.3, .55, 32), (.1, 3.75, .42, 33)):
            slab((x, .3, z), (k, k * .62, k), sd, "c86a35 f3a45a ffe0a0")


def relic():
    s = Shell(3.85, 2.45, 2.04)

    def paint(t, a):
        if .13 < t < .3:
            f = abs(((a * 7 / pi) % 1) - .5) * 2
            return shade("0b7f86 25cfc0 9dfff0", t * 2) if (t - .13) / .17 > f else shade("5e1b16 8f2f1e", t * 2)
        return shade("6e1f18 b0401f e8752b ffb455", t + .05 * sin(6 * a))
    s.draw(paint, 36, 56)
    for y in (2.08, 2.88, 5.35):
        s.band(y, .1, GOLD)
    # Sun disc turning behind the egg.
    with group("SpinZ1"), at((0, 4.55, -1.15)):
        prism(star(16, 3.05, 1.9), .13, "d8501a ff9322 ffd04a", .08, dome=.05)
        with at((0, 0, .12), rz=pi / 16):
            prism(star(16, 2.55, 1.75), .1, GOLD, .07)
        tube(lambda t: (2.05 * sin(2 * pi * t), 2.05 * cos(2 * pi * t), .2), .13, "0b8f92 2fe0cf c8fff4", n=6, steps=36, loop=True)
        for i in range(16):
            q = 2 * pi * i / 16
            ball((.12, .12, .1), "0b8f92 2fe0cf c8fff4", (2.62 * sin(q), 2.62 * cos(q), .16), n=7, k=4)
    # Calm sun mask.
    with s.on(0, 4.1, .02):
        prism(star(14, 1.52, 1.12), .16, "e06a14 ffb02a ffe37a", .08)
        prism(disc(1.08, 26), .34, GOLD, .16, dome=.12)
        dark = "5a1c10 8a3214"
        for k in (-1, 1):
            tube([(k * .2, .14, .47), (k * .43, .05, .47), (k * .68, .2, .4)], .075, dark, .06, 6)
            tube([(k * .12, .4, .46), (k * .42, .56, .46), (k * .74, .42, .36)], .085, "ffd95a fff5b0", .1, 6)
            ball((.17, .14, .07), "ff6a3a ff9c5c", (k * .58, -.18, .42), n=8, k=5)
        tube([(0, .42, .47), (0, .1, .57), (0, -.12, .5)], .1, "ffd95a fff5b0", .12, 6)
        tube([(-.36, -.38, .43), (0, -.54, .47), (.36, -.38, .43)], .075, dark, .06, 6)
        with group("Glow"), at((0, .78, .4)):
            prism([(0, -.2), (.15, 0), (0, .2), (-.15, 0)], .07, "12d8cc d8fff8", .05, dome=.06)
    with at((0, 6.2, 0)):
        lathe([(.62, 0), (.68, .12), (.4, .22), (.36, .5), (.6, .6), (.55, .75)], GOLD, 16)
        with group("Glow"):
            ball((.44, .5, .44), "ff5a14 ffb52a fff3a0", (0, 1.05, 0), n=14, k=9)
    # Stepped sandstone shrine.
    for name, w, y, h, pal in (("Mossy1", 6.7, .32, .64, "8a3a22 c9683a f0a45a"), ("Mossy2", 5.2, .88, .5, "a84c2a e08a48 ffc880"), ("Mossy3", 3.8, 1.34, .44, "c0602f f0a45a ffe0a0")):
        with group(name):
            box((0, y, 0), (w, h, w * .88), pal, .12, corner=.1)
            z = w * .44
            for i in range(int(w)):
                x = (i - (int(w) - 1) / 2) * .95
                box((x, y, z), (.46, h * .46, .12), "0b8f92 2fe0cf" if i % 2 else GOLD, .04)
    for k, h in ((-1, 2.7), (1, 2.05)):
        with group("Mossy4" if k < 0 else "Mossy5"):
            box((k * 3.3, .62 + h / 2, .75), (.95, h, .95), "9c4326 d97c42 ffc57a", .1, rz=-k * .05)
            for q in (.35, .72):
                box((k * 3.3, .62 + h * q, .75), (1.08, .2, 1.08), "0b8f92 2fe0cf", .05, rz=-k * .05)
            if k < 0:
                with at((k * 3.36, .62 + h, .75)):
                    lathe([(.5, 0), (.62, .16), (.7, .34), (.55, .34), (.4, .2)], GOLD, 14)
            else:
                box((k * 3.75, .42, 2.45), (.9, .62, .8), "b0502c ec9a55 ffd595", .1, ry=.5, rz=.25)
    with group("Ice"):
        ball((.34, .52, .34), "ff4a12 ff9a24 fff0a0", (-3.36, 3.86, .75), taper=.35, n=10, k=7)


# Frostpine Hollow ---------------------------------------------------------------
SNOW = "8fb8f0 d9ecff ffffff"


def pine(p, k):
    with at(p, s=k):
        lathe([(.16, 0), (.13, .7)], "4a2a30 7a4a42", 8)
        for y, r, h in ((.45, .95, 1.0), (1.05, .74, .95), (1.62, .5, .95)):
            def pos(t, a, y=y, r=r, h=h):
                j = round(t * 5)
                q, v = [(0, .08), (r * .72, .05), (r * (1 + .12 * cos(7 * a)), -.06), (r * .74, .26 + .05 * cos(5 * a)), (r * .3, h * .66), (0, h)][j]
                return (q * sin(a), y + v, q * cos(a))
            grid(5, 14, pos, lambda t, a: shade(("0c4a5c", "0c4a5c", "14808a", "e6f6ff", "ffffff", "ffffff")[round(t * 5)], 0), 50)


def rime():
    s = Shell(3.85, 2.45, 1.98, .15)

    def cut(t, a):
        u = cos(pi * t)
        return s.pt(a + (.5 * pi * 2 / 11 if round(t * 9) % 2 else 0), s.cy - s.h * u)
    # Cut-ice shell: every facet keeps its own shade.
    grid(9, 11, cut, lambda t, a: shade("1246a8 1f8fe0 63d4ff c4f6ff ffffff", .05 + .92 * t + .1 * sin(3 * a + 7 * t)), 8)
    # Snowflake emblem.
    with s.on(0, 4.0, .16):
        prism([(1.06 * sin(pi * i / 3), 1.06 * cos(pi * i / 3)) for i in range(6)][::-1], .13, "0b2f86 1556c0 2f8df0", .1)
        with group("Glow"), at((0, 0, .17)):
            for i in range(6):
                with at(rz=pi * i / 3):
                    box((0, .46, 0), (.13, .86, .12), "a8f2ff ffffff", .04)
                    for k in (-1, 1):
                        with at((0, .55, 0), rz=k * .85):
                            box((0, .17, 0), (.095, .34, .1), "a8f2ff ffffff", .03)
            prism(star(6, .28, .17), .11, "d8fbff ffffff", .05)
    s.band(2.35, .13, "bfe6ff ffffff", wave=.06, freq=9)
    # Shard crown and a tall fan behind the shell.
    ice = "1a62d0 38b8f8 b4f4ff ffffff"
    for i in range(8):
        a = 2 * pi * i / 8
        with at((0, 5.55, 0), ry=a):
            crystal((0, 0, .72), 1.35 if i % 2 else 1.8, .29, ice, rx=.42)
    crystal((0, 5.9, 0), 1.75, .36, ice)
    with group("Mossy5"):
        for x, h, r, q, z in ((-1.55, 4.6, .55, .38, -1.35), (1.55, 5.0, .58, -.36, -1.35), (-2.35, 3.5, .5, .66, -1.0), (2.4, 3.6, .5, -.66, -1.0), (0, 5.2, .5, .05, -1.75)):
            crystal((x, 1.0, z), h, r, "0f3f9c 2a8fe8 8fe8ff ffffff", q)
    for name, p, size, sd in (("Mossy1", (0, .5, 0), (3.7, .8, 3.2), 3), ("Mossy2", (-2.9, .62, 1.0), (1.55, .9, 1.4), 6), ("Mossy3", (3.0, .6, .8), (1.5, .85, 1.4), 9)):
        with group(name):
            boulder(p, size, SNOW, sd, 16, 9, .14, 75)
    with group("Mossy2"):
        pine((-3.2, 1.1, .7), 1.22)
        crystal((-2.3, .9, 2.0), 1.35, .3, ice, .28, .2)
        crystal((-2.7, .8, 2.1), .95, .24, ice, .6, .2)
    with group("Mossy3"):
        pine((3.35, 1.05, .3), .95)
        crystal((2.45, .9, 1.9), 1.55, .32, ice, -.24, .2)
        crystal((2.95, .8, 1.9), 1.0, .25, ice, -.6, .2)
    with group("Mossy4"):
        for x, z, k, sd in ((-1.2, 2.95, .8, 12), (1.0, 3.1, .72, 14), (-.1, 3.4, .5, 16)):
            boulder((x, .34, z), (k, k * .62, k * .8), "4b78c8 9cc8f8 ffffff", sd, 11, 7, .16, 60)
        for k in (-1, 1):
            ball(.36, SNOW, (k * 1.95, .4, 2.95), n=12, k=8)


# Marble Sanctum -------------------------------------------------------------------
MARBLE = "a49ac0 e3dcee fffdfa"


def font():
    s = Shell(4.15, 2.25, 1.85)

    def paint(t, a):
        u = .5 + .5 * sin(2.4 * a + 6 * t)
        return shade("b9a4ec e8d4ff ffffff ffe9f2 ffd0e2", .15 + .5 * t + .35 * u).lerp(shade("8ff2ff", 0), .35 * max(0, sin(3 * a - 7 * t)) ** 2)
    s.draw(paint, 24, 40)
    # Scallop shell standing behind the pearl.
    with at((0, 2.1, -1.25), rx=-.16):
        ribs = 9

        for i in range(ribs):
            q = (i - (ribs - 1) / 2) * .315
            l = 4.55 - .28 * abs(i - 4) ** 1.25
            with at(rz=-q):
                tube(lambda t: (0, .25 + l * t, .55 * sin(pi * t) - .25 * t), lambda t: (.1 + .68 * min(t, .8) ** .9) * (1 if t < .8 else sqrt(max(0, 1 - ((t - .8) / .2) ** 2))) if t > 0 else 0,
                     "d9688f ffa9bd ffe4da fffaf2", .24, 7, 16,
                     tint=lambda t, a: shade("c9587f ff9db8 ffdccf fffdf6", t * .85 + .15 * sin(a)))
                ball(.2, GOLD, (0, l + .27, -.27), n=8, k=5)
    # Gold cradle with a hanging sea gem.
    s.band(2.72, .12, GOLD, wave=.12, freq=8)
    s.band(5.55, .1, GOLD)
    for k in (-1, 1):
        s.line([(k * .1, 5.45), (k * .62, 5.0), (k * .7, 4.2), (k * .38, 3.4), (k * .05, 3.05)], .1, GOLD, .04)
        s.line([(k * .7, 4.2), (k * 1.15, 4.55), (k * 1.3, 4.1), (k * 1.05, 3.85), (k * .95, 4.1)], .075, GOLD, .04)
        for i in range(4):
            s.stud(k * (1.0 + .3 * i), 3.1 + .06 * i, .12, "e8d4ff ffffff", 8, 5, .9, .05)
    with s.on(0, 4.15, .1):
        ball((.62, .82, .3), GOLD, taper=.32, n=18, k=11)
        with group("Glow"):
            ball((.47, .64, .3), "0a6fe0 25c8ff c8fbff", (0, -.02, .14), taper=.32, n=16, k=10)
            ball((.08, .17, .05), "ffffff", (-.16, .2, .4), n=7, k=5)
    with at((0, 6.28, 0)):
        lathe([(.5, 0), (.56, .1), (.3, .2), (.24, .38), (.36, .46)], GOLD, 14)
        ball(.36, "d8c2ff ffffff", (0, .8, 0), n=14, k=9)
    # Two-tier fountain.
    with group("Mossy1"):
        lathe([(3.9, 0), (4.05, .12), (4.05, .3), (3.75, .42), (3.75, .7), (3.95, .8), (3.95, 1.0), (3.6, 1.0), (3.45, .74)], MARBLE, 40)
        ring(.92, 3.97, .07, GOLD, steps=40)
    with group("Mossy2"):
        lathe([(1.0, .7), (.85, 1.1), (1.5, 1.5), (2.4, 1.85), (2.5, 2.1), (2.2, 2.1), (2.0, 1.9)], MARBLE, 30, flute=.045, count=12)
        ring(2.1, 2.45, .08, GOLD, steps=36)
    with group("Pad"):
        water = "0a86d8 2fd0f5 b8fbff"
        ball((3.55, .14, 3.55), water, (0, .8, 0), n=32, k=5)
        ball((2.15, .12, 2.15), water, (0, 2.02, 0), n=28, k=5)
        for i in range(7):
            q = -1.35 + i * .45
            x, z = sin(q), cos(q)
            tube([(2.1 * x, 2.08, 2.1 * z), (2.62 * x, 2.16, 2.62 * z), (2.95 * x, 1.6, 2.95 * z), (3.02 * x, .82, 3.02 * z)],
                 lambda t: .17 + .06 * t if 0 < t < 1 else 0, "4fdcff c8fbff ffffff", .1, 7, 9, lambda t, x=x, z=z: (x, .35, z))
            ball((.34, .1, .34), "c8fbff ffffff", (3.02 * x, .9, 3.02 * z), n=9, k=4)
    with group("Mossy3"):
        for x, z, r in ((-2.9, 2.75, .42), (-3.55, 1.95, .3), (3.0, 2.7, .36), (3.6, 1.85, .46)):
            ball(r, "c9b0f0 f4e8ff ffffff", (x, 1.0 + r * .7, z), n=12, k=8)


def halo():
    s = Shell(3.95, 2.45, 2.02)

    def paint(t, a):
        n = noise.noise(V((2.1 * sin(a), 5.5 * t + 1.3 * sin(a), 2.1 * cos(a))))
        vein = exp(-(n * 9) ** 2)
        return shade("a79fc8 e6e0f0 fffdfa", .25 + .7 * t).lerp(shade("e0962a ffd36a", t), .8 * vein)
    s.draw(paint, 34, 44)
    s.band(2.3, .13, GOLD, wave=.05, freq=12)
    s.band(5.5, .12, GOLD)
    # Royal gem.
    with s.on(0, 4.05, .1):
        prism([(.86 * sin(pi * i / 4 + pi / 8), 1.02 * cos(pi * i / 4 + pi / 8)) for i in range(8)][::-1], .2, GOLD, .13)
        with group("Glow"), at((0, 0, .17)):
            prism([(.6 * sin(pi * i / 4 + pi / 8), .74 * cos(pi * i / 4 + pi / 8)) for i in range(8)][::-1], .13, "4a18d0 9a4dff f0c8ff", .24, dome=.12, ang=15)
    # Laurel branches.
    for k in (-1, 1):
        stem = [(k * .12, 2.72), (k * .62, 2.95), (k * .98, 3.7), (k * .98, 4.5), (k * .7, 5.15)]
        s.line(stem, .07, GOLD, .08)
        for i in range(8):
            u = .08 + i * .125
            x = u * 4
            j = min(3, int(x))
            a = stem[j][0] + (stem[j + 1][0] - stem[j][0]) * (x - j)
            y = stem[j][1] + (stem[j + 1][1] - stem[j][1]) * (x - j)
            for q in (-1, 1):
                with s.on(a, y, .12, -k * (1.25 - 1.55 * u) + q * .72):
                    leaf(.62, .17, "c8741a ffc03c fff0a0", .07, .16, 4, 4)
    # Floating halo.
    with group("SpinY1"), at((0, 7.1, 0), rx=.24):
        ring(0, 1.35, .15, GOLD, .12, steps=36)
        for i in range(12):
            q = pi * i / 6
            with at((1.5 * sin(q), 0, 1.5 * cos(q)), ry=q):
                with at(rx=pi / 2):
                    prism([(-.13, 0), (.13, 0), (0, .55 if i % 2 else .8)], .06, GOLD, .04)
    with group("Glow"):
        ball((.24, .38, .24), "9a4dff f0c8ff", (0, 6.72, 0), n=8, k=6)
    # Column pair, stepped dais and a violet runner.
    for k in (-1, 1):
        with group("Mossy1" if k < 0 else "Mossy2"), at((k * 3.3, .55, -.35)):
            h = 3.5 if k < 0 else 2.75
            box((0, .14, 0), (1.35, .28, 1.35), MARBLE, .06)
            lathe([(.52, .25), (.6, .4), (.46, .52), (.42, h - .1), (.5, h)], MARBLE, 24, flute=.05, count=6)
            for y in (.44, h):
                ring(y, .5, .1, GOLD, steps=20)
            box((0, h + .28, 0), (1.3, .32, 1.1), MARBLE, .07)
            for q in (-1, 1):
                with at((q * .56, h + .1, 0)):
                    prism(disc(.3, 14), .5, GOLD, .07)
                    prism(disc(.13, 10), .56, "b0621a ffd76a", .04)
            ball((.36, .5, .36), "5a22d8 a45cff ecc8ff", (0, h + .85, 0), taper=.3, n=10, k=7)
    with group("Mossy3"):
        lathe([(4.1, 0), (4.2, .1), (4.2, .42), (4.05, .52)], MARBLE, 40)
        ring(.46, 4.1, .07, GOLD, steps=40)
    with group("Mossy4"):
        lathe([(3.1, .45), (3.15, .55), (3.15, .9), (3.0, 1.0)], MARBLE, 36)
        lathe([(2.15, .95), (2.2, 1.05), (2.2, 1.4), (2.0, 1.5), (1.4, 1.75)], MARBLE, 32)
        for y, r in ((.96, 3.06), (1.45, 2.12)):
            ring(y, r, .07, GOLD, steps=36)
    with group("Pad"):
        cloth = "3f12a8 7a2fe8 b47cff"
        tube([(0, 1.5, 1.7), (0, 1.5, 2.2), (0, 1.1, 2.45), (0, 1.06, 3.05), (0, .62, 3.35), (0, .58, 4.0), (0, .2, 4.32), (0, .04, 4.5)],
             lambda t: .72 if 0 < t < 1 else 0, cloth, .06, 8, 28, lambda t: (0, 1, .5), tint=lambda t, a: shade("ffc03c fff0a0", .5) if abs(cos(a)) > .75 else shade(cloth, .5 + .4 * sin(a)))


# Neon Circuit -----------------------------------------------------------------------
CYAN = "08b8e8 4ff5ff e0ffff"
PINK = "e01ab0 ff5fdc ffd8f8"
NIGHT = "0c0f2e 1c2560 3a4ba8"


def circuit():
    s = Shell(3.95, 2.5, 2.02)
    s.draw(lambda t, a: shade("0a0c28 161d58 2a3a94 4a68d0", .05 + .8 * t + .06 * sin(4 * a)), 24, 36)
    for y in (2.35, 5.45):
        s.band(y, .1, "6a86c8 c8dcff ffffff")
    # Routed traces with solder pads. Right angles keep the board language.
    with group("Glow"):
        for k in (-1, 1):
            for path, pal in (([(.62, 4.45), (.95, 4.45), (.95, 5.2)], CYAN), ([(.62, 4.05), (1.25, 4.05), (1.25, 4.7)], PINK), ([(.62, 3.65), (.95, 3.65), (.95, 2.8)], CYAN),
                              ([(1.25, 3.6), (1.25, 2.75)], PINK), ([(1.6, 2.7), (1.6, 3.6), (1.95, 3.6), (1.95, 4.6)], CYAN), ([(1.6, 4.1), (1.6, 5.1)], PINK),
                              ([(2.3, 5.0), (2.3, 4.0), (2.75, 4.0), (2.75, 2.9)], CYAN), ([(.25, 4.95), (.25, 5.3)], CYAN), ([(.25, 3.1), (.25, 2.6)], CYAN)):
                pts = [(k * a, y) for a, y in path]
                s.straight(pts, .055, pal, .025, .045, 5)
                s.stud(*pts[-1], .125, pal, 7, 4, .5, .02)
    # Processor with a live core.
    with s.on(0, 4.05, .1):
        for i in range(4):
            with at(rz=pi * i / 2):
                for j in (-1.5, -.5, .5, 1.5):
                    box((j * .32, 1.02, 0), (.14, .34, .1), GOLD, .03)
        box((0, 0, .06), (1.75, 1.75, .36), "141838 2a3270 4656a8", .1)
        box((0, 0, .22), (1.25, 1.25, .16), "7a94d0 d4e4ff", .05)
        with group("Glow"):
            box((0, 0, .32), (.82, .82, .14), "ff4fd8 ff9cf0 ffffff", .08)
            for x, y in ((-.72, .72), (.72, .72), (-.72, -.72), (.72, -.72)):
                ball((.07, .07, .04), CYAN, (x, y, .25), n=6, k=4)
    # Antenna.
    with at((0, 6.25, 0)):
        lathe([(.62, 0), (.62, .16), (.36, .24), (.3, .45), (.12, .55), (.1, 1.0)], "4a5ca8 a8bcf0 ffffff", 14)
        for k in (-1, 1):
            tube([(k * .3, .25, 0), (k * .75, .75, 0), (k * .95, 1.25, 0)], .07, "4a5ca8 a8bcf0", n=6)
        with group("Glow"):
            ball(.26, PINK, (0, 1.18, 0), n=12, k=8)
            for k in (-1, 1):
                ball(.15, CYAN, (k * .97, 1.32, 0), n=9, k=6)
    # Segmented hologram ring.
    with group("SpinY1"):
        for i in range(8):
            c = 2 * pi * i / 8
            tube(lambda t: (2.15 * sin(c + .56 * t), 6.05, 2.15 * cos(c + .56 * t)), lambda t: .17 if 0 < t < 1 else 0, CYAN if i % 2 else PINK, .04, 6, 6, lambda t: (sin(c + .56 * t), 0, cos(c + .56 * t)))
    # Chip package base.
    with group("Mossy1"):
        box((0, .55, 0), (6.6, .72, 6.0), "11143a 222a6c 4050a8", .12, corner=.15)
        for side in range(4):
            with at(ry=pi * side / 2):
                for i in range(7):
                    x, z = (i - 3) * .82, 3.0 if side % 2 == 0 else 3.3
                    box((x, .55, z + .14), (.34, .24, .5), GOLD, .05)
                    box((x, .25, z + .42), (.34, .5, .16), GOLD, .05)
    with group("Mossy2"):
        lathe([(2.6, .9), (2.6, 1.15), (2.2, 1.25), (2.2, 1.5), (1.6, 1.62)], "2a3478 5a70c8 b8ccff", 8, 20)
    for k in (-1, 1):
        with group("Mossy3" if k < 0 else "Mossy4"):
            h = 1.9 if k < 0 else 1.35
            for i in range(4):
                box((k * 2.62, .9 + h / 2, -1.6 + i * .42), (.95, h, .2), "3a4890 8aa0e0 e0ecff", .05)
            with at((k * 2.5, .9, 1.75)):
                lathe([(.42, 0), (.42, .95), (.36, 1.05)], "a81a88 e83cc0 ff9ce8" if k < 0 else "0a6a9c 18b4dc a0f4ff", 16)
                ring(.16, .42, .05, "c8dcff ffffff", steps=16)
            box((k * 1.35, 1.0, 2.35), (.7, .24, .42), "0a0c22 1c2248", .05)
    with group("Ice"):
        ring(1.32, 2.28, .06, CYAN, steps=32)
        for k in (-1, 1):
            tube([(k * .5, .95, 2.9), (k * .5, .95, 2.2), (k * 1.9, .95, 1.0)], .055, CYAN, n=5)
        tube([(0, .95, 2.9), (0, .95, 1.6)], .055, PINK, n=5)
    with group("Lotus"):
        for x, y, z, q, pal in ((-3.5, 5.6, .2, .34, CYAN), (3.45, 5.95, -.2, .3, PINK), (3.05, 6.75, -.3, .17, CYAN), (-3.1, 6.45, -.2, .2, PINK), (-3.95, 4.75, .1, .16, PINK)):
            box((x, y, z), (q * 2, q * 2, q * 2), pal, .05, rz=.35, ry=.6)


def overclock():
    s = Shell(3.9, 2.45, 2.06)

    def paint(t, a):
        heat = exp(-((t - .47) * 3.4) ** 2)
        return shade("16092c 3a1060 7a1a90 d82a9c", .1 + .5 * t + .1 * sin(6 * a)).lerp(shade("ff5a1c ffb02c", t), .55 * heat * (.6 + .4 * cos(9 * a)))
    s.draw(paint, 28, 44)
    for y in (2.42, 5.3):
        s.band(y, .14, "5a3a88 b088e8 f0dcff", .12)
    with group("Glow"):
        for y in (2.7, 5.05):
            s.band(y, .05, "ff7a18 ffd84a fff8c0")
    # Armour fins hug the shell.
    for i in range(6):
        a = pi / 6 + i * pi / 3
        s.line([(a, 2.5), (a, 3.3), (a, 4.4), (a, 5.25)], lambda t: .24 * sin(pi * t) ** .4, "241040 5a2a9c a868f0", .06, .14, 6)
    # Turbine: fixed housing, turning rotor.
    with s.on(0, 3.95, .16):
        prism(disc(1.34, 28), .16, "180a30 34175c", .06)
        tube(lambda t: (1.3 * sin(2 * pi * t), 1.3 * cos(2 * pi * t), .18), .19, "5a3a88 b088e8 f6e8ff", n=8, steps=32, loop=True)
        for i in range(4):
            q = pi / 4 + i * pi / 2
            ball((.15, .15, .12), GOLD, (1.3 * sin(q), 1.3 * cos(q), .36), n=8, k=5)
        with group("Glow"):
            tube(lambda t: (1.06 * sin(2 * pi * t), 1.06 * cos(2 * pi * t), .22), .06, "ff2fc4 ff9cee", n=6, steps=28, loop=True)
    with group("SpinZ1"), at((0, 3.95, s.rad(3.95) + .42)):
        for i in range(8):
            with at(rz=pi * i / 4):
                tube(lambda t: (.32 * sin(1.5 * t), .16 + .82 * t, .02), lambda t: .2 * sin(pi * (.12 + .82 * t)) ** .5 if 0 < t < 1 else 0,
                     "ff6a1a ffb832 fff2a8", .05, 6, 8, lambda t: (.5, 0, 1))
        ball((.3, .3, .24), "e01ab0 ff7ce4 ffffff", (0, 0, .06), n=12, k=8)
    # Lightning wings.
    for k in (-1, 1):
        with group("East" if k > 0 else "West"):
            for x, y, z, sz, rz, pal in ((3.0, 5.0, -.5, 1.4, -.35, "ff7a14 ffc22a fff6a8"), (3.4, 3.3, -.35, .85, -.75, "e01ab0 ff6cdc ffd8f8")):
                with at((k * x, y, z), rz=k * rz, s=sz):
                    # Two convex halves form one clean bolt outline.
                    prism([(k * a, b) for a, b in [(.05, 1.15), (.66, 1.15), (.2, .02), (.1, -.12), (-.48, -.12)]], .14, pal, .05)
                    prism([(k * a, b) for a, b in [(-.2, .3), (.66, .3), (-.5, -1.3), (-.1, -.12)]], .14, pal, .05)
    # Spark plug crown.
    with at((0, 6.15, 0)):
        lathe([(.72, 0), (.78, .1), (.78, .3), (.5, .42), (.46, .6), (.56, .66), (.46, .74), (.56, .8), (.46, .88), (.3, .96), (.26, 1.2)], "6a48a8 c8a8f4 ffffff", 16)
        with group("Glow"):
            ball((.24, .32, .24), "ff8a18 ffe45a ffffff", (0, 1.4, 0), n=10, k=7)
    # Power-cell base.
    with group("Mossy1"), at((0, .36, 0), rx=-pi / 2):
        prism([(3.95 * sin(pi * i / 4 + pi / 8), 3.95 * cos(pi * i / 4 + pi / 8)) for i in range(8)][::-1], .36, "1c0f38 38206c 6a48a8", .14)
    with group("Mossy2"):
        lathe([(2.95, .68), (2.95, .95), (2.5, 1.05), (2.45, 1.35), (1.75, 1.55)], "3a1a68 7a4ac0 c8a0f8", 8, 20)
    for k in (-1, 1):
        with group("Mossy3" if k < 0 else "Mossy4"):
            for z, h, pal in ((-1.0, 2.0, "b83c0a ff8a1c ffd46a"), (.35, 1.45, "a0148c f040c8 ffb0f0")):
                with at((k * 3.15, .66, z)):
                    lathe([(.56, 0), (.6, .08), (.6, h * .2), (.54, h * .24), (.54, h * .76), (.6, h * .8), (.6, h), (.5, h + .08), (.22, h + .1), (.22, h + .26)], pal, 18)
                    ring(h * .22, .58, .06, "d8c0ff ffffff", steps=18)
                    ring(h * .78, .58, .06, "d8c0ff ffffff", steps=18)
            pipe([(k * 3.1, 1.0, 1.15), (k * 2.9, 1.2, 2.2), (k * 1.8, 1.15, 2.6), (k * 1.3, 1.1, 2.05)], .19, "ff2fa8 ff8ce0 ffe0f8")
    with group("Ice"):
        for i in (-1, 0, 1):
            with at((i * 1.15, .4, 3.7)):
                prism([(.4 * sin(pi * j / 3), .4 * cos(pi * j / 3)) for j in range(6)][::-1], .1, "ff8a18 ffe45a" if i else "ff2fc4 ffc0f4", .08)
        ring(1.2, 2.48, .06, "ff2fc4 ffc0f4", steps=30)


# Gilded Vault -------------------------------------------------------------------------
WOOD = "3a1626 6e2a2c a84c30 d8804a"


def gem(p, r, pal, rx=0, rz=0):
    with at(p, rx, 0, rz):
        def pos(t, a):
            q, y = [(0, -.95), (1, .08), (1, .22), (.62, .58), (0, .58)][round(t * 4)]
            return (r * q * sin(a), r * y, r * q * cos(a))
        grid(4, 8, pos, lambda t, a: shade(pal, .25 + .6 * t + .25 * sin(2 * a)), 10)


def hoard():
    s = Shell(4.25, 2.3, 1.86)

    s.draw(lambda t, a: shade("a84a0a ef8f14 ffc93a ffec90 fffbdc", .04 + .9 * t + .05 * sin(5 * a)), 24, 36)
    # Emerald belts and scrolled filigree.
    for y in (3.25, 5.55):
        s.band(y, .1, "b05a0c ffb62a fff3b0", .2, lift=-.02)
        for i in range(10):
            s.stud(2 * pi * (i + .5) / 10, y, .15, "067a48 14d87c c0ffdc" if i % 2 else "a80f3a ff3f68 ffc8d2", 7, 4, .8, .06)
    for i in range(1, 6):
        a = 2 * pi * i / 6
        s.line([(a - .3, 3.6), (a - .1, 4.3), (a + .25, 4.75), (a + .32, 4.35), (a + .12, 4.2)], .085, "ffd95a fffbe0", .03, n=5)
        s.line([(a + .3, 5.2), (a + .02, 4.95), (a - .28, 4.6), (a - .3, 5.0), (a - .12, 5.1)], .07, "ffd95a fffbe0", .03, n=5)
    # Ruby crest.
    with s.on(0, 4.55, .12):
        prism(disc(.98, 26), .17, "c8650c ffb21f fff0a0", .1)
        tube(lambda t: (.84 * sin(2 * pi * t), .84 * cos(2 * pi * t), .18), .075, "ffd95a fffbe0", n=6, steps=26, loop=True)
        with at((0, 0, .16)):
            prism([(0, -.68), (.52, .1), (.3, .46), (-.3, .46), (-.52, .1)], .12, GOLD, .08)
        with group("Glow"), at((0, 0, .27)):
            prism([(0, -.52), (.39, .08), (.22, .34), (-.22, .34), (-.39, .08)], .1, "d8103c ff4f6a ffc0c8", .16, dome=.1, ang=12)
    with at((0, 6.42, 0)):
        ring(0, .66, .13, GOLD, steps=22)
        for i in range(6):
            a = pi * i / 3
            with at((.66 * sin(a), .05, .66 * cos(a)), ry=a, rx=.16):
                prism([(-.26, 0), (.26, 0), (.1, .5), (0, .72), (-.1, .5)], .08, GOLD, .05)
                ball(.1, ("12c06a b8ffd8", "ff3f68 ffd0d8")[i % 2], (0, .78, 0), n=7, k=5)
        ball((.55, .35, .55), "8a1030 d8203f ff7c88", (0, .05, 0), n=14, k=7)
    # Open chest: front box, raised lid.
    with group("Mossy1"):
        box((0, 1.0, .35), (6.3, 1.75, 3.7), WOOD, .1, corner=.12)
        for y in (.35, 1.75):
            box((0, y, .35), (6.5, .28, 3.9), GOLD, .07, corner=.08)
        for x in (-3.05, -1.55, 1.55, 3.05):
            box((x, 1.02, .35), (.4, 1.8, 3.95), GOLD, .07, corner=.08)
        with at((0, 1.35, 2.35)):
            prism([(-.52, -.55), (.52, -.55), (.6, .35), (.35, .6), (-.35, .6), (-.6, .35)], .14, GOLD, .08)
            ball((.15, .15, .06), INK, (0, .12, .14), n=10, k=5)
            prism([(-.12, -.32), (.12, -.32), (.06, .08), (-.06, .08)], .17, INK, .02)
    with group("Lotus"), at((0, 1.95, -1.5), rx=-.62):
        def lid(t, a):
            x = (t - .5) * 6.3
            y, z = 3.1 * (.5 + .5 * cos(a)), -.75 * sin(a) if sin(a) > 0 else -.12 * sin(a)
            return (x, y, z)
        grid(6, 16, lid, lambda t, a: shade(WOOD, .3 + .4 * cos(a) + .2 * (round(t * 6) % 2)), 45, caps=False)
        for x in (-3.05, -1.55, 1.55, 3.05):
            tube(lambda t: (x, 3.1 * (.5 - .5 * cos(2 * pi * t)), .1 + (.12 * sin(2 * pi * t) if sin(2 * pi * t) > 0 else .84 * sin(2 * pi * t))), .2, GOLD, .1, 5, 20, lambda t: (0, cos(2 * pi * t), -sin(2 * pi * t)), True)
    rng = random.Random(9)
    with group("Pad"):
        ball((2.95, .85, 1.75), "b8560c f59a1c ffd34a", (0, 1.8, .4), n=24, k=8, power=.7)
        for i in range(20):
            q = rng.uniform(-pi, pi)
            f = rng.uniform(.35, 1) ** .5
            x, z = 2.75 * f * sin(q), .45 + 1.55 * f * cos(q)
            coin((x, 1.95 + .75 * (1 - f * f) + rng.uniform(0, .15), z), rng.uniform(.38, .5), GOLD, rng.uniform(-.6, .6), rng.uniform(0, 3), rng.uniform(-.6, .6), 9)
        for x, y, z, r, pal in ((-2.0, 2.45, 1.5, .5, "067a48 14d87c c0ffdc"), (2.05, 2.4, 1.55, .46, "0a50c8 2fa8ff c8f0ff"), (-1.05, 2.45, 2.0, .34, "a80f3a ff3f68 ffc8d2"), (1.1, 2.45, 2.0, .33, "6a18c8 b45cff ecd0ff")):
            gem((x, y, z), r, pal, .5, -x * .15)
    with group("Mossy2"):
        for x, z, n in ((-3.7, 1.9, 5), (-3.0, 2.9, 3), (3.75, 1.8, 4), (3.05, 2.85, 6), (4.0, .6, 2)):
            for j in range(n):
                coin((x + rng.uniform(-.06, .06), .1 + j * .16, z + rng.uniform(-.06, .06)), .52, GOLD, n=9)
        for x, z, q in ((-1.7, 3.35, .3), (.2, 3.5, -.2), (1.6, 3.45, .4), (-4.1, .7, -.3)):
            coin((x, .3, z), .5, GOLD, q * .4, 0, q, 11)
        gem((-.75, .42, 3.4), .4, "067a48 14d87c c0ffdc", .7)
    with group("Mossy3"):
        lathe([(4.3, 0), (4.4, .06), (4.1, .16)], "2a1c3a 4a3560 7a5c90", 32)


def idol():
    s = Shell(3.95, 2.45, 2.08)
    JADE = "064a3c 0b8f62 28cf86 9af7b8"
    s.draw(lambda t, a: shade(JADE, .1 + .75 * t + .1 * noise.noise(V((3 * sin(a), 6 * t, 3 * cos(a))))), 26, 38)
    # Carved guardian face.
    with s.on(0, 4.0, 0):
        for k in (-1, 1):
            tube([(k * .1, .42, .2), (k * .5, .66, .2), (k * 1.0, .62, .02), (k * 1.34, .3, -.32)], lambda t: .2 * sin(pi * t) ** .45, GOLD, .17, 7)
            with at((k * .62, .2, .06), ry=k * .32, rz=k * .1):
                prism([(.5 * sin(a), .27 * cos(a)) for a in (2 * pi * i / 16 for i in range(16))][::-1], .13, "033024 064a3c", .06)
                with group("Glow"):
                    prism([(.37 * sin(a), .17 * cos(a)) for a in (2 * pi * i / 14 for i in range(14))][::-1], .17, "19f08a c8ffe0 ffffff", .07, dome=.05)
                ball((.07, .15, .05), "033024", (0, 0, .2), n=8, k=5)
            ball((.24, .17, .16), "0b8f62 5fe8a0", (k * .24, -.32, .26), n=9, k=6)
            with at((k * .72, -.86, .12), rz=k * .1):
                crystal((0, -.12, .06), .74, .14, "ffe9b8 ffffff", -k * .16, .1, n=8)
            ball((.3, .2, .12), "0fa870 8af4b4", (k * 1.02, -.34, -.12), n=9, k=6)
        tube([(0, .5, .2), (0, 0, .36), (0, -.3, .38)], .2, "0fa870 8af4b4", .2, 7)
        tube([(-.95, -.72, .0), (0, -.86, .22), (.95, -.72, .0)], lambda t: .24 * sin(pi * t) ** .4, "033024 06382c", .1, 7, 14)
        for i in range(5):
            box(((i - 2) * .22, -.8, .3), (.17, .19, .09), "ffe9b8 ffffff", .03)
        with group("Glow"), at((0, 1.02, .02), rx=-.25):
            prism([(0, -.34), (.26, 0), (0, .34), (-.26, 0)], .13, "ff8a14 ffe06a ffffff", .1, dome=.1, ang=15)
        with at((0, 1.02, -.02), rx=-.25):
            prism([(0, -.52), (.42, 0), (0, .52), (-.42, 0)], .1, GOLD, .07)
    # Feathered headdress.
    for i in range(9):
        q = (i - 4) * .33
        l = 2.55 - .2 * abs(i - 4)
        with at((1.25 * sin(q), 4.75 + .95 * cos(q), -.75 - .03 * (i % 2)), rz=-q):
            pal = ("0a6a4c 16c878 b4ffd0", "b83c0a ff8a1c ffe08a", "8a1040 e8305c ffb0b8")[i % 3]
            leaf(l, .42, pal, .11, .1, 7, 8)
            tube([(0, .1, .13), (0, l * .5, .2), (0, l * .86, .14)], .05, GOLD, n=5, steps=5)
            with group("Glow"):
                ball((.12, .16, .07), "19f08a e0fff0", (0, l * .72, .22), n=8, k=5)
    s.band(5.3, .2, GOLD, .15)
    for i in range(9):
        a = (i - 4) * .33
        s.stud(a, 5.3, .13, "0b8f62 9af7b8" if i % 2 else "e8305c ffb0b8", 8, 5, .8, .18)
    for k in (-1, 1):
        with at((k * 2.12, 3.85, .1), ry=k * .95):
            prism(disc(.66, 20), .17, GOLD, .1)
            prism(disc(.4, 16), .25, "0b8f62 4fe89a", .08)
            ball((.13, .13, .08), GOLD, (0, 0, .26), n=8, k=5)
        ball((.13, .42, .13), "0b8f62 9af7b8", (k * 2.28, 2.85, .35), taper=.35, n=8, k=6)
    s.band(2.15, .15, GOLD, .12)
    # Dark vault steps with gold edges.
    stone = "1d1530 3a2c58 655088"
    for name, w, y, h in (("Mossy1", 7.0, .35, .7), ("Mossy2", 5.3, .96, .54), ("Mossy3", 3.9, 1.44, .44)):
        with group(name):
            box((0, y, 0), (w, h, w * .86), stone, .1, corner=.08)
            box((0, y + h * .42, 0), (w + .1, .13, w * .86 + .1), GOLD, .04, corner=.05)
    with group("Ice"):
        for x, y, z, k in ((0, .33, 3.03, 1), (-1.5, .33, 3.03, .8), (1.5, .33, 3.03, .8)):
            with at((x, y, z), s=k):
                for a, b, w, h in ((-.3, 0, .1, .4), (.3, 0, .1, .4), (0, .15, .5, .1), (0, -.15, .24, .1)):
                    box((a, b, 0), (w, h, .06), "12e07c b8ffd8", .02)
    for k in (-1, 1):
        with group("Mossy4" if k < 0 else "Mossy5"):
            box((k * 2.95, 1.35, 1.05), (.95, 1.35, .95), stone, .09)
            with at((k * 2.95, 2.0, 1.05)):
                lathe([(.34, 0), (.38, .12), (.7, .38), (.78, .6), (.62, .6), (.5, .4)], GOLD, 16)
            box((k * 2.95, 1.35, 1.54), (.42, .62, .08), "0b8f62 4fe89a", .04)
            for j in range(3):
                coin((k * 2.6, .12 + j * .16, 3.2), .44, GOLD, n=12)
            gem((k * 3.35, .38, 2.95), .36, "067a48 14d87c c0ffdc", .5)
    with group("Lotus"):
        for k in (-1, 1):
            for x, h, r in ((0, .95, .3), (-.24, .62, .2), (.24, .68, .2)):
                ball((r, h * .62, r), "0fbf6a 5fffa0 f0ffd8", (k * 2.95 + x, 2.65 + h * .45, 1.05), taper=.5, n=9, k=7)


def obsidian():
    shell = Shell(4.05, 2.64, 2.05)
    rock = "120e26 241938 44365e 806599"
    fire = "c31436 ff4821 ffad1e fff28a"
    shell.draw(lambda t,a: shade(rock, .16 + .53*t + .13*cos(8*a+9*t)), 19, 32,
               lambda t,a: .035*cos(8*a+9*t), ang=22)
    with group("Glow"):
        for i in range(7):
            a = 2*pi*i/7
            shell.line([(a+.18,1.66),(a-.13,2.77),(a,3.54),(a-.18,4.14),
                        (a+.12,5.25),(a-.1,6.42)],.09,fire,.055,n=5,dense=1)
        ring(6.34,1.05,.11,fire,steps=24)
    for i in range(7):
        a = 2*pi*i/7
        with at((0,0,0),ry=a):
            with at((0,6.28,1.03),rx=.31):
                lathe([(.34,0),(.38,.31),(.05,1.17 if i%2 else .82)],rock,6)
            gem((0,6.57,1.42),.2,fire,pi/2)
    with shell.on(0,4.15,.22):
        for size,z,pal in [(1.15,0,rock),(.94,.15,GOLD),(.77,.32,fire)]:
            box((0,0,z),(size,size,.29),pal,.1,rz=pi/4)
    with group("Mossy1"):
        lathe([(3.7,0),(3.98,.25),(3.68,.56),(2.83,.77),(2.6,1.27),(2.1,1.47)],rock,16)
    with group("Ice"):
        ring(.64,3.43,.14,fire)
        ring(1.43,2.17,.16,fire)
    for i in range(12):
        with at((0,0,0),ry=i*pi/6):
            with group("Mossy"+str(2+i%4)), at((0,.24,2.93),rx=.25):
                h=1.28+.57*(i%3)+(.9 if 3<=i<=9 else 0)
                lathe([(.67,0),(.76,h*.56),(.52,h),(.12,h*1.17)],rock,6)
                gem((0,h*.53,.74),.38,fire,pi/2)
            with group("SpinY"):
                gem((0,2.49+.46*(i%2),2.71),.21,fire,pi)


DESIGNS = {
    "Obsidian": obsidian,
    "Velvet": velvet, "Button": button, "Clockwork": clockwork, "Vat": vat, "Nebula": nebula, "Crown": crown,
    "Dune": dune, "Relic": relic, "Rime": rime, "Font": font, "Regal": halo, "Circuit": circuit, "Overclock": overclock,
    "Hoard": hoard, "Idol": idol,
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
