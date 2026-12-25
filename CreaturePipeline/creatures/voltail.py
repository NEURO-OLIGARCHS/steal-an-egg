"""Voltail, apex lemur of the Neon Circuit: midnight coat, storm mask, reactor collar and a giant tail ringed by live lightning."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    fur="5862b8", fur_light="8d98ea", fur_dark="333a86", night="171a4a", night_light="2a2f74", white="f7fbff", cream="dfe9ff", shade="b0bfee", ink="0c0e2b", nose="1b1d4d", mouth="2a1b55",
    iris="ffb81f", glint="fff3a0", spark="ffffff", gold="f7b62c", gold_light="ffe384", gold_deep="b8701a", cyan="35cdf0", claw="ffe9a8", ear="ff7fd0",
    glow_volt="7cf6ff", glow_sun="ffe14a", glow_pink="ff5fd2", glow_core="d6ffff")

PIVOTS = {"Leg_F_L": P(1.15, 1.75, 3.6), "Leg_F_R": P(-1.15, 1.75, 3.6), "Leg_B_L": P(1.3, -1.6, 3.6), "Leg_B_R": P(-1.3, -1.6, 3.6)}
GOLD = ("gold_light", "gold", "gold_deep")


def build(b):
    k = Kit(b)

    def bolt(bone, base, tip, w, slot, normal=(0, 1, 0), thick=.16):
        """Zigzag lightning plate from base to tip."""
        a, c, n = Vector(base), Vector(tip), Vector(normal).normalized()
        d = c - a
        s = d.normalized().cross(n)
        at = lambda t, q: a + d * t + s * q * w
        k.slate(bone, [at(0, -.45), at(.45, -.9), at(.4, -.15), at(1, .1), at(.55, .95), at(.6, .25), at(.05, .55)], thick, slot, inset=.04, normal=n)

    # Lithe body: haunches higher than the chest.
    def coat(s, a):
        if 215 < a < 325:
            return "white"
        return "fur_dark" if 65 < a < 115 else None
    k.sweep("Body", [((0, -2.5, 3.9), 1.2, 1.25), ((0, -1.6, 4.15), 1.55, 1.5), ((0, -.3, 3.95), 1.3, 1.25), ((0, 1.1, 4.0), 1.4, 1.4), ((0, 2.0, 4.5), 1.25, 1.35)], "fur", 13, 2.4, paint=coat, dome=(.6, .4))
    for x, f, z in ((0, 2.95, 4.0), (.55, 2.7, 4.2), (-.55, 2.7, 4.2), (.28, 2.85, 3.45), (-.28, 2.85, 3.45)):
        k.lock("Body", (x, f - .1, z + .4), (x * 1.1, f + .25, z - .7), .4, ("white", "cream", "shade"), (0, 1, .1))

    # Legs with long gloved fingers and voltage cuffs.
    for leg, x, f in (("Leg_F_L", 1.2, 1.8), ("Leg_B_L", 1.4, -1.75)):
        back = leg == "Leg_B_L"
        k.blob(leg, (x, f, 3.35), (.7 + .16 * back, .85 + .42 * back, 1.05 + .15 * back), "fur", 2.4, 10, 6, (15 * back, 0, 0), True)
        k.sweep(leg, [((x + .05, f + .25 * back, 2.7), .5, .54), ((x + .12, f - .45 * back, 1.75), .38, .42), ((x + .12, f, .7), .4, .42, "night")], "fur", 9, 2.2, pair=True, up=(0, 1, 0))
        k.blob(leg, (x + .12, f + .28, .36), (.56, .68, .36), "night", 2.5, 10, 5, pair=True)
        for t in (-1, 0, 1):
            k.sweep(leg, [((x + .12 + .32 * t, f + .6, .3), .19, .18), ((x + .12 + .46 * t, f + 1.18 - .12 * abs(t), .2), .16, .14)], "night_light", 6, 2.2, pair=True)
            b.spike(leg, P(x + .12 + .46 * t, f + 1.15 - .12 * abs(t), .24), P(x + .12 + .52 * t, f + 1.52 - .12 * abs(t), .06), width=.22, tip_width=.03, sides=5, slot="claw", mirror=True)
        k.ring(leg, (x + .12, f - .12 * back, 1.12), (0, 0, 1), .48, .13, "gold", 10, 4, True)
        k.ring(leg, (x + .12, f - .18 * back, 1.38), (0, 0, 1), .45, .07, "glow_volt", 10, 4, True)

    # Gold shoulder guards and a reactor collar.
    for i, r in enumerate((.92, .74)):
        k.cap("Body", (1.1 - .05 * i, 1.6, 4.05 + .22 * i), r, (.9, .1, .65), 60, ("gold", "gold_light")[i], True, 10, 2, .12)
    bolt("Body", (1.98, 1.62, 5.05), (2.12, 1.62, 4.15), .3, "glow_volt", (1, .05, .35), .1)
    bolt("Body", (-1.98, 1.62, 5.05), (-2.12, 1.62, 4.15), .3, "glow_volt", (-1, .05, .35), .1)
    k.ring("Body", (0, 2.1, 5.35), (0, .5, 1), 1.22, .24, "night", 16, 6)
    k.ring("Body", (0, 2.12, 5.62), (0, .5, 1), 1.18, .1, "glow_volt", 16, 4)
    k.disc("Body", (0, 3.2, 4.75), (0, 1, .1), .62, .62, .26, "gold", 6, 2, sink=.3, rim="gold_deep", soft=True)
    k.disc("Body", (0, 3.42, 4.77), (0, 1, .1), .4, .4, .16, "glow_core", 6, 2, sink=.05)

    # The tail: an arch over the whole animal, dark and pale bands parted by crackling rings.
    path = [Vector(q) for q in ((0, -2.7, 4.3), (0, -4.0, 4.5), (0, -5.3, 5.3), (0, -6.0, 6.8), (0, -6.0, 8.4), (0, -5.3, 9.8), (0, -4.0, 10.7), (0, -2.5, 10.9), (0, -1.3, 10.3))]
    girth = (.62, .95, 1.22, 1.42, 1.52, 1.5, 1.36, 1.08, .62)
    def spot(t):
        t = max(0, min(len(path) - 1.001, t))
        i = int(t)
        p0, p1, p2, p3 = (path[max(0, min(len(path) - 1, j))] for j in (i - 1, i, i + 1, i + 2))
        u = t - i
        return ((p1 * 2) + (p2 - p0) * u + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * u * u + (p1 * 3 - p0 - p2 * 3 + p3) * u ** 3) * .5, girth[i] + (girth[i + 1] - girth[i]) * u
    steps = 24
    bands = []
    for i in range(steps + 1):
        p, r = spot(8 * i / steps)
        bands.append((p, r, r, ("night", "night", "white")[((i - 1) % 6) // 2] if ((i - 1) % 6) // 2 < 2 else "white"))
    k.sweep("Body", [(p, r, r2, "night" if ((i + 5) // 3) % 2 else "white") for i, (p, r, r2, _) in enumerate(bands)], "night", 12, 2.2, dome=(0, .5),
            paint=lambda s, a: ("night_light" if 50 < a < 130 else None) if ((s + 6) // 3) % 2 and 0 <= s < steps else ("cream" if 215 < a < 325 else None))
    for j in range(1, 8):
        t = 8 * (j * 3 + .0) / steps
        p, r = spot(t)
        ax = (spot(t + .2)[0] - spot(t - .2)[0]).normalized()
        s = Vector((1, 0, 0))
        u = s.cross(ax).normalized()
        zig = []
        for i in range(13):
            a = 2 * pi * i / 12
            zig.append(p + (s * cos(a) + u * sin(a)) * (r + .1) + ax * (.24 if i % 2 else -.24))
        k.tube("Body", zig, [.095] * len(zig), ["glow_volt" if j % 2 else "glow_sun"], 3)
    # Discharges leap off the outer curve.
    for t, side, l, slot in ((2.6, .75, 1.7, "glow_sun"), (3.7, -.7, 1.9, "glow_volt"), (4.8, .7, 1.9, "glow_volt"), (5.8, -.6, 1.7, "glow_sun"), (6.6, .55, 1.5, "glow_sun")):
        p, r = spot(t)
        ax = (spot(t + .2)[0] - spot(t - .2)[0]).normalized()
        out = Vector((1, 0, 0)).cross(ax).normalized()
        if out.dot(p - Vector((0, -3, 7))) < 0:
            out = -out
        d = (out + Vector((side, 0, 0))).normalized()
        bolt("Body", p + d * (r - .1), p + d * (r + l), .36, slot, d.cross(ax), .16)

    # Mask of night around huge amber eyes.
    def mask(d):
        if d.z > .52 or d.y < -.25:
            return None
        return "white"
    with k.pose((0, 2.2, 5.9), 1.14, (0, 0, 0)):
        head = k.blob("Head", (0, 2.6, 6.9), (1.75, 1.5, 1.4), "fur", 2.4, 16, 9, paint=mask)
        for s in (1, -1):
            p, n = head.at((.52 * s, 1, .14))
            k.disc("Head", p, (n.x, n.y, .1), .82, .84, .12, "night", 10, 2.1, sink=.4, turn=-14 * s)
        p, n = head.at((.52, 1, .14), .1)
        k.eye("Head", p, (n.x * .9, n.y, .08), .56, .6, "iris", "glint", lid=(.5, .3), skin="night_light", pupil=(.42, .5), rim="glow_sun", turn=0)
        k.sweep("Head", [((0, 3.7, 6.6), .72, .58), ((0, 4.4, 6.42), .48, .38), ((0, 4.75, 6.38), .36, .28)], "white", 10, 2.3, dome=(0, .12), paint=lambda s, a: "cream" if 210 < a < 330 else None)
        k.blob("Head", (0, 4.88, 6.55), (.3, .2, .21), "nose", 2.5, 8, 5)
        k.box("Head", (-.08, 5.05, 6.64), (.13, .05, .06), "spark", 0, jitter=0)
        k.rope("Head", [(-.36, 4.62, 6.12), (0, 4.86, 6.12), (.42, 4.6, 6.16), (.78, 4.15, 6.42)], .055, "mouth", 4)
        k.rope("Head", [(0, 4.35, 6.95), (0, 3.95, 7.4), (0, 3.55, 8.0)], .12, "night", 5)
        # Round tufted ears charged at the tips.
        k.blob("Head", (1.5, 2.1, 8.0), (.72, .36, .72), "white", 2.2, 12, 7, (0, 32, -8), True)
        k.blob("Head", (1.55, 2.34, 8.0), (.46, .2, .46), "ear", 2.2, 9, 5, (0, 32, -8), True)
        for x1, f1, z1 in ((2.5, 1.7, 9.0), (2.05, 1.7, 9.35), (2.65, 1.7, 8.35)):
            k.lock("Head", (1.7, 2.05, 8.3), (x1, f1, z1), .24, ("white", "cream", "shade"), (0, 1, 0), True, .16)
        for i, (z, l) in enumerate(((6.75, .8), (6.3, .95), (5.85, .75))):
            k.lock("Head", (1.45 - .12 * i, 2.9, z), (1.6 + l * .75 - .14 * i, 2.1, z - .4), .42, ("white", "cream", "shade"), (.5, 1, .2), True)
        # Diadem of three bolts.
        band = head.path([(sin(radians(a)), cos(radians(a)), .85) for a in range(-75, 76, 25)], .06)
        k.sweep("Head", [(q, .13, .13) for q in band], "gold", 6, 3)
        k.jewel("Head", head.at((0, 1, .86), .1)[0], (0, 1, .6), .26, "glow_volt", "gold_light", False, 6)
        bolt("Head", (0, 3.35, 8.35), (.1, 2.95, 10.0), .34, "glow_sun", (0, 1, .25), .18)
        bolt("Head", (.72, 3.1, 8.2), (1.1, 2.75, 9.3), .24, "gold_light", (0, 1, .25), .15)
        bolt("Head", (-.72, 3.1, 8.2), (-1.0, 2.75, 9.3), .24, "gold_light", (0, 1, .25), .15)
