local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
return function(loft,oval,tube,star,eye,surface)
    local jam,rose,honey,cream,ink="d8536e","ff9eaa","ffbf75","fff1d2","461c38"
    oval(CF(0,.66,0),.74,.72,.624,jam,20)
    oval(CF(0,.642,.45),.51,.49,.224,cream)
    for _,s in {-1,1} do
        oval(CF(s*.59,.31,.32),.359,.38,.38,honey)
        oval(CF(s*.59,.29,.595),.23,.216,.12,rose)
        oval(CF(s*.726,.78,.28)*A(0,0,s*.47),.256,.43,.273,honey)
        oval(CF(s*.788,2.25,0),.481,.488,.33,jam,18)
        oval(CF(s*.788,2.25,.126),.412,.41,.26,honey)
        oval(CF(s*.788,2.25,.253),.269,.268,.183,rose)
    end
    oval(CF(0,1.685,0),1.094,.927,.845,honey,30)
    for _,s in {-1,1} do
        eye(s*.503,1.734,.732,.161,ink)
        oval(CF(s*.677,1.51,.671),.125,.064,.03,rose)
        oval(CF(.158*s,1.493,.789),.255,.215,.149,cream)
        tube({{0,1.513,.92,.013},{s*.08,1.425,.941,.019},{s*.145,1.412,.941,.017},{s*.2,1.464,.944,.011}},ink)
    end
    oval(CF(0,1.571,.912),.118,.083,.061,ink)
    oval(CF(-.03,1.616,.969),.029,.016,.009,cream,8)
    for k=0,7 do
        local a=.43+k*.147
        oval(CF(0,1.685+.927*sin(a),.845*cos(a))*A(-a,0,0),.049,.016,.037,cream,8)
    end
    oval(CF(.56,2.44,.478),.236,.25,.238,jam)
    for k=0,4 do
        local a=k*pi*.4
        oval(CF(.56+.143*cos(a),2.654,.478+.113*sin(a)),.105,.106,.1,"6ec792",8)
        oval(CF(.56+.156*cos(a),2.429+.131*sin(a),.655),.02,.04,.031,cream,6)
    end
    star(0,.6,.698,.222,jam)
end