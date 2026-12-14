local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Sunbaked Savanna sun scarab. Gilded wing cases with turquoise inlays.
    local gold,amber,indigo,violet,teal,cream,ink="ffc63c","e08a1e","3b2a6e","7444c4","24e2c8","fff2c6","1d1230"
    oval(CF(0,.5,-.05),1.02,.36,1.12,violet,24)
    surface(40,18,function(a,t)
        local b=t*pi*.5
        local r=cos(b)
        local seam=math.abs(cos(a))<.07
        return V(r*cos(a)*1.16,.62+sin(b)*.9,r*sin(a)*1.26-.1),seam and amber or t>.82 and cream or gold
    end)
    oval(CF(0,.84,.98),.62,.5,.44,indigo,24)
    oval(CF(0,.7,1.3),.32,.2,.16,violet)
    for _,s in {-1,1} do
        eye(s*.27,.96,1.3,.185,gold)
        oval(CF(s*.48,.74,1.3),.09,.05,.03,"ff8fb0")
        oval(CF(s*.48,1.3,-.25),.22,.08,.27,teal,14)
        oval(CF(s*.66,1.05,.4),.12,.05,.13,teal,10)
        oval(CF(s*.34,1.42,.38),.09,.04,.1,cream,10)
        tube({{s*.18,1.18,1.16,.04},{s*.38,1.5,1.32,.035},{s*.5,1.72,1.4,.03}},indigo)
        oval(CF(s*.5,1.74,1.4),.07,.07,.07,teal,8)
        for k=-1,1 do
            local z=.15+k*.55
            tube({{s*.78,.52,z,.11},{s*1.2,.42,z+.08,.1},{s*1.34,.12,z+.18,.08},{s*1.38,.02,z+.24,.002,gold}},indigo,10)
        end
    end
    tube({{0,1.08,1.1,.15},{0,1.42,1.32,.12},{0,1.78,1.44,.07},{0,1.98,1.4,.003}},gold,12)
    star(0,2.0,1.42,.14,cream)
    star(0,1.55,-.52,.2,teal)
end
