local ink,milk,gold="201833","fff2d6","ffbc37"
local sides={-1,1}
-- Coat, shadow, bib, trim, jewel and silhouette.
local pets={
    CanopyMask={"4ab868","163d43","ffedbc","c7ef53","ffbf31","raccoon"},
    Patchpup={"eb9051","924153","fff0d6","ff91aa","48e1c4","pup"},
    Starstitch={"a380ed","533577","ffdaef","f878ac","ffed75","cat"},
    Moonpurr={"342060","1a123f","bb91ff","8d56ef","!38ffed","cat"},
    Coinpurr={"fff4cf","972640","ffca5b","ea4336","!43fcbc","lucky"},
    Bytebit={"42407c","161638","779afa","ff49bd","!4df3ff","robot"},
    Voltail={"2b3c9c","191544","ebfcff","ffe529","!33fcff","volt"},
    SandglassFox={"dc672c","782e31","ffe59f","179690","!54ffe4","glass"},
    Sandsnoot={"edb65f","9a4433","fff4d6","ff7950","1cded7","fennec"},
    Raposa={"ff8a36","8d3534","fff2cf","f56456","65dabb","fennec"},
    Rimehound={"3b66b2","192349","d9fcff","739ffb","!56eeff","wolf"},
    ObsidianHound={"30304a","131325","9489ab","ffad24","!42ffbc","hound"},
    Lobo={"4682ab","182650","cdf8ff","7b84eb","!8effae","wolf"},
    Hyena={"bd7a3d","542337","ffcb76","e95530","faaf37","hyena"},
    Leao={"ec9820","782341","fff2ae","ce4c20","ffea56","lion"},
    Lumane={"fff3cc","593661","f5d490","ffac1a","!fff393","lion"},
}
local function draw(k,key)
    local B,L,G,S,J=k.box,k.beam,k.gem,k.stud,k.joint
    local c,d,b,a,g,kind=unpack(pets[key])
    local myth,rare=k.tier==6,k.tier>=5
    local lion=kind=="lion"
    local wolf=kind=="wolf" or kind=="hound"
    local cat=kind=="cat" or kind=="lucky"
    local fox=kind=="glass" or kind=="volt" or kind=="fennec"
    local robot=kind=="robot"
    local sit=kind=="lucky" or key=="Moonpurr"
    local h=sit and 1.973 or lion and 1.833 or fox and 1.496 or 1.401
    local w=wolf and 1.53 or fox and 1.44 or 1.678
    local z=sit and .127 or .603
    local f=z+.573
    local legs=key=="CanopyMask" or key=="Starstitch" or key=="ObsidianHound"
    B(c,0,sit and .896 or .972,-.322,1.336,sit and 1.51 or 1.033,sit and 1.14 or 1.818,.117)
    B(b,0,.794,sit and .195 or .511,1.082,.785,.346,.083)
    B(a,0,h-.454,z-.32,1.446,.287,1.05,.061)
    B(c,0,h+.222,z,w,1.23,1.154,.09)
    if kind=="raccoon" or robot then
        B(d,0,h+.266,f,w-.082,robot and .973 or .543,.156,.064)
        if robot then B("0b1326",0,h+.259,f+.044,w-.198,.824,.154,.058) end
    end
    local tilt=(lion or wolf or kind=="volt" or kind=="hyena") and .218 or (kind=="pup" and -.235 or nil)
    local gaze=wolf or kind=="volt" or lion or robot
    local face=f+(robot and .12 or kind=="raccoon" and .08 or 0)
    k.pair(w*.258,h+.331,face,w*.225,(gaze or cat) and g or d,tilt,gaze and "fierce" or nil)
    local depth=cat and .212 or wolf and .627 or fox and .521 or .371
    local snout=face+depth
    if robot then
        for _,s in sides do
            B(g,s*.557,h+.018,face,.214,.049,.043)
            B(a,s*.875,h+.29,z,.237,.644,.709,.043)
            for i=-1,1 do B(g,s*1.001,h+.27+i*.139,z,.038,.06,.36) end
        end
        B(g,0,h+.062,face+.031,.32,.045,.054)
        for _,s in sides do B(g,s*.17,h+.097,face+.03,.043,.115,.056) end
    else
        local broad=lion or wolf
        B(b,0,h-.107,face+depth*.45,broad and 1.074 or .886,.446,depth*1.104,.052)
        B(broad and d or ink,0,h+.032,snout,.318,.183,.127,.022)
        B(ink,0,h-.107,snout+.021,.042,.154,.034)
        for _,s in sides do
            B(ink,s*.119,h-.162,snout+.021,.255,.049,.047,0,s*.179)
            if broad then L(milk,s*.343,h-.275,snout-.039,s*.344,h-.544,snout-.011,.119,.133,.066) end
            if cat then
                for i=0,1 do B(b,s*.68,h-.048-i*.116,f+.122,.443,.041,.046,0,s*(.168-i*.309)) end
            elseif not broad then B("ff907c",s*w*.358,h-.013,f+.036,.204,.088,.096) end
        end
    end
    for _,s in sides do
        local x=w*.357
        local rise=kind=="fennec" and 1.174 or fox and .977 or cat and .839 or .621
        if kind=="pup" or robot then
            B(d,s*.864,h+.389,z+.132,.413,.952,.588,.059,s*.183)
            B(a,s*.888,h+.284,z+.427,.287,.552,.039,.011,s*.18)
        elseif lion or kind=="raccoon" or kind=="hyena" then
            B(d,s*x,h+.859,z,.596,.569,.369,.056,-s*.228)
            B(b,s*x,h+.859,z+.174,.384,.36,.069,.021,-s*.228)
        else
            local spread=fox and .478 or .212
            local X,Y=x+spread,h+.669+rise
            L(c,s*(x-.122),h+.641,z,s*X,Y,z-.148,fox and .679 or .589,.457,.21)
            L(d,s*(x-.107),h+.748,z+.212,s*X,Y-.026,z-.049,.42,.122,.069)
            L((myth or wolf) and g or "ff92a7",s*(x-.059),h+.794,z+.274,s*(X-.07),Y-.156,z+.052,.253,.061,.048)
        end
        for i=0,1 do
            local p=sit and .294-i*.847 or .31-i*1.253
            local u=(sit and i==1) and .552 or .469
            if legs then J(i==0 and "Leg_F" or "Leg_B",s,u*s,.787,p) end
            if kind=="lucky" and i==0 and s==1 then
                B(c,.723,1.067,.554,.471,.784,.496,.061,-.27)
                B(a,.779,1.28,.633,.485,.127,.502,.028)
                B(c,.782,1.478,.622,.527,.382,.551,.057)
                for j=-1,1 do B(d,.781+j*.113,1.454,.891,.034,.125,.043) end
            else
                k.paw(s,u,.862,p,(lion or wolf) and .514 or .422,c,rare and d or b,rare and b or c,rare and a or nil)
            end
            J()
        end
        for j=0,2 do S(c,s*.669,1.088,-.39-j*.274,.106,s) end
        if lion then
            for i=0,6 do
                local angle=math.pi*(i+.48)/7
                local u,v=math.sin(angle),math.cos(angle)
                local function mane(color,r,z1,z2,width)
                    L(color,s*u*.614,h+.11+v*.559,z1,s*u*r,h+.11+v*r,z2,width,.546,.344)
                end
                mane(d,1.37,z-.34,z-.612,.587)
                mane(a,i%2==0 and 1.342 or 1.186,z+.116,z-.235,.518)
                mane(i%2==0 and gold or b,1.097,z+.217,z+.14,.37)
                if myth then G(g,s*u*1.123,h+.11+v*1.114,z+.142,.117,.161,.182) end
            end
        elseif wolf or fox then
            for i=0,(rare and 2 or 1) do
                L(i%2==0 and b or a,s*(w*.395),h+.184-i*.193,z+.245,s*(w*.665),h+.294-i*.303,z-.086,.27,.39,.061)
            end
            if wolf or kind=="volt" then
                for i=0,3 do
                    local p=.061-i*.338
                    local y=2.39-i*.201
                    L(a,s*.379,1.343,p,s*.498,y,p-.434,.246,.382,.084)
                    G(g,s*.488,y-.144,p-.383,.134,.361,.173)
                    L(g,s*.694,1.292,p,s*.694,.98,p-.235,.098,.054,.715)
                end
                B(d,s*.69,.921,.229,.234,.567,.606,.06)
                G(a,s*.813,.922,.229,.187,.514,.518)
                G(g,s*.856,.922,.229,.196,.269,.298)
            end
        elseif kind=="hyena" then
            for i=0,2 do B(d,s*.666,.84,-.221-i*.374,.075,.17,.182,.014,.27) end
        end
    end
    if lion then
        if myth then k.halo(h+1.559,z,1.011,gold,g) end
        k.crown(h+.842,z,1.301,gold,g)
    elseif kind=="lucky" then
        B(gold,-.226,.746,.848,.98,.98,.25,.112,0.785)
        B("d67917",-.226,.746,.976,.743,.743,.072,.077,.785)
        k.badge(-.226,.746,1.027,.417,gold,g)
        k.crown(h+.876,z,.946,gold,g)
    elseif kind=="glass" then
        B(d,0,1.551,-.708,1.396,.199,.848,.04)
        for i=0,1 do
            B(gold,0,1.7+i*.659,-.774,.691,.143,.657,.049)
            L(g,0,1.711+i*.601,-.774,0,2.025,-.774,.5,.477,.126)
        end
    elseif key=="Moonpurr" then
        G(g,0,h+.579,f,.416,.417,.168)
        G(c,.092,h+.639,f+.048,.333,.343,.193)
    elseif key=="Patchpup" or key=="Starstitch" then
        B(a,.66,.97,-.752,.066,.619,.636,.03,0,.138)
        for i=-2,2 do B(milk,.699,1.239,-.75+i*.107,.046,.138,.047) end
        k.flower(.554,h+.82,z+.588,.251,g)
    end
    if rare and kind~="lucky" or cat or key=="Patchpup" then k.badge(0,h-.54,z+.268,.237,a,g) end
    if kind=="volt" then
        local function bolt(col,x,t)
            L(col,x,.99,-.911,x,1.674,-1.892,t,t,.92)
            L(col,x,1.606,-1.866,x,1.771,-1.288,t,t)
            L(col,x,1.71,-1.327,x,2.782,-2.047,t,t,.066)
        end
        bolt(a,0,.402)
        for _,s in sides do bolt(g,.191*s,.116) end
        k.badge(0,h+.684,f,.203,a,g)
    elseif kind=="raccoon" or cat or robot or kind=="pup" then
        local x=sit and .967 or .429
        L(c,0,.91,-.764,x,.928,-1.438,.443,.403)
        for i=0,4 do
            B(i%2==0 and d or c,x,.946+i*.228,-1.438,.431,.235,.412,.016)
        end
        B(key=="Moonpurr" and g or b,x-.127,2.103,-1.458,.684,.32,.458,.046)
        if kind=="raccoon" then
            for i=-1,1 do L(i==0 and a or "15864e",0,2.176,z,i*.421,2.637-math.abs(i)*.171,z-.26,.206,.198,.032) end
        end
    else
        L(c,0,1.065,-.993,0,1.528,-1.766,.471,.391,fox and 1.536 or .78)
        L(fox and b or a,0,1.441,-1.711,0,fox and 2.159 or 1.934,-2.115,fox and .715 or .433,.524,.116)
    end
end
local art={}
for key in pets do art[key]=draw end
return art
