"""Omnigear, Secret of the Monster Factory: a clockwork oracle, a brass mask before a glass core inside nested gear rings."""
from math import cos, pi, sin

from creatures._secret_kit import Face, Sculpt, V, around, basis, mix


PALETTE = {
    "brass": "d99a3e", "brass_lit": "ffd07a", "brass_dark": "95602a", "copper": "c4643c", "copper_lit": "ee9263", "copper_dark": "7d3626",
    "steel": "59607a", "steel_lit": "a3aecb", "steel_dark": "2f3348", "verdigris": "3f9e8c", "verdigris_lit": "7fd6bd", "enamel": "f7edd4", "enamel_shade": "d9c8a2",
    "ink": "17131f", "glass": "2a6f8f", "glass_lit": "7fd0e6", "white": "ffffff", "ruby": "d8364e",
    "glow_core": "8af4ff", "glow_hot": "e8ffff", "glow_amber": "ffb84a",
}

PIVOTS = {}
CORE = V((0, 0, 5.55))
MASK = Face((0, .72, 5.50), .84, .88, .30, 1.10, nose=.20, socket=.10, cheek=.07, eye=(.43, .04), nose_y=(.18, -.28), nose_w=.12, muzzle=.06, chin=.08, brow=.07,
            wide=((-1, .20), (-.93, .34), (-.8, .52), (-.6, .72), (-.3, .90), (0, .98), (.3, 1), (.6, .95), (.84, .74), (.96, .50), (1, .4)))


def build(b):
    k = Sculpt(b)
    pedestal(k)
    core(k)
    k.section("Crest", mask)
    rings(k)
    arms(k)
    works(k)


def wheel(k, c, axis, r, w, th, teeth, slots, up=(0, 0, 1), spokes=0, hub=None):
    """Open gear: flat rim, separate teeth, optional spokes and hub. slots = (face, edge, tooth)."""
    c = V(c)
    s, u, n = basis(axis, up)
    m = max(teeth, 16)
    at = lambda a, q, h: c + (s * cos(a) + u * sin(a)) * q + n * h
    vs, fs, cs, look = [], [], [], []
    for i in range(m):
        a = 2 * pi * i / m
        vs += [at(a, r - w, th / 2), at(a, r, th / 2), at(a, r, -th / 2), at(a, r - w, -th / 2)]
        p, q = i * 4, (i + 1) % m * 4
        mid = s * cos(a + pi / m) + u * sin(a + pi / m)
        fs += [(p, p + 1, q + 1, q), (p + 1, p + 2, q + 2, q + 1), (p + 2, p + 3, q + 3, q + 2), (p + 3, p, q, q + 3)]
        cs += [slots[0], slots[1], slots[0], slots[1]]
        look += [n, mid, -n, -mid]
    k._faced("Body", vs, fs, cs, look)
    h = 2 * pi / teeth * .27
    for i in range(teeth):
        a = 2 * pi * i / teeth
        t = r * .5 / teeth * 6 * .36 + .05
        vs = [at(a - h, r - .02, th * .42), at(a + h, r - .02, th * .42), at(a + h * .62, r + t, th * .34), at(a - h * .62, r + t, th * .34)]
        vs += [v - n * (v - c).dot(n) * 2 for v in vs]
        d = s * cos(a) + u * sin(a)
        e = u * cos(a) - s * sin(a)
        k._faced("Body", vs, [(0, 1, 2, 3), (4, 5, 6, 7), (3, 2, 6, 7), (1, 2, 6, 5), (0, 3, 7, 4)], [slots[2]] * 5, [n, -n, d, e, -e])
    for i in range(spokes):
        a = 2 * pi * (i + .5) / spokes
        k.rope("Body", [(*at(a, .04, 0), th * .55), (*at(a, r - w * .8, 0), th * .42)], slots[1], 4, 1)
    if hub:
        k.lathe("Body", c, ((-th * .8, r * .20), (th * .8, r * .20, slots[1]), (th * 1.1, r * .12, hub)), slots[1], 8, axis=n)


