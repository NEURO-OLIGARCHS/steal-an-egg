"""Lava Lizard: a squat purple-stone lizard with a mane of fire, magma-cracked forelegs and a huge toothy grin."""
import numpy as np
from generators.sculpt import V, cells, lava, mix, noise, ramp, rgb, seeds_on, step

SIZE, TRIS, VOXEL, SMOOTH = 640, 13000, .09, 5
SHARP = {"rock"}
PIVOTS = {"Leg_F_L": (1.75, 1.0, 3.6), "Leg_F_R": (-1.75, 1.0, 3.6), "Leg_B_L": (1.55, -2.6, 2.7), "Leg_B_R": (-1.55, -2.6, 2.7)}


def sculpt(s):
    # Trunk, neck and tail melt together.
    s.tube([(0, -3.6, 2.7), (0, -2.2, 3.0), (0, -.4, 3.5), (0, 1.0, 4.1), (0, 1.9, 5.0)], [1.05, 1.6, 1.75, 1.75, 1.5], n=20)
    s.tube([(0, -3.3, 2.7), (0, -4.6, 2.5), (0, -5.8, 2.7), (0, -6.7, 3.4)], [1.05, .75, .5, .22], n=14)
    # Head: skull, brow shelf, broad muzzle, cheeks.
    s.ball((0, 2.2, 6.4), (1.75, 1.75, 1.35))
    s.tube([(0, 2.4, 6.45), (0, 3.6, 6.35), (0, 4.65, 6.15)], [(1.62, 1.0), (1.32, .72), (.95, .52)], n=18)
    s.ball((.5, 4.75, 6.45), (.46, .42, .36), m=True)
    s.tube([(.45, 3.75, 7.2), (1.15, 3.2, 7.45), (1.75, 2.2, 7.3)], [(.42, .32), (.5, .38), (.34, .28)], m=True)
    s.ball((1.45, 1.9, 5.8), (.65, 1.0, .8), m=True)
    # Dropped jaw.
    s.tube([(0, 1.5, 4.95), (0, 2.7, 4.2), (0, 3.75, 3.95), (0, 4.25, 4.15)], [(1.5, .55), (1.32, .36), (1.0, .28), (.7, .22)], "skin:jaw", n=18)
    s.tube([(0, 1.6, 5.4), (0, 2.6, 5.05), (0, 3.5, 5.0)], [(1.2, .7), (1.02, .7), (.55, .5)], "mouth", n=14)
    s.tube([(0, 2.2, 4.75), (0, 3.1, 4.6), (0, 3.8, 4.5), (0, 4.1, 4.42)], [(.62, .22), (.66, .22), (.5, .16), (.2, .08)], "tongue", n=12)
    # Teeth follow both lips.
    for i, (x, f) in enumerate(((.3, 4.95), (.72, 4.68), (1.0, 4.2), (1.17, 3.65), (1.32, 3.1))):
        s.spike((x, f, 5.88), (x * 1.02, f + .06, 5.2 if i == 1 else 5.55), .19 if i == 1 else .13, "tooth", m=True, n=7, rows=3)
    for i, (x, f) in enumerate(((.24, 4.28), (.62, 4.05), (.9, 3.6), (1.1, 3.05), (1.2, 2.55))):
        s.spike((x, f, 4.22 + i * .05), (x * 1.04, f + .05, 4.92 if i == 1 else 4.66 + i * .05), .16 if i == 1 else .12, "tooth", m=True, n=7, rows=3)
    # Eyes under the brow.
    s.ball((1.13, 3.0, 6.78), (.66, .66, .66), "eye", m=True, n=18, k=12)
    s.tube([(.5, 3.75, 7.02), (1.15, 3.55, 7.25), (1.85, 2.75, 7.5)], [(.26, .2), (.34, .26), (.26, .2)], "skin", m=True, n=10)
    # Shoulder and thigh armour.
    s.rock((1.95, .7, 4.5), (.62, 1.0, .95), m=True, rot=(20, -18, 12), seed=2)
    s.rock((1.8, -.6, 4.1), (.5, .85, .6), m=True, rot=(-10, -25, -20), seed=5)
    s.rock((1.3, 1.0, 5.3), (.55, .7, .5), m=True, rot=(30, -25, 20), seed=9)
    for f, z, k in ((-1.5, 4.55, 1), (-2.7, 4.1, .85), (-3.9, 3.45, .7)):
        s.spike((.8 * k, f, z - .35), (1.25 * k, f - .9, z + .45), .42 * k, "thorn", m=True, bend=(.1, -.1, .2), n=6, flat=.6)
    # Legs: heavy forearms, crouched hind legs, three toes each.
    s.tube([(1.75, .9, 3.7), (2.2, 1.0, 2.9), (2.35, 1.35, 1.7), (2.3, 1.6, .75)], [.95, .92, .86, .78], sec="Leg_F_L", m=True, n=16)
    s.ball((2.3, 1.85, .48), (.92, 1.0, .48), sec="Leg_F_L", m=True)
    s.tube([(1.5, -2.7, 2.7), (1.95, -2.2, 2.0), (1.95, -2.9, 1.2), (1.95, -2.5, .55)], [1.0, .98, .62, .56], sec="Leg_B_L", m=True, n=16)
    s.ball((1.95, -2.15, .38), (.72, .85, .38), sec="Leg_B_L", m=True)
    for x, f, r in ((1.62, 2.45, .3), (2.3, 2.7, .36), (2.95, 2.4, .3)):
        s.spike((x, f - .15, .5), (x + (x - 2.3) * .25, f + 1.0, .05), r, "claw", "Leg_F_L", True, (0, .2, .28), 9)
    for x, f, r in ((1.45, -1.6, .23), (1.95, -1.45, .27), (2.42, -1.65, .23)):
        s.spike((x, f - .1, .4), (x + (x - 1.95) * .25, f + .75, .04), r, "claw", "Leg_B_L", True, (0, .15, .2), 8)
    s.rock((2.75, 1.0, 2.3), (.42, .6, .75), sec="Leg_F_L", m=True, rot=(8, -14, 0), seed=11)
    s.spike((2.8, .6, 2.0), (3.35, -.5, 2.75), .42, "thorn", "Leg_F_L", True, (.15, .1, 0), 6, .7)
    s.spike((2.2, .5, 1.6), (2.75, -.6, 1.9), .34, "thorn", "Leg_F_L", True, (.1, .1, 0), 6, .7)
    # Horn row framing the mane, then the fire itself.
    for x, f, z, dx, df, dz, r in ((0, 3.3, 7.35, 0, -.5, 1.0, .34), (.62, 2.7, 7.55, .2, -.7, 1.0, .36), (1.3, 2.0, 7.35, .55, -.9, .85, .38),
                                   (1.75, 1.5, 6.6, .85, -1.0, .5, .4), (1.8, 1.2, 5.75, .9, -1.0, .1, .38)):
        s.spike((x, f, z - .25), (x + dx, f + df, z + dz), r, "thorn", m=x > 0, bend=(.08, .15, .1), n=7, flat=.75)
    # Every tongue leans back first and then hooks upward, thick at the root.
    for x, f, z, dx, df, dz, w in ((0, 2.3, 7.3, 0, -1.7, 3.3, 1.05), (.6, 1.8, 7.25, .5, -2.1, 2.5, .95), (1.15, 1.3, 6.9, 1.0, -2.3, 1.7, .88), (1.45, .9, 6.2, 1.25, -2.4, .8, .78),
                                   (.35, 1.0, 6.9, .15, -3.1, 2.1, 1.05), (.8, .5, 6.3, .55, -2.9, 1.1, .9), (0, .2, 5.9, 0, -2.9, 1.5, .9)):
        s.flame((x, f, z - .5), (x + dx, f + df, z + dz), w, m=x > 0, bend=(.1, -.55, -.05), curl=(-.1, .95, .75), rows=10)
        s.flame((x + .1, f - .3, z - .4), (x + dx * 1.3 + .1, f + df * .55, z + dz * .62), w * .55, m=x > 0, bend=(.2, -.35, 0), curl=(0, .6, .35), rows=7)
    for f, z, k in ((-1.2, 4.95, .85), (-2.3, 4.5, .8), (-3.4, 3.85, .7), (-4.5, 3.2, .6)):
        s.flame((0, f, z - .5), (0, f - 1.5 * k - .2, z + 1.55 * k), .66 * k + .12, bend=(0, -.3, 0), curl=(0, .5, .45))
    s.flame((0, -6.2, 2.9), (0, -7.0, 5.9), .85, bend=(0, -.95, -.1), curl=(0, .9, .2), rows=10)
    s.flame((.1, -5.9, 3.0), (.5, -6.1, 4.7), .5, m=True, bend=(.35, -.5, 0), curl=(0, .4, .1))

