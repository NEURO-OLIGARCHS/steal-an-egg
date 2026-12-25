"""Glitchameleon, a Neon Circuit chameleon caught between two frames: body slabs slip sideways, turret eyes disagree, the tail coil is live."""
from math import exp, log, sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    skin="4a43c9", skin_light="6f6bf0", skin_dark="2c2a86", night="1a1a4e", belly="8fa6ff", ink="0e0f2c", mouth="16163f", white="ffffff", spark="ffffff",
    lime="b7f53a", lime_dark="6fb81e", cyan="2ad4f5", magenta="f23fc0", iris="b7f53a", glint="f4ffb0",
    glow_cyan="3deaff", glow_magenta="ff4fd0", glow_lime="c4ff45")

PIVOTS = {"Leg_F_L": P(1.0, 1.7, 3.7), "Leg_F_R": P(-1.0, 1.7, 3.7), "Leg_B_L": P(1.0, -1.9, 3.7), "Leg_B_R": P(-1.0, -1.9, 3.7)}


def build(b):
    k = Kit(b)

    # Arched body cut into slabs; slipped slabs drag a cyan and a magenta ghost behind them.
    slabs = [(-3.0, 3.75, 1.0, 1.1, 0), (-2.3, 4.05, 1.32, 1.55, 0), (-1.6, 4.35, 1.5, 1.85, .62), (-.9, 4.5, 1.55, 2.0, -.12), (-.2, 4.5, 1.55, 2.0, -.7), (.5, 4.4, 1.5, 1.9, 0), (1.2, 4.3, 1.42, 1.72, .5), (1.9, 4.3, 1.25, 1.5, 0)]
    for i, (f, z, w, h, slip) in enumerate(slabs):
        c = Vector((slip, f, z))
        tone = ("skin", "skin_light", "skin_dark")[i % 3]
        k.sweep("Body", [(c - Vector((0, .33, 0)), w * .93, h * .95), (c - Vector((0, .24, 0)), w, h), (c + Vector((0, .24, 0)), w, h), (c + Vector((0, .33, 0)), w * .93, h * .95)], tone, 12, 2.5,
                paint=lambda s, a: "belly" if 215 < a < 325 else ("night" if 75 < a < 105 else None))
        if abs(slip) > .3:
            s = 1 if slip > 0 else -1
            for dx, slot, t in ((.3 * s, "glow_cyan", .1), (-.55 * s, "glow_magenta", -.1)):
                g = c + Vector((dx, t, 0))
                k.sweep("Body", [(g - Vector((0, .07, 0)), w, h * .97), (g + Vector((0, .07, 0)), w, h * .97)], slot, 12, 2.5)
        # Pixel crest.
        k.box("Body", (slip, f, z + h + .18), (.36, .44, .5 + .22 * (i % 2)), "lime" if i % 2 else "cyan", .06)
    for x, f, z, s, slot in ((1.95, -.75, 5.15, .3, "glow_cyan"), (2.28, -1.35, 4.45, .22, "glow_magenta"), (-1.95, .55, 5.0, .3, "glow_magenta"), (-2.35, .1, 5.55, .2, "glow_cyan"), (1.62, .5, 4.9, .3, "lime"), (1.62, .5, 4.4, .2, "cyan"),
                              (1.55, -2.3, 4.5, .26, "lime"), (-1.5, -1.5, 4.9, .3, "lime"), (-1.55, -2.1, 4.3, .2, "cyan")):
        k.box("Body", (x, f, z), (s,) * 3, slot, .04, jitter=0)

    # Bowed legs with two-toed mittens.
    for leg, f, out in (("Leg_F_L", 1.75, .35), ("Leg_B_L", -2.0, -.35)):
        k.sweep(leg, [((1.0, f, 3.6), .62, .66), ((1.95, f + out * .3, 2.95), .52, .54), ((2.12, f + out, 1.75), .42, .44, "skin_light"), ((1.85, f + out * .8, .75), .4, .42, "skin_dark")], "skin", 9, 2.3, pair=True, up=(0, 1, 0), dome=(.3, .1))
        k.ring(leg, (2.0, f + out * .9, 1.3), (-.22, 0, 1), .43, .1, "glow_cyan" if out > 0 else "glow_magenta", 9, 4, True)
        for dx, df, slot in ((.42, .42, "lime"), (-.32, .5, "lime_dark"), (.12, -.55, "lime_dark")):
            k.blob(leg, (1.9 + dx, f + out * .8 + df, .32), (.36, .62, .32), slot, 2.5, 8, 4, (0, 0, dx * 40), True)

    # Tail: a live spring that winds up above the rump.
    grow = log(2.6) / (2 * pi)
    c0 = Vector((0, -4.35, 5.95))
    pts = [((0, -3.1, 3.9), .82, .82), ((0, -3.95, 3.75), .72, .72)]
    for i in range(21):
        a = radians(-85) - radians(33) * i
        r = 1.95 * exp(-grow * radians(33) * i)
        pts.append((c0 + Vector((.02 * i, cos(a) * r, sin(a) * r)), .64 * (r / 1.95) ** .62, .64 * (r / 1.95) ** .62))
    bands = ("skin", "skin", "glow_lime", "skin_dark", "skin", "glow_cyan", "skin_dark", "skin", "glow_magenta")
    k.sweep("Body", [(*q, bands[i % 9]) for i, q in enumerate(pts)], "skin", 9, 2.2, dome=(0, .1))

    # Casque head.
    def face(d):
        if d.z < -.3:
            return "belly"
        return "skin_dark" if d.z > .45 else None
    with k.pose((0, 2.3, 5.0), 1.12, (-3, 0, 0)):
        k.sweep("Head", [((0, 1.9, 4.7), 1.15, 1.3), ((0, 2.6, 4.95), 1.2, 1.25)], "skin_dark", 12, 2.4)
        head = k.blob("Head", (0, 3.3, 5.35), (1.5, 1.75, 1.32), "skin", 2.5, 16, 9, paint=face)
        k.sweep("Head", [((0, 4.4, 5.1), 1.1, .8), ((0, 5.15, 4.95), .78, .52)], "skin_light", 12, 2.5, dome=(0, .3), paint=lambda s, a: "belly" if 185 < a < 355 else None)
        k.rope("Head", [(0, 5.52, 4.98), (.6, 5.25, 4.86), (1.12, 4.4, 4.75), (1.45, 3.45, 4.95), (1.5, 3.05, 5.25)], .075, "mouth", 4, True)
        k.disc("Head", (.3, 5.32, 5.35), (.3, 1, .8), .09, .08, .03, "ink", 6, pair=True)
        # Helmet fin with split-colour edges.
        fin = [(0, 4.55, 5.9), (0, 3.85, 6.75), (0, 2.9, 7.75), (0, 1.75, 8.75), (0, 1.1, 8.55), (0, 1.0, 7.4), (0, 1.35, 6.2), (0, 2.4, 5.9)]
        k.slate("Head", fin, .7, "skin", "skin_light", "skin", .22, (1, 0, 0), both=True)
        for dx, slot in ((.5, "glow_cyan"), (-.5, "glow_magenta")):
            k.slate("Head", [(dx, f * .74 + .62, 6.45 + (z - 6.45) * .7) for _, f, z in fin[1:7]], .14, slot, inset=.05, normal=(dx, 0, 0))
        for s in (1, -1):
            k.sweep("Head", [((.3 * s, 4.85, 5.62), .16, .14), ((1.0 * s, 4.1, 6.25), .2, .18), ((1.05 * s, 2.7, 6.5), .16, .16), ((.6 * s, 1.5, 6.9), .06, .06)], "lime", 6, 2.4)
        # Turret eyes: one checks the player, the other one the sky.
        for s, look in ((1, Vector((.45, 1, .12))), (-1, Vector((-.62, .62, .72)))):
            c = Vector((1.36 * s, 3.65, 5.75))
            d = look.normalized()
            k.blob("Head", c, (.98, .98, .98), "skin_dark", 2, 12, 8)
            k.disc("Head", c + d * .62, d, .82, .82, .22, "skin_light", 12, 2, sink=.2, bevel=.85)
            k.disc("Head", c + d * .8, d, .66, .66, .2, "white", 12, 2, sink=.1, bevel=.92)
            k.disc("Head", c + d * .97, d, .47, .47, .1, "iris", 12, 2, sink=0, bevel=.92)
            k.disc("Head", c + d * 1.05, d, .27, .27, .1, "ink", 8, 2, sink=0)
            k.disc("Head", c + d * 1.08 + Vector((-.14, 0, .17)), d, .12, .12, .12, "spark", 6, 2, sink=0)
        # Curled party-horn tongue.
        k.sweep("Head", [((-.1, 5.1, 4.72), .2, .14), ((-.2, 5.9, 4.5), .19, .14), ((-.3, 6.55, 4.6), .18, .14), ((-.32, 6.75, 5.1), .17, .14), ((-.32, 6.4, 5.4), .16, .14), ((-.32, 6.1, 5.12), .15, .13)], "magenta", 8, 2.6, dome=(0, .1))
        k.blob("Head", (-.32, 6.2, 4.98), (.26, .22, .22), "glow_magenta", 2, 8, 5)
