"""Patchpup, an original Plush World dachshund pieced from five fabrics, with a zip that lets the stuffing out."""
import math

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "cocoa": "c26a42", "cocoa_light": "e08c58", "cocoa_dark": "934a33", "cream": "fff0d9", "cream_shade": "ecd5b4", "mint": "7ddcc0", "mint_dark": "48b79c",
    "blush": "ff94b2", "blush_dark": "e56a90", "butter": "ffd36e", "butter_dark": "eeb045", "lilac": "a78fe6", "thread": "fffaf0", "thread_dark": "5b2f3c",
    "ink": "2a1828", "white": "fffaf4", "iris": "7a3f24", "iris_light": "d98a4a", "spark": "ffffff", "nose": "3a2236", "mouth": "6b2a3a", "tongue": "ff7d98",
    "tape": "6a4aa8", "metal": "ffe3a0", "metal_dark": "d89a3c", "fluff": "ffffff", "fluff_shade": "e9e4f4",
}
PIVOTS = {"Leg_F_L": P(.88, .95, 1.25), "Leg_F_R": P(-.88, .95, 1.25), "Leg_B_L": P(.88, -2.5, 1.25), "Leg_B_R": P(-.88, -2.5, 1.25)}
AXIS = 2.15


def build(b):
    k = Kit(b)
    for bone, x, f, main, paw in (("Leg_F_L", .88, .95, "cocoa", "cream"), ("Leg_F_R", -.88, .95, "mint", "cocoa_dark"),
                                  ("Leg_B_L", .88, -2.5, "butter", "cocoa_dark"), ("Leg_B_R", -.88, -2.5, "cocoa", "blush")):
        k.soft(bone, (x, f, .9), (.55, .62, .72), main, 2.8, 3)
        k.soft(bone, (x * 1.03, f + .22, .32), (.62, .8, .34), paw, 3.4, 2)
        k.band(bone, (x, f + .04, .68), (0, 0, 1), "thread", .09, .07, 10, up=(0, 1, 0))
        for i in (-1, 1):
            k.crease(bone, [(x * 1.03 + .18 * i, f + 1.0, .48), (x * 1.03 + .18 * i, f + 1.1, .2)], .035, "thread_dark", .02)

    # Stuffed sausage: every fabric panel puffs out between two tight seams.
    seams = (1.75, .65, -.5, -1.7, -2.9)
    colors = ("cocoa", "butter", "mint", "blush")
    rings = [(0, .3, .3, "cocoa"), (.12, .8, .8, "cocoa")]
    start = 2.1
    for i, slot in enumerate(colors):
        a, c = start - seams[i], start - seams[i + 1]
        for t, q in ((0, 1.03), (.08, 1.12), (.5, 1.22), (.92, 1.12), (1, 1.03)):
            if t or not i:
                rings.append((a + (c - a) * t, q, q * 1.02, slot))
    rings += [(start + 3.2, .98, 1.0, "cocoa"), (start + 3.55, .72, .74, "cocoa"), (start + 3.7, .25, .25, "cocoa_dark")]
    k.loft("Body", (0, start, AXIS), rings, (0, -1, 0), (0, 0, 1), 12)
    for f in seams[1:]:
        ring = [(1.05 * math.sin(a), f, AXIS + 1.05 * math.cos(a)) for a in [math.radians(28 + 304 * i / 24) for i in range(25)]]
        k.stitches("Body", ring, "thread" if f != -.5 else "thread_dark", None, (.24, .09), .36, across=True, centre=(0, f, AXIS), lift=.06)
    for deg, f in ((62, .4), (90, -.2), (118, .4), (62, -.22), (118, -.22), (90, .4)):
        for s in (1, -1):
            q, m = k.on("Body", (0, f, AXIS), (math.sin(math.radians(deg)) * s, 0, math.cos(math.radians(deg))))
            k.disc("Body", q, m, .12, .12, "thread", .03, 7, plain=True)

    # Zip along the spine. The front half gapes and shows the filling.
    def spine(f, x=0):
        p, _ = k.cast("Body", (x, f, 9), (0, 0, -1))
        return p
    tape = k.drape("Body", "Body", AXIS, -2.75, 1.35, -20, 20, 12, 4, lambda i, j: "tape", .06)
    for i in range(25):
        f = 1.3 - i * .165
        u = (f + .55) / 1.95
        gap = .34 * math.sin(math.pi * u) ** .8 if u > 0 else 0
        side = 1 if i % 2 else -1
        for s in ((side,) if gap < .05 else (1, -1)):
            p = spine(f, s * (gap + .05))
            k.bx("Body", (s * (gap + .06), f, p.z + .06), (.2, .1, .12), "metal" if i % 2 else "metal_dark", 0)
    for x, f, r in ((0, 1.02, .26), (.05, .62, .36), (-.08, .25, .34), (.04, -.1, .25)):
        k.pom("Body", (x, f, spine(f).z + .1), r, ("fluff", "fluff", "fluff_shade"), s=3 if r > .3 else 2, bump=.16)
    z = spine(-.62).z
    k.bx("Body", (0, -.62, z + .16), (.4, .46, .2), "metal", .06)
    k.bx("Body", (0, -.62, z + .3), (.14, .3, .14), "metal_dark", .03)
    k.ring("Body", (0, -.86, z + .3), (.2, .1, 1), .17, .05, "metal", 8, 4)
    k.bx("Body", (.03, -1.3, z + .24), (.3, .62, .1), "blush_dark", .04, (6, 0, 6))

    # Neck, head and the long, eager snout.
    k.tube("Body", [(0, 1.2, 2.35), (0, 1.85, 2.95), (0, 2.1, 3.9)], [1.08, .98, .85], ["cocoa"], 10)
    k.soft("Body", (0, 2.3, 4.75), (1.3, 1.2, 1.15), "cocoa", 2.8, 5, paint=lambda x, f, z: "cocoa_light" if z > .7 else None)
    k.soft("Body", (0, 3.65, 4.35), (.74, 1.25, .56), "cream", 2.6, 4, rot=(-6, 0, 0), warp=lambda x, f, z: (x * (1 - .14 * f), f, z))
    k.soft("Body", (0, 3.5, 3.9), (.56, .95, .28), "cream_shade", 2.6, 3, rot=(-8, 0, 0))
    k.soft("Body", (0, 4.85, 4.58), (.36, .27, .29), "nose", 2.5, 3)
    k.disc("Body", (-.11, 5.09, 4.7), (-.1, 1, .5), .1, .07, "spark", .04, 6, plain=True)
    k.crease("Body", [(-.68, 3.2, 4.12), (-.5, 4.1, 3.98), (0, 4.65, 4.02), (.5, 4.1, 3.96), (.76, 3.1, 4.2)], .055, "mouth", .02)
    k.soft("Body", (.24, 4.35, 3.62), (.2, .1, .42), "tongue", 2.8, 3, rot=(12, 0, 0))
    k.stitches("Body", [(0, 4.5, 5.0), (0, 3.7, 5.0), (0, 3.2, 5.2)], "blush_dark", (0, .1, 1), (.2, .07), .16, across=True)
    p, n = k.on("Body", (0, 2.35, 5.1), (.78, 1, 0))
    k.decal("Body", (p.x - .02, p.y, p.z + .02), (.55, 1, .1), .74, .82, "cream", .06, 12)
    ring = [(p.x - .02 + .68 * math.cos(a), p.y - .4 * math.cos(a), p.z + .02 + .76 * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(21)]]
    k.stitches("Body", ring, "thread_dark", (.55, 1, .1), (.2, .07), .2, across=True)
    k.eye("Body", (p.x, p.y - .1, p.z), (.46, 1, .04), .5, .58, white="white", tilt=2, look=(-.06, -.02), gaze=.8)
    k.brow("Body", (p.x + .02, p.y - .06, p.z + .8), (.46, 1, .3), .32, .11, "butter", -18)
    q, m = k.on("Body", (0, 2.35, 4.4), (1, .8, 0))
    k.disc("Body", q, m, .27, .17, "blush", .05, 8, pair=True, plain=True)
    # Neckerchief.
    k.band("Body", (0, 1.95, 3.4), (0, .55, 1), "blush", .42, .14, 14, up=(0, 1, 0), rim="blush_dark", reach=1.7)
    k.leaf("Body", (0, 2.8, 3.1), (.1, 2.7, 1.9), .55, (0, 1, .1), ("blush", "blush_dark", "blush_dark"), .16, belly=.3)
    # Velvet flap ears in odd fabrics.
    for s, slot, dark in ((1, "mint", "mint_dark"), (-1, "lilac", "tape")):
        k.soft("Body", (1.42 * s, 1.95, 4.25), (.25, .7, 1.4), slot, 2.7, 4, (0, -9 * s, 0), warp=lambda x, f, z: (x, f * (.86 - .3 * z), z))
        loop = [(1.7 * s, 1.95 + .55 * math.cos(a) * (.86 - .28 * math.sin(a)), 4.2 + 1.12 * math.sin(a)) for a in [math.radians(-215 + 250 * i / 18) for i in range(19)]]
        k.stitches("Body", loop, "thread", (s, 0, 0), (.2, .07), .16)
    for x, dx in ((-.2, -.4), (.02, .05), (.24, .5)):
        k.leaf("Body", (x, 2.3, 5.75), (x + dx, 2.75, 6.5 - abs(dx) * .4), .2, (0, 1, .4), ("butter", "butter_dark", "butter_dark"), .14)
    # A tail with three sewn sections, wagging high.
    k.tube("Body", [(0, -3.0, 2.45), (0, -3.5, 2.75), (.05, -3.75, 3.35), (.15, -3.75, 4.0), (.3, -3.55, 4.6), (.42, -3.25, 4.95)], [.36, .34, .3, .25, .19, .07],
           ["cocoa", "cocoa", "cream", "lilac", "lilac"], 8)