seeds = {}


def field(p, cloud, spacing, tag):
    if tag not in seeds:
        seeds[tag] = seeds_on(cloud, spacing, 4)
    return cells(p + .1 * np.stack([noise(p, 1.1, i) for i in range(3)], -1), seeds[tag])


def paint(p, n, t, skin, section, cloud):
    x, f, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    if skin.startswith("skin"):
        e, i, _ = field(p, cloud, .95, "a")
        tone = np.random.default_rng(3).uniform(-1, 1, 1000)[i % 1000]
        col = ramp([(0, "4b3a58"), (.5, "6d5679"), (1, "927a9b")], .5 + .22 * tone + .16 * noise(p, .7, 8) + .05 * (z - 4))
        relief = .16 * step(0, .16, e) + .02 * noise(p, 2.2, 5)
        belly = np.zeros(len(p))
        if section == "Body":
            # Cream throat and chest with soft bands.
            belly = step(.05, .4, n[:, 1] * .75 - n[:, 2] * .8 + .1) * step(1.75, 1.3, x) * step(5.2, 4.7, z) * step(-3.6, -1.6, f)
            if skin == "skin:jaw":
                belly = np.maximum(step(4.62, 4.3, z), step(.1, .4, -n[:, 2]))
        band = np.abs(((z * 1.0 - f * .55) * 1.35) % 1 - .5)
        cream = ramp([(0, "b0643f"), (.16, "f0a878"), (1, "ffd2a2")], step(.02, .22, .5 - band))
        cream = cream if skin != "skin:jaw" else np.broadcast_to(rgb("ffcfa4"), col.shape) * (1 + .05 * noise(p, 1.5, 3))[:, None]
        col = mix(col, cream, belly)
        relief = relief * (1 - belly) + belly * .12 * step(0, .2, .5 - band) * (skin != "skin:jaw")
        # Seams: broad magma on the lower legs, hairlines on the trunk.
        if section.startswith("Leg_F"):
            wide = .17 * step(4.0, 1.9, z) * step(.35, .8, z) + .02
        elif section.startswith("Leg_B"):
            wide = .15 * step(2.0, .9, z) * step(.3, .6, z) + .012
        else:
            wide = np.where(noise(p, .5, 21) > .18, .075, 0) * (1 - belly) * (skin == "skin")
        # Seams thinner than a texel would break into dots.
        wide = np.where(wide < .055, 0, wide)
        col = lava(col, e, wide)
        nose = step(.17, .1, np.sqrt((x - .52) ** 2 + (z - 6.52) ** 2 + (f - 5.1) ** 2)) if section == "Body" else 0
        col = mix(col, rgb("24161f"), np.broadcast_to(nose, len(p)))
        glow = np.clip(1.15 - e / np.maximum(wide, 1e-4), 0, 1) * (wide > .02)
        glow = np.maximum(glow, .28 * belly)
        return col, relief, glow
    if skin == "eye":
        # Look forward and slightly down, under an angry lid.
        c = np.array([1.13, 3.0, 6.78])
        d = (np.stack([x, f, z], -1) - c) / .66
        look = np.array([.36, .9, -.1]); look = look / np.linalg.norm(look)
        a = np.degrees(np.arccos(np.clip(d @ look, -1, 1)))
        col = ramp([(0, "1c0a08"), (15, "1c0a08"), (18, "a32a08"), (27, "ff9d12"), (40, "ffd93a"), (50, "ff9a18"), (56, "5a1a12"), (62, "2a1018")], a)
        shine = np.degrees(np.arccos(np.clip(d @ (np.array([.2, .86, .47]) / 1.0), -1, 1)))
        return mix(col, rgb("ffffff"), step(11, 8, shine)), None, .75
    if skin == "flame":
        col = ramp([(0, "e8461a"), (.14, "ff7a1c"), (.36, "ffa01e"), (.64, "ffbe28"), (1, "ffdc58")], t + .08 * noise(p, 1.3, 2))
        streak = np.sin(p @ np.array([5.0, 2.0, 3.0]) + 2 * noise(p, .8, 9))
        return mix(col, rgb("ff7a14"), step(.55, 1, streak) * .4 * (1 - t)), None, .72
    if skin == "thorn":
        return ramp([(0, "5c4668"), (.4, "8a5a78"), (.75, "d0687a"), (1, "ff9a86")], t), None, 0
    if skin == "rock":
        return ramp([(0, "55425f"), (.6, "77608a"), (1, "9b84a8")], t + .12 * noise(p, 1.4, 4)), .03 * noise(p, 2.5, 6), 0
    flat = {"tooth": [(0, "d9a878"), (.4, "fbe6c4"), (1, "fff8ea")], "claw": [(0, "6b4f68"), (.5, "9a7a92"), (1, "d9b9c4")],
            "mouth": [(0, "4a0e18"), (1, "8a1f26")], "tongue": [(0, "a83434"), (.6, "e8605a"), (1, "ff8a7c")]}[skin]
    return ramp(flat, t), None, 0
