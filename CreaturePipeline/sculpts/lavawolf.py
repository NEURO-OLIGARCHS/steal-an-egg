"""Lava Wolf: a prowling black-rock wolf with a wavy molten mane, spiked shoulders and burning claws, eyes and jaws."""
import numpy as np
from generators.sculpt import V, mix, noise, ramp, rgb, step
from sculpts._magma import ball_eye, hull, lock, magma, plates, sym

SIZE, TRIS, VOXEL, SMOOTH, GLOSS = 640, 13000, .085, 4, .2
SHARP = {"rock"}
PIVOTS = {"Leg_F_L": (1.3, 1.1, 4.9), "Leg_F_R": (-1.3, 1.1, 4.9), "Leg_B_L": (1.05, -3.1, 4.3), "Leg_B_R": (-1.05, -3.1, 4.3)}


def sculpt(s):
    # Deep chest, tucked waist, low neck.
    s.tube([(0, -4.0, 4.7), (0, -3.1, 4.75), (0, -1.6, 4.65), (0, .3, 4.65), (0, 1.7, 5.0), (0, 2.9, 5.8)], [(.7, .8), (1.1, 1.15), (1.0, 1.05), (1.4, 1.55), (1.35, 1.5), (1.15, 1.2)], n=20)
    s.ball((0, 1.9, 4.3), (.95, 1.0, 1.0))
    s.ball((.5, 2.55, 4.7), (.6, .55, .8), m=True)
    # Skull, cheeks, brows and muzzle.
    s.ball((0, 4.2, 6.95), (1.22, 1.2, 1.0))
    s.tube([(0, 4.7, 6.8), (0, 5.7, 6.62), (0, 6.75, 6.5)], [(.95, .7), (.7, .52), (.52, .42)], n=16)
    s.ball((.3, 6.6, 6.42), (.36, .42, .32), m=True)
    s.tube([(.18, 5.72, 7.1), (.72, 5.28, 7.32), (1.25, 4.5, 7.55)], [(.22, .2), (.36, .24), (.26, .2)], m=True)
    s.ball((1.0, 4.4, 6.3), (.5, .85, .55), m=True)
    s.tube([(0, 3.6, 5.85), (0, 4.7, 5.45), (0, 5.8, 5.12), (0, 6.25, 5.12)], [(1.1, .55), (.8, .34), (.55, .25), (.42, .2)], "skin:jaw", n=16)
    s.tube([(0, 3.9, 6.15), (0, 4.9, 5.98), (0, 5.7, 5.95)], [(.85, .5), (.62, .46), (.42, .3)], "throat", n=12)
    s.tube([(0, 4.6, 5.65), (0, 5.5, 5.48), (0, 6.15, 5.5)], [(.36, .14), (.36, .14), (.18, .08)], "tongue", n=10, per=2)
    s.ball((0, 7.0, 6.72), (.34, .24, .24), "nose", n=12, k=8)
    s.ball((.76, 5.12, 7.0), (.31, .31, .29), "eye", m=True, n=14, k=10)
    for x, f, l, r in ((.2, 6.95, .28, .09), (.42, 6.72, .72, .16), (.55, 6.2, .32, .11), (.64, 5.75, .36, .12), (.75, 5.3, .3, .11)):
        s.spike((x, f, 6.3), (x * 1.02, f + .05, 6.22 - l), r, "tooth", m=True, n=6, rows=3)
    for x, f, l, r in ((.16, 6.3, .24, .08), (.37, 6.15, .55, .14), (.47, 5.65, .28, .1), (.58, 5.2, .28, .1)):
        s.spike((x, f, 5.2 + (6.2 - f) * .2), (x * 1.05, f + .05, 5.35 + (6.2 - f) * .2 + l), r, "tooth", m=True, n=6, rows=3)
    # Chin and cheek shards.
    s.spike((0, 5.9, 5.0), (0, 6.15, 4.45), .24, "fur", n=6)
    for f, z, l in ((5.1, 5.3, .8), (4.3, 5.5, 1.05), (3.6, 5.7, 1.2)):
        s.spike((.75 if f < 5 else .5, f, z), (1.05 if f < 5 else .6, f - l * .75, z - l * .55), .3, "fur", m=True, n=6, flat=.6, bend=(.12, 0, -.12))
    # Ears with a burning inside.
    s.tube([(.72, 4.05, 7.5), (1.0, 3.85, 8.2), (1.2, 3.55, 9.0), (1.27, 3.4, 9.35)], [(.44, .24), (.42, .22), (.2, .12), (.03, .03)], "ear", m=True, n=10, up=(0, 1, .2), round_=False, per=2)
    s.tube([(.78, 4.28, 7.7), (1.0, 4.08, 8.2), (1.17, 3.75, 8.8)], [(.24, .08), (.27, .08), (.04, .03)], "ear_fire", m=True, n=8, up=(0, 1, .2), round_=False, per=2)
    # Mane: a melted core and swept wavy locks.
    s.ball((0, 2.7, 7.1), (1.35, 1.9, 1.45), "skin:mane", rot=(-18, 0, 0))
    s.ball((0, 1.1, 6.5), (1.15, 1.6, 1.15), "skin:mane", rot=(-20, 0, 0))
    s.ball((.75, 2.6, 6.1), (.75, 1.5, 1.2), "skin:mane", m=True)
    for f, z, l, h, w in ((4.0, 7.75, 1.7, 1.0, .5), (3.1, 8.2, 1.9, .85, .55), (2.1, 8.2, 1.9, .5, .55), (1.1, 7.7, 1.9, .3, .52), (.2, 7.1, 1.8, .2, .48), (-.7, 6.4, 1.6, .2, .42)):
        lock(s, (0, f, z), (0, f - l, z + h), w, lift=.35, thick=.6)
    for x, f, z, dx, df, dz, w in ((.55, 3.9, 7.6, .25, -1.9, .85, .48), (.65, 2.9, 7.95, .25, -2.0, .55, .5), (.7, 1.8, 7.75, .25, -2.0, .25, .5), (.65, .8, 7.15, .25, -1.9, .15, .46),
                                   (1.1, 3.6, 7.1, .5, -2.1, .25, .48), (1.2, 2.5, 7.2, .4, -2.1, -.05, .5), (1.05, 1.3, 6.9, .4, -2.0, -.15, .46),
                                   (1.2, 3.4, 6.4, .5, -1.9, -.35, .46), (1.25, 2.4, 6.4, .45, -1.7, -.5, .46), (1.1, 3.2, 5.75, .35, -1.4, -.85, .42), (.8, 3.0, 5.1, .25, -.9, -1.0, .38), (.35, 3.2, 4.9, .1, -.6, -1.1, .34)):
        lock(s, (x, f, z), (x + dx, f + df, z + dz), w, m=True, lift=.3, side=(1, 0, .55) if z < 7 else (1, 0, -.3), thick=.5)
    # Back and hip shards.
    for f, z, l in ((-1.7, 5.6, .85), (-2.6, 5.75, .85), (-3.4, 5.6, .7)):
        s.spike((0, f, z - .15), (0, f - l * .9, z + l * .6), .34, "shard", n=6, flat=.6)
        s.spike((.55, f + .3, z - .3), (.8, f - l * .6, z + l * .35), .32, "shard", m=True, n=6, flat=.6)
    hull(s, [(1.0, -.2, 5.5), (1.35, -.4, 4.9), (1.2, -1.0, 4.4), (.95, -1.4, 5.3), (1.3, -.9, 5.1), (.6, -.8, 5.0), (.7, -.3, 5.8)], m=True, bevel=.06)
    hull(s, [(1.25, -.3, 4.5), (1.3, -.9, 3.9), (1.0, -.4, 3.5), (1.05, -1.2, 4.3), (.6, -.7, 4.1), (1.4, -.55, 4.2)], m=True, bevel=.06)
    # Tail: rock core into flames.
    s.tube([(0, -3.9, 5.0), (0, -4.8, 5.05), (0, -5.7, 5.5)], [.42, .38, .34], n=10)
    for x, dx, df, dz, w in ((0, 0, -1.7, 1.9, .5), (.12, .35, -1.6, 1.0, .42)):
        s.flame((x, -5.0, 5.1), (x + dx, -5.0 + df, 5.1 + dz), w, "tail", m=x > 0, bend=(dx * .3, -.5, -.15), curl=(0, .15, -.1), n=8, rows=7)
    s.flame((0, -5.2, 5.2), (0, -7.0, 5.7), .4, "tail", bend=(0, -.2, -.3), n=8, rows=7)
    # Forelegs.
    F = dict(sec="Leg_F_L", m=True)
    s.ball((1.4, 1.1, 5.0), (.85, 1.15, 1.35), rot=(12, 0, 0), **F)
    s.tube([(1.45, .9, 4.5), (1.65, .45, 3.5), (1.7, .75, 2.5), (1.7, .95, 1.6), (1.7, 1.05, .8)], [(.85, .95), (.72, .8), (.6, .62), (.5, .5), (.52, .5)], n=14, **F)
    s.ball((1.7, 1.45, .5), (.74, .85, .46), **F)
    for x, f in ((1.2, 2.0), (1.53, 2.25), (1.88, 2.25), (2.2, 2.0)):
        s.ball((x, f, .38), (.24, .42, .33), **F)
        s.spike((x, f + .25, .42), (x + (x - 1.7) * .3, f + .95, .04), .2, "claw", bend=(0, .12, .2), n=7, **F)
    hull(s, [(1.9, 1.7, 5.7), (2.3, 1.2, 5.6), (2.35, .6, 4.9), (2.0, 1.8, 4.8), (1.6, 1.4, 6.1), (1.7, .4, 6.0), (2.0, 1.3, 4.2), (1.4, .8, 5.2)], "rock", bevel=.09, **F)
    for x, f, z, dx, df, dz, r in ((1.75, .9, 5.7, .65, -.9, 2.1, .42), (1.95, 1.4, 5.5, .6, -.35, 1.3, .32), (1.7, .25, 5.5, .55, -1.3, 1.25, .36)):
        s.spike((x, f, z - .2), (x + dx, f + df, z + dz), r, "shard", bend=(.12, .1, 0), n=6, flat=.65, up=(1, 0, 0), **F)
    for z, l in ((3.7, 1.0), (3.05, .8), (2.4, .6)):
        s.spike((1.75, .4, z - .1), (1.95, .4 - l, z + l * .45), .28, "fur", bend=(.05, 0, -.12), n=6, flat=.6, **F)
    # Hind legs.
    B = dict(sec="Leg_B_L", m=True)
    s.tube([(1.0, -3.1, 4.6), (1.35, -2.6, 3.6), (1.45, -2.65, 2.75), (1.5, -3.6, 1.95), (1.5, -3.55, 1.2), (1.5, -3.35, .6)], [(1.0, 1.2), (.88, 1.05), (.62, .7), (.42, .46), (.42, .42), (.45, .42)], n=14, **B)
    s.ball((1.5, -3.0, .42), (.62, .74, .4), **B)
    for x, f in ((1.1, -2.5), (1.37, -2.3), (1.66, -2.3), (1.92, -2.5)):
        s.ball((x, f, .32), (.2, .36, .28), **B)
        s.spike((x, f + .2, .36), (x + (x - 1.5) * .3, f + .78, .04), .17, "claw", bend=(0, .1, .16), n=7, **B)
    s.spike((1.5, -3.75, 2.0), (1.6, -4.4, 2.6), .26, "fur", n=6, flat=.6, **B)
    s.spike((1.65, -3.0, 3.4), (1.95, -3.9, 3.9), .32, "fur", n=6, flat=.6, **B)


