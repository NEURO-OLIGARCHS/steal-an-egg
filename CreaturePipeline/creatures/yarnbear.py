"""Yarnbear, an original plush pet (plush bear cub with a yarn-ball tail and bow). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'ffd27a', 'coat_light': 'ffe2a0', 'coat_dark': 'e8b45a', 'coat_deep': 'c99240', 'sock': 'b07a3a', 'sock_light': 'c99250', 'iris': '4a2e1e', 'acc': 'ff6f91', 'acc_dark': 'd84b70', 'acc_light': 'ffb3c4'})


def accessory(b, box, hp):
    box("Head", (.0, .2, 7.35), (.7, .5, .55), "acc", .15)
    box("Head", (.55, .2, 7.4), (.7, .45, .75), "acc_dark", .18, (0, 0, -20))
    box("Head", (-.55, .2, 7.4), (.7, .45, .75), "acc_dark", .18, (0, 0, 20))


build = make(ears='round', tail='fluffball', chubby=1.08, accessory=accessory)
