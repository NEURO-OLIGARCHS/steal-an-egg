"""Gravelord, Secret of the Cursed Lands: a crowned lich in a tattered cloak, with a soul lantern and a moon scythe."""
from math import cos, pi, sin

from creatures._secret_kit import Face, Sculpt, V, around, mix


PALETTE = {
    "cloak": "3a2a5c", "cloak_lit": "553e82", "cloak_dark": "231839", "lining": "150e24", "robe": "2a3350", "robe_lit": "3d4a70",
    "bone": "efe4c8", "bone_lit": "fff8e2", "bone_shade": "bfae90", "void": "0d0a17", "ink": "0d0a17",
    "steel": "8f9ab0", "steel_lit": "cfd8e6", "steel_dark": "525b73", "iron": "2f3346",
    "wood": "4a3444", "wood_lit": "6d4d5c", "gold": "c79a4a", "gold_lit": "f0cf86", "sash": "7d2b57",
    "glow_soul": "62ffb0", "glow_core": "d6ffe6", "glow_deep": "1fd08d",
}

PIVOTS = {}
SKULL = Face((0, .42, 7.55), .66, .66, .60, .82, nose=.0, socket=.17, cheek=.10, eye=(.42, .06), muzzle=.10, chin=.05, brow=.09,
             wide=((-1, .34), (-.9, .46), (-.7, .56), (-.5, .60), (-.32, .80), (-.1, .92), (.1, .94), (.35, 1), (.6, .94), (.84, .68), (.96, .34), (1, .1)))


def build(b):
    k = Sculpt(b)
    cloak(k)
    chest(k)
    skull(k)
    k.section("Crest", hood)
    arms(k)
    scythe(k)
    lantern(k)
    souls(k)


def cloak(k):
    k.drape("Body", [(5.9, .70, .55, "robe"), (4.6, .72, .60, "robe_lit"), (3.5, 1.02, .90, "robe"), (2.6, 1.28, 1.12, "robe_lit", 0, 0, .06), (1.9, 1.42, 1.25, "robe", 0, 0, .10)], 18, 6, ("lining", .3))
    # Open cloak: a heavy sheet wraps the back and both sides.
    grid = []
    for u in range(19):
        a = (90 + 34 + (292 * u / 18)) * pi / 180
        row = []
        for v in range(7):
            s = v / 6
            fold = 1 + (.10 * s) * (1 if u % 2 else -1)
            r = mix(1.02, 2.25, s ** .85) * fold
            row.append((r * cos(a), r * .92 * sin(a) - .22 * s, mix(6.35, 1.95, s) + .12 * cos(a) ** 2 * (1 - s)))
        grid.append(row)
    k.sheet("Body", grid, .10, lambda i, j, front: "steel_dark" if i < 0 else (("cloak_lit", "cloak")[i % 2] if j < 4 else ("cloak", "cloak_dark")[i % 2]) if not front else "lining")
    # Torn hem: strips of uneven length, some with a rip of light behind them.
    drop = (.85, .5, 1.1, .65, .95, .4, .8, 1.15, .55)
    for u in range(18):
        p, q = V(grid[u][6]), V(grid[u + 1][6])
        m = (p + q) / 2
        o = V((m.x, m.y, 0)).normalized()
        k.leaf("Body", m + V((0, 0, .22)), m + o * .22 + V((.08 * (-1) ** u, 0, -drop[u % 9])), (q - p).length * .52, o, ("cloak", "cloak_dark", "lining"), .08, belly=.3)
    for i in range(9):
        a = i * 40 + 12
        p, q = around((0, 0), 1.45, 1.3, a, 2.05), around((0, 0), 1.65, 1.5, a, 1.2 - .25 * (i % 2))
        k.leaf("Body", p, q, .42, V((p.x, p.y, 0)), ("robe", "iron", "lining"), .07, belly=.35)
    # Long sash with a bone clasp.
    k.slab("Body", [(-.26, .66, 4.55), (.26, .66, 4.55), (.36, 1.22, 2.7), (.12, 1.46, 1.6), (-.05, 1.40, 1.95), (-.2, 1.46, 1.45), (-.36, 1.22, 2.7)], .09, "sash", "gold", bulge=.05)
    k.ring("Body", (0, 0, 4.6), (0, 0, 1), .76, .10, "gold", 14, 4, squash=.84)
    k.jewel("Body", (0, .68, 4.6), (0, 1, 0), .24, "glow_soul", "gold_lit", n=6)
    # Silver spine down the back.
    for i in range(7):
        t = i / 6
        c = V((0, -mix(1.10, 1.90, t) - .06, mix(5.75, 3.3, t)))
        k.box("Body", c, (.34 - .02 * i, .24, .22), "steel_lit", .05, (-14, 0, 0))
        k.horn("Body", c + V((0, -.08, 0)), c + V((0, -.42, -.10)), .16, "steel", 0, 4)
        k.horn("Body", c + V((.14, 0, 0)), c + V((.50 - .03 * i, .06, .12)), .13, "steel", 0, 4, True)


