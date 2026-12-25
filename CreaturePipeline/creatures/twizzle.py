"""Servo Rhino (asset key Twizzle), heavy factory royalty: pearl armour, brass seams, a cyan reactor and a drill horn."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit, oval

PALETTE = {
    "pearl": "d5deec", "pearl_light": "f6f8ff", "pearl_shade": "97a8c4", "iron": "3d475f", "iron_light": "5d6a88", "iron_dark": "232a3d",
    "brass": "e8ab3c", "brass_light": "ffdc80", "brass_dark": "a66c26", "steel": "b4c2d4", "steel_dark": "6b7a94",
    "ink": "131724", "white": "e9fbff", "iris": "18a6d8", "iris_light": "7df6ff", "spark": "ffffff", "mouth": "1a2033",
    "glow_cyan": "3fe9ff", "glow_core": "c4fbff",
}
PIVOTS = {"Leg_F_L": (1.75, 1.35, 3.3), "Leg_F_R": (-1.75, 1.35, 3.3), "Leg_B_L": (1.65, -2.35, 3.2), "Leg_B_R": (-1.65, -2.35, 3.2)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))


def build(b):
    k = Kit(b)
    B = "Body"

    # Dark chassis with three overlapping armour shells and lit seams between them.
    k.block(B, (0, -.5, 3.85), (4.0, 5.2, 2.7), "iron_dark", .7, 2)
    for f, z, w, d, h, tone in ((-2.5, 4.55, 4.75, 2.05, 3.65, "pearl"), (-.8, 4.75, 4.95, 1.6, 3.85, "pearl"), (1.15, 5.05, 5.4, 2.4, 4.3, "pearl")):
        k.block(B, (0, f, z), (w, d, h), tone, 1.15, 2, top=.88, bands=((.3, "pearl_shade"),))
    for f, z, w, h in ((-1.58, 4.65, 4.8, 3.7), (-.02, 4.88, 5.05, 3.95)):
        k.block(B, (0, f, z), (w, .24, h), "glow_cyan", .95, 1, top=.88)
        for off in (-.2, .2):
            k.block(B, (0, f + off, z + .02), (w + .1, .16, h + .06), "brass", 1.0, 1, top=.88)
    # Brass belly keel.
    k.block(B, (0, -.7, 2.5), (2.6, 4.6, .5), "brass_dark", .2, 1)

    # Reactor on both flanks.
    with k.on((2.42, -.82, 4.8), (1, 0, .12)):
        k.tube(B, [(0, -.3, 0), (0, .22, 0)], [1.2, 1.12], ["iron"], 12, True)
        k.ring(B, (0, .2, 0), (0, 1, 0), 1.02, .16, "brass", 14, 4, True)
        k.chip(B, oval(1.75, 1.75, 12, 2), .2, "iron_dark", .04, .26, True)
        k.chip(B, oval(1.3, 1.3, 12, 2), .2, "glow_cyan", .06, .34, True)
        for i in range(3):
            a = 2 * pi * i / 3 + pi / 2
            d, s = Vector((cos(a), sin(a))), Vector((-sin(a), cos(a)))
            k.chip(B, [tuple(d * .84 + s * .24), tuple(d * .3 + s * .1), tuple(d * .3 - s * .1), tuple(d * .84 - s * .24)], .18, "iron", .03, .44, True)
        k.panel(B, oval(.62, .62, 8, 2), .2, "glow_core", "brass_light", .08, True, f=.48)
    # Shoulder armour: raised pauldron with rivets and a vent.
    with k.on((2.62, 1.35, 5.3), (1, .05, .22)):
        pauldron = [(-1.05, -1.2), (.75, -1.35), (1.08, -.3), (.95, .95), (.2, 1.4), (-.85, 1.15), (-1.15, .1)]
        k.panel(B, pauldron, .5, "pearl_light", "brass", .12, True, f=.3)
        for z in (-.55, -.2, .15):
            k.chip(B, [(-.5, z - .1), (.5, z), (.5, z + .13), (-.5, z + .03)], .1, "iron_dark", .02, .33, True)
        for x, z in ((-.75, .8), (.62, .72), (-.72, -.88), (.6, -.98)):
            k.rivet(B, (x, .3, z), (0, 1, 0), .12, "brass_light", True)
    with k.on((2.28, -2.6, 4.8), (1, -.05, .16)):
        k.panel(B, [(-.75, -.85), (.7, -.95), (.85, .55), (0, 1.05), (-.8, .6)], .4, "pearl_light", "brass", .11, True, f=.22)
        k.chip(B, [(-.32, -.35), (.3, -.38), (.34, .22), (0, .45), (-.34, .22)], .1, "glow_cyan", .04, .26, True)
    # Dorsal fins.
    for f, z, h in ((1.7, 7.15, .95), (.75, 7.25, 1.1), (-.8, 6.68, .9), (-2.45, 6.35, .75)):
        k.block(B, (0, f, z), (.6, .75, h), "iron", .14, 1, top=(.7, .4), lean=(0, -.4))
        k.block(B, (0, f - .24, z + h * .42), (.34, .3, .16), "brass_light", .05, 0)

    # Neck gasket.
    k.block(B, (0, 2.45, 4.85), (4.1, .9, 3.5), "iron", .9, 2)
    k.block(B, (0, 2.8, 4.8), (4.0, .3, 3.4), "brass", .9, 2)

    # Head: long armoured wedge held low, with a hinged jaw.
    with k.at((0, 4.0, 4.75), (-11, 0, 0), 1.12):
        k.block(B, (0, 0, .1), (3.7, 2.7, 3.1), "pearl", .85, 2, top=.86, bands=((.28, "pearl_shade"),))
        k.block(B, (0, 1.6, -.35), (2.75, 2.3, 2.0), "iron_light", .5, 2, top=.86, bands=((.3, "iron"),))
        k.block(B, (0, 1.5, .3), (2.2, 2.3, 1.15), "pearl", .4, 2, top=(.72, .92))
        k.block(B, (0, 2.6, -.25), (2.35, .75, 1.55), "pearl_light", .42, 2, top=.86)
        k.block(B, (0, 1.4, -1.42), (2.35, 2.5, .55), "iron_dark", .22, 1, (-3, 0, 0))
        for i in range(3):
            k.block(B, (.8, 2.45 - .5 * i, -1.12), (.34, .34, .32), "brass_light", .08, 0, pair=True)
        k.panel(B, oval(.38, .5, 6, 2.4, .56, -.42), .16, "iron_dark", "brass", .06, True, f=3.03)
        k.eyes(B, (1.17, 1.42, .74), 1.08, 1.0, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=17, pitch=6, look=(-.07, -.02), lid="iron",
               cover=.17, slope=.3, iris=.82, pupil=.42, rim=.13)
        k.limb(B, [(.6, 1.45, 1.42), (1.25, 1.55, 1.68), (1.72, 1.2, 1.74)], [(.16, .2), (.22, .26), (.1, .14)], ["brass", "brass_light"], 1, True, tip=0)
        # Cheek plate with a lit gill.
        with k.on((1.72, .1, -.35), (1, .15, 0)):
            k.panel(B, [(-.95, -.85), (.55, -.95), (.95, -.1), (.55, .65), (-.8, .6)], .4, "pearl_light", "brass", .1, True, f=.24)
            for x in (-.42, 0, .42):
                k.chip(B, [(x - .07, -.55), (x + .07, -.55), (x + .07, .2), (x - .07, .2)], .1, "glow_cyan", .02, .27, True)
        # Fin ears.
        with k.at((1.35, -.65, 1.65), (-10, 30, 18)):
            k.panel(B, [(-.42, -.3), (.42, -.3), (.62, .55), (.12, 1.45), (-.45, .7)], .34, "pearl", "iron", .1, True)
            k.chip(B, [(-.18, .05), (.24, .05), (.32, .5), (.08, .98), (-.18, .6)], .1, "glow_cyan", .04, .04, True)
        # Drill horn in a brass chuck, and a shorter bit behind it.
        for root, d, l, r in (((0, 2.4, .7), Vector((0, .36, .93)), 4.1, .84), ((0, 1.0, 1.3), Vector((0, .14, .99)), 1.7, .5)):
            root, d = Vector(root), d.normalized()
            k.tube(B, [root - d * .4, root + d * .25], [r * 1.26, r * 1.2], ["brass_dark"], 10)
            k.tube(B, [root + d * .22, root + d * .42], [r * 1.2, r * 1.16], ["glow_cyan"], 10)
            k.tube(B, [root + d * .4, root + d * .75], [r * 1.24, r * 1.06], ["brass"], 10)
            k.drill(B, root + d * .7, root + d * (l + .7), r * 1.04, ["steel", "brass_light"], 3, 12 if l > 2 else 7, 430 if l > 2 else 250, .3)

    # Hydraulic legs with toe armour.
    for leg, x, f, s in (("Leg_F_L", 1.85, 1.4, 1), ("Leg_B_L", 1.7, -2.4, .94)):
        with k.at((x, f, 0), (0, 0, 0), s):
            k.block(leg, (0, 0, 2.8), (1.85, 2.1, 1.85), "pearl", .55, 1, bot=.86, pair=True, bands=((.3, "pearl_shade"),))
            k.tube(leg, [(0, 0, 2.2), (0, 0, .7)], [.62, .7], ["iron"], 10, True)
            k.collar(leg, (0, 0, 1.78), (0, 0, 1), .82, .26, "brass", 10, True)
            k.collar(leg, (0, 0, 1.36), (0, 0, 1), .76, .14, "glow_cyan", 10, True)
            k.tube(leg, [(.72, .1, 2.3), (.78, .16, .8)], [.17, .17], ["steel"], 6, True)
            k.block(leg, (0, .12, .5), (1.85, 2.0, 1.0), "iron_light", .4, 1, top=.84, pair=True, bands=((.3, "iron"),))
            for i in range(3):
                q = -.56 + .56 * i
                k.limb(leg, [(q, .9, .36), (q * 1.08, 1.32 - .1 * abs(i - 1), .26)], [(.26, .32), (.2, .2)], ["brass"], 1, True, tip=0)

    # Segmented tail with a lit plug.
    tail = [Vector((0, -3.45, 5.1)), Vector((.1, -4.1, 4.7)), Vector((.25, -4.45, 3.9)), Vector((.2, -4.55, 3.1))]
    k.limb(B, tail, [.32, .27, .22, .2], ["iron_light", "steel_dark"], 1, tip=0)
    for i in (1, 2):
        k.collar(B, tail[i], tail[i + 1] - tail[i - 1], .36, .18, "brass", 8)
    k.tube(B, [tail[-1] + Vector((0, 0, .15)), tail[-1] - Vector((0, .05, .35)), tail[-1] - Vector((0, .1, .95))], [.3, .42, .05], ["brass", "glow_cyan"], 6)
    # Rear intake.
    with k.on((0, -3.5, 4.25), (0, -1, .06)):
        k.panel(B, oval(2.3, 1.25, 10, 3), .3, "iron_dark", "brass", .14, f=.14)
        for z in (-.28, 0, .28):
            k.chip(B, [(-.8, z - .07), (.8, z - .07), (.8, z + .07), (-.8, z + .07)], .1, "glow_cyan", .02, .19)
    k.report()
