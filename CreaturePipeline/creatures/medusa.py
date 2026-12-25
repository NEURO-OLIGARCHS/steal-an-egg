"""Medusa, the rarest creature of the game: the gorgon queen of Volcanic Ascent.

She rises from a stacked serpent coil in an obsidian and gold cuirass over a full dress of scales.
Fourteen crown snakes are split between Wing_L and Wing_R, whose joints sit at the skull.
"""
from math import cos, pi, sin

from creatures._secret_kit import Face, Sculpt, V, around, mix
from generators.blocks import P
from generators.forms import on_ball


PALETTE = {
    "skin": "cfe8b6", "skin_lit": "e6f5cd", "skin_shade": "b2d9a2", "blush": "e0a58f",
    "lip": "b5303a", "lip_lit": "d9545a", "ink": "160f1c", "lash": "20121f", "shadow": "1f7f5c", "white": "ffffff",
    "obsidian": "1c1826", "obsidian_lit": "332c44", "obsidian_edge": "4c4263",
    "gold": "e2a43a", "gold_lit": "ffd774", "gold_dark": "a1651f",
    "emerald": "1c9a63", "emerald_lit": "3fcb86", "emerald_dark": "0f5f45", "emerald_deep": "0b3f36", "jade": "8fe0a4",
    "cream": "f1dfa6", "tongue": "f0476a", "ember": "7c1f16", "wine": "6b1730", "wine_lit": "96243d", "wine_dark": "3d0d22",
    "stone": "9a9790", "stone_lit": "bdb9ae", "stone_dark": "6d6a68",
    "glow_eye": "ffc93c", "glow_ember": "ff6a21", "glow_core": "ffd27a",
}

DROP = -.16
PIVOTS = {"Wing_L": P(.35, -.12, 8.75 + DROP), "Wing_R": P(-.35, -.12, 8.75 + DROP)}

FACE = Face((0, .02, 8.12), .84, .80, .82, 1.06, nose=.17, socket=.09, cheek=.045, eye=(.44, .05), nose_y=(.16, -.3), nose_w=.105,
            muzzle=.06, chin=.07, brow=.045,
            wide=((-1, .16), (-.93, .27), (-.8, .43), (-.6, .64), (-.3, .86), (0, .96), (.3, 1), (.6, .93), (.84, .66), (.96, .34), (1, .1)))


def tail_path():
    """Waist, one loop under the skirt, a wide loop on the ground and a raised tip, counter clockwise from above."""
    pts = [(0, -.05, 4.2, .66), (0, -.10, 3.4, .86), (-.35, .1, 2.6, .86)]
    for i in range(1, 9):
        t = i / 8
        a = (-215 + 340 * t) * pi / 180
        r = mix(1.0, 1.72, min(1, t * 1.6))
        pts.append((r * cos(a), r * sin(a) * .95, mix(2.12, 1.72, t) - .35 * max(0, t - .7) / .3, mix(.84, .84, t)))
    for i in range(1, 11):
        t = i / 10
        a = (128 + 345 * t) * pi / 180
        r = mix(2.05, 2.72, min(1, t * 3)) + .42 * max(0, t - .7) / .3
        pts.append((r * cos(a), r * sin(a) * .95, mix(1.0, .50, min(1, t * 1.6)), mix(.82, .38, t)))
    pts += [(-2.35, 2.62, .42, .31), (-3.0, 2.35, .46, .25), (-3.38, 2.35, .85, .19), (-3.42, 2.55, 1.4, .13), (-3.2, 2.7, 1.85, .09)]
    return pts


def build(b):
    k = Sculpt(b)
    tail(k)
    dress(k)
    torso(k)
    arms(k)
    # Head and locks are authored on a longer neck and settle down together.
    start = k.mark()
    head(k)
    hair(k)
    for bone, first in (("Body", start), ("Wing_L", 0), ("Wing_R", 0)):
        k.shift(first, (0, 0, DROP), bone)
    ruins(k)


