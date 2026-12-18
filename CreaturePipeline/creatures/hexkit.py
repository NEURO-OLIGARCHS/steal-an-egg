"""Hexkit, an original cursed pet (black witch kitten with a pointed hat and lantern eyes). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': '3a2d52', 'coat_light': '4c3c6a', 'coat_dark': '2a2040', 'coat_deep': '1e1630', 'cream': 'b9a6d8', 'cream_shade': '9c88c0', 'sock': '1a1426', 'sock_light': '2a2140', 'ear_inner': 'b05a9a', 'iris': '1a1426', 'iris_light': '6a4aa0', 'acc': '5a2e8a', 'acc_dark': '3a1e5e', 'acc_light': '9a6ad6', 'glow_acc': 'b8ff6a'})


def accessory(b, box, hp):
    box("Head", (0, .5, 7.25), (3.3, 3.0, .3), "acc_dark", .1)
    b.prism("Head", hp(0, .5, 7.35), 2.0, .2, 2.4, 2.0, lean=-.4, bevel=.1, slot="acc")
    box("Head", (0, .5, 7.55), (2.05, 2.05, .3), "glow_acc", .05)


build = make(ears='cat', tail='curl', glow_eyes=True, accessory=accessory)
