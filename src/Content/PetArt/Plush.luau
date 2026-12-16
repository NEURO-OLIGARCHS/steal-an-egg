local sides={-1,1}
local ink,milk,gold="331e39","fff1cd","ffc23d"
local toys={
    LopBunny={"cbab79","72455a","b0e477","ff9079","bun"},
    Pillowbun={"ffbb99","a24d73","76e6c6","ff90ae","bun"},
    Buttonberry={"ffb95e","b63856","f44469","ff98a3","bear"},
    Thimblewool={"f9e3ff","543d77","b996f6","ff93be","sheep"},
    Ovelha={"fff9e2","433661","97d4ff","eb8ea7","sheep"},
    ButtonSnout={"ff9ea9","933356","36c6bf","ffcfb4","hog"},
    PixelBoar={"a43baf","351961","!3afcf6","ff55b9","boar"},
    AcaciaQuill={"f1a04d","61253a","ffbd23","!7cffe1","quill"},
}
local function toy(k,key)
    local B,L,G,S,J=k.box,k.beam,k.gem,k.stud,k.joint
    local c,d,a,g,t=unpack(toys[key])
    local bear=t=="bear"
    local hare=t=="bun"
    local sit=hare or bear
    local boar=t=="boar"
    local pig=boar or t=="hog"
    local wool=t=="sheep"
    local quill=t=="quill"
    local h=sit and 1.753 or 1.245
    local z=sit and .121 or .783
    local f=z+.601
    local w=sit and 1.942 or wool and 1.391 or 1.637
    B(bear and a or c,0,.936,-.291,1.437,1.23,sit and 1.074 or 1.866,.137)
    if sit then
        B(milk,0,.687,.266,.997,.921,.264,.092)
        B(milk,0,.564,-.892,.506,.502,.522,.092)
    end
    B(wool and d or c,0,h,z,w,1.299,1.213,.124)
    for _,s in sides do
        if sit then
            B(c,s*.691,.357,.367,.636,.652,.756,.097,s*.187)
            B(g,s*.691,.346,.737,.393,.384,.123,.064)
            B(c,s*.652,.979,.315,.389,.635,.395,.075,s*.478)
            if bear then
                B(d,s*.815,h+.631,z,.646,.654,.51,.099,-s*.228)
                B(c,s*.815,h+.631,z+.213,.526,.537,.238,.063,-s*.228)
                B(g,s*.815,h+.631,z+.343,.397,.38,.064,.033,-s*.228)
            else
                local flop=s==1 and key=="Pillowbun"
                B(a,s*.486,h+.923,z,.493,1.087,.438,.073,-s*.175)
                B(g,s*.49,h+.914,z+.208,.284,.845,.083,.027,-s*.175)
                if flop then
                    B(a,.764,h+1.273,z+.132,.752,.366,.591,.069,-.287)
                    B(a,1.017,h+.978,z+.232,.383,.714,.572,.087,.168)
                end
            end
        else
            for i=0,1 do
                local p=.338-i*1.262
                if wool or t=="hog" then J(i==0 and "Leg_F" or "Leg_B",s,s*.482,.669,p) end
                B(boar and d or c,s*.482,.401,p,.431,.661,.425,.046)
                B(d,s*.482,.144,p,.458,.288,.491,.049)
                if k.tier>=3 then B(a,s*.482,.289,p,.468,.096,.477,.02) end
                J()
            end
            if pig then
                L(c,.518*s,1.749,z,s*.865,2.273,z-.162,.58,.452,.396)
                L(g,.526*s,1.821,z+.217,s*.797,2.173,z-.054,.334,.133,.322)
            else
                B(wool and a or d,s*w*.509,h+.339,z,.616,.343,.383,.051,-s*.296)
                B(g,s*w*.539,h+.332,z+.201,.365,.162,.055,.024,-s*.296)
            end
        end
        B(g,s*w*.337,h-.132,f,.21,.104,.097,.016)
    end
    k.pair(w*.245,h+.137,f,w*.215,boar and a or d,boar and .225 or bear and -.198 or nil,boar and "fierce" or nil)
    B(pig and (boar and d or g) or milk,0,h-.238,f+.073,pig and .912 or .786,.476,.353,.054)
    if pig then
        for _,s in sides do
            B(boar and a or d,s*.208,h-.238,f+.247,.135,.189,.061,.014)
            if boar then
                L(milk,s*.427,h-.401,f+.099,s*.694,h-.333,f+.281,.223,.201,.703)
                L(milk,s*.638,h-.38,f+.263,s*.728,h+.013,f+.313,.172,.158,.136)
            end
        end
        B(d,0,.983,-1.336,.534,.498,.142,.036)
        B(c,0,.983,-1.383,.312,.281,.093)
        B(c,.22,1.18,-1.37,.437,.131,.137)
    else
        B(ink,0,h-.134,f+.26,.237,.152,.113,.02)
        B(ink,0,h-.244,f+.269,.041,.17,.047)
        for _,s in sides do B(ink,.117*s,h-.298,f+.27,.251,.049,.043,0,s*.199) end
    end
    if wool then
        for i=-1,1 do
            for j=0,3 do
                B(c,i*.506,1.562+(1-math.abs(i))*.096,.188-j*.384,.579,.493,.472,.093)
                if i~=0 then
                    for y=0,1 do B(c,i*.657,.842+y*.413,.208-j*.398,.416,.47,.491,.061) end
                end
            end
            B(c,i*.434,1.855,z+.392,.519,.372,.574,.07)
        end
    elseif quill or boar then
        for s=-2,2 do
            for j=0,3 do
                local x=s*.252
                local y=1.675+(2-math.abs(s))*.272-j*.08
                local p=.219-j*.367
                local X,Y,Z=x*1.72,y+.59,p-.759
                L((s+j)%2==0 and d or c,x,1.379,p,X,Y,Z,.403,.41,.13)
                L((s+j)%2==0 and a or g,x*1.52,1.379+(Y-1.379)*.739,p-.561,X,Y,Z,.161,.191,.097)
            end
        end
        for _,s in sides do
            B(d,s*.765,.988,-.36,.134,.627,1.429,.04)
            for i=0,3 do B(i%2==0 and g or a,s*.842,1.124-i%2*.179,.119-i*.295,.048,.207,.206,0,0,.785) end
        end
    end
    if key=="Pillowbun" or key=="Buttonberry" or key=="Thimblewool" or key=="ButtonSnout" then
        for i=-2,2 do B(milk,0,h+.644,z+i*.176,.148,.037,.057) end
        local y=sit and .806 or .867
        local p=sit and .468 or .691
        for _,s in sides do B(a,s*.206,y,p,.374,.321,.174,.042,s*.283) end
        k.badge(0,y,p+.077,.202,gold,milk)
        if bear then
            B("ef2853",.488,h+.68,z+.554,.467,.481,.434,.075,-.228)
            for i=-1,1 do
                L("4cca73",.518,h+.86,z+.573,.511+i*.284,h+1.131-math.abs(i)*.138,z+.551,.164,.149,.206)
                B(milk,.503+i*.099,h+.689-i%2*.129,z+.779,.039,.061,.031)
            end
        else
            local x=w*.514
            B(a,x,h+.137,z,.119,.51,.513,.064,0,.344)
            for i=-1,1,2 do B(milk,x+.065,h+.137,z,.063,.364,.059,0,0,i*.785) end
        end
    end
end
local art={}
for key in toys do art[key]=toy end
return art