def tail(k):
    path = tail_path()
    k.rope("Body", path[2:], lambda j, i, n: "cream" if i in (4, 5) else "emerald_dark" if j < 5 or j > n - 9 else "glow_ember" if j % 7 < 3 and i in (0, 1, 6) else "ember", 7, 2, up=(0, 0, 1), jitter=0)

    def pattern(r, q):
        # Black diamonds with a golden heart on emerald.
        d = abs(r % 14 - 7) + 2 * abs(q - (1.5 if r % 2 == 0 else 2))
        if d < 3.2:
            return "obsidian" if d > 1.2 else "gold_lit"
        if d < 4.6:
            return "gold"
        return "emerald_lit" if q > 2 and (r + q) % 2 else ("emerald", "emerald_dark")[(r + q) % 2]
    k.scales("Body", path[2:], 57, 4, -55, 108, pattern, lift=.045)
    for j in (-4, -3, -2):
        a = V(path[j][:3])
        k.ring("Body", a, V(path[j + 1][:3]) - a, path[j][3] + .04, .05, "gold", 7, 3)
    tip = V(path[-1][:3])
    for sx, h in ((-.2, .4), (.04, .62), (.26, .38)):
        k.leaf("Body", tip, tip + V((sx, 0, h)), .09, (0, 1, 0), ("gold_lit", "gold", "gold_dark"), .06)


def dress(k):
    # Bell skirt of ordered scales with a gold hem, under a peplum of obsidian blades.
    bell = [(0, 0, 2.86, 1.86), (0, 0, 3.25, 1.52), (0, 0, 3.75, 1.26), (0, 0, 4.25, 1.02), (0, 0, 4.7, .76)]
    rings = [(z, r, r * .86, "emerald_deep") for _, _, z, r in bell[::-1]]
    k.drape("Body", rings + [(2.72, 2.02, 1.74, "gold", 0, 0, .04)], 16, 8, ("wine_dark", .3))

    def dress_scale(r, q):
        if r == 0:
            return "gold_lit"
        d = abs(r - 3) + abs(q - (6 if r % 2 else 5.5)) * 1.4
        return "emerald_lit" if d < 2.4 else ("emerald", "emerald_dark")[(r + (q if r % 2 else 0)) % 2]
    k.scales("Body", bell, 7, 12, 140, 400, dress_scale, .03, 3, stop=.78, flat=.86, shrink=.96, peak=1.05)
    for i in range(9):
        a = 90 + (i - 4) * 29
        if i == 4:
            continue
        p = around((0, 0), .86, .74, a, 4.52)
        q = around((0, 0), 1.42 + .06 * (i % 2), 1.24 + .06 * (i % 2), a, 3.62 - .16 * (i % 2))
        k.leaf("Body", p, q, .30, V((p.x, p.y * 1.2, .5)), ("obsidian_edge", "obsidian_lit", "gold"), .13, belly=.58)
        k.drop("Body", q + V((0, 0, -.02)), (.14, .14, .2), "gold_lit")
    # Long obsidian and gold front panel.
    k.slab("Body", [(-.32, .84, 4.45), (.32, .84, 4.45), (.44, 1.42, 3.35), (0, 1.72, 2.62), (-.44, 1.42, 3.35)], .12, "obsidian_lit", "gold", bulge=.10)
    k.jewel("Body", (0, 1.24, 3.95), (0, 1, .45), .19, "glow_ember", "gold_lit", n=6, tall=1.35)


