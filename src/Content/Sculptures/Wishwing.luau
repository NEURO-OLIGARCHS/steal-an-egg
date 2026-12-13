local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local gold,blue,cream,ink="ffb530","7754cf","fff5bc","28194b"
    surface(50,22,function(a,t)
        local b=(t-.5)*pi
        local r=(1.03+.29*cos(5*a))*(cos(b)^.684)
        return V(r*sin(a),r*cos(a),.714*sin(b)),t<.42 and "f0882c" or t<.69 and gold or cream
    end)
    for _,s in {-1,1} do
        for i=0,2 do
            tube({{s*.715,.06-i*.159,-.074,.12,blue},{s*1.1,.12-i*.18,-.116,.201,"ff97ba"},{s*(1.528-i*.129),.339-i*.28,-.228,.153,cream},{s*(1.73-.089*i),.76-i*.29,-.39,.002,cream}},cream,12)
        end
        oval(CF(s*.341,-.974,.051),.215,.326,.219,blue)
        eye(s*.359,.1,.659,.199,blue)
        oval(CF(s*.517,-.129,.66),.119,.061,.041,"ff86a3")
    end
    oval(CF(0,-.139,.72),.102,.122,.041,ink)
    oval(CF(0,-.2,.755),.073,.051,.022,"ff657c")
    star(0,.638,.648,.148,"ff9580")
    for j=0,6 do
        local a=j*2*pi/7
        star(1.46*cos(a),1.29*sin(a),.096,.062+.06*(j%2),j%2==0 and cream or gold)
    end
end