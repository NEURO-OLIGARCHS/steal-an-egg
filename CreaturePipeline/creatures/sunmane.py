"""Sunmane, an original savanna pet (young lion with a blazing sun mane and crest). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': 'f0b04a', 'coat_light': 'ffc86a', 'coat_dark': 'd8923a', 'coat_deep': 'c86a2a', 'sock': '8a4a1e', 'sock_light': 'a8622e', 'iris': '5a2e12', 'iris_light': 'ff9a3a', 'acc': 'ffd24a', 'glow_acc': 'ffcf3a'})


def accessory(b, box, hp):
    import math
    for i in range(7):
        a = math.pi*(.15+i*.7/6)
        b.spike("Head", hp(math.cos(a)*1.6, -.4, 6.0+math.sin(a)*1.6), hp(math.cos(a)*2.6, -.5, 6.0+math.sin(a)*2.6),
                width=.45, tip_width=.04, sides=4, slot="glow_acc", jitter=0)


build = make(ears='round', tail='tuft', mane=True, glow_eyes=True, accessory=accessory)
