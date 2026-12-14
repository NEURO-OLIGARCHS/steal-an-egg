local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Gilded Vault jade elephant calf. Gold headdress, emerald crest and a curled trunk.
    local jade,light,dark,gold,emerald,cream,ruby,ink="44c88c","69e3a8","2a9466","ffc93c","17ff88","fff4d6","d6345a","15301f"
    oval(CF(0,1.06,-.32),1.04,.86,1.14,jade,28)
    oval(CF(0,.82,-.22),.9,.46,1.0,dark,20)
    oval(CF(0,1.66,-.5),.82,.14,.78,gold,20)
    oval(CF(0,1.7,-.5),.6,.12,.58,ruby,16)
    oval(CF(0,1.6,.56),.8,.74,.66,light,28)
    for _,s in {-1,1} do
        oval(CF(s*.86,1.66,.28)*A(0,s*.5,s*.2),.6,.66,.12,jade,22)
        oval(CF(s*.88,1.64,.34)*A(0,s*.5,s*.2),.44,.5,.08,"ff9fbc",18)
        eye(s*.33,1.76,1.06,.175,gold)
        oval(CF(s*.56,1.46,1.0),.11,.055,.04,"ff9fbc")
        tube({{s*.24,1.2,1.06,.09,cream},{s*.3,1.0,1.26,.07,cream},{s*.22,.94,1.42,.004,cream}},cream,10)
        for k=-1,1,2 do
            tube({{s*.56,.7,k*.5-.3,.3,jade},{s*.58,.16,k*.5-.28,.28,dark}},jade,14)
            for n=-1,1 do oval(CF(s*.58+n*.12,.08,k*.5-.02),.07,.06,.05,cream,8) end
        end
    end
    tube({{0,1.36,1.1,.24},{0,1.02,1.36,.2},{0,.72,1.48,.16},{0,.6,1.7,.12},{0,.74,1.86,.08}},light,14)
    for k=1,3 do
        local p=({{0,1.18,1.26},{0,.9,1.44},{0,.66,1.6}})[k]
        oval(CF(p[1],p[2],p[3]),.2-.03*k,.05,.2-.03*k,gold,12)
    end
    surface(40,8,function(a,t)
        return V((.62+.05*cos(t*2*pi))*cos(a),2.06+.04*sin(t*2*pi)+.08*cos(a*2),(.5+.05*cos(t*2*pi))*sin(a)+.46),gold
    end)
    tube({{0,2.06,.98,.06,gold},{0,2.42,.92,.2,gold},{0,2.66,.86,.004,gold}},gold,10)
    oval(CF(0,2.34,.98),.16,.2,.1,emerald,12)
    oval(CF(0,2.4,1.06),.06,.07,.03,cream,8)
    tube({{0,.92,-1.4,.07},{.2,.7,-1.6,.05},{.26,.5,-1.56,.004,dark}},jade,8)
end
