local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local ice,rose,black,blue="edffff","ffacc7","251939","737cdd"
    surface(72,20,function(a,t)
        local b=(t-.5)*pi
        local r=cos(b)^.7*(1+.08*cos(18*a+4*t))
        return V(r*cos(a),1.287+sin(b)*1.12+.053*sin(a*18),r*.8*sin(a)),t<.22 and blue or t<.51 and "beb8ff" or ice
    end)
    for _,s in {-1,1} do
        tube({{.42*s,1.98,0,.37,blue},{.635*s,2.38,0,.346,black},{.944*s,2.87,-.04,.234,black},{1.09*s,3.237,-.13,.14,blue},{1.03*s,3.646,-.25,.001,ice}},black,16)
        for k=1,3 do
            local t=k*.143
            oval(CF(s*(.638+t*.73),2.37+t,-.04)*A(0,0,-s*.55),.352-k*.034,.028,.362-k*.034,k==2 and rose or blue)
        end
        oval(CF(.426*s,.25,0),.316,.234,.361,blue)
        for i=0,5 do
            local y=.7+i*.23
            tube({{s*.575,y,0,.27},{s*.96,y+.079,.034,.225},{s*(1.231+.095*sin(i*7)),y+.291,.23,.002,rose}},ice)
        end
        oval(CF(s*.427,1.532,.662),.352,.378,.155,black,18)
        oval(CF(s*.427,1.532,.712),.29,.31,.152,rose,16)
        star(s*.427,1.532,.876,.20,black)
        oval(CF(s*.427-.126,1.674,.877),.064,.063,.029,ice)
        oval(CF(s*.572,1.104,.702),.136,.069,.056,rose)
        tube({{0,1.123,.832,.018},{s*.09,1.019,.865,.022},{s*.16,1.09,.859,.009}},black)
    end
    star(0,2.06,.655,.14,blue)
end