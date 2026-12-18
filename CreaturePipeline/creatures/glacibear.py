"""Glacibear, an original frost pet (polar bear cub with a glowing ice crown). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'eef4fb', 'coat_light': 'ffffff', 'coat_dark': 'd0dcec', 'coat_deep': 'aabcd6', 'cream': 'ffffff', 'cream_shade': 'e2eaf5', 'sock': '7a96c0', 'sock_light': '98b2d8', 'iris': '1e2e4a', 'iris_light': '5a8ad0', 'acc': '9fe8ff', 'glow_acc': 'a8f0ff'})


def accessory(b, box, hp):
    for x, h in ((0, 1.3), (.7, .95), (-.7, .95), (1.25, .65), (-1.25, .65)):
        b.spike("Head", hp(x, .6, 7.05), hp(x*1.1, .6, 7.05+h), width=.42, tip_width=.04, sides=4, slot="glow_acc", jitter=0)


build = make(ears='round', tail='puff', chubby=1.1, glow_eyes=True, accessory=accessory)
