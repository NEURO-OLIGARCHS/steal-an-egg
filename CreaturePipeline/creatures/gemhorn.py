"""Gemhorn, an original vault pet (jade-and-gold jewel fawn with a crystal horn). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': '3fc89a', 'coat_light': '5fdcb0', 'coat_dark': '2aa67e', 'coat_deep': '1e8462', 'cream': 'e8fff4', 'cream_shade': 'c8f0de', 'sock': 'c89020', 'sock_light': 'e8b030', 'ear_inner': 'ffe8a0', 'iris': '0e3a2a', 'iris_light': '5fdcb0', 'acc': 'ffd24a', 'glow_acc': '8affd0'})


def accessory(b, box, hp):
    for x, z in ((.9, 3.3), (-.9, 3.3), (0, 3.55)):
        b.gem("Body", P(x, .5, z), (.38, .38, .45), slot="acc")
    b.gem("Head", hp(0, 2.05, 6.85), (.45, .3, .45), slot="glow_acc")


build = make(ears='floppy', tail='brush', horns='unicorn', glow_eyes=True, accessory=accessory)
