"""Pompom, an original Oasis camel calf with a tasselled saddle rug, a halter and a lazy, smug look."""
from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "coat": "eab068", "coat_light": "fccd8a", "coat_dark": "c4803f", "tuft": "8f5a3c", "tuft_light": "ad7147",
    "cream": "fdebcd", "cream_shade": "ecd0a6", "hoof": "6a4148", "blush": "f59a86",
    "ink": "2c1a30", "white": "fffaf0", "iris": "6b3a24", "iris_light": "c97b3c", "spark": "ffffff", "mouth": "7b3340",
    "violet": "7a43b8", "violet_deep": "56308c", "pink": "ff5c9c", "pink_light": "ff92bd", "teal": "22bdb8", "teal_light": "72e6d8",
    "gold": "ffc044", "gold_dark": "cf8a2e",
}
PIVOTS = {"Leg_F_L": P(.84, .75, 2.7), "Leg_F_R": P(-.84, .75, 2.7), "Leg_B_L": P(.86, -1.8, 2.7), "Leg_B_R": P(-.86, -1.8, 2.7)}


def build(b):
    k = Kit(b)
    # Long knobbly legs on wide two-toed feet.
    for leg, f in (("Leg_F_L", .75), ("Leg_B_L", -1.8)):
        x = .84 if f > 0 else .86
        k.soft(leg, (x, f, 2.4), (.52, .62, .85), "coat", 3, 3, pair=True)
        k.cone(leg, (x, f, 1.9), (x, f, .4), .78, .62, "coat", 8, True)
        k.soft(leg, (x, f + .05, 1.45), (.47, .49, .36), "coat_dark", 3, 2, pair=True)
        for side in (-1, 1):
            k.soft(leg, (x + .25 * side, f + .22, .28), (.3, .62, .28), "coat_dark", 3.4, 2, (0, 0, 7 * side), True,
                   paint=lambda x, f, z: "hoof" if f > .55 else None)

    # Barrel body, a single soft hump and the swan neck.
    k.soft("Body", (0, -.5, 3.4), (1.42, 2.1, 1.22), "coat", 3.4, 4,
           paint=lambda x, f, z: "cream" if z < -.6 else "coat_light" if z > .7 else None)
    k.soft("Body", (0, -.7, 4.5), (1.0, 1.15, 1.2), "coat_light", 2.6, 4)
    k.tube("Body", [(0, .7, 3.4), (0, 1.5, 3.3), (0, 2.12, 3.85), (0, 2.25, 4.8), (0, 2.2, 5.9)],
           [1.02, 1, .88, .78, .86], ["coat"], 8)
    for i, (f, z, s) in enumerate(((2.7, 5.1, .8), (2.85, 4.72, .85), (2.75, 4.25, .9), (2.4, 3.75, .95))):
        for x in ((-.27, .27) if i % 2 else (0,)):
            k.leaf("Body", (x, f - .15, z + .2), (x * 1.3, f + .3, z - s), .4, (0, 1, .2),
                   ("tuft_light", "tuft", "tuft"), .16)

    # Head: skull, drooping split lip, heavy lids and long lashes.
    k.soft("Body", (0, 2.35, 6.75), (1.45, 1.3, 1.25), "coat", 3.4, 4, paint=lambda x, f, z: "coat_light" if z > .7 else None)
    k.soft("Body", (0, 3.6, 5.95), (1.06, 1.0, .72), "cream", 3.2, 4)
    k.soft("Body", (0, 3.62, 5.3), (.74, .8, .36), "cream_shade", 3, 2)
    k.soft("Body", (.45, 4.36, 5.84), (.54, .4, .52), "cream", 2.8, 3, pair=True)
    k.disc("Body", (.4, 4.68, 6.14), (.25, 1, .5), .2, .1, "ink", .05, 6, (.5, 0, 1), pair=True, plain=True)
    k.crease("Body", [(-.92, 3.95, 5.6), (-.5, 4.3, 5.4), (0, 4.5, 5.55), (.5, 4.3, 5.36), (1.06, 3.85, 5.78)], .06, "mouth", .03)
    k.bx("Body", (0, 4.36, 5.3), (.46, .2, .3), "white", .05)
    p, n = k.on("Body", (0, 2.4, 7.0), (.5, 1, .03))
    n = (.2, 1, .04)
    k.eye("Body", (p.x + .02, p.y - .2, p.z), n, .58, .66, white="white", lid="coat_dark", lid_at=.12, tilt=4, look=(0, -.12), lash=.95)
    k.brow("Body", (p.x + .06, p.y - .1, p.z + .8), n, .48, .13, "tuft", -12)
    q, m = k.on("Body", (0, 2.4, 6.35), (.95, .6, 0))
    k.disc("Body", q, m, .3, .19, "blush", .05, 8, pair=True, plain=True)
    for side in (1, -1):
        rise = .22 if side > 0 else -.25
        k.leaf("Body", (1.15 * side, 1.95, 7.35), (2.45 * side, 1.65, 7.4 + rise), .42, (0, 1, .25), ("coat", "coat_dark", "coat_dark"), .22)
        k.leaf("Body", (1.35 * side, 2.17, 7.36), (2.2 * side, 1.92, 7.38 + rise * .8), .24, (0, 1, .25), ("blush", "blush", "blush"), .1)
    for x, f, z, dx, df, dz in ((0, 2.7, 7.9, .1, .75, .8), (-.35, 2.4, 7.95, -.65, .35, .8), (.35, 2.4, 7.95, .65, .3, .95),
                               (.1, 2.0, 7.95, .25, -.4, 1.1), (-.2, 1.8, 7.95, -.35, -.7, .7), (0, 2.9, 7.8, -.4, .8, .2)):
        k.leaf("Body", (x, f, z - .15), (x + dx, f + df, z + dz), .4, (0, .4, 1), ("tuft_light", "tuft", "tuft"), .2)

    # Halter with cheek pompoms.
    k.band("Body", (0, 3.98, 5.85), (0, 1, .1), "pink", .3, .08, 14, rim="pink_light", reach=1.35)
    k.crease("Body", [(1.05, 3.8, 5.9), (1.35, 2.9, 6.1), (1.4, 2.1, 6.6), (1.3, 1.75, 7.1)], .1, "pink", .03, (1, 0, 0), pair=True, ends=1)
    k.pom("Body", (1.22, 3.72, 5.85), .42, ("teal", "teal_light"), True)
    k.pom("Body", (1.5, 1.9, 6.9), .28, ("gold", "gold"), True, 2)

    # Woven rug over the hump: borders, a zigzag and a diamond row.
    def weave(i, j):
        if i < 0 or i in (0, 7):
            return "violet_deep" if i < 0 else "violet"
        if j in (0, 1, 14, 15):
            return "gold" if j in (0, 15) else "violet"
        if j in (2, 3, 12, 13):
            return "pink" if (i + j) % 2 else "gold"
        if j in (4, 11):
            return "teal_light"
        return "teal" if (i // 2 + j) % 2 else "violet"
    rows = k.drape("Body", "Body", 3.2, -1.95, .6, -98, 98, 8, 16, weave, .27)
    for i, slot in ((2, "teal"), (4, "pink"), (6, "teal")):
        x, f, z = rows[i][-1]
        k.tassel("Body", (x + .06, f, z + .16), .95, .26, ("gold", slot, "gold_dark"), True)
    for i in (0, 8):
        k.pom("Body", rows[i][13], .33, ("pink", "pink_light"), True, 2)
    x, f, z = rows[4][8]
    k.cone("Body", (0, f, z - .05), (0, f, z + .2), 1.1, .8, "gold", 8)
    k.pom("Body", (0, f, z + .68), .66, ("pink", "pink_light", "pink"))

    # Tail with a dark brush.
    k.tube("Body", [(0, -2.45, 3.9), (0, -2.95, 3.75), (.1, -3.2, 3.1), (.15, -3.25, 2.5)], [.24, .2, .15, .13], ["coat", "coat_dark"], 6)
    k.pom("Body", (.16, -3.27, 2.15), .42, ("tuft", "tuft_light"))