COAL = [(0, "1e1518"), (.35, "35262a"), (.7, "533c3e"), (1, "87645c")]
FIRE = [(0, "ffd24a"), (.35, "ff9420"), (.7, "f0501a"), (1, "7c2016")]


def strands(p):
    """Wavy hair along the sweep: groove value and hot lines."""
    q = sym(p)
    x, f, z = q.T
    v = z + .32 * f * step(3.0, 1.0, f) + .16 * np.sin(f * 2.9 + z * .6) + .14 * noise(q, .7, 3) + .25 * x
    fine = np.abs((v * 3.1) % 1 - .5) * 2
    band = np.abs((v * 1.28 + .3) % 1 - .5) / 1.28
    return fine, band


def paint(p, n, t, skin, section, cloud):
    x, f, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    if skin == "eye":
        col = ball_eye(p, (.76, 5.12, 7.0), .3, (.55, .85, -.05), [(0, "2a0a06"), (13, "2a0a06"), (18, "ffe05a"), (34, "ffc02c"), (50, "ff7a18"), (66, "b82c10"), (80, "3a1614")], (.75, .6, .4), 7)
        return col, None, .95
    if skin == "tail":
        return ramp([(0, "4a2a28"), (.18, "a83414"), (.4, "ff7a1c"), (.75, "ffc030"), (1, "ffe87a")], t + .06 * noise(p, 1.6, 3)), None, step(.05, .3, t) * .9
    if skin == "throat":
        return ramp([(0, "ffb832"), (.5, "ff7a1c"), (1, "e8481a")], t + .2 * noise(p, 2.2, 3)), None, 1
    if skin == "claw":
        return ramp([(0, "f0501a"), (.35, "ff8a20"), (.75, "ffd23c"), (1, "fff08a")], t), None, 1
    if skin == "ear_fire":
        return ramp([(0, "ffb02a"), (.6, "ff6a1c"), (1, "b83214")], t), None, 1
    flat = {"tooth": [(0, "e07a34"), (.35, "f8dca0"), (1, "fff6dc")], "tongue": [(0, "c23a18"), (1, "ff9434")], "nose": [(0, "120c0e"), (1, "3c2e32")],
            "ear": [(0, "3a2a2e"), (.6, "4d383a"), (1, "775650")], "shard": [(0, "a8371a"), (.16, "46302f"), (.6, "3a2a2e"), (1, "8a6a62")], "fur": [(0, "35262a"), (.6, "4d383a"), (1, "87645c")]}
    if skin in flat:
        return ramp(flat[skin], t + .05 * noise(p, 2.5, 5)), .02 * noise(p, 5, 6) if skin in ("shard", "fur", "ear") else None, step(.2, .02, t) * .6 * (skin == "shard")
    e, tone, h = plates(p, cloud, .92, "wolf", tilt=.14, stretch=(1, .85, 1))
    grain = noise(p, 3, 5)
    base = .4 + .13 * tone + .14 * noise(p, .9, 8) + .1 * grain + .16 * n[:, 2]
    if skin in ("lock", "skin:mane"):
        fine, band = strands(p)
        col = ramp(COAL, .5 + .32 * (fine - .5) + .1 * noise(p, .9, 8) + (.25 * step(.6, 1, t) if skin == "lock" else 0))
        heat = step(-.25, .25, noise(sym(p), .75, 17) + .12) * (step(1.0, .7, t) if skin == "lock" else 1)
        col, glow = magma(col, band, .085 * heat, .5)
        return col, .07 * fine, glow
    col = ramp(COAL, base)
    h = h + .03 * grain
    snout = section == "Body" and True
    w = .055 + .045 * noise(sym(p), .9, 12)
    if section == "Body":
        w = w * step(4.0, 3.0, f) + (.0)
        w = w * step(-.35, 0, noise(sym(p), .6, 25) + .05)
        # Muzzle folds.
        head = step(4.3, 5.0, f)
        fold = np.sin(f * 7 + z * 5 - x * 4)
        h = mix(h, .035 * fold * step(6.8, 6.2, f) + .03 * grain, head) if skin == "skin" else .03 * grain
        hot = np.exp(-(((x - .85) / .42) ** 2 + ((f - 5.1) / .5) ** 2 + ((z - 6.85) / .32) ** 2))
        col = mix(col, rgb("e8501a"), np.clip(hot * .9, 0, 1))
        lip = step(.2, .0, np.abs(z - (6.02 if skin == "skin" else 5.55 - (f - 4.7) * .28))) * step(4.2, 5, f)
        col = mix(col, rgb("8a2a18"), lip * .7)
    elif section.startswith("Leg"):
        w = w + .035 * step(1.2, 2.6, z)
        w = w * step(.7, 1.3, z)
    col, glow = magma(col, e, np.maximum(w, 0) * (skin != "skin:jaw"))
    if section.startswith("Leg"):
        front = 1.35 if section.startswith("Leg_F") else -2.95
        k = step(front, front + 1.15, f) * step(1.0, .5, z) + .12 * noise(p, 3, 2) * (z < 1)
        k = np.clip(k, 0, 1)
        col = mix(col, ramp([(0, "35262a"), (.45, "b03414"), (1, "ff8a22")], k), k)
        glow = np.maximum(glow, step(.4, 1, k) * .85)
    return col, h, glow
