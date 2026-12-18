"""Ranch pet art direction. Each recipe combines a licensed silhouette with authored details."""
import math
from mathutils import Vector
from generators.blocks import P


def design(source, detail, coat, trim, accent, glow, *, wings=False, depth=2, material=None, level=.65):
    return {"source": source, "detail": detail, "tint": coat, "wings": wings, "texture_depth": depth,
            "material": material or {}, "level": level,
            "palette": {"coat": coat, "trim": trim, "accent": accent, "glow": glow,
                        "ink": "282036", "cream": "fff1d2"}}


DESIGNS = {
    # Primal Jungle
    "CanopyMask": design("cube/Raccoon","canopy","487957","284638","f6b649","e0f790",level=.71),
    "Sunscale": design("monsters/YellowDragon","sunscale","c6632c","943a4f","faba48","fff08a",wings=True),
    "Sproutback": design("monsters/Tree","sprouts","537e48","236c46","f1bb61","bbf064",level=.59),
    "Pinecrest": design("cube/Chicken","plume","2f8d70","29585b","ed8350","ffe773"),
    # Freak Valley
    "Bellcap": design("monsters/Mushroom","bells","9657b1","663071","f99fc3","a0ffe0",level=.57),
    "Jellyblink": design("monsters/Cyclops","jelly","b64b79","792d6d","ffc36a","ffbadb",level=.82),
    "Honeybuzz": design("monsters/Bee","honey","996f41","3e2d64","ffbf45","ffeaa9",wings=True),
    "Pricklepop": design("monsters/Cactus","cactus","32a082","267a68","f682a2","f6b6ff",level=.73),
    # Plush World
    "Thimblewool": design("cube/Sheep","stitches","b693b5","c16fa3","fae08c","fff2bd",level=.62),
    "ButtonSnout": design("cube/Pig","buttons","d69b99","a75c85","6cdbbc","a8ffdb",level=.67),
    "Patchpup": design("wild/ShibaInu","patch","e6a970","a2647e","f7bdce","fff3c4",
                       material={"Main":"df9d72","Main_Light":"fff0d8","Black":"6e4a55"},level=.73),
    "Starstitch": design("cube/Cat","starstitch","a594ca","685d9c","e9b0cd","fff3a1",level=.7),
    # Cursed Lands
    "Wickwing": {"original":True},
    "Fluffkit": {"original":True},
    "Mossbun": {"original":True},
    "Capcub": {"original":True},
    "Gigglehorn": {"original":True},
    "Stitchpaw": {"original":True},
    "Yarnbear": {"original":True},
    "Hexkit": {"original":True},
    "Gloomhorn": {"original":True},
    "Cogpup": {"original":True},
    "Pistonhog": {"original":True},
    "Cometpup": {"original":True},
    "Halolynx": {"original":True},
    "Dunecub": {"original":True},
    "Sunmane": {"original":True},
    "Snowkit": {"original":True},
    "Glacibear": {"original":True},
    "Laurelpup": {"original":True},
    "Marblehorn": {"original":True},
    "Glitchpup": {"original":True},
    "Pixelynx": {"original":True},
    "Coincub": {"original":True},
    "Gemhorn": {"original":True},
    "Veilwhisp": design("monsters/Ghost","veil","506ba8","41446e","b9c9ed","99ffe4",level=.58),
    "Bonekeeper": design("cube/Skeleton","bone","827aa0","413660","c09bd7","c7a6ff",level=.55),
    "BrineHex": design("monsters/Cthulhu","brine","337c79","233e67","bf739e","8dfdcc",wings=True,level=.61),
    # Monster Factory
    "Gaugekeeper": design("mech/Leela","gauge","475a68","386985","e6b153","9ff7ea",
                          material={"Main":"527789","Accent":"dba24c","Eye":"adfff6","Grey":"394a58"},level=.7),
    "RivetRover": design("mech/George","rivets","84705d","78493a","d1aa6b","ffa875",
                         material={"Main":"915842","Accent":"e1ae67","Eye":"ffd4a5","Grey":"4f515c"},level=.61),
    "Kilnheart": design("mech/Stan","kiln","714b48","5d3b46","f38b41","ffd35e",
                        material={"Main":"703c42","Accent":"ec7641","Eye":"ffd085","Grey":"453b48"},level=.69),
    "Pressmaster": design("cube/Giant","press","5f7674","364b5c","e1b54e","b9fb91",level=.63),
    # Celestial Kingdom
    "SundialFawn": design("monsters/Deer","sundial","c09867","ac7455","f2ce67","fff6b8",level=.7),
    "NimbusRunner": design("wild/Horse_White","nimbus","b8d5ef","6dadd3","fae099","aafffb",
                           material={"Main":"b8cee8","Main_Light":"faf4df","Black":"637aa8","Grey":"7f9abd"},level=.62),
    "CloudLark": design("monsters/Chicken","lark","a8bfd9","557fbb","ffc971","d4fffc",wings=True,level=.66),
    "Moonclaw": design("monsters/Crab","moon","6a70ac","4d477f","eac083","b2f8ff",level=.51),
    # Sunbaked Savanna
    "SandglassFox": design("wild/Fox","sandglass","d09156","815147","49b4a8","96f4d0",
                           material={"Main":"d4904a","Main_Light":"ffe6b4","Black":"513843"},level=.69),
    "Sunback": design("wild/Bull","sunback","ab5c41","663d42","fec66c","fff2a1",
                      material={"Main":"9d5243","Main_Light":"d9945c","Black":"503440","Grey":"986541"},level=.7),
    "OchreJack": design("wild/Donkey","saddle","b27c52","89544d","43c1b6","a5f8da",
                        material={"Main":"b88357","Main_Light":"edd19a","Black":"5b4443"},level=.58),
    "AcaciaQuill": design("cube/Hedgehog","quills","ad6746","8c5041","eab55c","a7ffee",level=.64),
    # Frostpine Hollow
    "Rimehound": design("wild/Husky","rime","7794ac","455a89","a0cbfd","98f9ff",
                        material={"Main":"6385a6","Main_Light":"e4f6ff","Black":"293952","Grey":"4e678a"},level=.63),
    "Bergkin": design("cube/Yeti","berg","729dce","435f9b","d0e8ff","85f6ff",level=.76),
    "GlacierPenguin": design("monsters/Penguin","scarf","506693","37678f","82dddc","d6ffff",level=.56),
    "FrostRing": design("monsters/Panda","ring","6989b5","3e5995","c4e6f4","92ffee",level=.65),
    # Marble Sanctum
    "AtriumColt": design("cube/Horse","caparison","c8bea9","9f7152","ddb665","fde5a0",level=.67),
    "Laurelfawn": design("wild/Deer","laurel","c7b9a2","5f8a6d","e1ba69","c8ffd8",
                         material={"Main":"c8ac89","Main_Light":"fae6ca","Black":"6e574c"},level=.76),
    "AlabasterOx": design("wild/Cow","marble","d4cbbc","878098","ecc67a","ffeabb",
                          material={"Main":"cfc7ba","Main_Light":"f6e5cb","Black":"968c91","Grey":"a9a0a9"},level=.59),
    "AtriumWarden": design("cube/Skeleton_Armor","warden","a8a4b7","7c7b8e","e3bc67","fff3a8",level=.75),
    # Neon Circuit
    "PixelBoar": design("monsters/Pig","pixel","864d9e","572f72","f28ac6","91ffec",level=.67),
    "PulseRelay": design("mech/Mike","relay","4852a0","424681","837cde","64ffdc",
                         material={"Main":"4a55a1","Accent":"be62bc","Eye":"83ffee","Grey":"363d75"},level=.75),
    "HexHopper": design("monsters/Alien","hex","356778","324372","af71d7","76ffdf",level=.74),
    "SplineDrake": design("monsters/GreenDemon","circuit","337a86","3f447e","8c7fd7","6effe2",wings=True,level=.7),
    # Gilded Vault
    "TopazImp": design("cube/Demon","topaz","5c3c4a","492e48","f6bd65","fff1a4",level=.71),
    "Mintminder": design("cube/Goblin","mint","537a52","324d46","e9b95d","b9ff9d",level=.54),
    "GiltAntler": design("wild/Stag","gilt","69533f","584040","edb753","b1ffe1",
                         material={"Main":"71523e","Main_Light":"c3a26c","Black":"392b3a"},level=.71),
    "ObsidianHound": design("cube/Wolf","obsidian","46424b","252736","df9e4b","a8ffbb",level=.62),
}


