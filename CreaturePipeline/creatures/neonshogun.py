"""Neonshogun, Secret of the Neon Circuit: an armoured cyber samurai with a light katana."""
from math import cos, pi, sin

from creatures._secret_kit import Face, Sculpt, V, around, mix
from generators.blocks import P


PALETTE = {
    "graphite": "22263c", "graphite_lit": "3a405f", "graphite_edge": "596187", "black": "10121f",
    "lacquer": "c3203f", "lacquer_lit": "ee4a58", "lacquer_dark": "7d1435",
    "steel": "a9b3cc", "steel_lit": "e4ebf8", "steel_dark": "6b7493", "gold": "e8b24c", "gold_lit": "ffdb86", "gold_dark": "9c6a26",
    "cloth": "3b2a72", "cloth_lit": "5a43a6", "cord": "f2e6ff", "ink": "0b0c16", "tusk": "fff1d6",
    "glow_cyan": "3ff0ff", "glow_core": "dffcff", "glow_hot": "ff3d8b",
}

PIVOTS = {"Leg_F_L": P(.78, 0, 3.0), "Leg_F_R": P(-.78, 0, 3.0)}
FACE = Face((0, .12, 7.25), .78, .74, .70, .86, nose=.20, socket=.10, cheek=.09, eye=(.42, .22), nose_y=(.34, -.12), nose_w=.13, muzzle=.10, chin=.14, brow=.08,
            wide=((-1, .30), (-.9, .46), (-.7, .66), (-.4, .86), (0, .97), (.3, 1), (.6, .93), (.84, .66), (.96, .34), (1, .1)))


def build(b):
    k = Sculpt(b)
    legs(k)
    skirt(k)
    torso(k)
    shoulders(k)
    arms(k)
    helm(k)
    katana(k)
    banner(k)


def legs(k):
    leg = "Leg_F_L"
    k.form(leg, (.78, 0, 3.25), (.10, .02, -1), (0, 1, 0), [
        (0, .50, .52, .52, "cloth"), (.6, .62, .62, .62, "cloth_lit"), (1.15, .56, .56, .58, "cloth"), (1.5, .40, .42, .44, "graphite"), (2.7, .36, .38, .40, "graphite")], 9, pair=True)
    x = 1.02
    # Knee guard, splinted greave and an armoured sandal.
    k.jewel(leg, (x - .06, .50, 1.92), (0, 1, .1), .27, "lacquer", "gold", True, 6)
    for i in (-1, 0, 1):
        k.slab(leg, [(x + i * .26 - .13, .52 - .09 * abs(i), 1.72), (x + i * .26 + .13, .52 - .09 * abs(i), 1.72), (x + i * .24 + .11, .46 - .08 * abs(i), .62), (x + i * .24 - .11, .46 - .08 * abs(i), .62)],
               .12, "lacquer_lit" if i == 0 else "lacquer", "graphite_edge", True, (i * .5, 1, 0))
    k.box(leg, (x, .56, 1.18), (.05, .06, .86), "glow_cyan", 0, pair=True)
    for z in (1.62, .72):
        k.ring(leg, (x - .02, .0, z), (0, 0, 1), .46, .055, "gold", 12, 4, True)
    k.box(leg, (x + .02, .22, .36), (.86, 1.35, .44), "graphite", .13, (0, 0, 6), True)
    k.box(leg, (x + .02, .24, .10), (.96, 1.56, .20), "black", .05, (0, 0, 6), True)
    k.box(leg, (x + .06, .66, .52), (.62, .50, .22), "lacquer", .07, (-18, 0, 6), True)
    k.box(leg, (x - .04, .92, .34), (.14, .12, .36), "glow_cyan", .03, (0, 0, 6), True)


