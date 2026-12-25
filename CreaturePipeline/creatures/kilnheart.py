"""Kilnheart, a pot-bellied furnace golem: brick shoulders, a fire grate belly, iron mitts and a chimney hat."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit, clip, oval

PALETTE = {
    "brick": "c4583a", "brick_light": "e57f52", "brick_dark": "8f3a2c", "mortar": "e8c7a0", "clay": "a34a34",
    "iron": "3d3a47", "iron_light": "5d5a69", "iron_dark": "262431", "brass": "e0a23a", "brass_light": "ffd77a", "brass_dark": "9c6322",
    "coal": "1c1820", "ember": "ff6a24", "soot": "2f2934", "smoke": "d9d2cc", "moustache": "ece2d2", "moustache_shade": "bfb2a4",
    "ink": "17131c", "glow_fire": "ff7a1f", "glow_hot": "ffc53d", "glow_core": "fff0a0", "spark": "ffffff",
}
PIVOTS = {"Leg_F_L": (1.15, 0, 2.0), "Leg_F_R": (-1.15, 0, 2.0)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))


def build(b):
    k = Kit(b)
    B = "Body"

    # Barrel belly in two courses of clay with an iron girdle.
    k.stack(B, [(1.5, 1.5, 1.35, .9), (1.75, 2.0, 1.8, 1.1), (2.5, 2.55, 2.3, 1.35), (3.5, 2.65, 2.4, 1.4), (4.4, 2.35, 2.1, 1.25), (5.0, 1.9, 1.7, 1.0)], "brick", 2)
    k.stack(B, [(2.0, 2.3, 2.08, 1.25), (2.1, 2.46, 2.22, 1.3), (2.42, 2.66, 2.42, 1.4), (2.5, 2.55, 2.3, 1.35)], "iron", 2)
    for i in range(12):
        a = 2 * pi * (i + .5) / 12
        if sin(a) < .75:
            k.rivet(B, (2.58 * cos(a), 2.32 * sin(a), 2.28), (cos(a), sin(a), -.2), .15, "brass_light")

    # Raised loose bricks on the flanks and back break up the big surface.
    def wall(z):
        t = max(0, z - 3.5) / .9
        return (2.62 - .3 * t, 2.37 - .3 * t)
    for y, z, w, tone in ((.45, 2.85, .95, "brick_light"), (-.6, 2.85, .8, "brick_dark"), (0, 3.36, .95, "brick_dark"), (.95, 3.36, .6, "brick_light"), (-.95, 3.36, .7, "brick_light"),
                          (.5, 3.87, .85, "brick_light"), (-.5, 3.87, .85, "clay")):
        with k.on((wall(z)[0], y, z), (1, 0, .18 if z > 3.6 else 0)):
            k.panel(B, [(-w / 2, -.2), (w / 2, -.2), (w / 2, .2), (-w / 2, .2)], .3, tone, bevel=.07, f=.1, pair=True)
    for x, z, w, tone in ((-1.05, 2.85, .9, "brick_light"), (1.05, 2.85, .9, "brick_dark"), (-1.2, 3.36, .7, "brick_dark"), (1.2, 3.36, .75, "brick_light"), (-1.0, 3.87, .9, "brick_light"),
                          (1.0, 3.87, .8, "clay"), (-1.15, 4.38, .7, "brick_dark"), (1.1, 4.38, .75, "brick_light")):
        with k.on((x, -wall(z)[1], z), (0, -1, .2 if z > 3.6 else 0)):
            k.panel(B, [(-w / 2, -.2), (w / 2, -.2), (w / 2, .2), (-w / 2, .2)], .3, tone, bevel=.07, f=.1)

    # Fire door: brass arch, glowing coals and heavy grate bars.
    with k.at((0, 2.3, 3.25)):
        arch = [(-1.35, -1.0), (1.35, -1.0), (1.45, .15), (1.15, .85), (.6, 1.25), (0, 1.38), (-.6, 1.25), (-1.15, .85), (-1.45, .15)]
        k.panel(B, arch, .9, "iron", "iron_dark", .14, f=.24)
        inner = [(x * .78, z * .78 - .02) for x, z in arch]
        k.panel(B, inner, .3, "coal", "brass", .1, f=.36)
        k.chip(B, [(x * .7, z * .7 - .03) for x, z in arch], .12, "glow_fire", .04, .36)
        k.chip(B, [(-.86, -.72), (.86, -.72), (.8, -.1), (.42, .28), (.2, -.02), (-.1, .56), (-.42, .02), (-.7, .2)], .1, "glow_hot", .04, .42)
        k.chip(B, [(-.5, -.72), (.5, -.72), (.36, -.32), (.1, .1), (-.16, -.3)], .1, "glow_core", .03, .48)
        for x in (-.72, -.24, .24, .72):
            k.limb(B, [(x, .56, -.86), (x, .66, .1), (x, .54, .98 - abs(x) * .42)], [.085, .085, .085], ["iron_light"], 0, tip=0)
        k.limb(B, [(-1.12, .54, .12), (0, .7, .12), (1.12, .54, .12)], [.1, .1, .1], ["iron_light"], 0, tip=0)
        k.block(B, (0, .42, -1.12), (2.5, .7, .3), "brass", .1, 1)
        for x, z in ((1.42, .55), (1.42, -.55)):
            k.block(B, (x, .1, z), (.42, .5, .42), "brass_dark", .1, 1, pair=True)
        for x, z in ((-.9, 1.12), (0, 1.5), (.9, 1.12)):
            k.rivet(B, (x, .2, z - .1), (0, 1, 0), .14, "brass_light")

    # Head: iron mask under the hat, molten eyes and a riveted ash moustache.
    k.stack(B, [(4.75, 1.55, 1.4, .8, 0, .1), (4.95, 1.95, 1.75, .95, 0, .15), (6.35, 1.95, 1.75, .95, 0, .15), (6.6, 1.7, 1.5, .85, 0, .15)], "iron", 2)
    k.panel(B, [(-1.45, 5.15), (-1.0, 4.95), (1.0, 4.95), (1.45, 5.15), (1.5, 6.1), (1.1, 6.38), (-1.1, 6.38), (-1.5, 6.1)], .5, "iron_light", "brass", .13, f=2.08)
    for s in (1, -1):
        with k.at((.74 * s, 2.06, 5.86), (0, 0, 8 * s)):
            k.panel(B, oval(1.12, .92, 10, 2.6), .24, "ink", bevel=.06, f=.12)
            k.chip(B, oval(.9, .7, 10, 2.6), .1, "glow_fire", .04, .17)
            k.chip(B, oval(.6, .5, 8, 2.4, -.05, -.02), .1, "glow_hot", .04, .22)
            k.chip(B, oval(.24, .34, 6, 2.4, -.05, -.02), .1, "ink", .03, .27)
            k.chip(B, oval(.17, .17, 4, 3, -.2, .16), .1, "spark", .02, .3)
            k.panel(B, clip(oval(1.3, 1.1, 10, 2.6), .2, .32 * s), .5, "iron_dark", bevel=.07, f=.36)
    k.block(B, (0, 2.36, 5.42), (.62, .62, .56), "brick_light", .2, 1)
    for x0, x1, z0, z1, w in ((.12, 1.05, 5.12, 4.92, .34), (.95, 1.72, 4.94, 5.2, .28), (1.62, 2.02, 5.16, 5.62, .16)):
        k.limb(B, [(x0, 2.42, z0), ((x0 + x1) / 2, 2.44, (z0 + z1) / 2 - .06), (x1, 2.2 - x1 * .12, z1)], [w, w, w * .62], ["moustache", "moustache_shade"], 1, True, tip=.3)

    # Chimney hat: brim, brick stack, brass band, soot lip, fire and puffs.
    with k.at((0, .1, 6.55), (-3, 5, 0)):
        k.stack(B, [(0, 2.35, 2.2, 1.2), (.1, 2.6, 2.45, 1.35), (.32, 2.6, 2.45, 1.35), (.42, 2.35, 2.2, 1.2)], "iron", 2)
        k.stack(B, [(.35, 1.62, 1.55, .5), (1.95, 1.4, 1.35, .45)], "brick", 1)
        k.stack(B, [(.4, 1.72, 1.65, .55), (.78, 1.7, 1.62, .55)], "brass", 1)
        for z, off in ((1.05, 0), (1.55, .42)):
            for side in range(4):
                with k.at((0, 0, z), (0, 0, 90 * side)):
                    r = (1.5 if side % 2 else 1.56) - .13 * (z - .35)
                    for i in (-1, 0, 1):
                        x = i * .86 + off - .2
                        if abs(x) < 1.0:
                            k.chip(B, [(x - .36, -.17), (x + .36, -.17), (x + .36, .17), (x - .36, .17)], .16, ("brick_light", "brick_dark", "clay")[(i + side) % 3], .05, r + .07)
        k.stack(B, [(1.88, 1.55, 1.5, .5), (1.98, 1.72, 1.66, .55), (2.28, 1.72, 1.66, .55), (2.38, 1.5, 1.45, .5)], "iron_dark", 1)
        k.stack(B, [(2.3, 1.15, 1.1, .4), (2.44, 1.05, 1.0, .4)], "glow_fire", 1)
        for x, f, h, w, tone in ((0, .1, 1.1, .5, "glow_hot"), (.5, -.2, .75, .36, "glow_fire"), (-.5, 0, .85, .38, "glow_fire")):
            k.limb(B, [(x, f, 2.35), (x + .08, f, 2.35 + h * .45), (x - .06, f, 2.35 + h)], [w, w * .78, .03], [tone], 1, tip=0)
        with k.at((0, 1.72, .6)):
            k.gear(B, (0, .02, 0), (0, 1, 0), .5, .18, "brass_light", 7, "brass_dark")
            k.chip(B, oval(.4, .4, 6, 2), .16, "ember", .04, .2)

    # Arms: pipe elbows and big cast mitts resting on the belly.
    for s in (1, -1):
        shoulder, elbow, wrist = Vector((2.35 * s, -.05, 4.65)), Vector((3.25 * s, .15, 3.75)), Vector((3.15 * s, 1.15, 2.95))
        k.block(B, shoulder, (1.35, 1.6, 1.35), "brick_light", .4, 2, (0, 24 * s, 0))
        k.collar(B, shoulder.lerp(elbow, .5), elbow - shoulder, .56, .26, "brass", 10)
        k.limb(B, [shoulder, elbow, wrist], [.46, .46, .46], ["iron_light"], 1)
        k.collar(B, wrist, wrist - elbow, .68, .34, "brass", 10)
        with k.at(wrist + Vector((0, .45, -.35)), (-34, 0, -12 * s)):
            k.block(B, (0, .1, 0), (1.25, 1.35, 1.2), "iron", .38, 2)
            for i in range(3):
                k.block(B, (-.4 + .4 * i, .82, -.1), (.36, .62, .85), "iron_light", .14, 1)
            k.block(B, (-.62 * s, .3, .3), (.42, .85, .42), "iron_light", .16, 1, (0, 0, -20 * s))
            k.chip(B, [(-.3, -.1), (.3, -.1), (.3, .1), (-.3, .1)], .1, "glow_fire", .03, .04)

    # Short cast-iron legs with brass-capped boots.
    leg = "Leg_F_L"
    k.tube(leg, [(1.15, 0, 2.15), (1.2, 0, 1.0)], [.72, .62], ["iron_light"], 10, True)
    k.collar(leg, (1.19, 0, 1.18), (0, 0, 1), .76, .26, "brass", 10, True)
    k.block(leg, (1.25, .25, .5), (1.7, 2.15, 1.0), "iron", .4, 2, top=(.86, .82), pair=True, bands=((.3, "iron_dark"),))
    k.block(leg, (1.25, .98, .42), (1.5, .75, .72), "brass", .28, 1, pair=True)

    # Rear flue with a damper wheel.
    k.limb(B, [(0, -2.1, 2.9), (0, -2.75, 3.3), (0, -2.75, 4.5), (0, -1.8, 5.3)], [.4, .4, .4, .4], ["iron_light", "iron", "iron_light"], 1)
    for p, a in (((0, -2.75, 3.55), (0, 0, 1)), ((0, -2.75, 4.35), (0, 0, 1))):
        k.collar(B, p, a, .54, .2, "brass", 8)
    with k.at((0, -3.18, 3.95), (0, 0, 180)):
        k.ring(B, (0, .1, 0), (0, 1, 0), .5, .1, "ember", 10, 4)
        k.block(B, (0, 0, 0), (.24, .4, .24), "brass_light", .06, 0)
        for r in (0, 90):
            with k.at((0, .1, 0), (0, r, 0)):
                k.block(B, (0, 0, 0), (.95, .1, .12), "brass_dark", .02, 0)
    k.report()