def chest(k):
    k.drape("Body", [(4.75, .70, .58, "iron"), (5.3, .86, .66, "steel_dark"), (5.85, 1.0, .72, "iron"), (6.3, .80, .56, "steel_dark"), (6.55, .45, .42, "steel")], 14)
    # Ribs close over a captive soul.
    k.drop("Body", (0, .66, 5.5), (.52, .34, .8), "glow_soul")
    for i, (z, w) in enumerate(((6.0, .62), (5.66, .66), (5.32, .58), (5.0, .44))):
        pts = [(w * 1.05, .34, z + .12, .06), (w * .85, .74, z + .06, .085), (w * .42, .93, z - .04, .085), (.05, .96, z - .12, .06)]
        k.rope("Body", pts, "bone" if i % 2 else "bone_lit", 5, 1, pair=True)
    k.rope("Body", [(0, .82, 6.2, .10), (0, .98, 5.6, .09), (0, .88, 4.9, .05)], "bone_shade", 6, 1)
    # Shoulder plates end in curved spines.
    for i, (x, z, w) in enumerate(((.98, 6.42, .52), (1.24, 6.12, .46), (1.40, 5.78, .38))):
        for f, y in ((.30, .5), (-.30, -.5)):
            k.leaf("Body", (x - .42, f * .5, z + .16), (x + .34, f * 1.7, z - .22), w, (.55, y, 1), ("steel_lit", "steel", "gold") if i == 1 else ("steel", "steel_dark", "gold"), .15, True)
        k.rope("Body", [(x - .05, 0, z + .08, .17), (x + .30, -.04, z + .42, .12), (x + .42, -.10, z + .86 - .12 * i, .015)], ["bone_shade", "bone_lit"], 5, 1, pair=True)


def skull(k):
    F = SKULL
    s, p = F.at, F.pts

    def paint(x, y, front):
        u = abs(x)
        return "bone_shade" if not front or y < -.3 and u > .42 or u > .8 else "bone_lit" if y > .32 and u < .55 or .4 < u < .75 and -.32 < y < -.14 else "bone"
    k.head("Body", F, "bone", cols=(0, .14, .34, .55, .78, .94), rows=(-1, -.86, -.66, -.5, -.36, -.22, -.08, .08, .24, .4, .62, .84, .96), back=5, slot_at=paint)
    k.decal("Body", p([(.12, -.02), (.16, .16), (.38, .24), (.62, .20), (.70, .04), (.62, -.16), (.38, -.20), (.20, -.14)]), s, .03, "void", True, .2)
    k.decal("Body", p([(.24, .0), (.30, .085), (.42, .10), (.54, .07), (.57, -.01), (.50, -.09), (.38, -.10), (.28, -.07)]), s, .10, "glow_soul", True, .12, .03)
    k.decal("Body", p([(.36, .0), (.41, .05), (.46, .0), (.41, -.05)]), s, .15, "glow_core", True, .06)
    k.decal("Body", p([(0, -.14), (.09, -.33), (.03, -.36), (0, -.30), (-.03, -.36), (-.09, -.33)]), s, .035, "void", depth=.12)
    # Stern brows, teeth and a gold tooth.
    k.stroke("Body", [(*p([(.08, .17)])[0], .05), (*p([(.38, .36)])[0], .075), (*p([(.74, .30)])[0], .02)], s, .07, "bone_lit", True, .1)
    for i in range(7):
        x, z = p([((i - 3) * .125, -.60)])[0]
        k.box("Body", (x, s(x, z) + .02, z), (.085, .1, .17), "gold_lit" if i == 5 else "bone_lit", 0)
        k.box("Body", (x, s(x, z - .17) + .0, z - .18), (.08, .1, .14), "bone", 0)
    x, z = p([(0, -.655)])[0]
    k.stroke("Body", [(-.40, z + .05, .015), (-.2, z, .022), (.2, z, .022), (.40, z + .05, .015)], s, .045, "void")


