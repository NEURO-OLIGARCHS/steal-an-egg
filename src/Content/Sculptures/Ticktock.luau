local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local gold,brass,ink,teal,light,red="ffcf61","b76428","2d2141","158e95","77f3dc","e64051"
    -- Lacquered bell chassis with a scalloped collar and enamel heart.
    loft(CF(),{{.23,0,0,ink},{.32,.56,.47,ink},{.4,.74,.57,brass},{.47,.76,.61,gold},{.54,.71,.58,ink},{.75,.65,.55,teal},{1.1,.56,.45,light},{1.22,.45,.36,gold},{1.24,0,0,brass}})
    for i=1,12 do
        local a=i*pi/6
        oval(CF(.47*cos(a),1.16,.41*sin(a)),.18,.18,.18,i%2==1 and red or "ffc96c",8)
    end
    star(0,.78,.586,.26,gold)
    local head=CF(0,2.13,0)*A(0,0,-.055)
    loft(head,{{-1,0,0,ink},{-.92,.64,.6,ink},{-.86,.87,.7,brass},{-.77,1.05,.78,gold},{-.71,1.08,.8,"763547"},{-.54,1.16,.87,"c7354d"},{-.12,1.21,.93,"ee4355"},{.35,1.14,.86,"ff6759"},{.66,.94,.74,"ff9070"},{.81,.61,.53,"ff6955"},{.89,0,0,red}},32)
    oval(CF(0,2.01,.57),1.06,.695,.42,ink,28)
    oval(CF(0,2.01,.61),1.03,.657,.42,"ffdb9a",28)
    for _,s in {-1,1} do
        local base=head*CF(s*.68,.55,0)*A(0,0,-s*.29)
        local ear=s<0 and 1.37 or .94
        loft(base,{{0,.24,.21,ink},{.2,.3,.25,brass},{.31,.33,.23,gold},{.43,.31,.22,teal},{ear-.18,.26,.18,light,s*.09},{ear,.15,.13,teal,s*.04},{ear+.08,0,0,ink}},16)
        oval(base*CF(0,ear*.61,.18),.16,ear*.32,.085,ink)
        for i=1,3 do oval(base*CF(0,.39+i*.127,.25),.11,.025,.02,gold,8) end
        oval(CF(1.14*s,2.1,0),.21,.43,.43,ink)
        oval(CF(1.24*s,2.1,.04),.2,.365,.36,gold)
        tube({{.47*s,.99,0,.2},{.81*s,.87,0,.16},{.94*s,.65,.08,.14},{1.0*s,.5,.18,.14}},ink)
        for j=1,3 do oval(CF((.68+.086*j)*s,.98-j*.107,.045*j),.18,.094,.18,j==2 and brass or gold,8) end
        oval(CF(1.01*s,.42,.2),.255,.27,.25,teal)
        oval(CF(.46*s,.215,.19),.38,.22,.46,ink)
        oval(CF(.46*s,.29,.26),.37,.195,.44,red)
        oval(CF(.74*s,1.82,.91),.14,.07,.045,"f47a6a")
    end
    eye(-.466,2.1,.98,.277,"1abdbf")
    oval(CF(.456,2.095,.99),.33,.33,.11,brass,20)
    oval(CF(.456,2.095,1.035),.292,.292,.11,ink,20)
    for i=0,11 do
        local a=i*pi/6
        oval(CF(.456+.233*cos(a),2.095+.233*sin(a),1.116),.023,.023,.024,gold,6)
    end
    tube({{.34,2.17,1.15,.032},{.456,2.095,1.16,.03},{.56,2.27,1.15,.025}},light)
    oval(CF(.456,2.095,1.17),.05,.05,.04,red)
    tube({{-.26,1.86,1.021,.02},{-.19,1.78,1.025,.028},{-.1,1.77,1.03,.032},{0,1.84,1.04,.026},{.1,1.77,1.03,.032},{.19,1.78,1.025,.028},{.26,1.86,1.021,.02}},ink)
    oval(CF(0,1.89,1.04),.084,.055,.05,red)
    for i=1,6 do oval(head*CF(-.35+i*.104,.672,.72),.022,.052,.025,gold,6) end
end