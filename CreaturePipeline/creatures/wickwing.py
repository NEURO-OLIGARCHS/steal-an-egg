"""Wickwing, an original Cursed Lands lantern bat for the ranch pet pipeline.

Coordinates are lateral, forward and up. The shoulder joints are the only moving mesh sections.
"""
import math

import bmesh
from mathutils import Vector
from mathutils.geometry import barycentric_transform, intersect_point_tri_2d, tessellate_polygon

from generators.blocks import P


PALETTE = {
    "obsidian": "261e38", "coat": "49345f", "coat_light": "65467f", "coat_warm": "774a86",
    "plate": "755195", "plate_rim": "a783c4", "ruff": "9b739e", "ruff_light": "c0a1be",
    "ear": "69345f", "ear_tip": "9c5484", "ear_shine": "cf83ad",
    "wing_back": "442c62", "wing": "663a83", "wing_light": "9254a7", "wing_rim": "b372bc",
    "stamp_dark": "5c3776", "stamp_mid": "85509e", "stamp_light": "b375bc",
    "ink": "181126", "mouth": "331529", "gum": "6f2848", "tongue": "e379a0",
    "ivory": "fff1dc", "eye": "baffed", "iris": "3fc8b7", "spark": "ffffff",
    "gold_dark": "845041", "gold": "d9994e", "gold_light": "ffd077", "bronze": "ad663e",
    "glow_core": "8affcb", "glow_hot": "eaffbb", "glow_edge": "4fe4c3",
}

PIVOTS = {"Wing_L": P(2.07,-.45,4.87), "Wing_R": P(-2.07,-.45,4.87)}


def panel(kit, bone, outline, depth, slot, rear=None, mirror=False):
    """Build a closed piece of layered leather or stone in the x/z plane."""
    mesh = bmesh.new()
    a = [mesh.verts.new(P(x,f,z)) for x,f,z in outline]
    b = [mesh.verts.new(P(x,f-depth,z)) for x,f,z in outline]
    mesh.faces.new(a)
    mesh.faces.new(b[::-1])
    for i in range(len(a)):
        j = (i+1) % len(a)
        mesh.faces.new((a[i],b[i],b[j],a[j]))
    bmesh.ops.recalc_face_normals(mesh, faces=list(mesh.faces))
    kit._commit(mesh,bone,slot,.025,mirror)
    if rear:
        for part in (bone,bone[:-2]+"_R") if mirror else (bone,):
            face = list(kit.bm[part].faces)[-len(outline)-1]
            face.material_index = kit.slots.index(rear)


