"""Solstice, guardian of the Celestial Kingdom. The flying moon calf with feathered wings and a star halo: layered plumage,
constellation inlays, crescent brow, starred whiskers, crystal horns and a sun and moon riding the halo."""
from math import sin, cos, pi, radians
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Solstice"
FAMILY = "skywhale"
PALETTE = dict(indigo="2b1d68", night="1b1246", blue="1c6fc4", azure="3ba2ea", jade="35d6bd", mint="9af3e0", cream="fff0cb", gold="f5b130", shine="ffdf86", amber="c2741a", rose="ff8fb4", ink="150e33",
               white="ffffff", glow_star="fff0a0", glow_jade="5affe0", glow_iris="8f5cff")
BODY = ((0, 0, 4.7), (4.75, 5.0, 4.35))
SKULL = ((0, 1.5, 4.8), (4.72, 4.05, 4.3))
BELLY = ((0, 2.0, 3.35), (3.9, 3.9, 3.2))
EYE = (2.15, 4.75, 5.35)
TAIL = [(0, -3.6, 4.9), (0, -5.6, 5.15), (0, -7.3, 5.9), (0, -8.6, 7.0), (0, -9.4, 8.4)]
WING = [(3.7, -.2, 6.3), (6.3, -.5, 7.5), (8.5, -1.2, 7.6), (10.3, -2.2, 7.0)]
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, 0, 4.8), Head=(0, 1.0, 4.8), Jaw=(0, 3.4, 3.6), Halo=(0, .9, 12.7), Lid_L=EYE, Horn_L=(1.6, 1.8, 8.6), Whisker1_L=(1.8, 5.1, 3.4), Whisker2_L=(4.0, 5.3, 2.5),
              Fluke_L=(.4, -9.3, 8.3), Fin_L=(3.4, -1.4, 2.6))
for i, q in enumerate(TAIL[:-1]):
    PIVOTS["Tail%d" % (i + 1)] = q
for i, q in enumerate(WING[:-1]):
    PIVOTS["Wing%d_L" % (i + 1)] = q
MOTION = dict(gait="float", design_speed_walk=6.2, design_speed_run=34, stride_walk=1, stride_run=1, scale=1.3, roar=22)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Halo", (0, .9, 12.9), (0, 0, 1)), ("Mouth", "Jaw", (0, 5.9, 3.4), (0, 1, .1)), ("FootL", "Wing3_L", (9.8, -2.6, 6.8), (0, -1, -.3)),
    ("FootR", "Wing3_R", (-9.8, -2.6, 6.8), (0, -1, -.3)), ("Back", "Hips", (0, -1, 1.2), (0, -.4, -1)), ("Gem", "Head", (0, 5.0, 7.6), (0, 1, .2)),
    ("TailTip", "Tail4", TAIL[-1], (0, -1, .2)), ("Impact", "Root", (0, 5.4, .2), (0, 0, 1))]]
CLEARANCE = []
STYLE = dict(
    ambient=[dict(name="HaloStars", anchor="Crown", color="fff0a0", size=.6, speed=[.8, 2.4], spread=80, rates=[4, 18, 14]),
             dict(name="WakeStars", anchor="TailTip", color="9af3e0", size=.75, speed=[1, 3], spread=40, accel=[0, -.4, 0], life=[1, 2], rates=[5, 10, 26]),
             dict(name="Starfall", anchor="Back", color="cfe0ff", size=.5, speed=[.6, 2], spread=70, accel=[0, -1.4, 0], life=[.9, 1.6], rates=[4, 14, 18])],
    dust=dict(color="dfe9ff"), roar=dict(anchor="Mouth", color="fff0a0", ring="5affe0", size=1.8),
    impact=dict(anchor="Impact", color="cfe0ff", ring="fff0a0", size=1.7), light=dict(anchor="Crown", color="ffeeb0", range=18, levels=[.9, 3, 2.3]))


