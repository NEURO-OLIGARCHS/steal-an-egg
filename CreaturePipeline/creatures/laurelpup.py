"""Laurelpup, an original marble pet (alabaster pup wearing a golden laurel wreath). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'f2ede4', 'coat_light': 'fffaf2', 'coat_dark': 'ddd4c4', 'coat_deep': 'bfb3a0', 'cream': 'ffffff', 'cream_shade': 'ece4d6', 'sock': 'b8a68a', 'sock_light': 'd0c0a4', 'ear_inner': 'ffd6c8', 'iris': '4a3a2a', 'iris_light': 'a8885a', 'acc': 'e8c04a', 'acc_dark': 'b8902a', 'acc_light': 'ffe8a0'})


def accessory(b, box, hp):
    import math
    for i in range(9):
        a = math.pi*(.1+i*.8/8)
        box("Head", (math.cos(a)*1.55, .6+math.sin(a)*.2-.3, 6.95+math.sin(a)*.55), (.42, .3, .26), "acc" if i % 2 else "acc_dark", .06, (0, 0, i*20))


build = make(ears='floppy', tail='curl', accessory=accessory)
