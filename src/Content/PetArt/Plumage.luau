local sides={-1,1}
local milk,ink,gold="fff7dd","241b3e","ffae26"
local birds={
    Pinecrest={"20b989","125059","d8ffa7","ff6432","ffdf54"},
    Galinha={"fff3cf","c08059","ffe799","ed3934","ffb833"},
    icepuffin={"233459","182440","f5ffff","ec5047","ffba39"},
    auroraowl={"627fc0","31305f","edffff","ffbf35","!61ffe2"},
    CloudLark={"718df4","4839a2","f4faff","ffbb34","!ffed8e"},
    GlacierPenguin={"304578","152450","efffff","26d5cb","!8fffff"},
    Puffrost={"cfebff","5e63ab","fcffff","68bafa","!95ffff"},
}
local function bird(k,key)
    local B,L,G,S,J=k.box,k.beam,k.gem,k.stud,k.joint
    local c,d,b,a,g=unpack(birds[key])
    local owl=key=="auroraowl" or key=="Puffrost"
    local hen=k.tier==1
    local flying=owl or key=="CloudLark"
    local puffin=key=="icepuffin"
    local h=hen and 1.431 or 1.781
    B(c,0,h*.57,-.069,1.441,h*.79,1.431,.14)
    B(b,0,h*.514,.596,1.154,h*.564,.343,.091)
    B(c,0,h+.153,.127,owl and 1.969 or 1.598,1.179,1.384,.119)
    for _,s in sides do
        if key=="Pinecrest" then J("Leg_F",s,s*.388,.515,.034) end
        B(gold,s*.388,.314,.03,.204,.441,.204,.023)
        B(gold,s*.388,.129,.125,.489,.233,.615,.031)
        for i=-1,1 do B(hen and gold or milk,s*.39+i*.147,.087,.443,.126,.14,.25,.02) end
        J()
        if not hen then
            B(b,s*.417,h+.126,.813,owl and .922 or .714,.821,.203,.077,s*.157)
        end
        if owl then
            for i=0,2 do
                L(i==1 and a or d,s*(.52+.156*i),h+.604,.318,s*(.941+.187*i),h+1.259-i*.139,.145,.25,.299,.082)
            end
        end
        if flying then
            k.feathers(s,.669,1.427,-.041,k.tier==6 and 1.896 or 1.749,d,c,a,g,true)
            for i=0,2 do
                for j=0,1 do
                    local x=s*(.159+j*.272)
                    L(i%2==0 and b or c,x,1.199-i*.211,.796,x,.908-i*.211,.861,.275,.14,.438)
                end
            end
        else
            B(d,s*.762,.966,-.237,.271,.606,.973,.067,0,hen and -.27 or .26)
            for i=0,2 do
                B(c,s*.863,1.116-.164*i,-.454+i*.165,.146,.245,.643,.03,0,-.309)
            end
        end
        for i=0,1 do S(c,s*(owl and .982 or .801),h+.268,.237-i*.245,.119,s) end
    end
    k.pair(owl and .473 or .398,h+.233,hen and .819 or .914,owl and .488 or .377,
        owl and g or d,owl and .263 or nil,owl and "fierce" or nil)
    B(puffin and a or gold,0,h-.024,.97,puffin and .633 or .491,.252,.489,.041)
    if hen then
        B("ee7620",0,h-.186,.967,.388,.092,.402,.016)
        B(a,0,h-.369,.813,.206,.289,.201,.042)
        for i=0,2 do
            B(i==1 and g or a,0,h+.822,.515-i*.331,.219,.449-i*.058,.369,.051,0,-.392)
            L(i==1 and a or d,0,1.013,-.608,0,1.361+i*.228,-1.194+i*.159,.34,.217,.34)
        end
    else
        L(gold,0,h-.093,1.132,0,h-.446,1.054,.348,.224,.096)
        if puffin then B(gold,0,h,.966,.641,.062,.496) end
        if flying then
            k.badge(0,1.207,.887,.244,a,g)
            for i=-2,2 do L(i%2==0 and a or c,i*.108,.911,-.62,i*.333,.711,-1.462+math.abs(i)*.163,.298,.188,.09) end
            if key=="CloudLark" then
                k.halo(h+.993,.055,.735,gold,g)
                for i=-1,1 do L(a,i*.152,h+.675,.147,i*.341,h+1.142-math.abs(i)*.145,-.232,.177,.236,.13) end
            elseif key=="auroraowl" then k.crown(h+.806,.291,1.271,gold,g)
            else
                for i=-2,2 do G(i%2==0 and g or a,i*.162,h+.763,.284,.211,.635-.114*math.abs(i),.227) end
            end
        elseif not puffin then
            B(a,0,1.347,0,1.683,.277,1.692,.092)
            B(a,.414,1.025,.853,.342,.69,.129,.032,-.18)
            for i=0,2 do B(b,.393,.811+i*.123,.927,.349,.049,.036,0,-.18) end
            B(d,0,h+.728,0,1.185,.193,1.126,.04)
            for i=-1,1 do G(g,i*.282,h+.909,0,.38,.817-.193*math.abs(i),.379) end
        end
    end
end
local art={}
for name in birds do art[name]=bird end
function art.Wishwing(k)
    local B,L,G=k.box,k.beam,k.gem
    B("ff9621",0,1.327,0,1.468,1.376,.823,.103)
    B("ffdc43",0,1.369,.322,1.309,1.306,.297,.069)
    for i=1,5 do
        local a=i*math.pi*.4
        local x,y=math.sin(a),math.cos(a)
        L(gold,x*.49,1.355+y*.49,0,x*1.41,1.355+y*1.41,0,.841,.663,.058)
        L("fff287",x*.559,1.355+y*.559,.319,x*1.336,1.355+y*1.336,.04,.68,.193,.054)
        G("!fff0ae",x*1.363,1.355+y*1.363,0,.184,.236,.193)
    end
    k.pair(.318,1.469,.472,.344,"7544db")
    k.smile(1.122,.482,.48)
    for _,s in sides do
        B("ff8188",s*.493,1.257,.489,.165,.078,.046)
        B("643cce",s*.426,.277,.073,.416,.402,.56,.05,-s*.217)
        k.feathers(s,.547,1.414,-.162,1.251,"9a59ed","ffb1d9",milk,"!ffe69b",true)
    end
    k.halo(2.532,0,.596,gold,"!fffeca")
end
return art
