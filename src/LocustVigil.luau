-- Client-only plaza performance. No collision, hit detection or server state.
local R=game:GetService("ReplicatedStorage")
local Rig=require(R.Content.Rig)
local V,CF=Vector3.new,CFrame.new
local origin=V(-23.5,0,16.5)
local height=18
local step=3.35
local routine={{"Idle",4.8},{"Walk",3.6},{"Lunge",3},{"Retreat",4}}
local length=0
for _,beat in routine do length+=beat[2] end

-- Match the authored support feet. Four steps with a half stride at each end.
local function path(f)
    if f<1 then return step*.5*f*f end
    if f>3 then return step*(3-.5*(4-f)^2) end
    return step*(f-.5)
end

local function sample(clock)
    local t=clock%length
    for _,beat in routine do
        if t<beat[2] then
            local clip=beat[1]
            local z=0
            if clip=="Walk" then z=path(4*t/beat[2])
            elseif clip=="Lunge" then z=3*step
            elseif clip=="Retreat" then z=3*step-path(4*t/beat[2]) end
            return clip,t,z,beat[2]
        end
        t-=beat[2]
    end
    return "Idle",0,0,routine[1][2]
end

local function build(world)
    local m=Instance.new("Model")
    m.Name="Locust"
    m:SetAttribute("Sculpture","Locust")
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
    state.fx.Dust.Size=NumberSequence.new(.56,0)
    state.fx.DustR.Size=state.fx.Dust.Size
    m.Parent=world
    return m,state
end

return function(world,sound)
    local m,state,lastClip
    local prevTime,elapsed,retry=0,0,0
    local loading=false
    return function(dt,camera,reduced,clock)
        if not camera then return end
        local range=(camera.CFrame.Position-origin).Magnitude
        if range>145 then
            if m then
                m:Destroy()
                m,state,lastClip=nil,nil,nil
            end
            return
        end
        if not m then
            if range>122 or loading or os.clock()<retry then return end
            loading=true
            task.spawn(function()
                m,state=build(world)
                loading=false
                retry=os.clock()+8
            end)
            return
        end
        elapsed+=dt
        if range>78 and elapsed<1/24 then return end
        elapsed=0
        local clip,t,z,duration=sample(clock or workspace:GetServerTimeNow())
        local prev=lastClip==clip and prevTime or t
        if lastClip~=clip then m:SetAttribute("Action",clip) end
        lastClip,prevTime=clip,t
        m.PrimaryPart.CFrame=CF(origin+V(0,height*.5,z))
        Rig.pose(m,clip,t)
        local near=range<=78 and not reduced
        state.light.Enabled=near
        local volume=math.clamp(1-range/68,0,1)
        if clip=="Walk" or clip=="Retreat" then
            local foot=math.floor(4*t/duration+.047)
            if foot>0 and foot>math.floor(4*prev/duration+.047) then
                local dust=foot%2==1 and state.fx.Dust or state.fx.DustR
                if near then dust:Emit(2) end
                if volume>0 then sound("breakRock",.035*volume,.57) end
            end
        elseif clip=="Lunge" then
            if prev<.82 and t>=.82 and volume>0 then sound("whoosh",.17*volume,.6) end
            if prev<31/30 and t>=31/30 then
                if near then state.fx.Dust:Emit(4) end
                if volume>0 then sound("impact",.085*volume,.64) end
            end
        end
    end
end

