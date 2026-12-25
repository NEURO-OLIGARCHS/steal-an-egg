"""Lava Snake: a hooded cobra of black basalt scales, coiled on itself, with a molten belly and a crown of ember horns."""
import math

import numpy as np
from generators.sculpt import V, mix, noise, ramp, rgb, step
from sculpts._atlas import better_atlas
from sculpts._fire import Curve, eye
from sculpts._magma import magma, plates

SIZE, TRIS, VOXEL, SMOOTH, GLOSS = 640, 12500, .085, 4, .22
SHARP = {"rock"}
PIVOTS = {}
# Tail tip, two coils, then the raised neck.
COIL = [(3.9, 2.0, .55), (3.75, .4, .5), (3.0, -1.6, .62), (1.0, -2.9, .78), (-1.4, -2.7, .88), (-2.9, -1.0, .92), (-2.7, 1.2, .95), (-1.0, 2.35, .98), (1.0, 1.9, 1.25), (1.75, .35, 1.75),
        (.9, -1.1, 2.3), (-.5, -1.25, 3.0), (-.35, -.6, 4.2), (0, -.1, 5.4), (0, .2, 6.6), (0, .7, 7.7), (0, 1.3, 8.35)]
RAD = [.14, .36, .56, .74, .85, .9, .92, .92, .92, .9, .88, .88, .86, .8, .76, .74, .7]
line = Curve(COIL)
EYE, EYE_R = (.72, 2.15, 8.95), .34


def weight(c, skin):
    if skin == "eye":
        return 2.6
    if skin in ("tooth", "ember_spike"):
        return .8
    return 1.5 if c[2] > 7.4 else 1.2 if c[2] > 5 else 1


def sculpt(s):
    better_atlas(weight)
    s.tube(COIL, RAD, n=18, per=6)
    # Hood: a wide shield melting into the neck.
    s.tube([(0, .0, 4.6), (0, .0, 5.5), (0, .1, 6.5), (0, .35, 7.4), (0, .8, 8.2)], [(.7, .45), (1.75, .42), (2.35, .4), (1.95, .4), (.8, .45)], n=26, up=(0, 1, 0), per=5)
    # Wedge head with heavy brows.
    s.ball((0, 1.45, 8.85), (1.12, 1.15, .8))
    s.tube([(0, 1.6, 8.95), (0, 2.6, 8.85), (0, 3.55, 8.6)], [(1.08, .62), (.85, .48), (.52, .34)], n=18)
    s.tube([(.3, 2.95, 9.2), (.75, 2.45, 9.42), (1.1, 1.6, 9.45)], [(.18, .16), (.32, .2), (.22, .18)], m=True)
    s.ball((.8, 1.3, 8.45), (.42, .8, .42), m=True)
    s.tube([(0, 1.3, 8.2), (0, 2.2, 7.75), (0, 3.0, 7.5), (0, 3.3, 7.55)], [(.95, .36), (.78, .26), (.52, .2), (.34, .16)], "skin:jaw", n=16)
    s.tube([(0, 1.5, 8.5), (0, 2.3, 8.25), (0, 3.0, 8.1)], [(.82, .4), (.64, .4), (.38, .3)], "throat", n=12)
    s.tube([(0, 2.0, 8.05), (0, 3.0, 7.9), (0, 3.7, 7.95), (0, 4.1, 8.1)], [(.2, .07), (.18, .06), (.14, .05), (.12, .04)], "tongue", n=7, per=2)
    s.spike((.06, 4.0, 8.08), (.35, 4.65, 8.2), .08, "tongue", m=True, n=5, rows=2)
    s.ball(EYE, EYE_R, "eye", m=True, n=14, k=10)
    s.spike((.42, 3.3, 8.45), (.45, 3.3, 7.65), .15, "tooth", m=True, bend=(0, .14, 0), n=7)
    s.spike((.62, 2.75, 8.5), (.64, 2.8, 8.12), .1, "tooth", m=True, n=6, rows=2)
    s.spike((.3, 3.15, 7.6), (.32, 3.2, 8.0), .1, "tooth", m=True, n=6, rows=2)
    # Ember horns: crown, hood rim, spine.
    for a, b, r, bend in (((.75, 1.1, 9.35), (1.35, -.4, 10.5), .32, (.15, -.1, -.3)), ((.3, .85, 9.5), (.5, -.6, 10.9), .3, (.05, -.15, -.3)), ((1.0, 1.1, 8.8), (1.95, .1, 9.35), .26, (.15, -.05, -.2)),
                          ((0, 3.2, 8.85), (0, 3.15, 9.35), .16, (0, 0, 0))):
        s.spike(a, b, r, "ember_spike", m=a[0] > 0, bend=bend, n=8, rows=5)
    for z, x, l in ((7.55, 1.55, .75), (6.85, 2.05, .85), (6.1, 2.05, .75), (5.35, 1.55, .6)):
        s.spike((x, .1, z), (x + l * .85, -.15, z + l * .55), .24, "ember_spike", m=True, bend=(.05, 0, -.1), n=6, flat=.6)
    for i in range(12):
        t = .1 + i * .072
        q = V(line.at(t))
        d = (V(line.at(min(1, t + .02))) - V(line.at(t - .02))).normalized()
        flat = V((d.x, d.y, 0)).normalized()
        up = (V((0, 0, 1)) - d * d.z).normalized() if abs(d.z) < .75 else V((0, -1, 0))
        r = float(np.interp(t, np.linspace(0, 1, len(RAD)), RAD))
        k = .55 + .45 * r
        s.spike(q + up * (r - .12), q + up * (r + .55 * k) - d * .5 * k, .25 * k, "ember_spike", n=6, flat=.65)
    # Burning tail tip.
    for dx, df, dz, w in ((.1, 2.1, 1.3, .3), (.6, 1.5, .75, .24), (-.45, 1.5, .8, .24), (.1, 1.3, .2, .24)):
        s.flame((3.88, 1.7, .5), (3.9 + dx, 1.8 + df, .55 + dz), w, "flame", bend=(dx * .35, .25, -.12), curl=(0, .1, .25), n=8, rows=7, thick=.6)


