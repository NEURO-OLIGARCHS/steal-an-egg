"""Sunshell, guardian of the Sunbaked Savanna. The gilded sun scarab with turquoise inlays: working wing cases carved with half a
sun each, a jewelled thorax, a forked horn, mandibles and six armoured legs."""
from math import sin, cos, pi, radians
from mathutils import Vector
from generators.forms import Shapes, on_ball

NAME = "Sunshell"
FAMILY = "beetle"
PALETTE = dict(gold="eda31f", shine="ffd467", amber="c06f14", umber="7a3f14", indigo="2a1d5c", violet="5b34a6", lilac="8a5fd6", teal="17a896", aqua="4fe0c8", cream="ffe9b4", rose="f4749a", ink="150d28",
               white="ffffff", glow_sun="ffc13a", glow_aqua="35ffdc", glow_eye="ffd84f")
THORAX = ((0, 3.9, 4.9), (3.75, 2.0, 2.75))
SKULL = ((0, 6.2, 4.6), (2.45, 1.85, 2.0))
EYE = (1.12, 7.35, 5.15)
LEGS = dict(A=((2.5, 4.2, 3.3), (5.1, 5.7, 4.6), (6.1, 7.3, .55)), B=((3.5, .4, 3.2), (6.2, .7, 4.7), (7.4, .9, .55)), C=((3.2, -3.2, 3.2), (5.7, -4.6, 4.6), (6.7, -6.4, .55)))
PIVOTS = dict(Root=(0, 0, 0), Hips=(0, -.6, 4.0), Chest=(0, 2.8, 4.4), Head=(0, 5.0, 4.6), Horn=(0, 6.6, 6.0), Core=(0, -1.2, 5.5), Lid_L=EYE, Mandible_L=(1.05, 7.2, 3.6),
              Antenna1_L=(1.05, 6.8, 6.1), Antenna2_L=(2.35, 7.7, 7.6), Shell_L=(.5, 2.4, 7.0), Wing_L=(1.0, 2.0, 5.9))
for row, pts in LEGS.items():
    for stem, q in zip(("Femur", "Tibia", "Claw"), pts):
        PIVOTS["%s%s_L" % (stem, row)] = q
MOTION = dict(gait="tripod", design_speed_walk=6, design_speed_run=26, stride_walk=1.9, stride_run=3.2, scale=1.36, time_walk=22 / 30, time_run=12 / 30, lift=.85, roar=20)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Horn", (0, 8.6, 11.0), (0, 0, 1)), ("Mouth", "Head", (0, 8.6, 3.6), (0, 1, 0)), ("FootL", "ClawA_L", (6.1, 7.3, .1), (0, 0, 1)),
    ("FootR", "ClawA_R", (-6.1, 7.3, .1), (0, 0, 1)), ("Back", "Core", (0, -1.4, 7.6), (0, 0, 1)), ("Gem", "Core", (0, -1.2, 6.6), (0, 0, 1)),
    ("TailTip", "Hips", (0, -6.2, 4), (0, -1, .4)), ("Impact", "Root", (0, 8.6, .2), (0, 0, 1))]]
CLEARANCE = []
STYLE = dict(
    ambient=[dict(name="SunMotes", anchor="Back", color="ffd467", size=.65, speed=[1, 3], spread=70, rates=[4, 22, 20]),
             dict(name="HornGlow", anchor="Crown", color="35ffdc", size=.5, speed=[.6, 1.8], spread=60, rates=[2.5, 12, 10])],
    dust=dict(color="e6bf80"), roar=dict(anchor="Back", color="ffd467", ring="ffb52e", size=1.8),
    impact=dict(anchor="Impact", color="ffe0a0", ring="ffc13a", size=1.6), light=dict(anchor="Gem", color="ffbf4a", range=17, levels=[.7, 3.2, 2.4]))


