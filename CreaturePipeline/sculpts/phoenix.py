"""Phoenix: a proud fire bird with layered feather wings, a flame crest and long tail plumes with ember eyes."""
import math

import numpy as np
from generators.sculpt import V, mix, noise, ramp, rgb, step
from sculpts._atlas import better_atlas
from sculpts._fire import eye

SIZE, TRIS, VOXEL, SMOOTH, GLOSS = 640, 14500, .085, 4, .16
SHARP = {"rock"}
PIVOTS = {"Wing_L": (1.1, .3, 6.2), "Wing_R": (-1.1, .3, 6.2)}
EYE, EYE_R = (.62, 2.55, 9.0), .3


def weight(c, skin):
    if skin == "eye":
        return 2.6
    if skin == "beak":
        return 1.3
    if skin.startswith("quill") or skin in ("crest", "plume"):
        return .8
    return 1.4 if c[2] > 7.8 else 1.1


def feather(s, a, b, w, skin, sec="Body", m=False, bend=(0, 0, 0), face=(0, 1, 0), rows=6, thick=.13, tip=.5):
    """Flat rounded vane. face = the direction its broad side looks to."""
    a, b = V(a), V(b)
    mid = (a + b) / 2 + V(bend)
    path, rad = [], []
    for i in range(rows + 1):
        t = i / rows
        path.append(a * (1 - t) ** 2 + mid * 2 * t * (1 - t) + b * t * t)
        k = (.5 + .5 * min(1, t * 2.4)) * (1 - max(0, (t - tip) / (1 - tip)) ** 2.2) ** .6 if t < 1 else 0
        rad.append((w * k + .015, w * k * thick + .015))
    s.tube(path, rad, skin, sec, m, 6, 1, face, 1, False)


def wing(s):
    sec = "Wing_L"
    root, elbow, wrist, end = V((.9, .3, 6.3)), V((2.6, -.1, 7.9)), V((4.3, .1, 9.5)), V((5.3, -.1, 10.6))
    s.tube([root, elbow, wrist, end], [(.5, .46), (.38, .34), (.3, .26), (.12, .12)], sec=sec, m=True, n=12)
    arm = lambda t: root.lerp(elbow, t * 3) if t < 1 / 3 else elbow.lerp(wrist, t * 3 - 1) if t < 2 / 3 else wrist.lerp(end, t * 3 - 2)
    # Long flight feathers, then two shorter covert rows in front of and behind them.
    for i in range(12):
        t = i / 11
        a = arm(.1 + .88 * t)
        ang = math.radians(-84 + 118 * t ** 1.25)
        l = 3.3 + 1.7 * math.sin(math.pi * min(1, .25 + t * .72))
        d = V((math.cos(ang), 0, math.sin(ang)))
        feather(s, a + V((0, -.12, 0)), a + d * l + V((0, -.75 - .3 * (1 - t), 0)), .52, "quill:long", sec, True, bend=(.25, .1, .22), rows=6)
    for row, (n, l, w, off) in enumerate(((10, 2.3, .46, .0), (9, 1.35, .42, .1))):
        for i in range(n):
            t = i / (n - 1)
            a = arm(.06 + .86 * t)
            ang = math.radians(-82 + 108 * t ** 1.25)
            d = V((math.cos(ang), 0, math.sin(ang)))
            r = .40 - .26 * t
            for q in (1, -1):
                feather(s, a + V((0, q * (r - .02 + off * .4), .16)), a + d * l * (.85 + .3 * t) + V((0, q * (r * .5 + .08 + off) - .42 * (l / 2.3), 0)), w, "quill:mid" if row == 0 else "quill:top", sec, True, bend=(.1, q * .1, .1), rows=4)


    # Marginal feathers wrap the leading edge.
    for i in range(9):
        t = .03 + .9 * i / 8
        a, r = arm(t), .42 - .28 * t
        ax = (arm(min(1, t + .05)) - arm(t - .03)).normalized()
        up = V((-ax.z, 0, ax.x))
        for q in (1, -1):
            feather(s, a + up * r * .75 + V((0, q * r * .45, 0)), a + ax * .55 - up * .35 + V((0, q * (r + .1), 0)), .34, "quill:edge", sec, True, face=(up.x * .3, q, up.z * .3), bend=(up.x * .1, q * .16, up.z * .1), rows=4, thick=.2)


