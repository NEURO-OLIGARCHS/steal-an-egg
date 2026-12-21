"""A nocturnal bell keeper. The bronze face conceals a pair of turquoise watch lenses."""
from generators.blocks import P
from animations import biped

NAME = "Vesper"
FAMILY = "biped"
PALETTE = dict(body="284360", night="14233d", teal="198c91", mist="65d6be", brass="ce7131",
               gold="ffbf53", shell="ffe2ac", black="0c1026", glow_eye="74fff0", glow_core="ff9737")

PIVOTS = {
    "Root": (0, 0, 0), "Hips": (0, -0.2, 5.0), "Spine": (0, 0.0, 6.3), "Chest": (0, 0.2, 7.6),
    "Neck": (0, 0.3, 9.7), "Head": (0, 0.6, 10.3), "Jaw": (0, 2.0, 9.75), "Crest": (0, 0.6, 13.1),
    "Tail1": (0, -2.6, 5.0), "Tail2": (0, -3.8, 5.3),
    "Arm_L": (3.6, 0.3, 9.1), "Forearm_L": (4.4, 0.5, 7.6), "Hand_L": (4.6, 0.8, 6.3),
    "Thigh_L": (2.0, -0.2, 4.8), "Shin_L": (2.1, 0.6, 3.2), "Foot_L": (2.1, 0.0, 1.55), "Toes_L": (2.1, 2.0, 0.6),
}

MOTION = {
    "design_speed_run": 12.0, "design_speed_walk": 3.0,
    "stride_run": 2.3, "stride_walk": 1.25,
    "bob_run": 0.34, "bob_walk": 0.2,
    "lean_run": 7.0, "roar_jaw": 17.0, "weight": 1.25,
    "toe_reach": 2.3, "foot_flex": 0.55, "crest_bounce": 0.78,
}

FX = [
    {"name": "Crown", "bone": "Crest", "pos": (0, -0.5, 16.55), "dir": (0, 0, 1)},
    {"name": "Mouth", "bone": "Jaw", "pos": (0, 3.2, 9.7), "dir": (0, 1, 0)},
    {"name": "FootL", "bone": "Foot_L", "pos": (2.1, 0.8, 0.1), "dir": (0, 0, 1)},
    {"name": "FootR", "bone": "Foot_R", "pos": (-2.1, 0.8, 0.1), "dir": (0, 0, 1)},
    {"name": "TailTip", "bone": "Tail2", "pos": (0, -5.0, 6.4), "dir": (0, 0, 1)},
    {"name": "Back", "bone": "Chest", "pos": (0, -0.5, 10.0), "dir": (0, 0, 1)},
    {"name": "Gem", "bone": "Chest", "pos": (0, 3.4, 8.6), "dir": (0, 1, 0)},
    {"name": "Impact", "bone": "Root", "pos": (0, 5.4, 0.4), "dir": (0, 0, 1)},
]




CLEARANCE = [("Hand_"+s, "Shin_"+s) for s in ("L","R")] + [("Crest","Jaw")]
STYLE = dict(ambient=[], dust=dict(color="94d4c8"),
             light=dict(anchor="Gem",color="ff9632",range=6,levels=[.4,.85,1.1]))


def listen(rest):
    clip = biped.idle(rest)
    base = clip["fn"]

    def pose_at(t):
        import math
        phase = 2 * math.pi * t / clip["duration"]
        pose = base(t)
        turn = math.sin(phase)**3
        pose.add("Head", yaw=23*turn, roll=-9*turn)
        pose.add("Crest", roll=7*math.sin(phase-.4), pitch=4*math.sin(2*phase))
        return pose

    clip["fn"] = pose_at
    return clip


CLIPS = [listen, biped.walk, biped.run, biped.alert, biped.attack]


