"""Fire Horse: a black war horse with a braided mane, bronze harness, molten cracks and hooves wrapped in fire."""
import math

import numpy as np
from generators.sculpt import V, mix, noise, ramp, rgb, step
from sculpts._atlas import better_atlas
from sculpts._fire import eye
from sculpts._magma import lock, magma, plates

SIZE, TRIS, VOXEL, SMOOTH, GLOSS = 640, 14500, .085, 4, .34
SHARP = {"rock"}
PIVOTS = {"Leg_F_L": (1.15, 1.7, 5.3), "Leg_F_R": (-1.15, 1.7, 5.3), "Leg_B_L": (1.1, -2.7, 5.3), "Leg_B_R": (-1.1, -2.7, 5.3)}
EYE, EYE_R = (.62, 4.75, 8.72), .27


def weight(c, skin):
    if skin == "eye":
        return 2.6
    if skin in ("lock", "flame"):
        return .75
    return 1.4 if c[1] > 3.6 and c[2] > 6.8 else 1


def arc(f0, f1, z, r, a0, a1, n=11, top=0):
    """Strap around the barrel: angle 0 is the back line, positive to the left."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        a = math.radians(a0 + (a1 - a0) * t)
        out.append((math.sin(a) * r[0], f0 + (f1 - f0) * abs(a) / math.pi, z + math.cos(a) * r[1]))
    return out


def fire(s, sec, x, f, k):
    """Hoof blaze: a licking crown around the fetlock."""
    for i in range(8):
        a = math.radians(i * 45 + 12)
        dx, df = math.sin(a), math.cos(a)
        h = (2.3, 1.3, 1.9, 1.15, 2.15, 1.4, 1.75, 1.2)[i] * k
        o = (.62, 1.0, .72, 1.05, .6, .95, .7, 1.0)[i] * k
        s.flame((x + dx * .38 * k, f + df * .42 * k, .12), (x + dx * o, f + df * o - .4 * k, h), .44 * k, sec=sec, m=True,
                bend=(dx * .5 * k, df * .5 * k, -.15), curl=(-dx * .35, -df * .3 - .2, .1), side=(df, -dx, 0), n=7, rows=6)


def sculpt(s):
    better_atlas(weight)
    # Barrel, chest, croup and a thick arched neck.
    s.tube([(0, -3.4, 5.5), (0, -2.4, 5.75), (0, -.9, 5.55), (0, .8, 5.6), (0, 2.0, 5.7), (0, 2.7, 5.6)], [(1.05, 1.1), (1.5, 1.5), (1.5, 1.45), (1.55, 1.6), (1.4, 1.5), (.95, 1.05)], n=20)
    s.ball((.7, 2.55, 5.35), (.75, .7, .95), m=True)
    s.ball((.75, -2.7, 5.95), (.95, 1.25, 1.1), m=True)
    s.tube([(0, 1.5, 6.1), (0, 2.6, 7.3), (0, 3.4, 8.5), (0, 3.9, 9.2)], [(1.15, 1.6), (.95, 1.35), (.78, 1.05), (.6, .7)], n=18)
    # Head tucked toward the chest.
    s.ball((0, 4.1, 8.95), (.76, .85, .82))
    s.tube([(0, 4.1, 8.9), (0, 4.85, 8.2), (0, 5.45, 7.3), (0, 5.75, 6.7)], [(.72, .82), (.6, .66), (.46, .48), (.46, .44)], n=16)
    s.ball((.42, 4.0, 8.35), (.36, .7, .72), m=True)
    s.ball((.27, 5.95, 6.75), (.26, .27, .32), m=True)
    s.ball((0, 5.5, 6.42), (.36, .36, .28))
    s.tube([(.28, 5.15, 8.75), (.58, 4.92, 8.98), (.74, 4.45, 9.05)], [(.14, .14), (.22, .16), (.16, .14)], m=True)
    s.ball(EYE, EYE_R, "eye", m=True, n=14, k=10)
    s.tube([(.42, 3.95, 9.55), (.55, 3.95, 10.1), (.62, 4.05, 10.7), (.6, 4.1, 10.95)], [(.24, .16), (.3, .17), (.13, .09), (.02, .02)], "ear", m=True, n=9, up=(0, 1, 0), round_=False, per=2)
    # Mane: a crest over the neck, long side braids and a forelock.
    for i in range(8):
        t = i / 7
        f, z = 4.15 - 3.1 * t, 9.75 - 2.75 * t ** 1.15
        lock(s, (0, f, z - .1), (.1, f - 1.35, z + .35 - .5 * t), .5, lift=.5, thick=.7)
        lock(s, (.3, f, z - .15), (1.0 + .3 * t, f - .95, z - 1.5 - .3 * t), .46, m=True, lift=-.55, wave=.12, side=(0, 1, .3), thick=.5)
    for i, (f, z, l) in enumerate(((3.7, 9.0, 3.4), (3.0, 8.4, 3.7), (2.2, 7.7, 3.2), (1.4, 7.1, 2.4))):
        lock(s, (.72 + i * .1, f, z), (1.45 + i * .1, f + .2, z - l), .4, m=True, lift=-.35, wave=.16, side=(0, 1, 0), thick=.55, rows=9)
        for q in (.34, .52):
            c = V((.78 + i * .1, f, z)).lerp(V((1.5 + i * .1, f + .2, z - l)), q)
            s.tube([c + V((.06, 0, .13)), c + V((.09, 0, 0)), c + V((.1, 0, -.13))], [.2, .25, .2], "gold", m=True, n=7, per=1, round_=False)
    for x, dx in ((.0, .15), (.28, .55), (-.25, -.42)):
        lock(s, (x, 4.3, 9.7), (x + dx, 5.55, 7.75), .32, lift=.45, wave=.1, thick=.45)
    # Bronze harness: chest collar, two girths, saddle ridge, croup strap.
    H = dict(n=6, per=1, round_=False)
    s.tube([(0, 3.28, 5.25), (.8, 3.3, 5.3), (1.5, 2.72, 5.45), (1.98, 1.75, 5.75), (1.8, .85, 6.3), (1.05, .5, 7.1)], [(.09, .24)] * 6, "gold", m=True, n=6, per=2, round_=False)
    s.tube(arc(.35, .5, 5.6, (1.7, 1.75), -180, 180, 21), [(.09, .2)] * 21, "gold", up=(0, 1, 0), **H)
    s.tube(arc(-1.2, -1.0, 5.55, (1.64, 1.68), -180, 180, 21), [(.09, .16)] * 21, "gold", up=(0, 1, 0), **H)
    # Shoulder and saddle plates.
    for f0, f1, r, hi in ((1.75, .55, 1.78, 118), (.2, -1.1, 1.72, 88)):
        grid = []
        for i in range(5):
            u = i / 4
            grid.append([(math.sin(math.radians(12 + (hi - 14 * abs(u - .5) * 2) * j / 6)) * (r + .05 * (1 - abs(2 * u - 1))), f0 + (f1 - f0) * u + .25 * (j / 6) * (1 if f0 > 1 else 0),
                          5.7 + math.cos(math.radians(12 + (hi - 14 * abs(u - .5) * 2) * j / 6)) * (r + .02)) for j in range(7)])
        s.sheet(grid, .12, "plate", m=True)
    s.ball((0, -.45, 7.3), (.85, 1.25, .22), "leather", n=14, k=8)
    s.tube([(-.85, .75, 7.2), (-.5, .95, 7.85), (0, 1.0, 8.15), (.5, .95, 7.85), (.85, .75, 7.2)], [(.13, .2), (.16, .24), (.2, .3), (.16, .24), (.13, .2)], "gold", n=7, per=2)
    s.tube([(-.95, -1.6, 7.15), (-.6, -1.85, 7.8), (0, -1.95, 8.05), (.6, -1.85, 7.8), (.95, -1.6, 7.15)], [(.13, .2), (.16, .24), (.18, .28), (.16, .24), (.13, .2)], "gold", n=7, per=2)
    for a, z in ((-.62, 7.85), (0, 8.3), (.62, 7.85)):
        s.spike((a, .95, z - .1), (a * 1.5, .75, z + .6), .15, "gold", n=6, rows=2)
        s.spike((a, -1.9, z - .2), (a * 1.5, -2.2, z + .4), .15, "gold", n=6, rows=2)
    s.tube([(0, -1.9, 7.25), (.55, -2.7, 7.12), (.95, -3.5, 6.5), (.75, -4.0, 5.9)], [(.07, .15)] * 4, "gold", m=True, up=(0, 0, 1), n=6, per=2)
    for x, f, z in ((1.72, .42, 6.1), (1.68, -1.1, 6.05), (1.5, 1.75, 6.3)):
        s.ball((x, f, z), (.14, .24, .24), "gold", m=True, n=8, k=6)
    s.tube([(1.74, -.3, 5.2), (1.8, -.08, 4.8), (1.78, -.1, 4.35), (1.78, -.55, 4.35), (1.8, -.55, 4.8), (1.74, -.3, 5.2)], [.07] * 6, "gold", m=True, n=5, per=1, round_=False)
    # Halter.
    s.tube([(-.55, 5.1, 7.55), (-.35, 5.55, 7.75), (0, 5.7, 7.85), (.35, 5.55, 7.75), (.55, 5.1, 7.55)], [(.05, .1)] * 5, "gold", n=5, per=2)
    s.tube([(.56, 5.05, 7.55), (.72, 4.4, 8.0), (.74, 3.95, 8.6)], [(.05, .09)] * 3, "gold", m=True, n=5, per=2)
    # Legs: heavy shoulder, clean cannon, broad hoof.
    s.tube([(1.1, 1.75, 5.6), (1.3, 1.8, 4.5), (1.35, 1.75, 3.4), (1.35, 1.75, 2.9), (1.35, 1.7, 1.9), (1.35, 1.85, 1.0)], [(.82, 1.05), (.76, .85), (.54, .56), (.53, .54), (.38, .4), (.48, .48)], sec="Leg_F_L", m=True, n=14)
    s.tube([(1.35, 1.9, 1.0), (1.35, 2.05, .5), (1.35, 2.15, 0)], [.46, .58, .7], "hoof", "Leg_F_L", True, 12, per=1, round_=False)
    s.tube([(1.05, -2.75, 5.8), (1.3, -2.5, 4.7), (1.35, -2.75, 3.7), (1.35, -3.3, 2.9), (1.35, -3.1, 1.9), (1.35, -2.95, 1.0)], [(.95, 1.25), (.86, 1.1), (.6, .68), (.44, .5), (.38, .4), (.48, .48)], sec="Leg_B_L", m=True, n=14)
    s.tube([(1.35, -2.9, 1.0), (1.35, -2.75, .5), (1.35, -2.65, 0)], [.46, .58, .7], "hoof", "Leg_B_L", True, 12, per=1, round_=False)
    fire(s, "Leg_F_L", 1.35, 2.0, 1.05)
    fire(s, "Leg_B_L", 1.35, -2.8, 1.05)
    # Tail: dark strands that ignite.
    for x, dx, l, w in ((0, 0, 4.4, .55), (.22, .45, 3.9, .45), (.12, .2, 3.2, .4)):
        lock(s, (x, -4.0, 6.0), (x + dx, -5.6 - dx * .4, 6.0 - l), w, "tail", m=x > 0, lift=.75, wave=.22, thick=.6, rows=9)


BLACK = [(0, "17141b"), (.35, "2a252f"), (.7, "453d4a"), (1, "766a78")]
BRONZE = [(0, "3a2615"), (.35, "7a5428"), (.65, "b98a48"), (.85, "e6c27c"), (1, "fff0c0")]


def paint(p, n, t, skin, section, cloud):
    x, f, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    if skin == "eye":
        return eye(p, EYE, EYE_R, (.85, .5, .05), [(0, "fff2a0"), (16, "ffd23c"), (34, "ff8a1c"), (52, "d8330f"), (75, "3a0c0a")], glint=(.8, .5, .5)), None, .95
    if skin == "flame":
        k = np.clip(t + .1 * noise(p, 1.4, 2), 0, 1)
        return ramp([(0, "fff08a"), (.25, "ffd23c"), (.5, "ffa01e"), (.78, "ff641a"), (1, "d8330f")], k), None, .9
    if skin == "hoof":
        return ramp([(0, "2a1c1e"), (.5, "a8371a"), (1, "ffb02a")], t), None, step(.2, .8, t)
    if skin in ("gold", "plate"):
        k = .42 + .3 * n[:, 2] + .16 * n[:, 1] + .12 * noise(p, 2.6, 4)
        h = None
        if skin == "plate":
            # Layered lames with raised rims.
            band = (t * 3.0) % 1
            k = k - .3 * step(.16, .02, band) + .2 * step(.8, .95, band)
            h = .1 * step(0, .2, band)
        return ramp(BRONZE, k), h, 0
    if skin == "leather":
        return ramp([(0, "2a1614"), (.6, "5a2a22"), (1, "8a4a34")], .5 + .4 * n[:, 2] + .1 * noise(p, 2, 3)), None, 0
    if skin == "ear":
        return ramp(BLACK, .25 + .5 * t), None, 0
    if skin in ("lock", "tail"):
        v = np.sin((x * 1.4 + f * 1.1) * 8 + z * .7 + 1.5 * noise(p, .8, 3))
        col = ramp(BLACK, .36 + .2 * v + .14 * n[:, 2] + .12 * t)
        col = mix(col, rgb("8a4a3c"), step(.55, 1, t) * .5 * (skin == "lock"))
        glow = np.zeros(len(p))
        if skin == "tail":
            k = np.clip((t - .4) / .6 + .12 * noise(p, 1.6, 6), 0, 1)
            col = mix(col, ramp([(0, "6b1c14"), (.35, "e0451a"), (.7, "ff9a20"), (1, "ffe06a")], k), step(.02, .3, k))
            glow = step(.1, .5, k) * .9
        return col, .06 * v, glow
    e, tone, h = plates(p, cloud, 1.35, "horse", tilt=.02)
    col = ramp(BLACK, .4 + .16 * noise(p, .8, 8) + .22 * n[:, 2] + .05 * noise(p, 3, 5))
    # Cracks appear in a few hot places instead of a full net.
    hot = step(.12, .4, noise(np.stack([x, f, z], -1), .5, 23))
    head = step(3.9, 4.4, f)
    w = .055 * hot * (1 - head)
    if section.startswith("Leg"):
        w = np.maximum(w, .06 * step(4.2, 3.2, z)) * step(.6, 1.0, z)
    h = np.where(w > .02, .1 * step(0, .15, e), .0) + .02 * noise(p, 2.5, 6)
    if section == "Body":
        # Burning tear below the eye and dark nostrils.
        d = np.abs(f - (4.9 + .12 * np.sin(z * 6)) + .28 * (z - 8.0)) + 9 * (z > 8.6) + 9 * (z < 7.7) + 9 * (x < .3) + 9 * (f < 4.5)
        e = np.where(head > .5, d, e)
        w = np.where(head > .5, .05 * step(7.5, 8.4, z), w)
        socket = step(.55, .28, np.sqrt((x - .66) ** 2 + (f - 4.8) ** 2 + (z - 8.72) ** 2))
        col = mix(col, rgb("7a1c10"), socket * .85)
        col = mix(col, rgb("0c080c"), step(.17, .1, np.sqrt((x - .36) ** 2 + (z - 6.85) ** 2 + (f - 6.15) ** 2)))
        col = mix(col, rgb("0c080c"), step(.05, .02, np.abs(z - 6.52 - .12 * (6 - f))) * step(5.2, 5.5, f) * .8)
    col, glow = magma(col, e, w)
    if section.startswith("Leg"):
        k = step(2.1, .9, z + .25 * noise(p, 1.6, 9))
        col = mix(col, ramp([(0, "3a1a1c"), (.6, "a8371a"), (1, "ff7a1c")], k), k * .85)
        glow = np.maximum(glow, k * .6)
    return col, h, glow
