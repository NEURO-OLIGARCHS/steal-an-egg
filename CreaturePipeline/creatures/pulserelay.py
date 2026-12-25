"""Pulsefrog, the Neon Circuit resident DJ: a tree frog with a subwoofer belly, studio headphones and one hand on the record."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    skin="12b9b4", skin_light="3fe0c8", skin_dark="0b7f94", back="17467f", belly="c9fbe6", night="191b4b", night_light="2f3380", steel="6a74c4", steel_light="aab4f2", ink="0d1030",
    pad="ff8a2b", pad_light="ffb765", pad_dark="d15f12", iris="ff9a2e", glint="ffe08a", mouth="0c4a63", tongue="ff6fb0", spark="ffffff", white="ffffff", blush="ff8fc2",
    glow_cyan="45f0ff", glow_magenta="ff4bcd", glow_amber="ffc04a")

PIVOTS = {"Leg_F_L": P(1.75, -.7, 2.1), "Leg_F_R": P(-1.75, -.7, 2.1)}


def build(b):
    k = Kit(b)

    def hand(bone, c, out, up, r=.27, pair=False):
        """Three fingers with round sticky pads. out = finger direction, up = palm normal."""
        c, o, u = Vector(c), Vector(out).normalized(), Vector(up).normalized()
        s = o.cross(u)
        for t in (-1, 0, 1):
            d = (o + s * t * .72).normalized()
            k.sweep(bone, [(c, .2, .18), (c + d * .62, .15, .14)], "skin_light", 6, 2, pair=pair, up=u)
            k.blob(bone, c + d * .82, (r, r, r), "pad" if t else "pad_light", 2.1, 7, 4, pair=pair)

    # Folded jumping legs.
    leg = "Leg_F_L"
    k.blob(leg, (2.05, -.5, 1.6), (.95, 1.75, 1.2), "skin", 2.4, 12, 7, (22, 0, -14), True, lambda d: "back" if d.z > .55 else None)
    k.sweep(leg, [((2.55, .7, 1.75), .5, .5), ((2.75, -.3, .75), .4, .36), ((2.6, .5, .38), .36, .3)], "skin_dark", 8, 2.2, pair=True, dome=(.25, .1))
    for dx, f, r in ((-.72, 1.9, .34), (0, 2.15, .38), (.72, 1.85, .34)):
        k.sweep(leg, [((2.55, .5, .3), .28, .22), ((2.6 + dx, f, .24), .2, .16)], "skin", 6, 2.2, pair=True)
        k.blob(leg, (2.62 + dx * 1.08, f + .18, .26), (r, r, .26), "pad", 2.3, 8, 4, pair=True)

    # Cabinet belly.
    body = k.blob("Body", (0, -.3, 3.1), (2.25, 1.95, 2.35), "skin", 2.6, 14, 9, paint=lambda d: "back" if d.y < -.3 and d.z > -.5 else ("belly" if d.y > .45 else None))
    c, n = Vector((0, 1.5, 3.0)), Vector((0, 1, .06))
    k.disc("Body", c, n, 1.62, 1.62, .32, "night", 20, 2, sink=.5, rim="steel", soft=True, bevel=.86)
    k.ring("Body", c + n * .32, n, 1.36, .15, "glow_magenta", 18, 4)
    k.disc("Body", c + n * .28, n, 1.2, 1.2, .1, "night_light", 18, 2, sink=0, bevel=.95)
    k.ring("Body", c + n * .38, n, .86, .11, "steel", 14, 4)
    k.disc("Body", c + n * .3, n, .74, .74, .12, "night", 14, 2, sink=0)
    k.blob("Body", c + n * .4, (.5, .34, .5), "glow_cyan", 2, 12, 6)
    for i in range(6):
        a = radians(60 * i + 30)
        k.disc("Body", c + n * .3 + Vector((cos(a) * 1.5, 0, sin(a) * 1.5)), n, .1, .1, .1, "steel_light", 6, 2, sink=0)

    # Amplifier on the back with live equaliser bars.
    k.box("Body", (0, -2.35, 3.55), (2.9, .95, 2.3), "night", .2)
    k.box("Body", (0, -2.82, 3.55), (2.5, .12, 1.9), "night_light", .04)
    for i, h in enumerate((.7, 1.25, 1.6, 1.0, .5)):
        k.box("Body", (-.92 + .46 * i, -2.93, 2.75 + h / 2), (.3, .14, h), ("glow_cyan", "glow_magenta", "glow_amber", "glow_magenta", "glow_cyan")[i], .03, jitter=0)
    k.ring("Body", (0, -2.35, 4.6), (0, 1, 0), .62, .13, "steel", 12, 5, arc=(0, .5))
    for x in (-1.15, 1.15):
        k.sweep("Body", [((x, -2.1, 4.6), .16, .09), ((x * 1.1, -.9, 5.25), .16, .09), ((x * 1.1, .6, 5.0), .16, .09)], "pad", 6, 3)

    # Wide head.
    def mask(d):
        if d.z < -.22:
            return "belly"
        return "back" if d.z > .35 and d.y < .05 else ("skin_light" if d.z > .5 else None)
    with k.pose((0, .3, 5.2), 1.0, (0, 6, 0)):
        head = k.blob("Head", (0, .45, 6.2), (2.75, 1.95, 1.45), "skin", 2.5, 16, 9, paint=mask)
        k.rope("Head", [head.at((x, 1, -.14 - .2 * max(0, 1 - abs(x) / .95) ** .8 + .1 * (abs(x) > .9)), .03)[0] for x in (-.98, -.8, -.55, -.25, 0, .25, .55, .8, .98)], .085, "mouth", 4)
        k.disc("Head", *head.at((.17, 1, .18)), .09, .07, .03, "ink", 6, pair=True)
        k.disc("Head", *head.at((.98, 1, .05)), .32, .2, .07, "blush", 8, pair=True)
        # Periscope eyes, half lidded: too cool to blink.
        for s in (1, -1):
            c = Vector((1.38 * s, .95, 7.55))
            k.blob("Head", c, (1.02, .98, .98), "skin", 2.1, 11, 7, paint=lambda d: "back" if d.y < -.1 else None)
        k.eye("Head", (1.38, 1.72, 7.62), (.16, 1, .06), .72, .7, "iris", "glint", white="white", lid=(.3, .1), skin="skin_dark", pupil=(.8, .42), size=.76, turn=0)
        # Studio headphones.
        k.ring("Head", (0, .2, 6.55), (0, 1, 0), 2.95, .24, "night", 14, 5, arc=(.02, .48), up=(0, 0, 1))
        k.ring("Head", (0, .2, 6.55), (0, 1, 0), 3.22, .1, "glow_magenta", 12, 4, arc=(.1, .4), up=(0, 0, 1))
        k.sweep("Head", [((-1.0, .2, 9.42), .42, .3), ((0, .2, 9.6), .5, .32), ((1.0, .2, 9.42), .42, .3)], "pad", 8, 2.6, dome=(.2, .2))
        for x, r, slot in ((2.72, 1.12, "pad_dark"), (2.95, 1.2, "pad")):
            k.loft("Head", (x, .3, 6.35), [(0, r * .9, r * .9, slot), (.12, r, r, slot), (.3, r, r, slot), (.4, r * .9, r * .9, slot)], (1, 0, 0), (0, 0, 1), 12, True)
        k.loft("Head", (3.3, .3, 6.35), [(0, 1.0, 1.0, "night"), (.42, .98, .98, "night"), (.56, .8, .8, "night_light")], (1, 0, 0), (0, 0, 1), 12, True)
        k.ring("Head", (3.86, .3, 6.35), (1, 0, 0), .62, .1, "glow_cyan", 14, 4, True)
        k.disc("Head", (3.84, .3, 6.35), (1, 0, 0), .34, .34, .16, "steel_light", 8, 2, sink=.1, pair=True)

    # Left hand holds a headphone cup, right hand spins a record.
    k.sweep("Body", [((1.85, .5, 4.35), .5, .5), ((3.3, 1.35, 3.75), .4, .4), ((3.95, 1.5, 4.7), .32, .32, "skin_light"), ((3.95, 1.4, 5.3), .3, .3, "skin_light")], "skin", 9, 2.2, up=(0, 1, 0), dome=(.3, .1))
    hand("Body", (4.02, 1.3, 5.45), (.05, -.35, 1), (1, .3, 0))
    k.sweep("Body", [((-1.85, .5, 4.35), .5, .5), ((-3.1, 1.3, 3.55), .4, .4), ((-3.45, 2.3, 3.85), .3, .3, "skin_light")], "skin", 9, 2.2, up=(0, 0, 1), dome=(.3, .1))
    rec, up = Vector((-3.5, 2.75, 3.62)), Vector((-.12, .42, .9)).normalized()
    k.disc("Body", rec, up, 1.5, 1.5, .1, "ink", 20, 2, up=(0, 1, 0), sink=.08, bevel=.97)
    k.disc("Body", rec - up * .08, -up, 1.5, 1.5, .06, "night", 20, 2, up=(0, 1, 0), sink=.02, bevel=.97)
    for r, slot in ((1.28, "night_light"), (.98, "steel")):
        k.ring("Body", rec + up * .1, up, r, .04, slot, 18, 3, up=(0, 1, 0))
    k.disc("Body", rec + up * .1, up, .52, .52, .06, "glow_amber", 12, 2, up=(0, 1, 0), sink=0)
    k.disc("Body", rec + up * .14, up, .14, .14, .1, "ink", 6, 2, up=(0, 1, 0), sink=0)
    hand("Body", rec + Vector((.1, -.72, .5)), (-.05, 1, -.32), up)