def torso(k):
    rings = [(4.42, .92, .74, "obsidian"), (4.62, .80, .64, "obsidian"), (4.95, .66, .53, "obsidian_lit"), (5.3, .72, .57, "obsidian"),
             (5.62, .88, .70, "obsidian_lit"), (5.92, .98, .76, "obsidian"), (6.2, .98, .66, "obsidian_lit"), (6.42, .78, .5, "obsidian"),
             (6.58, .42, .38, "gold")]
    k.drape("Body", rings, 14)
    # Belt with a serpent clasp.
    k.ring("Body", (0, 0, 4.66), (0, 0, 1), .80, .085, "gold", 16, 4, squash=.8)
    k.jewel("Body", (0, .72, 4.62), (0, 1, 0), .22, "glow_ember", "gold_lit", n=6)
    # Filigree of the cuirass.
    def chest(x, z):
        rx = .66 + .32 * max(0, min(1, (z - 4.95) / .97))
        rf = .53 + .23 * max(0, min(1, (z - 4.95) / .97)) - .3 * max(0, z - 6.05)
        return rf * max(.05, 1 - (x / rx) ** 2) ** .5
    for line in ([(.05, 5.0, .03), (.3, 5.25, .04), (.52, 5.55, .045), (.66, 5.9, .035), (.6, 6.2, .02)],
                 [(.03, 5.35, .02), (.2, 5.5, .035), (.34, 5.75, .035), (.28, 6.02, .02)]):
        k.stroke("Body", line, chest, .05, "gold", True, .1)
    k.stroke("Body", [(0, 4.85, .03), (0, 5.2, .045), (0, 5.6, .03)], chest, .05, "gold_lit")
    k.jewel("Body", (0, .75, 5.88), (0, 1, .1), .17, "glow_ember", "gold_lit", n=6, tall=1.3)
    # Gorget and neck.
    k.rope("Body", [(0, -.02, 6.45, .36), (0, .0, 6.75, .27), (0, .04, 7.0, .25), (0, .06, 7.35, .30)], "skin_shade", 10, 1)
    k.ring("Body", (0, 0, 6.62), (0, .1, 1), .37, .08, "gold_lit", 12, 4)
    k.ring("Body", (0, .02, 6.84), (0, .1, 1), .28, .05, "gold", 12, 3)
    for i in range(7):
        a = 90 + (i - 3) * 24
        p = around((0, 0), .46, .44, a, 6.56)
        q = around((0, 0), .80, .72, a, 6.18 - .07 * (3 - abs(i - 3)))
        k.leaf("Body", p, q, .13, V((p.x, p.y, .5)), ("gold_lit", "gold", "gold_dark"), .07)
    # Layered shoulder guards.
    for i, (x, z, w) in enumerate(((1.02, 6.34, .42), (1.20, 6.06, .37))):
        for f, y in ((.24, 28), (-.24, -28)):
            k.leaf("Body", (x - .30, f * .8, z + .12), (x + .28, f * 1.5, z - .2), w, (.55, f, 1), ("obsidian_edge", "obsidian_lit", "gold"), .13, True)
        k.leaf("Body", (x - .34, 0, z + .16), (x + .36, 0, z - .12), w, (.5, 0, 1), ("gold_lit", "gold", "gold_dark") if i == 0 else ("obsidian_edge", "obsidian_lit", "gold"), .15, True)
    # Mantle down the back.
    grid = []
    for u in range(9):
        t = u / 8 * 2 - 1
        row = []
        for v in range(6):
            s = v / 5
            wide = mix(.95, 1.75, s ** .8)
            fold = .10 * s * cos(u * pi)
            row.append((t * wide, -.52 - .1 * (1 - t * t) - s * 1.15 - fold + .28 * t * t * (1 - s * .3), mix(6.4, 2.75, s) + .12 * t * t * s))
        grid.append(row)
    k.sheet("Body", grid, .09, lambda i, j, front: "gold" if i < 0 or j == 4 else ("wine", "wine_lit")[i % 2] if front else ("wine_dark", "wine")[i % 2])

    k.jewel("Body", (0, -1.02, 5.55), (0, -1, .25), .3, "glow_ember", "gold_lit", n=6, tall=1.4)
    for sg in (1, -1):
        k.leaf("Body", (sg * .2, -1.02, 5.6), (sg * .78, -.92, 6.1), .13, (0, -1, .2), ("gold_lit", "gold", "gold_dark"), .06)
        k.leaf("Body", (sg * .2, -1.05, 5.45), (sg * .86, -1.04, 5.42), .13, (0, -1, .2), ("gold_lit", "gold", "gold_dark"), .06)
        k.leaf("Body", (sg * .16, -1.10, 5.3), (sg * .56, -1.20, 4.82), .13, (0, -1, .2), ("gold_lit", "gold", "gold_dark"), .06)
    k.leaf("Body", (0, -1.12, 5.2), (0, -1.38, 4.4), .16, (0, -1, .2), ("gold_lit", "gold", "gold_dark"), .06)


