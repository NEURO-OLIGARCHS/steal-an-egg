"""Marionyx, Secret of the Plush World: a haunted harlequin marionette that still hangs from its control cross."""
from math import cos, pi, sin

from creatures._secret_kit import Face, Sculpt, V, around, mix
from generators.blocks import P


PALETTE = {
    "ivory": "fff3e6", "ivory_shade": "e6d2cb", "plum": "4a2168", "plum_lit": "713a98", "plum_dark": "2c1346",
    "rose": "e8477c", "rose_lit": "ff7ea4", "rose_dark": "a82560", "mint": "7fe3cf", "mint_dark": "3aa79f",
    "gold": "e9ab3c", "gold_lit": "ffdb82", "gold_dark": "a56c24", "wood": "9a5a38", "wood_lit": "c98450", "wood_dark": "5f3223",
    "ink": "170d24", "white": "ffffff", "thread": "f7e9ff", "lip": "c22358", "glow_eye": "ffe58a", "glow_tear": "8ff7ff",
}

PIVOTS = {"Leg_F_L": P(.50, .02, 3.15), "Leg_F_R": P(-.50, .02, 3.15)}
FACE = Face((0, .10, 7.05), .92, .86, .80, .98, nose=.20, socket=.05, cheek=.10, eye=(.42, .08), nose_y=(.05, -.22), nose_w=.12, muzzle=.06, chin=.10,
            wide=((-1, .20), (-.93, .36), (-.8, .55), (-.6, .76), (-.3, .93), (0, .99), (.3, 1), (.6, .93), (.84, .66), (.96, .34), (1, .1)))
HAND_L, HAND_R = V((2.42, .95, 6.35)), V((-2.45, .75, 4.55))
CROSS = V((0, .15, 10.35))


def build(b):
    k = Sculpt(b)
    legs(k)
    suit(k)
    ruff(k)
    arms(k)
    head(k)
    k.section("Crest", cap)
    control(k)


def bell(k, bone, c, r, pair=False):
    c = V(c)
    k.ball(bone, c, (r, r, r * 1.05), "gold", pair, 8, 6, ("gold_dark", .35))
    k.ring(bone, c + V((0, 0, -.05 * r)), (0, 0, 1), r * 1.0, r * .16, "gold_lit", 9, 3, pair)
    k.box(bone, c + V((0, r * .85, -r * .50)), (r * .22, r * .4, r * .6), "ink", 0, pair=pair)


def legs(k):
    # One stocking is striped, the other quartered. The mirrored section only shares its construction.
    for sg, bone in ((1, "Leg_F_L"), (-1, "Leg_F_R")):
        a, c = (("rose", "ivory"), ("plum", "mint"))[sg < 0]
        k.rope(bone, [(sg * .50, .02, 3.3, .26), (sg * .58, .08, 2.75, .24), (sg * .62, .14, 2.2, .20)], [a, c, a, c, a, c], 8, 3)
        k.bead(bone, (sg * .63, .16, 2.02), .23, "wood_lit", n=8, k=5)
        k.ring(bone, (sg * .63, .16, 2.02), (1, 0, 0), .235, .045, "gold", 9, 3)
        k.rope(bone, [(sg * .64, .14, 1.86, .20), (sg * .72, .06, 1.2, .19), (sg * .78, .02, .62, .15)], [c, a, c, a, c, a], 8, 3)
        k.bead(bone, (sg * .79, .02, .48), .17, "wood_lit", n=7, k=4)
        # Curled shoe with a bell at the toe.
        k.rope(bone, [(sg * .80, -.34, .28, .22), (sg * .82, .08, .27, .29), (sg * .90, .62, .24, .24), (sg * 1.0, 1.12, .34, .15), (sg * 1.06, 1.38, .66, .09), (sg * 1.04, 1.24, .92, .04)],
               [a if sg > 0 else "plum_lit"] * 5 + ["gold"] * 5, 8, 2)
        bell(k, bone, (sg * 1.03, 1.18, .98), .15)
        for i in range(6):
            q = i * pi / 3
            p = V((sg * .79 + .20 * cos(q), .02 + .20 * sin(q), .66))
            k.leaf(bone, p, p + V((.24 * cos(q), .24 * sin(q), -.26)), .13, (cos(q), sin(q), .7), ("gold_lit", "gold", "gold_dark"), .05)


