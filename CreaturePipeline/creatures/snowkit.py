"""Snowkit, an original frost pet (arctic fox kit with an ice crystal in its tail). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'f4f8ff', 'coat_light': 'ffffff', 'coat_dark': 'd8e4f5', 'coat_deep': 'b8cce8', 'cream': 'ffffff', 'cream_shade': 'e6eefa', 'sock': '9ab8e0', 'sock_light': 'b8d0f0', 'ear_inner': 'c8e6ff', 'iris': '2a4a7a', 'iris_light': '6aa6e6', 'acc': '9fe8ff', 'glow_acc': 'b8f2ff'})


def accessory(b, box, hp):
    b.gem("Body", P(.3, -3.1, 5.0), (.7, .7, 1.1), slot="glow_acc")


build = make(ears='fox', tail='brush', accessory=accessory)