def pedestal(k):
    # Three claw feet, a toothed base, a banded column and a swinging pendulum behind bars.
    for a in (90, 210, 330):
        d = V((cos(a * pi / 180), sin(a * pi / 180), 0))
        k.rope("Body", [(*(d * .75 + V((0, 0, .95))), .30), (*(d * 1.45 + V((0, 0, .95))), .30), (*(d * 1.98 + V((0, 0, .52))), .24), (*(d * 2.12 + V((0, 0, .20))), .30)], ["steel", "brass", "steel_dark", "brass_lit"], 7, 2)
        s = V((-d.y, d.x, 0))
        for i in (-1, 0, 1):
            q = d * 2.2 + s * i * .22 + V((0, 0, .20))
            k.horn("Body", q, q + (d + s * i * .5).normalized() * .48 + V((0, 0, -.16)), .24, "steel_lit", .03, 5)
        k.ring("Body", d * 1.48 + V((0, 0, .95)), d + V((0, 0, -.1)), .31, .07, "copper_lit", 10, 4)
    k.lathe("Body", (0, 0, .62), ((0, .85), (.16, 1.12, "steel_dark"), (.30, 1.18, "brass"), (.42, 1.02, "brass_lit"), (.52, .80, "copper"), (.60, .74, "steel_dark")), "steel_dark", 12)
    wheel(k, (0, 0, 1.0), (0, 0, 1), 1.38, .34, .20, 16, ("copper", "copper_dark", "copper_lit"), (0, 1, 0))
    k.lathe("Body", (0, 0, 1.2), ((0, .30), (1.75, .30, "glass")), "glass", 8)
    for i in range(6):
        a = (i * 60 + 30) * pi / 180
        k.rope("Body", [(.66 * cos(a), .66 * sin(a), 1.2, .075), (.54 * cos(a), .54 * sin(a), 2.05, .06), (.66 * cos(a), .66 * sin(a), 2.95, .075)], "brass", 4, 1)
    k.rope("Body", [(0, .42, 2.9, .04), (.10, .52, 1.95, .04)], "steel_lit", 4, 1)
    k.lathe("Body", (.11, .56, 1.78), ((-.05, .26), (.05, .26, "brass_dark"), (.09, .18, "brass_lit")), "brass_lit", 10, axis=(0, 1, 0))
    k.lathe("Body", (0, 0, 2.86), ((0, .70), (.10, .86, "brass_dark"), (.22, .90, "brass_lit"), (.34, .70, "brass"), (.50, .44, "copper"), (.78, .36, "steel"), (.92, .56, "brass_dark"), (1.06, .74, "brass_lit")), "brass", 12)
    k.coil("Body", (0, 0, 3.36), (0, 0, 3.66), .46, .05, "steel_lit", 2, 12)


def core(k):
    # Lit glass heart in a cage of meridians.
    k.ball("Body", CORE, (1.10, 1.10, 1.10), "glow_core", n=12, k=8)
    for i in range(4):
        a = i * pi / 4 + pi / 8
        k.ring("Body", CORE, (cos(a), sin(a), 0), 1.15, .055, "brass" if i % 2 else "brass_lit", 16, 3)
    k.ring("Body", CORE, (0, 0, 1), 1.17, .075, "brass_dark", 16, 4)
    k.lathe("Body", CORE + V((0, 0, -1.62)), ((0, .74), (.22, .80, "brass_dark"), (.42, .92, "brass"), (.60, .80, "brass_lit")), "brass", 12)
    k.lathe("Body", CORE + V((0, 0, .92)), ((0, .72), (.12, .78, "brass_lit"), (.24, .58, "brass"), (.34, .30, "copper"), (.62, .24, "brass"), (.70, .34, "brass_lit"), (.80, .20, "brass_lit")), "brass", 12)


