"""Gigglehorn, an original valley pet (lilac candy fawn with swirl horns and a sparkle tail). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'c7a2f0', 'coat_light': 'dcc0ff', 'coat_dark': 'a780d6', 'coat_deep': '8a62bf', 'sock': '6a4aa0', 'sock_light': '8a68c0', 'ear_inner': 'ffd0ea', 'iris': '5a2e8a', 'iris_light': 'b07ae6', 'acc': 'ff9fd2', 'acc_light': 'ffffff', 'glow_acc': 'ffd9f2'})


def accessory(b, box, hp):
    b.gem("Body", P(0, -2.1, 4.05), (.5, .5, .6), slot="glow_acc")


build = make(ears='floppy', tail='fluffball', horns='ram', accessory=accessory)
