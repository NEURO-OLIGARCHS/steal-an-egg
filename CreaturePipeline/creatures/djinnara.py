"""Djinnara, Secret of the Oasis: a proud desert spirit pouring out of an ornate lamp."""
from math import cos, pi, sin

from creatures._secret_kit import Face, Sculpt, V, around, mix, spline


PALETTE = {
    "skin": "b98be8", "skin_lit": "d3adf7", "skin_shade": "9468cc", "lip": "7a2668", "lip_lit": "b8478f",
    "ink": "1c1033", "white": "ffffff", "shadow": "4b2a8a", "brow": "3a1c66",
    "smoke_a": "ff9e5e", "smoke_b": "ff6f7d", "smoke_c": "d8559e", "smoke_d": "9a4cc0", "smoke_e": "6a45c4",
    "teal": "11a9a4", "teal_lit": "45d8c8", "teal_dark": "0b6c7c", "cream": "fff0cf", "cream_shade": "efcf98", "coral": "ff6d5a", "coral_dark": "c43d4c",
    "gold": "eba42e", "gold_lit": "ffd76a", "gold_dark": "a8621c", "bronze": "71401c", "ruby": "d8214f", "ruby_lit": "ff5f7d",
    "glow_wish": "fff0a0", "glow_mist": "ffb36b", "glow_eye": "ffe45c",
}

PIVOTS = {}
FACE = Face((0, .06, 7.55), .78, .78, .78, .98, nose=.17, socket=.08, cheek=.05, eye=(.44, .05), nose_y=(.14, -.30), nose_w=.11, muzzle=.055, chin=.07,
            wide=((-1, .18), (-.93, .30), (-.8, .48), (-.6, .70), (-.3, .89), (0, .97), (.3, 1), (.6, .93), (.84, .66), (.96, .34), (1, .1)))
TRAIL = [(.0, .0, 2.15, .34), (.42, .08, 2.55, .46), (.66, .0, 3.05, .58), (.22, -.12, 3.65, .70), (-.42, -.05, 4.25, .80), (-.16, .0, 5.0, .82), (0, 0, 5.65, .72)]


def build(b):
    k = Sculpt(b)
    lamp(k)
    smoke(k)
    # The figure is authored on its own and then lifted onto the smoke.
    start = k.mark()
    torso(k)
    arms(k)
    head(k)
    k.section("Crest", turban)
    k.shift(start, (0, 0, .62))
    k.shift(0, (0, 0, .62), "Crest")


def lamp(k):
    # Foot, boat shaped bowl, lid thrown open, curling spout and handle.
    k.lathe("Body", (0, 0, 0), ((0, 1.02), (.14, 1.02, "gold_dark"), (.22, .84, "gold_lit"), (.40, .46, "gold"), (.58, .40, "gold_dark"), (.66, .52, "gold_lit")), "gold", 12)
    rings = [(0, .50, .46, "gold_dark"), (.18, 1.12, .92, "gold"), (.46, 1.62, 1.22, "gold_lit"), (.74, 1.70, 1.28, "gold"), (.98, 1.42, 1.08, "gold_lit"), (1.16, .92, .78, "gold"), (1.24, .62, .58, "gold_dark"), (1.44, .60, .56, "gold_lit"), (1.52, .72, .66, "gold")]
    k.loft("Body", (0, 0, .62), rings, n=16)
    k.shell_cap("Body", (0, 0, 1.60), .56, (0, 0, 1), 88, "glow_mist", n=12, k=2)
    k.ring("Body", (0, 0, 1.32), (0, 0, 1), 1.73, .075, "gold_dark", 20, 4, squash=.755)
    k.rope("Body", [(1.35, 0, 1.28, .46), (2.05, .02, 1.22, .36), (2.60, .04, 1.55, .25), (2.92, .05, 2.05, .19), (3.28, .06, 2.36, .24)], ["gold", "gold_lit"], 9, 2)
    k.ring("Body", (3.30, .06, 2.38), (.75, 0, .7), .23, .07, "gold_dark", 9, 4)
    k.flame("Body", (3.36, .06, 2.36), .72, .34, ("glow_mist", "glow_wish"), (.10, .05), 5)
    k.rope("Body", [(-1.42, 0, 1.55, .15), (-2.05, 0, 2.05, .16), (-2.62, 0, 1.75, .15), (-2.50, 0, 1.12, .13), (-1.95, 0, .98, .11), (-1.45, 0, 1.18, .10)], ["gold", "gold_lit", "gold_dark"], 7, 2)
    k.leaf("Body", (-2.10, 0, 2.12), (-2.75, 0, 2.72), .18, (0, 1, 0), ("gold_lit", "gold", "gold_dark"), .14)
    # Jewelled frieze around the bowl and petals on the shoulder.
    for i in range(10):
        a = i * 32 + 36
        c = around((0, 0), 1.70, 1.28, a, 1.34)
        n = V((c.x / 2.6, c.y / 1.5, .1))
        if i % 2:
            k.drop("Body", c + n.normalized() * .06, (.20, .20, .30), "teal_lit")
        else:
            k.jewel("Body", c + n.normalized() * .02, n, .19, "ruby", "gold_lit", n=6, tall=1.15)
    for i in range(12):
        a = i * 30
        p, q = around((0, 0), 1.02, .84, a, 1.80), around((0, 0), 1.50, 1.15, a, 1.58)
        k.leaf("Body", p, q, .22, (p.x, p.y * 1.3, 1.6), ("teal_lit", "teal", "gold_dark"), .08, belly=.55)
    # The lid hangs back on its hinge.
    k.lathe("Body", (-.62, -.86, 2.42), ((0, .60), (.10, .62, "gold_lit"), (.24, .48, "gold"), (.40, .20, "gold_dark"), (.48, .14, "gold_lit"), (.60, .16, "gold_lit"), (.70, .03, "gold_lit")), "gold", 12, axis=(-.55, -.75, .55))


