"""Alabaster Hippocamp, a sea horse of the Marble Sanctum: alabaster forequarters, scaled fish tail and a mane of breaking waves."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    stone="fae9d4", light="ffffff", shade="cfd3ea", aqua="27b3c0", aqua_dark="15788f", aqua_light="6fe0dc", deep="0f5676", foam="ffffff", foam_shade="d3f3f4",
    gold="f3b434", gold_light="ffe08a", gold_deep="c67b1d", ink="172040", nose="d995a8", mouth="4d3560", iris="6a55d8", glint="c3b2ff", spark="ffffff", blush="f6a6b8",
    coral="ff9a86", glow_aqua="86fbe8")

PIVOTS = {"Leg_F_L": P(1.05, 1.7, 3.9), "Leg_F_R": P(-1.05, 1.7, 3.9)}
GOLD = ("gold_light", "gold", "gold_deep")


def build(b):
    k = Kit(b)

    def wave(bone, root, size, lean, thick, pair=False, x=0.0):
        """A breaking wave seen from the side: root on the neck line, crest hooked forward, foam lip on top."""
        o = Vector(root)
        c, s = cos(radians(lean)), sin(radians(lean))
        def at(f, z, dx=0):
            return o + Vector((x + dx, (f * c - z * s) * size, (f * s + z * c) * size))
        body = [(-.55, -.25), (-.95, .3), (-1.0, .85), (-.68, 1.35), (-.1, 1.6), (.5, 1.5), (.82, 1.12), (.78, .8), (.5, 1.02), (.12, 1.05), (-.12, .78), (-.05, .38), (.45, .05), (.5, -.25)]
        k.slate(bone, [at(*q) for q in body], thick * size, "aqua", "aqua_light", "aqua", .1 * size, (1, 0, 0), pair, True)
        lip = [((-1.02, .45), .1), ((-1.02, .92), .16), ((-.68, 1.44), .2), ((-.08, 1.7), .22), ((.52, 1.6), .2), ((.9, 1.18), .17), ((.8, .74), .1)]
        k.sweep(bone, [(at(*q), r * size * 1.35, r * size) for q, r in lip], "foam", 6, 2.2, up=(1, 0, 0), pair=pair, paint=lambda i, a: "foam_shade" if 200 < a < 340 else None)

    # Alabaster chest flowing into a fish tail that props the body and curls up behind.
    def skin(q):
        if q.y < -.2:
            return ("aqua", "aqua_light", "aqua_dark")[int((q.y * 1.35 + q.z * 1.9) * 1.1) % 3]
        return None
    tail = [((0, 1.55, 4.3), 1.55, 1.75), ((0, .55, 3.7), 1.62, 1.7), ((0, -.6, 2.75), 1.5, 1.5), ((0, -1.9, 1.75), 1.35, 1.3), ((0, -3.3, 1.2), 1.18, 1.12), ((0, -4.6, 1.35), .98, .92),
            ((0, -5.55, 2.25), .8, .76), ((0, -5.8, 3.4), .64, .6), ((0, -5.45, 4.5), .48, .46), ((0, -5.1, 5.3), .36, .34)]
    k.sweep("Body", tail, "stone", 12, 2.3, tint=skin, dome=(.6, 0), paint=lambda s, a: "foam_shade" if s > 1 and 235 < a < 305 else None)
    # Gold girdle where marble turns to scales, scallop shells on the flanks.
    k.ring("Body", (0, -.12, 3.12), (0, 1, .78), 1.62, .17, "gold", 16, 4)
    for i in range(9):
        a = radians(-100 + 25 * i)
        d = Vector((sin(a), 0, 0)) + Vector((0, -.62, .79)) * cos(a)
        p = Vector((0, -.22, 3.02)) + d * 1.55
        k.lock("Body", p, p + Vector((0, -.86, -.62)) * 1.0 + d * .16, .36, ("aqua_light", "aqua", "deep"), d, thick=.18)
    for i in range(7):
        a = radians(-90 + 30 * i)
        d = Vector((sin(a), 0, 0)) + Vector((0, -.45, .89)) * cos(a)
        p = Vector((0, -1.55, 2.0)) + d * 1.32
        k.lock("Body", p, p + Vector((0, -.95, -.35)) + d * .12, .38, ("aqua", "aqua_dark", "deep"), d, thick=.18)
    # Dorsal fins along the tail.
    for p, q, w in (((0, -2.6, 2.4), (0, -3.6, 3.9), .55), ((0, -3.7, 2.1), (0, -4.5, 3.3), .46)):
        k.plume("Body", p, q, w, ("aqua_light", "aqua_light", "aqua"), "foam", (1, 0, 0), thick=.2)
    # Broad fluke.
    fluke = [(.0, -5.15, 5.0), (.75, -5.15, 5.35), (1.75, -5.35, 5.6), (2.75, -5.75, 6.5), (3.0, -5.95, 7.5), (2.25, -5.75, 7.15), (1.5, -5.5, 7.3), (.8, -5.25, 6.75), (0, -5.05, 6.2)]
    k.slate("Body", fluke, .36, "aqua", "aqua_light", "aqua_dark", .13, (0, 1, .3), True, True)
    for q in ((2.6, -5.52, 6.95), (1.85, -5.28, 6.85), (1.05, -5.02, 6.4)):
        k.rope("Body", [(.3, -4.93, 5.45), Vector((.3, -4.9, 5.45)).lerp(Vector(q), .55), q], .07, "foam_shade", 4, True)
    k.jewel("Body", (0, -4.86, 5.35), (0, 1, .1), .36, "glow_aqua", "gold", False, 8)

    # Forelegs end in shell hooves with fin fetlocks.
    leg, x, f = "Leg_F_L", 1.05, 1.95
    k.blob(leg, (x, f - .2, 3.75), (.78, 1.0, 1.15), "stone", 2.4, 9, 6, pair=True)
    k.sweep(leg, [((x + .03, f - .1, 3.1), .56, .62), ((x + .05, f + .15, 2.0), .43, .46), ((x + .05, f + .05, .85), .42, .44, "light")], "stone", 9, pair=True, up=(0, 1, 0))
    k.sweep(leg, [((x + .05, f + .05, .95), .5, .54), ((x + .05, f + .15, 0), .7, .78)], "gold", 10, 2.4, pair=True, up=(0, 1, 0))
    k.ring(leg, (x + .05, f + .06, .98), (0, 0, 1), .5, .11, "gold_light", 10, 4, True)
    for dz, l in ((1.9, 1.05), (1.5, .85)):
        k.plume(leg, (x + .1, f - .2, dz), (x + .3, f - .2 - l, dz + .55), .3, ("aqua_light", "aqua", "aqua_dark"), "foam", (1, 0, 0), True)

    # Neck and head.
    k.sweep("Body", [((0, 1.7, 4.6), 1.35, 1.45), ((0, 2.2, 5.9), 1.05, 1.2), ((0, 2.4, 7.1), .92, 1.1)], "stone", 12, 2.3, up=(0, 1, 0), dome=(.3, .2))
    with k.pose((0, 2.4, 7.2), 1.12, (4, 0, 0)):
        head = k.blob("Head", (0, 2.95, 7.95), (1.35, 1.4, 1.25), "stone", 2.4, 13, 8, paint=lambda d: "light" if d.z > .5 else None)
        k.sweep("Head", [((0, 3.75, 7.6), 1.02, .92), ((0, 4.75, 7.15), .8, .7), ((0, 5.4, 6.95), .84, .68)], "stone", 12, 2.5, dome=(0, .32), paint=lambda s, a: "light" if s > 0 else None)
        k.disc("Head", (.42, 5.72, 7.2), (.45, 1, .35), .15, .12, .04, "nose", 7, pair=True, sink=.1)
        k.rope("Head", [(0, 5.82, 6.62), (.4, 5.68, 6.58), (.78, 5.2, 6.82), (.86, 4.95, 7.0)], .06, "mouth", 4, True)
        p, n = head.at((.84, 1, .14))
        k.eye("Head", p, (n.x, n.y, .1), .47, .58, "iris", "glint", lid=(.62, .14), skin="aqua_light", pupil=(.52, .64), turn=-4)
        k.disc("Head", *head.at((1, .95, -.5)), .26, .16, .06, "blush", 8, pair=True)
        # Fin ears.
        for q, w in (((1.95, 1.75, 10.2), .4), ((2.35, 1.6, 9.35), .32)):
            k.plume("Head", (.95, 2.6, 8.75), q, w, ("aqua_light", "aqua", "aqua_dark"), "foam", (0, 1, .1), True, .18)
        # Bridle of gold with an aqua drop.
        k.ring("Head", (0, 4.62, 7.2), (0, 1, -.4), .87, .085, "gold", 14, 4, squash=.86)
        k.rope("Head", [(.86, 4.6, 7.2), (1.12, 3.7, 7.35), (1.3, 2.9, 7.6)], .075, "gold", 4, True, ends=1)
        k.jewel("Head", (0, 4.3, 8.3), (0, .7, 1), .3, "glow_aqua", "gold", False, 6, up=(0, 1, 0))
        # Forelock.
        wave("Head", (0, 3.05, 9.0), .95, -14, .62)
    # Mane: waves breaking down the neck.
    wave("Body", (0, 1.7, 8.0), 1.15, 26, .6)
    wave("Body", (0, 1.1, 6.85), 1.12, 44, .6)
    wave("Body", (0, .55, 5.75), 1.0, 58, .58)
    for i, p in enumerate(((.62, 1.45, 9.75), (-.55, .4, 9.0), (.6, -.7, 7.6), (.2, -1.2, 6.9))):
        k.blob("Body", p, (.17 - .02 * (i % 2),) * 3, "foam", 2, 6, 4)

    # Chest medallion strap with pearls instead of a badge.
    for i in range(7):
        a = radians(-66 + 22 * i)
        k.blob("Body", (sin(a) * 1.42, 1.75 + cos(a) * 1.42, 5.05 - cos(a) * .62), (.21,) * 3, "gold_light" if i % 2 else "light", 2, 6, 4)
