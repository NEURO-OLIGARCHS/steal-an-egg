"""Stitchpaw, an original plush pet (patchwork plush kitten with button details). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'ffb3c7', 'coat_light': 'ffc9d6', 'coat_dark': 'e891aa', 'coat_deep': 'c9708c', 'sock': '9a7ac0', 'sock_light': 'b498d6', 'iris': '3a2a4a', 'acc': '7fd6ff', 'acc_dark': '4fb0e0', 'acc_light': 'ffffff'})


def accessory(b, box, hp):
    box("Body", (1.25, .2, 2.6), (.4, 1.2, 1.1), "acc", .1)
    for z in (2.3, 2.9):
        box("Body", (1.46, .2, z), (.08, .5, .08), "ink", .01)
    box("Head", (-1.1, .9, 6.9), (.55, .14, .55), "acc", .1)
    box("Head", (-1.1, 1.0, 6.9), (.25, .06, .25), "acc_light", .04)


build = make(ears='cat', tail='curl', socks=False, accessory=accessory)
