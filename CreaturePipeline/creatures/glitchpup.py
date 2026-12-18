"""Glitchpup, an original neon pet (cyber pup with glowing circuit stripes). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': '2a2e4a', 'coat_light': '383d60', 'coat_dark': '1e2238', 'coat_deep': '14172a', 'cream': '5a6290', 'cream_shade': '464e78', 'sock': '14172a', 'sock_light': '22263e', 'ear_inner': '3dfbff', 'iris': '0e1020', 'iris_light': '3dfbff', 'acc': '3dfbff', 'glow_acc': '3dfbff'})


def accessory(b, box, hp):
    for s in (1, -1):
        b.line("Body", [P(1.44*s, 1.0, 2.0), P(1.44*s, .2, 2.0), P(1.44*s, -.2, 2.6), P(1.44*s, -1.2, 2.6)], .1, slot="glow_acc")
    b.line("Head", [hp(-.6, .6, 7.15), hp(.6, .6, 7.15)], .12, slot="glow_acc")


build = make(ears='fox', tail='tuft', glow_eyes=True, accessory=accessory)
