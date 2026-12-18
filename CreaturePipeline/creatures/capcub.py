"""Capcub, an original valley pet (bear cub wearing a spotted mushroom cap). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'c88a5a', 'coat_light': 'dba273', 'coat_dark': 'a86f45', 'coat_deep': '8a5634', 'sock': '6a4030', 'sock_light': '85543c', 'iris': '4a2a1e', 'acc': 'ff6a8a', 'acc_dark': 'd9486a', 'acc_light': 'fff0f5'})


def accessory(b, box, hp):
    box("Head", (0, .5, 7.55), (3.6, 3.1, .9), "acc", .4)
    box("Head", (0, .5, 8.05), (2.7, 2.4, .7), "acc", .32)
    for x, f in ((1.0, 1.4), (-1.1, .2), (.3, -.6), (-.4, 1.6), (1.2, -.3)):
        box("Head", (x, f, 8.25), (.5, .5, .35), "acc_light", .12)


build = make(ears='round', tail='puff', accessory=accessory)
