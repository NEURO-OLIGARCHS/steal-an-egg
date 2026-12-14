local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Marble Sanctum lion cub. Veined marble coat, sunburst mane and a gold halo.
    local marble,vein,gold,deep,cream,sky,rose,ink="f7f4ef","c9c2db","ffc93c","f0a01d","fff7e2","45c8ff","ff8fae","2a1d3c"
    loft(CF(),{{0,0,0,vein},{.07,.6,.54,marble},{.4,.78,.7,marble},{.82,.68,.62,marble},{1.12,.46,.44,marble},{1.28,0,0,marble}},26)
    for k=0,11 do
        local a=k*pi/6
        oval(CF(cos(a)*.86,1.8+sin(a)*.8,-.12),.34,.34,.3,k%2==0 and gold or deep,14)
    end
    oval(CF(0,1.8,.1),.74,.68,.66,marble,28)
    oval(CF(0,1.58,.62),.36,.25,.24,cream,20)
    oval(CF(0,1.7,.85),.12,.08,.06,rose)
    tube({{-.12,1.48,.82,.022},{0,1.44,.85,.026},{.12,1.48,.82,.022}},ink)
    tube({{-.3,1.0,.66,.02},{-.12,.8,.7,.018},{.06,.55,.68,.015}},vein)
    tube({{.5,.5,.5,.018},{.62,.78,.4,.016},{.56,1.0,.3,.012}},vein)
    for _,s in {-1,1} do
        eye(s*.29,1.9,.7,.205,sky)
        oval(CF(s*.56,1.6,.62),.12,.06,.04,rose)
        oval(CF(s*.5,2.38,.02),.2,.2,.14,marble,14)
        oval(CF(s*.5,2.38,.1),.11,.11,.08,gold,10)
        oval(CF(s*.32,.12,.52),.22,.14,.28,cream)
        oval(CF(s*.54,.36,.14),.28,.32,.34,marble)
    end
    tube({{0,.28,-.55,.11},{.5,.3,-.98,.09},{.86,.62,-1.1,.07},{.98,.98,-1.0,.06}},marble,10)
    oval(CF(.98,1.1,-.98),.18,.22,.18,gold,12)
    surface(44,8,function(a,t)
        return V((.56+.03*cos(t*2*pi))*cos(a),2.78+.03*sin(t*2*pi),(.48+.03*cos(t*2*pi))*sin(a)),gold
    end)
    star(0,2.2,.7,.12,gold)
end