def panel(k, c, w, h, out, rows, tones, lean=.18, bone="Body"):
    """Laced armour apron: overlapping lacquered lames that hang from c and lean outwards."""
    n = V(out).normalized()
    s = V((-n.y, n.x, 0)).normalized()
    for i in range(rows):
        top = V(c) + n * (lean * i) + V((0, 0, -h * i / rows))
        low = V(c) + n * (lean * (i + 1) + .05) + V((0, 0, -h * (i + 1.16) / rows))
        a, b = w * (1 + .07 * i) * .5, w * (1 + .07 * (i + 1)) * .5
        k.slab(bone, [top - s * a, top + s * a, low + s * b, low - s * b], .10, tones[i % len(tones)], "gold" if i == rows - 1 else "graphite_edge", normal=n + V((0, 0, .2)))
        m = top.lerp(low, .30) + n * .075
        k.box(bone, m, (.09 if abs(n.x) > .7 else w * .62, w * .62 if abs(n.x) > .7 else .06, .055), "glow_hot" if i % 2 else "cord", 0)


def skirt(k):
    k.drape("Body", [(4.35, .98, .78, "graphite"), (3.6, 1.10, .92, "cloth"), (2.9, 1.18, 1.0, "cloth")], 14, inner=("black", .3))
    for a, w in ((90, .92), (32, .82), (148, .82), (-28, .82), (208, .82), (270, .92)):
        n = V((cos(a * pi / 180), sin(a * pi / 180), 0))
        panel(k, around((0, 0), .98, .80, a, 4.22), w, 1.55, n, 4, ("lacquer", "lacquer_lit"))
    k.ring("Body", (0, 0, 4.38), (0, 0, 1), .98, .15, "cloth_lit", 16, 5, squash=.82)
    k.ring("Body", (0, 0, 4.38), (0, 0, 1), 1.09, .055, "cord", 16, 4, squash=.83)
    # Knot and scabbard on the hip.
    for sg in (1, -1):
        k.leaf("Body", (0, .92, 4.42), (sg * .42, 1.02, 4.62), .15, (0, 1, 0), ("cord", "cloth_lit", "cloth"), .1)
        k.leaf("Body", (0, .94, 4.36), (sg * .22, 1.10, 3.75), .12, (0, 1, 0), ("cord", "cloth_lit", "cloth"), .08)
    saya = [(.92, .92, 4.62, .15), (1.38, -.10, 4.30, .17), (1.72, -1.35, 4.05, .16), (1.95, -2.55, 3.98, .12)]
    k.rope("Body", saya, ["black", "graphite", "black", "lacquer", "black", "gold"], 7, 2, flat=.65)
    k.rope("Body", [(x + .15, f, z + .02, .03) for x, f, z, _ in saya], "glow_cyan", 4, 1, jitter=0)


def torso(k):
    k.drape("Body", [(4.3, .94, .74, "graphite"), (4.85, 1.02, .80, "graphite_lit"), (5.5, 1.22, .92, "graphite"), (6.05, 1.26, .86, "graphite_lit"), (6.4, .92, .66, "graphite"), (6.6, .52, .48, "gold")], 14)
    # Breastplate: a peaked cuirass with a reactor and lit seams.
    k.slab("Body", [(-.80, .80, 6.14), (0, .98, 6.24), (.80, .80, 6.14), (.96, .74, 5.55), (.62, .88, 4.98), (0, 1.02, 4.80), (-.62, .88, 4.98), (-.96, .74, 5.55)], .16, "lacquer", "gold", normal=(0, 1, 0), bulge=.17)
    k.jewel("Body", (0, 1.15, 5.60), (0, 1, 0), .27, "glow_cyan", "gold_lit", n=6)
    k.jewel("Body", (0, 1.30, 5.60), (0, 1, 0), .12, "glow_core", "steel", n=6)
    for sg in (1, -1):
        k.rope("Body", [(sg * .22, 1.14, 5.62, .035), (sg * .48, 1.05, 5.74, .035), (sg * .80, .92, 5.70, .035)], "glow_cyan", 4, 1, jitter=0)
        k.rope("Body", [(sg * .14, 1.12, 5.38, .035), (sg * .30, 1.06, 5.14, .035), (sg * .52, .98, 5.08, .035)], "glow_cyan", 4, 1, jitter=0)
        k.box("Body", (sg * .58, .66, 6.34), (.30, .42, .20), "gold", .05, (-24, sg * 10, 0))
    # Back plate with three vents.
    k.slab("Body", [(-.86, -.80, 6.1), (.86, -.80, 6.1), (.96, -.90, 5.4), (.5, -.94, 4.8), (-.5, -.94, 4.8), (-.96, -.90, 5.4)], .16, "graphite_lit", "gold", normal=(0, -1, 0), bulge=.12)
    for i in range(3):
        k.box("Body", (0, -1.08, 5.24 - .19 * i), (.62 - .14 * i, .08, .08), "glow_cyan", 0)


