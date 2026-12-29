-- Local presentation only. The rig clock owns scheduling and every object belongs to a rig part.
local V,CF=Vector3.new,CFrame.new
local sin,cos,tau=math.sin,math.cos,math.pi*2
local color=Color3.fromHex
local N,C=NumberSequenceKeypoint.new,ColorSequenceKeypoint.new
local function ease(x)
    x=math.clamp(x,0,1)
    return x*x*(3-2*x)
end

-- Fixed azimuths. A travelling wave changes each knot's radius, width and tint.
-- The two contours share their endpoint tangents so there is no seam at zero.
local function current(part,s,count,layer)
    local nodes,arcs={},{}
    local step=tau/count
    local bend=4/3*math.tan(step/4)*1.54*s
    for i=1,count do
        local angle=step*i
        local a=Instance.new("Attachment")
        a.Name="Current"..layer
        a.CFrame=CFrame.Angles(0,0,angle+math.pi/2)
        a.Parent=part
        nodes[i]={anchor=a,angle=angle,axis=V(cos(angle),sin(angle),0)}
    end
    for i,node in nodes do
        local b=Instance.new("Beam")
        b.Name="Penumbra"
        b.Attachment0=node.anchor
        b.Attachment1=nodes[i%count+1].anchor
        b.CurveSize0=bend
        b.CurveSize1=bend
        b.Segments=3
        b.FaceCamera=true
        b.LightEmission=.44
        b.LightInfluence=0
        b.Transparency=NumberSequence.new(layer==1 and .18 or .34)
        b.Parent=part
        arcs[i]=b
    end
    local low,high=color("6d24c4"),color("cd79ff")
    local enabled=true
    return function(t,on)
        if enabled~=on then
            enabled=on
            for _,b in arcs do b.Enabled=on end
        end
        if not on then return end
        local u=t*tau/12
        for _,node in nodes do
            local x=node.angle
            local wave=sin(3*x-2*u+.48*sin(2*x+u)+layer*2.7)
            local swell=sin(2*x+u+layer+.41*sin(3*u))
            local ripple=sin(5*x-3*u+layer*.7)
            local r=1.49+.039*layer+.092*wave+.034*ripple+.018*sin(2*u)
            node.anchor.Position=node.axis*(s*r)+V(0,0,.077*s*layer)
            node.width=s*(.069+.029*swell+.024*wave+.011*ripple)
            node.tint=low:Lerp(high,.51+.26*swell+.21*wave)
        end
        for i,b in arcs do
            local a,c=nodes[i],nodes[i%count+1]
            b.Width0,b.Width1=a.width,c.width
            b.Color=ColorSequence.new(a.tint,c.tint)
        end
    end
end

-- Tapered tongues ride inside the particle plume. All control points are head-local.
local function tongue(anchor,s,index)
    local root=Instance.new("Attachment")
    local tip=Instance.new("Attachment")
    root.Name="FlameRoot"
    tip.Name="FlameTip"
    root.CFrame=anchor.CFrame*CFrame.Angles(0,math.pi/2,0)
    root.Parent=anchor.Parent
    tip.Parent=anchor.Parent
    local b=Instance.new("Beam")
    b.Name="FlameTongue"
    b.Attachment0=root
    b.Attachment1=tip
    b.FaceCamera=true
    b.LightInfluence=0
    b.LightEmission=.88
    b.Segments=10
    b.Width1=0
    b.Color=ColorSequence.new({C(0,color("fff4ff")),C(.25,color("e399ff")),C(.58,color("af3bff")),C(1,color("671aff"))})
    b.Transparency=NumberSequence.new({N(0,.29),N(.29,.048),N(.67,.26),N(1,1)})
    b.Enabled=false
    b.Parent=root
    return function(t,power)
        b.Enabled=power>0
        if not b.Enabled then return end
        local u=t*13+index*2.35
        local reach=(index==0 and 5.38 or 4.12)+.64*sin(u)
        local k=power*s
        local x=.42*sin(u)+index*.36
        local y=.6*cos(u)+.34*sin(u*.77)
        tip.CFrame=anchor.CFrame*CF(x*k,y*k,-reach*k)*CFrame.Angles(0,math.pi/2+.63*sin(u),.69*cos(u))
        b.Width0=(index==0 and .78 or .45)*k
        b.CurveSize0=reach*k*.46
        b.CurveSize1=reach*k*.51
    end