def mask(k):
    F = MASK
    s, p = F.at, F.pts

    def paint(x, y, front):
        u = abs(x)
        if not front:
            return "brass_dark"
        if u > .74:
            return "copper"
        if y > .44:
            return "enamel" if u < .30 else "brass_lit"
        if .1 < u < .26 and -.28 < y < .05 or y < -.86:
            return "brass_dark"
        return "brass_lit" if u < .12 and y < .3 or .4 < u < .74 and -.30 < y < -.14 else "brass"
    k.head("Body", F, "brass", slot_at=paint, back=4)
    # Heavy lidded lamps for eyes.
    k.decal("Body", p([(.13, .0), (.20, .14), (.40, .21), (.62, .17), (.76, .02), (.62, -.12), (.42, -.17), (.22, -.12)]), s, .035, "steel_dark", True, .12)
    k.decal("Body", p([(.19, .0), (.26, .05), (.42, .07), (.60, .05), (.68, .0), (.58, -.09), (.42, -.125), (.26, -.09)]), s, .07, "glow_core", True)
    k.decal("Body", p([(.36, -.01), (.42, .055), (.48, -.01), (.42, -.08)]), s, .10, "glow_hot", True)
    k.decal("Body", p([(.17, .02), (.22, .15), (.40, .215), (.60, .18), (.73, .04), (.58, .06), (.42, .08), (.26, .06)]), s, .115, "copper", True, .1)
    k.stroke("Body", [(*p([(.10, .24)])[0], .03), (*p([(.40, .36)])[0], .055), (*p([(.80, .26)])[0], .015)], s, .07, "brass_dark", True, .1)
    # Speaking slot of three bars.
    k.decal("Body", p([(-.30, -.52), (-.16, -.48), (.16, -.48), (.30, -.52), (.18, -.66), (-.18, -.66)]), s, .03, "steel_dark", depth=.1)
    for y, w in ((-.525, .22), (-.575, .19), (-.62, .14)):
        k.stroke("Body", [(*p([(-w, y)])[0], .014), (*p([(0, y + .004)])[0], .018), (*p([(w, y)])[0], .014)], s, .065, "glow_amber" if y == -.575 else "brass_lit")
    # Rivets, verdigris tears and a jaw hinge.
    for x, y in ((.62, .50), (.80, .30), (.78, -.24), (.58, -.62), (.30, -.86)):
        q = p([(x, y)])[0]
        for sg in (1, -1):
            k.drop("Body", (sg * q[0], s(q[0], q[1]) + .02, q[1]), (.11, .10, .11), "steel_lit")
    k.stroke("Body", [(*p([(.44, -.20)])[0], .035), (*p([(.46, -.40)])[0], .03), (*p([(.42, -.62)])[0], .008)], s, .045, "verdigris_lit", True)
    # Third eye: a dial with two hands.
    c = V((0, s(0, 6.15) + .10, 6.17))
    k.lathe("Body", c, ((-.08, .42), (.04, .44, "brass_dark"), (.10, .38, "brass_lit"), (.07, .33, "brass_dark"), (.08, .02, "enamel")), "brass", 14, axis=(0, 1, .18))
    for i in range(0, 12, 3):
        a = i * pi / 6
        q = c + V((.27 * sin(a), .105 - .05 * cos(a) * .9, .27 * cos(a)))
        k.box("Body", q, (.03, .04, .07 if i % 3 == 0 else .04), "ink", 0, (0, i * 30, 0))
    k.horn("Body", c + V((0, .13, 0)), c + V((.10, .10, .20)), .06, "ink", .01, 4)
    k.horn("Body", c + V((0, .13, 0)), c + V((-.20, .13, .06)), .055, "ruby", .01, 4)
    k.drop("Body", c + V((0, .14, 0)), (.09, .07, .09), "brass_lit")
    # Crown of pressure pipes.
    for x, h in ((.0, 1.0), (.30, .78), (.56, .52)):
        for sg in ((1, -1) if x else (1,)):
            b0 = V((sg * x, .92 - x * .35, 6.52 - x * .28))
            k.rope("Body", [(*b0, .11), (*(b0 + V((sg * x * .28, -.05, h * .75))), .10), (*(b0 + V((sg * x * .36, -.05, h))), .16)], ["copper", "brass_lit"], 7, 1)
            k.drop("Body", b0 + V((sg * x * .36, -.05, h + .06)), (.18, .18, .26), "glow_amber")


def rings(k):
    # Great outer gear faces the viewer; two inner rings are pinned to it at other angles.
    wheel(k, CORE + V((0, -.18, 0)), (0, 1, .06), 3.0, .42, .26, 24, ("brass", "brass_dark", "brass_lit"))
    for i in range(12):
        a = i * pi / 6
        c = CORE + V((2.79 * sin(a), -.03 - .16 * cos(a), 2.79 * cos(a)))
        if i % 3 == 0:
            k.jewel("Body", c, (0, 1, .06), .17, "glow_core", "copper", n=6)
        else:
            k.box("Body", c, (.10, .10, .28), "steel_dark", 0, (0, i * 30, 0))
    for axis, r, th, slot, dots in (((.52, .82, .22), 2.36, .12, "verdigris", "verdigris_lit"), ((-.50, .78, -.38), 2.02, .105, "copper", "copper_lit")):
        k.ring("Body", CORE, axis, r, th, slot, 26, 4)
        s, u, n = basis(axis)
        for i in range(6):
            a = i * pi / 3 + .2
            d = s * cos(a) + u * sin(a)
            k.drop("Body", CORE + d * (r + .02), (.30, .30, .30), dots)
    # Small planets ride the inner rings.
    s, u, n = basis((.52, .82, .22))
    q = CORE + (s * cos(.75) + u * sin(.75)) * 2.36
    k.ball("Body", q, (.30, .30, .30), "ruby", n=8, k=6)
    k.ring("Body", q, (.3, .4, 1), .42, .045, "brass_lit", 12, 3)
    s, u, n = basis((-.50, .78, -.38))
    q = CORE + (s * cos(2.5) + u * sin(2.5)) * 2.02
    k.ball("Body", q, (.25, .25, .25), "enamel", n=8, k=6)
    # Sun finial and pins.
    top = CORE + V((0, -.36, 3.18))
    k.star("Body", top + V((0, .02, .32)), (0, 1, 0), .56, "brass_lit", .14, 8, .55, rim="brass_dark")
    k.jewel("Body", top + V((0, .12, .32)), (0, 1, 0), .19, "glow_amber", "copper", n=8)


