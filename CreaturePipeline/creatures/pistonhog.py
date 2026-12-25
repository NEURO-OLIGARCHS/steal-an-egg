"""Pistonhog, a steam boar: iron hide, copper snout, riveted tusks, piston shoulders and smoking exhaust stacks."""
from math import cos, pi, sin

from mathutils import Vector

from creatures._middle_kit import Kit, oval

PALETTE = {
    "iron": "4a4550", "iron_light": "6b6470", "iron_dark": "332f3b", "soot": "221f2a",
    "copper": "d8703a", "copper_light": "ff9f5c", "copper_dark": "984424",
    "brass": "dea33a", "brass_light": "ffd978", "steel": "b9c3cf", "steel_dark": "7f8b9c",
    "ivory": "fff0cd", "ivory_shade": "e2bf86", "ink": "17141f", "white": "fff6dc", "iris": "f0761e", "iris_light": "ffd04f", "spark": "ffffff",
    "mouth": "4d1a20", "smoke": "cfc9c6", "glow_fire": "ff8a2a", "glow_hot": "ffd75e",
}
PIVOTS = {"Leg_F_L": (1.75, 1.35, 2.6), "Leg_F_R": (-1.75, 1.35, 2.6), "Leg_B_L": (1.45, -2.2, 2.3), "Leg_B_R": (-1.45, -2.2, 2.3)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))


