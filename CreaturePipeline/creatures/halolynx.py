"""Halolynx, an original celestial pet (starlit lynx kit with ear tufts and a floating halo). Built on the shared chibi kit (playtest stage 4)."""
from generators.blocks import P
from creatures.chibi import PIVOTS, palette, make

PALETTE = palette({'coat': '8fa8f0', 'coat_light': 'aec2ff', 'coat_dark': '6f88d6', 'coat_deep': '5068b8', 'cream': 'f4f6ff', 'cream_shade': 'd6def8', 'sock': '3e4a8a', 'sock_light': '5866a8', 'ear_inner': 'ffd6f0', 'iris': '2a2e6a', 'iris_light': '8a9ae6', 'acc': 'ffe27a', 'glow_acc': 'fff0a0'})


def accessory(b, box, hp):
    import math
    for i in range(12):
        a = i*math.pi/6
        box("Head", (math.cos(a)*1.3, .55+math.sin(a)*1.3, 8.6), (.42, .42, .16), "glow_acc", .04)
    for s in (1, -1):
        b.spike("Head", hp(1.25*s, .4, 8.2), hp(1.45*s, .35, 8.9), width=.2, tip_width=.02, sides=4, slot="coat_deep", jitter=0)


build = make(ears='cat', tail='puff', glow_eyes=True, accessory=accessory)
