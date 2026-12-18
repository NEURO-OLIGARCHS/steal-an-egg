"""Cometpup, an original celestial pet (cloud-white pup with a glowing star tail tip). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'f2f6ff', 'coat_light': 'ffffff', 'coat_dark': 'd6e0f5', 'coat_deep': 'b8c6e8', 'cream': 'ffffff', 'cream_shade': 'e4ecfb', 'sock': '8aa0d6', 'sock_light': 'a8bce6', 'ear_inner': 'ffd6ea', 'iris': '3a4a8a', 'iris_light': '7a9ae6', 'acc': 'ffe27a', 'glow_acc': 'fff3a0'})


def accessory(b, box, hp):
    b.gem("Body", P(.42, -3.0, 7.2), (.9, .9, .9), slot="glow_acc")
    b.gem("Head", hp(-.9, .9, 7.3), (.4, .4, .4), slot="glow_acc")


build = make(ears='fox', tail='brush', socks=True, accessory=accessory)