def arms(k):
    """Two articulated arms: one offers a key, the other balances an hourglass."""
    for sg in (1, -1):
        s, e, w = V((sg * .62, .35, 3.72)), V((sg * 1.75, .85, 3.10)), V((sg * 2.15, 1.75, 3.95))
        k.bead("Body", s, .30, "copper", n=7, k=4)
        for a, c in ((s, e), (e, w)):
            d = c - a
            o = d.cross(V((0, 0, 1))).normalized() * .10
            for q in (o, -o):
                k.rope("Body", [(*(a + q), .065), (*(c + q), .055)], "steel_lit", 4, 1)
            k.rope("Body", [(*(a + d * .2), .11), (*(a + d * .62), .11)], "brass", 7, 1)
        for c, r in ((e, .22), (w, .17)):
            k.lathe("Body", c, ((-.2, r), (.2, r, "brass_dark"), (.24, r * .5, "brass_lit")), "brass_dark", 8, axis=(e - s).cross(w - e))
        aim = V((sg * .10, .35, 1))
        k.hand("Body", w + aim.normalized() * .08, aim, (-sg * .2, 1, -.2), .74, "brass", curl=(.5, .6, .6, .7), thumb=1, nail="steel_lit", spread=.30)
    # Ornate key.
    c = V((2.32, 2.15, 4.95))
    k.rope("Body", [(*(c + V((0, 0, -.35))), .06), (*(c + V((.02, 0, .52))), .06)], "brass_lit", 6, 1)
    for x, z in ((-.17, .82), (.17, .82), (0, 1.08)):
        k.ring("Body", c + V((x, 0, z)), (0, 1, 0), .15, .05, "brass_lit", 7, 3)
    for z in (-.30, -.12):
        k.box("Body", c + V((.16, 0, z)), (.26, .09, .11), "brass_lit", .02)
    k.drop("Body", c + V((0, .03, .82)), (.14, .14, .16), "glow_core")
    # Hourglass.
    c = V((-2.32, 2.12, 5.05))
    k.lathe("Body", c, ((-.50, .30), (-.42, .32, "copper"), (-.40, .22, "copper_lit"), (-.24, .24, "glow_amber"), (0, .05, "glass_lit"), (.24, .24, "glass_lit"), (.40, .22, "glass_lit"), (.42, .32, "copper_lit"), (.50, .30, "copper")), "copper", 9)
    for i in range(3):
        a = i * 2 * pi / 3 + .5
        k.rope("Body", [(c.x + .28 * cos(a), c.y + .28 * sin(a), c.z - .44, .035), (c.x + .28 * cos(a), c.y + .28 * sin(a), c.z + .44, .035)], "brass_lit", 4, 1)


def works(k):
    """The back shows the movement: a plate, meshed gears and the winding key."""
    k.lathe("Body", CORE + V((0, -.95, 0)), ((0, .98), (.16, 1.02, "steel_dark"), (.24, .92, "steel")), "steel", 10, axis=(0, -1, 0))
    for x, z, r, t, slots in ((-.32, .30, .56, 10, ("brass_lit", "brass_dark", "brass")), (.48, .06, .44, 9, ("copper_lit", "copper_dark", "copper")), (.02, -.52, .40, 8, ("verdigris_lit", "verdigris", "verdigris"))):
        k.gear("Body", CORE + V((x, -1.28, z)), (0, -1, 0), r, .15, slots[0], t, slots[1])
        k.drop("Body", CORE + V((x, -1.40, z)), (.16, .16, .16), "ruby")
    a = CORE + V((0, -1.2, .0))
    k.rope("Body", [(*a, .10), (*(a + V((0, -1.0, 0))), .10)], "steel_lit", 7, 1)
    e = a + V((0, -1.05, 0))
    for sg in (1, -1):
        k.ring("Body", e + V((sg * .42, 0, 0)), (0, 1, 0), .36, .10, "brass_lit", 12, 4, squash=1.25)
    k.bead("Body", e, .20, "copper_lit", n=8, k=5)
