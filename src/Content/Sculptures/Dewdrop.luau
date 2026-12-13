local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local sky,teal,cream,gold,ink="48e7cb","1087a0","fff0ac","ffab4a","163256"
    local coil={}
    for i=0,30 do
        local a=i*.243
        local r=1-.028*i
        coil[i+1]={1.31-r*cos(a),1.04-r*sin(a),-.63+.012*i,.04+.228*r,i%5==1 and gold or sky}
    end
    tube(coil,sky,12)
    loft(CF(),{{.1,0,0,teal},{.18,.69,.65,teal},{.48,.88,.86,sky},{1,.74,.72,sky},{1.31,0,0,teal}})
    oval(CF(0,.64,.59),.59,.55,.3,cream)
    loft(CF(),{{.87,0,0,cream},{.98,.86,.69,cream},{1.27,1.19,.99,cream},{1.33,1.26,1.04,ink},{1.39,1.29,1.06,sky},{1.9,1.12,.91,sky},{2.25,.78,.62,teal},{2.45,.0,0,teal}},28)
    for k=0,3 do
        oval(CF(0,2.38-.12*k,.03-k*.21)*A(.5,0,0),.13,.27,.15,k%2==0 and gold or cream)
    end
    for _,s in {-1,1} do
        oval(CF(s*.78,2.03,.22),.71,.76,.638,sky,20)
        oval(CF(s*.78,2.05,.42),.654,.668,.522,cream,20)
        eye(s*.76,2.076,.78,.478,"1699bd")
        oval(CF(s*.92,1.55,.724),.158,.06,.04,"ff8774")
        oval(CF(s*.19,1.626,.997),.036,.051,.035,ink,8)
        tube({{s*.57,.76,.3,.2},{s*.84,.44,.53,.17},{s*.79,.19,.82,.141}},teal)
        for k=-1,1 do
            local x=s*(.79+.18*k)
            tube({{s*.79,.19,.8,.087},{x,.12,1-.041*k,.078}},sky)
            oval(CF(x,.12,1-.041*k),.086,.081,.099,cream,8)
        end
        for k=0,3 do oval(CF(s*(.29+k*.095),1.465+.055*(k%2),1.035-k*.037),.049,.05,.024,cream,8) end
    end
end