"""Gloomhorn, an original cursed pet (shadow ram lamb with glowing curled horns). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': '4a3e60', 'coat_light': '5e4f78', 'coat_dark': '352c48', 'coat_deep': '261f36', 'cream': 'd6cce8', 'cream_shade': 'b8aed0', 'sock': '1e1828', 'sock_light': '30283e', 'iris': '1e1828', 'iris_light': '7a5ab0', 'acc': '8a6ad0', 'acc_light': 'c0a8ff', 'glow_acc': 'c78cff'})


def accessory(b, box, hp):
    for i, z in enumerate((2.2, 2.9, 3.5)):
        b.gem("Body", P(1.42, .3-i*.5, z), (.22, .22, .22), slot="glow_acc", mirror=True)


build = make(ears='floppy', tail='puff', horns='ram', glow_eyes=True, accessory=accessory)