def build(b):
    def plate(part, xyz, size, color, angle=0, pair=False, bevel=.09, pitch=0):
        b.box(part, P(*xyz), size, rot=(pitch, angle, 0), bevel=bevel, slot=color, mirror=pair)

    def disc(part, xyz, r, depth, color, pair=False):
        b.cyl(part, P(*xyz), P(0, 1, 0), r, depth, sides=12, slot=color, mirror=pair)

    def feather(part, start, end, width, color):
        b.spike(part, P(*start), P(*end), width, sides=5, tip_width=.08, slot=color, mirror=True)

    plate("Hips", (0,-.25,5.25), (5,4,2.4), "night", bevel=.53)
    plate("Spine", (0,0,6.34), (4.6,3.8,1.56), "brass", bevel=.35)
    plate("Chest", (0,0,8.07), (6.6,4.94,3.69), "body", bevel=.77)
    plate("Neck", (0,.3,9.71), (3.4,3.1,1.43), "night", bevel=.33)
    for i, color in enumerate(("night","teal","mist")):
        plate("Chest", (1.84,2.25+i*.12,7.44+i*.66), (3.09,.46,.91), color, -23, True, .16)
    for depth, radius, color in [(2.6,1.3,"night"),(2.84,1.14,"gold"),(3,.91,"brass"),(3.13,.77,"black")]:
        disc("Chest", (0,depth,8), radius,.32,color)
    b.gem("Chest",P(0,3.35,8),(1.24,.84,1.54),slot="glow_core")
    # Layered flight feathers wrap over the back.
    for i in range(4):
        for j in range(3):
            x=.59+i*.77
            feather("Chest",(x,-2.14-.35*j,7.62+j*.87),(x*1.14+.15,-2.44-.31*j,4.48+.38*i+1.25*j),
                    1.53-.096*i,("night","teal","body")[j])
    disc("Chest",(0,-3.02,8.59),1.08,.44,"brass")
    disc("Chest",(0,-3.28,8.59),.83,.24,"night")
    plate("Chest",(0,-3.46,8.59),(.84,.24,.84),"gold",45)
    # Face, inner lenses, feather brows and hooked beak.
    plate("Head",(0,.5,11.89),(6.1,4.96,4.39),"night",bevel=.82)
    plate("Head",(0,-.63,12.41),(5.5,3.23,3.41),"body",bevel=.58)
    for i in range(3):
        feather("Head",(1.86-i*.09,1.57,12.3-i*.52),(3.83-i*.35,1.86,11.5-i*.84),1.58,("teal","mist","shell")[i])
    for f,r,c in [(2.64,1.71,"brass"),(2.91,1.53,"shell"),(3.14,1.24,"gold"),(3.32,1.07,"night"),
                  (3.46,.82,"glow_eye"),(3.57,.54,"black")]:
        disc("Head",(1.51,f,12.04),r,.31,c,True)
    disc("Head",(1.31,3.77,12.31),.176,.12,"shell",True)
    plate("Head",(1.67,3.4,13.23),(3.48,.65,.56),"brass",-19,True,.12)
    plate("Head",(1.73,3.47,13.43),(3.7,.74,.34),"gold",-19,True,.07)
    b.spike("Head",P(0,3.13,11.95),P(0,4.29,10.48),1.54,5,.1,slot="gold")
    plate("Jaw",(0,2.09,9.99),(3.51,2.17,.77),"shell",bevel=.27)
    plate("Jaw",(0,3.03,10.17),(.91,.97,.72),"brass",bevel=.19)
    for i in range(3):
        feather("Crest",(1.28+i*.5,.34,13.35),(2.55+i*.92,-.16,16.91-i*.98),1.31,("gold","teal","mist")[i])
    plate("Crest",(0,.22,13.84),(4.97,3.2,.82),"body",bevel=.23)
    b.gem("Crest",P(0,1.96,14.18),(1.2,.88,1.67),slot="glow_eye")
    for i in range(3):
        plate("Head",(0,-2.13,11.4+i*.79),(2.68-.45*i,.47,.29),"brass",0,False,.055)
    for part, xyz, size, color in [
        ("Arm_L",(3.98,.17,8.55),(2.21,2.81,2.64),"teal"),
        ("Forearm_L",(4.56,.53,7.02),(1.9,2.32,2.37),"night"),
        ("Hand_L",(4.69,.99,5.67),(2.13,2.53,1.89),"brass"),
        ("Thigh_L",(1.96,-.02,4.14),(2.34,2.7,2.46),"body"),
        ("Shin_L",(2.09,.33,2.57),(1.85,2.03,2.38),"brass"),
        ("Foot_L",(2.1,.09,1.07),(2.26,2.91,2.14),"night"),
        ("Toes_L",(2.11,1.85,.61),(2.36,1.55,1.18),"brass")]:
        plate(part,xyz,size,color,0,True,.29)
    for i in range(3):
        feather("Arm_L",(3.91,.1,9.41-i*.6),(6.43-i*.27,-.67,8.55-i*.83),1.61,("gold","body","teal")[i])
        plate("Forearm_L",(4.51,.64,7.49-.55*i),(2.25,2.46,.38),"gold" if i!=1 else "teal",0,True)
        x=i*.67-.67
        feather("Hand_L",(4.69+x,1.77,5.95),(4.67+x,2.42,4.12+.32*abs(x)),.72,"shell")
        feather("Toes_L",(2.11+x,2.29,.66),(2.11+x,3.46,.23),.78,"gold")
    disc("Shin_L",(2.11,1.36,2.95),.81,.39,"gold",True)
    disc("Shin_L",(2.11,1.59,2.95),.52,.23,"teal",True)
    plate("Tail1",(0,-3.03,5.14),(1.45,2.08,1.31),"night",bevel=.23)
    for i in range(2):
        feather("Tail2",(.33,-3.7,5.22),(.54+1.4*i,-6.27+.54*i,4.81+.21*i),1.25,("teal","gold")[i])
