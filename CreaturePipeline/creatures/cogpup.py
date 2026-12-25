"""Cogbug (asset key Cogpup), a wind-up ladybird: enamel wing cases with gear spots, a brass key and spring antennae."""
from math import asin, cos, degrees, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit, oval

PALETTE = {
    "shell": "f2502c", "shell_light": "ff7a3d", "shell_dark": "b8321f", "shell_edge": "8a2422",
    "iron": "434a5e", "iron_light": "68748c", "iron_dark": "2b3040", "steel": "9fb0c4",
    "brass": "e3a53c", "brass_light": "ffd675", "brass_dark": "a56a25",
    "ink": "1b1a29", "white": "ffffff", "iris": "1fa8c9", "iris_light": "7ff3ff", "spark": "ffffff", "cheek": "ff9a5a", "mouth": "6a2130",
    "glow_cyan": "5ff0ff", "glow_amber": "ffb347",
}
PIVOTS = {"Leg_F_L": (1.55, 1.35, 1.75), "Leg_F_R": (-1.55, 1.35, 1.75), "Leg_B_L": (1.6, -1.75, 1.75), "Leg_B_R": (-1.6, -1.75, 1.75)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))
DOME = ((0, -.85, 2.35), (3.0, 3.3, 3.55))


def dome(a, e, lift=0):
    """Point and normal on the wing cases; a = -90 tail, 90 front; e = elevation; degrees."""
    a, e = radians(a), radians(e)
    d = Vector((cos(a) * cos(e), sin(a) * cos(e), sin(e)))
    c, r = DOME
    n = Vector((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
    return Vector((c[0] + d.x * r[0], c[1] + d.y * r[1], c[2] + d.z * r[2])) + n * lift, n


def build(b):
    k = Kit(b)
    B = "Body"

    # Iron chassis under the enamel shell.
    k.block(B, (0, -.85, 1.95), (5.1, 5.7, 1.5), "iron", .5, 2, bot=(.82, .86), bands=((.4, "iron_dark"),))
    k.ring(B, (0, -.85, 2.42), (0, 0, 1), 3.12, .27, "brass", 20, 5, up=(0, 1, 0), squash=1.1)
    for i in range(10):
        a = 2 * pi * (i + .5) / 10
        k.rivet(B, (3.36 * cos(a), -.85 + 3.68 * sin(a), 2.42), (cos(a), sin(a), 0), .17, "brass_light", n=6)

    # Two wing cases, each a smooth half dome with a dark lip, opened a finger wide along the seam.
    cols = [-88, -64, -40, -14, 14, 40, 64, 88]
    rows = [2, 17, 33, 50, 67, 86]
    grid = []
    for a in cols:
        line = []
        for e in rows:
            p, n = dome(a, e)
            p.x = max(p.x, 0) + .1
            line.append(p)
        grid.append(line)
    k.sheet(B, grid, .34, lambda i, j, front: "shell_dark" if i < 0 else "shell_dark" if j == 0 else "shell_light" if j >= 3 else "shell", True)
    k.block(B, (0, -.85, 4.0), (.5, 5.3, 2.9), "iron_dark", .3, 1, top=(1, .5))
    for a, e, r in ((22, 30, 1.0), (-34, 24, .86), (-20, 60, .74), (52, 58, .5)):
        p, n = dome(a, e, .13)
        p.x += .1
        with k.on(p, n):
            k.gear(B, (0, .03, 0), (0, 1, 0), r, .22, "iron_dark", 7, "iron", True)
            k.chip(B, oval(r * 1.02, r * 1.02, 8, 2), .2, "iron_light", .08, .22, True)
            k.chip(B, oval(r * .52, r * .52, 6, 2), .2, "brass_light", .08, .33, True)

    # Head: iron helmet, wide friendly eyes, brass brow band and jaw.
    with k.at((0, 2.95, 3.1), (4, 0, 0), 1.17):
        k.block(B, (0, 0, 0), (3.75, 2.2, 2.9), "iron", .85, 2, top=.92, bands=((.28, "iron_dark"),))
        k.block(B, (0, -.65, .1), (4.05, .7, 3.05), "brass", .3, 2, top=.92)
        k.eyes(B, (.9, 1.22, .26), 1.3, 1.44, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=9, look=(-.07, 0), lid="iron_light",
               cover=.12, slope=.1, iris=.78, pupil=.44, rim=.14)
        k.block(B, (0, 1.12, -.95), (2.1, .5, .72), "iron_light", .2, 1)
        k.grin(B, (0, 1.4, -.82), .9, .36, "mouth", "cheek", "white")
        k.dot(B, (1.45, 1.06, -.72), (.4, 1, 0), (.5, .36), "cheek", .06, pair=True)
        k.block(B, (0, .95, 1.22), (1.0, .5, .5), "brass", .14, 1)
        k.rivet(B, (0, 1.22, 1.24), (0, 1, 0), .15, "brass_light")
        for x in (1.2, 1.62):
            k.rivet(B, (x, -.18, 1.32 - (x - 1.2) * .4), (.3, .5, 1), .13, "brass_light", True)
        # Spring antennae with glowing bulbs.
        root, tip = Vector((.85, .1, 1.35)), Vector((1.55, .5, 3.05))
        k.tube(B, [root - Vector((0, 0, .1)), root + (tip - root) * .16], [.34, .27], ["brass_dark"], 8, True)
        k.limb(B, [root, root.lerp(tip, .5) + Vector((.12, -.05, 0)), tip], [.09, .09, .09], ["iron_dark"], 0, True, tip=0)
        k.coil(B, root.lerp(tip, .14), tip, .2, .06, "steel", 4, 6, True)
        k.tube(B, [tip - Vector((.05, .02, .12)), tip + Vector((.03, .01, .06))], [.24, .3], ["brass"], 8, True)
        k.ball(B, tip + Vector((.12, .06, .38)), (.4, .4, .42), "glow_cyan", True, 8, 5)

    # Six stubby legs: the middle pair is braced to the chassis.
    for bone, x, f, yaw in (("Leg_F_L", 1.75, 1.35, 22), ("Leg_B_L", 1.8, -2.3, -24), (B, 2.35, -.6, 0)):
        with k.at((x, f, 0), (0, 0, yaw)):
            k.tube(bone, [(0, 0, 1.9), (.04, 0, 1.0)], [.46, .4], ["iron_light"], 8, True)
            k.tube(bone, [(.04, 0, 1.12), (.12, 0, .55)], [.44, .5], ["brass"], 8, True)
            k.block(bone, (.16, .22, .3), (1.15, 1.45, .6), "iron_dark", .24, 1, top=.86, pair=True)
            k.dot(bone, (.16, .93, .28), (0, 1, .2), (.8, .34), "iron_light", .08, pair=True)

    # Winding key on the back.
    p, n = dome(-90, 47)
    with k.at(p + n * .1, (0, 0, 180)):
        with k.at((0, 0, 0), (43, 0, 0)):
            k.tube(B, [(0, -.5, 0), (0, .2, 0), (0, .22, 0), (0, 1.3, 0)], [.62, .62, .3, .3], ["brass_dark", "brass_dark", "steel"], 10)
            k.ring(B, (0, .2, 0), (0, 1, 0), .6, .13, "brass_light", 12, 4)
            for s in (1, -1):
                k.ring(B, (0, 1.75, .98 * s), (1, 0, 0), .76, .27, "brass", 12, 5, up=(0, 0, 1))
            k.block(B, (0, 1.62, 0), (.52, .72, .9), "brass_light", .16, 1)
            k.rivet(B, (.24, 1.62, 0), (1, 0, 0), .19, "glow_amber", True)
    # Exhaust slots and a tail lamp keep the rear busy.
    for s in (.95, 1.6):
        with k.on(dome(-90 + 24 * s, 8, .24)[0], dome(-90 + 24 * s, 8)[1]):
            k.panel(B, [(-.22, -.34), (.22, -.34), (.22, .34), (-.22, .34)], .2, "glow_amber", "iron_dark", .08, True)
    k.report()
