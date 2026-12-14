local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Gilded Vault treasure cat. A beckoning paw, an emerald gaze and a minted coin.
    local gold,bright,cream,ruby,emerald,rose,ink="ffc93a","ffe27e","fff3cc","e2334e","1fe67e","ff9cb2","3a230f"
    loft(CF(),{{0,0,0,"e9a925"},{.07,.62,.56,gold},{.4,.8,.72,gold},{.84,.7,.62,gold},{1.12,.48,.44,gold},{1.28,0,0,gold}},26)
    oval(CF(0,.66,.44),.46,.5,.3,cream)
    oval(CF(0,1.8,.06),.82,.7,.68,gold,28)
    oval(CF(0,1.6,.6),.38,.26,.26,cream,20)
    oval(CF(0,1.68,.86),.1,.07,.06,rose)
    tube({{-.14,1.5,.83,.022},{-.04,1.45,.86,.024}},ink)
    tube({{.14,1.5,.83,.022},{.04,1.45,.86,.024}},ink)
    for _,s in {-1,1} do
        tube({{s*.46,2.22,0,.3,gold},{s*.62,2.58,-.04,.18,gold},{s*.7,2.8,-.06,.004,bright}},gold,12)
        tube({{s*.48,2.28,.1,.15},{s*.62,2.58,.06,.08},{s*.66,2.72,.03,.004}},rose,8)
        eye(s*.31,1.88,.66,.2,emerald)
        for k=0,2 do tube({{s*.42,1.6-k*.06,.72,.012},{s*.86,1.66-k*.1,.7,.008}},cream) end
        oval(CF(s*.34,.12,.5),.22,.14,.28,cream)
    end
    surface(36,6,function(a,t)
        return V((.62+.05*cos(t*2*pi))*cos(a),1.16+.05*sin(t*2*pi),(.56+.05*cos(t*2*pi))*sin(a)),ruby
    end)
    oval(CF(0,1.02,.62),.14,.14,.14,bright,12)
    tube({{.56,1.14,.3,.17,gold},{.78,1.54,.42,.15,gold},{.78,1.9,.46,.13,gold}},gold,12)
    oval(CF(.78,2.02,.48),.2,.2,.18,cream,14)
    tube({{-.56,1.0,.34,.17},{-.62,.82,.66,.15}},gold,12)
    oval(CF(-.56,.84,.92)*A(.2,0,0),.44,.44,.07,bright,24)
    star(-.56,.86,.99,.2,"e8a020")
    tube({{0,.24,-.58,.15},{.46,.3,-.92,.13},{.7,.66,-.98,.11,bright},{.62,1.0,-.86,.004,cream}},gold,12)
end
