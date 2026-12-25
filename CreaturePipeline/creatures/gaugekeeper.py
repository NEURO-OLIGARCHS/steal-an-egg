"""Gaugeclaw (asset key Gaugekeeper), a boiler crab: pressure dials for a shell, wrench claws and a red valve wheel."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit, oval

PALETTE = {
    "enamel": "1f9a8c", "enamel_light": "39c9b0", "enamel_dark": "14655f", "enamel_deep": "0f4648",
    "brass": "e2a63d", "brass_light": "ffdc84", "brass_dark": "a56b27", "steel": "aebccb", "steel_light": "dfe8ef", "steel_dark": "6d7b8e",
    "dial": "fff4d8", "dial_shade": "ecd9ab", "tick": "3b3340", "green": "74c95a", "yellow": "ffcb45", "red": "f0483c", "red_dark": "b02c2f",
    "ink": "1a1d29", "white": "ffffff", "iris": "f08a24", "iris_light": "ffd35a", "spark": "ffffff", "mouth": "3f1d2a", "glow_amber": "ffae3d", "glow_cyan": "68f2ff",
}
PIVOTS = {"Leg_F_L": (2.5, .9, 2.1), "Leg_F_R": (-2.5, .9, 2.1), "Leg_B_L": (2.5, -1.2, 2.1), "Leg_B_R": (-2.5, -1.2, 2.1)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))


def dial(k, r, needle, zones, glow=None, rich=True):
    """Pressure gauge facing local forward."""
    B = "Body"
    k.tube(B, [(0, -.75, 0), (0, .1, 0)], [r * 1.06, r * 1.2], ["brass_dark"], 14)
    k.ring(B, (0, .12, 0), (0, 1, 0), r * 1.12, r * .15, "brass", 16 if rich else 12, 5 if rich else 4)
    k.chip(B, oval(r * 2.06, r * 2.06, 18, 2), .3, "dial", .02, .16)
    # Coloured pressure arc.
    for i, slot in enumerate(zones):
        a, c = radians(215 - 250 / len(zones) * i - 4), radians(215 - 250 / len(zones) * (i + 1) + 4)
        out = [(q * r * cos(t), q * r * sin(t)) for q, t in ((.9, a), (.9, (a + c) / 2), (.9, c), (.66, c), (.66, (a + c) / 2), (.66, a))]
        k.chip(B, out, .1, slot, .01, .2)
    if rich:
        for i in range(7):
            t = radians(215 - 250 / 6 * i)
            d, s = Vector((cos(t), sin(t))), Vector((-sin(t), cos(t))) * .045
            k.chip(B, [tuple(d * r * .62 + s), tuple(d * r * .46 + s * .7), tuple(d * r * .46 - s * .7), tuple(d * r * .62 - s)], .08, "tick", .005, .205)
    t = radians(needle)
    d, s = Vector((cos(t), sin(t))), Vector((-sin(t), cos(t)))
    k.chip(B, [tuple(d * r * .8), tuple(s * r * .13), tuple(-d * r * .26 + s * r * .08), tuple(-d * r * .26 - s * r * .08), tuple(-s * r * .13)], .12, "red", .02, .3)
    k.chip(B, oval(r * .34, r * .34, 8, 2), .16, "brass_dark", .04, .38)
    if glow:
        k.chip(B, oval(r * .5, r * .2, 6, 3, 0, -r * .66), .1, glow, .02, .22)


def build(b):
    k = Kit(b)
    B = "Body"

    # Wide enamel carapace with a brass rim and a paler belly.
    k.block(B, (0, -.1, 2.1), (6.1, 4.4, 1.3), "enamel_deep", .5, 2, bot=(.78, .78))
    k.block(B, (0, -.1, 3.55), (6.3, 4.6, 2.1), "enamel", .75, 2, top=(.66, .66), bands=((.42, "enamel_dark"),))
    k.stack(B, [(2.42, 3.1, 2.25, .9, 0, -.1), (2.52, 3.32, 2.45, 1.0, 0, -.1), (2.78, 3.32, 2.45, 1.0, 0, -.1), (2.9, 3.1, 2.25, .9, 0, -.1)], "brass")
    for i in range(7):
        a = radians(-60 + 50 * i)
        x, f = 3.28 * cos(a), -.1 + 2.4 * sin(a)
        if f < 2:
            k.rivet(B, (x, f, 2.66), (cos(a), sin(a), 0), .17, "brass_light")
    for x, z, w in ((2.86, 3.3, .5), (2.62, 3.86, .42)):
        k.block(B, (x, .75, z), (w, 1.3, .36), "enamel_light", .12, 1, (0, 32, -14), pair=True)

    # Shell of three gauges: a big one leaning back on top, two small ones on the shoulders.
    with k.at((0, -.35, 4.95), (24, 0, 0)):
        k.block(B, (0, -1.05, -.25), (3.5, 1.5, 3.1), "enamel", .6, 2, bands=((.4, "enamel_dark"),))
        with k.at((0, -.1, .1)):
            dial(k, 1.72, 62, ("green", "green", "yellow", "red"), "glow_amber")
    for s, needle, zones in ((1, 140, ("green", "yellow", "red")), (-1, 40, ("green", "yellow", "red"))):
        with k.at((2.35 * s, .1, 4.75), (20, 16 * s, 24 * s)):
            dial(k, .95, needle, zones, rich=False)
    # Pipes tie the gauges together and vent at the back.
    k.limb(B, [(1.25, -1.35, 5.9), (2.0, -1.7, 5.75), (2.45, -1.75, 4.9), (2.35, -1.55, 3.6)], [.2, .2, .2, .2], ["brass", "brass_dark", "brass"], 1, True)
    for p in ((2.45, -1.75, 4.9), (2.0, -1.7, 5.75)):
        k.ball(B, p, (.32, .32, .32), "brass_light", True, 7, 4)
    # Red valve wheel on a stem.
    k.tube(B, [(0, -1.5, 6.2), (0, -1.6, 7.5)], [.26, .2], ["steel_dark"], 8)
    k.collar(B, (0, -1.52, 6.45), (0, -.08, 1), .46, .3, "brass", 8)
    with k.at((0, -1.6, 7.45), (12, 0, 0)):
        k.ring(B, (0, 0, 0), (0, 0, 1), 1.0, .19, "red", 14, 5, up=(0, 1, 0))
        for i in range(3):
            a = 2 * pi * i / 3 + .5
            k.limb(B, [(0, 0, .02), (cos(a) * .95, sin(a) * .95, 0)], [.12, .12], ["red_dark"], 0, tip=0)
        k.block(B, (0, 0, .06), (.52, .52, .36), "brass_light", .14, 1)

    # Face plate, stern eyes on short brass collars and a riveted grin.
    k.block(B, (0, 2.1, 2.95), (3.3, .9, 1.65), "enamel_light", .4, 2, (-6, 0, 0), top=.9)
    for s in (1, -1):
        k.tube(B, [(.86 * s, 1.75, 3.4), (.98 * s, 2.0, 4.25)], [.4, .34], ["brass_dark"], 8)
        k.block(B, (1.0 * s, 2.0, 4.7), (1.5, 1.2, 1.45), "enamel", .5, 2, (0, 5 * s, 8 * s))
    k.eyes(B, (1.06, 2.62, 4.7), 1.06, 1.12, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=9, look=(-.07, -.02), lid="enamel_dark", cover=.18,
           slope=.24, iris=.78, pupil=.42, rim=.12, roll=4)
    k.grin(B, (0, 2.6, 3.02), 1.6, .52, "mouth", None, "dial", -6, "brass")
    for x in (1.25,):
        k.dot(B, (x, 2.52, 2.85), (.15, 1, .05), (.46, .34), "red", .06, pair=True)

    # Wrench claws: jointed brass arms ending in open steel jaws.
    k.ball(B, (2.75, 1.7, 2.75), (.62, .62, .62), "brass", True, 9, 6)
    k.limb(B, [(2.75, 1.75, 2.75), (3.85, 2.35, 2.95)], [.4, .46], ["steel_dark"], 1, True)
    k.ball(B, (4.05, 2.45, 3.0), (.6, .6, .6), "brass", True, 9, 6)
    k.block(B, (4.1, 2.6, 3.85), (.95, .95, 1.3), "enamel", .28, 1, (8, 6, 0), pair=True)
    k.collar(B, (4.15, 2.7, 4.45), (.08, .12, 1), .62, .3, "brass", 8, True)
    with k.at((4.25, 2.85, 5.6), (8, 8, 24), 1.18):
        jaw = [(-.42, -.95), (.42, -.95), (.62, -.4), (1.15, .05), (1.2, .85), (.86, 1.42), (.44, 1.3), (.5, .55), (.2, .22), (-.24, .2), (-.52, .5), (-.4, 1.05), (-.78, 1.3), (-1.16, .8), (-1.12, .05), (-.62, -.4)]
        k.panel(B, jaw, .62, "steel_light", "steel", .13, True, f=.31)
        k.panel(B, oval(.7, .7, 8, 2, 0, -.32), .3, "enamel", "brass", .12, True, f=.5)
        k.chip(B, oval(.24, .24, 6, 2, 0, -.32), .1, "glow_cyan", .03, .53, True)
        for z in (.42, .72):
            k.block(B, (.62, 0, z), (.2, .5, .16), "steel_dark", .04, 0, pair=True)

    # Eight pointed legs, two per swinging section.
    for bone, f0, f1, spread in (("Leg_F_L", .95, 1.35, 3.95), ("Leg_F_L", .2, .1, 4.25), ("Leg_B_L", -.75, -1.2, 4.2), ("Leg_B_L", -1.55, -2.45, 3.75)):
        a, c, d = Vector((2.45, f0, 2.05)), Vector((spread - .45, f1, 2.25)), Vector((spread, f1 * 1.12, .02))
        k.limb(bone, [a, c], [.36, .3], ["enamel_dark"], 1, True, tip=0)
        k.ball(bone, c + Vector((.04, 0, .02)), (.38, .38, .36), "brass", True, 7, 4)
        k.limb(bone, [c, c.lerp(d, .45), d], [.27, .24, .05], ["enamel_light", "steel"], 1, True, tip=0)
    # Back plate with a warning lamp.
    with k.on((0, -2.18, 3.0), (0, -1, .15)):
        k.panel(B, oval(2.0, 1.0, 8, 3.4), .3, "enamel_dark", "brass", .14, f=.16)
        for x in (-.5, 0, .5):
            k.chip(B, oval(.24, .56, 6, 3, x), .1, "glow_amber", .03, .22)
    k.report()
