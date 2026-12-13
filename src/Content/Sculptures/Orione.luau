local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local gold,cream,indigo,jade,blue,rose="ffc34c","fff4d2","38206d","57fde3","1a80cd","ff99bc"
    -- A flying moon calf. The depth of each section tapers into the tail.
    loft(CF()*A(-pi/2,0,0),{{-1.11,0,0,cream},{-1.06,.54,.42,cream,0,-.08},{-.85,.94,.79,jade},{-.54,1.14,.99,blue},{-.18,1.21,1.05,indigo},{.21,1.16,1.02,indigo},{.68,.93,.84,blue},{1.13,.63,.54,jade,0,-.06},{1.58,.35,.32,blue,0,.03},{1.98,.2,.2,indigo,0,.3},{2.24,.155,.13,gold,0,.66},{2.39,0,0,cream,0,.91}},32)
    oval(CF(0,-.26,.66),1.01,.664,.536,cream,28)
    for _,s in {-1,1} do
        eye(s*.51,.014,1.025,.252,"8e6ffc")
        oval(CF(s*.648,-.246,1.068),.14,.065,.028,rose)
        tube({{s*.26,.724,0,.22,blue},{s*.44,1,.04,.16,gold},{s*.63,1.24,.02,.114,cream},{s*.67,1.55,-.06,.07,gold},{s*.62,1.76,-.18,.002,cream}},gold,12)
        tube({{s*.53,1.1,.02,.11},{s*.88,1.25,0,.07},{s*.99,1.45,-.04,.002,cream}},gold)
        for k=0,3 do
            local x=2.57-k*.275
            local y=.88-k*.44
            tube({{s*.86,.12-k*.13,0,.13,indigo},{s*1.29,.21-k*.16,-.02-k*.14,.31,blue},{s*(x-.54),y-.41,-.22-k*.265,.267,jade},{s*(x-.2),y-.2,-.44-k*.3,.13,cream},{s*x,y,-.55-k*.33,.001,gold}},blue,12)
        end
        tube({{0,.73,-2.23,.14},{s*.38,.93,-2.36,.33,jade},{s*.71,1.2,-2.42,.19,blue},{s*.92,1.53,-2.47,.001,indigo}},gold,12)
        tube({{s*.28,-.38,1.16,.024},{s*.61,-.58,1.22,.029},{s*1.08,-.64,1,.025},{s*1.33,-.46,.86,.021},{s*1.34,-.32,.82,.014}},gold)
        star(s*1.34,-.32,.82,.103,gold)
        for k=1,5 do
            local a=k*.24
            oval(CF(s*(.29+.59*sin(a)),.52+.174*cos(a),.84-.38*sin(a)^2),.047,.048,.045,cream,6)
        end
    end
    star(0,.64,.856,.21,gold)
    tube({{-.2,-.26,1.2,.018},{-.12,-.33,1.21,.026},{0,-.35,1.21,.025},{.12,-.33,1.21,.026},{.2,-.26,1.2,.018}},indigo)
    for i=0,5 do
        local a=i*pi/3
        star(.69*cos(a),1.89+.12*sin(a),.56*sin(a),.078,cream)
    end
    surface(44,8,function(a,t)
        return V((.69+.028*cos(t*2*pi))*cos(a),1.89+.12*sin(a)+.028*sin(t*2*pi),(.56+.028*cos(t*2*pi))*sin(a)),gold
    end)
end