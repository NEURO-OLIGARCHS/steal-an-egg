local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Neon Circuit storm fox. Midnight coat, circuit stripes and a lightning tail.
    local navy,deep,cyan,volt,white,rose,ink="25307a","161c4a","3df6ff","ffe24a","effcff","ff5fd1","0d0f26"
    loft(CF(),{{0,0,0,deep},{.07,.56,.5,deep},{.38,.72,.64,navy},{.8,.6,.54,navy},{1.1,.42,.38,navy},{1.24,0,0,navy}},26)
    oval(CF(0,.62,.42),.38,.46,.26,"3a4aa8")
    oval(CF(0,1.76,.04),.76,.64,.62,navy,28)
    tube({{0,1.62,.4,.34,navy},{0,1.54,.78,.2,white},{0,1.52,.98,.06,white}},navy,16)
    oval(CF(0,1.56,1.0),.08,.06,.06,ink)
    for _,s in {-1,1} do
        tube({{s*.42,2.12,-.02,.3,navy},{s*.62,2.62,-.06,.2,deep},{s*.74,3.02,-.1,.004,cyan}},navy,12)
        tube({{s*.44,2.2,.08,.15},{s*.62,2.62,.04,.1},{s*.72,2.9,0,.004}},cyan,8)
        eye(s*.31,1.86,.6,.2,volt)
        star(s*.58,1.46,.6,.09,volt)
        tube({{s*.36,1.18,.46,.025},{s*.5,.9,.52,.022},{s*.4,.62,.6,.02}},cyan)
        oval(CF(s*.3,.12,.5),.2,.13,.27,deep)
        oval(CF(s*.3,.08,.64),.12,.06,.1,cyan,8)
        oval(CF(s*.5,.34,.14),.26,.3,.32,navy)
    end
    tube({{0,.3,-.52,.2,navy},{.78,.62,-.78,.3,cyan},{.5,1.1,-.86,.27,navy},{1.12,1.58,-.84,.25,volt},{.84,2.06,-.78,.19,navy},{1.32,2.62,-.7,.004,cyan}},navy,14)
    star(0,2.18,.56,.11,volt)
end
