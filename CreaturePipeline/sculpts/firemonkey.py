"""Fire Monkey: a cheeky charcoal monkey with a blazing mohawk, a cream face, ember fur cuffs and a torch tail."""
import numpy as np
from generators.sculpt import V, mix, noise, ramp, rgb, step
from sculpts._atlas import better_atlas
from sculpts._fire import eye
from sculpts._magma import magma, plates

SIZE, TRIS, VOXEL, SMOOTH, GLOSS = 640, 12500, .085, 4, .16
SHARP = {"rock"}
PIVOTS = {"Leg_B_L": (.95, -.9, 2.5), "Leg_B_R": (-.95, -.9, 2.5), "Leg_F_L": (1.35, .6, 4.4), "Leg_F_R": (-1.35, .6, 4.4)}
EYE, EYE_R = (.6, 2.3, 7.0), .46


def weight(c, skin):
    if skin == "eye":
        return 2.2
    if skin in ("flame", "tuft"):
        return .8
    return 1.45 if c[1] > 1.4 and c[2] > 5 else 1


def sculpt(s):
    better_atlas(weight)
    # Crouched pear body.
    s.tube([(0, -1.3, 2.3), (0, -.7, 3.0), (0, .1, 4.0), (0, .65, 5.0)], [(1.15, 1.1), (1.4, 1.3), (1.3, 1.2), (1.0, .95)], n=20)
    # Big head: skull, cheeks, brow ridge, muzzle and a wide grin.
    s.ball((0, 1.1, 6.85), (1.75, 1.6, 1.55))
    s.ball((.85, 1.75, 6.25), (.8, .8, .7), m=True)
    s.ball((0, 2.35, 6.15), (1.0, .8, .62))
    s.tube([(0, 2.6, 7.28), (.6, 2.6, 7.5), (1.25, 2.05, 7.65)], [(.24, .2), (.36, .26), (.26, .2)], m=True)
    s.tube([(0, 1.7, 5.55), (0, 2.45, 5.35), (0, 2.85, 5.4)], [(.95, .32), (.8, .27), (.5, .22)], "skin:jaw", n=16)
    s.tube([(0, 1.9, 5.8), (0, 2.6, 5.68), (0, 2.95, 5.68)], [(.82, .3), (.68, .28), (.42, .2)], "mouth", n=12)
    s.tube([(0, 2.2, 5.62), (0, 2.75, 5.58), (0, 3.0, 5.58)], [(.42, .13), (.4, .13), (.22, .08)], "tongue", n=10, per=2)
    s.ball((0, 2.96, 6.52), (.25, .17, .16), "nose", n=10, k=7)
    s.spike((.48, 2.88, 5.98), (.5, 2.93, 5.5), .13, "tooth", m=True, n=7, rows=3)
    for x in (.15,):
        s.ball((x, 2.98, 5.86), (.15, .06, .16), "tooth", m=True, n=8, k=6)
    s.spike((.36, 2.82, 5.5), (.37, 2.9, 5.78), .09, "tooth", m=True, n=6, rows=2)
    s.ball(EYE, EYE_R, "eye", m=True, n=18, k=12)
    # Round ears.
    s.ball((1.85, .95, 6.85), (.62, .24, .72), m=True, rot=(0, 12, -18))
    s.ball((1.92, 1.16, 6.83), (.4, .12, .48), "ear", m=True, rot=(0, 12, -18), n=12, k=8)
    # Blazing hair: a tall mohawk with side tongues.
    for x, f, z, dx, df, dz, w in ((0, 2.0, 8.0, 0, .1, 1.9, .55), (0, 1.4, 8.3, 0, -.5, 2.9, .85), (0, .6, 8.3, 0, -1.3, 2.5, .85), (0, -.1, 7.9, 0, -1.8, 1.6, .75), (0, -.4, 7.2, 0, -1.7, .6, .6),
                                   (.5, 1.5, 8.05, .5, -.4, 1.7, .55), (.65, .7, 8.05, .8, -1.0, 1.7, .6), (.7, 0, 7.7, .8, -1.5, .9, .55), (1.0, .9, 7.7, .85, -.7, .95, .42)):
        s.flame((x, f, z - .45), (x + dx, f + df, z + dz), w, m=x > 0, bend=(.1, -.3, 0), curl=(-.05, .45, .3), n=9, rows=8)
    # Cheek and chest tufts.
    for a, b in (((1.45, 1.2, 6.1), (2.2, .7, 5.65)), ((1.3, 1.1, 5.75), (1.85, .7, 5.1))):
        s.spike(a, b, .32, "tuft", m=True, n=7, flat=.5, bend=(.1, 0, -.1))
    for x, z, l in ((0, 4.95, .85), (.4, 5.05, .75)):
        s.spike((x, 1.35, z), (x * 1.3, 1.75, z - l), .3, "tuft", m=x > 0, n=7, flat=.5, bend=(0, .12, 0))
    # Long arms on their knuckles.
    A = dict(sec="Leg_F_L", m=True)
    s.tube([(1.1, .6, 4.6), (1.7, .7, 3.7), (1.95, .9, 2.6), (1.9, 1.5, 1.4), (1.85, 1.75, .8)], [.66, .56, .5, .58, .46], n=14, **A)
    s.ball((1.85, 1.85, .5), (.62, .6, .44), **A)
    for x in (1.42, 1.78, 2.14):
        s.tube([(x, 2.15, .62), (x, 2.5, .48), (x, 2.55, .22), (x, 2.35, .16)], [.21, .21, .19, .16], "skin:hand", n=9, per=2, **A)
    s.tube([(1.35, 1.75, .6), (1.1, 2.05, .4), (1.15, 2.3, .22)], [.2, .19, .14], "skin:hand", n=9, per=2, **A)
    for a in ((2.35, 1.0, 2.0), (2.1, .75, 1.55), (1.75, .9, 2.0)):
        s.spike(a, (a[0] + (a[0] - 1.9) * .5, a[1] - .75, a[2] + .55), .28, "tuft", n=6, flat=.55, **A)
    # Bent legs, long feet.
    B = dict(sec="Leg_B_L", m=True)
    s.tube([(.9, -.9, 2.6), (1.5, -.2, 2.2), (1.55, -.75, 1.2), (1.5, -.9, .6)], [.85, .8, .5, .42], n=14, **B)
    s.ball((1.5, -.35, .36), (.5, .85, .34), **B)
    for x in (1.2, 1.52, 1.84):
        s.tube([(x, .2, .3), (x + (x - 1.5) * .2, .6, .22)], [.2, .17], "skin:hand", n=9, per=2, **B)
    # Tail lifts a torch.
    s.tube([(0, -1.7, 2.1), (.1, -3.0, 1.7), (.35, -4.1, 2.4), (.4, -4.3, 3.8), (.1, -3.7, 4.9), (0, -3.5, 5.5)], [.42, .36, .33, .31, .29, .3], n=10)
    for dx, df, dz, w in ((0, .1, 2.2, .72), (.55, -.2, 1.4, .5), (-.55, -.1, 1.5, .5), (.05, -.7, 1.3, .48), (0, .65, 1.2, .45)):
        s.flame((dx * .2, -3.5 + df * .2, 5.2), (dx, -3.5 + df, 5.4 + dz), w, bend=(dx * .5, df * .5, -.1), curl=(-dx * .2, 0, 0), n=8, rows=7)


