"""Ashcobra, a crowned ember cobra of the Volcanic Ascent.

Bone-pale ash scales banded with charred rings, a scarlet hood that opens into two burning eye marks and a coal-hot tail tip.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, curve, oval, skin

PALETTE = {
    "ash": "cfbfb6", "ash_light": "efe2d6", "ash_mid": "a9989a", "ash_dark": "7d6c76", "char": "3a2f3b", "char_light": "57485a",
    "scarlet": "d92f3e", "scarlet_light": "ff5b52", "crimson": "8f1d35", "wine": "571627", "belly": "ffb98a", "belly_shade": "e88a62",
    "ink": "1a1120", "eye": "fff6e4", "iris": "c81f3c", "iris_light": "ff9a3d", "spark": "ffffff", "ivory": "fff3dc", "mouth": "4a1020",
    "tongue": "ff4d6a", "glow_ember": "ff6a1c", "glow_hot": "ffd43c",
}
PIVOTS = {}
HEAD = ((0, 1.15, 8.05), (1.85, 1.9, 1.15), .72)


def hood(u, v):
    """Hood surface. u -1..1 across, v 0..1 upwards. Edges cup forward."""
    prof = (.8, 1.75, 2.75, 3.35, 3.4, 2.85, 1.7)
    x = v * 6
    i = min(5, int(x))
    w = prof[i] + (prof[i + 1] - prof[i]) * (x - i)
    lean = -1.35 + 1.75 * v ** 1.4
    return Vector((u * w, lean + 1.15 * abs(u) ** 2.1, 3.7 + 4.75 * v + .25 * abs(u) * v))


def hood_frame(u, v, side):
    p = hood(u, v)
    n = (hood(u + .03, v) - hood(u - .03, v)).cross(hood(u, v + .03) - hood(u, v - .03)).normalized()
    n = n if n.y * side > 0 else -n
    return p, n


def build(b):
    a = Art(b)

    # Two stacked coils, charred bands with ember seams, and a raised coal tail.
    coil, size = [(3.55, 2.65, 2.35), (3.6, 2.2, 1.35), (3.25, 1.35, .78)], [.12, .34, .55]
    for i in range(17):
        t = i / 16
        q = .08 * pi - t * 2.58 * pi
        r = 2.95 - 1.2 * t
        coil.append((r * cos(q), r * sin(q) * .95 - .1, .92 + 1.35 * max(0, t - .32) / .68))
        size.append(.68 + .34 * min(1, t * 2))
    bands = lambda t: int(t * 38) % 6 == 2
    a.sweep("Body", coil, size, "ash", n=11, steps=2, e=.92, ends=(0, 1),
            paint=lambda t, s, v: "glow_ember" if t < .035 else "char" if bands(t) or t < .09 else "belly_shade" if v < -.72 else "ash_light" if v > .72 else None)
    for i in (4, 7, 10, 13, 16):
        c, d = Vector(coil[i]), Vector(coil[min(i + 1, 19)]) - Vector(coil[i - 1])
        a.ring("Body", c, d, size[i] * .99, .07, "glow_ember", 11, 4)
    a.flame("Body", (3.55, 2.65, 2.1), (3.35, 2.75, 3.75), .85, (1, .4, 0), ("glow_ember", "glow_hot"), .35, .42)

    # Neck column with a laddered belly.
    neck = [(0, -1.75, 1.7), (0, -1.8, 3.1), (0, -1.35, 4.6), (0, -.65, 6.1), (0, .25, 7.5)]
    a.sweep("Body", neck, [1.05, 1.08, 1.0, .95, .95], "ash_mid", n=14, up=(0, 1, 0), steps=3, ends=(0, 0), paint=lambda t, s, v: "belly" if v > .42 else None)
    for i in range(9):
        z = 2.95 + i * .47
        f = -1.72 + (0 if z < 3.4 else (z - 3.4) ** 1.25 * .355) + .86
        w = .74 - .02 * i
        a.sweep("Body", [(-w, f - .28, z + .07), (-w * .5, f + .02, z), (0, f + .1, z - .03), (w * .5, f + .02, z), (w, f - .28, z + .07)],
                [(.06, .12), (.1, .17), (.12, .18), (.1, .17), (.06, .12)], "belly_shade" if i % 2 else "belly", n=5, ends=(0, 0))

    # Hood: scarlet inside, ash outside, rolled charred rim.
    us, vs = [-1, -.8, -.55, -.28, 0, .28, .55, .8, 1], [i / 10 for i in range(11)]
    a.sheet("Body", [[hood(u, v) for v in vs] for u in us], lambda i, j: .34 if 2 < i < 6 else .26,
            lambda i, j, front: "char" if i < 0 else ("ash" if (i + j) % 2 else "ash_mid") if front == (hood_frame(.5, .5, 1)[1].y > 0) else ("crimson" if i in (0, 7) or j in (0, 9) else "scarlet"))
    for sx in (1, -1):
        a.sweep("Body", [hood(sx, v) for v in vs], [.12, .17, .2, .22, .22, .22, .22, .22, .2, .18, .12], "char", n=6, ends=(0, 0))
        for v in (.3, .43, .56, .69, .82):
            p, n = hood_frame(sx * 1.0, v, 1)
            a.horn("Body", [p, p + Vector((sx * .42, .1, .12)), p + Vector((sx * .72, .1, .42))], .17, ("char_light", "ash_light"), n=5, steps=1)
        # Burning eye marks on the inside.
        p, n = hood_frame(sx * .66, .56, 1)
        a.tile("Body", p + n * .1, n, [(x * sx, y) for x, y in ((-.98, -.1), (-.5, -.62), (.2, -.7), (.8, -.2), (.95, .55), (.4, .62), (-.35, .5))][::sx], .1, "wine", inset=.1, wall=.1)
        a.tile("Body", p + n * .2, n, [(x * sx, y) for x, y in ((-.74, -.07), (-.38, -.44), (.14, -.5), (.58, -.14), (.72, .4), (.3, .44), (-.25, .36))][::sx], .06, "glow_ember", inset=.1)
        a.tile("Body", p + n * .26, n, oval(.34, .4, 1, 9), .05, "glow_hot", inset=.1)
        a.tile("Body", p + n * .31, n, [(0, -.38), (.1, 0), (0, .38), (-.1, 0)], .04, "ink")
        for k, (u, v0, v1) in enumerate(((.5, .1, .36), (.44, .74, .93))):
            pts = [hood_frame(sx * (u + .16 * i), v0 + (v1 - v0) * i / 3, 1) for i in range(4)]
            a.sweep("Body", [p + n * .14 for p, n in pts], [.03, .1, .1, .03], "scarlet_light", n=4, ends=(0, 0))
        # The same marks watch from behind, joined by a spectacle bridge.
        p, n = hood_frame(sx * .5, .62, -1)
        a.tile("Body", p + n * .1, n, oval(.95, .95, .95, 12), .12, "char", inset=.1, wall=.15)
        a.tile("Body", p + n * .22, n, oval(.68, .68, .95, 10), .06, "glow_ember", inset=.1)
        a.tile("Body", p + n * .28, n, oval(.4, .4, .95, 9), .06, "scarlet", inset=.1)
        a.tile("Body", p + n * .34, n, oval(.18, .18, .95, 7), .05, "glow_hot", inset=.1)
    bridge = [hood_frame(u, v, -1) for u, v in ((-.42, .43), (-.28, .28), (0, .2), (.28, .28), (.42, .43))]
    a.sweep("Body", [p + n * (.2 if i != 2 else .5) for i, (p, n) in enumerate(bridge)], [.12, .16, .18, .16, .12], "char", n=5, steps=2, ends=(0, 0))

    # Dorsal scutes climb the back of the neck.
    spine = curve(neck, 4)
    for i in range(3, 15):
        c, d = Vector(spine[i]), (Vector(spine[i + 1]) - Vector(spine[i - 1])).normalized()
        o = Vector((0, -d.z, d.y))
        a.plate("Body", c + o * .93, (.55 - .012 * i, 0, 0), -d * .34, o * .24, ("ash_light", "ash", "ash_mid"), "char", False)

    # Head: broad viper wedge, hooded brows, long fangs.
    a.blob("Head", *HEAD[:2], "ash", e=HEAD[2], n=20, k=10, taper=(-.1, -.08), paint=lambda x, f, z: "belly" if z < -.35 and f > -.2 else "ash_light" if z > .7 else None)
    a.blob("Head", (0, 2.45, 7.72), (1.32, .95, .72), "ash_light", e=.72, n=16, k=8, paint=lambda x, f, z: "belly" if z < -.05 else None)
    a.eyes("Head", (1.02, 2.68, 8.55), (.42, 1, .2), .68, .72, skin="char", lid=.42, slope=.4, look=(-.12, -.04), pupil=(.15, .56), iris_size=(.68, .8), tilt=6)
    a.tile("Head", (.34, 3.38, 8.02), (.2, 1, .25), oval(.13, .08, 1, 7), .03, "char", wall=.15, pair=True)
    a.sweep("Head", [(-1.55, 2.2, 7.75), (-1.0, 3.12, 7.48), (0, 3.44, 7.4), (1.0, 3.12, 7.48), (1.55, 2.2, 7.75)], [.04, .09, .1, .09, .04], "mouth", n=6, steps=3, ends=(0, 0))
    a.horn("Head", [(.62, 3.22, 7.5), (.64, 3.34, 7.05), (.62, 3.22, 6.62)], .19, ("ivory",), True, 6, 2)
    a.sweep("Head", [(0, 3.3, 7.32), (0, 3.85, 7.12), (0, 4.3, 7.22)], [(.15, .06), (.14, .06), (.12, .05)], "tongue", n=5, ends=(0, 0), steps=2)
    a.horn("Head", [(.05, 4.25, 7.21), (.2, 4.55, 7.36), (.36, 4.72, 7.6)], .09, ("tongue",), True, 5, 1)
    # Charred crown: five swept horns and a forehead ember.
    for x, f, z, h, out, r in ((0, .75, 9.05, 1.5, 0, .34), (.62, .55, 8.98, 1.2, .3, .28), (1.18, .3, 8.75, .95, .6, .24)):
        a.horn("Head", [(x, f, z), (x + out * .4, f - .4, z + h * .55), (x + out, f - .35, z + h)], r, ("char", "char_light", "glow_ember"), x > 0, 6, 2)
    a.tile("Head", (0, 2.2, 9.02), (0, .75, 1), [(0, -.5), (.34, 0), (0, .5), (-.34, 0)], .16, "glow_hot", "crimson", .28, .2, up=(0, 1, 0))
    for x, f, z in ((.62, 1.55, 9.14), (0, 1.4, 9.22), (1.2, 1.0, 8.95)):
        p, n = skin(HEAD, "t", x, f)
        a.tile("Head", p, n, [(0, -.32), (.26, -.05), (.16, .3), (-.16, .3), (-.26, -.05)], .08, "ash_mid", "ash_dark", .2, .15, up=(0, -1, 0), pair=x > 0)
    a.finish()
