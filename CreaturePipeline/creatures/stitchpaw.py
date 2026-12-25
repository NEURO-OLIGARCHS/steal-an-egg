"""Stitchpaw, an original Plush World koala sewn from felt scraps, with one button eye and a felt eucalyptus sprig."""
import math

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "felt": "b8aed0", "felt_light": "d3cbe6", "felt_dark": "948ab4", "felt_deep": "6b6092", "cream": "fff1dd", "cream_shade": "ecd7bb",
    "blush": "ff9db8", "blush_light": "ffc2d2", "mint": "7fdcc0", "mint_light": "b2f2dd", "butter": "ffd77a", "thread": "fffaf0", "thread_dark": "5a4c86",
    "nose": "352a56", "ink": "271d42", "white": "fffaf5", "iris": "6a4bb8", "iris_light": "b48cff", "spark": "ffffff", "mouth": "5a3a6c",
    "button": "ff8a5c", "button_rim": "ffb48a", "leaf": "4fc49a", "leaf_light": "8fe8bd", "leaf_dark": "2f9478", "stem": "a8784f",
}
PIVOTS = {"Leg_F_L": P(.88, .05, 1.35), "Leg_F_R": P(-.88, .05, 1.35)}


def square(a):
    return (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** -.2


def build(b):
    k = Kit(b)

    def patch(bone, c, d, w, h, slot, thread="thread", up=(0, 0, 1), shape=square, n=12, dash=(.2, .075)):
        """Sewn scrap: projected felt with whip stitches over its edge."""
        k.decal(bone, c, d, w, h, slot, .075, n, up, shape=shape)
        from creatures._early_kit import basis, Vector
        s, u, m = basis(d, up)
        ring = [Vector(c) + s * (w * math.cos(a) * shape(a) * .97) + u * (h * math.sin(a) * shape(a) * .97)
                for a in [2 * math.pi * i / 24 for i in range(25)]]
        k.stitches(bone, ring, thread, d, dash, .2, across=True, lift=.06)

    # Mismatched feet with padded soles.
    for bone, x, main in (("Leg_F_L", .9, "felt"), ("Leg_F_R", -.9, "blush")):
        k.soft(bone, (x, .0, .95), (.72, .74, .85), main, 2.8, 3)
        k.soft(bone, (x * 1.03, .5, .42), (.78, .98, .43), main, 2.8, 3)
        p, n = k.front(bone, x * 1.03, .48)
        k.decal(bone, (x * 1.03, p.y, .42), (0, 1, .1), .4, .26, "cream", .06, 10)
        k.band(bone, (x * 1.01, .1, .95), (0, .2, 1), "thread_dark", .1, .07, 12, up=(0, 1, 0))

    # Pear body: tummy panel, spine seam, scraps.
    k.soft("Body", (0, -.05, 2.75), (1.62, 1.38, 1.75), "felt", 2.6, 5, warp=lambda x, f, z: (x * (1 - .1 * z), f * (1 - .08 * z), z))
    patch("Body", (0, 1.3, 2.5), (0, 1, 0), .98, 1.15, "cream", "blush", shape=lambda a: 1, n=14)
    patch("Body", (-1.5, -.35, 2.4), (-1, -.15, 0), .62, .58, "mint")
    patch("Body", (.8, -1.2, 2.75), (.45, -1, 0), .5, .5, "butter", "blush")

    # Big head with the famous spoon nose.
    k.soft("Body", (0, .25, 5.85), (2.15, 1.62, 1.72), "felt", 2.7, 6, warp=lambda x, f, z: (x * (1 - .07 * z), f, z),
           paint=lambda x, f, z: "felt_light" if z < -.45 and f > .1 else None)
    k.stitches("Body", [(0, -1.4, z / 4) for z in range(5, 31)], "thread_dark", (0, -1, .1), (.3, .08), .24, across=True)
    k.crease("Body", [(0, -1.5, z) for z in (1.3, 2.0, 2.8, 3.6, 4.3, 5.0, 5.8, 6.6, 7.2)], .045, "thread_dark", .0, (0, -1, 0), 4)
    k.stitches("Body", [(0, 2.2, 6.55), (0, 1.8, 7.1), (0, 1.2, 7.7)], "thread_dark", (0, 1, .7), (.24, .08), .2, across=True)
    k.soft("Body", (0, 1.86, 5.55), (.52, .42, .8), "nose", 2.7, 4, rot=(-8, 0, 0))
    k.disc("Body", (-.17, 2.24, 5.95), (-.15, 1, .25), .14, .24, "spark", .06, 8, plain=True)
    k.crease("Body", [(-.62, 1.9, 4.66), (-.32, 1.9, 4.47), (0, 1.9, 4.56), (.34, 1.9, 4.44), (.72, 1.9, 4.72)], .06, "mouth", .03)
    for x, z in ((-.62, 4.67), (.73, 4.73)):
        k.stitches("Body", [(x - .02, 1.9, z - .2), (x + .02, 1.9, z + .22)], "mouth", (0, 1, 0), (.22, .08), .1, across=True)

    # One stitched eye, one button eye on a blush scrap.
    patch("Body", (.98, 1.6, 6.15), (.42, 1, .15), .78, .8, "blush_light", "thread_dark")
    p, n = k.on("Body", (0, .3, 6.12), (.68, 1, .02))
    k.button("Body", tuple(p + n * .02), (.42, 1, .08), .56, "button", "nose", "button_rim", "thread", .17, 4, n=12)
    k.eye("Body", (p.x, p.y - .14, p.z), (.4, 1, .05), .52, .6, white="white", signs=(-1,), look=(-.05, 0), gaze=.78, tilt=5)
    k.brow("Body", (p.x + .05, p.y - .12, p.z + .82), (.4, 1, .25), .42, .12, "felt_deep", -14, signs=(-1,))
    k.brow("Body", (p.x + .05, p.y - .06, p.z + .92), (.4, 1, .25), .42, .12, "felt_deep", 10, signs=(1,))
    q, m = k.on("Body", (0, .3, 5.2), (1, .8, 0))
    k.disc("Body", q, m, .36, .22, "blush", .05, 10, pair=True, plain=True)

    # Huge round ears: felt outside, fluffy lining, one in polka-dot mint.
    for s, back, lining in ((1, "felt", "blush_light"), (-1, "mint", "cream")):
        c = (2.05 * s, -.15, 7.05)
        k.soft("Body", c, (1.22, .5, 1.22), back, 2.3, 4, (0, 12 * s, -12 * s))
        k.soft("Body", (2.08 * s, .26, 7.02), (.86, .26, .86), lining, 2.2, 3, (0, 12 * s, -12 * s))
        for i in range(8):
            a = math.radians(-118 + 37 * i)
            q = .3 if i % 2 else .37
            k.soft("Body", (c[0] + math.cos(a) * .88 * s, .32, c[2] + math.sin(a) * .88), (q, .2, q), "cream" if i % 2 else "cream_shade", 2, 2)
        if s < 0:
            for x, z in ((-.55, .5), (.35, .7), (.6, -.2), (-.3, -.55), (0, .1)):
                q, m = k.cast("Body", (c[0] + x, -9, c[2] + z), (0, 1, 0))
                k.disc("Body", q, m, .15, .15, "thread", .04, 7, plain=True)
    for x, lean in ((-.28, -.55), (0, .05), (.3, .6)):
        k.leaf("Body", (x, .55, 7.35), (x + lean, 1.05, 8.3 - abs(lean) * .3), .3, (0, 1, .4), ("felt_light", "felt_dark", "felt_dark"), .2)

    # Arms hug a felt eucalyptus sprig.
    k.tube("Body", [(1.25, .1, 3.75), (1.78, .55, 3.2), (1.6, 1.25, 2.7), (.72, 1.75, 2.75)], [.5, .52, .48, .42], ["felt", "felt", "felt"], 8, True)
    k.soft("Body", (.62, 1.82, 2.78), (.42, .4, .42), "felt_dark", 2.6, 3, pair=True)
    k.band("Body", (1.72, .8, 3.05), (-.1, .7, -.6), "mint", .16, .07, 8, reach=.9)
    k.tube("Body", [(-1.15, 1.95, 1.55), (-.3, 2.15, 2.5), (.35, 2.15, 3.35), (.7, 2.0, 4.1)], [.1, .11, .1, .06], ["stem"], 6)
    for a, c, w in (((-.75, 2.1, 2.05), (-1.75, 2.35, 2.55), .34), ((-.6, 2.12, 2.15), (.25, 2.55, 1.65), .32), ((.1, 2.2, 3.1), (-.8, 2.5, 3.75), .34),
                    ((.25, 2.2, 3.2), (1.25, 2.55, 3.05), .34), ((.6, 2.05, 3.9), (.35, 2.3, 4.55), .26), ((.65, 2.05, 3.95), (1.4, 2.2, 4.3), .28)):
        k.leaf("Body", a, c, w, (0, 1, .3), ("leaf_light", "leaf", "leaf_dark"), .1)
    k.pom("Body", (0, -1.42, 1.5), .45, ("cream", "cream_shade"), s=3)
