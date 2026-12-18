"""Pistonhog, an original factory pet (stout piglet with brass pipes and glowing vents). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'c97a5a', 'coat_light': 'dc9474', 'coat_dark': 'a86044', 'coat_deep': '874a34', 'cream': 'f2d8c8', 'cream_shade': 'dcbca8', 'sock': '4a3a34', 'sock_light': '645048', 'ear_inner': 'ffb3a0', 'nose': 'b84a5a', 'iris': '2a1e1e', 'iris_light': 'd08a5a', 'acc': 'd9a441', 'acc_dark': 'a87a2a', 'acc_light': 'ffe08a', 'glow_acc': 'ffb347'})


def accessory(b, box, hp):
    for s in (1, -1):
        b.cyl("Body", P(.7*s, -.6, 3.6), P(0, 0, 1) - P(0, 0, 0), .26, 1.1, sides=8, slot="acc")
        b.cyl("Body", P(.7*s, -.6, 4.2), P(0, 0, 1) - P(0, 0, 0), .2, .2, sides=8, slot="glow_acc")
    box("Body", (0, .2, 3.5), (1.2, 1.0, .25), "acc_dark", .05)


build = make(ears='cat', tail='curl', chubby=1.12, glow_eyes=True, accessory=accessory)
