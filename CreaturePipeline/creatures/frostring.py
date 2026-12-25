"""Frostring, an ice serpent of Frostpine Hollow that floats as a closed hoop. Aurora fins crest its outer rim, a snowflake hangs inside."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    scale="1c86a6", scale_dark="12597f", scale_light="37b4c8", belly="d9fbf4", belly_shade="9fe3dc", ink="101d3a", mouth="2a2b57", tongue="ff7fb5",
    fin1="5df2b4", fin2="3fd9d2", fin3="4aa7f2", fin4="7f7df5", fin5="b86cf0", fin6="f27ad6", ice="8fdcf7", ice_light="d5f6ff", ice_deep="4aa9e0",
    white="ffffff", spark="ffffff", iris="ffb62e", glint="ffe98a", glow_flake="b2f6ff", glow_aurora="7dffcf", glow_violet="c79bff")
PIVOTS = {}

C, R = Vector((0, 0, 4.7)), 3.3
FINS = ("fin1", "fin2", "fin3", "fin4", "fin5", "fin6")


def spot(t):
    """Point, outward direction and heading at t = 0 (tail) .. 1 (neck) on an overlapping hoop."""
    a = radians(62 - 312 * t)
    out = Vector((cos(a), 0, sin(a)))
    p = C + out * R + Vector((0, -.95 + 1.7 * t, 0))
    return p, out, Vector((sin(a), 0, -cos(a)))


def girth(t):
    return .3 + .78 * min(1, t * 1.5) ** .8 - .1 * max(0, t - .85) / .15


def build(b):
    k = Kit(b)

    # Hoop body: pale scutes face the centre, darker back outside.
    def tint(p):
        d = Vector((p.x - C.x, 0, p.z - C.z)).length
        if d < R - .38:
            return "belly" if int((p.x * 1.7 + p.z * 1.3) * 1.2) % 2 else "belly_shade"
        return "scale_dark" if d > R + .52 else None
    steps = 30
    rings = [(spot(i / steps)[0], girth(i / steps), girth(i / steps)) for i in range(steps + 1)]
    k.sweep("Body", rings, "scale", 10, 2.3, up=(0, 1, 0), tint=tint, dome=(.2, 0))

    # Aurora crest: overlapping fins whose colour drifts from mint to rose along the rim.
    count = 25
    for i in range(count):
        t = .05 + .87 * i / (count - 1)
        p, out, ahead = spot(t)
        g = girth(t)
        size = (.75 + .95 * sin(pi * min(1, t * 1.05)) + .28 * sin(i * 1.9)) * (1 if i % 2 else .8)
        tone = FINS[min(5, int(t * 6.3))], FINS[min(5, int(t * 6.3) + 1)]
        base = p + out * (g - .12)
        k.lock("Body", base + ahead * .1, base + out * size - ahead * size * .55, .4, (tone[0], tone[1], tone[1]), (0, 1, 0), thick=.16)
        if i % 4 == 2:
            q = base + out * size - ahead * size * .55
            k.shard("Body", q - (out - ahead * .55) * .22, q + (out - ahead * .55) * .22, .15, ("glow_aurora",) if t < .5 else ("glow_violet",), 4, .5, .4)
    # Side scales, a frosted row on both flanks.
    for i in range(13):
        t = .16 + .72 * i / 12
        p, out, ahead = spot(t)
        g = girth(t)
        for s in (1, -1):
            k.disc("Body", p + Vector((0, g * .9 * s, 0)) + out * .1, (0, s, 0), .3, .22, .16, "ice" if i % 2 else "scale_light", 6, 2, up=out, sink=.2)
    # Tail fan.
    p, out, ahead = spot(0)
    for turn, l, tone in ((-34, 1.5, 0), (0, 2.0, 1), (34, 1.5, 2)):
        d = (-ahead * cos(radians(turn)) + out * sin(radians(turn)))
        k.lock("Body", p + ahead * .1, p + d * l, .42, (FINS[tone], FINS[tone + 1], FINS[tone + 1]), (0, 1, 0), thick=.18)

    # Snowflake core.
    f0 = Vector((0, 0, 4.7))
    for i in range(6):
        d = Vector((sin(radians(60 * i)), 0, cos(radians(60 * i))))
        s = Vector((d.z, 0, -d.x))
        k.shard("Body", f0 + d * .3, f0 + d * 1.75, .17, ("glow_flake",), 4, .6, .8)
        for m in (1, -1):
            k.shard("Body", f0 + d * .85, f0 + d * 1.35 + s * .5 * m, .12, ("ice_light", "ice"), 4, .5, .8)
    k.disc("Body", f0, (0, 1, 0), .5, .5, .3, "glow_flake", 6, 2, sink=0, turn=30, rim="ice")
    k.disc("Body", f0, (0, -1, 0), .5, .5, .3, "glow_flake", 6, 2, sink=0, turn=30, rim="ice")

    # Neck leaves the hoop at the top and turns to face forward.
    p, out, ahead = spot(1)
    k.sweep("Body", [(p - ahead * .6, 1.0, 1.0), (p + ahead * .55 + Vector((0, .35, .1)), 1.05, 1.05), (Vector((0, 1.5, 8.35)), 1.15, 1.1), (Vector((0, 2.2, 8.4)), 1.1, 1.05)], "scale", 10, 2.3, up=(0, 1, 0),
            tint=lambda q: "belly" if q.z < 7.7 else None, dome=(0, .3))

    def mask(d):
        if d.z < -.18:
            return "belly"
        return "scale_dark" if abs(d.x) < .3 and d.z > .25 else ("scale_light" if d.z > .1 else None)
    with k.pose((0, 2.0, 8.3), 1.0, (-6, -5, 0)):
        head = k.blob("Head", (0, 2.5, 8.55), (1.75, 1.6, 1.3), "scale", 2.6, 16, 9, paint=mask)
        k.sweep("Head", [((0, 3.5, 8.25), 1.2, .82), ((0, 4.45, 8.08), .95, .62)], "scale_light", 12, 2.7, dome=(0, .32), paint=lambda s, a: "belly" if a > 200 and a < 340 else None)
        k.disc("Head", (.36, 4.62, 8.48), (.25, 1, .6), .13, .1, .05, "ink", 6, pair=True)
        k.rope("Head", [(0, 4.86, 7.9), (.42, 4.74, 7.8), (.86, 4.3, 7.86), (1.2, 3.55, 8.06)], .07, "mouth", 4, True)
        b.spike("Head", P(.5, 4.62, 7.85), P(.53, 4.66, 7.42), width=.24, tip_width=.03, sides=5, slot="white", mirror=True)
        k.slate("Head", [(-.12, 4.8, 7.82), (.12, 4.8, 7.82), (.12, 5.0, 7.4), (.24, 5.02, 7.18), (0, 5.02, 7.28), (-.24, 5.02, 7.18), (-.12, 5.0, 7.4)], .08, "tongue", inset=.02, normal=(0, 1, 0))
        p, n = head.at((.64, 1, .22))
        k.eye("Head", p, (n.x * .85, n.y, .16), .54, .6, "iris", "glint", lid=(.38, .28), skin="scale_dark", pupil=(.3, .74), turn=8, slit=True)
        # Fin ears and brow crystals.
        for i, (x1, f1, z1, w) in enumerate(((3.15, 1.3, 9.9, .5), (3.55, 1.1, 8.95, .52), (3.05, 1.3, 8.0, .44))):
            k.lock("Head", (1.45, 2.35, 8.85 - .3 * i), (x1, f1, z1), w, (FINS[i * 2], FINS[i * 2 + 1], FINS[i * 2 + 1]), (0, 1, 0), True, .2)
            k.rope("Head", [(1.5, 2.5, 8.85 - .3 * i), (x1 * .97, f1 + .2, z1 * .995)], .07, "ice_light", 4, True)
        k.shard("Head", (.62, 2.3, 9.6), (1.05, 1.35, 11.1), .27, ("ice", "ice_light", "ice_deep"), 5, .4, .8, True)
        k.shard("Head", (0, 2.8, 9.7), (0, 2.2, 10.75), .25, ("glow_flake",), 5, .4, .8)
        k.shard("Head", (1.05, 2.0, 9.4), (1.75, 1.3, 10.1), .19, ("ice", "ice_light", "ice_deep"), 5, .4, .8, True)
        for i in range(3):
            k.disc("Head", (0, 3.35 + .38 * i, 9.12 - .22 * i), (0, .5, 1), .26 - .04 * i, .2, .1, "ice_light", 6, 2, up=(0, 1, 0))
        k.rope("Head", [(.95, 4.3, 8.05), (1.9, 4.6, 7.9), (2.5, 4.3, 8.4)], .07, "fin1", 4, True, ends=.3)
