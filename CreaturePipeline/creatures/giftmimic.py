"""Giftmimic, a wrapped present that bites back. Christmas Rush.

The lid is the upper jaw, the ribbon rolls out as a tongue and the bow doubles as a pair of ears.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve

PALETTE = {
    "wrap": "12a5a0", "wrap_light": "35cdbd", "wrap_dark": "0a7480", "wrap_deep": "07525f", "star": "ffe08a", "gold": "ffbf3a", "gold_light": "ffe49a", "gold_dark": "c97f26",
    "ribbon": "ee3352", "ribbon_light": "ff6d7d", "ribbon_dark": "a81c41", "mouth": "3a0f2c", "gum": "8f2350", "throat": "1f0819", "tooth": "fff6e2", "tooth_shade": "ecd6b4",
    "tongue": "ff6d95", "tongue_light": "ff9db6", "tongue_dark": "d8437a", "ink": "1c1426", "white": "ffffff", "iris": "ffb41f", "iris_low": "ffe066", "claw": "ffe9c4", "paper": "ffffff",
}
PIVOTS = {"Leg_F_L": P(1.15, .1, 1.5), "Leg_F_R": P(-1.15, .1, 1.5)}


def build(b):
    k = Kit(b)

    # Stubby legs that grew out of the wrapping, with three claws each.
    k.chunk("Leg_F_L", (1.2, .1, 1.05), (.72, .78, .8), "wrap_dark", .72, n=12, k=6, pair=True)
    k.chunk("Leg_F_L", (1.26, .42, .42), (.86, 1.14, .44), "wrap", .7, n=12, k=5, pair=True)
    k.loft("Leg_F_L", (1.2, .12, .98), [(0, .82, .88, "ribbon"), (.26, .8, .86, "ribbon")], n=12, pair=True)
    for o in (-.46, 0, .46):
        k.tube("Leg_F_L", [(1.26 + o, 1.28, .32), (1.26 + o * 1.12, 1.68, .3), (1.26 + o * 1.18, 1.92, .1)], [.2, .16, .03], ["claw"], 6, True)

    # Box body.
    k.box("Body", (0, 0, 2.95), (4.5, 3.9, 2.9), "wrap", .22, jitter=0)
    k.box("Body", (0, 0, 1.62), (4.62, 4.02, .3), "wrap_dark", .1, jitter=0)
    k.box("Body", (0, .1, 4.32), (4.1, 3.5, .3), "mouth", .08, jitter=0)
    # Paper pattern: raised stars and dots on every side.
    for x, z, r in ((1.62, 3.72, .3), (1.05, 2.4, .24), (-1.65, 2.35, .3), (-1.02, 3.6, .24)):
        for f, side in ((1.95, 1), (-1.95, -1)):
            k.star("Body", (x * side, f, z), (0, side, 0), r, "star", .1, 5, .5)
    for f, z, r in ((1.2, 3.6, .28), (-1.15, 2.4, .28), (1.05, 2.2, .2), (-1.1, 3.75, .2)):
        for side in (1, -1):
            k.star("Body", (side * 2.25, f * side, z), (side, 0, 0), r, "star", .1, 5, .5)
    for x, z in ((1.75, 2.9), (.9, 3.15), (-1.0, 2.85), (-1.8, 3.2), (-1.35, 1.98), (1.6, 2.02)):
        for f, side in ((1.94, 1), (-1.94, -1)):
            k.pad("Body", (x * side, f, z), (0, side, 0), .17, .17, .07, "wrap_light", 6, 1)
    # Ribbon around the box.
    for f in (1.98, -1.98):
        k.box("Body", (0, f, 2.95), (.86, .16, 2.95), "ribbon", 0, jitter=0)
        for x in (.36, -.36):
            k.box("Body", (x, f * 1.005, 2.95), (.1, .2, 2.95), "gold", 0, jitter=0)
    for x in (2.28, -2.28):
        k.box("Body", (x, 0, 2.95), (.16, .86, 2.95), "ribbon", 0, jitter=0)
        for f in (.36, -.36):
            k.box("Body", (x * 1.005, f, 2.95), (.2, .1, 2.95), "gold", 0, jitter=0)

    # Lower lip and fangs.
    for a, c in (((-2.2, 1.9, 4.38), (2.2, 1.9, 4.38)), ((2.2, 1.9, 4.38), (2.2, -1.6, 4.38)), ((-2.2, 1.9, 4.38), (-2.2, -1.6, 4.38))):
        k.tube("Body", [a, c], [.2, .2], ["gum"], 6)
    lower = ((-1.95, .62, .42), (-1.42, .95, .46), (-.92, .5, .36), (.98, .55, .38), (1.45, 1.05, .48), (1.95, .6, .4))
    for x, h, w in lower:
        k.tube("Body", [(x, 1.86, 4.4), (x, 1.96, 4.42 + h * .6), (x * .985, 1.86, 4.42 + h)], [w * .56, w * .42, .02], ["tooth_shade", "tooth"], 5)
    for side in (1, -1):
        for f, h in ((1.1, .62), (.4, .5), (-.3, .36)):
            k.tube("Body", [(side * 2.14, f, 4.4), (side * 2.16, f, 4.42 + h)], [.24, .02], ["tooth"], 5)

    # Ribbon tongue: rolls over the lip, down the front and flicks up at the forked end.
    path = [(0, -.9, 4.62), (0, .4, 4.72), (0, 1.5, 4.86), (0, 2.25, 4.72), (.04, 2.5, 4.1), (.12, 2.42, 3.3), (.2, 2.6, 2.6), (.22, 3.15, 2.2), (.12, 3.75, 2.3), (0, 4.15, 2.75)]
    path = curve(path, 2)
    grid = []
    for i, (x, f, z) in enumerate(path):
        w = .82 - .012 * i
        ends = i == len(path) - 1
        grid.append([(x + w * q, f + (.28 if ends and q in (-1, 1) else -.12 if ends else 0), z + .1 * abs(q) + (.3 if ends and q in (-1, 1) else -.1 if ends else 0)) for q in (-1, -.5, 0, .5, 1)])
    k.sheet("Body", grid, .2, lambda i, j, front: "tongue_dark" if i < 0 else "tongue_light" if (i // 2) % 2 else "tongue")

    # Throat and the lid, hinged at the back.
    k.box("Body", (0, -1.45, 5.0), (3.9, .5, 1.6), "throat", .06, jitter=0)
    with k.at((0, -1.85, 4.55), (27, 0, 0)):
        k.box("Body", (0, 1.95, .98), (4.95, 4.35, 1.36), "wrap_light", .24, jitter=0)
        k.box("Body", (0, 1.95, .36), (5.02, 4.42, .24), "gold", .06, jitter=0)
        k.box("Body", (0, 1.95, .2), (4.4, 3.8, .24), "mouth", .05, jitter=0)
        for a, c in (((-2.3, 3.95, .22), (2.3, 3.95, .22)), ((2.3, 3.95, .22), (2.3, .4, .22)), ((-2.3, 3.95, .22), (-2.3, .4, .22))):
            k.tube("Body", [a, c], [.18, .18], ["gum"], 6)
        for x, h, w in ((-2.1, .8, .5), (-1.5, .52, .4), (-1.0, .98, .5), (-.42, .5, .38), (.1, .62, .4), (.62, .48, .38), (1.12, .92, .5), (1.62, .5, .4), (2.1, .78, .5)):
            k.tube("Body", [(x, 3.98, .24), (x, 4.08, .22 - h * .55), (x * .99, 3.98, .2 - h)], [w * .56, w * .42, .02], ["tooth_shade", "tooth"], 5)
        for side in (1, -1):
            for f, h in ((3.2, .6), (2.5, .46), (1.8, .36)):
                k.tube("Body", [(side * 2.28, f, .22), (side * 2.28, f, .2 - h)], [.24, .02], ["tooth"], 5)
        # Ribbon cross on the lid.
        k.box("Body", (0, 1.95, 1.0), (.86, 4.5, 1.48), "ribbon", .06, jitter=0)
        k.box("Body", (0, 1.95, 1.0), (5.1, .86, 1.46), "ribbon", .06, jitter=0)
        for x in (.36, -.36):
            k.box("Body", (x, 1.95, 1.01), (.1, 4.54, 1.52), "gold", 0, jitter=0)
            k.box("Body", (0, 1.95 + x, 1.005), (5.14, .1, 1.5), "gold", 0, jitter=0)
        for x, f, r in ((1.75, 3.35, .3), (-1.8, 3.2, .26), (1.7, .7, .3), (-1.7, .65, .3), (1.05, 2.9, .18), (-1.0, 1.1, .2)):
            k.star("Body", (x, f, 1.66), (0, 0, 1), r, "star", .1, 5, .5, up=(0, 1, 0))
        # Eyes bulge out of the lid front.
        k.eyes("Body", (1.18, 4.02, 1.22), (.06, 1, .02), 1.36, 1.42, rim="ink", iris="iris", glow="iris_low", depth=.14, e=.84, pw=.3, ph=.62, lid="wrap_dark", lid_drop=.26, lid_tilt=.24, look=(0, -.04))
        # Bow ears with a jewelled knot.
        k.bow("Body", (0, 1.95, 1.95), (0, 1, .12), 1.72, "ribbon", "ribbon_dark", "gold", tails=False, rise=48, loop=1.12, edge="ribbon_light")
        k.jewel("Body", (0, 2.4, 2.12), (0, 1, .2), .26, "star", "gold_dark", n=8)

    # Back: brass hinges and a curl of ribbon for a tail.
    for x in (1.3, -1.3):
        k.box("Body", (x, -2.02, 4.2), (.62, .2, .7), "gold", 0, jitter=0)
        k.box("Body", (x, -2.12, 4.85), (.62, .22, .5), "gold_dark", 0, (-24, 0, 0), jitter=0)
        k.ball("Body", (x, -2.14, 4.52), (.36, .17, .17), "gold_light", False, 8, 5)
    coil = [(.34 * cos(i * 1.05) * (1 - .03 * i), -2.1 - .16 * i, 2.6 + .1 * i + .34 * sin(i * 1.05)) for i in range(16)]
    k.sheet("Body", [[(x, f - .13, z), (x, f + .13, z)] for x, f, z in coil], .1, lambda i, j, front: "ribbon_light" if i % 2 else "ribbon")
