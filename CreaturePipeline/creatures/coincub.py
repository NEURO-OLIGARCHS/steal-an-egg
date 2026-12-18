"""Coincub, an original vault pet (golden bear cub hugging a lucky coin). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'ffcf4a', 'coat_light': 'ffe07a', 'coat_dark': 'e8b030', 'coat_deep': 'c89020', 'cream': 'fff6d8', 'cream_shade': 'f4e4b0', 'sock': 'a8701e', 'sock_light': 'c8902e', 'iris': '5a3a0e', 'iris_light': 'd8a03a', 'acc': 'ffd24a', 'acc_dark': 'c89020', 'acc_light': 'fff0a0', 'glow_acc': 'ffe27a'})


def accessory(b, box, hp):
    b.cyl("Body", P(0, 1.95, 2.5), P(0, 1, 0) - P(0, 0, 0), .8, .22, sides=10, slot="acc")
    b.cyl("Body", P(0, 2.08, 2.5), P(0, 1, 0) - P(0, 0, 0), .5, .06, sides=10, slot="glow_acc")


build = make(ears='round', tail='puff', chubby=1.1, accessory=accessory)
