local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local ink,red,plum,gold="251636","eb3153","6145a2","ffd265"
    for _,s in {-1,1} do
        surface(36,12,function(a,t)
            local w=.52*sin(pi*t)^.48
            return V(s*(.52+1.6*t),.98+.97*t+sin(a)*w-.19*math.abs(sin(t*pi*3)),cos(a)*s*.085),sin(a)>.76 and ink or t<.5 and "982960" or red
        end)
        tube({{s*.53,1.22,0,.11},{s*1.27,1.96,0,.087},{s*1.6,2.07,0,.065},{s*2.15,1.98,0,.002}},ink)
        local f=CF(s*.56,1.89,0)*A(0,0,-s*.39)
        loft(f,{{0,.4,.31,ink},{.64,.34,.24,plum},{1.12,.0,.0,ink}},16)
        loft(f*CF(0,.01,.17),{{0,.23,.14,red},{.55,.22,.11,"ff81a0"},{.914,0,0,red}},14)
        oval(CF(s*.308,.23,0),.21,.29,.26,ink)
    end
    oval(CF(0,.689,0),.626,.59,.488,plum,20)
    oval(CF(0,1.609,0),1.021,.858,.777,ink,28)
    for _,s in {-1,1} do
        eye(s*.45,1.68,.632,.265,red)
        oval(CF(s*.5,2.044,.56)*A(0,0,.25*s),.223,.049,.07,plum)
        tube({{s*.158,1.305,.741,.073},{s*.12,1.131,.764,.0}},"ffffe6")
        oval(CF(s*.207,.728,.532)*A(0,0,s*.46),.26,.158,.071,red)
    end
    star(0,.722,.636,.137,gold)
    tube({{-.28,1.35,.732,.023},{0,1.278,.771,.033},{.28,1.35,.732,.023}},red)
    star(0,2.14,.65,.116,gold)
end