ROCK = [(0, "17151b"), (.35, "2b272e"), (.7, "474047"), (1, "7a6d6e")]


def paint(p, n, t, skin, section, cloud):
    x, f, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    if skin == "eye":
        return eye(p, EYE, EYE_R, (.68, .73, 0), [(0, "fff08a"), (22, "ffc62e"), (42, "ff7a18"), (56, "a8260f"), (75, "2a0c0a")], slit=(6, 26), glint=(.72, .5, .55)), None, .9
    if skin == "flame":
        return ramp([(0, "e8461a"), (.3, "ff8a1c"), (.65, "ffc030"), (1, "ffee80")], t + .06 * noise(p, 1.6, 3)), None, .9
    if skin == "throat":
        return ramp([(0, "ffb832"), (.5, "ff6a1c"), (1, "c8321a")], t + .2 * noise(p, 2.2, 3)), None, 1
    if skin == "ember_spike":
        k = t + .1 * noise(p, 2, 7)
        return ramp([(0, "2f2a30"), (.3, "57291f"), (.55, "c8381a"), (.8, "ff8a20"), (1, "ffd75a")], k), None, step(.4, .8, k)
    if skin in ("tooth", "tongue"):
        flat = {"tooth": [(0, "e8a04a"), (.35, "fbe2b0"), (1, "fffaf0")], "tongue": [(0, "ff7a1c"), (1, "ffd23c")]}[skin]
        return ramp(flat, t), None, .8 if skin == "tongue" else 0
    e, tone, h = plates(p, cloud, .62, "snake", warp=.07, tilt=.12)
    arc, off = line.near(p)
    total = line.s[-1]
    r = np.linalg.norm(off, axis=1) + .01
    rise = step(2.6, 4.2, z)
    col = ramp(ROCK, .42 + .16 * tone + .12 * noise(p, .8, 8) + .18 * n[:, 2] + .06 * noise(p, 3, 5))
    w = .045 + .03 * noise(p, .8, 12) + .02 * step(.4, .9, noise(p, .45, 33))
    h = h + .02 * noise(p, 3, 6)
    # Molten belly bands: underside in the coils, front on the raised neck.
    down = np.where(z > 3.4, n[:, 1] * 1.15 - .1, -off[:, 2] / r - .1)
    half = np.interp(z, [3, 4.6, 5.6, 6.6, 7.4, 8.2], [.65, .62, .85, .95, .85, .55])
    belly = step(.3, .5, down) * np.where(z > 3.4, step(half + .07, half - .05, x), 1) * step(8.15, 7.8, z)
    band = np.abs((arc * 1.9) % 1 - .5)
    plate = ramp([(0, "ffd24a"), (.1, "ff8a1c"), (.24, "b8371a"), (.5, "e0702c"), (1, "f5a04a")], step(0, .4, .5 - band))
    # Painted hood eyes glare from behind.
    back = step(.1, .4, -n[:, 1]) * step(4.8, 5.4, z) * step(8, 7.4, z)
    ring = np.sqrt(((x - 1.05) / .55) ** 2 + ((z - 6.6) / .62) ** 2)
    mark = back * step(1.15, 1.0, ring)
    col, glow = magma(col, e, np.maximum(w, 0) * (1 - belly) * (1 - .8 * back * step(1.5, 1.2, ring)) * (skin == "skin") * step(8.3, 7.9, z + .4 * (f > 1.4)))
    col = mix(col, ramp([(0, "1c0a08"), (.3, "1c0a08"), (.42, "ffd23c"), (.75, "ff7a18"), (1, "a8260f")], ring), mark)
    if skin == "skin:jaw":
        belly = step(.0, .5, -n[:, 2])
    col = mix(col, plate, belly)
    glow = np.maximum(np.maximum(glow, mark * .8), belly * step(.3, .45, band) * .9)
    # Heat around the eyes, nostrils.
    hot = np.exp(-(((x - .8) / .4) ** 2 + ((f - 2.2) / .45) ** 2 + ((z - 8.95) / .35) ** 2)) * (section == "Body")
    col = mix(col, rgb("d8431a"), hot * .75)
    col = mix(col, rgb("120a0c"), step(.12, .07, np.sqrt((x - .3) ** 2 + (z - 8.78) ** 2 + (f - 3.82) ** 2)))
    return col, h * (1 - belly) + belly * .1 * step(0, .18, .5 - band), glow