def suit(k):
    # Harlequin diamonds: rose and ivory on one half, plum and mint on the other.
    body = [(0, 0, 3.05, .84), (0, 0, 3.55, 1.02), (0, 0, 4.1, .86), (0, 0, 4.5, .66), (0, 0, 5.1, .80), (0, 0, 5.65, .94), (0, 0, 6.0, .78)]
    k.drape("Body", [(z, r * .97, r * .80, "plum_dark") for _, _, z, r in body], 14)
    n = 12

    def tile(r, q):
        # Column 9 of 12 looks forward; columns after it belong to the left half.
        x = cos((q + (0 if r % 2 else .5)) * 2 * pi / n)
        if abs(x) < .1:
            return "gold_lit" if r % 2 == 0 else "ivory"
        pair = ("rose", "ivory") if x > 0 else ("plum_lit", "mint")
        return pair[(r // 1 + q) % 2]
    k.scales("Body", body, 9, n, 0, 360, tile, .02, 4, shrink=.97, flat=.83, peak=1.04)
    k.ring("Body", (0, 0, 4.48), (0, 0, 1), .70, .10, "gold", 16, 4, squash=.83)
    k.jewel("Body", (0, .60, 4.48), (0, 1, 0), .19, "glow_tear", "gold_lit", n=6)
    # Pointed peplum, alternating halves, each point ends in a bell.
    for i in range(10):
        a = i * 36 + 18
        p, q = around((0, 0), .74, .62, a, 4.40), around((0, 0), 1.42, 1.25, a, 3.50)
        left = p.x > 0
        tone = (("rose_lit", "rose", "rose_dark"), ("ivory", "ivory_shade", "rose_dark"))[i % 2] if left else (("plum_lit", "plum", "plum_dark"), ("mint", "mint_dark", "plum_dark"))[i % 2]
        k.leaf("Body", p, q, .29, V((p.x, p.y, .5)), tone, .1, belly=.55)
        k.drop("Body", q + V((0, 0, -.04)), (.17, .17, .20), "gold_lit")
    # Three pompom buttons.
    for i, z in enumerate((5.78, 5.38, 4.98)):
        k.bead("Body", (0, .74 - .04 * abs(i - .5), z), (.16, .13, .16), "gold_lit" if i % 2 else "rose_lit", n=7, k=5)


def ruff(k):
    # Two starched layers of pleats.
    for z, r, h, tone, turn in ((6.02, 1.52, -.12, ("rose", "rose_lit"), .5), (6.20, 1.28, .10, ("ivory", "ivory_shade"), 0)):
        n = 26
        inner = [V((.42 * cos(2 * pi * (i + turn) / n), .02 + .40 * sin(2 * pi * (i + turn) / n), z + .06)) for i in range(n)]
        outer = [V((r * (1 + .03 * (-1) ** i) * cos(2 * pi * (i + turn) / n), .02 + r * .90 * sin(2 * pi * (i + turn) / n), z + h + .13 * (-1) ** i)) for i in range(n)]
        vs = inner + outer + [p - V((0, 0, .10)) for p in inner] + [p - V((0, 0, .06)) for p in outer]
        fs, cs, look = [], [], []
        for i in range(n):
            j = (i + 1) % n
            fs += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
            cs += [tone[i % 2], tone[1], "gold_lit"]
            m = outer[i] + outer[j]
            look += [V((0, 0, 1)), V((0, 0, -1)), V((m.x, m.y, 0))]
        k._faced("Body", vs, fs, cs, look)


def arms(k):
    for s, e, w, a, c, aim, palm, curl in (((.92, 0, 5.72), V((1.95, .10, 5.42)), HAND_L, "rose", "ivory", (.25, .15, 1), (-.4, 1, .1), (.1, .2, .45, .7)),
                                           ((-.92, 0, 5.72), V((-1.80, -.05, 5.10)), HAND_R, "plum_lit", "mint", (-.75, .55, -.35), (.1, .6, .9), (.1, .15, .3, .5))):
        s = V(s)
        k.ball("Body", s + V((.12 if s.x > 0 else -.12, 0, .02)), (.42, .42, .40), a, n=9, k=6)
        for i in range(5):
            q = i * 2 * pi / 5
            d = (e - s).normalized()
            k.leaf("Body", s + d * .24 + V((0, .26 * cos(q), .26 * sin(q))), s + d * .62 + V((0, .34 * cos(q), .34 * sin(q))), .20, V((0, cos(q), sin(q))) + d * .2, ("gold_lit", "gold", "gold_dark"), .06, belly=.4)
        k.rope("Body", [(*(s.lerp(e, .3)), .19), (*(s.lerp(e, .86)), .17)], c, 8, 1)
        k.bead("Body", e, .20, "wood_lit", n=8, k=5)
        d = w - e
        k.ring("Body", e, d, .205, .045, "gold", 9, 3)
        k.rope("Body", [(*(e + d * .14), .17), (*(e + d * .5), .20), (*(e + d * .72), .25)], [a, c, a, c], 8, 2)
        # Bell cuff.
        k.form("Body", e + d * .62, d, (0, 0, 1) if abs(d.normalized().z) < .8 else (0, 1, 0), [(0, .20, .20, .20, a), (.18, .30, .30, .30, c), (.36, .44, .44, .44, a), (.42, .46, .46, .46, "gold_lit")], 9, inner=("plum_dark", .18, .7))
        k.rope("Body", [(*(e + d * .76), .12), (*w, .12)], "wood", 6, 1)
        k.bead("Body", w, .15, "wood_lit", n=7, k=4)
        k.hand("Body", w + V(aim).normalized() * .04, aim, palm, .84, "ivory", curl=curl, thumb=1, nail="wood_lit", spread=.38)


def head(k):
    F = FACE
    s, p = F.at, F.pts
    k.rope("Body", [(0, .0, 5.9, .24), (0, .02, 6.35, .22)], "wood_lit", 8, 1)

    def paint(x, y, front):
        u = abs(x)
        if x > 0:
            return "ivory" if front and not (u > .76 and y < -.2) else "ivory_shade"
        return "plum" if front and not (u > .76 and y < -.2) else "plum_dark"
    k.head("Body", F, "ivory", slot_at=paint, rows=F.rows[:-2], back=5)
    # A gold seam joins the two halves of the porcelain mask.
    k.stroke("Body", [(0, p([(0, y)])[0][1], .022) for y in (.62, .42, .22, .05, -.12, -.24)], s, .05, "gold_lit")
    k.stroke("Body", [(0, p([(0, y)])[0][1], .022) for y in (-.34, -.42)], s, .05, "gold_lit")
    # Left eye: painted star burst. Right eye: a hollow with a lamp inside.
    k.decal("Body", p([(.40, .52), (.48, .22), (.80, .10), (.50, -.06), (.42, -.42), (.33, -.06), (.08, .08), (.32, .22)]), s, .03, "rose", depth=.1)
    for sg in (1, -1):
        k.decal("Body", [(sg * x, z) for x, z in p([(.17, .06), (.24, .19), (.42, .24), (.60, .19), (.67, .06), (.60, -.07), (.42, -.12), (.24, -.07)])], s, .06, "ink", depth=.12)
    k.decal("Body", p([(.22, .06), (.28, .15), (.42, .19), (.56, .15), (.62, .06), (.56, -.03), (.42, -.07), (.28, -.03)]), s, .09, "white")
    k.decal("Body", p([(.33, .06), (.36, .125), (.44, .15), (.52, .125), (.55, .06), (.52, -.005), (.44, -.03), (.36, -.005)]), s, .115, "mint_dark")
    k.decal("Body", p([(.395, .06), (.44, .12), (.485, .06), (.44, .0)]), s, .135, "ink")
    k.decal("Body", p([(.35, .11), (.39, .15), (.43, .115), (.39, .075)]), s, .15, "white")
    k.decal("Body", p([(-.33, .06), (-.42, .15), (-.51, .06), (-.42, -.03)]), s, .10, "glow_eye", dome=.04)
    # Crying diamonds under the dark eye, a fine brow above each.
    for y, r in ((-.22, .075), (-.38, .055)):
        k.decal("Body", p([(-.42 - r * .7, y), (-.42, y - r), (-.42 + r * .7, y), (-.42, y + r)]), s, .04, "glow_tear", dome=.03)
    k.stroke("Body", [(*p([(.20, .40)])[0], .015), (*p([(.42, .56)])[0], .035), (*p([(.70, .46)])[0], .008)], s, .05, "ink")
    k.stroke("Body", [(*p([(-.14, .32)])[0], .035), (*p([(-.44, .42)])[0], .05), (*p([(-.78, .50)])[0], .01)], s, .05, "gold_lit")
    # Wide stitched smile and rouged cheeks.
    smile = [(-.62, -.36), (-.40, -.52), (-.16, -.60), (.0, -.615), (.16, -.60), (.40, -.52), (.62, -.36)]
    k.stroke("Body", [(*p([q])[0], .012 + .026 * (3 - abs(i - 3)) / 3) for i, q in enumerate(smile)], s, .06, "lip")
    for x, y in ((-.50, -.45), (-.28, -.565), (-.09, -.61), (.09, -.61), (.28, -.565), (.50, -.45)):
        a, c = p([(x, y + .065)])[0], p([(x * 1.02, y - .065)])[0]
        k.stroke("Body", [(*a, .013), (*c, .013)], s, .085, "gold_lit" if x < 0 else "ink")
    k.decal("Body", p([(.58 + .11 * cos(i * pi / 3), -.24 + .10 * sin(i * pi / 3)) for i in range(6)]), s, .035, "rose_lit")
    k.decal("Body", p([(-.10, -.505), (0, -.47), (.10, -.505), (.06, -.55), (-.06, -.55)]), s, .05, "lip", depth=.1)
    for sg in (1, -1):
        k.bead("Body", (sg * .94, .02, 6.95), (.12, .16, .2), "gold", n=7, k=4)


def cap(k):
    # Three horned fool's cap.
    k.cap("Body", (0, .0, 7.32), 1.02, (0, -.35, 1), 88, "plum", n=14, k=4)
    band = []
    for i in range(15):
        a = i * 2 * pi / 14
        band.append((1.0 * cos(a), -.03 + .97 * sin(a), 7.74 + .06 * sin(a), .10))
    k.rope("Body", band, ["gold", "gold_lit"], 5, 1, up=(0, 0, 1))
    for i in range(9):
        a = (90 + (i - 4) * 24) * pi / 180
        q = V((.98 * cos(a), -.03 + .97 * sin(a), 7.76))
        k.leaf("Body", q, q + V((.05 * cos(a), .10 * sin(a), -.20)), .14, (cos(a), sin(a), .1), ("rose_lit", "rose", "rose_dark") if cos(a) > .05 else ("mint", "mint_dark", "plum_dark"), .06, belly=.4)
    for pts, a, c in (([(.42, .0, 7.85, .60), (1.05, .05, 8.55, .46), (1.72, .12, 8.62, .30), (2.12, .20, 8.05, .17), (2.14, .24, 7.62, .06)], "rose", "ivory"),
                      ([(-.42, .0, 7.85, .60), (-1.05, .05, 8.55, .46), (-1.72, .12, 8.62, .30), (-2.12, .20, 8.05, .17), (-2.14, .24, 7.62, .06)], "plum_lit", "mint"),
                      ([(0, -.25, 7.95, .62), (0, -.55, 8.85, .48), (.02, -1.15, 9.15, .32), (.04, -1.75, 8.75, .18), (.04, -1.95, 8.25, .06)], "gold", "rose")):
        k.rope("Body", pts, lambda j, i, n, a=a, c=c: a if (j // 2) % 2 == 0 else c, 9, 2)
        x, f, z, _ = pts[-1]
        bell(k, "Body", (x, f, z - .16), .21)


def control(k):
    """Control cross, threads and ribbon. It tilts as if a hand had just let go."""
    a, c = V((1.75, .18, .16)), V((-.10, 1.15, .06))
    for d, w, slot in ((a, .30, ("wood", "wood_lit", "wood")), (c, .28, ("wood_dark", "wood", "wood_dark"))):
        k.rope("Body", [(*(CROSS - d), .08), (*(CROSS - d * .92), .15), (*(CROSS - d * .3), .12), (*(CROSS + d * .3), .12), (*(CROSS + d * .92), .15), (*(CROSS + d), .08)], ["gold", "wood", "wood_lit", "wood", "gold"], 7, 1)
    k.ring("Body", CROSS, (0, 0, 1), .22, .07, "gold_lit", 10, 4)
    k.jewel("Body", CROSS + V((0, .16, .06)), (0, 1, .4), .15, "glow_tear", "gold_lit", n=6)
    k.rope("Body", [(*(CROSS + V((0, 0, .08))), .05), (*(CROSS + V((0, 0, .42))), .05)], "gold", 5, 1)
    k.ring("Body", CROSS + V((0, 0, .56)), (0, 1, 0), .16, .045, "gold", 9, 3)
    for p, q in ((CROSS + a * .92, HAND_L + V((.12, .10, .62))), (CROSS - a * .92, HAND_R + V((-.10, .12, .10))), (CROSS + c * .9, V((.62, .55, 7.62))), (CROSS - c * .9, V((-.62, -.50, 7.72))),
                 (CROSS + a * .5, V((1.02, 0, 6.08))), (CROSS - a * .5, V((-1.02, 0, 6.08)))):
        k.rope("Body", [(*p, .022), (*(p.lerp(q, .5) + V((.0, .02, -.03))), .022), (*q, .022)], "thread", 3, 1, jitter=0)
        k.drop("Body", q, (.12, .12, .12), "gold_lit")
    for sg, slot in ((1, ("rose_lit", "rose", "rose_dark")), (-1, ("mint", "mint_dark", "plum_dark"))):
        e = CROSS + a * .97 * sg
        k.plume("Body", e, e + V((sg * .34, .05, -.42)), e + V((sg * .12, .0, -1.0)), .13, (0, 1, 0), slot, thick=.05)
