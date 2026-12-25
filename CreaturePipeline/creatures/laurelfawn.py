"""Laurel Crane, a tall wader of the Marble Sanctum: ivory plumage hemmed in gold, violet throat, aqua cap and a laurel wreath."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    ivory="fff6e6", light="ffffff", shade="d7cde8", violet="5f4aa8", violet_dark="44337f", violet_light="8d76d6", gold="f3b434", gold_light="ffe08a", gold_deep="c67b1d",
    aqua="2fc3bd", aqua_dark="16908f", aqua_light="8ff2de", beak="f0a63a", beak_dark="c9781f", ink="1d1836", iris="ffb52e", glint="ffe78e", spark="ffffff", blush="f4a3bb",
    glow_aqua="82f8e4", laurel="4fae7f", laurel_dark="2c8061")

PIVOTS = {"Leg_F_L": P(.78, -.1, 3.9), "Leg_F_R": P(-.78, -.1, 3.9)}
GOLD = ("gold_light", "gold", "gold_deep")


def build(b):
    k = Kit(b)

    # Long gold legs with knee cuffs and broad toes.
    leg, x = "Leg_F_L", .82
    k.sweep(leg, [((x, -.15, 4.2), .62, .8), ((x, -.12, 3.45), .4, .5), ((x, -.08, 3.05), .26, .3)], "ivory", 9, pair=True, up=(0, 1, 0), dome=(.3, .1))
    k.sweep(leg, [((x, -.08, 3.2), .19, .19), ((x, -.3, 1.95), .17, .17), ((x, -.05, .3), .17, .18)], "gold", 7, 2, pair=True, up=(0, 1, 0))
    k.blob(leg, (x, -.3, 1.95), (.3, .32, .32), "gold_light", 2.2, 7, 4, pair=True)
    k.ring(leg, (x, -.12, .95), (0, -.1, 1), .25, .1, "aqua", 8, 4, True)
    for dx, f, w in ((0, 1.25, .2), (.62, .95, .18), (-.55, .95, .18), (.05, -.85, .17)):
        k.sweep(leg, [((x, -.05, .2), .17, .17), ((x + dx * .6, f * .55, .2), .16, .15), ((x + dx, f, .1), .09, .08)], "gold", 6, 2, pair=True)

    # Teardrop body.
    k.sweep("Body", [((0, 1.75, 5.35), 1.05, 1.1), ((0, .9, 5.1), 1.5, 1.42), ((0, -.4, 4.95), 1.62, 1.42), ((0, -1.8, 5.0), 1.2, 1.05), ((0, -2.9, 5.15), .6, .55)], "ivory", 12, 2.3,
            paint=lambda s, a: "shade" if 230 < a < 310 else None, dome=(.45, .4))
    # Chest scallops with gold rims.
    for row, (z, f, n) in enumerate(((5.75, 2.1, 3), (5.2, 2.22, 4), (4.65, 1.95, 3))):
        for i in range(n):
            q = (i - (n - 1) / 2) * .62
            k.lock("Body", (q, f - abs(q) * .32, z + .25), (q * 1.1, f + .12 - abs(q) * .4, z - .62), .36, GOLD if row == 2 else ("light", "ivory", "shade"), (q * .5, 1, .2), thick=.16)

    # Folded wings: three ranks of gold-hemmed feathers, dark primaries behind.
    k.blob("Body", (1.42, .35, 5.45), (.55, 1.25, .95), "light", 2.4, 9, 6, (-10, 0, 0), True)
    for i in range(5):
        t = i / 4
        k.plume("Body", (1.6 - .1 * t, .4 - .5 * t, 5.1 + .35 * t), (1.75 - .75 * t, -3.5 - .55 * t, 3.75 + .95 * t), .42, ("violet_light", "violet", "violet_dark"), "gold", (1, 0, .35), True)
    for i in range(4):
        t = i / 3
        k.plume("Body", (1.85 - .2 * t, .75 - .3 * t, 4.95 + .8 * t), (2.02 - .5 * t, -2.0 - .3 * t, 4.1 + 1.25 * t), .42, ("light", "ivory", "shade"), "gold", (1, .05, .3), True)
    for i in range(4):
        t = i / 3
        k.plume("Body", (1.93 - .25 * t, 1.25 - .2 * t, 5.1 + .75 * t), (2.12 - .3 * t, -.5, 4.6 + 1.15 * t), .38, ("aqua_light", "aqua", "aqua_dark"), "gold_light", (1, .1, .25), True)
    k.jewel("Body", (1.98, 1.1, 5.6), (1, .35, .2), .27, "glow_aqua", "gold", True, 6)

    # Drooping bustle of curled tail plumes.
    for x0, x1, f1, z1, tones in ((0, 0, -4.9, 4.3, "aqua"), (.35, .7, -4.7, 3.9, "violet"), (.6, 1.25, -4.3, 4.1, "aqua"), (.25, .45, -4.6, 5.1, "violet")):
        light = tones + "_light"
        k.plume("Body", (x0, -2.6, 5.35), (x1, f1, z1), .42, (light, tones, tones + "_dark"), "gold", (0, -.35, 1), x0 > 0, .2, .55)

    # S-shaped neck with a violet throat.
    neck = [((0, 1.6, 5.7), .95, .95), ((0, 2.3, 6.5), .66, .68), ((0, 2.35, 7.3), .54, .56), ((0, 2.0, 8.1), .52, .54), ((0, 2.0, 8.9), .6, .62)]
    k.sweep("Body", neck, "ivory", 10, 2.2, up=(0, 1, 0), tint=lambda q: "violet" if q.z > 6.35 and q.y > 2.25 - .35 * (q.z > 7.6) else None)

    # Laurel garland resting on the shoulders.
    c = Vector((0, 1.72, 5.98))
    s, u = Vector((1, 0, 0)), Vector((0, .84, -.52))
    for i in range(11):
        a = 2 * pi * (i + .5) / 11
        d = s * cos(a) + u * sin(a)
        t = (u * cos(a) - s * sin(a)) * (1 if cos(a) < 0 else -1)
        p = c + d * 1.12
        for m, tones in ((.42, ("laurel", "laurel_dark", "laurel_dark")), (-.28, GOLD)):
            k.lock("Body", p, p + t * .74 + d * m + Vector((0, .1, .16)), .24, tones, Vector((0, .5, .85)) + d * .4, thick=.13)
    k.jewel("Body", c + u * 1.3 + Vector((0, .1, 0)), (0, 1, .2), .32, "glow_aqua", "gold", False, 8)

    # Head.
    with k.pose((0, 2.1, 9.0), 1.12, (0, -4, 0)):
        head = k.blob("Head", (0, 2.45, 9.6), (1.22, 1.3, 1.15), "ivory", 2.4, 13, 8, paint=lambda d: "aqua" if d.z > .62 else ("violet" if d.z < -.55 else None))
        k.sweep("Head", [((0, 3.4, 9.5), .52, .42), ((0, 4.3, 9.36), .34, .27), ((0, 5.3, 9.18), .2, .16), ((0, 6.2, 8.95), .05, .05)], "beak", 8, 2.2, paint=lambda s, a: "beak_dark" if 180 < a < 360 else None)
        k.rope("Head", [(.5, 3.45, 9.38), (.36, 4.3, 9.3), (.2, 5.3, 9.13)], .035, "ink", 3, True)
        for side in (1, -1):
            k.disc("Head", (.2 * side, 4.05, 9.64), (.5 * side, .1, 1), .07, .16, .03, "ink", 6, up=(0, 1, 0))
        p, n = head.at((.82, 1, .12))
        k.eye("Head", p, (n.x, n.y * .95, .1), .44, .5, "iris", "glint", lid=(.45, .12), skin="violet_light", pupil=(.5, .62), turn=6)
        k.sweep("Head", [((1.18, 2.35, 9.85), .15, .12), ((1.32, 1.75, 10.05), .12, .1), ((1.25, 1.1, 10.4), .03, .03)], "violet", 6, 2, pair=True)
        k.disc("Head", *head.at((1, .72, -.35)), .22, .13, .06, "blush", 8, pair=True)
        # Wreath and crest.
        for i in range(5):
            a = radians(68 - 36 * i)
            d = Vector((cos(a), sin(a), 0))
            t = Vector((sin(a), -cos(a), 0))
            p = Vector((d.x * 1.12, 2.45 + d.y * 1.18, 10.12))
            k.lock("Head", p, p + t * .62 + d * .28 + Vector((0, 0, .4)), .2, GOLD, d + Vector((0, 0, .2)), True, .12)
            k.lock("Head", p, p + t * .6 + d * .3 - Vector((0, 0, .12)), .18, ("laurel", "laurel_dark", "laurel_dark"), d + Vector((0, 0, .2)), True, .1)
        k.jewel("Head", head.at((0, 1, .62), .02)[0], (0, 1, .5), .22, "glow_aqua", "gold", False, 6)
        for x1, f1, z1, tones in ((0, .2, 12.0, ("aqua_light", "aqua", "aqua_dark")), (.42, -.1, 11.6, ("violet_light", "violet", "violet_dark")), (-.42, -.1, 11.6, ("violet_light", "violet", "violet_dark"))):
            k.plume("Head", (x1 * .3, 2.0, 10.55), (x1, f1, z1), .24, tones, "gold", (0, .6, 1), thick=.16)
