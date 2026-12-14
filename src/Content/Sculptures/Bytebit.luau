local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    -- Neon Circuit robot pup. Screen face, coil tail and glowing pads.
    local shell,dark,screen,cyan,magenta,violet,white="3c4370","232845","0b1430","38f4ff","ff3fd6","7a62ff","eafcff"
    surface(40,16,function(a,t)
        local b=(t-.5)*pi
        local ca,sa,cb=cos(a),sin(a),cos(b)
        local x=math.sign(ca)*math.abs(ca)^.55*math.abs(cb)^.55
        local z=math.sign(sa)*math.abs(sa)^.55*math.abs(cb)^.55
        local y=math.sign(sin(b))*math.abs(sin(b))^.55
        return V(x*.98,1.58+y*.74,z*.74),t>.86 and violet or shell
    end)
    oval(CF(0,1.56,.56),.74,.52,.22,screen,24)
    for _,s in {-1,1} do
        oval(CF(s*.27,1.64,.76),.13,.19,.05,cyan,12)
        oval(CF(s*.24,1.72,.79),.04,.05,.02,white,8)
        oval(CF(s*.5,1.38,.74),.09,.05,.03,magenta)
        tube({{s*.62,2.12,0,.22,violet},{s*.78,2.44,-.04,.14,shell},{s*.86,2.66,-.06,.004,cyan}},violet,10)
        oval(CF(s*1.0,1.6,0),.1,.26,.26,cyan,12)
        for k=-1,1,2 do
            tube({{s*.36,.5,k*.32,.15,dark},{s*.4,.16,k*.36,.13,dark}},dark,10)
            oval(CF(s*.4,.08,k*.36+.04),.17,.09,.2,magenta,10)
        end
    end
    tube({{-.14,1.44,.77,.025},{0,1.38,.79,.03},{.14,1.44,.77,.025}},cyan)
    oval(CF(0,.66,0),.62,.44,.6,shell,22)
    star(0,.68,.6,.16,cyan)
    tube({{0,2.3,0,.05,shell},{0,2.62,0,.03,shell}},shell)
    oval(CF(0,2.7,0),.11,.11,.11,magenta,10)
    local coil={}
    for i=0,24 do
        local a=i*.42
        coil[i+1]={sin(a)*.18,.66+i*.034,-.62-i*.016-cos(a)*.18,.07,i%4<2 and magenta or cyan}
    end
    tube(coil,cyan,8)
end
