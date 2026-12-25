"""Hydralis, Secret of the Marble Sanctum: a three headed marble hydra mended with gold."""
from math import cos, pi, sin

from creatures._secret_kit import Sculpt, V, mix, place, spline
from generators.blocks import P
from generators.forms import on_ball


PALETTE = {
    "marble": "f1eee8", "marble_lit": "ffffff", "marble_shade": "cfcbd0", "vein": "a9a5b4", "under": "8d889c",
    "porphyry": "7a2550", "porphyry_lit": "a83a6d", "porphyry_dark": "4a1535",
    "gold": "e6a836", "gold_lit": "ffd977", "gold_dark": "a56a20",
    "mouth": "4a1230", "tongue": "e0607f", "ivory": "fff4da", "ink": "1b1424", "white": "ffffff", "iris": "3f8cff", "iris_b": "ffb02e",
    "glow_seam": "ffc85a",
}

PIVOTS = {
    "Leg_F_L": P(1.15, 1.05, 2.3), "Leg_F_R": P(-1.15, 1.05, 2.3),
    "Leg_B_L": P(1.15, -1.55, 2.3), "Leg_B_R": P(-1.15, -1.55, 2.3),
}
SIDE = (1, 0, 0)
BARREL = ((0, -.25, 2.55), (1.42, 2.25, 1.28))


def build(b):
    k = Sculpt(b)
    trunk(k)
    limbs(k)
    necks(k)


