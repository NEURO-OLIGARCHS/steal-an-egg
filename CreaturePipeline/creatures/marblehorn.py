"""Marblehorn, an original marble pet (marble unicorn foal with a glowing gold horn). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'f6f0fa', 'coat_light': 'ffffff', 'coat_dark': 'e0d6ec', 'coat_deep': 'c2b6d6', 'cream': 'ffffff', 'cream_shade': 'eee6f5', 'sock': 'c8a8e0', 'sock_light': 'dcc2ee', 'ear_inner': 'ffd6ea', 'iris': '4a2e6a', 'iris_light': 'b08ae6', 'acc': 'ffd24a', 'glow_acc': 'ffe27a'})


def accessory(b, box, hp):
    for z in (6.8, 7.3):
        box("Head", (0, -.2, z), (.6, 1.1, .6), "sock", .2)


build = make(ears='cat', tail='brush', horns='unicorn', glow_eyes=True, accessory=accessory)