def arms(k):
    def arm(pts, sg):
        s, e, w = pts
        k.rope("Body", [(*s, .27), (*[mix(a, c, .5) for a, c in zip(s, e)], .245), (*e, .19)], "emerald_dark", 6, 2)
        k.scales("Body", [(*s, .28), (*[mix(a, c, .5) for a, c in zip(s, e)], .255), (*e, .20)], 5, 5, -100, 190, lambda r, q: ("emerald", "emerald_lit")[(r + q) % 2], .02, 2, (0, 1, 0))
        k.rope("Body", [(*e, .19), (*[mix(a, c, .45) for a, c in zip(e, w)], .175), (*w, .115)], "skin", 7, 2)
        d = (V(w) - V(e))
        for t, r in ((.06, .22), (.9, .155)):
            k.ring("Body", V(e) + d * t, d, r, .05, "gold_lit", 8, 3)
        return d
    d = arm(((1.02, .0, 6.12), (2.02, .22, 5.45), (2.72, .72, 6.35)), 1)
    k.hand("Body", (2.72, .72, 6.35), d + V((.0, -.1, .5)), (-.5, .8, .2), .78, "skin", curl=(.15, .25, .4, .55), thumb=1, nail="gold")
    d = arm(((-1.02, .0, 6.12), (-1.85, -.05, 5.22), (-2.36, .85, 4.95)), -1)
    k.hand("Body", (-2.36, .85, 4.95), d + V((-.1, .2, .1)), (.1, .1, 1), .78, "skin", curl=(.1, .2, .35, .5), thumb=1, nail="gold")