def sculpt(s):
    better_atlas(weight)
    # Upright teardrop body, swan neck, round head.
    s.tube([(0, -1.9, 3.7), (0, -1.0, 4.4), (0, .1, 5.3), (0, .75, 6.3), (0, 1.0, 7.3), (0, 1.35, 8.3)], [(.5, .5), (1.2, 1.15), (1.6, 1.5), (1.4, 1.3), (.95, .92), (.82, .8)], n=20)
    s.ball((0, 1.1, 5.7), (1.25, 1.05, 1.35))
    s.ball((0, 1.75, 8.95), (.98, 1.05, .92))
    s.ball((.5, 2.1, 8.65), (.45, .55, .45), m=True)
    s.tube([(.2, 2.75, 9.3), (.62, 2.45, 9.5), (.95, 1.75, 9.6)], [(.16, .14), (.26, .16), (.14, .12)], m=True)
    s.ball(EYE, EYE_R, "eye", m=True, n=14, k=10)
    # Hooked beak.
    s.tube([(0, 2.45, 8.95), (0, 3.1, 8.95), (0, 3.65, 8.65), (0, 3.85, 8.1)], [(.44, .34), (.36, .28), (.2, .2), (.03, .03)], "beak", n=10, round_=False)
    s.tube([(0, 2.45, 8.6), (0, 2.95, 8.45), (0, 3.3, 8.3)], [(.34, .16), (.25, .12), (.04, .04)], "beak", n=8, round_=False, per=3)
    # Flame crest and cheek flames.
    for x, f, z, dx, df, dz, w in ((0, 2.0, 9.7, 0, -.9, 2.7, .55), (.25, 1.6, 9.65, .45, -1.5, 2.2, .5), (.4, 1.2, 9.4, .75, -2.0, 1.5, .48), (.3, .9, 9.0, .4, -2.1, .75, .46), (0, 1.0, 9.4, 0, -2.0, 1.7, .55)):
        s.flame((x, f, z - .35), (x + dx, f + df, z + dz), w, "crest", m=x > 0, bend=(.08, -.45, 0), curl=(0, .6, .4), n=8, rows=8)
    for f, z, l in ((1.5, 8.45, 1.0), (1.2, 7.9, 1.05), (.95, 7.3, 1.05)):
        s.flame((.62, f, z), (1.15, f - l, z - .35), .36, "crest", m=True, bend=(.2, -.1, -.2), curl=(0, .1, .3), n=7, rows=5)
    # Breast feathers in overlapping rows.
    for j, z in enumerate((7.35, 6.75, 6.1, 5.4, 4.75)):
        r = (.95, 1.25, 1.42, 1.42, 1.25)[j]
        front = (1.05, 1.1, 1.15, .95, .5)[j]
        for i in range(-3, 4):
            if j % 2 and i == 3:
                continue
            a = math.radians((i + (.5 if j % 2 else 0)) * 25)
            c = V((math.sin(a) * r * .93, front - .1 + math.cos(a) * r * .8 - r * .1, z))
            o = V((math.sin(a), math.cos(a), 0))
            feather(s, c - o * .14, c + o * .2 + V((0, -.15, -.95)), .4, "quill:breast", face=tuple(o), rows=4, thick=.22, bend=tuple(o * .16))
    wing(s)
    # Legs and talons.
    for a, b, c in (((.62, -.1, 4.0), (.75, .1, 2.7), (.75, -.1, .4)),):
        s.tube([a, (.7, 0, 3.4), b], [.62, .52, .28], m=True, n=12)
        s.tube([b, (.75, -.05, 1.5), c], [.2, .16, .2], "beak", m=True, n=8, per=2)
        for dx, df in ((-.42, .85), (0, 1.05), (.42, .85), (0, -.7)):
            s.tube([(.75, -.1, .32), (.75 + dx * .6, -.1 + df * .6, .24), (.75 + dx, -.1 + df, .16)], [.19, .16, .13], "beak", m=True, n=7, per=1)
            s.spike((.75 + dx * .95, -.1 + df * .95, .2), (.75 + dx * 1.35, -.1 + df * 1.4, .02), .12, "claw", m=True, bend=(0, 0, .12), n=6, rows=2)
    # Tail: seven sweeping plumes, the long ones carry an ember eye.
    for x, dx, l, dz, w in ((0, 0, 6.2, 1.0, .6), (.25, 1.1, 5.7, .55, .56), (.45, 2.3, 4.9, .15, .52), (.55, 3.0, 3.7, -.4, .48)):
        a, b = V((x, -1.7, 3.9)), V((x + dx, -1.7 - l, 2.0 + dz))
        s.flame(a, b, w, "plume", m=x > 0, bend=(dx * .1, 0, -1.6), curl=(0, .5, .6), n=8, rows=9, thick=.3)
        if l > 4.5:
            q = a * .10 + b * .90 + V((0, .1, -.32))
            s.ball(q + V((0, 0, .1)), (.34, .52, .2), "ember", m=x > 0, n=12, k=8)
    for x, dx in ((.2, .5), (.5, 1.3)):
        s.flame((x, -1.5, 4.2), (x + dx, -3.8, 3.7), .5, "plume", m=True, bend=(.1, 0, -.4), curl=(0, .2, .3), n=7, rows=6, thick=.35)


