"""Cogpup, an original factory pet (tin puppy with a wind-up gear on its back). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': '9aa6b8', 'coat_light': 'b6c0d0', 'coat_dark': '7a8698', 'coat_deep': '5c6678', 'cream': 'e8ecf2', 'cream_shade': 'c8d0dc', 'sock': '3a3f4c', 'sock_light': '555b6a', 'ear_inner': 'ff9a6a', 'iris': '2a2f3a', 'iris_light': '5a8ad0', 'acc': 'ffb347', 'acc_dark': 'd98a2a', 'acc_light': 'ffe0a0'})


def accessory(b, box, hp):
    b.cyl("Body", P(0, -.3, 3.85), P(0, 0, 1) - P(0, 0, 0), .9, .35, sides=8, slot="acc")
    for i in range(6):
        import math
        a = i*math.pi/3
        box("Body", (math.cos(a)*.95, -.3+math.sin(a)*.95, 3.85), (.35, .35, .32), "acc_dark", .05)
    box("Body", (0, -.3, 4.3), (.25, .25, .5), "coat_deep", .05)


build = make(ears='floppy', tail='tuft', accessory=accessory)