def build(b):
    def box(bone,point,size,slot,bevel=.075,rot=(0,0,0),mirror=False,jitter=.035):
        if min(size)<.205:
            bevel=0
        b.box(bone,P(*point),size,rot=rot,bevel=bevel,slot=slot,mirror=mirror,jitter=jitter)

    def bar(bone,a,c,size,slot,mirror=False):
        b.line(bone,[P(*a),P(*c)],size,slot=slot,mirror=mirror)

    def gem(bone,point,size,slot,mirror=False):
        b.gem(bone,P(*point),size,slot=slot,mirror=mirror)

    def plate(outline,depth,slot,mirror=False,bone="Body",rear=None):
        panel(b,bone,outline,depth,slot,rear,mirror)

    def studs(proxy,row_offset):
        flat=[Vector((x,z,0)) for x,_,z in proxy]
        actual=list(map(Vector,proxy))
        bays=[([flat[i] for i in tri],[actual[i] for i in tri]) for tri in tessellate_polygon([flat])]
        def locate(q):
            for flat_tri,plane in bays:
                if intersect_point_tri_2d(q.xy,*[p.xy for p in flat_tri]):
                    return barycentric_transform(q,*flat_tri,*plane)
        for row in range(5):
            for col in range(7):
                x=4.64+col*.57+(row%2)*.24
                z=3.68+row*.65
                corners=[Vector((x+dx,z+dz,0)) for dx,dz in ((-.13,-.086),(.15,-.086),(.15,.102),(-.13,.102))]
                paint=[locate(q) for q in corners]
                if any(point is None for point in paint):
                    continue
                slot=("stamp_dark","stamp_mid","stamp_light")[(row+col+row_offset)%3]
                tile=[(p.x,p.y+.034,p.z) for p in paint]
                plate(tile,.051,slot,True,"Wing_L")
                if (row+col)%2==0:
                    back_tile=[(p.x,p.y-.212,p.z) for p in paint]
                    plate(back_tile,.040,"stamp_mid",True,"Wing_L")

    # Compact torso, layered neck ruff, paws and a tapered tail.
    box("Body",(0,-.34,2.50),(3.8,2.90,3.8),"obsidian",.40)
    box("Body",(0,.38,2.49),(3.75,2.08,3.17),"coat",.35)
    box("Body",(0,1.08,2.45),(3.08,.94,2.74),"coat_light",.24)
    box("Body",(0,-.88,3.89),(4.20,2.02,1.62),"coat",.27)
    box("Body",(2.01,-.33,4.56),(1.04,1.54,1.57),"coat_light",.19,(6,-20,0),True)
    box("Body",(2.19,-.59,4.62),(.72,1.16,.85),"obsidian",.14,(4,-13,0),True)
    for i in range(5):
        x=(i-2)*.65
        z=3.63+.23*abs(i-2)
        poly=[(x-.39,1.60,z+.45),(x+.34,1.64,z+.48),(x+.31,1.98,z-.10),
              (x,2.01,z-.55),(x-.31,1.93,z-.12)]
        plate(poly,.46,"ruff_light" if i%2 else "ruff")
    for x,z,w in ((0,3.03,1.42),(.76,2.63,.65),(-.74,2.68,.64),(0,1.94,1.12)):
        box("Body",(x,1.53,z),(w,.19,.34),"plate",.07)
    for x,z,w in ((0,2.95,1.17),(0,1.87,.91)):
        box("Body",(x,1.65,z),(w,.067,.095),"plate_rim",.02)
    box("Body",(1.27,-.11,1.24),(1.42,1.45,1.87),"obsidian",.19,(5,-11,0),True)
    box("Body",(1.33,.27,1.22),(1.15,.84,1.47),"coat_light",.14,(4,-10,0),True)
    box("Body",(1.40,.48,.45),(1.66,2.28,.89),"coat",.15,(1,0,7),True)
    box("Body",(1.40,1.28,.39),(1.51,.49,.59),"plate",.105,(0,0,7),True)
    for i in range(3):
        x=.90+i*.45
        b.spike("Body",P(x,1.51,.43),P(x,1.99-.08*i,.29),width=.30,tip_width=.065,
                sides=5,slot="ivory",jitter=0,mirror=True)
        box("Body",(x,1.23,.71),(.27,.29,.12),"plate_rim",.028,mirror=True)
    for order,(a,c) in enumerate((((0,-1.23,1.56),(0,-2.16,1.67)),
                                  ((0,-2.10,1.67),(.26,-2.91,2.18)),
                                  ((.23,-2.88,2.17),(.57,-3.65,2.95)))):
        b.spike("Body",P(*a),P(*c),width=.82-order*.11,tip_width=.60-order*.14,
                sides=5,slot="coat" if order==0 else "coat_light")
    gem("Body",(.59,-3.54,2.95),(.41,.44,.47),"glow_edge")

    # Beveled head planes and two large layered bat ears, in front of the wing silhouette.
    box("Body",(0,.04,6.17),(5.15,3.38,3.02),"coat",.41)
    box("Body",(0,.81,6.16),(5.10,2.62,2.76),"coat_light",.32)
    box("Body",(0,-.04,7.40),(4.59,2.86,1.05),"coat",.25)
    box("Body",(0,.22,7.91),(3.92,2.39,.38),"coat_light",.095)
    box("Body",(2.27,.74,5.63),(1.06,2.28,1.48),"coat_warm",.21,(3,-16,11),True)
    plate([(1.68,1.97,7.46),(2.58,1.83,7.22),(2.94,1.74,6.33),(2.76,1.90,5.65),
           (2.19,2.18,5.40),(1.63,2.22,5.70)],.30,"plate",True)
    def swept_ear(points,depth,slot):
        outward=[(x+.23*max(0,z-8.12),f,z) for x,f,z in points]
        plate(outward,depth,slot,True)

    ear_outline=[(1.41,.63,7.65),(1.37,.52,8.73),(1.79,.16,9.98),(2.32,-.13,10.72),
                 (2.68,-.32,10.93),(3.00,-.37,10.25),(3.10,-.27,9.21),
                 (2.79,.12,8.33),(2.43,.57,7.67)]
    swept_ear(ear_outline,.63,"coat")
    swept_ear([(1.59,.78,8.15),(1.74,.61,9.06),(2.25,.25,10.20),(2.61,.14,10.59),
               (2.80,.10,9.94),(2.83,.24,9.10),(2.47,.65,8.18)],.22,"ear")
    swept_ear([(1.85,.81,8.35),(1.91,.73,9.04),(2.33,.34,9.88),(2.59,.24,10.12),
               (2.60,.41,9.05),(2.31,.76,8.44)],.14,"ear_tip")
    swept_ear([(2.02,.84,8.42),(2.04,.76,8.91),(2.24,.56,9.34),
               (2.46,.53,9.28),(2.32,.68,8.77)],.09,"ear_shine")
    for a,c in zip(ear_outline[1:5],ear_outline[2:6]):
        p,q=[P(x+.23*max(0,z-8.12),f,z) for x,f,z in (a,c)]
        b.spike("Body",p,q,width=.22,tip_width=.17,sides=4,slot="plate_rim",mirror=True)
    for x,f,z,w in ((1.85,.79,8.40,.35),(2.06,.68,8.86,.28),(2.24,.50,9.26,.24)):
        box("Body",(x+.23*max(0,z-8.12),f,z),(w,.15,.13),"plate_rim",.024,(9,-17,0),True)
    # A single earring keeps the silhouette asymmetrical.
    b.cyl("Body",P(-2.77,.16,8.53),Vector((0,-1,0)),.36,.27,sides=8,slot="gold_dark")
    b.cyl("Body",P(-2.82,.33,8.48),Vector((0,-1,0)),.29,.21,sides=8,slot="gold")
    b.cyl("Body",P(-2.84,.46,8.47),Vector((0,-1,0)),.19,.10,sides=8,slot="coat")
    gem("Body",(-2.88,.59,8.47),(.19,.12,.19),"glow_edge")

    # Expression built out of actual layered shapes, with a lightly cocked brow and a crooked grin.
    for sign,offset in ((1,.08),(-1,-.04)):
        x=sign*1.17
        rot=(0,-8*sign,-8*sign)
        box("Body",(x,2.08,6.81+offset),(2.02,.34,1.65),"plate",.14,rot)
        box("Body",(x,2.28,6.79+offset),(1.75,.22,1.39),"ink",.13,rot)
        box("Body",(x,2.45,6.79+offset),(1.48,.15,1.13),"eye",.095,rot)
        box("Body",(x-.04,2.56,6.72+offset),(.85,.14,.96),"iris",.08,rot)
        box("Body",(x-.055,2.65,6.73+offset),(.64,.10,.80),"ink",.052,rot)
        box("Body",(x-.22,2.723,6.94+offset),(.255,.080,.25),"spark",.032,rot,jitter=0)
        box("Body",(x+.14,2.709,6.53+offset),(.111,.077,.11),"eye",.018,rot,jitter=0)
        box("Body",(x+.22*sign,2.41,7.49+offset),(1.85,.54,.35),"obsidian",.095,(5,-13*sign,0))
        box("Body",(x+.26*sign,2.66,7.62+offset),(1.64,.18,.16),"plate_rim",.035,(5,-13*sign,0))
        box("Body",(x+.78*sign,2.25,5.97+offset),(.48,.16,.24),"ear_tip",.05,(4,24*sign,0))
    plate([(-.51,2.48,6.04),(0,2.68,6.18),(.48,2.47,6.03),(.35,2.58,5.71),
           (.05,2.72,5.55),(-.37,2.56,5.73)],.39,"obsidian")
    box("Body",(0,2.63,6.137),(.58,.14,.12),"plate_rim",.035)
    box("Body",(.22,2.67,5.91),(.16,.12,.10),"ink",.024,(0,-15,0),True)
    plate([(-1.75,2.23,5.55),(-1.31,2.54,5.39),(-.62,2.63,5.28),
           (.27,2.68,5.27),(1.04,2.56,5.45),(1.64,2.25,5.69),
           (1.42,2.30,5.05),(.83,2.44,4.69),(-.02,2.57,4.61),
           (-.89,2.52,4.78),(-1.48,2.41,5.02)],.45,"mouth")
    plate([(-1.33,2.51,5.07),(-.69,2.68,4.76),(.16,2.72,4.68),(.84,2.56,4.78),
           (1.31,2.44,5.13),(1.21,2.49,4.77),(.51,2.65,4.42),
           (-.43,2.66,4.41),(-1.11,2.52,4.65)],.33,"coat_light")
    plate([(-.69,2.64,4.88),(-.31,2.76,5.05),(.15,2.74,5.02),
           (.62,2.62,4.88),(.28,2.68,4.64),(-.36,2.77,4.68)],.19,"tongue")
    box("Body",(-.10,2.785,4.93),(.27,.075,.075),"gum",.016)
    for x,f,z,length,width in ((-1.11,2.54,5.39,.52,.45),(.95,2.56,5.44,.43,.42),
                              (-.55,2.69,5.29,.25,.30),(.01,2.74,5.27,.22,.33),(.47,2.64,5.33,.24,.29)):
        b.spike("Body",P(x,f,z),P(x-.035,f+.13,z-length),width=width,tip_width=.055,
                sides=4,slot="ivory",jitter=.013,twist=45)

    # Stepped fur blocks and small raised masonry-like texture pieces, without writing or emblems from references.
    for i in range(4):
        for j in range(2):
            x=.48+i*.48
            box("Body",(x,-.39+j*.68,7.91-.06*i),(.30,.39,.118),
                "plate" if (i+j)%3 else "coat_warm",.024,(0,8*i,0),True,.13)
    for x,f,z,tilt in ((2.34,1.73,6.01,19),(2.63,1.29,5.76,25),(2.66,.72,6.00,9),
                       (2.52,-.30,6.58,0),(2.36,-.94,6.81,-8),(1.93,-1.21,7.19,-13)):
        box("Body",(x,f,z),(.14,.41,.26),"plate_rim" if x==2.34 else "plate",.03,(0,tilt,0),True,.11)
    for row in range(3):
        for col in range(5-row):
            x=(col-(4-row)/2)*.56
            box("Body",(x,-1.74+.055*row,5.66+.48*row),(.41,.16,.31),
                ("plate","coat_light","coat_warm")[(row+col)%3],.038,(0,0,0),False,.085)
    for i in range(3):
        box("Body",(0,-1.86,5.34-i*.63),(1.66-i*.29,.28,.54),"obsidian",.11)
        box("Body",(0,-2.01,5.39-i*.62),(1.36-i*.25,.13,.24),"plate",.05)
    box("Body",(0,-2.12,4.53),(.75,.16,.75),"gold",.07,(0,45,0))
    gem("Body",(0,-2.27,4.53),(.52,.33,.60),"glow_edge")
    for sign in (-1,1):
        for i in range(3):
            x=sign*(1.12+i*.24)
            box("Body",(x,-1.52,2.52+.25*i),(.34,.18,.32),"coat_light",.039,(0,14*sign,0))
            box("Body",(x,-1.64,2.56+.25*i),(.16,.07,.10),"plate_rim",.016)

    # Lantern with visible cage, lower bronze rim and a pale flame.
    box("Body",(0,2.05,3.73),(1.65,.45,.28),"obsidian",.072)
    box("Body",(0,2.31,3.73),(1.36,.19,.14),"gold",.043)
    box("Body",(0,2.46,3.49),(.41,.35,.47),"gold_dark",.085)
    box("Body",(0,2.66,3.51),(.24,.17,.22),"gold_light",.045)
    center=P(0,2.70,2.59)
    for z,r,h,slot in ((1.82,.64,.19,"gold_dark"),(1.96,.68,.13,"gold_light"),
                       (2.08,.54,.17,"bronze"),(3.12,.55,.16,"bronze"),
                       (3.25,.64,.13,"gold_light"),(3.36,.48,.15,"gold_dark")):
        b.cyl("Body",P(0,2.7,z),Vector((0,0,1)),r,h,sides=8,slot=slot,jitter=.015)
    for i in range(8):
        a=i*math.tau/8
        dx,dy=math.cos(a)*.47,math.sin(a)*.47
        box("Body",(dx,2.70+dy,2.61),(.113,.113,1.03),"gold",.022)
        box("Body",(dx,2.70+dy,2.18),(.17,.17,.19),"gold_dark",.026)
    b.spike("Body",center-Vector((0,0,.49)),center+Vector((0,0,.36)),
            width=.71,tip_width=.30,sides=6,slot="glow_core",jitter=0)
    gem("Body",(0,2.70,2.99),(.30,.32,.49),"glow_hot")
    box("Body",(0,3.16,2.20),(.44,.19,.28),"gold",.034)
    gem("Body",(0,3.29,2.20),(.19,.15,.22),"glow_edge")

    # Three closed, overlapping web bays per wing. Outer profiles are stepped between the finger tips.
    root=(1.87,-.47,4.59)
    wrist=(5.18,-1.04,7.35)
    fingers=[(8.20,-1.46,7.68),(7.79,-1.48,4.96),(6.13,-1.37,3.69),(4.31,-.97,3.04)]
    mids=[(6.88,-1.23,7.39),(6.58,-1.37,5.75),(5.57,-1.25,4.98),(4.79,-.96,4.45)]
    cutouts=[
        [(7.52,-1.49,7.16),(7.19,-1.46,6.57),(7.16,-1.44,5.67),(7.46,-1.46,5.31)],
        [(7.08,-1.47,4.99),(6.55,-1.42,4.95),(6.08,-1.35,4.77),(5.90,-1.29,4.29)],
        [(5.43,-1.32,3.95),(4.96,-1.26,3.90),(4.52,-1.12,3.58)],
    ]
    for i,cutout in enumerate(cutouts):
        bay=[wrist,mids[i],fingers[i],*cutout,fingers[i+1],mids[i+1]]
        plate(bay,.23,("wing_light","wing","wing_back")[i],True,"Wing_L","wing_back")
        studs(bay,i)
    plate([root,(3.44,-.69,6.26),wrist,mids[-1],fingers[-1],(3.57,-.85,3.62),
           (2.75,-.66,3.80),(2.18,-.46,3.58)],.30,"wing_back",True,"Wing_L","wing")
    for i,(mid,tip) in enumerate(zip(mids,fingers)):
        for start,end,drop,slot in ((wrist,mid,.26,"coat_light"),(mid,tip,.20,"plate_rim")):
            b.spike("Wing_L",P(start[0],start[1]+.07,start[2]),P(end[0],end[1]+.06,end[2]),
                    width=drop,tip_width=.13 if end==tip else .19,sides=5,slot=slot,mirror=True)
        bend=(tip[0]+(.2 if i<2 else .06),tip[1],tip[2]-.10 if i else tip[2]+.23)
        b.spike("Wing_L",P(*tip),P(*bend),width=.21,tip_width=.025,sides=5,
                slot="glow_edge" if i in (0,3) else "ivory",mirror=True)
    for a,c,w,slot in ((root,(3.44,-.74,6.00),.58,"obsidian"),
                      ((3.44,-.74,6.00),(4.37,-.92,6.65),.49,"coat"),
                      ((4.37,-.92,6.65),wrist,.39,"plate")):
        b.spike("Wing_L",P(*a),P(*c),width=w,tip_width=w*.68,sides=5,slot=slot,mirror=True)
    for i in range(5):
        x=2.53+i*.48
        f=-.32-i*.10
        z=4.91+i*.49
        box("Wing_L",(x,f,z),(.42,.33,.29),"plate",.049,(0,-35,7),True)
        box("Wing_L",(x,f+.20,z+.04),(.24,.102,.17),"plate_rim",.028,(0,-35,7),True)
    box("Wing_L",(5.06,-.81,7.13),(.67,.35,.63),"gold_dark",.082,(0,45,0),True)
    box("Wing_L",(5.06,-.60,7.13),(.51,.17,.51),"gold",.061,(0,45,0),True)
    gem("Wing_L",(5.06,-.454,7.13),(.38,.24,.46),"glow_edge",True)
    box("Wing_L",(5.22,-.95,7.35),(.72,.49,.31),"obsidian",.073,(2,-21,0),True)
    b.spike("Wing_L",P(5.14,-1.00,7.36),P(5.52,-.91,7.94),width=.35,
            tip_width=.035,sides=5,slot="ivory",mirror=True)