def shoulders(k):
    for i in range(4):
        x, z = 1.36 + .17 * i, 6.38 - .40 * i
        k.box("Body", (x, 0, z), (1.02, 1.42 + .08 * i, .17), "lacquer_lit" if i % 2 else "lacquer", .05, (0, 34 + 9 * i, 0), True)
        c, s = cos((34 + 9 * i) * pi / 180), sin((34 + 9 * i) * pi / 180)
        k.box("Body", (x + .46 * c, 0, z - .46 * s), (.13, 1.50 + .08 * i, .24), "gold" if i in (0, 3) else "graphite_edge", .04, (0, 34 + 9 * i, 0), True)
        if i < 3:
            for f in (-.46, 0, .46):
                k.box("Body", (x + .16, f, z + .02), (.40, .07, .08), "glow_hot" if f == 0 else "cord", 0, (0, 34 + 9 * i, 0), True)
    k.horn("Body", (1.02, 0, 6.62), (1.72, -.12, 7.32), .30, "steel_lit", .02, 5, True)


HILT, TIP = V((-2.02, 1.32, 4.45)), V((-3.72, 1.62, 9.0))


def arms(k):
    for s, e, w, aim, palm, curl in (((1.30, 0, 5.95), (2.02, .02, 4.95), (1.62, .92, 4.60), (-.55, .75, -.05), (-.5, -.4, -.4), (.9, 1.0, 1.1, 1.1)),
                                     ((-1.30, 0, 5.95), (-2.18, .10, 5.02), (-2.12, .98, 4.62), (.35, .9, .10), (.6, -.1, .3), (1.25, 1.3, 1.3, 1.25))):
        d = V(w) - V(e)
        k.rope("Body", [(*s, .40), (*[mix(a, c, .55) for a, c in zip(s, e)], .42), (*e, .33)], ["cloth", "cloth_lit", "cloth"], 8, 2)
        k.rope("Body", [(*e, .33), (*(V(e) + d * .35), .31), (*w, .21)], ["graphite_lit", "graphite", "graphite_lit", "graphite"], 8, 2)
        n = V((1 if s[0] > 0 else -1, .2, .5))
        k.leaf("Body", V(e) - d * .22 + n * .22, V(w) - d * .05 + n * .12, .28, n, ("lacquer_lit", "lacquer", "gold"), .14, belly=.4)
        k.ring("Body", V(w) - d * .12, d, .26, .07, "gold", 9, 4)
        k.ring("Body", V(e) + d * .1, d, .36, .04, "glow_cyan", 9, 3)
        k.hand("Body", w, aim, palm, .92, "graphite_edge", curl=curl, thumb=1, nail="steel_lit", spread=.15)