def hood(k):
    # Deep cowl with a drooping peak and a dark mouth.
    k.form("Body", (0, -1.05, 7.72), (0, 1, .02), (0, 0, 1), [
        (-.55, .10, .10, .10, "cloak_dark", -.10), (-.15, .52, .46, .60, "cloak_dark", .16), (.35, .92, .82, 1.0, "cloak", .18), (.95, 1.10, 1.02, 1.22, "cloak_lit", .10),
        (1.45, 1.10, 1.08, 1.30, "cloak", .02), (1.78, .98, 1.08, 1.22, "cloak_lit", .02)], 14,
        lambda j, i, slot: "cloak_dark" if i in (3,) and j > 2 else slot, inner=("void", .75, .74))
    k.rope("Body", [(0, -.95, 8.45, .40), (0, -1.55, 8.52, .26), (0, -1.95, 8.15, .14), (0, -2.05, 7.75, .02)], ["cloak", "cloak_dark"], 7, 2)
    # Iron crown pressed over the cowl.
    n = 13
    band = []
    for i in range(n):
        a = (90 + (i - 6) * 27.7) * pi / 180
        band.append((.90 * cos(a), -.26 + .90 * sin(a), 8.56 + .04 * sin(a), .10))
    k.rope("Body", band + band[:1], "steel_dark", 5, 1, up=(0, 0, 1))
    for i, (x, f, z, _) in enumerate(band):
        h = (1.45, .62, 1.05, .5, .8, .45, .6)[abs(i - 6)]
        o = V((x, f + .26, 0)) * .22
        k.leaf("Body", (x, f, z), V((x, f, z + h)) + o, .13 if i % 2 else .18, (x, f + .12, .1), ("steel_lit", "steel", "steel_dark"), .10, belly=.3)
    k.jewel("Body", (0, .72, 8.72), (0, 1, .1), .19, "glow_soul", "gold_lit", n=6, tall=1.4)
    for i in (3, 9):
        x, f, z, _ = band[i]
        k.jewel("Body", (x * 1.06, f * 1.06, z + .05), (x, f, 0), .11, "glow_deep", "gold", n=6)


LEFT, RIGHT = (2.28, 1.02, 5.15), (-2.30, 1.12, 4.95)


def arms(k):
    for s, e, w, aim, palm, curl in (((1.05, 0, 5.95), (1.85, .10, 5.10), LEFT, (.1, .9, .1), (-.2, 0, -1), (.9, 1.1, 1.2, 1.2)),
                                     ((-1.05, 0, 5.95), (-1.80, .10, 4.95), RIGHT, (.05, .75, .35), (.9, .2, 0), (1.2, 1.25, 1.25, 1.2))):
        d = V(w) - V(e)
        k.rope("Body", [(*s, .36), (*[mix(a, c, .55) for a, c in zip(s, e)], .34), (*e, .32), (*(V(e) + d * .45), .38), (*(V(e) + d * .78), .50)], ["cloak", "cloak_lit", "cloak", "cloak_dark"], 9, 2)
        m = V(e) + d * .7
        for i in range(4):
            q = m + V((.16 * (i - 1.5), .02, -.30))
            k.leaf("Body", q, q + V((.12 * (i - 1.5), -.25, -1.0 - .35 * (i % 2) * (1 if i < 3 else .4))), .20, (1 if w[0] > 0 else -1, .4, 0), ("cloak_lit", "cloak_dark", "lining"), .07, belly=.35)
        k.ring("Body", V(e) + d * .80, d, .47, .06, "gold", 10, 4)
        k.rope("Body", [(*(V(e) + d * .6), .14), (*w, .11)], "bone_shade", 6, 1)
        k.hand("Body", w, aim, palm, .80, "bone_lit", curl=curl, thumb=1 if w[0] > 0 else -1, spread=.2)