def trunk(k):
    c, r = BARREL

    def tone(j, i, slot):
        return "marble_shade" if i >= 8 else slot
    k.form("Body", (0, -2.55, 2.5), (0, 1, 0), (0, 0, 1), [
        (0, .5, .5, .4, "marble", .12), (.5, 1.1, .95, .8, "marble"), (1.3, 1.42, 1.2, 1.1, "marble_lit"), (2.2, 1.45, 1.22, 1.15, "marble"),
        (3.1, 1.5, 1.35, 1.1, "marble_lit", .1), (3.8, 1.2, 1.2, .9, "marble", .22), (4.25, .72, .8, .5, "marble_shade", .3)], 14, tone)
    # Layered stone plates down the back, each with a gold lip.
    for i in range(5):
        f = 1.05 - i * .72
        for sg, w in ((0, .62), (1, .52), (-1, .52)):
            base = V((sg * .78, f + .35, 3.82 - .30 * abs(sg) - .035 * (i - 1.5) ** 2))
            tip = base + V((sg * .16, -.95, -.05 - .04 * i))
            k.leaf("Body", base, tip, w, (sg * .55, 0, 1), ("marble_lit", "marble_shade", "gold") if (i + abs(sg)) % 2 else ("porphyry_lit", "porphyry", "gold"), .15, belly=.6)
    # Flank seams.
    for line in ([(.0, 20), (.12, 38), (.2, 15), (.34, 30), (.45, 8)], [(.2, 15), (.26, -8), (.34, -16)], [(.34, 30), (.4, 52), (.5, 58)]):
        pts = []
        for u, e in line:
            p, _ = on_ball((c, (1.47, 2.3, 1.24)), mix(-62, 62, u * 2), e)
            pts.append((*p, .05))
        k.rope("Body", pts, "glow_seam", 4, 1, pair=True, jitter=0)
    # Tail: a slow curl with a leaf blade.
    tail = [(0, -2.1, 2.75, .62), (.1, -2.95, 2.3, .52), (.5, -3.7, 1.7, .42), (1.3, -4.0, 1.35, .33), (2.05, -3.6, 1.6, .25), (2.2, -3.1, 2.3, .18), (1.9, -2.95, 2.95, .12)]
    k.rope("Body", tail, lambda j, i, n: ("marble", "marble_lit", "marble_shade")[(j // 2) % 3], 9, 2)
    k.crack("Body", tail, None, [(.05, 60), (.12, 95), (.2, 70), (.3, 110), (.42, 80)], .05, "glow_seam", 2)
    t = V(tail[-1][:3])
    k.ring("Body", t + V((.06, -.03, -.12)), (-.4, .2, .9), .2, .07, "gold_lit", 9, 4)
    for sx, l, s in ((-.55, .75, .16), (0, 1.2, .24), (.55, .75, .16)):
        k.leaf("Body", t, t + V((-.3 + sx * .8, .1, l)), s, (.2, 1, 0), ("porphyry_lit", "porphyry", "gold"), .1, belly=.45)
    for i in range(5):
        p = V(spline(tail, 4)[4 + i * 3][:3])
        k.horn("Body", p + V((0, 0, .3 - .03 * i)), p + V((0, -.25, .85 - .09 * i)), .3 - .03 * i, "gold", 0, 4)


def limbs(k):
    for leg, f, sx in (("Leg_F_L", 1.05, 1.15), ("Leg_B_L", -1.55, 1.15)):
        k.form(leg, (sx, f, 2.95), (.08, 0, -1), (0, 1, 0), [
            (0, .45, .5, .5, "marble_lit"), (.5, .66, .78, .72, "marble_lit"), (1.15, .56, .6, .62, "marble"), (1.55, .42, .46, .46, "marble_shade"),
            (2.05, .44, .5, .44, "marble"), (2.5, .56, .72, .5, "marble_lit"), (2.95, .60, .86, .52, "marble_shade")], 9, pair=True)
        x = sx + .12
        k.ring(leg, (x - .02, f, 1.18), (.05, 0, 1), .48, .13, "gold_lit", 10, 4, True)
        k.jewel(leg, (x + .02, f + .58, 1.18), (0, 1, 0), .17, "porphyry_lit", "gold_lit", True, 6)
        k.leaf(leg, (x + .1, f + .1, 2.55), (x + .34, f + .1, 1.55), .36, (1, .2, .2), ("porphyry_lit", "porphyry", "gold"), .13, True, .4)
        for i in (-1, 0, 1):
            k.ball(leg, (x + i * .36, f + .78 - .08 * abs(i), .24), (.22, .32, .24), "marble_lit", True, 6, 4)
            k.horn(leg, (x + i * .38, f + .98 - .08 * abs(i), .26), (x + i * .43, f + 1.36 - .08 * abs(i), .06), .22, "gold", .03, 5, True)
        k.crack(leg, [(sx, f, 2.9, .66), (sx + .1, f, 2.2, .70), (x, f, 1.5, .47)], (1, 0, 0), [(.0, 330), (.3, 300), (.5, 335), (.75, 310), (1, 325)], .05, "glow_seam", 2, pair=True)


# path, head direction, size, jaw, iris, crowned
NECKS = (
    ([(0, 1.0, 2.9, .80), (0, 1.35, 3.9, .74), (0, 1.05, 5.1, .60), (0, .55, 6.2, .52), (0, .55, 7.15, .50), (0, .95, 7.75, .48)], (0, 1, -.16), 1.08, .30, "iris_b", True),
    ([(.62, .95, 2.95, .70), (1.45, 1.45, 3.65, .62), (2.25, 1.25, 4.5, .52), (2.45, .75, 5.35, .46), (2.3, .85, 6.0, .44), (2.35, 1.3, 6.35, .42)], (.30, 1, -.10), .90, .75, "iris", False),
    ([(-.62, .95, 2.95, .70), (-1.5, 1.45, 3.5, .62), (-2.35, 1.35, 4.15, .52), (-2.75, .85, 4.8, .46), (-2.7, .85, 5.4, .44), (-2.7, 1.35, 5.8, .42)], (-.34, 1, -.22), .88, .06, "iris", False),
)


def necks(k):
    for path, aim, size, jaw, iris, crown in NECKS:
        def skin(j, i, m):
            if i in (6, 7, 8):
                return ("marble_lit", "marble_shade")[j % 2]
            return ("marble", "marble_lit")[(j // 2 + i // 3) % 2]
        k.rope("Body", path, skin, 10, 2, lateral=SIDE)
        # Gold mends.
        k.crack("Body", path, SIDE, [(.25, 20), (.34, 48), (.42, 25), (.52, 55), (.6, 30)], .05, "glow_seam", 4)
        k.crack("Body", path, SIDE, [(.42, 25), (.46, -5), (.53, -14)], .042, "glow_seam", 4)
        k.crack("Body", path, SIDE, [(.5, 175), (.58, 150), (.66, 178), (.74, 160)], .05, "glow_seam", 4)
        k.crack("Body", path, SIDE, [(.36, 262), (.43, 286), (.5, 258), (.6, 282), (.68, 266)], .05, "glow_seam", 4)
        fine = spline(path, 4)
        fr = k.frames(fine, lateral=SIDE)
        for i in range(6):
            c, d, s, t = fr[5 + i * 2 + (i > 3)]
            r = fine[5 + i * 2 + (i > 3)][3]
            k.leaf("Body", c + t * r * .85, c + t * (r + .55 - .02 * i) - d * .42, .17, s + d * .01, ("porphyry_lit", "porphyry", "porphyry_dark"), .16, belly=.35)
        c, d, s, t = fr[3 if crown else 4]
        k.ring("Body", c, d, fine[3][3] + .04, .09, "gold", 12, 4)
        dragon(k, V(path[-1][:3]), V(aim), size, jaw, iris, crown)
    # Laurel gorget where the necks part.
    for i in range(7):
        a = (90 + (i - 3) * 25) * pi / 180
        p = V((1.2 * cos(a), 1.42 + .55 * sin(a) - .25, 3.05 - .02 * abs(i - 3)))
        k.leaf("Body", p, p + V((.35 * cos(a), .28, -.95)), .26, (cos(a) * .6, 1, .3), ("gold_lit", "gold", "gold_dark"), .1, belly=.5)
    k.jewel("Body", (0, 2.16, 2.98), (0, 1, .1), .32, "porphyry_lit", "gold_lit", n=8, tall=1.2)


def dragon(k, o, axis, z, jaw, iris, crown):
    """One head: closed form skull, hinged jaw, swept horns and cheek frills. z is its size."""
    at, way = place(o, axis, (0, 0, 1), z)
    k.form("Body", at(0, -.35, .08), way(0, 1, 0), way(0, 0, 1), [tuple(q * z for q in r[:4]) + (r[4], r[5] * z) for r in (
        (0, .40, .42, .38, "marble", 0), (.35, .66, .58, .50, "marble", 0), (.85, .74, .62, .44, "marble_lit", 0), (1.15, .64, .48, .34, "marble", 0),
        (1.42, .50, .33, .26, "marble_lit", -.03), (1.78, .47, .33, .24, "marble", -.03), (2.05, .36, .27, .18, "marble_lit", -.05), (2.16, .20, .14, .1, "marble_shade", -.06))], 10)
    down = -jaw * .55
    k.form("Body", at(0, .30, -.30), way(0, 1, down), way(0, -down, 1), [tuple(q * z for q in r[:4]) + (r[4],) for r in (
        (0, .50, .1, .22, "marble_shade"), (.7, .46, .08, .2, "marble"), (1.2, .38, .07, .16, "marble_lit"), (1.55, .20, .05, .09, "marble_shade"))], 8,
        lambda j, i, slot: "mouth" if i in (0, 1, 2, 3) else slot)
    if jaw > .2:
        k.leaf("Body", at(0, .7, -.34 + down * .3), at(0, 1.7, -.36 + down * 1.2), .13 * z, way(0, .2, 1), ("tongue", "tongue", "mouth"), .05)
        for d, x in ((.8, .36), (1.15, .3), (1.42, .2)):
            for sg in (1, -1):
                q = at(sg * x, d + .1, -.28 + down * (d - .2))
                k.horn("Body", q, q + way(0, .02, .24) * z, .12 * z, "ivory", 0, 4)
    for sg in (1, -1):
        for d, x, h in ((1.5, .40, .32), (1.82, .28, .22), (1.15, .46, .20)):
            k.horn("Body", at(sg * x, d, -.20), at(sg * x * .95, d + .04, -.24 - h), .15 * z, "ivory", 0, 4)
        k.orb("Body", at(sg * .50, .74, .22), .32 * z, way(sg * .55, .84, .06), iris, "ink", slit=True, wide=66, n=9, glint=(-.42, .30), up=way(0, 0, 1))
        # Gold brow, sweeping horns and cheek frills.
        k.leaf("Body", at(sg * .28, 1.22, .36), at(sg * .84, .20, .72), .17 * z, way(sg * .35, .3, 1), ("gold_lit", "gold", "gold_dark"), .16 * z, belly=.5)
        horn = [(*at(sg * .36, .0, .42), .19 * z), (*at(sg * .62, -.45, .80), .15 * z), (*at(sg * .70, -.95, .92), .10 * z), (*at(sg * .62, -1.35, 1.28), .02 * z)]
        k.rope("Body", horn, ["porphyry", "porphyry", "porphyry_lit", "gold", "gold_lit", "gold_lit"], 6, 2)
        for i, (l, h, w) in enumerate(((1.0, .30, .16), (.95, -.08, .16), (.75, -.42, .13))):
            k.leaf("Body", at(sg * .56, .22, .10 - .2 * i), at(sg * (.98 - .08 * i), .2 - l, h), w * z, way(sg, .4, .1), ("porphyry_lit", "porphyry", "gold"), .07, belly=.45)
        k.drop("Body", at(sg * .20, 2.05, .14), (.12 * z, .12 * z, .1 * z), "under")
    k.rope("Body", [(*at(*q), .038 * z) for q in ((.12, 1.6, .24), (.22, 1.25, .40), (.05, 1.02, .52), (.16, .75, .55), (.02, .5, .60))], "glow_seam", 4, 1, jitter=0)
    if crown:
        # A laurel crown marks the elder head.
        for i in range(9):
            a = (i - 4) * 24 * pi / 180
            p = at(.60 * sin(a), .28 - .18 * abs(sin(a)), .20 + .44 * cos(a))
            k.leaf("Body", p, p + way(.42 * sin(a), .16, .30 + .42 * cos(a)) * z, .15 * z, way(sin(a) * .3, 1, .2), ("gold_lit", "gold", "gold_dark"), .08, belly=.5)
        k.jewel("Body", at(0, .62, .66), way(0, .55, 1), .15 * z, "porphyry_lit", "gold_lit", n=6, tall=1.3)
