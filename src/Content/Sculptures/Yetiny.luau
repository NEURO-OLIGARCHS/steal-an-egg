local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Frostpine Hollow yeti cub. Shaggy coat, blue face and glacier horns.
    local fur,shade,face,ice,glow,cream,ink="f2f7ff","bcc9f4","8fb6ff","a9f2ff","4fe0ff","fff6e2","1d2048"
    surface(68,23,function(a,t)
        local b=(t-.5)*pi
        local tuft=sin(a*17+t*12)
        local r=cos(b)^.6*(1.2-.34*t+.055*tuft)
        return V(cos(a)*r,1.36+sin(b)*1.26+.06*tuft,sin(a)*r*.88),t<.24 and shade or fur
    end)
    oval(CF(0,1.62,.74),.58,.48,.26,face,22)
    oval(CF(0,1.38,.9),.3,.2,.12,"a9c8ff",14)
    oval(CF(0,1.48,1.0),.09,.065,.05,ink)
    tube({{-.22,1.3,.96,.03},{0,1.22,1.0,.035},{.22,1.3,.96,.03}},ink)
    for _,s in {-1,1} do
        eye(s*.24,1.72,.93,.165,glow)
        tube({{s*.06,1.26,.99,.035,cream},{s*.08,1.15,1.0,.004}},cream)
        oval(CF(s*.5,1.48,.86),.11,.055,.04,"ff9fc6")
        tube({{s*.5,2.36,.02,.18,ice},{s*.78,2.62,-.04,.14,ice},{s*.92,2.96,-.12,.08,glow},{s*.86,3.2,-.18,.004,cream}},ice,12)
        oval(CF(s*1.12,1.06,.16)*A(0,0,s*.25),.34,.62,.38,fur,20)
        oval(CF(s*1.22,.6,.34),.2,.16,.18,face,12)
        oval(CF(s*.48,.14,.32),.32,.16,.4,face,16)
        for k=-1,1 do oval(CF(s*.48+k*.15,.12,.7),.07,.06,.06,cream,8) end
    end
    for k=0,4 do
        local a=(k-2)*.42
        tube({{sin(a)*.84,2.0,-.42,.1,ice},{sin(a)*1.02,2.32,-.64,.004,glow}},ice,8)
    end
end
