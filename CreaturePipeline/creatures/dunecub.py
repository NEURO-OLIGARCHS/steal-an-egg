"""Dunestripe (asset key Dunecub), a zebra foal: sunset stripes, an upright mane threaded with beads and gangly legs."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit, oval

PALETTE = {
    "cream": "fff0d2", "cream_light": "fffaf0", "cream_shade": "f3d3a4", "s1": "ffa13a", "s2": "ff7042", "s3": "e8465c", "s4": "b0367e", "s5": "71308a",
    "plum": "57286b", "plum_light": "7d3f91", "plum_dark": "3a1c4d", "muzzle": "6b3275", "nose": "2f1a3a", "ear": "ff9d86",
    "teal": "1fc0b4", "teal_light": "7cf0dc", "gold": "ffc33f", "gold_dark": "c9822a", "clay": "d2532f",
    "ink": "24162e", "white": "ffffff", "iris": "c4541f", "iris_light": "ffc24a", "spark": "ffffff", "cheek": "ff8f7d", "mouth": "3a1c4d",
}
PIVOTS = {"Leg_F_L": (.95, 1.3, 3.1), "Leg_F_R": (-.95, 1.3, 3.1), "Leg_B_L": (1.0, -1.75, 3.1), "Leg_B_R": (-1.0, -1.75, 3.1)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))
SUNSET = ("s1", "s2", "s3", "s4", "s5")


def build(b):
    k = Kit(b)
    B = "Body"

    # Barrel: every stripe is a real band of the loft, shifting from amber at the shoulder to plum at the rump.
    rows, tones, f = [], [], 2.05
    for i in range(6):
        rows += [f, f - .5]
        tones += ["cream", ("s1", "s2", "s3", "s4", "s5", "s5")[i]]
        f -= .84
    rows.append(f)
    path, size = [], []
    for f in rows:
        t = (2.05 - f) / 5.04
        path.append((0, f, 4.05 + .22 * sin(t * pi * 2.2)))
        size.append((1.5 * (1 - abs(2 * t - 1) ** 4 * .42), 1.38 * (1 - abs(2 * t - 1) ** 4 * .4)))
    k.limb(B, path, size, tones, 2, corner=.8, tip=.35)
    k.block(B, (0, -.4, 2.98), (2.1, 3.9, .85), "cream_light", .36, 2)
    k.block(B, (0, 1.85, 3.95), (2.0, .9, 2.0), "cream_light", .42, 2, (-12, 0, 0))

    # Striped neck.
    neck = [Vector((0, 1.05 + 1.5 * t, 4.75 + 2.15 * t)) for t in (0, .17, .3, .47, .6, .77, .9, 1.1)]
    k.limb(B, neck, [(1.18 - .05 * i, 1.12 - .05 * i) for i in range(8)], ["cream", "s2", "cream", "s2", "cream", "s1", "cream"], 2, corner=.7, tip=0)

    # Head.
    with k.at((0, 2.85, 7.35), (-5, 0, 0)):
        k.block(B, (0, 0, 0), (2.95, 2.55, 2.6), "cream", .8, 2, top=.94)
        k.block(B, (0, 1.35, -.6), (2.05, 1.5, 1.45), "muzzle", .5, 2, top=.92, bands=((.3, "plum"),))
        k.block(B, (0, 1.0, -.05), (1.75, 1.1, .7), "cream_light", .3, 2)
        k.panel(B, oval(.28, .36, 6, 2.2, .42, -.4), .12, "nose", bevel=.03, pair=True, f=2.13)
        k.smile(B, (0, 2.06, -1.02), 1.0, .2, .055, "nose", .06)
        k.eyes(B, (.96, 1.14, .38), 1.08, 1.24, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=16, pitch=4, look=(-.07, -.02), lid="cream_shade", cover=.09,
               slope=.02, iris=.82, pupil=.46, rim=.11, lash="ink")
        k.dot(B, (1.3, 1.0, -.48), (.6, 1, 0), (.5, .34), "cheek", .06, pair=True)
        # Forehead chevrons and cheek stripes.
        for i, (z, w) in enumerate(((1.02, .4), (.68, .3))):
            with k.on((0, 1.24, z), (0, 1, .1)):
                k.chip(B, [(-w, .2), (0, -.18), (w, .2), (w * .82, .36), (0, .06), (-w * .82, .36)], .16, SUNSET[i], .03, .07)
        for i, (z, l) in enumerate(((.62, .95), (.12, .85), (-.36, .7))):
            with k.on((1.44, -.32, z), (1, 0, .04)):
                k.chip(B, [(-.72, .15), (l * .55, .05), (l * .8, -.08), (l * .5, -.13), (-.72, -.15)], .16, ("s2", "s3", "s4")[i], .03, .08, True)
        for i, z in enumerate((.55, -.1)):
            with k.on((0, -1.24, z), (0, -1, 0)):
                k.chip(B, [(-1.0, .15), (1.0, .15), (.9, -.15), (-.9, -.15)], .16, ("s3", "s4")[i], .03, .07)
        for s in (1, -1):
            with k.at((1.05 * s, -.25, 1.12), (6, 22 * s, 14 * s)):
                shape = [(-.36, -.15), (.36, -.15), (.52, .55), (.36, 1.15), (0, 1.55), (-.36, 1.15), (-.5, .55)]
                k.panel(B, shape, .4, "cream", "s4", .1, f=.18)
                k.panel(B, [(x * .58, .14 + z * .72) for x, z in shape], .12, "ear", bevel=.04, f=.22)
        # Beaded brow band.
        for i, x in enumerate((-.62, 0, .62)):
            k.block(B, (x, 1.12 - .14 * x * x, 1.24), (.4, .34, .3), ("gold", "teal", "gold")[i], .1, 1)

    # Upright mane from the forelock to the withers with threaded beads.
    mane = [((0, 3.35, 8.75), 34, .95), ((0, 2.75, 8.95), 18, 1.25), ((0, 2.1, 8.85), -4, 1.4), ((0, 1.5, 8.35), -28, 1.4), ((0, 1.05, 7.65), -44, 1.3),
            ((0, .72, 6.9), -52, 1.2), ((0, .4, 6.2), -50, 1.05), ((0, -.05, 5.62), -34, .85)]
    for i, (p, tilt, h) in enumerate(mane):
        with k.at(p, (tilt, 0, 0)):
            tone = ("plum", "s3", "plum_light", "s2")[i % 4]
            k.block(B, (0, 0, h * .3), (.62, .72, h * 1.15), tone, .16, 1, top=(.62, .8))
            k.collar(B, (0, 0, h * .52), (0, 0, 1), .44, .2, "teal" if i % 2 else "gold", 6)
            k.block(B, (0, 0, h * .93), (.34, .4, .32), "gold" if i % 2 else "teal_light", .1, 1)
    # Three braids fall over one side of the neck.
    for i, (f, z, l) in enumerate(((1.35, 7.25, 1.5), (1.02, 6.6, 1.6), (.72, 5.95, 1.35))):
        a, c, d = Vector((.75, f, z)), Vector((1.22, f + .1, z - .45)), Vector((1.4, f + .22, z - l))
        k.limb(B, [a, c, d], [.17, .17, .13], ["plum", "plum_light"], 1, tip=0)
        for t, tone in ((.35, "teal"), (.95, "gold")):
            k.collar(B, c.lerp(d, t), d - c, .25, .22, tone, 6)
        k.leaf(B, d, d + Vector((.04, .05, -.45)), .16, (1, 0, 0), ("s2", "s3", "s3"), .1)

    # Bead collar where the neck meets the chest.
    for i in range(9):
        a = radians(-24 + 228 * i / 8)
        k.block(B, (1.34 * cos(a), 1.85 + .55 * sin(a), 5.5 - .78 * sin(a)), (.46, .46, .46), ("teal", "gold", "clay")[i % 3], .15, 1)

    # Long foal legs, banded like the body, with polished hooves.
    for leg, x, f, c in (("Leg_F_L", .95, 1.3, ("s1", "s2")), ("Leg_B_L", 1.0, -1.75, ("s4", "s5"))):
        back = leg == "Leg_B_L"
        bend = -.22 if back else .08
        pts = [Vector((x, f, 3.35)), Vector((x + .02, f, 2.65)), Vector((x + .04, f + bend * .7, 2.35)), Vector((x + .05, f + bend, 1.9)), Vector((x + .06, f + bend, 1.6)), Vector((x + .07, f + bend * .6, 1.15)), Vector((x + .08, f, .55))]
        k.limb(leg, pts, [(.72, .86) if back else (.64, .72), (.6, .68), (.52, .56), (.5, .5), (.47, .47), (.44, .44), (.5, .52)], ["cream", c[0], "cream", c[1], "cream", "cream_light"], 1, True, corner=.7)
        k.collar(leg, (x + .07, f + bend * .5, 1.02), (0, 0, 1), .58, .2, "teal", 8, True)
        k.block(leg, (x + .09, f + .1, .36), (1.12, 1.25, .72), "plum", .22, 1, top=.84, pair=True, bands=((.3, "plum_dark"),))
        k.dot(leg, (x + .09, f + .68, .4), (0, 1, .2), (.2, .42), "plum_dark", .03, 4, True)

    # Tail: a beaded cord with a sunset tuft.
    tail = [Vector((0, -2.85, 4.75)), Vector((.05, -3.45, 4.6)), Vector((.2, -3.75, 3.95)), Vector((.25, -3.8, 3.3))]
    k.limb(B, tail, [.24, .2, .18, .18], ["cream", "s5", "cream"], 1, tip=0)
    k.collar(B, tail[-1], (0, 0, 1), .32, .26, "teal", 7)
    k.collar(B, tail[-1] + Vector((0, 0, -.24)), (0, 0, 1), .27, .16, "gold", 7)
    for dx, df, l, tone in ((0, -.35, 1.45, ("s3", "s4", "s4")), (.32, -.05, 1.25, ("s2", "s3", "s3")), (-.32, -.05, 1.25, ("s4", "s5", "s5")), (0, .22, 1.2, ("s1", "s2", "s2"))):
        k.leaf(B, tail[-1] + Vector((dx * .3, df * .3, -.25)), tail[-1] + Vector((dx, df, -l)), .28, (dx, df or -1, .1), tone, .16)
    k.report()