def build(b):
    f = Shapes(b)
    ball, tube, ring, leaf = f.ball, f.tube, f.ring, f.leaf

    # body: banded night gradient, cream throat with grooves
    f.loft("Hips", (0, 3.0, 4.75), [(0, 4.3, 3.9, "indigo"), (1.4, 4.65, 4.2, "indigo"), (2.8, 4.75, 4.25, "indigo"), (4.0, 4.45, 3.95, "blue"), (5.2, 3.7, 3.3, "blue"), (6.2, 2.9, 2.6, "azure", 0, .02), (7.0, 2.2, 2.0, "jade", 0, .1)],
           (0, -1, 0), (0, 0, 1), 22)
    ball("Head", *SKULL, "indigo", n=22, k=12)
    ball("Head", *BELLY, "cream", n=20, k=11)
    f.seam("Head", SKULL, BELLY, .13, "gold", 30, cut=1.4)
    for x in (.0, 1.0, 1.95):
        pts = []
        for e in range(6, 66, 10):
            p, n = on_ball(BELLY, 90, -e)
            k = (1 - (x / 3.9) ** 2) ** .5
            pts.append(Vector((x, 2.0 + (p.y - 2.0) * k, 3.35 + (p.z - 3.35) * k)) + n * .03)
        tube("Head", pts, [.03, .09, .1, .1, .09, .03], ["amber"], 4, x > 0)

    def star_on(bone, body, az, el, r, pair=True, slot="glow_star"):
        p, n = on_ball(body, az, el, .05)
        f.star(bone, p, n, r, slot, .12, 4, .38, pair=pair)
        return p
    # constellations on the flanks and brow
    chain = [star_on("Head", SKULL, az, el, r) for az, el, r in ((-6, 20, .34), (8, 38, .26), (26, 30, .4), (34, 50, .24))]
    for p, q in zip(chain[:-1], chain[1:]):
        f.vein("Head", SKULL, [p, p.lerp(q, .5), q], .045, "mint", True)
    for i in range(5):
        p, n = on_ball(SKULL, 62 - 9 * i, 36 + 3 * i, .02)
        ball("Head", p, (.16 - .015 * i,) * 3, "cream", True, 5, 3)
    H = ((0, -.6, 4.75), (4.72, 5.2, 4.2))
    chain = [star_on("Hips", H, az, el, r) for az, el, r in ((-22, 24, .3), (-34, 38, .42), (-48, 28, .26), (-56, 44, .34))]
    for p, q in zip(chain[:-1], chain[1:]):
        f.vein("Hips", H, [p, p.lerp(q, .5), q], .045, "mint", True)

    # face
    look = (.3, 1, .03)
    f.cap("Head", EYE, 1.36, look, 70, "night", True, 14, 2)
    f.eye("Head", "Lid_L", Vector(EYE) + Vector((.05, .12, 0)), 1.28, look, "glow_iris", "indigo", stern=.24, open_=46)
    tube("Head", [(1.05, 5.75, 7.0), (1.9, 5.65, 7.35), (3.0, 4.95, 7.45), (3.8, 4.0, 7.1)], [.09, .2, .18, .04], ["gold", "shine"], 6, True)
    ball("Head", (3.05, 4.9, 3.95), (.7, .36, .36), "rose", True, 8, 5)
    tube("Head", [(0, 5.95, 3.95), (.6, 5.88, 3.72), (1.3, 5.6, 3.85), (1.7, 5.35, 4.15)], [.08, .1, .09, .03], ["ink"], 4, True)
    ball("Jaw", (0, 4.4, 3.05), (1.75, 1.45, .75), "cream", n=14, k=6)
    ball("Jaw", (0, 4.6, 3.4), (1.35, 1.2, .42), "ink", n=12, k=5)
    ball("Jaw", (0, 4.8, 3.5), (.8, .85, .3), "rose", n=9, k=4)
    # crescent brow crest
    pts = [Vector((1.12 * cos(radians(t)), 5.25, 8.0 + 1.12 * sin(radians(t)))) for t in range(-215, 36, 25)]
    pts += [Vector((.92 * cos(radians(t)), 5.25, 8.34 + .92 * sin(radians(t)))) for t in range(10, -200, -30)]
    f.slab("Head", pts, .3, "shine", "gold", normal=(0, 1, .35))
    f.star("Head", (0, 5.35, 8.55), (0, 1, .35), .62, "glow_star", .16, 5, .45)

    # antler horns
    tube("Horn_L", [(1.4, 1.8, 8.4), (2.2, 1.9, 9.6), (2.95, 1.75, 10.6), (3.1, 1.4, 11.7), (2.85, 1.0, 12.6)], [.72, .58, .42, .27, .02], ["amber", "gold", "cream", "shine"], 9, True)
    tube("Horn_L", [(2.6, 1.85, 10.1), (3.8, 2.0, 10.7), (4.3, 1.9, 11.6)], [.34, .24, .02], ["gold", "cream"], 7, True)
    for t, r in (((1.85, 1.85, 9.1), .7), ((2.5, 1.85, 10.0), .56)):
        ring("Horn_L", t, (.55, .05, 1), r, .11, "shine", 10, 4, True)
    ball("Horn_L", (4.3, 1.9, 11.65), (.24, .24, .24), "glow_jade", True, 6, 4)
    # starred whiskers
    tube("Whisker1_L", [(1.7, 5.2, 3.45), (2.8, 5.55, 2.75), (4.0, 5.3, 2.5)], [.12, .14, .12], ["gold"], 6, True)
    tube("Whisker2_L", [(4.0, 5.3, 2.5), (5.1, 4.8, 2.6), (5.75, 4.3, 3.2)], [.12, .1, .06], ["gold"], 6, True)
    f.star("Whisker2_L", (5.85, 4.25, 3.4), (.3, 1, 0), .55, "glow_star", .16, 5, .45, "gold", True)

    # halo with stars, sun and crescent moon
    h = Vector((0, .9, 12.7))
    ring("Halo", h, (0, 0, 1), 3.0, .2, "glow_star", 28, 6)
    ring("Halo", h, (0, 0, 1), 2.5, .08, "gold", 22, 4)
    for i in range(6):
        a = 2 * pi * i / 6
        d = Vector((cos(a), sin(a), 0))
        if i == 0:
            ball("Halo", h + d * 3.0, (.62, .62, .62), "shine", n=10, k=6)
            for j in range(8):
                g = 2 * pi * j / 8
                t = Vector((-d.y, d.x, 0)) * cos(g) + Vector((0, 0, 1)) * sin(g)
                tube("Halo", [h + d * 3.0 + t * .55, h + d * 3.0 + t * 1.1], [.18, .02], ["gold"], 4)
        elif i == 3:
            s = Vector((-d.y, d.x, 0))
            q = h + d * 3.0
            arc = [q + (s * cos(radians(t)) + Vector((0, 0, 1)) * sin(radians(t))) * .82 for t in range(50, 311, 26)]
            arc += [q + s * .28 + (s * cos(radians(t)) + Vector((0, 0, 1)) * sin(radians(t))) * .62 for t in range(285, 74, -30)]
            f.slab("Halo", arc, .24, "mint", "glow_jade", normal=d)
        else:
            f.star("Halo", h + d * 3.0, d, .55, "cream", .16, 5, .45, "gold")

    # wings: arm, three layers of plumage per section
    up = Vector((0, 0, 1))
    for i in range(3):
        bone = "Wing%d_L" % (i + 1)
        p, q = map(Vector, WING[i:i + 2])
        r, s = (.95, .7, .5, .22)[i:i + 2]
        tube(bone, [p.lerp(q, -.12), p.lerp(q, .5), p.lerp(q, 1.05)], [r * .9, (r + s) * .52, s * .9], ["indigo", "blue"], 9, True)
        ball(bone, p, (r * 1.02,) * 3, "indigo", True, 9, 6)
        ring(bone, p.lerp(q, .16), q - p, r * .98, .13, "gold", 10, 4, True)
        count = (4, 4, 5)[i]
        for j in range(count):
            t = (j + .5) / count
            o = p.lerp(q, t)
            splay = (i + t) / 3
            d = Vector((.12 + 1.15 * splay ** 1.6, -1, -.16 - .12 * splay)).normalized()
            long = (4.3, 4.9, 4.6)[i] * (1 - .12 * abs(t - .4)) * (.82 if i == 2 and j == count - 1 else 1)
            leaf(bone, o - up * .12, o + d * long, .62, up, ("blue", "indigo", "night") if j % 2 else ("azure", "blue", "indigo"), .16, True, .55)
            leaf(bone, o + d * long * .74 - up * .06, o + d * long * 1.08, .3, up, ("shine", "gold", "amber"), .16, True, .4)
            leaf(bone, o + up * .12, o + d * long * .62 + up * .18, .56, up, ("jade", "azure", "blue"), .15, True, .5)
            leaf(bone, o + up * .3 + Vector((0, .3, 0)), o + d * long * .34 + up * .36, .5, up, ("cream", "mint", "jade"), .15, True, .5)
    # pectoral fins
    for i in range(3):
        d = Vector((1.0 - .22 * i, -.75 - .25 * i, -.5 - .1 * i)).normalized()
        leaf("Fin_L", (3.2, -1.2 - .4 * i, 2.7), Vector((3.2, -1.2 - .4 * i, 2.7)) + d * (2.7 - .3 * i), .55, (.4, 0, 1), ("azure", "blue", "indigo") if i else ("jade", "azure", "blue"), .2, True)

    # tail segments with jade bands and a dorsal row of stars
    rad = [2.35, 1.75, 1.25, .85, .5]
    slots = [("blue", "azure"), ("indigo", "blue"), ("blue", "azure"), ("indigo", "blue")]
    for i in range(4):
        bone = "Tail%d" % (i + 1)
        p, q = map(Vector, TAIL[i:i + 2])
        tube(bone, [p.lerp(q, -.12), p.lerp(q, .45), p.lerp(q, 1.08)], [rad[i] * .92, (rad[i] + rad[i + 1]) * .52, rad[i + 1] * .92], slots[i], 14)
        ball(bone, p, (rad[i] * 1.0,) * 3, slots[i][0], n=12, k=7)
        ring(bone, p.lerp(q, .5), q - p, (rad[i] + rad[i + 1]) * .51, .16, "jade" if i % 2 else "gold", 16, 4)
        d = (q - p).normalized()
        n = (up - d * d.z).normalized()
        leaf(bone, p.lerp(q, .75) + n * rad[i] * .75, p.lerp(q, .15) + n * (rad[i] + 1.15), .42, -d, ("shine", "gold", "amber"), .2)
    # flukes
    o = Vector((.2, -9.3, 8.3))
    for i, (tip, w, tones) in enumerate([((3.9, -10.6, 11.0), .95, ("azure", "blue", "indigo")), ((4.3, -11.0, 9.4), .8, ("jade", "azure", "blue")), ((2.4, -10.2, 11.9), .7, ("blue", "indigo", "night")), ((3.2, -11.3, 8.3), .6, ("mint", "jade", "azure"))]):
        leaf("Fluke_L", o, tip, w, (0, .6, .8), tones, .26, True, .5)
        t = Vector(tip)
        leaf("Fluke_L", o.lerp(t, .8), o.lerp(t, 1.1), .3, (0, .6, .8), ("shine", "gold", "amber"), .2, True, .4)
    ball("Tail4", TAIL[-1], (.55, .55, .55), "glow_jade", n=8, k=5)
