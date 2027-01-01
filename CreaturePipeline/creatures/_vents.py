"""Three inhabitants of the obsidian vents, with animated legs or wings."""
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(ink="190f31", basalt="382953", slate="665487", ash="baa1e3",
               lava="e33125", coral="ff6232", honey="ffb422", spark="fffbd9",
               glow_core="ffe540", glow_ice="65fff9", iris="009cbc", ruby="a01e46")
fire = ("coral", "honey", "glow_core")
rock = ("basalt", "slate", "ink")


def sculpt(b, kind):
    k = Kit(b)
    def ball(c,r,col,pair=False,bone="Body",n=12):
        k.blob(bone,c,r,col,n=n,k=7,pair=pair)
    def spike(a,b,w,cols=fire,pair=True,bone="Body"):
        k.shard(bone,a,b,w,cols,pair=pair)
    def eyes(x,y,z):
        k.eye("Body",(x,y,z),(.23,1,.08),.72,.87,"iris","glow_ice")
        ball((x+.28,y-.08,z-.46),(.23,.095,.105),"coral",True)
    if kind=="crab":
        ball((0,0,1.42),(2.12,1.52,1.08),"lava")
        ball((0,-.17,1.86),(2.18,1.47,.93),"basalt")
        for i in range(3):
            y=1-i*1.04
            bone="Leg_F_L" if i==0 else "Leg_B_L"
            k.sweep(bone,[((1.45,y,1.38),.39,.33),((2.44,y*1.35,1.17),.35,.34),
                          ((2.64,y*1.62,.12),.11,.1)],"coral",7,pair=True)
            ball((2.42,y*1.35,1.17),(.41,.39,.45),"basalt",True,bone,8)
        ball((.81,1.12,2.13),(.65,.55,.72),"honey",True)
        eyes(.82,1.62,2.19)
        for i in range(3):
            spike((.32+i*.51,-.24,2.22),(.44+i*.76,-.55,3.98-i*.47),.51-i*.07)
        ball((2,1.34,1.62),(.56,.76,.53),"ruby",True)
        ball((2.65,1.95,2.21),(.89,.71,.86),"lava",True)
        spike((2.96,1.95,2.44),(2.83,1.94,3.85),.56)
        spike((2.32,1.95,2.52),(1.85,1.94,3.36),.41)
        ball((2.64,2.62,2.25),(.31,.09,.28),"glow_core",True)
    elif kind=="hare":
        ball((0,-.43,1.78),(1.47,1.84,1.54),"basalt")
        ball((0,-2.14,2.12),(.85,.89,.86),"honey")
        spike((0,-2.22,2.05),(0,-2.97,3.79),.67,pair=False)
        ball((1.03,-.94,1.15),(.88,.96,1.12),"slate",True,"Leg_B_L")
        ball((1.05,-.36,.42),(.78,1.04,.42),"coral",True,"Leg_B_L")
        ball((.68,1.12,.93),(.51,.68,.94),"lava",True,"Leg_F_L")
        ball((0,1,3.08),(1.74,1.29,1.46),"slate")
        for j in range(3):
            spike((1.05,1,2.66+j*.34),(2.1,1.1,2.35+j*.59),.31)
        spike((.72,.85,3.68),(1.89,-.42,7.77),.79,rock)
        spike((.75,1.19,3.85),(1.84,.12,7.34),.6)
        eyes(.8,2.18,3.22)
        ball((.28,2.19,2.69),(.46,.29,.34),"spark",True)
        ball((0,2.48,2.9),(.21,.14,.15),"ink")
        spike((0,2.17,3.68),(0,1.98,4.62),.32,pair=False)
    else:
        ball((0,0,2.9),(.94,.93,2.27),"ink")
        for i in range(3):
            ball((0,0,1.65+i*.62),(.93+i*.047,.97,.18),"honey")
        ball((0,.24,4.53),(1.54,1.25,1.21),"ash")
        eyes(.71,1.41,4.52)
        spike((.62,.2,5.25),(1.8,.22,6.99),.23,rock)
        ball((1.77,.22,6.86),(.36,.34,.49),"glow_ice",True)
        for j in range(6):
            top=j<3
            x=5.1-abs(j-1)*.52
            z=6.9-j*1.27
            spike((.6,0,3.42),(x,-.85,z),.94,rock,True,"Wing_L")
            spike((.9,.26,3.42),(x*.95,-.5,z),.62,fire,True,"Wing_L")
        for x,z,r in [(3.14,4.88,.84),(2.65,2.02,.58)]:
            for j,col in enumerate(("ink","glow_ice","basalt")):
                ball((x,.26+j*.16,z),(r,.27,r),col,True,"Wing_L",10)
                r*=.66
        spike((0,1.45,4.89),(0,1.2,6.48),.43,pair=False)
