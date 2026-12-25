"""Marble Nautilus, a drifting cephalopod of the Marble Sanctum with a carved spiral shell, gold keel and lilac tentacles."""
from math import exp, log, sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    marble="fbf1e4", light="ffffff", shade="cfc4e2", flame="8f6fdc", flame_dark="6a4dbd", rose="d98ad0", gold="f3b130", gold_light="ffe08a", gold_deep="c0731b",
    skin="b79bf2", skin_light="dcc9ff", skin_dark="7f61c9", sucker="ffd9ec", tip="38cfc4", tip_light="98f5e2", ink="1f1738", iris="16b3ae", glint="9bfbe4", spark="ffffff", blush="ff9fc0", mouth="553070",
    glow_aqua="80f9e6")
PIVOTS = {}
GOLD = ("gold_light", "gold", "gold_deep")

C = Vector((0, -1.15, 5.45))
GROW = log(3) / (2 * pi)
END = radians(305)


def spiral(a, reach=1.0):
    """Point on the shell plane at winding angle a (0 = forward, 90 = up); reach 1 is the tube centre, 1.5 the outer rim."""
    r = 2.75 * exp(GROW * (a - END))
    return C + Vector((0, cos(a), sin(a))) * r * reach, r


def build(b):
    k = Kit(b)

    # Evolute shell: every whorl just touches the previous one so the spiral stays readable from the side.
    turns, steps = 2.35, 38
    rings, marks = [], []
    for i in range(steps + 1):
        a = END - 2 * pi * turns * (1 - i / steps)
        p, r = spiral(a)
        rings.append((p, .62 * r ** .82 + .06, r * .52))
        marks.append(a)
    def shell(s, a):
        s = max(0, min(steps - 1, s))
        if s > steps - 3:
            return "light"
        # Flame stripes start on the keel and thin out towards the flanks.
        if s % 3 == 0 and (abs(sin(radians(a))) > .3 or a > 180):
            return "flame" if s % 2 else "flame_dark"
        return "marble" if s % 2 else None
    k.sweep("Body", rings, "marble", 12, 2.5, up=(0, 0, 1), paint=shell)

    # Gold line in the suture, gold keel studs on the outer rim, rosette in the eye of the spiral.
    for side in (1, -1):
        pts = []
        for i in range(26):
            a = END - radians(28) - 2 * pi * 1.62 * (1 - i / 25)
            p, r = spiral(a, .5)
            pts.append(p + Vector((side * (.5 * r ** .82 + .08), 0, 0)))
        k.rope("Body", pts, .085, "gold", 4, ends=.6)
        k.jewel("Body", C + Vector((side * .36, 0, 0)), (side, 0, 0), .42, "glow_aqua", "gold", False, 8)
    for i in range(15):
        a = END - radians(24 + 20.5 * i)
        p, r = spiral(a, 1.5)
        d = Vector((0, cos(a), sin(a)))
        t = Vector((0, sin(a), -cos(a)))
        size = .3 + .16 * r / 2.75
        k.lock("Body", p - d * .16 - t * size * .2, p + d * size * 1.15 + t * size * 1.5, size * .8, ("gold_light", "gold", "gold"), d - t * .2, thick=size * .7)

    # Rolled gold lip around the aperture.
    p, r = spiral(END)
    heading = Vector((0, -sin(END), cos(END)))
    out = Vector((0, cos(END), sin(END)))
    k.sweep("Body", [(p - heading * .16, 1.62, 1.6), (p + heading * .16, 1.74, 1.72), (p + heading * .42, 1.62, 1.6)], "gold", 14, 2.5, up=out, paint=lambda s, a: "gold_light" if s else None)

    # Head swells out of the aperture under a leathery hood.
    face = p + heading * 1.05
    with k.pose(tuple(face), 1.0, (0, 0, 0)):
        head = k.blob("Body", face, (1.62, 1.55, 1.45), "skin", 2.4, 16, 9, (0, 0, 0), paint=lambda d: "skin_light" if d.y > .35 and d.z < .25 else None)
        hood = [(-1.25, .9, .35), (-1.1, .15, 1.25), (0, -.35, 1.75), (1.1, .15, 1.25), (1.25, .9, .35)]
        k.sweep("Body", [(face + Vector((0, -.9, 1.35)), 1.35, .4), (face + Vector((0, .1, 1.55)), 1.5, .42), (face + Vector((0, 1.05, 1.3)), 1.25, .3)], "skin_dark", 12, 2.4, dome=(0, .35),
                paint=lambda s, a: "flame" if 60 < a < 120 else None)
        for i, (x, f) in enumerate(((0, .1), (.55, .35), (-.55, .35), (.3, .85), (-.3, .85))):
            k.disc("Body", face + Vector((x, f, 1.95 - .1 * abs(x) - .22 * (f > .5))), (x * .3, .25, 1), .2, .2, .1, "gold_light" if i % 2 else "rose", 8, up=(0, 1, 0), sink=.2)
        q, n = head.at((.86, 1, .2))
        k.eye("Body", q, (n.x, n.y, .12), .62, .7, "iris", "glint", lid=(.55, .12), skin="skin_dark", pupil=(.5, .58), turn=-5)
        k.disc("Body", *head.at((.72, 1, -.42)), .28, .17, .07, "blush", 8, pair=True)
        m = face + Vector((0, 1.55, -.42))
        k.rope("Body", [m + Vector((x, -.12 * abs(x) * 2, z)) for x, z in ((-.42, .1), (-.2, -.1), (0, -.14), (.2, -.1), (.42, .1))], .06, "mouth", 4)

        # Tentacles: two long feelers and a skirt of curled arms.
        for i, (x, x1, f1, z1, curl, w) in enumerate(((.3, .42, 1.95, -2.35, .75, .3), (.78, 1.3, 1.65, -2.3, .7, .3), (1.15, 2.1, .85, -2.15, .6, .28), (1.2, 2.2, -.25, -2.25, .5, .27), (.7, 1.1, -.4, -2.45, .45, .26))):
            start = face + Vector((x, .75 - .22 * i, -.85))
            mid = face + Vector((x1 * .82, f1 * .78, -1.75))
            low = face + Vector((x1, f1, z1 - .05))
            tip = face + Vector((x1 + curl * .35, f1 + curl, z1 + .45))
            end = face + Vector((x1 + curl * .1, f1 + curl * .85, z1 + .95))
            k.sweep("Body", [(start, w * 1.35, w * 1.35), (mid, w * 1.2, w * 1.2), (low, w, w, "skin"), (tip, w * .75, w * .75, "tip"), (end, w * .55, w * .55, "tip"), (face + Vector((x1 - curl * .1, f1 + curl * .25, z1 + 1.0)), w * .3, w * .3, "tip_light")], "skin" if i % 2 else "skin_light", 7, 2, up=(0, 1, 0), pair=True,
                    dome=(0, .12))
        for s in (1, -1):
            k.sweep("Body", [(face + Vector((1.2 * s, .75, -.1)), .19, .19), (face + Vector((2.5 * s, .95, .35)), .16, .16), (face + Vector((3.3 * s, .9, 1.3 + .2 * s)), .14, .14, "tip"),
                             (face + Vector((3.25 * s, .9, 2.35 + .2 * s)), .1, .1, "tip")], "skin_light", 6, 2, up=(0, 1, 0))
            k.shard("Body", face + Vector((3.24 * s, .9, 2.25 + .2 * s)), face + Vector((2.95 * s, .9, 3.05 + .2 * s)), .26, ("glow_aqua",), 5, .5, .4)