def scythe(k):
    x, f = -2.24, 1.52
    k.rope("Body", [(x + .30, f - .25, .15, .085), (x + .10, f - .10, 2.6, .10), (x - .02, f, 5.0, .095), (x + .08, f + .02, 7.2, .10), (x - .05, f, 9.35, .11)], ["wood", "wood_lit"], 7, 2)
    k.horn("Body", (x + .30, f - .25, .35), (x + .34, f - .28, 0), .22, "steel", .02, 6)
    for z, dx in ((4.55, -.01), (5.45, 0), (8.7, .0), (9.1, -.03)):
        k.ring("Body", (x + dx, f, z), (0, 0, 1), .13, .06, "gold" if z < 6 else "steel_lit", 8, 4)
    # Crescent blade in three tones: spine, body and a cold cutting edge.
    outer, inner_ = [], []
    for i in range(10):
        t = i / 9
        a = (100 - 128 * t) * pi / 180
        w = .62 * (1 - t) ** .75 + .02
        c = V((x - .20, f, 7.05))
        r = 2.4
        out = c + V((-cos(a) * r * 1.02 - .1, .35 * t, sin(a) * r))
        dirn = V((-cos(a), 0, sin(a) * .8)).normalized()
        outer.append(out)
        inner_.append(out - dirn * w)
    for lo, hi, slot, th in ((0, .36, "steel_dark", .15), (.36, .74, "steel", .10), (.74, 1.0, "steel_lit", .045)):
        grid = [[o.lerp(q, lo), o.lerp(q, hi)] for o, q in zip(outer, inner_)]
        k.sheet("Body", grid, th, lambda i, j, front, s=slot: s)
    k.rope("Body", [(*(q + V((0, .02, 0))), .035) for q in inner_[1:8]], "glow_deep", 4, 1, jitter=0)
    k.jewel("Body", (x + .02, f + .14, 9.32), (0, 1, 0), .20, "glow_soul", "gold_lit", n=6)
    k.rope("Body", [(x, f, 9.3, .17), (x + .42, f, 9.5, .12), (x + .74, f, 9.25, .02)], ["steel", "steel_lit"], 5, 1)


def lantern(k):
    x, f = LEFT[0] + .05, LEFT[1] + .52
    for i in range(3):
        k.ring("Body", (x, f, 4.92 - .19 * i), (1, 0, 0) if i % 2 else (0, 1, 0), .10, .03, "steel_lit", 7, 3, squash=1.4)
    k.ring("Body", (x, f, 4.35), (0, 1, 0), .16, .045, "gold", 9, 4)
    k.lathe("Body", (x, f, 2.72), ((1.52, .06), (1.42, .22, "steel_dark"), (1.22, .54, "steel"), (1.12, .60, "gold"), (1.02, .46, "steel_dark")), "steel", 8)
    k.lathe("Body", (x, f, 2.72), ((-.22, .10), (-.10, .32, "gold"), (0, .56, "steel_dark"), (.12, .58, "gold"), (.18, .42, "steel_dark")), "steel", 8)
    for i in range(6):
        a = i * pi / 3 + pi / 6
        k.rope("Body", [(x + .42 * cos(a), f + .42 * sin(a), 2.86, .045), (x + .52 * cos(a), f + .52 * sin(a), 3.3, .045), (x + .42 * cos(a), f + .42 * sin(a), 3.78, .045)], "gold", 4, 1)
    k.flame("Body", (x, f, 2.88), .92, .62, ("glow_soul", "glow_core"), (.06, .05), 6)
    k.drop("Body", (x, f, 2.40), (.16, .16, .30), "glow_soul")


def souls(k):
    """Cold fire burns where feet should be."""
    for a, r, h, w in ((92, .9, 2.0, .62), (58, 1.45, 1.35, .46), (124, 1.45, 1.55, .50), (26, 1.65, 1.15, .42), (156, 1.62, 1.3, .44), (-8, 1.8, 1.5, .46), (190, 1.75, 1.2, .44), (-90, 1.3, 1.8, .60), (-45, 1.65, 1.4, .46), (232, 1.6, 1.5, .48)):
        c = around((0, -.05), r, r * .95, a, 0)
        k.flame("Body", c, h, w, ("glow_deep", "glow_soul") if a in (92, -90) else ("glow_deep",) if a % 4 else ("glow_soul",), (.75 * cos(a * pi / 180 + 1.0), .35 * sin(a * pi / 180)), 5)
