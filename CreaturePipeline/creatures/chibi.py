"""Shared chibi quadruped kit for ranch pets in the approved Fluffkit style (playtest stage 4).

A species module calls palette({...}) for its colours and make(**options) for its build:
big low-set head, oval glossy eyes, cheek tufts, a soft bean body, chest fluff and stubby
legs (four rigid Leg_* sections), plus selectable ears, tail, mane, horns and an optional
accessory(b, box, hp) hook for biome props. Rare species add glow slots for expression.
Authoring frame: x lateral, f forward, z up, feet on z = 0.
"""
from generators.blocks import P

PIVOTS = {
    "Leg_F_L": P(.95, .95, 1.55), "Leg_F_R": P(-.95, .95, 1.55),
    "Leg_B_L": P(.98, -1.05, 1.55), "Leg_B_R": P(-.98, -1.05, 1.55),
}
H = -.75

BASE = {
    "coat": "ff8a2a", "coat_light": "ffa24a", "coat_dark": "e06a1c", "coat_deep": "b84f14",
    "cream": "fff3df", "cream_shade": "f4dcc0", "sock": "5a2f22", "sock_light": "7a4330",
    "ink": "2a1a28", "eye": "ffffff", "iris": "6a3a1e", "iris_light": "a8642e", "spark": "ffffff",
    "ear_inner": "ffc3ae", "blush": "ff9aa0", "nose": "3a2230", "mouth": "5a2238",
    "acc": "6fd36a", "acc_dark": "3f9f45", "acc_light": "a8f08a", "glow_acc": "8affe0",
}


def palette(overrides):
    out = dict(BASE)
    out.update(overrides)
    return out


def hp(x, f, z):
    return P(x, f, z+H)