def head(k):
    F = FACE
    def paint(x, y, front):
        u = abs(x)
        if not front:
            return "skin_shade"
        if u < .13 and -.32 < y < .2 or u < .5 and .3 < y or .4 < u < .75 and -.3 < y < -.16 or u < .16 and y < -.8:
            return "skin_lit"
        if u > .72 and y < -.1 or y < -.93 or .1 < u < .26 and -.3 < y < .02 or u < .2 and -.45 < y < -.32:
            return "skin_shade"
        return "skin"
    k.head("Body", F, "skin", slot_at=paint, rows=F.rows[:-2], back=5)
    s = F.at
    p = F.pts
    # Cheek and temple scales.
    for x, y, r in ((.80, -.12, .07), (.69, -.24, .06), (.83, -.29, .055)):
        k.decal("Body", p([(x - r, y), (x, y - r), (x + r, y), (x, y + r)]), s, .03, "emerald_lit", True, .08, .02)
    # Eye: shadow, ink rim with a winged corner, luminous iris, slit pupil and highlight.
    k.decal("Body", p([(.12, -.02), (.2, .15), (.38, .25), (.60, .26), (.84, .22), (.78, .06), (.66, -.09), (.44, -.15), (.24, -.13)]), s, .025, "shadow", True)
    k.decal("Body", p([(.14, -.02), (.22, .11), (.38, .19), (.58, .18), (.80, .17), (.72, .03), (.62, -.08), (.44, -.12), (.26, -.10)]), s, .05, "ink", True)
    k.decal("Body", p([(.19, -.02), (.25, .065), (.38, .125), (.54, .115), (.66, .06), (.60, -.04), (.45, -.085), (.29, -.075)]), s, .075, "glow_eye", True)
    k.decal("Body", p([(.36, .02), (.405, .125), (.45, .125), (.49, .02), (.45, -.08), (.405, -.08)]), s, .10, "ink", True)
    k.decal("Body", p([(.31, .05), (.35, .10), (.39, .06), (.35, .02)]), s, .12, "white", True)
    k.stroke("Body", [(*p([(.10, .27)])[0], .02), (*p([(.34, .37)])[0], .05), (*p([(.60, .40)])[0], .045), (*p([(.86, .32)])[0], .012)], s, .05, "emerald_deep", True)
    # Nose wings and full lips.
    k.decal("Body", p([(.05, -.315), (.10, -.30), (.09, -.335), (.05, -.345)]), s, .02, "skin_shade", True)
    k.decal("Body", p([(0, -.50), (.07, -.475), (.17, -.505), (.29, -.56), (.15, -.575), (0, -.57), (-.15, -.575), (-.29, -.56), (-.17, -.505), (-.07, -.475)]), s, .05, "lip", depth=.1)
    k.decal("Body", p([(.27, -.565), (.14, -.585), (0, -.58), (-.14, -.585), (-.27, -.565), (-.16, -.655), (0, -.685), (.16, -.655)]), s, .055, "lip_lit", depth=.1, dome=.02)
    k.stroke("Body", [(*p([(-.27, -.565)])[0], .008), (*p([(0, -.577)])[0], .014), (*p([(.27, -.565)])[0], .008)], s, .07, "ink")
    # Diadem.
    band = []
    for i in range(13):
        t = i / 12 * 2 - 1
        x = .985 * sin(t * pi / 2)
        z = F.c.z + (.50 + .06 * cos(t * pi / 2)) * F.h
        band.append((x * F.width(.5), F.at(x * F.width(.5), z) + .05, z, .075))
    k.rope("Body", band, "gold", 6, 1, up=(0, 0, 1))
    k.rope("Body", [(x * 1.02, f + .05, z + .11, .04) for x, f, z, r in band], "gold_lit", 3, 1, up=(0, 0, 1))
    for i, h in ((6, 1.0), (4, .66), (8, .66), (2, .46), (10, .46)):
        x, f, z, _ = band[i]
        n = V((x, f * 1.1, .15))
        k.leaf("Body", (x, f + .02, z), (x * 1.12, f + .10, z + h), .15 if i != 6 else .2, n, ("gold_lit", "gold", "gold_dark"), .09)
    x, f, z, _ = band[6]
    k.jewel("Body", (0, f + .1, z + .16), (0, 1, .1), .15, "glow_ember", "gold_lit", n=8, tall=1.5)
    k.drop("Body", (0, f + .10, z - .16), (.13, .1, .22), "glow_ember")
    for i in (4, 8):
        x, f, z, _ = band[i]
        k.jewel("Body", (x, f + .06, z + .04), (x, f, 0), .09, "emerald_lit", "gold_lit", n=6)
    # Scaled scalp and earrings.
    k.cap("Body", (0, -.1, 8.62), .87, (0, -.5, 1), 100, "emerald_deep", n=10, k=4)
    for row, (e, count) in enumerate(((30, 4),)):
        for i in range(count):
            a = -90 + (i - (count - 1) / 2) * 40
            p, n = on_ball(((0, -.1, 8.62), (.87, .87, .87)), a, e)
            q, _ = on_ball(((0, -.1, 8.62), (.95, .95, .95)), a, e - 50)
            k.leaf("Body", p, q, .36, n, ("emerald", "emerald_dark", "gold_dark"), .08, belly=.6)
    k.drop("Body", (.86, .08, 7.62), (.13, .13, .34), "gold_lit", True)
    k.drop("Body", (.86, .08, 7.36), (.12, .12, .2), "glow_ember", True)


