"""Dunecub, an original savanna pet (sandy lion cub with a soft tufted tail). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'e8b86a', 'coat_light': 'f4cc88', 'coat_dark': 'd29a4e', 'coat_deep': 'a8703a', 'sock': '8a5a2e', 'sock_light': 'a8703a', 'iris': '5a3a1e', 'iris_light': 'c08a4a'})


def accessory(b, box, hp):
    box("Head", (0, .3, 7.0), (1.0, .8, .5), "coat_deep", .2)


build = make(ears='round', tail='tuft', accessory=accessory)