def make(ears="fox", tail="brush", mane=False, horns=None, chubby=1.0, socks=True, accessory=None,
         glow_eyes=False):
    def build(b):
        def box(bone, point, size, slot, bevel=.12, rot=(0, 0, 0), mirror=False, jitter=.03):
            if min(size) < .2:
                bevel = min(bevel, .03)
            x, f, z = point
            if bone == "Head":
                z += H
            b.box(bone, P(x, f, z), size, rot=rot, bevel=bevel, slot=slot, mirror=mirror, jitter=jitter)

        w = chubby
        # Legs.
        for leg, f in (("Leg_F_L", .95), ("Leg_B_L", -1.05)):
            box(leg, (.95, f, 1.05), (.86*w, .9, 1.1), "coat", .2, mirror=True)
            box(leg, (.95, f, .42), (.92*w, .98, .62), "sock" if socks else "coat_light", .18, mirror=True)
            box(leg, (.95, f+.16, .14), (.94*w, .9, .28), "sock_light" if socks else "coat_dark", .1, mirror=True)
            box(leg, (.95, f+.5, .2), (.64, .16, .22), "cream_shade", .05, mirror=True)
        # Body.
        box("Body", (0, -.05, 2.25), (2.6*w, 3.2, 2.1), "coat", .5)
        box("Body", (0, -.05, 2.35), (2.85*w, 2.6, 1.7), "coat_light", .45)
        box("Body", (0, -.2, 3.1), (2.3*w, 2.7, .7), "coat_light", .32)
        box("Body", (0, .55, 1.65), (1.8*w, 1.9, .9), "cream", .35)
        for x, f, z, s in ((0, 1.35, 3.05, 1.2), (.55, 1.3, 2.7, .9), (-.55, 1.3, 2.7, .9), (0, 1.5, 2.45, .95),
                           (.35, 1.45, 3.4, .75), (-.35, 1.45, 3.4, .75), (.85, 1.1, 3.1, .7), (-.85, 1.1, 3.1, .7)):
            box("Body", (x*w, f, z), (s, s*.8, s*.85), "cream", s*.38)
        # Tail.
        if tail == "brush":
            for i, (x, f, z, s, pitch) in enumerate(((0, -1.75, 2.35, 1.25, 0), (.15, -2.45, 2.9, 1.65, 18),
                                                    (.3, -3.0, 3.75, 1.95, 32), (.4, -3.25, 4.75, 2.0, 50),
                                                    (.42, -3.15, 5.7, 1.75, 68))):
                box("Body", (x, f, z), (s*.95, s, s*.95), "coat" if i % 2 == 0 else "coat_light", s*.3, (pitch, 0, 6))
            box("Body", (.4, -2.95, 6.45), (1.45, 1.4, 1.3), "cream", .42, (75, 0, 6))
        elif tail == "puff":
            box("Body", (0, -1.75, 2.7), (1.5, 1.3, 1.4), "cream", .5)
            box("Body", (0, -2.05, 2.85), (1.0, .8, 1.0), "cream_shade", .35)
        elif tail == "curl":
            for i, (f, z, s) in enumerate(((-1.7, 2.5, .8), (-2.25, 3.0, .75), (-2.5, 3.65, .7), (-2.3, 4.25, .66),
                                          (-1.9, 4.45, .6))):
                box("Body", (0, f, z), (s, s, s), "coat" if i % 2 == 0 else "coat_dark", s*.3)
        elif tail == "tuft":
            for i, (f, z) in enumerate(((-1.75, 2.6), (-2.3, 2.85), (-2.8, 3.25), (-3.15, 3.75))):
                box("Body", (0, f, z), (.42, .62, .42), "coat_dark", .1, (30, 0, 0))
            box("Body", (0, -3.35, 4.25), (1.05, 1.0, 1.15), "coat_deep", .38)
        elif tail == "fluffball":
            box("Body", (0, -2.0, 2.9), (1.9, 1.8, 1.9), "acc", .6)
            box("Body", (.3, -2.2, 3.3), (1.0, .9, .9), "acc_light", .35)
        # Head.
        box("Head", (0, .55, 5.75), (3.4, 2.75, 2.75), "coat", .7)
        box("Head", (0, .7, 6.4), (3.1, 2.3, 1.4), "coat_light", .55)
        for x, z, s, yaw in ((1.55, 5.0, (1.2, 1.4, 1.1), 14), (1.9, 5.45, (.7, .9, .7), 28)):
            box("Head", (x, .95, z), s, "cream", .3, (0, 0, yaw), True)
        box("Head", (0, 1.65, 5.05), (2.2, .9, 1.2), "cream", .4)
        box("Head", (0, 2.1, 5.05), (1.15, .7, .75), "cream_shade", .28)
        box("Head", (0, 2.45, 5.25), (.48, .28, .34), "nose", .1)
        box("Head", (0, 2.56, 5.33), (.16, .06, .1), "spark", .02, jitter=0)
        box("Head", (.17, 2.42, 4.82), (.34, .12, .1), "mouth", .03, (0, 0, 20))
        box("Head", (-.17, 2.42, 4.82), (.34, .12, .1), "mouth", .03, (0, 0, -20))
        box("Head", (1.25, 2.0, 5.15), (.55, .1, .3), "blush", .04, (0, 0, 8), True)

        def oval(x, f, z, ww, hh, depth, slot):
            box("Head", (x, f, z), (ww*.72, depth, hh), slot, .03, (0, 0, 6), True)
            box("Head", (x, f, z), (ww, depth, hh*.74), slot, .03, (0, 0, 6), True)
        x = .84
        oval(x, 1.92, 5.95, 1.04, 1.28, .2, "ink")
        oval(x, 1.99, 5.9, .84, 1.06, .16, "glow_acc" if glow_eyes else "iris")
        oval(x, 2.04, 5.66, .62, .44, .1, "iris_light")
        box("Head", (x-.17, 2.09, 6.2), (.3, .08, .34), "spark", .03, (0, 0, 6), True, 0)
        box("Head", (x+.19, 2.09, 5.7), (.14, .07, .14), "eye", .02, (0, 0, 6), True, 0)
        # Mane: a ring of soft blocks framing the face.
        if mane:
            for i, (mx, mz, s) in enumerate(((1.75, 6.6, 1.1), (1.95, 5.6, 1.2), (1.7, 4.6, 1.0), (.9, 7.2, 1.05),
                                            (0, 7.35, 1.1))):
                box("Head", (mx, .1, mz), (s, 1.3, s), "coat_deep" if i % 2 else "coat_dark", s*.35, mirror=mx > 0)
        # Ears.
        if ears == "fox":
            b.prism("Head", hp(1.05, .35, 6.9), 1.55, .25, 2.1, .55, lean=.35, rot=(0, 0, 90), bevel=.08,
                    slot="coat", mirror=True)
            b.prism("Head", hp(1.06, .64, 7.05), 1.0, .14, 1.6, .2, lean=.27, rot=(0, 0, 90), bevel=.04,
                    slot="ear_inner", mirror=True)
            b.prism("Head", hp(1.33, .36, 8.45), .6, .1, .62, .62, lean=.1, rot=(0, 0, 90), bevel=.04,
                    slot="sock", mirror=True)
        elif ears == "cat":
            b.prism("Head", hp(1.1, .4, 6.95), 1.2, .2, 1.3, .5, lean=.2, rot=(0, 0, 90), bevel=.08,
                    slot="coat", mirror=True)
            b.prism("Head", hp(1.1, .66, 7.05), .75, .12, .95, .18, lean=.15, rot=(0, 0, 90), bevel=.04,
                    slot="ear_inner", mirror=True)
        elif ears == "round":
            box("Head", (1.35, .35, 7.25), (1.15, .55, 1.1), "coat", .35, mirror=True)
            box("Head", (1.35, .62, 7.2), (.7, .12, .66), "ear_inner", .1, mirror=True)
        elif ears == "long":
            box("Head", (.75, .25, 7.9), (.75, .5, 2.6), "coat", .25, (0, -8, 0), True)
            box("Head", (.75, .5, 7.9), (.42, .12, 2.1), "ear_inner", .06, (0, -8, 0), True)
            box("Head", (.8, .25, 9.15), (.7, .5, .45), "coat_light", .18, (0, -8, 0), True)
        elif ears == "floppy":
            box("Head", (1.85, .35, 6.4), (.6, .9, 1.9), "coat_dark", .22, (0, 18, 0), True)
            box("Head", (1.98, .35, 5.6), (.5, .8, .5), "coat_deep", .16, (0, 18, 0), True)
        # Horns.
        if horns == "ram":
            # A chunky spiral that rises from the crown and curls out and down past the cheek.
            for i, (hx, hf, hz, s) in enumerate(((1.2, -.1, 7.3, .78), (1.95, -.35, 7.5, .8), (2.6, -.3, 7.0, .76),
                                                 (2.72, .15, 6.25, .68), (2.4, .6, 5.85, .58))):
                box("Head", (hx, hf, hz), (s, s, s), "acc" if i % 2 == 0 else "acc_light", s*.28, mirror=True)
            box("Head", (2.25, .78, 5.95), (.3, .3, .3), "glow_acc", .05, mirror=True)
        elif horns == "unicorn":
            b.spike("Head", hp(0, 1.2, 7.05), hp(0, 1.65, 9.0), width=.62, tip_width=.04, sides=6,
                    slot="glow_acc", jitter=0, twist=0)
        elif horns == "nubs":
            b.spike("Head", hp(.85, .4, 7.0), hp(1.05, .3, 7.9), width=.42, tip_width=.1, sides=5,
                    slot="acc", jitter=0, mirror=True)
        if accessory:
            accessory(b, box, hp)
    return build