end

local function fire(anchor,s)
    local function plume(name,texture,life,size,angle,speed)
        local e=Instance.new("ParticleEmitter")
        e.Name=name
        e.Texture="rbxasset://textures/particles/"..texture..".dds"
        e.EmissionDirection=Enum.NormalId.Front
        e.LightEmission=.61
        e.LightInfluence=0
        e.Lifetime=NumberRange.new(life*.76,life)
        e.Speed=NumberRange.new(speed*.81*s,speed*s)
        e.Drag=.65
        e.Acceleration=V(0,7*s,0)
        e.SpreadAngle=Vector2.new(angle,angle)
        e.Rotation=NumberRange.new(-95,95)
        e.RotSpeed=NumberRange.new(-167,167)
        e.Size=NumberSequence.new({N(0,size*.23*s),N(.28,size*.65*s),N(.68,size*s),N(1,.14*s*size)})
        e.Transparency=NumberSequence.new({N(0,.18),N(.28,.11),N(.68,.42),N(1,1)})
        e.Color=ColorSequence.new({C(0,color("fff1ff")),C(.18,color("e69aff")),C(.48,color("a135ff")),C(1,color("4611af"))})
        e.Rate=0
        e.Parent=anchor
        return e
    end
    local flame=plume("RiftFlame","fire_main",.57,2.16,8,14.4)
    local core=plume("InnerFire","smoke_main",.345,1.12,5,12)
    local sparks=plume("Cinders","sparkles_main",.68,.37,16,15)
    local light=Instance.new("PointLight")
    light.Name="Throat"
    light.Color=color("bc5aff")
    light.Range=math.clamp(4.5*s,1,16)
    light.Shadows=false
    light.Brightness=0
    light.Parent=anchor
    local tongues={tongue(anchor,s,0),tongue(anchor,s,-1),tongue(anchor,s,1)}
    local active=false
    return function(t,calm)
        if not t then
            if active then
                flame.Rate,core.Rate,sparks.Rate,light.Brightness=0,0,0,0
                for _,step in tongues do step(0,0) end
                flame:Clear()
                core:Clear()
                sparks:Clear()
                active=false
            end
            return
        end
        active=true
        local power=ease((t-.495)/.135)*ease((1.493-t)/.289)
        local flow=power*(.92+.08*sin(t*24))
        for i,step in tongues do step(t,calm and i>1 and 0 or flow) end
        flame.Rate=flow*(calm and 19 or 52)
        core.Rate=calm and 0 or flow*18
        sparks.Rate=calm and 0 or power*11
        light.Brightness=calm and 0 or .86*ease((t-.12)/.37)*ease((1.57-t)/.37)+flow*.69
    end
end

return function(L,sample)
    local moon=L.motors.Moon
    local surface=require(script.Parent.RiftMoon).bind(moon.Part1)
    local s=L.s
    local first,second,breath,last
    local clip=L.clips.Breath
    local delay=Random.new():NextNumber(6,10)
    return function(t,idle,reduced)
        local cam=workspace.CurrentCamera
        if not cam then return end
        local frame=moon.Part0.CFrame
        local offset=V(0,s*(.92+.274*sin(t*tau/6-1.73)),0)
        local eye=frame:PointToObjectSpace(cam.CFrame.Position)-moon.C0.Position-offset
        local distance=eye.Magnitude
        -- Keep the outline readable in three-quarter views. No roll, orbit or spin.
        local view=distance>.01 and CFrame.lookAt(Vector3.zero,-eye) or CFrame.identity
        moon.Transform=CF(offset)*view
        local close=distance<100 and moon.Part1:IsDescendantOf(workspace)
        local calm=reduced or distance>56
        if close and surface then surface(os.clock(),calm) end
        if not last or math.abs(t-last)>=(calm and .082 or .041) then
            last=t
            if close and not first then first=current(moon.Part1,s,16,1) end
            if close and not calm and not second then second=current(moon.Part1,s,16,2) end
            if first then first(t,close) end
            if second then second(t,close and not calm) end
        end
        local age=(t-delay)%21
        if idle and age<clip.length then
            for bone in clip.tracks do
                L.motors[bone].Transform*=sample(L,clip,bone,age)
            end
            if close and not breath then breath=fire(L.anchors.Breath,s) end
            if breath then breath(close and age or nil,calm) end
        elseif breath then
            breath(nil)
        end
    end
end
