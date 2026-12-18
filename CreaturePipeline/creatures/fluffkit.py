"""Fluffkit, an original Primal Jungle fox kit and the new starter pet (playtest stage 4).

Chibi proportions: a big round head, huge eyes, tall ears, a cloud of chest fluff and an
oversized brush tail. Coordinates are lateral, forward and up (feet on z = 0). The four
legs are rigid sections that the shared ranch motion swings while walking.
"""
from generators.blocks import P


PALETTE = {
    "coat": "ff8a2a", "coat_light": "ffa24a", "coat_dark": "e06a1c", "coat_deep": "b84f14",
    "cream": "fff3df", "cream_shade": "f4dcc0", "sock": "5a2f22", "sock_light": "7a4330",
    "ink": "2a1a28", "eye": "ffffff", "iris": "6a3a1e", "iris_light": "a8642e", "spark": "ffffff",
    "ear_inner": "ffc3ae", "blush": "ff9aa0", "nose": "3a2230", "mouth": "5a2238",
    "leaf": "6fd36a", "leaf_dark": "3f9f45", "leaf_vein": "a8f08a",
}

# Leg sections swing around their hips; the runtime mirrors Leg_*_L to Leg_*_R.
PIVOTS = {
    "Leg_F_L": P(.95,.95,1.55), "Leg_F_R": P(-.95,.95,1.55),
    "Leg_B_L": P(.98,-1.05,1.55), "Leg_B_R": P(-.98,-1.05,1.55),
}


# The head sits low on the shoulders so the neck never shows a gap.
H = -.75


def hp(x, f, z):
    return P(x, f, z+H)