def helm(k):
    F = FACE
    s, p = F.at, F.pts
    k.rope("Body", [(0, -.02, 6.3, .42), (0, .02, 7.0, .40)], "black", 8, 1)
    # Lacquered half mask under a dark visor.
    k.head("Body", F, "graphite", cols=(0, .13, .30, .52, .76, .94), rows=(-1, -.88, -.7, -.54, -.4, -.26, -.12, .04, .2, .36, .56, .8), back=4,
           slot_at=lambda x, y, front: "black" if y > .06 or not front else "lacquer_dark" if abs(x) > .72 else "lacquer_lit" if abs(x) < .14 or .34 < abs(x) < .6 and y > -.3 else "lacquer")
    k.decal("Body", p([(.05, .16), (.12, .28), (.42, .36), (.86, .46), (.92, .30), (.70, .14), (.36, .08)]), s, .05, "ink", True, .1)
    k.decal("Body", p([(.12, .185), (.20, .25), (.46, .315), (.80, .40), (.74, .27), (.52, .175), (.30, .145)]), s, .085, "glow_cyan", True, .08, .02)
    k.decal("Body", p([(.36, .20), (.42, .27), (.50, .275), (.48, .20)]), s, .12, "glow_core", True, .05)
    k.decal("Body", p([(-.40, -.44), (-.20, -.38), (0, -.40), (.20, -.38), (.40, -.44), (.30, -.62), (0, -.66), (-.30, -.62)]), s, .03, "ink", depth=.1)
    for x, y, h in ((.32, -.44, .26), (.12, -.42, .13)):
        q = p([(x, y)])[0]
        for sg in (1, -1):
            k.horn("Body", (sg * q[0], s(*q) + .05, q[1]), (sg * q[0] * 1.05, s(*q) + .12, q[1] - h), .13, "tusk", 0, 4)
            q2 = p([(x, -.64)])[0]
            k.horn("Body", (sg * q2[0], s(*q2) + .04, q2[1]), (sg * q2[0] * 1.1, s(*q2) + .12, q2[1] + h * .9), .12, "tusk", 0, 4)
    for sg in (1, -1):
        k.rope("Body", [(sg * .10, s(.1, 6.98) + .08, 6.98, .05), (sg * .45, s(.45, 6.96) + .16, 7.0, .055), (sg * .86, .52, 6.72, .01)], "cord", 4, 1)
    # Bowl with twelve ribs, brim and layered neck guard.
    k.form("Body", (0, -.06, 7.56), (0, 0, 1), (0, 1, 0), [(0, .98, .96, .98, "graphite"), (.30, .98, .96, .98, "graphite_lit"), (.68, .82, .80, .82, "graphite"), (.95, .50, .48, .50, "graphite_lit"), (1.06, .16, .16, .16, "gold")], 14)
    for i in range(7):
        a = (90 + (i - 3) * 30) * pi / 180
        k.rope("Body", [(.99 * cos(a), -.06 + .97 * sin(a), 7.72, .04), (.84 * cos(a), -.06 + .82 * sin(a), 8.24, .04), (.2 * cos(a), -.06 + .2 * sin(a), 8.63, .03)], "gold" if i % 3 == 0 else "graphite_edge", 4, 1)
    k.drop("Body", (0, -.06, 8.74), (.26, .26, .34), "gold_lit")
    k.slab("Body", [(-.92, .62, 7.72), (-.50, .92, 7.80), (0, 1.02, 7.84), (.50, .92, 7.80), (.92, .62, 7.72), (.80, .92, 7.66), (.40, 1.20, 7.72), (0, 1.28, 7.75), (-.40, 1.20, 7.72), (-.80, .92, 7.66)], .08, "lacquer", "gold", normal=(0, .3, 1))
    grid = []
    for u in range(11):
        a = (90 + 62 + 236 * u / 10) * pi / 180
        grid.append([(r * cos(a), -.06 + r * sin(a) * .98, z) for r, z in ((.98, 7.70), (1.22, 7.42), (1.20, 7.40), (1.46, 7.10), (1.44, 7.08), (1.74, 6.76))])
    k.sheet("Body", grid, .07, lambda i, j, front: "gold" if i < 0 else "glow_hot" if j in (1, 3) else ("lacquer", "lacquer_lit")[(j // 2) % 2])
    for sg in (1, -1):
        k.slab("Body", [(sg * .86, .46, 7.72), (sg * 1.28, .60, 7.86), (sg * 1.42, .62, 7.50), (sg * 1.30, .60, 7.16), (sg * 1.00, .50, 7.30)], .09, "graphite_lit", "gold", normal=(0, 1, 0), bulge=.05)
        k.drop("Body", (sg * 1.18, .70, 7.52), (.17, .1, .22), "glow_hot")
        # Tall blade horns with a lit inner edge.
        outer = [V((sg * x, .98 + f, z)) for x, f, z in ((.10, 0, 7.92), (.72, -.02, 8.30), (1.22, -.08, 9.0), (1.36, -.16, 9.85), (1.20, -.2, 10.35))]
        inner = [V((sg * x, .98 + f, z)) for x, f, z in ((.10, 0, 8.20), (.52, -.02, 8.55), (.88, -.08, 9.12), (1.06, -.16, 9.82), (1.20, -.2, 10.35))]
        k.sheet("Body", [[o, o.lerp(q, .72)] for o, q in zip(outer[:-1] + [outer[-1] + V((sg * .02, 0, 0))], inner)], .11, lambda i, j, front: "gold_lit" if i % 2 else "gold")
        k.rope("Body", [(*(o.lerp(q, .86)), .05 if i < 4 else .01) for i, (o, q) in enumerate(zip(outer, inner))], "glow_hot", 4, 1, jitter=0)
    k.jewel("Body", (0, 1.06, 8.06), (0, 1, .15), .24, "glow_cyan", "gold_lit", n=6, tall=1.2)


def katana(k):
    d = (TIP - HILT).normalized()
    side = V((0, 1, 0)).cross(d).normalized()
    a = HILT - d * .78
    k.rope("Body", [(*(a), .10), (*(HILT - d * .4), .115), (*(HILT + d * .34), .11)], ["lacquer_dark", "cord", "lacquer_dark", "cord", "lacquer_dark", "cord"], 6, 3)
    k.ring("Body", a, d, .10, .05, "gold", 7, 3)
    g = HILT + d * .40
    k.lathe("Body", g, ((-.05, .26), (.0, .34, "gold_dark"), (.06, .34, "gold_lit"), (.10, .2, "gold")), "gold", 8, axis=d)
    # Curved blade: steel back, light edge, white hot core line.
    n = 9
    back, edge = [], []
    for i in range(n):
        t = i / (n - 1)
        c = g + d * (.1 + 4.35 * t) + side * (.42 * t * t)
        back.append(c + side * .13)
        edge.append(c - side * (.15 if i < n - 1 else -.10))
    for i, (lo, hi, slot, th) in enumerate(((0, .42, "steel_lit", .11), (.42, .68, "glow_core", .085), (.68, 1.0, "glow_cyan", .05))):
        k.sheet("Body", [[p.lerp(q, lo), p.lerp(q, hi)] for p, q in zip(back, edge)], th, lambda u, v, front, s=slot: s)


def banner(k):
    """War banner with a circuit crest, mounted on the back."""
    k.rope("Body", [(.55, -1.02, 4.9, .07), (.55, -1.10, 7.4, .07), (.55, -1.18, 10.1, .06)], ["graphite_edge", "steel_dark"], 5, 1)
    k.rope("Body", [(.50, -1.18, 9.9, .05), (1.75, -1.22, 9.95, .05)], "steel_dark", 5, 1)
    grid = [[(.62 + 1.05 * u, -1.20 - .10 * sin(u * 5 + v * .8), 9.86 - v * .52 - .05 * u) for v in range(7)] for u in (0, .33, .66, 1)]
    k.sheet("Body", grid, .05, lambda i, j, front: "gold" if i < 0 else "lacquer_dark" if j in (0, 5) else "cloth")
    for f, sg in ((-1.10, 1), (-1.36, -1)):
        c = V((1.14, f, 8.55))
        k.ring("Body", c, (0, 1, 0), .30, .045, "glow_cyan", 6, 3)
        for x, z in ((0, .30), (0, -.30)):
            k.rope("Body", [(c.x, f, c.z + z, .03), (c.x, f, c.z + z * 2.3, .03), (c.x + .24 * (1 if z > 0 else -1), f, c.z + z * 3.0, .03)], "glow_cyan", 4, 1, jitter=0)
        k.drop("Body", c, (.2, .1, .2), "glow_hot")
