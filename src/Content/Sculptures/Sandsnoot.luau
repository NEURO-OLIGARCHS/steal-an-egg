local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Sunbaked Savanna fennec kit. Oversized ears, bead collar, curled brush tail.
    local sand,tan,cream,rose,teal,gold,ink="f5b65c","d9822f","fff1cf","ff9e8a","22d2c1","ffd043","3a1f1c"
    loft(CF(),{{0,0,0,tan},{.07,.58,.52,tan},{.36,.76,.68,sand},{.78,.66,.6,sand},{1.08,.46,.42,sand},{1.24,0,0,sand}},26)
    oval(CF(0,.62,.42),.44,.5,.3,cream)
    oval(CF(0,1.78,.06),.84,.7,.7,sand,28)
    oval(CF(0,1.58,.62),.38,.27,.26,cream,20)
    oval(CF(0,1.66,.88),.11,.075,.07,ink)
    tube({{-.12,1.47,.85,.022},{0,1.42,.88,.026},{.12,1.47,.85,.022}},ink)
    for _,s in {-1,1} do
        tube({{s*.42,2.16,-.02,.36,sand},{s*.74,2.6,-.08,.3,sand},{s*1.02,3.02,-.14,.17,tan},{s*1.16,3.3,-.18,.004,tan}},sand,14)
        tube({{s*.45,2.24,.1,.2},{s*.73,2.62,.06,.16},{s*.98,2.98,0,.004}},rose,10)
        eye(s*.33,1.86,.66,.205,teal)
        oval(CF(s*.6,1.6,.58),.13,.07,.05,rose)
        oval(CF(s*.32,.12,.5),.2,.13,.27,cream)
        oval(CF(s*.5,.34,.16),.26,.3,.32,sand)
        for k=0,4 do
            local a=s*(.18+k*.26)
            oval(CF(sin(a)*.52,1.19-.04*k,cos(a)*.46),.075,.075,.07,k%2==0 and teal or gold,8)
        end
    end
    tube({{0,.3,-.52,.2},{.55,.42,-.95,.28},{.88,.9,-1.02,.3},{.86,1.34,-.82,.2,cream},{.7,1.5,-.66,.004,cream}},sand,14)
    star(0,2.18,.66,.1,gold)
end
