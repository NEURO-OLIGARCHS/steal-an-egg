-- Shared face, enamel, foliage and plumage details.
local ink,milk,gold="201932","fff6dd","ffbd36"
local sides={-1,1}
return function(k)
    local B,L,G,S,J=k.box,k.beam,k.gem,k.stud,k.joint
    function k.eye(x,y,z,r,iris,tilt,style)
        local s=math.sign(x)
        local h=style=="fierce" and .73 or 1.08
        B(ink,x,y,z,r*1.12,r*(h+.13),r*.27,r*.045)
        B(style=="fierce" and iris or "fffafa",x,y,z+r*.135,r,r*h,r*.088)
        if style=="star" then
            B(iris,x,y,z+r*.195,r*.89,r*.98,r*.05)
            G(ink,x,y,z+r*.24,r*.27,r,r*.15)
            G(ink,x,y,z+r*.24,r*.85,r*.27,r*.15)
        else
            local dx=x-s*r*.073
            B(ink,dx,y-r*.02,z+r*.2,r*(style=="fierce" and .37 or .69),r*h*.88,r*.09)
            B(iris,dx,y-r*h*.343,z+r*.25,r*(style=="fierce" and .26 or .58),r*h*.18,r*.036)
        end
        B("ffffff",x-r*.19,y+r*h*.21,z+r*.28,r*.226,r*.226,r*.045)
        if tilt then
            B(ink,x,y+r*(h*.5+.09),z+r*.2,r*1.36,r*.23,r*.22,.016,s*tilt)
        end
    end
    function k.pair(x,y,z,r,iris,tilt,style)
        for _,s in sides do k.eye(x*s,y,z,r,iris,tilt,style) end
    end
    function k.smile(y,z,w,fang)
        B(ink,0,y,z,w,.051,.056)
        for _,s in sides do
            B(ink,w*s*.48,y+.042,z,.058,.116,.058)
            if fang then L(milk,s*w*.33,y+.02,z+.032,s*w*.34,y-.16,z+.045,.106,.08,.08) end
        end
    end
    function k.badge(x,y,z,r,metal,jewel)
        B(ink,x,y,z,r*1.09,r*1.09,r*.36,.025,.785)
        B(metal,x,y,z+r*.14,r,r,r*.35,.035,.785)
        B(ink,x,y,z+r*.3,r*.68,r*.68,r*.12,0,.785)
        G(jewel,x,y,z+r*.41,r*.81,r*.88,r*.48)
    end
    function k.flower(x,y,z,r,c)
        for i=1,5 do
            local a=i*math.pi*.4
            local u,v=math.sin(a)*r,math.cos(a)*r
            B(c,x+u*.58,y+v*.58,z,r*.72,r*.91,r*.37,r*.11,-a)
            L("ff427e",x,y,z+r*.2,x+u*.73,y+v*.73,z+r*.2,r*.46,r*.13,.12)
        end
        G("!ffcf3d",x,y,z+r*.3,r*.64,r*.8,r*.52)
    end
    function k.crown(y,z,w,metal,c)
        B("784128",0,y-.06,z,w,.19,w*.76,.04)
        B(metal,0,y+.022,z,w+.055,.16,w*.8,.04)
        for i=-2,2 do
            local x=i*w*.204
            local h=i%2==0 and .36 or .21
            L(metal,x,y+.05,z+w*.31,x*1.18,y+h,z+w*.33,w*.21,.13,.08)
            if i%2==0 then G(c,x*1.18,y+h,z+w*.33,.11,.14,.12) end
        end
        k.badge(0,y+.128,z+w*.416,.222,metal,c)
    end
    function k.halo(y,z,r,metal,c)
        for i=1,16 do
            local a=i*math.pi/8
            B(i%4==0 and c or metal,r*math.sin(a),y,z+r*math.cos(a),r*.42,.067,.088,.012,0,0,a)
        end
    end
    function k.feathers(s,x,y,z,w,base,inner,rim,tip,moving)
        if moving then J("Wing",s,x*s,y,z) end
        for i=0,5 do
            local a=i*.225-.35
            local u,v=math.cos(a),math.sin(a)
            local length=w*(.65+i*.07)
            local X,Y,Z=x+length*u,y+length*v,z-.09*i
            local function segment(c,t1,t2,width,scale,dz)
                L(c,(x+(X-x)*t1)*s,y+(Y-y)*t1,z+(Z-z)*t1+dz,
                    (x+(X-x)*t2)*s,y+(Y-y)*t2,z+(Z-z)*t2+dz,width,.121,scale)
            end
            segment(base,0,.91,.24,.89,0)
            segment(tip,.9,1.05,.21,.03,0)
            segment(inner,0,.68,.26,.7,.07)
            segment(rim,.67,.82,.18,.03,.072)
            if i%2==0 then S(inner,(x+(X-x)*.52)*s,y+(Y-y)*.52,z+(Z-z)*.52+.135,.074) end
        end
        L(rim,x*s,y,z+.145,(x+w*.49)*s,y+w*.42,z-.044,.156,.15,.65)
        G(tip,(x+w*.47)*s,y+w*.42,z+.005,.192,.242,.19)
        if moving then J() end
    end
    function k.horns(s,x,y,z,w,base,tip)
        L(base,x*s,y,z,(x+w*.48)*s,y+w*.31,z-.09,w*.36,w*.41,.75)
        L(base,(x+w*.43)*s,y+w*.22,z-.09,(x+w*.53)*s,y+w*.68,z-.2,w*.31,w*.31,.83)
        L(tip,(x+w*.52)*s,y+w*.62,z-.19,(x+w*.36)*s,y+w,z-.29,w*.26,w*.26,.04)
    end
    function k.paw(s,x,y,z,w,coat,sole,toe,trim)
        B(coat,x*s,y*.57,z,w*.91,y*.96,w*.91,.038)
        B(sole,x*s,.136,z+.05,w,.267,w*1.24,.043)
        if trim then B(trim,x*s,.281,z,w*1.02,.081,w*1.06,.02) end
        for i=-1,1 do
            B(toe,x*s+i*w*.286,.082,z+w*.62+.048,w*.235,.138,w*.25,.015)
        end
    end
end
