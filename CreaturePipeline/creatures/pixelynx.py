"""Pixelynx, an original neon pet (holographic lynx with a pulsing visor). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'ff4fd8', 'coat_light': 'ff7ae4', 'coat_dark': 'd434b6', 'coat_deep': 'a82290', 'cream': 'ffd6f6', 'cream_shade': 'f0b8e8', 'sock': '3a1e5a', 'sock_light': '54307a', 'ear_inner': '3dfbff', 'iris': '1e0e2a', 'iris_light': 'ffd6f6', 'acc': '3dfbff', 'glow_acc': '3dfbff'})


def accessory(b, box, hp):
    box("Head", (0, 2.0, 5.95), (2.7, .16, .5), "glow_acc", .05)
    for s in (1, -1):
        b.spike("Head", hp(1.25*s, .45, 8.0), hp(1.4*s, .4, 8.7), width=.2, tip_width=.02, sides=4, slot="glow_acc", jitter=0)


build = make(ears='cat', tail='curl', glow_eyes=True, accessory=accessory)