def smoke(k):
    tones = ("smoke_a", "smoke_b", "smoke_b", "smoke_c", "smoke_c", "smoke_d", "smoke_d", "smoke_e", "smoke_e")
    k.rope("Body", TRAIL, lambda j, i, n: tones[min(8, int(j / n * 9 + (.9 if (i + j) % 5 == 0 else 0)))], 11, 2)
    # Two ribbons of mist wind around the tail and curl off.
    fine = spline(TRAIL, 6)
    for start, slot, off in ((0, ("smoke_a", "glow_mist", "smoke_b", "smoke_c"), 0), (180, ("smoke_b", "smoke_c", "smoke_d", "smoke_e"), 3)):
        pts = []
        for i in range(0, 13):
            x, f, z, r = fine[min(len(fine) - 1, off + int(i * 2.4))]
            a = (start + i * 40) * pi / 180
            pts.append((x + (r + .10) * cos(a), f + (r + .10) * sin(a), z, .05 + .17 * sin(pi * min(1, (i + .6) / 12.5))))
        k.rope("Body", pts, lambda j, i, n, s=slot: s[min(3, j * 4 // n)], 6, 1)
    for x, f, z, r, sg, slot in ((-1.0, .40, 2.75, .40, -1, "smoke_a"), (1.20, -.10, 4.25, .38, 1, "smoke_c")):
        pts = [(x - sg * .85, f - .2, z - .32, .13)]
        for i in range(9):
            a = (-90 + i * 48) * pi / 180
            q = r * (1 - .075 * i)
            pts.append((x + sg * q * cos(a), f, z + q * sin(a), .17 * (1 - .085 * i)))
        k.rope("Body", pts, slot, 6, 1)


def torso(k):
    k.drape("Body", [(4.55, .92, .76, "coral"), (4.80, .84, .70, "coral"), (5.02, .72, .60, "teal_dark"), (5.4, .82, .66, "teal"), (5.75, 1.0, .74, "teal_dark"), (6.02, 1.02, .66, "teal"), (6.25, .74, .52, "teal_dark"), (6.52, .44, .42, "gold")], 14)
    # Knotted sash with streamers.
    k.ring("Body", (0, 0, 4.86), (0, .05, 1), .86, .14, "coral", 14, 5, squash=.84)
    k.ring("Body", (0, .01, 4.66), (0, -.05, 1), .92, .10, "cream", 14, 4, squash=.84)
    k.jewel("Body", (0, .80, 4.80), (0, 1, 0), .25, "ruby", "gold_lit", n=8)
    for sg, l in ((1, 1.5), (-1, 1.15)):
        k.plume("Body", (sg * .16, .86, 4.70), (sg * .42, 1.16, 4.05), (sg * .30, 1.02, 4.70 - l), .22, (0, 1, 0), ("coral", "coral_dark", "coral_dark"), thick=.07, tipslot="gold_lit")
    # Open embroidered waistcoat over a buttoned shirt.
    for sg in (1, -1):
        k.slab("Body", [(sg * .10, .70, 6.22), (sg * .66, .52, 6.28), (sg * 1.00, .32, 5.95), (sg * .92, .50, 5.35), (sg * .62, .66, 5.02), (sg * .34, .74, 5.10), (sg * .40, .80, 5.60)], .12, "cream", "gold", normal=(sg * .25, 1, 0), bulge=.03)
        k.drop("Body", (sg * .66, .74, 5.72), (.18, .12, .26), "ruby_lit")
        k.rope("Body", [(sg * .5, .82, 5.32, .03), (sg * .72, .70, 5.48, .03), (sg * .86, .60, 5.66, .03)], "teal", 4, 1)
    for i in range(3):
        k.drop("Body", (0, .74 - .02 * i, 5.98 - .26 * i), (.12, .1, .12), "gold_lit")
    # Collar necklace of coins.
    k.rope("Body", [(0, -.02, 6.35, .36), (0, .04, 6.65, .28), (0, .08, 7.0, .30)], "skin_shade", 9, 1)
    k.ring("Body", (0, .02, 6.56), (0, .1, 1), .43, .085, "gold_lit", 14, 4)
    for i in range(9):
        a = 90 + (i - 4) * 22
        p = around((0, 0), .66, .60, a, 6.30 - .05 * (4 - abs(i - 4)))
        k.drop("Body", p + V((0, .06, 0)), (.17, .10, .24), "gold_lit" if i % 2 else "gold")
    for sg in (1, -1):
        k.ball("Body", (sg * 1.10, 0, 5.98), (.46, .50, .44), "cream", n=9, k=6, low=("cream_shade", .4))
        k.ring("Body", (sg * 1.40, .10, 5.70), (sg * .75, .35, -.6), .33, .08, "gold", 10, 4)


def arms(k):
    """Folded arms: patient, amused and a little proud."""
    for sg, wz, wf in ((1, 5.42, 1.12), (-1, 5.16, 1.30)):
        s, e, w = (sg * 1.18, .02, 5.85), (sg * 1.52, .62, 5.05), (-sg * .30, wf, wz)
        k.rope("Body", [(*s, .32), (*[mix(a, c, .5) for a, c in zip(s, e)], .30), (*e, .25)], ["skin", "skin_lit", "skin", "skin"], 8, 2)
        k.rope("Body", [(*e, .25), (*[mix(a, c, .4) for a, c in zip(e, w)], .24), (*w, .15)], ["skin", "skin_lit", "skin", "skin_lit"], 8, 2)
        d = V(w) - V(e)
        k.rope("Body", [(*(V(e) + d * .52), .27), (*(V(e) + d * .84), .22)], ["gold"], 9, 1)
        for t, r in ((.50, .27), (.86, .215)):
            k.ring("Body", V(e) + d * t, d, r, .06, "gold_lit", 9, 3)
        k.jewel("Body", V(e) + d * .68 + V((0, .24, .05)), (0, 1, .1), .13, "ruby" if sg > 0 else "teal_lit", "gold_lit", n=6)
        k.hand("Body", w, d + V((0, -.25, .15)), (0, -1, -.1), .74, "skin_lit", curl=(.35, .35, .4, .5), thumb=-1 if sg > 0 else 1, nail="gold_lit", spread=.18)


def head(k):
    F = FACE
    s, p = F.at, F.pts

    def paint(x, y, front):
        u = abs(x)
        if not front or y < -.93 or .1 < u < .26 and -.3 < y < 0 or u < .2 and -.45 < y < -.32:
            return "skin_shade"
        return "skin_lit" if u < .13 and -.32 < y < .2 or u < .5 and .3 < y or .4 < u < .75 and -.32 < y < -.16 or u < .16 and y < -.8 else "skin"
    k.head("Body", F, "skin", slot_at=paint, rows=F.rows[:-2], back=5)
    k.decal("Body", p([(.12, -.02), (.2, .15), (.38, .25), (.62, .26), (.92, .30), (.80, .08), (.66, -.09), (.44, -.15), (.24, -.13)]), s, .025, "shadow", True)
    k.decal("Body", p([(.14, -.02), (.22, .12), (.38, .195), (.58, .19), (.88, .25), (.74, .04), (.62, -.08), (.44, -.12), (.26, -.10)]), s, .05, "ink", True)
    k.decal("Body", p([(.19, -.02), (.25, .08), (.38, .135), (.54, .125), (.68, .09), (.60, -.04), (.45, -.09), (.29, -.075)]), s, .075, "glow_eye", True)
    k.decal("Body", p([(.35, .025), (.38, .11), (.46, .11), (.49, .025), (.46, -.06), (.38, -.06)]), s, .10, "ink", True)
    k.decal("Body", p([(.31, .06), (.35, .11), (.39, .07), (.35, .03)]), s, .12, "white", True)
    # One brow rides higher than the other.
    for sg, lift in ((1, .05), (-1, -.01)):
        k.stroke("Body", [(sg * p([(x, y + lift * (x > .2))])[0][0], p([(x, y + lift * (x > .2))])[0][1], w) for x, y, w in ((.10, .27, .025), (.36, .385, .055), (.62, .40, .045), (.90, .34, .01))], s, .06, "brow")
    # A sly closed smile.
    k.decal("Body", p([(0, -.50), (.07, -.475), (.17, -.50), (.33, -.515), (.16, -.57), (0, -.575), (-.15, -.57), (-.28, -.54), (-.17, -.505), (-.07, -.475)]), s, .05, "lip", depth=.1)
    k.decal("Body", p([(.29, -.53), (.15, -.58), (0, -.585), (-.14, -.58), (-.25, -.55), (-.15, -.655), (0, -.68), (.17, -.645)]), s, .055, "lip_lit", depth=.1, dome=.02)
    k.drop("Body", (*[p([(0, .40)])[0][0]], F.c.y + .80, p([(0, .33)])[0][1]), (.13, .08, .20), "ruby_lit")
    for x, y in ((.70, -.10), (.60, -.20), (.80, -.20)):
        k.decal("Body", p([(x - .035, y), (x, y - .04), (x + .035, y), (x, y + .04)]), s, .03, "gold_lit", True, .08, .02)
    for sg in (1, -1):
        k.leaf("Body", (sg * .72, -.02, 7.52), (sg * 1.32, -.22, 7.98), .17, (sg * .3, 1, 0), ("skin_lit", "skin", "skin_shade"), .1, belly=.35)
        k.ring("Body", (sg * .92, .02, 7.02), (0, 1, .1), .22, .05, "gold_lit", 9, 3)
        k.drop("Body", (sg * .92, .04, 6.72), (.12, .1, .2), "teal_lit")


def turban(k):
    # Crossed wraps of cloth, each one a fat rope around the brow.
    k.ball("Body", (0, -.10, 8.55), (.98, .96, .80), "cream_shade", n=12, k=7)
    for tilt, z, rx, r, slot in ((.0, 8.18, .90, .25, "teal"), (.26, 8.42, .94, .25, "cream"), (-.26, 8.44, .93, .24, "teal_lit"), (.20, 8.78, .78, .24, "teal"), (-.18, 8.90, .70, .23, "cream"), (0, 9.14, .46, .22, "teal_lit")):
        k.ring("Body", (0, -.08, z), (tilt, .10, 1), rx, r, slot, 12, 4)
    k.lathe("Body", (0, -.12, 9.22), ((0, .34), (.14, .30, "gold"), (.24, .16, "gold_lit"), (.36, .20, "gold_lit"), (.62, .02, "gold_lit")), "gold", 8)
    # Brooch with a great ruby and a peacock spray.
    k.jewel("Body", (0, 1.04, 8.46), (0, 1, .15), .30, "ruby", "gold_lit", n=8, tall=1.25)
    k.star("Body", (0, .98, 8.46), (0, 1, .15), .52, "gold", .10, 8, .72)
    for i, (x, l) in enumerate(((-.55, 1.15), (0, 1.65), (.55, 1.2))):
        b0 = V((x * .25, .96, 8.80))
        k.plume("Body", b0, b0 + V((x * .55, .16, l * .55)), b0 + V((x * 1.1, -.12, l)), .22, (0, 1, .1), ("teal_lit", "teal", "teal_dark"), ("gold_lit", "smoke_d"), thick=.06, tipslot="coral")
    for sg in (1, -1):
        k.chain("Body", [(sg * .30, 1.04, 8.40), (sg * .62, .90, 8.18), (sg * .92, .50, 8.28)], .055, "gold_lit", 3)
    # Smoke hair escapes behind.
    for pts, slots in (([(.0, -.85, 8.6, .34), (.10, -1.35, 8.0, .42), (-.12, -1.45, 7.1, .40), (.16, -1.25, 6.2, .30), (-.10, -1.45, 5.5, .17), (.16, -1.75, 5.05, .02)], ("smoke_e", "smoke_d", "smoke_c", "smoke_b", "smoke_a")),
                       ([(.45, -.72, 8.4, .24), (.85, -1.10, 7.7, .28), (.70, -1.20, 6.8, .24), (1.0, -1.15, 6.1, .12), (.86, -1.35, 5.7, .02)], ("smoke_e", "smoke_d", "smoke_c", "smoke_b")),
                       ([(-.45, -.72, 8.4, .24), (-.85, -1.10, 7.7, .28), (-.72, -1.20, 6.7, .24), (-1.05, -1.15, 5.9, .12), (-.90, -1.4, 5.5, .02)], ("smoke_e", "smoke_d", "smoke_c", "smoke_b"))):
        k.rope("Body", pts, lambda j, i, n, s=slots: s[min(len(s) - 1, (j + (i % 2)) * len(s) // n)], 7, 2)