def build(b):
    k = Kit(b)
    B = "Body"

    # Boiler body: high shoulders, narrow rump, copper belly pan and riveted hoops.
    k.block(B, (0, .55, 3.9), (4.3, 3.5, 3.7), "iron", 1.0, 2, top=.86, bands=((.3, "iron_dark"),))
    k.block(B, (0, -1.9, 3.35), (3.7, 3.2, 3.0), "iron_light", .95, 2, top=.86, bands=((.32, "iron_dark"),))
    k.block(B, (0, -.5, 1.95), (2.7, 5.0, .7), "copper_dark", .25, 1)
    for f, w, h, z in ((-1.0, 3.98, 3.3, 3.5), (-2.75, 3.6, 2.85, 3.3)):
        k.block(B, (0, f, z), (w, .42, h), "copper", .75, 2, top=.86)
        for x, zz, n in ((w * .47, z + .3, (1, 0, .1)), (w * .47, z - .55, (1, 0, 0)), (w * .3, z + h * .47, (.35, 0, 1))):
            k.rivet(B, (x, f, zz), n, .15, "brass_light", True)

    # Fire door on each flank.
    with k.on((1.72, -1.88, 3.35), (1, 0, .08)):
        k.panel(B, oval(1.15, 1.2, 8, 3), .3, "soot", "brass", .13, True, f=.2)
        for z in (-.27, 0, .27):
            k.chip(B, [(-.36, z - .07), (.36, z - .07), (.36, z + .07), (-.36, z + .07)], .1, "glow_fire", .03, .27, True)

    # Ridge of overlapping mane plates, tallest above the shoulders.
    for i, (f, z, h, tilt) in enumerate(((2.15, 5.75, 1.0, 26), (1.4, 5.9, 1.35, 12), (.55, 5.85, 1.5, 0), (-.35, 5.5, 1.3, -12), (-1.2, 5.0, 1.05, -20), (-2.0, 4.85, .8, -28))):
        with k.at((0, f, z), (tilt, 0, 0)):
            k.block(B, (0, 0, h * .3), (.46, 1.0, h), "copper" if i % 2 else "iron_dark", .12, 1, top=(.7, .32), lean=(0, -.45))
            k.block(B, (0, -.45, h * .82), (.4, .32, .22), "brass_light", .06, 0)

    # Exhaust stacks sweep back from the shoulders, still glowing inside, with a curl of smoke.
    for s, h in ((1, 0), (-1, -.25)):
        a, c, d = Vector((1.3 * s, -.1, 5.2)), Vector((1.62 * s, -.65, 6.7 + h)), Vector((1.72 * s, -1.05, 7.75 + h))
        k.tube(B, [a, a.lerp(c, .35)], [.62, .56], ["copper_dark"], 10)
        k.tube(B, [a, c, d], [.42, .42, .46], ["steel_dark", "steel"], 10)
        k.collar(B, a.lerp(c, .72), c - a, .53, .18, "brass")
        up = (d - c).normalized()
        k.tube(B, [d - up * .2, d + up * .25], [.62, .66], ["copper"], 10)
        k.tube(B, [d + up * .2, d + up * .3], [.46, .46], ["glow_fire"], 8)
        for q, r in (((.02, -.12, .62), .42), ((.16 * s, -.5, 1.08), .32), ((.05 * s, -.85, 1.4), .2)):
            k.ball(B, d + Vector(q), (r, r, r * .9), "smoke", n=6, k=4)

    # Head carried low and forward: a heavy wedge with a copper snout.
    with k.at((0, 2.9, 3.75), (-7, 0, 0)):
        k.block(B, (0, 0, .1), (3.7, 2.5, 3.0), "iron_light", .85, 2, top=.86, bands=((.3, "iron_dark"),))
        k.block(B, (0, -.55, .15), (3.95, .55, 3.2), "brass", .35, 2, top=.88)
        k.block(B, (0, 1.35, -.55), (2.5, 1.9, 1.75), "iron", .5, 2, top=.84, bands=((.35, "iron_dark"),))
        k.block(B, (0, 2.3, -.45), (2.35, .55, 1.72), "copper", .5, 2)
        k.block(B, (0, 2.58, -.45), (1.95, .25, 1.36), "copper_light", .4, 1)
        for x in (.45,):
            k.panel(B, oval(.46, .66, 8, 2.4, x, -.42), .2, "soot", "copper_dark", .07, True, f=2.76)
        k.grin(B, (0, 2.2, -1.22), 1.7, .3, "mouth", None, "ivory")
        k.eyes(B, (1.02, 1.22, .72), 1.02, 1.0, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=14, pitch=8, look=(-.07, -.03), lid="iron_dark",
               cover=.22, slope=.42, iris=.8, pupil=.42, rim=.12)
        k.limb(B, [(.32, 1.55, .95), (1.0, 1.62, 1.36), (1.85, 1.0, 1.62)], [(.2, .2), (.24, .24), (.14, .14)], ["copper", "copper_light"], 1, True, tip=0)
        # Tusks: brass sockets, riveted bands, ivory hooks.
        k.tube(B, [(1.0, 1.55, -1.0), (1.45, 1.95, -1.1)], [.5, .44], ["brass"], 9, True)
        k.limb(B, [(1.35, 1.85, -1.1), (1.85, 2.3, -.95), (2.1, 2.65, -.25), (2.0, 2.7, .55), (1.75, 2.55, 1.1)], [.36, .36, .3, .2, .04], ["ivory_shade", "ivory"], 1, True, tip=0)
        k.collar(B, (1.98, 2.48, -.6), (.3, .45, 1), .46, .22, "copper", 8, True)
        k.rivet(B, (2.3, 2.62, -.56), (.6, .7, 0), .12, "brass_light", True)
        k.limb(B, [(.98, 2.15, -1.15), (1.15, 2.5, -.75), (1.12, 2.55, -.35)], [.18, .15, .03], ["ivory"], 1, True, tip=0)
        # Plate ears with a copper lining.
        with k.at((1.45, -.1, 1.55), (-6, 34, 14)):
            k.panel(B, [(-.6, -.2), (.6, -.2), (.72, .5), (.2, 1.5), (-.4, .75)], .34, "iron_light", "iron_dark", .1, True)
            k.chip(B, [(-.3, .05), (.38, .05), (.42, .5), (.16, 1.05), (-.16, .6)], .1, "copper", .05, .06, True)

    # Piston shoulders: the cylinder is fixed, the chrome rod and leg swing.
    k.tube(B, [(1.95, .55, 5.35), (2.2, 1.0, 3.9)], [.62, .62], ["copper"], 12, True)
    for t in (.06, .5, .95):
        k.collar(B, Vector((1.95, .55, 5.35)).lerp(Vector((2.2, 1.0, 3.9)), t), (.25, .45, -1.45), .72, .22, "brass", 12, True)
    k.ball(B, (1.93, .52, 5.5), (.42, .42, .36), "brass_light", True, 8, 4)
    leg = "Leg_F_L"
    k.tube(leg, [(2.17, .95, 4.1), (2.28, 1.35, 2.5)], [.3, .3], ["steel"], 9, True)
    k.block(leg, (2.05, 1.4, 2.2), (1.35, 1.5, 1.4), "iron_light", .36, 1, pair=True)
    k.block(leg, (2.05, 1.45, 1.2), (.95, 1.05, 1.1), "iron_dark", .22, 1, pair=True)
    k.collar(leg, (2.05, 1.45, 1.42), (0, 0, 1), .68, .2, "brass", 8, True)
    k.block(leg, (2.05, 1.6, .42), (1.35, 1.55, .84), "copper_dark", .24, 1, top=.86, pair=True)
    k.rivet(leg, (2.74, 1.4, 2.25), (1, 0, 0), .24, "brass", True, 8)
    leg = "Leg_B_L"
    k.block(leg, (1.5, -2.35, 2.35), (1.5, 1.8, 1.9), "iron", .42, 1, pair=True)
    k.block(leg, (1.55, -2.5, 1.2), (.9, 1.0, 1.2), "iron_dark", .22, 1, pair=True)
    k.collar(leg, (1.55, -2.5, 1.35), (0, 0, 1), .64, .2, "brass", 8, True)
    k.block(leg, (1.55, -2.35, .4), (1.25, 1.45, .8), "copper_dark", .24, 1, top=.86, pair=True)
    k.rivet(leg, (2.27, -2.3, 2.5), (1, 0, 0), .24, "brass", True, 8)
    for bone, x, f in (("Leg_F_L", 2.05, 2.36), ("Leg_B_L", 1.55, -1.62)):
        k.dot(bone, (x, f, .34), (0, 1, .15), (.24, .5), "soot", .02, 4, True)

    # Pull-chain tail with a brass knob, and a pressure cap on the rump.
    tail = [Vector((.0, -3.45, 4.0)), Vector((.05, -3.95, 4.35)), Vector((.3, -4.25, 4.95)), Vector((.05, -4.2, 5.5)), Vector((-.25, -3.9, 5.75))]
    for i, (p, q) in enumerate(zip(tail, tail[1:])):
        k.limb(B, [p, q], [.17, .17], ["steel" if i % 2 else "steel_dark"], 1, tip=0)
    k.ball(B, tail[-1] + Vector((-.1, .12, .15)), (.34, .34, .34), "brass", n=8, k=4)
    with k.on((0, -3.42, 3.1), (0, -1, 0)):
        k.panel(B, oval(1.5, 1.5, 10, 2), .3, "copper", "brass", .14, f=.14)
        k.chip(B, oval(.7, .7, 8, 2), .2, "glow_hot", .06, .24)
        for i in range(5):
            a = 2 * pi * i / 5
            k.rivet(B, (.52 * cos(a), .14, .52 * sin(a)), (0, 1, 0), .1, "brass_light")
    k.report()
