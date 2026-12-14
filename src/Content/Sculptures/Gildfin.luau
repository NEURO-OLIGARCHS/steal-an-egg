local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Marble Sanctum fountain koi. Pearl body, gilded patches and veil fins.
    local pearl,blush,gold,amber,sky,ink="fff9f1","ffd9c7","ffcf47","ff9638","56c8ff","24204a"
    loft(CF()*A(-pi/2,0,0),{{-1.05,0,0,pearl},{-1.0,.42,.36,pearl},{-.78,.74,.66,pearl},{-.42,.9,.82,amber},{-.05,.94,.86,pearl},{.36,.86,.78,gold},{.76,.64,.58,pearl},{1.1,.4,.36,amber},{1.38,.24,.22,pearl},{1.56,0,0,gold}},30)
    oval(CF(0,-.32,.42),.66,.4,.7,blush,22)
    for _,s in {-1,1} do
        eye(s*.44,.2,.78,.21,sky)
        oval(CF(s*.6,-.08,.78),.12,.06,.04,"ff8fb0")
        tube({{s*.18,-.2,1.02,.03},{s*.42,-.34,1.24,.028},{s*.62,-.24,1.36,.02},{s*.72,-.08,1.34,.004}},gold)
        tube({{s*.74,-.3,.24,.14,gold},{s*1.22,-.52,.0,.26,"fff1c4",.05},{s*1.42,-.62,-.24,.004,pearl}},gold,12)
        for k=0,2 do
            tube({{0,.08,-1.5,.12,gold},{s*(.36+k*.18),.32-k*.36,-1.98,.3,"ffe9a8",.05},{s*(.62+k*.28),.52-k*.62,-2.5,.004,pearl}},gold,12)
        end
    end
    tube({{0,.9,.3,.06,gold},{0,1.24,-.1,.28,"fff1c4",.045},{0,1.12,-.62,.2,gold,.04},{0,.72,-1.0,.004,pearl}},gold,12)
    tube({{-.16,-.18,1.03,.02},{0,-.24,1.06,.03},{.16,-.18,1.03,.02}},ink)
    surface(40,8,function(a,t)
        return V((.52+.03*cos(t*2*pi))*cos(a),1.56+.04*sin(a*3)+.03*sin(t*2*pi),(.44+.03*cos(t*2*pi))*sin(a)+.2),gold
    end)
    star(0,1.56,.66,.11,gold)
end
