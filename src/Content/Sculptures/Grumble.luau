local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local purple,blue,rose,cream,ink="542f99","7f6eef","ff6b8c","fff0bf","291637"
    surface(68,23,function(a,t)
        local b=(t-.5)*pi
        local tuft=sin(a*17+t*11)
        local r=cos(b)^.61*(1.18-.39*t+.05*tuft)
        return V(cos(a)*r,1.35+sin(b)*1.21+.068*tuft,sin(a)*r*.85),t<.22 and purple or t<.46 and blue or t<.79 and "bd72ef" or rose
    end)
    for _,s in {-1,1} do
        tube({{.58*s,2.14,0,.26},{.86*s,2.34,0,.224,cream},{1.05*s,2.63,-.12,.17},{1.06*s,2.82,-.21,.134,cream},{.9*s,3.012,-.24,.004}},rose,12)
        oval(CF(.57*s,.192,.19),.39,.21,.44,ink)
        oval(CF(1.02*s,.86,.03)*A(0,0,s*.28),.251,.614,.32,purple)
        for j=0,8 do
            local a=j*.34
            tube({{s*cos(a)*.87,1.32,sin(a)*.71,.16},{s*cos(a)*1.04,1.08,sin(a)*.88,.18},{s*cos(a)*1.08,.72+.115*sin(j*11),sin(a)*.96,.002,purple}},blue)
        end
        oval(CF(.35*s,1.76,.686),.36,.42,.21,"ffc252",16)
        oval(CF(.26*s,1.73,.859),.137,.191,.08,ink)
        oval(CF(.26*s-.05,1.79,.93),.034,.044,.026,cream,8)
        oval(CF(.425*s,2.03,.86)*A(0,0,s*.21),.489,.158,.15,ink)
        for k=1,5 do oval(CF(s*(.1+.148*k),2.11+k*.025,.81)*A(0,0,-s*.59),.096,.152,.1,ink,8) end
    end
    tube({{-.26,1.32,.865,.028},{0,1.416,.9,.03},{.26,1.32,.865,.027}},ink)
    tube({{.153,1.36,.89,.075},{.16,1.205,.922,.005}},cream)
end