def build(b):
    f = Shapes(b)
    ball, tube, ring, leaf = f.ball, f.tube, f.ring, f.leaf

    # abdomen: segmented violet underside, glowing core under the cases
    ball("Hips", (0, -1.0, 3.75), (4.65, 5.1, 1.75), "indigo", n=22, k=9, low=("violet", .42))
    for y in (-4.2, -2.8, -1.4, 0, 1.3):
        w = 4.65 * (1 - ((y + 1.0) / 5.1) ** 2) ** .5
        ring("Hips", (0, y, 3.75), (0, 1, 0), w * .985, .15, "lilac", 18, 4, squash=1.75 / 4.65)
    ball("Core", (0, -1.4, 5.0), (2.4, 2.7, 1.35), "glow_sun", n=14, k=6)
    ball("Hips", (0, -.8, 4.6), (4.1, 4.6, 1.5), "indigo", n=16, k=6)

    # wing cases: half domes with relief ridges, enamel panels and half a sun each
    def dome(a, e, lift=0.0):
        """a: -90 tail to 90 front around the +x side, e: elevation; degrees."""
        a, e = radians(a), radians(e)
        k = 1 + lift / 5
        return Vector((max(.06, 5.35 * cos(a) * cos(e) * k), -1.0 + 5.75 * sin(a) * cos(e) * k, 4.15 + 4.15 * sin(e) * k))
    A = [-90, -78, -62, -44, -24, -4, 16, 36, 56, 78]
    E = [-4, 5, 17, 32, 48, 63, 76, 86]
    grid = [[dome(a, e) for e in E] for a in A]
    f.sheet("Shell_L", grid, .3, lambda i, j, front: "umber" if i < 0 else "amber" if j == 0 or i in (0, 8) else ("gold" if (i + j) % 2 else "gold"), True)
    rim = [dome(a, -4, .06) for a in A]
    tube("Shell_L", rim, [.2] * len(rim), ["shine", "gold"], 5, True)
    for a in (-44, -4, 34):
        tube("Shell_L", [dome(a, e, .07) for e in (6, 20, 36, 52, 66)], [.05, .14, .16, .13, .04], ["shine"], 5, True)
    for a, e, r, tall in ((-24, 26, .82, 1.3), (16, 26, .78, 1.25), (-64, 24, .6, 1.2), (50, 24, .55, 1.2)):
        p, n = dome(a, e, .06), None
        q, w = dome(a + 4, e), dome(a, e + 4)
        n = (q - dome(a, e)).cross(w - dome(a, e)).normalized()
        n = n if n.x + n.z > 0 else -n
        f.jewel("Shell_L", p, n, r, "teal" if r > .7 else "aqua", "shine", True, 8, tall=tall)
    # half sun relief on the seam
    c, n = dome(-90 + 90, 90), Vector((0, 0, 1))
    for i in range(7):
        a = radians(-84 + 28 * i)
        d = Vector((cos(a), sin(a), 0))
        def top(r, d=d):
            x, y = d.x * r, d.y * r
            return Vector((x + .05, -1.0 + y, 4.15 + 4.15 * (1 - (x / 5.35) ** 2 - (y / 5.75) ** 2) ** .5 + .16))
        leaf("Shell_L", top(1.05), top(2.75 if i % 2 else 2.3), .32, (0, 0, 1), ("shine", "cream", "amber"), .14, True)
    pts = [Vector((.03 + 1.0 * cos(radians(t)), -1.0 + 1.0 * sin(radians(t)), 8.36)) for t in range(-90, 91, 30)]
    f.slab("Shell_L", pts, .3, "glow_sun", "shine", True, normal=(0, 0, 1))

    # hind wings folded under the cases
    f.slab("Wing_L", [(.5, 2.0, 5.95), (1.7, 1.6, 5.95), (3.3, -1.0, 5.95), (3.1, -3.6, 5.95), (1.9, -5.0, 5.95), (.9, -3.6, 5.95)], .12, "glow_sun", "shine", True, normal=(0, 0, 1))
    for q in ((3.0, -3.2), (2.0, -4.6), (3.0, -1.0)):
        tube("Wing_L", [(.8, 1.7, 6.06), (q[0], q[1], 6.06)], [.12, .05], ["amber"], 4, True)

    # thorax shield
    ball("Chest", *THORAX, "indigo", n=20, k=10)
    ring("Chest", (0, 2.75, 4.95), (0, 1, .06), 3.45, .3, "gold", 24, 5, squash=.76)
    ring("Chest", (0, 5.0, 4.75), (0, 1, 0), 2.85, .24, "shine", 20, 5, squash=.76)
    for i, (az, el) in enumerate(((90, 58), (52, 42), (22, 28))):
        p, n = on_ball(THORAX, az, el, .05)
        f.jewel("Chest", p, n, .62 if i == 0 else .48, "glow_aqua" if i == 0 else "teal", "gold", i > 0, 8)
        if i:
            s = Vector((0, 0, 1)).cross(n).normalized()
            f.plate("Chest", p - n.cross(s) * 1.1, s * .55, -n.cross(s) * .6, n * .2, ("lilac", "violet", "indigo"), "gold")
    for x, z, h in ((3.4, 6.1, 1.0), (3.75, 5.0, .9)):
        tube("Chest", [(x - .4, 3.9, z - .3), (x + h * .75, 3.6, z + h * .45)], [.42, .02], ["gold", "shine"], 6, True)

    # head
    ball("Head", *SKULL, "indigo", n=18, k=10)
    ball("Head", (0, 7.35, 4.0), (1.5, .85, .85), "violet", n=12, k=6)
    tube("Head", [(0, 7.95, 4.35), (.5, 7.92, 4.12), (.95, 7.65, 4.3)], [.07, .1, .04], ["ink"], 4, True)
    ball("Head", (2.0, 7.05, 4.2), (.42, .28, .3), "rose", True, 8, 5)
    look = (.24, 1, .06)
    f.cap("Head", EYE, .97, look, 74, "gold", True, 14, 2)
    f.eye("Head", "Lid_L", Vector(EYE) + Vector((.03, .12, 0)), .98, look, "glow_eye", "violet", stern=.36, open_=50)
    tube("Head", [(.4, 7.75, 6.0), (1.1, 7.75, 6.35), (2.0, 7.2, 6.55), (2.55, 6.4, 6.4)], [.1, .22, .2, .05], ["gold", "shine"], 6, True)
    ring("Head", (0, 5.35, 4.65), (0, 1, 0), 2.25, .2, "gold", 18, 4, squash=.82)
    # mandibles
    tube("Mandible_L", [(1.0, 7.1, 3.45), (1.75, 8.1, 3.15), (1.75, 9.2, 3.05), (.95, 9.95, 3.2)], [.42, .4, .28, .03], ["amber", "gold", "shine"], 7, True)
    for t in ((1.45, 8.55, 3.1, .85, 8.8, 3.1), (1.4, 9.2, 3.08, .85, 9.35, 3.1)):
        tube("Mandible_L", [t[:3], t[3:]], [.2, .02], ["cream"], 5, True)
    # forked horn
    horn = [(0, 6.9, 5.9), (0, 7.75, 7.2), (0, 8.35, 8.6), (0, 8.55, 9.8)]
    tube("Horn", horn, [.85, .68, .52, .42], ["amber", "gold", "gold"], 9)
    tube("Horn", [(0, 8.45, 9.5), (.55, 8.65, 10.25), (.95, 8.35, 11.15), (.8, 7.8, 11.75)], [.36, .32, .22, .02], ["gold", "shine"], 7, True)
    for t in (.25, .55, .85):
        p = Vector(horn[1]).lerp(Vector(horn[2]), t)
        ring("Horn", p, (0, .4, 1), .72 - .16 * t, .11, "shine", 10, 4)
    f.jewel("Horn", (0, 8.95, 9.35), (0, 1, -.1), .42, "glow_aqua", "shine", n=6, tall=1.4)
    for x, y, z in ((.62, 7.3, 6.7), (.55, 7.95, 7.9)):
        tube("Horn", [(x * .6, y, z), (x * 2.0, y + .1, z + .65)], [.24, .02], ["shine"], 5, True)
    # antennae with fan clubs
    a1, a2, a3 = PIVOTS["Antenna1_L"], PIVOTS["Antenna2_L"], (3.35, 8.1, 9.2)
    tube("Antenna1_L", [a1, a2], [.17, .13], ["violet"], 6, True)
    ball("Antenna2_L", a2, (.22, .22, .22), "gold", True, 6, 4)
    tube("Antenna2_L", [a2, a3], [.13, .1], ["violet"], 6, True)
    for i in range(3):
        d = Vector((.45 - .42 * i, .1, .75 - .1 * abs(i - 1)))
        leaf("Antenna2_L", a3, Vector(a3) + d * 1.25, .2, (0, 1, 0), ("glow_aqua", "glow_aqua", "teal"), .14, True)

    # legs
    for row, pts in LEGS.items():
        t, k, c = map(Vector, pts)
        bone = "%s" + row + "_L"
        ball(bone % "Femur", t, (.8, .8, .75), "violet", True, 9, 5)
        tube(bone % "Femur", [t, t.lerp(k, .35), t.lerp(k, .75), k], [.52, .72, .62, .42], ["indigo", "violet", "indigo"], 9, True)
        d = (k - t).normalized()
        up = (Vector((0, 0, 1)) - d * d.z).normalized()
        f.plate(bone % "Femur", t.lerp(k, .62) + up * .62, d.cross(up) * .55, d * -.85, up * .24, ("shine", "gold", "amber"), "shine")
        ball(bone % "Tibia", k, (.56, .56, .56), "gold", True, 9, 6)
        tube(bone % "Tibia", [k, k.lerp(c, .3), k.lerp(c, .85), c], [.42, .54, .36, .3], ["indigo", "violet", "gold"], 8, True)
        o = Vector((k.x - t.x, k.y - t.y, 0)).normalized()
        for h in (.35, .58):
            q = k.lerp(c, h) + o * .35
            tube(bone % "Tibia", [q, q + o * .75 + Vector((0, 0, -.2))], [.22, .02], ["shine"], 5, True)
        ring(bone % "Tibia", k.lerp(c, .8), c - k, .42, .12, "aqua", 9, 4, True)
        ball(bone % "Claw", c, (.4, .4, .4), "amber", True, 8, 5)
        side = Vector((-o.y, o.x, 0))
        for g in (-1, 1):
            tube(bone % "Claw", [c, c + o * .75 + side * .42 * g + Vector((0, 0, -.1)), c + o * 1.25 + side * .5 * g + Vector((0, 0, -.5))], [.3, .22, .03], ["gold", "shine"], 6, True)
