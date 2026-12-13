local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local blue,indigo,pink,yellow,cream="4670ce","392167","ee4684","ffb633","fff4bb"
    loft(CF(),{{.03,0,0,indigo},{.04,.63,.567,indigo},{.155,.73,.676,yellow},{.21,.69,.65,cream},{.29,.57,.53,blue},{.883,.65,.622,indigo},{.93,.71,.67,yellow},{1.025,.71,.68,cream},{1.07,0,0,pink}})
    local spring={}
    for i=0,70 do
        local a=i*pi/10
        spring[i+1]={.34*cos(a),1+i*.012,.34*sin(a),.072}
    end
    tube(spring,yellow,7)
    oval(CF(0,2.204,0),.979,.767,.824,"90eced",24)
    for _,s in {-1,1} do
        tube({{.74*s,2.56,0,.276,indigo},{1.02*s,2.826,.02,.22,blue},{1.279*s,2.887,.07,.17,pink},{1.406*s,2.718,.096,.017,yellow}},pink,16)
        oval(CF(1.411*s,2.657,.095),.154,.154,.154,yellow)
        tube({{.32*s,1.684,0,.113},{.72*s,1.481,0,.087},{1.05*s,1.596,.084,.085},{1.252*s,1.885,.12,.08}},indigo)
        oval(CF(1.282*s,1.982,.141),.178,.224,.182,pink)
        for k=-1,1 do oval(CF(s*(1.281+k*.113),2.166,.149)*A(0,0,-s*k*.36),.065,.164,.07,pink,8) end
        oval(CF(s*.568,2.089,.652),.139,.084,.061,pink)
        eye(s*.369,2.354,.72,.201,indigo)
    end
    oval(CF(0,2.087,.821),.417,.177,.09,indigo)
    for j=-2,2 do oval(CF(j*.125,2.138,.909),.06,.062,.025,cream,8) end
    oval(CF(0,2.216,.901),.142,.133,.127,pink)
    star(0,.576,.603,.292,yellow)
    star(0,2.698,.661,.167,yellow)
end