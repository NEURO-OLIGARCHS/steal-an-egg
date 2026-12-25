"""Firhog, a hedgehog whose spines are fir branches. Christmas Rush.

The quills rise into a small decorated tree: snowy boughs, glass baubles, a string of lights and a glowing star.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve, frame

PALETTE = {
    "fir": "2f9150", "fir_light": "4fb866", "fir_dark": "1c6440", "fir_deep": "124532", "snow": "f2faff", "snow_shade": "c8e2f5",
    "fur": "e6b27c", "fur_light": "f9dcb0", "fur_dark": "b87a4a", "paw": "7d4a35", "claw": "fff0d8", "bark": "6b4028",
    "ink": "26181c", "white": "ffffff", "iris": "c8641e", "glint": "ffc257", "nose": "3b2030", "blush": "ff9c8c", "mouth": "7a2f35",
    "red": "ee3547", "red_light": "ff8b87", "blue": "3f8df2", "blue_light": "a3d0ff", "violet": "a95be8", "violet_light": "dcb0ff",
    "gold": "ffc13f", "gold_dark": "c9842a", "wire": "143a30", "glow_star": "ffe36a", "glow_warm": "ffcf5a", "glow_pink": "ff7fae", "glow_cool": "7feaff",
}
PIVOTS = {"Leg_F_L": P(1.05, 1.35, 1.15), "Leg_F_R": P(-1.05, 1.35, 1.15), "Leg_B_L": P(1.15, -1.45, 1.15), "Leg_B_R": P(-1.15, -1.45, 1.15)}


def bough(k, base, tip, width, tones, snow=None):
    """Fir branch: a serrated plate with a raised spine and, on some of them, a cap of snow."""
    b, t = Vector(base), Vector(tip)
    d = t - b
    s, u, n = frame(d, Vector((0, 0, 1)))
    # frame() returns the across vector first; u is the upper side of the branch.
    ring = []
    steps = ((0, .5), (.2, 1), (.24, .66), (.46, .86), (.5, .5), (.72, .62), (.76, .3))
    for q, w in steps:
        ring.append(b + d * q + s * width * w)
    ring.append(t)
    for q, w in reversed(steps):
        ring.append(b + d * q - s * width * w)
    light, dark = tones
    m = len(ring)
    ridge = [b + u * width * .34, b + d * .5 + u * width * .4, b + d * .86 + u * width * .16]
    low = b + d * .4 - u * width * .34
    vs = ring + ridge + [low]
    fs, cs = [], []
    for i in range(m - 1):
        q = .5 * (steps[min(i, m - 2 - i)][0] + (steps[min(i, m - 2 - i) + 1][0] if min(i, m - 2 - i) + 1 < len(steps) else 1))
        top = m + (0 if q < .3 else 1 if q < .7 else 2)
        fs.append((i, i + 1, top))
        cs.append(light if i < m // 2 else dark)
        fs.append((i + 1, i, m + 3))
        cs.append("fir_deep")
    for tri, side in (((2, m, m + 1), light), ((4, m + 1, m + 2), light), ((m - 3, m + 1, m), dark), ((m - 5, m + 2, m + 1), dark), ((0, m, m - 1), dark), ((m - 1, m + 3, 0), "fir_deep")):
        fs.append(tri)
        cs.append(side)
    k.mesh("Body", vs, fs, cs)
    if snow:
        k.pad("Body", b + d * .72 + u * width * .12, u, width * 1.05, width * 1.35, width * .3, "snow", 7, 1, .62, up=d, jitter=.03)


def bauble(k, c, r, tone, out):
    c = Vector(c)
    k.ball("Body", c, (r, r, r), tone, False, 8, 5)
    k.loft("Body", c + Vector((0, 0, r * .86)), [(0, r * .3, r * .3, "gold_dark"), (r * .32, r * .26, r * .26, "gold")], n=5)
    k.pad("Body", c + (Vector((-.35, 0, .55)) + Vector(out).normalized() * .8).normalized() * r * .98, Vector((-.35, 0, .55)) + Vector(out).normalized() * .8, r * .5, r * .34, r * .08, tone + "_light", 6, 1)


def build(b):
    k = Kit(b)

    # Stubby paws.
    for bone, x, f in (("Leg_F_L", 1.08, 1.5), ("Leg_B_L", 1.2, -1.4)):
        k.chunk(bone, (x, f, .72), (.56, .64, .74), "paw", .75, n=8, k=5, pair=True)
        k.chunk(bone, (x, f + .3, .3), (.62, .76, .3), "fur_dark", .7, n=9, k=5, pair=True)
        for o in (-.34, 0, .34):
            k.tube(bone, [(x + o, f + .92, .22), (x + o * 1.15, f + 1.24, .13)], [.12, .03], ["claw"], 5, True)

    # Soft body, a pale belly and the dense core of the tree.
    k.chunk("Body", (0, -.1, 1.9), (2.15, 2.65, 1.35), "fur", .82, n=14, k=6, paint=lambda x, f, z: "fur_light" if z < -.3 else None)
    tiers = ((1.95, 2.55, 1.35, 11, .78), (2.95, 2.3, 1.2, 11, .74), (3.95, 1.9, .95, 9, .68), (4.9, 1.45, .68, 8, .6), (5.75, .98, .4, 6, .5))
    skirt = [(1.35, 1.9, 2.1, "fir_deep")]
    for z, r, top, count, width in tiers:
        skirt += [(z, r, r * 1.05, "fir_deep"), (z + .16, r * 1.02, r * 1.07, "fir"), (z + 1.05, top, top * 1.05, "fir_dark")]
    k.loft("Body", (0, -.55, 0), skirt + [(7.35, .08, .08, "fir")], n=12)

    # Face.
    k.chunk("Body", (0, 2.1, 2.62), (1.7, 1.5, 1.48), "fur", .84, n=14, k=8, paint=lambda x, f, z: "fur_light" if z < -.15 else None)
    k.chunk("Body", (1.05, 2.72, 2.1), (.66, .72, .58), "fur_light", .85, n=10, k=6, pair=True)
    snout = [(0, 3.1, 2.36), (0, 3.85, 2.44), (0, 4.3, 2.6), (0, 4.52, 2.7)]
    k.tube("Body", snout, [.86, .56, .36, .2], ["fur_light", "fur", "fur_dark"], 10)
    k.chunk("Body", (0, 4.52, 2.78), (.38, .32, .32), "nose", .8, n=10, k=6)
    k.pad("Body", (-.12, 4.76, 2.94), (-.1, 1, .5), .22, .12, .04, "white", 6, 1)
    k.rope("Body", curve([(-.86, 3.42, 1.98), (-.44, 3.78, 1.84), (0, 3.92, 2.0), (.44, 3.78, 1.84), (.92, 3.36, 2.06)], 2), .06, "mouth", 4)
    k.eyes("Body", (.92, 3.22, 3.08), (.5, 1, .16), .98, 1.18, iris="iris", glow="glint", e=.9, n=12)
    for side, up in ((1, .14), (-1, 0)):
        k.tube("Body", curve([(side * .42, 3.42, 3.98 + up * .5), (side * .98, 3.2, 4.16 + up), (side * 1.5, 2.72, 3.96 + up)], 2), [.08, .14, .15, .12, .05], ["paw"], 5)
        k.pad("Body", (side * 1.42, 3.27, 2.3), (side * .7, 1, .12), .56, .36, .1, "blush", 10, 1)
        k.chunk("Body", (side * 1.48, 1.85, 3.72), (.46, .26, .5), "fur_dark", .85, n=8, k=5, rot=(0, side * 24, 0))
        k.chunk("Body", (side * 1.48, 2.05, 3.7), (.28, .14, .32), "blush", .85, n=8, k=5, rot=(0, side * 24, 0))

    # Boughs lie on every tier and poke out past its hem like quills.
    for t, (z, r, top, count, width) in enumerate(tiers):
        for i in range(count):
            a = tau * (i + .5 * (t % 2)) / count + pi / 2
            out = Vector((cos(a), sin(a) * 1.05, 0))
            # The lowest quills leave the face free.
            if t == 0 and out.y > .5 or t == 1 and out.y > .72:
                continue
            crown = Vector((0, -.55, 0))
            flick = .5 if out.y > .5 and t == 2 else 0
            base = crown + out * (top + .12) + Vector((0, 0, z + .98))
            tip = crown + out * (r + .95 - .06 * t) + Vector((0, 0, z - .08 + flick + .12 * (i % 2)))
            pale = (i * 5 + t * 3) % 3
            bough(k, base, tip, width, (("fir_light", "fir"), ("fir", "fir_dark"), ("fir_light", "fir_dark"))[pale], (i * 7 + t * 4) % 4 < 1)

    # Forelock quills over the brow.
    for x, z, tx in ((0, 4.0, 0), (.62, 3.92, .95), (-.62, 3.92, -.95)):
        bough(k, (x, 1.7, z), (tx, 3.0, z + .72), .44, ("fir_light", "fir"), x == 0)

    # Baubles, lights on a spiral wire and the star.
    for a, z, r, tone in ((48, 4.0, .38, "red"), (128, 4.0, .4, "blue"), (8, 2.9, .42, "violet"), (176, 2.75, .44, "red"), (92, 5.0, .38, "violet"), (24, 4.85, .36, "blue"),
                          (228, 3.3, .46, "blue"), (300, 3.4, .44, "red"), (268, 4.7, .42, "red"), (200, 4.9, .36, "violet"), (330, 4.95, .36, "blue"), (264, 2.35, .44, "violet")):
        out = Vector((cos(radians(a)), sin(radians(a)), 0))
        reach = 3.42 - .5 * (z - 1.5)
        bauble(k, Vector((0, -.55, z)) + out * reach, r, tone, out)
    wire = []
    for i in range(29):
        a = tau * i / 11 + .6
        z = 2.95 + 3.6 * i / 28
        reach = 3.12 - .47 * (z - 1.5) + .1 * (i % 2)
        wire.append((reach * cos(a), -.55 + reach * sin(a), z - .1 * (i % 2)))
    k.tube("Body", wire, [.05] * len(wire), ["wire"], 3)
    for i in range(1, 28, 2):
        x, f, z = wire[i]
        k.ball("Body", (x, f, z), (.17, .17, .21), ("glow_warm", "glow_pink", "glow_cool")[(i // 2) % 3], False, 5, 3)
    k.tube("Body", [(0, -.55, 6.6), (0, -.55, 7.75)], [.16, .1], ["gold_dark"], 6)
    k.star("Body", (0, -.5, 8.35), (0, 1, .06), .9, "glow_star", .2, 5, .48, "gold")
    k.star("Body", (0, -.6, 8.35), (0, -1, .06), .9, "glow_star", .2, 5, .48, "gold")