FUR = [(0, "2a1d24"), (.4, "4a3338"), (.75, "6e4c4a"), (1, "a0705e")]


def paint(p, n, t, skin, section, cloud):
    x, f, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    if skin == "eye":
        return eye(p, EYE, EYE_R, (.18, .98, .0), [(0, "1c0a08"), (22, "1c0a08"), (25, "a8320a"), (36, "ff9a18"), (46, "ffc93a"), (50, "5a1a10"), (53, "fff6e4"), (90, "f0dcc4")], glint=(.42, .82, .42)), None, .7
    if skin == "flame":
        k = t + .08 * noise(p, 1.3, 2)
        col = ramp([(0, "d8380f"), (.2, "ff6a18"), (.48, "ff9d1e"), (.78, "ffcf36"), (1, "fff08a")], k)
        streak = np.sin(p @ np.array([5.0, 2.0, 2.0]) + 2 * noise(p, .8, 9))
        return mix(col, rgb("ff6a14"), step(.55, 1, streak) * .35 * (1 - t)), None, .8
    if skin == "tuft":
        return ramp([(0, "5a2a24"), (.45, "c8401a"), (.8, "ff8a20"), (1, "ffd050")], t), None, step(.4, 1, t) * .7
    flat = {"tooth": [(0, "f3dcae"), (1, "fffaf0")], "mouth": [(0, "3a0810"), (1, "8a1a20")], "tongue": [(0, "c03a3a"), (1, "ff7a70")], "nose": [(0, "2a1218"), (1, "6b343a")], "ear": [(0, "e88a5a"), (1, "ffc08a")]}
    if skin in flat:
        return ramp(flat[skin], t), None, 0
    # Short fur strokes follow gravity.
    q = np.sin((x * 1.3 + f * .8) * 11 + 1.8 * noise(p, 1.4, 3)) * np.sin(z * 5.5 + 2.2 * noise(p, 1.2, 7))
    col = ramp(FUR, .42 + .13 * q + .16 * noise(p, .8, 8) + .2 * n[:, 2])
    h = .035 * q
    e, tone, _ = plates(p, cloud, 1.0, "monkey")
    glow = np.zeros(len(p))
    cream = np.zeros(len(p))
    if skin in ("skin:jaw", "skin:hand"):
        cream = np.ones(len(p))
        if skin == "skin:hand":
            col, cream = ramp([(0, "5a3230"), (1, "a8685a")], .5 + .4 * n[:, 2]), cream * 0
    elif section == "Body":
        # Heart shaped face mask, muzzle and belly.
        eyes = np.sqrt(((x - .6) / .78) ** 2 + ((z - 7.0) / .72) ** 2)
        snout = np.sqrt((x / 1.28) ** 2 + ((z - 6.05) / .72) ** 2)
        cream = step(1.06, .94, np.minimum(eyes, snout)) * step(1.35, 1.75, f)
        belly = step(1.05, .9, np.sqrt((x / .85) ** 2 + ((z - 3.6) / 1.25) ** 2)) * step(.1, .4, n[:, 1]) * (z < 5.2) * (f > -.5)
        cream = np.maximum(cream, belly)
        k = step(4.6, 5.4, z) * (f < -3)
        col = mix(col, rgb("c8401a"), k)
        glow = k * .5
    skin_ = ramp([(0, "d88a5a"), (.5, "f7bd86"), (1, "ffdcae")], .5 + .3 * n[:, 2] + .12 * noise(p, 1.4, 3))
    blush = np.exp(-(((x - 1.15) / .3) ** 2 + ((z - 6.25) / .22) ** 2)) * (section == "Body") * (f > 1.4)
    skin_ = mix(skin_, rgb("f2704a"), blush * .6)
    col = mix(col, skin_, cream)
    if section.startswith("Leg") and skin == "skin":
        # Magma cracks on the forearms and shins.
        c, g = magma(col, e, .075 * step(3.2, 2.2, z) * step(.55, .9, z))
        col, glow = c, g
    return col, h * (1 - cream), glow
