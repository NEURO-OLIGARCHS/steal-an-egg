"""Riftray, a manta that glides through the rift. Void Eclipse.

It climbs with its belly to the viewer: a window into a cyan star field, framed by black fins, with a split tail trailing light.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve
from generators.blocks import rot_matrix

PALETTE = {
    "back": "1b1a3f", "back_light": "2f2f6b", "back_dark": "100e28", "rim": "4a58b8", "belly": "24185a", "belly_mid": "3b2387", "belly_light": "6b45cc", "nebula": "2f63c9", "nebula_light": "3fa3dc",
    "ink": "0a0a1e", "white": "ffffff", "iris": "1fb6e8", "iris_low": "a6fbff", "mouth": "120a30", "tongue": "ff7fd0", "horn": "2b2a5e", "horn_tip": "7ff0ff", "blush": "7a5be0",
    "glow_cyan": "4df3ff", "glow_star": "e4ffff", "glow_blue": "4b9dff",
}
PITCH = 64
ORIGIN = (0, 0, 6.6)


def place(x, f, z):
    v = rot_matrix(PITCH).to_3x3() @ P(x, f, z)
    return P(*ORIGIN) + v


PIVOTS = {"Wing_L": place(1.5, 0, 0), "Wing_R": place(-1.5, 0, 0)}


def build(b):
    k = Kit(b)
    with k.at(ORIGIN, (PITCH, 0, 0)):
        paint(k)


def paint(k):
    # Fin surface: t runs along the span, v from the leading to the trailing edge.
    T = [0, .14, .3, .46, .62, .77, .9, 1]
    V = [0, .1, .3, .52, .74, .92, 1]

    def fin(t, v, lift=0):
        x = 1.05 + 5.0 * t
        lead = 2.45 + .35 * sin(pi * min(1, t * 1.6)) - 3.5 * t ** 1.9
        trail = -2.35 + 1.15 * sin(pi * t * .85) - .15 * t
        z = .18 + .55 * sin(pi * t * .8) + 1.25 * t ** 3 + lift
        return (x, lead + (trail - lead) * v, z - .25 * (v - .4) ** 2)

    def fin_slot(i, j, front):
        if i < 0:
            return "rim"
        if front:
            return ("nebula_light", "nebula", "belly_light", "belly_mid", "belly", "belly")[min(5, j + (i > 3) + (i > 5))]
        return "back_light" if j in (0, 5) else "back_dark" if (i + j) % 4 == 0 else "back"
    thick = lambda i, j: (.62 * (1 - T[i]) + .1) * (.4 if j in (0, 6) else 1 if 1 < j < 5 else .75)
    k.sheet("Wing_L", [[fin(t, v) for v in V] for t in T], thick, fin_slot, True)
    k.tube("Wing_L", [fin(t, 0, .02) for t in T[1:]], [.14, .15, .14, .12, .1, .07, .02], ["glow_cyan"], 5, True)
    # Fin fingers with little hooks on the trailing edge.
    for t in (.3, .46, .62, .77, .9):
        p = Vector(fin(t, 1))
        k.leaf("Wing_L", p + Vector((0, .25, 0)), p + Vector((.28, -.75 + .3 * t, .1)), .24, (0, 0, 1), ("back_light", "back", "belly_mid"), .16, True)
    # Star field: belly side stars, and constellation lines between them.
    under = lambda t, v: Vector(fin(t, v)) - Vector((0, 0, thick(min(7, int(t * 7.5)), 3) * .5 + .03))
    stars = ((.12, .3, .34), (.2, .66, .25), (.35, .34, .42), (.42, .74, .22), (.54, .5, .3), (.64, .26, .22), (.74, .6, .24))
    for i, (t, v, r) in enumerate(stars):
        k.star("Wing_L", under(t, v), (0, 0, -1), r, "glow_star" if i % 2 == 0 else "glow_cyan", .07, 4, .34, pair=True, up=(0, 1, 0), turn=i * .5)
    for a, c in ((0, 2), (2, 4), (4, 6), (1, 2)):
        k.tube("Wing_L", [under(*stars[a][:2]), under(*stars[c][:2])], [.045, .045], ["glow_blue"], 3, True)
    # Back of the fins: raised ribs and a scatter of shell studs.
    above = lambda t, v: Vector(fin(t, v)) + Vector((0, 0, thick(min(7, int(t * 7.5)), 3) * .5))
    for v0, v1, t1 in ((.22, .16, .9), (.5, .42, .8), (.78, .72, .66)):
        k.tube("Wing_L", [above(.04 + t1 * q, v0 + (v1 - v0) * q) for q in (0, .3, .6, 1)], [.16, .14, .1, .03], ["rim", "back_light"], 5, True)
    for t, v, r in ((.16, .36, .24), (.32, .34, .2), (.48, .3, .16), (.24, .64, .2), (.42, .6, .15)):
        k.gem("Wing_L", above(t, v), r, "glow_blue", True)

    # Body: a smooth lozenge, dark above and starry below.
    k.chunk("Body", (0, .1, 0), (1.75, 2.75, .92), "back", .92, ev=.95, n=16, k=8,
            paint=lambda x, f, z: ("belly_mid" if f > .55 else "nebula" if abs(x) < .3 and f > -.5 else "belly") if z < -.12 else "back_light" if z > .8 else None)
    # The rift: a jagged tear of light down the spine between raised plates.
    k.slab("Body", [(0, 2.1, .86), (.24, 1.5, .98), (.08, .95, 1.02), (.34, .3, 1.04), (.1, -.35, 1.0), (.26, -1.1, .9), (0, -2.1, .66), (-.16, -1.2, .9), (-.32, -.5, 1.0), (-.08, .2, 1.04), (-.3, .9, 1.02), (-.1, 1.5, .98)], .16, "glow_cyan", "glow_blue", normal=(0, 0, 1))
    for i, f in enumerate((1.5, .75, -.05, -.85, -1.6)):
        w = (.62, .82, .86, .74, .5)[i]
        for side in (1, -1):
            k.plate("Body", (side * (.52 + .14 * (i in (1, 2))), f, .9 - .05 * abs(i - 1.5)), (side * w * .42, 0, -.1), (side * .1, -.55, 0), (side * .06, 0, .26), ("rim", "back_light", "back_dark"), "rim", False)
    for f, h in ((-1.9, .75), (-1.25, 1.0), (-.55, .85)):
        k.crystal("Body", (0, f, .7), (0, f - .75, .9 + h), .4, ["back_dark", "rim", "glow_cyan"], 5)

    # Belly: gill slits, a small galaxy and stars.
    for side in (1, -1):
        for i in range(4):
            f = .85 - .42 * i
            k.tube("Body", [(side * (.52 + .06 * i), f, -.86), (side * (.92 + .03 * i), f - .1, -.72), (side * (1.22 - .03 * i), f - .02, -.52)], [.03, .075, .03], ["glow_cyan"], 4)
    for i in range(3):
        a0 = tau * i / 3
        k.tube("Body", [(q * .62 * cos(a0 + q * 2.6), -1.15 + q * .74 * sin(a0 + q * 2.6), -.88 + .2 * q) for q in (.18, .45, .72, 1)], [.1, .08, .06, .02], ["glow_blue", "glow_cyan"], 4)
    k.ball("Body", (0, -1.15, -.84), (.2, .2, .14), "glow_star", False, 8, 5)
    for x, f, r in ((.28, .3, .24), (-.22, -.25, .18), (.78, -1.1, .2), (-.8, -.9, .24), (-.15, .85, .17)):
        k.star("Body", (x, f, -.9 + .12 * abs(x)), (0, 0, -1), r, "glow_star", .06, 4, .34, up=(0, 1, 0))

    # Face on the belly side of the head, between the curled head fins.
    k.chunk("Body", (0, 2.25, -.08), (1.95, 1.3, 1.08), "back_light", .85, n=16, k=8, paint=lambda x, f, z: "belly_light" if z < -.3 else None)
    k.eyes("Body", (1.02, 2.72, -.96), (.3, .5, -1), 1.22, 1.32, iris="iris", glow="iris_low", e=.92, n=13, depth=.13, lid="back", lid_drop=.16, lid_tilt=.1, up=(0, 1, 0))
    grin = [(-.86, 1.98, -1.2), (-.45, 1.74, -1.24), (.45, 1.74, -1.24), (.94, 2.06, -1.2), (.62, 1.46, -1.18), (.22, 1.22, -1.12), (-.22, 1.22, -1.12), (-.58, 1.42, -1.18)]
    k.slab("Body", grin, .2, "mouth", normal=(0, .1, -1))
    k.pad("Body", (.06, 1.42, -1.2), (0, -.1, -1), .62, .26, .1, "tongue", 9, 1, up=(0, 1, 0))
    for x in (.5, -.45):
        k.tube("Body", [(x, 1.82, -1.3), (x * .96, 1.5, -1.36)], [.13, .015], ["white"], 4)
    for side in (1, -1):
        k.pad("Body", (side * 1.42, 1.94, -.92), (side * .5, .1, -1), .56, .36, .09, "blush", 9, 1)
        horn = curve([(side * 1.25, 2.9, .05, .58), (side * 1.78, 3.75, .1, .5), (side * 1.75, 4.6, -.15, .38), (side * 1.2, 5.0, -.6, .12)], 2)
        k.tube("Body", [p[:3] for p in horn], [p[3] for p in horn], ["back_light", "horn", "horn", "rim", "horn_tip", "horn_tip"], 8, flat=.6)
        k.tube("Body", [(side * 1.36, 3.2, -.42), (side * 1.62, 3.85, -.36), (side * 1.55, 4.4, -.5)], [.03, .08, .03], ["glow_cyan"], 4)

    # Split tail: two long whips ending in lit blades.
    k.tube("Body", [(0, -2.2, 0), (0, -3.0, -.02)], [.62, .5], ["back"], 8)
    for side, bend in ((1, .0), (-1, .45)):
        tail = curve([(side * .16, -2.8, 0, .36), (side * .5, -3.7, .05, .28), (side * .95, -4.6 - bend, .3, .2), (side * .85, -5.4 - bend, .75, .13)], 3)
        k.tube("Body", [p[:3] for p in tail], [p[3] for p in tail], ["back", "back_light", "rim"], 6)
        x, f, z = tail[-1][:3]
        k.slab("Body", [(x, f + .15, z), (x + side * .42, f - .25, z + .1), (x + side * .3, f - .7, z + .3), (x + side * .62, f - 1.35, z + .62), (x + side * .02, f - .95, z + .42), (x - side * .3, f - .4, z + .18)], .14, "glow_cyan", "rim", normal=(0, .3, 1), bulge=.08)