def build(b):
    def box(bone, point, size, slot, bevel=.12, rot=(0, 0, 0), mirror=False, jitter=.03):
        if min(size) < .2:
            bevel = min(bevel, .03)
        x, f, z = point
        if bone == "Head":
            z += H
        b.box(bone, P(x, f, z), size, rot=rot, bevel=bevel, slot=slot, mirror=mirror, jitter=jitter)

    # Stubby legs with dark socks and cream toe beans.
    for leg, f in (("Leg_F_L", .95), ("Leg_B_L", -1.05)):
        box(leg, (.95, f, 1.05), (.86, .9, 1.1), "coat", .2, mirror=True)
        box(leg, (.95, f, .42), (.92, .98, .62), "sock", .18, mirror=True)
        box(leg, (.95, f+.16, .14), (.94, .9, .28), "sock_light", .1, mirror=True)
        box(leg, (.95, f+.5, .2), (.64, .16, .22), "cream_shade", .05, mirror=True)

    # Round torso: layered boxes read as a soft bean shape.
    box("Body", (0, -.05, 2.25), (2.6, 3.2, 2.1), "coat", .5)
    box("Body", (0, -.05, 2.35), (2.85, 2.6, 1.7), "coat_light", .45)
    box("Body", (0, -.2, 3.1), (2.3, 2.7, .7), "coat_light", .32)
    box("Body", (0, .55, 1.65), (1.8, 1.9, .9), "cream", .35)
    # Chest fluff cloud: small overlapping round tufts rather than one slab.
    for x, f, z, w in ((0, 1.35, 3.05, 1.2), (.55, 1.3, 2.7, .9), (-.55, 1.3, 2.7, .9), (0, 1.5, 2.45, .95),
                       (.35, 1.45, 3.4, .75), (-.35, 1.45, 3.4, .75), (.85, 1.1, 3.1, .7), (-.85, 1.1, 3.1, .7)):
        box("Body", (x, f, z), (w, w*.8, w*.85), "cream", w*.38)
    box("Body", (0, 1.75, 1.95), (.9, .45, .55), "cream_shade", .2)

    # Oversized brush tail curling up behind: segments grow, then taper to a cream tip.
    tail = ((0, -1.75, 2.35, 1.25, 0), (.15, -2.45, 2.9, 1.65, 18), (.3, -3.0, 3.75, 1.95, 32),
            (.4, -3.25, 4.75, 2.0, 50), (.42, -3.15, 5.7, 1.75, 68))
    for i, (x, f, z, s, pitch) in enumerate(tail):
        box("Body", (x, f, z), (s*.95, s, s*.95), "coat" if i % 2 == 0 else "coat_light", s*.3, (pitch, 0, 6))
        box("Body", (x+.05, f-.12, z+.1), (s*.7, s*.8, s*.7), "coat_dark", s*.22, (pitch, 0, 6))
    box("Body", (.4, -2.95, 6.45), (1.45, 1.4, 1.3), "cream", .42, (75, 0, 6))
    box("Body", (.38, -2.75, 7.0), (.9, .9, .75), "cream_shade", .3, (80, 0, 6))

    # Big chibi head (above z = 4.32 so the exporter keeps it as its own section).
    box("Head", (0, .55, 5.75), (3.4, 2.75, 2.75), "coat", .7)
    box("Head", (0, .7, 6.4), (3.1, 2.3, 1.4), "coat_light", .55)
    # Fluffy cheek tufts and a cream mask.
    for x, z, s, yaw in ((1.55, 5.0, (1.2, 1.4, 1.1), 14), (1.9, 5.45, (.7, .9, .7), 28)):
        box("Head", (x, .95, z), s, "cream", .3, (0, 0, yaw), True)
    box("Head", (0, 1.65, 5.05), (2.2, .9, 1.2), "cream", .4)
    box("Head", (0, 2.1, 5.05), (1.15, .7, .75), "cream_shade", .28)
    box("Head", (0, 2.45, 5.25), (.48, .28, .34), "nose", .1)
    box("Head", (0, 2.56, 5.33), (.16, .06, .1), "spark", .02, jitter=0)
    box("Head", (.17, 2.42, 4.82), (.34, .12, .1), "mouth", .03, (0, 0, 20))
    box("Head", (-.17, 2.42, 4.82), (.34, .12, .1), "mouth", .03, (0, 0, -20))
    box("Head", (1.25, 2.0, 5.15), (.55, .1, .3), "blush", .04, (0, 0, 8), True)

    # Huge glossy eyes: ink rim, dark iris, warm lower glow and two highlights.
    def oval(x, f, z, w, h, depth, slot):
        # Two crossed blocks read as a rounded octagon at this scale.
        box("Head", (x, f, z), (w*.72, depth, h), slot, .03, (0, 0, 6), True)
        box("Head", (x, f, z), (w, depth, h*.74), slot, .03, (0, 0, 6), True)

    x = .84
    oval(x, 1.92, 5.95, 1.04, 1.28, .2, "ink")
    oval(x, 1.99, 5.9, .84, 1.06, .16, "iris")
    oval(x, 2.04, 5.66, .62, .44, .1, "iris_light")
    box("Head", (x-.17, 2.09, 6.2), (.3, .08, .34), "spark", .03, (0, 0, 6), True, 0)
    box("Head", (x+.19, 2.09, 5.7), (.14, .07, .14), "eye", .02, (0, 0, 6), True, 0)

    # Tall ears: tapered plates with dark tips and pink inner fur.
    b.prism("Head", hp(1.05, .35, 6.9), 1.55, .25, 2.1, .55, lean=.35, rot=(0, 0, 90), bevel=.08,
            slot="coat", mirror=True)
    b.prism("Head", hp(1.06, .64, 7.05), 1.0, .14, 1.6, .2, lean=.27, rot=(0, 0, 90), bevel=.04,
            slot="ear_inner", mirror=True)
    b.prism("Head", hp(1.33, .36, 8.45), .6, .1, .62, .62, lean=.1, rot=(0, 0, 90), bevel=.04,
            slot="sock", mirror=True)
    box("Head", (1.12, .8, 7.3), (.5, .14, .55), "cream", .06, mirror=True)

    # Jungle touch: a little leaf sprig tucked behind the left ear.
    b.spike("Head", hp(-.35, .2, 7.2), hp(-.85, -.35, 8.15), width=.62, tip_width=.05, sides=4,
            slot="leaf", jitter=0, twist=0)
    b.spike("Head", hp(-.3, .25, 7.2), hp(.05, -.55, 8.0), width=.5, tip_width=.05, sides=4,
            slot="leaf_dark", jitter=0, twist=0)
    b.line("Head", [hp(-.35, .2, 7.25), hp(-.78, -.3, 8.05)], .06, slot="leaf_vein")
