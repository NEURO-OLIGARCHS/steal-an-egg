"""Mossbun, an original jungle pet (mossy jungle bunny with a leaf-sprout tail). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': '7cc85a', 'coat_light': '9ad96f', 'coat_dark': '5aa846', 'coat_deep': '3f8a3a', 'sock': '4a3a2a', 'sock_light': '6a523a', 'ear_inner': 'ffc8d0', 'iris': '2e4a2a', 'iris_light': '5f8f4a', 'acc': '6fd36a', 'acc_dark': '3f9f45', 'acc_light': 'c8f5a0'})


def accessory(b, box, hp):
    b.spike("Head", hp(0, .6, 7.1), hp(.0, .4, 8.4), width=.5, tip_width=.04, sides=4, slot="acc", jitter=0, twist=0)
    b.spike("Head", hp(0, .6, 7.1), hp(.6, .5, 8.0), width=.42, tip_width=.04, sides=4, slot="acc_dark", jitter=0, twist=0)


build = make(ears='long', tail='puff', accessory=accessory)
