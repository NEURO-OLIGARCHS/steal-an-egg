"""Sandsnoot, a savanna aardvark: tall ears, an arched back, a sand-scoop snout and painted turquoise patterns."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit, oval

PALETTE = {
    "coat": "f0a25c", "coat_light": "ffc37d", "coat_dark": "cf7440", "sock": "8f4028", "sock_dark": "6a2c22", "belly": "ffe6bf",
    "rose": "f98a72", "rose_light": "ffb39c", "ear": "ff9478", "scoop": "f6dfae", "scoop_shade": "d3a868", "claw": "fff1cf", "claw_shade": "dcb87c",
    "teal": "1fb5ac", "teal_light": "5fe3cf", "teal_dark": "137f85", "paint": "fff3d6", "clay": "b8442c", "ochre": "ffc23d",
    "sand": "ffd884", "sand_shade": "eab45a", "ink": "2a1b2a", "white": "ffffff", "iris": "8a4a1c", "iris_light": "ffb13f", "spark": "ffffff", "mouth": "6b2830",
}
PIVOTS = {"Leg_F_L": (1.35, 1.5, 2.6), "Leg_F_R": (-1.35, 1.5, 2.6), "Leg_B_L": (1.45, -1.9, 2.7), "Leg_B_R": (-1.45, -1.9, 2.7)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))


def build(b):
    k = Kit(b)
    B = "Body"

    # One arched mass from the thick tail to the shoulders.
    k.limb(B, [(0, -5.1, 1.0), (0, -4.5, 1.2), (0, -3.6, 1.95), (0, -2.6, 3.1), (0, -1.3, 3.95), (0, .3, 4.0), (0, 1.6, 3.6), (0, 2.5, 3.6)],
           [(.2, .2), (.5, .45), (.82, .78), (1.4, 1.3), (1.85, 1.65), (1.9, 1.65), (1.55, 1.45), (1.15, 1.15)],
           ["coat_dark", "coat_dark", "coat", "coat", "coat", "coat", "coat"], 2, corner=.75)
    k.block(B, (0, -.45, 2.65), (2.7, 4.2, .9), "belly", .4, 2)
    # Painted rings on the tail.
    for f, z, r, tone in ((-4.55, 1.2, .57, "teal"), (-4.15, 1.5, .72, "paint"), (-3.75, 1.85, .86, "clay")):
        k.collar(B, (0, f, z), (0, 1, .62), r, .22, tone, 12)

    # Saddle paint across the back: ochre stripe, turquoise chevrons and cream dots.
    for i, (f, z, w, tilt) in enumerate(((1.05, 5.36, 1.35, -13), (.1, 5.62, 1.5, -3), (-.85, 5.68, 1.5, 8), (-1.8, 5.28, 1.35, 26))):
        with k.at((0, f, z), (tilt, 0, 0)):
            tone = ("teal", "clay", "teal", "clay")[i]
            for s in (1, -1):
                k.block(B, (.5 * s * w, .1, -.1), (1.12 * w, .42, .22), tone, .08, 0, (0, 14 * s, -28 * s))
            k.block(B, (0, -.36, .02), (.4, .4, .2), "ochre" if i % 2 else "teal_light", .1, 1, (0, 0, 45))
    with k.on((1.83, -.4, 4.1), (1, 0, .06)):
        k.chip(B, oval(1.75, 1.75, 12, 2), .16, "teal", .04, .1, True)
        k.chip(B, oval(1.3, 1.3, 12, 2), .1, "paint", .03, .15, True)
        k.chip(B, oval(.86, .86, 10, 2), .1, "clay", .03, .2, True)
        k.chip(B, oval(.4, .4, 8, 2), .1, "ochre", .03, .25, True)
        for i in range(8):
            a = 2 * pi * (i + .5) / 8
            k.chip(B, oval(.24, .24, 6, 2, 1.14 * cos(a), 1.14 * sin(a)), .14, "paint", .03, .06, True)
    for f, z, n in ((1.35, 3.95, (1, .25, .1)), (1.3, 3.35, (1, .25, 0)), (-2.25, 3.65, (1, -.35, .15)), (-2.05, 4.3, (1, -.25, .5))):
        k.dot(B, (1.62 if f > 0 else 1.55, f, z), n, .32, "teal_light" if z > 3.9 else "paint", .05, pair=True)

    # Head with a long banded snout that ends in a scoop.
    with k.at((0, 2.75, 4.55)):
        k.block(B, (0, .25, .1), (2.95, 2.5, 2.45), "coat_light", .8, 2, top=.9)
        k.limb(B, [(0, 1.0, -.22), (0, 2.1, -.62), (0, 3.2, -1.1), (0, 4.05, -1.5)], [(1.05, .9), (.8, .72), (.62, .56), (.66, .5)], ["coat_light", "coat", "rose"], 2, corner=.7)
        k.collar(B, (0, 2.12, -.62), (0, 1, -.4), .86, .2, "teal", 12)
        k.collar(B, (0, 2.5, -.79), (0, 1, -.42), .78, .18, "paint", 12)
        k.block(B, (0, 4.4, -1.5), (1.65, .75, .95), "rose", .32, 2, (-18, 0, 0))
        k.block(B, (0, 4.72, -1.42), (1.25, .3, .6), "rose_light", .16, 1, (-18, 0, 0))
        for x in (.34,):
            k.dot(B, (x, 4.88, -1.42), (0, 1, .1), (.28, .32), "sock_dark", .03, pair=True)
        # Scoop: a horn trowel under the nose carrying a little heap of sand.
        grid = []
        for i in range(5):
            t = i / 4
            row = []
            for j in range(5):
                u = -1 + j / 2
                half = 1.05 * (1 - .42 * t ** 3)
                row.append((u * half, 4.0 + 1.75 * t - .22 * u * u * t, -2.08 + .34 * u * u + .42 * t * t))
            grid.append(row)
        k.sheet(B, grid, .2, lambda i, j, front: "scoop_shade" if i < 0 else "scoop" if (i + j) % 2 else "scoop")
        k.block(B, (0, 4.95, -1.72), (1.1, .9, .42), "sand", .18, 1)
        k.block(B, (.12, 5.0, -1.5), (.6, .5, .3), "sand_shade", .13, 1)
        k.block(B, (-.2, 5.12, -1.5), (.24, .24, .24), "teal_light", .08, 1, (20, 30, 0))
        k.limb(B, [(.5, 3.75, -1.72), (.95, 4.0, -1.78)], [.2, .14], ["scoop_shade"], 1, True)
        k.eyes(B, (1.0, 1.42, .42), 1.02, 1.12, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=20, pitch=6, look=(-.07, -.03), lid="coat_dark",
               cover=.16, slope=.04, iris=.8, pupil=.46, rim=.1)
        k.limb(B, [(.62, 1.42, 1.22), (1.1, 1.3, 1.36), (1.5, .95, 1.22)], [.1, .13, .06], ["sock"], 1, True, tip=0)
        k.limb(B, [(1.02, 1.5, -.62), (.98, 1.95, -.86), (.78, 2.35, -1.06)], [.06, .07, .05], ["mouth"], 0, True, tip=0)
        k.dot(B, (1.36, 1.15, -.42), (.8, 1, 0), (.5, .36), "rose", .06, pair=True)
        with k.on((0, 1.48, .75), (0, 1, .12)):
            k.chip(B, [(-.3, .05), (0, -.55), (.3, .05), (0, .5)], .16, "teal", .04, .06)
            k.chip(B, [(-.14, .03), (0, -.26), (.14, .03), (0, .24)], .1, "ochre", .03, .11)
        # Tall ears, one with a beaded hoop.
        for s in (1, -1):
            with k.at((.82 * s, -.15, 1.05), (10, 13 * s, 16 * s)):
                shape = [(-.34, -.1), (.34, -.1), (.68, 1.0), (.66, 2.0), (.34, 2.85), (0, 3.2), (-.34, 2.85), (-.62, 2.0), (-.62, 1.0)]
                k.panel(B, shape, .42, "coat", "coat_dark", .12, f=.2)
                k.panel(B, [(x * .62, .3 + z * .78) for x, z in shape], .14, "ear", bevel=.05, f=.24)
                k.block(B, (0, .02, 2.86), (.62, .5, .46), "sock", .14, 1, top=(.4, .8))
                if s > 0:
                    k.ring(B, (.66, .02, 1.35), (0, 1, .2), .3, .08, "ochre", 10, 4)
                    k.dot(B, (.72, .1, 1.02), (0, 1, 0), .28, "teal", .1)

    # Cord with painted beads around the neck.
    for i in range(9):
        a = radians(-28 + 236 * i / 8)
        p = Vector((1.32 * cos(a), 2.32 + .22 * sin(a), 3.5 - 1.22 * sin(a) + 1.0 * 0))
        k.block(B, p + Vector((0, .22, 0)), (.42, .42, .42), ("teal", "paint", "clay", "ochre")[i % 4], .14, 1)

    # Digging legs: cuffs, dark socks and long shovel claws.
    leg = "Leg_F_L"
    k.block(leg, (1.45, 1.5, 2.35), (1.35, 1.6, 2.0), "coat", .45, 1, (6, 0, 0), bot=.8, pair=True)
    k.block(leg, (1.5, 1.6, 1.15), (1.05, 1.15, 1.3), "sock", .3, 1, pair=True)
    k.block(leg, (1.5, 1.6, 1.62), (1.2, 1.3, .3), "teal", .3, 1, pair=True)
    k.block(leg, (1.52, 1.85, .4), (1.45, 1.6, .8), "sock_dark", .3, 1, (0, 0, 6), pair=True)
    for i in range(4):
        x = .98 + .36 * i
        k.limb(leg, [(x, 2.5, .42), (x + .03, 3.05, .38), (x + .05, 3.4, .08)], [(.17, .2), (.16, .18), (.09, .04)], ["claw_shade", "claw"], 1, True, tip=0)
    leg = "Leg_B_L"
    k.block(leg, (1.5, -1.95, 2.45), (1.55, 2.2, 2.4), "coat", .6, 2, (-8, 0, 0), bot=.78, pair=True)
    k.block(leg, (1.55, -2.15, 1.0), (1.0, 1.1, 1.3), "sock", .3, 1, pair=True)
    k.block(leg, (1.55, -2.13, 1.5), (1.16, 1.26, .28), "clay", .3, 1, pair=True)
    k.block(leg, (1.58, -1.75, .36), (1.3, 1.9, .72), "sock_dark", .28, 1, (0, 0, 6), pair=True)
    for i in range(3):
        x = 1.22 + .38 * i
        k.limb(leg, [(x, -.92, .34), (x + .04, -.42, .1)], [(.15, .16), (.06, .04)], ["claw"], 1, True, tip=0)
    k.report()
