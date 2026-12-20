-- Non-interactive plaza sparring. A common clock keeps the routine in phase between viewers.
local R=game:GetService("ReplicatedStorage")
local Rig=require(R.Content.Rig)
local V,CF=Vector3.new,CFrame.new
local origin=V(23.5,0,16.5)
local height=11.425
local routine={{"Idle",3.2},{"Walk",3.2},{"Attack",2.7},{"Retreat",3.2}}
local length=0
for _,beat in routine do length+=beat[2] end

-- Each lead foot travels a half step at the ends. The central steps have constant speed.
local function path(f)
    if f<1 then return 1.075*f*f end
    if f>5 then return 10.75-1.075*(6-f)^2 end
    return (f-.5)*2.15
end

local function sample(clock)
    local t=clock%length
    for _,beat in routine do
        if t<beat[2] then
            local clip=beat[1]
            local z=0
            if clip=="Attack" then z=10.75
            elseif clip=="Walk" then z=path(6*t/beat[2])
            elseif clip=="Retreat" then z=10.75-path(6*t/beat[2]) end
            return clip,t,z
        end
        t-=beat[2]
    end
    return "Idle",0,0
end

local function build(world)
    local m=Instance.new("Model")
    m.Name="Sakura Oni"
    m:SetAttribute("Sculpture","SakuraOni")
    m:SetAttribute("Rigged",true)
    local bounds=Instance.new("Part")
    bounds.Name="Bounds"
    bounds.Anchored=true
    bounds.Transparency=1
    bounds.CanCollide=false
    bounds.CanTouch=false
    bounds.CanQuery=false
    bounds.Size=V(1,height,1)
    bounds.CFrame=CF(origin+V(0,height*.5,0))
    bounds.Parent=m
    m.PrimaryPart=bounds
    Rig.attach(m,false)
    local state=Rig.state(m)
    if not state or not world.Parent then m:Destroy() return end
    for _,p in state.pieces do p.CanQuery=false end
    local trail=Instance.new("Trail")
    trail.Name="PetalArc"
    trail.Attachment0=state.anchors.Tip
    trail.Attachment1=state.anchors.Root
    trail.Lifetime=.13
    trail.Enabled=false
    trail.FaceCamera=true
    trail.LightEmission=.53
    trail.Color=ColorSequence.new(Color3.fromHex("fff0cb"),Color3.fromHex("ff60b6"))
    trail.Transparency=NumberSequence.new(.38,1)
    trail.WidthScale=NumberSequence.new(1,0)
    trail.Parent=state.anchors.Tip.Parent
    state.fx.Impact.Acceleration=V(0,-29,0)
    state.fx.Impact.Speed=NumberRange.new(8,19)
    state.fx.Impact.SpreadAngle=Vector2.new(120,120)
    state.fx.Dust.Size=NumberSequence.new(.76,0)
    state.fx.DustR.Size=state.fx.Dust.Size
    m.Parent=world
    return m,trail,state
end

return function(world,sound,fx)
    local m,trail,state
    local loading=false
    local retry,elapsed=0,0
    local lastClip,lastTime
    return function(dt,camera,reduced,clock)
        if not camera then return end
        local range=(camera.CFrame.Position-origin).Magnitude
        if range>145 then
            if m then
                m:Destroy()
                m,trail,state,lastClip=nil,nil,nil,nil
            end
            return
        end
        if not m then
            if range>122 or loading or os.clock()<retry then return end
            loading=true
            task.spawn(function()
                m,trail,state=build(world)
                loading=false
                retry=os.clock()+8
            end)
            return
        end
        elapsed+=dt
        if range>78 and elapsed<1/24 then return end
        elapsed=0
        local clip,t,z=sample(clock or workspace:GetServerTimeNow())
        local prev=lastClip==clip and lastTime or t
        if lastClip~=clip then m:SetAttribute("Action",clip) end
        lastClip,lastTime=clip,t
        m.PrimaryPart.CFrame=CF(origin+V(0,height*.5,z))
        Rig.pose(m,clip,t)
        local light=reduced or range>78
        local volume=math.clamp(1-range/76,0,1)
        local strike=clip=="Attack"
        trail.Enabled=strike and t>=.85 and t<=1.05 and not light
        state.fx.Sakura.Enabled=not light
        state.light.Enabled=not light
        if clip=="Walk" or clip=="Retreat" then
            local step=math.floor(6*t/3.2+.05)
            if step>0 and step>math.floor(6*prev/3.2+.05) then
                if not light then
                    local dust=step%2==1 and state.fx.Dust or state.fx.DustR
                    dust:Emit(2)
                end
                if volume>0 then sound("breakRock",.045*volume,.76) end
            end
        elseif strike then
            if prev<.82 and t>=.82 and volume>0 then sound("whoosh",.21*volume,.72) end
            if prev<31/30 and t>=31/30 then
                if volume>0 then
                    sound("impact",.29*volume,.66)
                    sound("breakRock",.19*volume,.56)
                end
                -- Use the baked ground contact, independent of the Motor6D simulation step.
                if not light then
                    local hit=origin+V(-.698,0,10.75+14.943)
                    fx.land(hit,1.58)
                    fx.ring(hit+V(0,.14,0),4.6,Color3.fromHex("ff88c4"),.46)
                    state.fx.Impact:Emit(18)
                end
            end
        end
    end
end