def hair(k):
    """Seven locks a side, each shaped by hand: root, bends, tip. The right side leans a little differently."""
    locks = (
        (((.20, .02, 9.35), (.38, .06, 9.95), (.24, .16, 10.45), (.44, .62, 10.85)), .20, 0, 1.0, (.04, 0, -.22)),
        (((.42, .0, 9.25), (.92, .05, 9.70), (.98, .08, 10.25), (1.44, .50, 10.45)), .20, 1, .96, (-.02, .05, .25)),
        (((.66, .0, 9.05), (1.28, -.05, 9.22), (1.66, .02, 9.66), (2.18, .46, 9.52)), .20, 0, .96, (.05, .1, -.2)),
        (((.80, .0, 8.75), (1.42, -.12, 8.66), (1.80, -.02, 8.92), (2.26, .46, 8.62)), .19, 2, .9, (-.12, .1, .16)),
        (((.80, -.05, 8.4), (1.28, -.20, 8.0), (1.62, .04, 7.7), (1.80, .56, 7.92)), .18, 1, .86, (.06, .0, -.12)),
        (((.45, -.62, 8.9), (1.15, -1.0, 8.8), (1.62, -1.12, 8.1), (2.12, -.80, 7.62)), .20, 0, .9, (-.1, 0, -.25)),
        (((.35, -.75, 8.6), (.66, -1.15, 7.7), (.48, -1.2, 6.8), (.95, -1.42, 6.05)), .22, 2, .95, (.05, 0, .3)),
    )
    # spine, flank, belly side, belly, band
    tones = (("emerald_dark", "emerald", "emerald_lit", "cream", "gold"), ("obsidian", "obsidian_lit", "obsidian_edge", "gold_dark", "gold_lit"),
             ("emerald", "emerald_lit", "jade", "cream", "gold"))
    for side, bone in ((1, "Wing_L"), (-1, "Wing_R")):
        for pts, r, tone, size, lean in locks:
            spine, flank, low, belly, band = tones[tone]

            def skin(j, i, m):
                if i == 4:
                    return belly
                if j % 3 == 1:
                    return band if i in (0, 1, 2) else low
                return spine if i == 1 else flank if i in (0, 2) else low
            flow = []
            for n, (p, q) in enumerate(zip(pts, (1.15, 1, .82, .58))):
                e = n / 3 if side < 0 else 0
                flow.append(((p[0] + lean[0] * e) * side, p[1] + lean[1] * e, p[2] + lean[2] * e, r * q * 1.14))
            k.snake(bone, flow, skin, (flank, belly, spine), "glow_eye", size=size, per=3)


def ruins(k):
    """Things that met her gaze: a fluted column, a champion's round shield and rubble."""
    k.lathe("Body", (2.75, 2.1, 0), ((0, .66), (.16, .66, "stone_dark"), (.2, .5, "stone_dark"), (.95, .47, "stone"), (1.0, .58, "stone_lit"), (1.14, .58, "stone_lit")), "stone", 8)
    k.horn("Body", (2.9, 2.2, 1.1), (2.98, 2.24, 1.42), .5, "stone", .2, 5)
    n = V((-.25, .75, .62))
    c = V((-.95, 3.45, .50))
    k.lathe("Body", c, ((-.05, .62), (.05, .62, "stone_dark"), (.09, .52, "stone_lit"), (.07, .42, "stone_dark"), (.16, .30, "stone_lit"), (.24, .08, "stone")), "stone", 10, axis=n)
    for x, f, z, s in ((3.35, 1.25, .14, .26), (-.1, 3.62, .08, .16), (1.95, 3.0, .12, .22)):
        k.ball("Body", (x, f, z), (s, s * .8, s * .7), "stone_dark" if s < .2 else "stone", n=5, k=3)