def decorate(kit, spec, size, surface, pivots):
    motif = spec["detail"]
    level = spec["level"]
    up, front, right = Vector((0,0,1)), Vector((0,-1,0)), Vector((1,0,0))
    def hit(direction, offset):
        result, _, _, _ = surface.ray_cast(offset + direction * 5, -direction)
        return result if result is not None else surface.find_nearest(offset)[0]

    def face(x=0,z=None):
        return hit(front,P(x*size.x,0,level if z is None else z))

    def back(x=0,z=None):
        return hit(-front,P(x*size.x,0,level if z is None else z))

    def top(x=0,f=0):
        return hit(up,P(x*size.x,f*size.y,0))

    def flank(sign, f=0, z=None):
        return hit(right*sign,P(0,f*size.y,level if z is None else z))

    def plate(p, size, slot, rotation=(0,0,0), bone="Body"):
        kit.box(bone,p,size,rot=rotation,bevel=min(size)*.24,slot=slot)

    def jewel(p, size, slot="accent", bone="Body"):
        kit.gem(bone,p,(size,size*.65,size*1.12),slot=slot)

    def bar(a,b,width,slot="trim",tip=.005,bone="Body"):
        kit.spike(bone,a,b,width=width,sides=5,tip_width=tip,slot=slot,twist=20)

    def badge(p, direction, radius=.11, glow=True):
        kit.cyl("Body",p+direction*.016,direction,radius,.062,sides=8,slot="trim")
        kit.cyl("Body",p+direction*.052,direction,radius*.79,.025,sides=8,slot="accent")
        jewel(p+direction*.082,radius*.79,"glow" if glow else "cream")

    def crown(position, style="leaf", height=.22, spread=.11):
        for i in (-2,-1,0,1,2):
            h = height*(1-.18*abs(i))
            start = position+right*i*spread*.46
            end = start+right*i*spread*.76+up*h-front*(.09+.018*i)
            if style=="crystal":
                bar(start-up*.02,end,height*.61,"trim",tip=.019)
                jewel(start.lerp(end,.64),height*.62,"glow" if i%2==0 else "accent")
            elif style=="flame":
                bar(start-up*.02,end,height*.57,"accent",tip=.007)
                bar(start.lerp(end,.42),end+up*.044,height*.29,"glow")
            else:
                bar(start-up*.02,end,height*.52,"trim" if i%2 else "accent",tip=.019)
                bar(start.lerp(end,.26)+front*.023,end,height*.14,"glow")

    def stripe(p, side, count=3, slot="cream", size=.044):
        for i in range(count):
            at=p-front*.068*i
            plate(at+(right*side*.013),(size*.55,.018,size*1.32),slot,rotation=(0,0,-12*side))

    if motif in {"lark","circuit"} and not any(limb.startswith("Wing_") for limb in pivots):
        for sign,side in ((1,"L"),(-1,"R")):
            bone="Wing_"+side
            pivot=flank(sign,-.13,.54)
            pivots[bone]=pivot
            shoulder=pivot-right*sign*.039
            wrist=pivot+right*sign*.21-front*.12+up*.125
            bar(shoulder,wrist,.18 if motif=="lark" else .13,"trim",tip=.067,bone=bone)
            for i in range(5):
                start=shoulder.lerp(wrist,.3+i*.145)
                end=start+right*sign*(.09+i*.031)-front*(.175-i*.013)+up*(.018+i*.017)
                bar(start,end,.112 if motif=="lark" else .094,"cream" if motif=="lark" else "accent",
                    tip=.024,bone=bone)
                if i%2==0 and motif=="circuit":
                    bar(start+up*.019,end+up*.019,.022,"glow",tip=.009,bone=bone)

    eye_heights = {"canopy":.67,"buttons":.71,"caparison":.79,"stitches":.67,"obsidian":.7}
    if motif in eye_heights:
        for side in (-1,1):
            point=face(side*.14,eye_heights[motif])+front*.016
            plate(point,(.068,.022,.078),"ink")
            plate(point+front*.016+right*.014+up*.019,(.019,.011,.024),"cream")

    if motif in {"canopy","sprouts","cactus","laurel"}:
        if motif=="sprouts":
            for x,f in ((-.17,-.18),(.17,.14),(.02,.24)):
                crown(top(x,f),"leaf",.17,.085)
        elif motif=="cactus":
            for s in (-1,1):
                p=top(s*.16,-.10)
                kit.cyl("Body",p+up*.051,up,.076,.085,sides=7,slot="trim")
                for i in range(5):
                    a=i*math.tau/5
                    jewel(p+Vec(a,.079,.084),.112,"accent")
                jewel(p+up*.087,.091,"glow")
        elif motif=="laurel":
            for side in (-1,1):
                for i in range(5):
                    p=face(side*(.10+i*.019),.72+i*.036)
                    bar(p-front*.015,p+up*.097+right*side*.052+front*.024,.057,"trim",tip=.012)
            badge(face(0,.52),front,.082)
        else:
            crown(top(0,-.17),"leaf",.23,.12)
            for s in (-1,1):
                p=flank(s,0,.58)
                stripe(p,s,4,"glow",.051)
            badge(face(0,.38),front,.08,False)
    elif motif in {"sunscale","plume","quills","rime","berg","obsidian","gilt"}:
        styles={"sunscale":"flame","plume":"leaf","quills":"leaf","rime":"crystal",
                "berg":"crystal","obsidian":"crystal","gilt":"crystal"}
        height={"sunscale":.22,"plume":.22,"quills":.13,"rime":.19,"berg":.26,"obsidian":.19,"gilt":.12}[motif]
        centers = (0,-.12,-.23) if motif in {"quills","rime","obsidian"} else (0,-.14) if motif=="sunscale" else (.04,)
        for f in centers:
            crown(top(0,f),styles[motif],height,.102)
        if motif=="quills":
            muzzle=face(0,.18)
            plate(muzzle+front*.044,(.27,.12,.13),"cream")
            plate(muzzle+front*.117+up*.028,(.073,.052,.054),"ink")
            for s in (-1,1):
                socket=face(s*.13,.26)
                plate(socket+front*.035,(.142,.092,.146),"accent")
                plate(socket+front*.089,(.091,.028,.100),"ink")
                plate(socket+front*.108+up*.024,(.029,.018,.028),"cream")
        for s in (-1,1):
            p=flank(s,.10,level-.12)
            if motif in {"rime","berg","obsidian","gilt"}:
                badge(p,right*s,.077)
            else:
                stripe(p,s,3,"accent",.067)
    elif motif in {"bells","jelly","honey","veil","brine","moon"}:
        if motif=="jelly":
            p=top(0,0)
            for i in range(7):
                jewel(p+Vec(i*math.tau/7,.129,.036),.105,"accent")
            jewel(p+up*.092,.18,"glow")
        elif motif=="moon":
            p=top(0,-.12)
            for i in range(9):
                a=(i/8-.5)*math.pi*1.28
                jewel(p+Vec(a,.14,.08+.04*math.cos(a)),.105 if i in (0,8) else .125,
                      "glow" if i%3==0 else "accent")
        elif motif=="honey":
            for s in (-1,1):
                p=flank(s,-.11,.58)
                badge(p,right*s,.1)
                badge(p-front*.12,right*s,.066,False)
        else:
            p=top(0,-.14)
            crown(p,"crystal" if motif=="brine" else "leaf",.153,.086)
            for s in (-1,1):
                point=flank(s,.04,level-.07)
                bar(point+up*.09,point-up*.114+right*s*.046,.049,"trim",.036)
                jewel(point-up*.099+right*s*.041,.091,"glow" if motif!="bells" else "accent")
        badge(back(0,.46),-front,.083,False)
    elif motif in {"stitches","buttons","patch","starstitch","scarf"}:
        if motif=="stitches":
            for row,f in enumerate((-.22,-.10,.02,.14)):
                for col,x in enumerate((-.24,0,.24)):
                    p=top(x+.025*(row%2),f)
                    plate(p+up*.026,(.17,.155,.091),"cream" if (row+col)%3 else "accent")
            for s in (-1,1):
                for i in range(3):
                    p=flank(s,-.17+i*.15,.74)
                    plate(p+right*s*.014,(.075,.146,.114),"cream")
        for s in (-1,1):
            p=flank(s,0,level-.09)
            if motif=="buttons":
                kit.cyl("Body",p+right*s*.022,right*s,.105,.065,sides=10,slot="trim")
                for j in (-1,1):
                    for k in (-1,1):
                        jewel(p+right*s*.065+up*j*.033+front*k*.028,.026,"cream")
            else:
                stripe(p,s,5,"cream",.051)
                if motif=="patch":
                    plate(p+right*s*.014,(.038,.33,.138),"accent",rotation=(0,0,8*s))
                if motif=="starstitch":
                    for i in range(5):
                        a=i*math.tau/5
                        jewel(p+right*s*.033+Vector((0,.086*math.sin(a),.086*math.cos(a))),.045,"accent")
                    jewel(p+right*s*.049,.072,"glow")
        p=face(0,level-.22)
        plate(p+front*.01,(.29,.058,.081),"trim")
        if motif=="scarf":
            plate(p+front*.046+P(.083,0,-.084),(.109,.041,.18),"accent",rotation=(0,-17,0))
            stripe(flank(1,.17,level-.20),1,3,"accent",.071)
        else:
            badge(p,front,.067,False)
    elif motif in {"gauge","rivets","kiln","press","relay","hex","pixel","circuit"}:
        core = face(0,level-.17)
        if motif=="pixel":
            for s in (-1,1):
                p=flank(s,-.03,.59)
                for i in range(5):
                    plate(p+P(.018*s,.045*i,.033*(i%3)),(.038,.061,.061),
                          "glow" if i%2==0 else "accent")
        else:
            badge(core,front,.108 if motif not in {"hex","circuit"} else .087)
        if motif=="gauge":
            for s in (-1,1):
                bar(core+right*s*.13,core+right*s*.19+up*.13,.06,"accent",.05)
                jewel(core+right*s*.19+up*.12,.063,"glow")
        elif motif in {"kiln","press","relay"}:
            for s in (-1,1):
                p=flank(s,-.05,level+.03)
                plate(p+right*s*.018,(.068,.219,.153),"trim",rotation=(6,0,0))
                for i in range(3):
                    plate(p+right*s*.052+P(0,-.013,.044*(i-1)),(.015,.178,.018),"glow")
                if motif in {"kiln","relay"}:
                    start=top(s*.13,-.11)-up*.04
                    kit.cyl("Body",start+up*.086,up,.055,.22,sides=7,slot="accent")
                    jewel(start+up*.196,.082,"glow")
        elif motif in {"hex","circuit"}:
            for s in (-1,1):
                p=flank(s,-.02,level-.09)+right*s*.027
                kit.line("Body",[p+P(0,-.13,-.07),p,p+P(0,.13,.03),p+P(0,.16,.17)],thick=.024,slot="glow")
                jewel(p+P(0,.16,.17),.062,"accent")
        else:
            for s in (-1,1):
                p=flank(s,0,level-.14)
                stripe(p,s,3,"accent",.072)
                if motif=="rivets":
                    jewel(p+right*s*.024+up*.112,.076,"glow")
    elif motif in {"sundial","nimbus","lark","bone","warden","topaz","mint","marble"}:
        if motif in {"nimbus","lark"}:
            for s in (-1,1):
                p=flank(s,.067,level-.06)
                for i in range(3):
                    bar(p-front*i*.077,p-front*(.19+i*.079)+up*(.093-i*.032)+right*s*.068,
                        .097,"cream" if i%2==0 else "trim",.026)
            crown(top(0,.11),"leaf",.157,.08)
        elif motif in {"sundial","warden","topaz"}:
            p=top(0,.09)
            kit.cyl("Body",p+up*.038,up,.143,.089,sides=8,slot="accent")
            for i in range(5):
                a=i*math.tau/5
                q=p+Vec(a,.113,.057)
                bar(q,q+Vec(a,.043,.095 if i%2==0 else .128),.065,"trim",.019)
                jewel(q+Vec(a,.043,.105 if i%2==0 else .138),.054,"glow")
        elif motif=="marble":
            for s in (-1,1):
                p=flank(s,-.09,.61)+right*s*.019
                kit.line("Body",[p+P(0,-.14,.043),p,p+P(0,.10,.079),p+P(0,.17,.073)],thick=.016,slot="trim")
                badge(p+front*.087,right*s,.083)
        else:
            for s in (-1,1):
                p=flank(s,.035,level-.08)
                kit.cyl("Body",p+right*s*.031,right*s,.103,.08,sides=8,slot="accent")
                jewel(p+right*s*.073,.115,"trim")
                jewel(p+right*s*.122,.069,"glow")
        badge(face(0,level-.28),front,.091,motif!="bone")
    elif motif in {"sandglass","sunback","saddle","caparison","ring"}:
        p=top(0,-.1)
        if motif=="sunback":
            kit.cyl("Body",p+up*.10,-front,.126,.078,sides=9,slot="accent")
            jewel(p+up*.10+front*.048,.135,"glow")
        elif motif=="ring":
            for i in range(10):
                a=i*math.tau/10
                jewel(p+Vec(a,.128,.09),.104,"glow" if i%2 else "accent")
        else:
            plate(p+up*.005,(min(size.x*.71,.41),.23,.075),"trim")
            plate(p+up*.043,(min(size.x*.64,.37),.19,.027),"accent")
        for s in (-1,1):
            p=flank(s,-.075,level-.15)
            plate(p+right*s*.009,(.048,.218,.14),"trim",rotation=(14,0,0))
            badge(p+right*s*.042,right*s,.078,motif!="saddle")
    else:
        raise ValueError(f"Unknown pet detail: {motif}")


def Vec(angle, radius, height):
    return Vector((math.cos(angle)*radius,math.sin(angle)*radius,height))