def paint(p, n, t, skin, section, cloud):
    x, f, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    if skin == "eye":
        return eye(p, EYE, EYE_R, (.72, .68, 0), [(0, "1a0a08"), (17, "1a0a08"), (21, "fff08a"), (36, "ffd23c"), (52, "ff8a1c"), (64, "7a1c10"), (80, "2a0c0a")], glint=(.75, .5, .5)), None, .8
    if skin == "beak":
        col = ramp([(0, "ffcf4a"), (.6, "f5a623"), (1, "a8551a")], t * .9 + .06 * noise(p, 2, 3))
        if section == "Body":
            col = mix(col, rgb("5a240e"), step(.09, .05, np.sqrt((x - .2) ** 2 + (f - 2.95) ** 2 + (z - 9.12) ** 2)))
            ring = np.abs(np.sin(z * 11)) * (z < 2.6)
            col = mix(col, rgb("a85a1a"), step(.3, 0, ring) * (z < 2.6) * .7)
        return col, None, 0
    if skin == "claw":
        return ramp([(0, "6b2a18"), (1, "2a1214")], t), None, 0
    if skin == "ember":
        return ramp([(0, "ffe88a"), (.35, "ffc62e"), (.55, "ff7a1c"), (.72, "b81e24"), (1, "6b1030")], np.abs(t - .5) * 2), None, .7
    if skin == "crest":
        k = t + .08 * noise(p, 1.3, 2)
        streak = np.sin((x * 3 + f * 2) * 4 + 2 * noise(p, .8, 9))
        col = ramp([(0, "d8330f"), (.25, "ff6a1a"), (.55, "ffa51e"), (.85, "ffd844"), (1, "fff3a0")], k)
        return mix(col, rgb("ff6a14"), step(.5, 1, streak) * .4 * (1 - t)), .03 * streak, .65
    if skin == "plume":
        k = t + .06 * noise(p, 1.2, 2)
        col = ramp([(0, "a81c1a"), (.25, "d8331a"), (.5, "ff6a1a"), (.75, "ffa722"), (1, "ffe05a")], k)
        barb = np.sin(f * 7 + x * 5)
        return mix(col, rgb("b8261a"), step(.55, 1, barb) * .35 * (1 - t)), .04 * barb, .5
    if skin.startswith("quill"):
        kind = skin[6:]
        ramps = {"long": [(0, "a81a1c"), (.35, "e0401a"), (.62, "ff8a1c"), (.85, "ffc62e"), (1, "fff08a")],
                 "mid": [(0, "941a20"), (.45, "d8321c"), (.8, "ff7a1c"), (1, "ffb52a")],
                 "top": [(0, "8a1620"), (.5, "b8221e"), (.85, "e84a1c"), (1, "ff8a24")],
                 "edge": [(0, "7a1420"), (.6, "a81e20"), (1, "e0481c")],
                 "breast": [(0, "c8321a"), (.4, "f0601c"), (.75, "ffa42a"), (1, "ffd860")]}[kind]
        # Barbs run away from the shaft, tips burn.
        barb = np.sin((z * 1.0 + x * .55) * (15 if kind == "long" else 18))
        col = ramp(ramps, t + .05 * noise(p, 1.5, 3))
        col = mix(col, rgb("7a1418"), step(.6, 1, barb) * .28 * (1 - .6 * t))
        return col, .035 * barb, step(.55, 1, t) * (.7 if kind == "long" else .45)
    # Down: scalloped rows shading from crimson back to golden throat.
    a = np.arctan2(p[:, 0], f - .4)
    row = z * 2.6
    k = np.floor(row)
    u = (a * 3.2 / np.pi * 2.4 + .5 * (k % 2)) % 1 - .5
    v = row - k
    edge = v - .62 * (2 * u) ** 2
    scallop = step(0, .3, edge)
    front = step(-.3, .7, n[:, 1])
    col = ramp([(0, "8f1a1e"), (.4, "c42a1c"), (.75, "ee561c"), (1, "ff8f2a")], .3 + .4 * front + .12 * noise(p, .8, 8) + .12 * scallop)
    head = step(8.0, 8.9, z)
    col = mix(col, ramp([(0, "d8381a"), (1, "ff7a22")], .5 + .4 * n[:, 2]), head * .6)
    mask = step(.75, .4, np.sqrt((x - .62) ** 2 + ((f - 2.5) * .8) ** 2 + ((z - 8.95) * 1.2) ** 2)) * (section == "Body")
    col = mix(col, rgb("ffd25a"), mask * .85)
    return col, .06 * scallop * (1 - head * .7), .1
