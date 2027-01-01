from creatures._vents import P, PALETTE, sculpt

PIVOTS = {f"{limb}_{side}": P(sign*.78, y, z)
          for limb,y,z in ([("Wing",0,3.42)] if "moth"=="moth" else [("Leg_F",1,1.45),("Leg_B",-1,1.45)])
          for sign,side in [(1,"L"),(-1,"R")]}


def build(b):
    sculpt(b, "moth")
