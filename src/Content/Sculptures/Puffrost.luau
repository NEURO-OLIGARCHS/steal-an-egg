local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Frostpine Hollow owlet. A fluffy snowball with an icy facial disc.
    local snow,frost,ice,deep,beak,ink="f5fbff","cfe8ff","8fdcff","4e7fd6","ffb347","1c2346"
    surface(64,22,function(a,t)
        local b=(t-.5)*pi
        local tuft=sin(a*15+t*9)
        local r=cos(b)^.58*(1.1-.08*t+.035*tuft)
        return V(cos(a)*r,1.12+sin(b)*1.08+.04*tuft,sin(a)*r*.92),t<.18 and frost or snow
    end)
    oval(CF(0,.86,.62),.62,.56,.32,"e6f5ff",20)
    for k=0,5 do
        local x=((k%3)-1)*.26
        oval(CF(x,.66+math.floor(k/3)*.26,.92),.07,.05,.03,ice,8)
    end
    for _,s in {-1,1} do
        oval(CF(s*.36,1.42,.7),.46,.48,.24,frost,20)
        eye(s*.36,1.44,.88,.27,ice)
        oval(CF(s*.66,1.16,.82),.12,.06,.04,"ff9fc0")
        tube({{s*.42,2.02,.12,.17,snow},{s*.62,2.34,.04,.11,frost},{s*.78,2.6,-.04,.004,ice}},snow,12)
        oval(CF(s*1.02,1.04,-.04)*A(0,0,s*.35),.24,.6,.5,frost,18)
        for k=0,2 do oval(CF(s*(1.08+k*.03),.62-k*.1,-.1+k*.16)*A(0,0,s*.4),.1,.16,.1,ice,8) end
        oval(CF(s*.3,.06,.46),.17,.07,.22,beak)
        for k=-1,1 do tube({{s*.3+k*.08,.06,.6,.04},{s*.3+k*.1,.03,.72,.002}},beak) end
    end
    tube({{0,1.24,.98,.12},{0,1.1,1.1,.07},{0,1.0,1.14,.002}},beak,10)
    star(0,1.86,.88,.13,ice)
    star(0,1.86,.89,.06,snow)
end
