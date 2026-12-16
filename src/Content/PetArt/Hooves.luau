local sides={-1,1}
local gold,ivory,ink="ffc645","fff3d4","301d38"
local coats={
    GiltAntler={"fff1dd","9a4184","ffbc48","!ff5293","stag"},
    verdantstag={"28a87a","114757","ffc43b","!b8ff6e","stag"},
    Laurelfawn={"f3e7d4","3e7967","efa92c","bfff93","stag"},
    SundialFawn={"e38949","713955","ffc347","fff589","stag"},
    AlabasterOx={"fff1cc","655582","ffbd38","!9cffee","ox"},
    Sunback={"b44126","4b2030","ff9325","!ffcf29","ox"},
    NimbusRunner={"e0f6ff","4263b3","ffca56","!85ffff","horse"},
    AtriumColt={"d5ac84","543760","eab737","fffcbe","horse"},
    OchreJack={"b67548","6a4041","27cdb1","fff691","donkey"},
}
local function hooves(k,key)
    local B,L,G,S,J=k.box,k.beam,k.gem,k.stud,k.joint
    local c,d,a,g,kind=unpack(coats[key])
    local ox=kind=="ox"
    local stag=kind=="stag"
    local myth=k.tier==6
    local bloom=key=="GiltAntler"
    local h=ox and 1.923 or 2.45
    local w=ox and 1.93 or 1.272
    local width=ox and 1.84 or 1.153
    local foot=ox and .546 or .362
    B(c,0,1.31,-.381,width,ox and 1.366 or 1.063,2.1,.115)
    B(d,0,1.215,.442,width*1.08,1.113,.728,.068)
    B(c,0,h-.493,.565,w*.776,1.307,.946,.08,0,.26)
    B(c,0,h,.951,w,1.062,1.071,.078)
    B(ox and "e79d77" or ivory,0,h-.294,1.638,w*.746,.527,.704,.058)
    B(ox and d or ink,0,h-.498,1.631,w*.66,.23,.544,.033)
    k.smile(h-.427,2.002,.433)
    k.pair(w*.266,h+.085,1.489,w*.216,bloom and "ac40b4" or d,ox and .19 or -.096)
    for _,s in sides do
        B(d,s*w*.207,h-.221,1.992,.098,.094,.035)
        local ear=kind=="donkey" and .964 or ox and .139 or .385
        L(c,s*w*.38,h+.3,.761,s*(w*.5+.38),h+.4+ear,.68,.361,.238,.592)
        L(bloom and "f69db5" or d,s*w*.427,h+.374,.874,s*(w*.5+.34),h+.38+ear,.757,.171,.094,.37)
        for i=0,1 do
            local x,z=width*.366,.308-i*1.337
            if key=="AtriumColt" then J(i==0 and "Leg_F" or "Leg_B",s,x*s,1.042,z) end
            B(c,x*s,.831,z,foot*1.067,.911,foot*1.125,.049)
            B(d,x*s,.215,z+.038,foot*1.05,.43,foot*1.23,.044)
            B(a,x*s,.443,z,foot*1.152,.142,foot*1.177,.024)
            B(c,x*s,.677,z,foot,.36,foot,.021)
            G(a,x*s,.69,z+foot*.531,foot*.645,.493,.122)
            if myth then
                B(g,x*s,.238,z+.04,foot*1.071,.061,foot*1.25)
                G(g,x*s,.688,z+foot*.592,foot*.357,.271,.075)
            end
            J()
        end
        for i=0,3 do S(c,s*width*.5,1.444,-.362-i*.24,.133,s) end
        -- Overlapping coloured ruff, from cheek to shoulder.
        for i=0,(myth and 4 or 2) do
            local x=w*.399+i*.035
            local y=h-.234-i*.208
            L(i%2==0 and d or (bloom and "d965cb" or a),x*s,y,.706,(x+.172)*s,y-.421,.457,.369,.463,.112)
            if myth then
                L(bloom and "ec88e9" or a,x*s,y-.056,.882,(x+.112)*s,y-.399,.807,.204,.187,.041)
            end
        end
        if stag then
            local rise=key=="SundialFawn" and .65 or 1
            L(a,.344*s,h+.332,.85,.58*s,h+.832,.581,.192,.189,.859)
            L(a,.54*s,h+.772,.589,(bloom and 1.66 or 1.28)*s,h+.91,.459,.171,.158,.936)
            for i=0,2 do
                local x=.601+i*(bloom and .521 or .328)
                local y=h+.817+i*.049
                local top=y+rise*(.681-i*.077)+(bloom and .28 or 0)
                L(a,x*s,y-.046,.531,(x+.178)*s,top-.179,.419,.158,.146,.724)
                L(a,(x+.157)*s,top-.246,.429,(x+.133)*s,top,.306,.122,.113,.144)
                if bloom then
                    k.flower((x+.094)*s,i==1 and top-.181 or y+.071,.654,.234,"ff9bd0")
                else
                    G(g,(x+.135)*s,top-.013,.307,.136,.195,.122)
                    if key=="Laurelfawn" or key=="verdantstag" then
                        L(d,x*s,y+.04,.598,(x-.163)*s,y+.342,.51,.132,.093,.076)
                    end
                end
            end
            if bloom then
                k.flower(.804*s,h-.224,.902,.273,"ffc1ef")
                k.flower(.731*s,h+1.637,.409,.195,"ff92ca")
                for j=0,3 do
                    for i=0,2 do
                        local x=.596+i*.148
                        local y=h-.151-j*.227
                        L((i+j)%2==0 and "c552c5" or "ec87df",s*x,y,.843-i*.183,s*(x+.073),y-.402,.955-i*.181,.21,.23,.09)
                    end
                end
            end
        elseif ox then
            L(ivory,.691*s,h+.289,.758,1.403*s,h+.397,.731,.337,.324,.871)
            L(ivory,1.324*s,h+.312,.731,1.53*s,h+.925,.647,.309,.285,.58)
            L(g,1.492*s,h+.79,.667,1.479*s,h+1.199,.585,.204,.222,.059)
            B(a,1.031*s,h+.34,.748,.149,.369,.376,.026)
            for i=0,3 do
                local z=-.253-i*.295
                L(d,.445*s,1.742,z,.652*s,2.36-i*.082,z-.25,.347,.377,.188)
                G(g,s*.716,1.947,z,.414,.664,.234)
                B(a,s*.929,1.45,z,.089,.579,.118,0,0,(i%2==0 and .463 or -.463))
            end
        elseif key=="NimbusRunner" then
            k.feathers(s,.547,1.528,-.217,1.667,d,c,a,g)
        else
            B(d,.666*s,1.37,-.622,.132,.841,1.041,.047)
            B(a,.724*s,1.032,-.622,.078,.115,.994)
            for i=-1,1 do G(g,.743*s,1.324,-.622+i*.239,.089,.377,.206) end
        end
    end
    if key=="SundialFawn" then k.halo(h+.536,.822,1.04,gold,g) end
    if kind=="horse" or kind=="donkey" then
        for i=0,4 do B(i%2==0 and d or a,0,h+.5-i*.092,1.19-i*.248,.414,.404,.37,.036,0,.359) end
        for i=-1,1 do L(i==0 and a or d,i*.092,1.672,-1.319,i*.162,.401,-1.995,.26,.401,.481) end
        B(a,0,1.843,-.636,1.379,.219,1.117,.05)
    else
        B(ivory,0,1.58,-1.452,.299,.466,.343,.066,0,.56)
    end
    if not bloom and not ox then k.badge(0,h+.396,1.466,.289,a,g) end
    if ox then
        B(d,0,h+.506,1.173,1.59,.308,.691,.047)
        k.badge(0,h+.502,1.574,.353,a,g)
        B(a,0,h-.411,2.057,.196,.163,.119,.021)
    end
    k.badge(0,ox and .984 or 1.292,ox and .86 or 1.019,.374,a,g)
end
local art={}
for key in coats do art[key]=hooves end
return art
