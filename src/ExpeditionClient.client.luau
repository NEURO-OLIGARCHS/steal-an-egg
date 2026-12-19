local R=game.ReplicatedStorage
local Run=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local p=game.Players.LocalPlayer
local mouse=p:GetMouse()
local W=workspace:WaitForChild("Expedition")
local signal=R:WaitForChild("ExpeditionSignal")
local C=require(R:WaitForChild("Balance"))
-- Bake the Blender-authored guardian rigs in the background so they appear fully formed.
local Rig=require(R:WaitForChild("Content"):WaitForChild("Rig"))
for _,zone in C.Zones do
    if R.Content.Rigs:FindFirstChild(zone.guardian) then task.spawn(Rig.warm,zone.guardian) end
end
-- Bake the Blender drills before the HUD and the held tool ask for them.
local ToolMesh=require(R:WaitForChild("Content"):WaitForChild("ToolMesh"))
for _,key in {"Bumble","Surge"} do ToolMesh.warm(key) end
-- Later drills bake in the background, so shop portraits and other players' tools upgrade as they finish.
task.spawn(function()
    for i=3,#C.Drills do
        if R.Content.Tools:FindFirstChild(C.Drills[i][1]) then ToolMesh.warm(C.Drills[i][1]) task.wait() end
    end
end)
local U=require(R:WaitForChild("Interface"))
local F=require(R:WaitForChild("Motion"))
local V,hex=Vector3.new,Color3.fromHex
local held,active,subject,wasNear=false,nil,nil,false
local lastShot=0
local revealing=0
local nearPet
local function pickupText(model)
    local expires=model and model:GetAttribute("Expires")
    if not expires then return "Pick up" end
    return "Pick up ("..math.max(0,math.ceil(expires-workspace:GetServerTimeNow())).."s)"
end
-- Compact world-space pickup badge (key plus countdown) replacing the old wide plate.
-- Touch keeps the on-screen buttons because they are the tap targets.
local pickTag=Instance.new("BillboardGui")
pickTag.Name="PickupTag"
pickTag.Size=UDim2.fromOffset(64,62)
pickTag.AlwaysOnTop=true
pickTag.LightInfluence=0
pickTag.Enabled=false
pickTag.ResetOnSpawn=false
local pickKey=Instance.new("TextLabel",pickTag)
pickKey.AnchorPoint=Vector2.new(.5,0)
pickKey.Position=UDim2.fromScale(.5,0)
pickKey.Size=UDim2.fromOffset(38,38)
pickKey.BackgroundColor3=Color3.fromHex("ffffff")
pickKey.TextColor3=Color3.fromHex("2a1b3d")
pickKey.Font=Enum.Font.FredokaOne
pickKey.TextSize=24
Instance.new("UICorner",pickKey).CornerRadius=UDim.new(.3,0)
local keyStroke=Instance.new("UIStroke",pickKey)
keyStroke.ApplyStrokeMode=Enum.ApplyStrokeMode.Border
keyStroke.Color=Color3.fromHex("2a1b3d")
keyStroke.Thickness=2.5
local pickTime=Instance.new("TextLabel",pickTag)
pickTime.AnchorPoint=Vector2.new(.5,1)
pickTime.Position=UDim2.fromScale(.5,1)
pickTime.Size=UDim2.fromOffset(64,20)
pickTime.BackgroundTransparency=1
pickTime.TextColor3=Color3.fromHex("ffffff")
pickTime.Font=Enum.Font.FredokaOne
pickTime.TextSize=17
local timeStroke=Instance.new("UIStroke",pickTime)
timeStroke.Color=Color3.fromHex("2a1b3d")
timeStroke.Thickness=2
pickTag.Parent=p:WaitForChild("PlayerGui")
local pickModel,pickHeight
local function showPickup(model,keyName)
    if model~=pickModel then
        pickModel=model
        pickHeight=model and model:GetExtentsSize().Y*.5+1.2 or 0
    end
    local host=model and (model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart"))
    pickTag.Adornee=host
    pickTag.Enabled=host~=nil
    if not host then return end
    pickTag.StudsOffsetWorldSpace=Vector3.new(0,pickHeight-(host.Position.Y-model:GetPivot().Position.Y),0)
    pickKey.Text=keyName
    local expires=model:GetAttribute("Expires")
    pickTime.Text=expires and math.max(0,math.ceil(expires-workspace:GetServerTimeNow())).."s" or ""
    local left=expires and expires-workspace:GetServerTimeNow() or 99
    pickTime.TextColor3=Color3.fromHex(left<6 and "ff6b5e" or "ffffff")
end
U.secondary=function()
    if not U.menu and nearPet then signal:FireServer("Pick",nearPet) end
end
-- A raised starting view keeps the first excavation clear of the avatar.
task.spawn(function()
    local char=p.Character or p.CharacterAdded:Wait()
    local root=char:WaitForChild("HumanoidRootPart")
    Run.RenderStepped:Wait()
    if not root.Parent then return end
    local cam=workspace.CurrentCamera
    local focus=root.Position+V(0,1.5,0)
    -- Look past the player toward the biome entrance, whichever ranch slot they spawned in.
    local dir=(V(0,0,-30)-root.Position)*V(1,0,1)
    dir=dir.Magnitude>1 and dir.Unit or V(0,0,-1)
    cam.CFrame=CFrame.lookAt(focus-dir*14.2+V(0,7.5,0),focus)
    local minimum=p.CameraMinZoomDistance
    p.CameraMinZoomDistance=16
    task.wait(.18)
    p.CameraMinZoomDistance=minimum
end)
local N=require(R.Amount)
local highlight=Instance.new("Highlight")
highlight.FillTransparency=.87
highlight.OutlineColor=hex("fff59b")
highlight.FillColor=hex("ffe35b")
highlight.DepthMode=Enum.HighlightDepthMode.Occluded
highlight.Enabled=false
highlight.Parent=workspace
local arrow=Instance.new("ImageLabel",U.gui)
arrow.Image=R.Library.Icons:GetAttribute("Up")
arrow.BackgroundTransparency=1
arrow.Size=UDim2.fromOffset(36,36)
arrow.AnchorPoint=Vector2.new(.5,.5)
arrow.Visible=false
local direction=Instance.new("TextLabel",arrow)
direction.Size=UDim2.fromScale(1,1)
direction.Text="▲"
direction.TextColor3=hex("ffea60")
direction.BackgroundTransparency=1
direction.TextScaled=true
Instance.new("UIStroke",direction).Thickness=2
local routeGoal
local paths=game:GetService("PathfindingService")
local route=Instance.new("Folder",workspace)
route.Name="ObjectiveRoute"
local ground=RaycastParams.new()
ground.RespectCanCollide=true
local pieces={}
local function ribbon(i)
    if pieces[i] then return pieces[i] end
    local core=Instance.new("Part")
    core.Name="Ribbon"
    core.Anchored=true
    core.CanCollide=false
    core.CanQuery=false
    core.CanTouch=false
    core.CastShadow=false
    core.Material=Enum.Material.Neon
    core.Color=hex("ffbc1f")
    core.Transparency=1
    local edge=core:Clone()
    edge.Name="Glow"
    edge.Material=Enum.Material.SmoothPlastic
    edge.Color=hex("d3760e")
    edge.Parent=core
    core.Parent=route
    pieces[i]={core=core,edge=edge}
    return pieces[i]
end
-- Round within the agent's clearance and resample by arc length.
local function bake(waypoints)
    if #waypoints<2 then return end
    local curve={waypoints[1].Position}
    for i=2,#waypoints-1 do
        local v=waypoints[i].Position
        local a,b=waypoints[i-1].Position-v,waypoints[i+1].Position-v
        local trim=math.min(2,a.Magnitude*.42,b.Magnitude*.42)
        if trim>.01 then
            local first,last=v+a.Unit*trim,v+b.Unit*trim
            for j=0,4 do
                local t=j/4
                table.insert(curve,first:Lerp(v,t):Lerp(v:Lerp(last,t),t))
            end
        end
    end
    table.insert(curve,waypoints[#waypoints].Position)
    ground.FilterDescendantsInstances={p.Character}
    local nodes={}
    local step=0
    local function add(point)
        local hit=workspace:Raycast(point+V(0,2,0),V(0,-5,0),ground)
        if not hit or hit.Normal.Y<.72 then return end
        table.insert(nodes,hit.Position+hit.Normal*.13)
    end
    for i=2,#curve do
        local start=curve[i-1]
        local d=curve[i]-start
        while step<d.Magnitude do
            add(start+d.Unit*step)
            step+=1.35
        end
        step-=d.Magnitude
    end
    add(curve[#curve])
    if #nodes>1 then return nodes end
end
local goal,nodes,blocked
local horizon=140
local busy=false
local nextPlan,version,opacity,progress,phase=0,0,0,0,0
local dirty=false
local nextProbe=0
-- A newly streamed solid can appear before Path.Blocked fires. Probe only
-- the visible corridor, never rebuild the path just because a timer fired.
local function obstructed()
    local first=math.floor(progress/1.35)+1
    local last=math.min(first+46,#nodes)
    local lift=V(0,1.8,0)
    for i=first,last-1,4 do
        local dest=nodes[math.min(last,i+4)]
        if workspace:Raycast(nodes[i]+lift,dest-nodes[i],ground) then return true end
    end
    return false
end
local function resetPath()
    version+=1
    if blocked then blocked:Disconnect() blocked=nil end
    goal,nodes,dirty=nil,nil,false
end
local function plan(pos,target,now)
    busy=true
    nextPlan=now+.36
    local token=version
    task.spawn(function()
        local path=paths:CreatePath({AgentRadius=2,AgentHeight=5,AgentCanJump=false,WaypointSpacing=6})
        local delta=target-pos
        local finish=delta.Magnitude>horizon+10 and pos+delta.Unit*horizon or target
        local ok=pcall(function() path:ComputeAsync(pos,finish) end)
        busy=false
        if token~=version then return end
        local result=ok and path.Status==Enum.PathStatus.Success and bake(path:GetWaypoints())
        if not result then
            horizon=horizon>55 and horizon-45 or 140
            return
        end
        horizon=140
        if blocked then blocked:Disconnect() end
        blocked=path.Blocked:Connect(function()
            if token==version then dirty=true end
        end)
        nodes=result
        goal=target
        dirty=false
        phase=(phase+progress)%9
        progress=0
        opacity=0
    end)
end
-- Pool the traveling lights separately from the stationary ribbon. Their
-- phase stays in world distance as the player advances past each segment.
local lights={}
local function flow(first,total)
    local cursor=math.ceil((progress+phase)/9)
    for i=0,6 do
        local k=cursor+i
        local slot=k%7+1
        local s=k*9-phase
        local j=math.floor(s/1.35)+1
        local light=lights[slot]
        if not light then
            local bead=Instance.new("Part")
            bead.Name="Flow"
            bead.Shape=Enum.PartType.Ball
            bead.Size=V(.51,.21,.51)
            bead.Material=Enum.Material.Neon
            bead.Color=hex("fff8ae")
            bead.CanQuery=false
            bead.CanCollide=false
            bead.CanTouch=false
            bead.CastShadow=false
            bead.Anchored=true
            bead.Transparency=1
            local glow=bead:Clone()
            glow.Name="Halo"
            glow.Size=V(.91,.17,.91)
            glow.Color=hex("ffb01c")
            glow.Parent=bead
            bead.Parent=route
            light={bead=bead,glow=glow}
            lights[slot]=light
        end
        if nodes then
            light.fade=0
            if j>=first and j<first+total and (nodes[j+1]-nodes[j]).Magnitude<2.6 then
                local point=nodes[j]:Lerp(nodes[j+1],s/1.35-j+1)
                light.bead.Position=point+V(0,.065,0)
                light.glow.Position=point+V(0,.027,0)
                light.fade=math.clamp((s-progress-2)/3,0,1)*math.clamp((56-s+progress)/12,0,1)
                    *math.clamp((#nodes-j-1)/2,0,1)
            end
        end
        local alpha=(light.fade or 0)*opacity
        light.bead.Transparency=1-alpha
        light.glow.Transparency=1-alpha*.51
    end
end
local function updateRoute(pos,target,dt)
    local now=os.clock()
    if not target then
        if goal or nodes then resetPath() end
        if opacity==0 then return end
    else
        if not goal then goal=target end
        if (target-goal).Magnitude>6 then dirty=true end
        if nodes and not dirty then
            local best=math.huge
            for i=2,#nodes do
                local a=nodes[i-1]
                local d=nodes[i]-a
                local t=math.clamp((pos-a):Dot(d)/math.max(.001,d:Dot(d)),0,1)
                local distance=(pos-a-d*t).Magnitude
                if distance<best then
                    best=distance
                    progress=(i-2+t)*1.35
                end
            end
            if now>=nextProbe then
                nextProbe=now+.32
                dirty=obstructed()
            end
            dirty=dirty or best>6 or (#nodes*1.35-progress<30 and (target-nodes[#nodes]).Magnitude>10)
        end
        if (dirty or not nodes) and not busy and now>=nextPlan and opacity<.08 then
            plan(pos,target,now)
        end
    end
    local show=target and nodes and not dirty
    opacity=math.clamp(opacity+(show and 5 or -6)*dt,0,1)
    if opacity==0 and route.Parent==nil then return end
    phase=(phase-dt*(U.reduced and 3.5 or 7.5))%63
    local first=math.floor(progress/1.35)+1
    local total=nodes and math.min(46,#nodes-first) or 0
    flow(first,total)
    for i=1,46 do
        local piece=ribbon((i+first-2)%46+1)
        local core,edge=piece.core,piece.edge
        if i<=total then
            local j=i+first-1
            local a,b=nodes[j],nodes[j+1]
            local length=(b-a).Magnitude
            if piece.node~=a or piece.dest~=b then
                piece.node,piece.dest=a,b
                if length>.01 and length<2.6 then
                    core.Size=V(.32,.055,length+.09)
                    edge.Size=V(.63,.03,length+.11)
                    core.CFrame=CFrame.lookAt((a+b)*.5,b)
                    edge.CFrame=core.CFrame*CFrame.new(0,-.038,0)
                end
            end
            local s=(j-.5)*1.35
            local ahead=s-progress
            piece.fade=length>.01 and length<2.6 and math.clamp((ahead-1.6)/3,0,1)*math.clamp((60-ahead)/12,0,1) or 0
            piece.s=s
        elseif nodes then
            piece.fade=0
        end
        local alpha=opacity*(piece.fade or 0)
        local wave=(.5+.5*math.cos(((piece.s or 0)+phase)*math.pi*2/9))^3
        core.Transparency=1-alpha*(.4+.6*wave)
        edge.Transparency=1-alpha*(.39+.34*wave)
    end
    route.Parent=opacity>0 and workspace or nil
end
local function guide(root,goal)
    routeGoal=goal
    direction.Visible=not arrow.IsLoaded
    local cam=workspace.CurrentCamera
    local rel=goal-root.Position
    local x=rel:Dot(cam.CFrame.RightVector)
    local z=rel:Dot(cam.CFrame.LookVector)
    local angle=math.atan2(x,z)
    arrow.Rotation=math.deg(angle)
    arrow.Position=UDim2.fromScale(.5+math.sin(angle)*.15,.46-math.cos(angle)*.19)
    arrow.Visible=rel.Magnitude>10 and not U.menu
end
local function nearest(folder,pos,limit)
    local result
    for _,m in folder:GetChildren() do
        if m:GetAttribute("Reserved") and m:GetAttribute("Reserved")~=p.UserId and m:GetAttribute("Release")>workspace:GetServerTimeNow() then continue end
        if (m:GetAttribute("Locked") or 0)>workspace:GetServerTimeNow() then continue end
        -- Hatchlings measure on the ground and subtract their size reach (big pets pivot high up).
        local d=(m:GetPivot().Position-pos).Magnitude
        if folder==W.Hatchlings then d=((m:GetPivot().Position-pos)*V(1,0,1)).Magnitude-C.reach(m:GetAttribute("SizeId")) end
        if d<limit then result=m limit=d end
    end
    return result
end
local placeSpot
local function interact()
    if U.menu then return end
    if active=="Mine" then held=true
    elseif active=="Place" and placeSpot then signal:FireServer(active,subject,placeSpot)
    elseif active then signal:FireServer(active,subject) end
end
U.action.InputBegan:Connect(function(input)
    if input.UserInputType==Enum.UserInputType.MouseButton1 or input.UserInputType==Enum.UserInputType.Touch then interact() end
end)
U.action.Activated:Connect(function() held=false end)
Input.InputBegan:Connect(function(key,consumed)
    if Run:IsStudio() and key.KeyCode==Enum.KeyCode.F4 then
        held=false
        U.toggleStudio()
        return
    end
    if consumed then return end
    if key.KeyCode==Enum.KeyCode.Q or key.KeyCode==Enum.KeyCode.ButtonY then U.secondary() return end
    if key.KeyCode==Enum.KeyCode.E or key.KeyCode==Enum.KeyCode.ButtonX then interact()
    elseif key.UserInputType==Enum.UserInputType.MouseButton1 then
        if active=="Mine" then held=true
        elseif active=="Place" and placeSpot then interact() end
    elseif key.KeyCode.Value>=Enum.KeyCode.One.Value and key.KeyCode.Value<=Enum.KeyCode.Nine.Value then U.select(key.KeyCode.Value-Enum.KeyCode.One.Value) end
end)
Input.InputEnded:Connect(function(key)
    if key.UserInputType==Enum.UserInputType.MouseButton1 or key.UserInputType==Enum.UserInputType.Touch or key.KeyCode==Enum.KeyCode.E or key.KeyCode==Enum.KeyCode.ButtonX then held=false end
end)
Input.WindowFocusReleased:Connect(function() held=false end)
signal.OnClientEvent:Connect(function(event,a,b,...)
    if Run:IsStudio() and event=="Studio" then U.studioStatus.Text=a return end
    if event=="Discovery" then U.discover(a)
    elseif event=="Pet" then F.pet(a,b)
    elseif event=="Bounce" and a==p then
        U.message("Bounced! Recover your animal")
    elseif event=="Hit" then
        local _,hp,_,_,_,duration=...
        if a==p and hp=="0" then revealing=os.clock()+duration+.25 end
        F.hit(a,b,...)
    elseif event=="Message" then
        U.message(a)
        if b=="secured" or b=="upgrade" then F.chime(b) else F.sound(b) end
        if b=="secured" then F.secured() end
    elseif event=="Milestone" then U.milestone(C.Biomes[a],F.chime)
    elseif event=="Upgrade" then
        if a==p and (b=="Ranch" or b=="Mill") then U.close() end
        F.upgrade(a,b,...)
    elseif event=="Gain" then F.gain(a,b)
    elseif event=="Alert" or event=="Caught" then
        F.alert(a,event=="Caught")
        if event=="Caught" then
            -- Rainbow streak behind the launched runner (developer video reference).
            local root=b and b.Character and b.Character:FindFirstChild("HumanoidRootPart")
            local launch=...
            if root and b==p and typeof(launch)=="Vector3" then
                -- Immediate knockback on contact: this client owns its character, so it launches at once.
                local h=b.Character:FindFirstChildOfClass("Humanoid")
                if h then h:ChangeState(Enum.HumanoidStateType.Freefall) end
                local anchor=Instance.new("Attachment",root)
                local push=Instance.new("LinearVelocity")
                push.Attachment0=anchor
                push.VectorVelocity=launch
                push.MaxForce=root.AssemblyMass*2600
                push.Parent=root
                root.AssemblyLinearVelocity=launch
                task.delay(C.Fling.push,function() push:Destroy() anchor:Destroy() end)
            end
            if root then
                local a0,a1=Instance.new("Attachment"),Instance.new("Attachment")
                a0.Position,a1.Position=V(0,.9,0),V(0,-.9,0)
                a0.Parent,a1.Parent=root,root
                local trail=Instance.new("Trail")
                trail.Attachment0,trail.Attachment1=a0,a1
                trail.Lifetime=.55
                trail.LightEmission=.6
                trail.FaceCamera=true
                trail.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,hex("ff4d4d")),ColorSequenceKeypoint.new(.2,hex("ffb23f")),
                    ColorSequenceKeypoint.new(.4,hex("fff24a")),ColorSequenceKeypoint.new(.6,hex("4dff7a")),
                    ColorSequenceKeypoint.new(.8,hex("4dc9ff")),ColorSequenceKeypoint.new(1,hex("b56bff"))})
                trail.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(1,1)})
                trail.WidthScale=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(1,.3)})
                trail.Parent=root
                task.delay(C.Fling.flight,function() trail:Destroy() a0:Destroy() a1:Destroy() end)
            end
        end
        if b==p then U.close() held=false F.sound("alert",.29) end
    end
end)
local function attr(k) return p:GetAttribute(k) end
-- Run cycle rate follows the server walk speed, so every speed gain reads as a faster stride.
local function cadence(walk)
    return math.clamp(1.12+(walk-C.StartSpeed)*.031,1.12,3.2)
end
local style=require(R.RanchStyle)
local runTrack,runner,runId
local running,entryMove,walkingOut,jumpExit,autoRotate
-- Playtest stage 6: an athletic run on the belt, a full sprint from treadmill level 9, plus local dust
-- behind the feet and speed streaks that sweep back along the tread while training.
local RUN_R15,SPRINT_R15,RUN_R6="rbxassetid://2510198475","rbxassetid://656118852","rbxassetid://180426354"
local beltFx
local function stopBeltFx()
    if beltFx then beltFx:Destroy() beltFx=nil end
end
local function startBeltFx(belt)
    stopBeltFx()
    local holder=Instance.new("Folder")
    holder.Name="BeltFx"
    local function emitterPart(name,size,offset)
        local part=Instance.new("Part")
        part.Name=name
        part.Size=size
        part.Transparency=1
        part.Anchored=true
        part.CanCollide=false
        part.CanQuery=false
        part.CanTouch=false
        part.CFrame=belt.CFrame*CFrame.new(0,belt.Size.Y/2,0)*offset
        part.Parent=holder
        return part
    end
    local dust=Instance.new("ParticleEmitter")
    dust.Name="Dust"
    dust.Texture="rbxasset://textures/particles/smoke_main.dds"
    dust.Color=ColorSequence.new(hex("f4ead8"))
    dust.LightInfluence=.6
    dust.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,.35),NumberSequenceKeypoint.new(1,1.4)})
    dust.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.55),NumberSequenceKeypoint.new(1,1)})
    dust.Lifetime=NumberRange.new(.35,.6)
    dust.Speed=NumberRange.new(3,6)
    dust.SpreadAngle=Vector2.new(25,15)
    dust.EmissionDirection=Enum.NormalId.Back
    dust.Acceleration=V(0,2.5,0)
    dust.Rate=14
    dust.Parent=emitterPart("Dust",V(1.6,.2,.4),CFrame.new(0,.15,1.3))
    local streak=Instance.new("ParticleEmitter")
    streak.Name="Streak"
    streak.Texture="rbxasset://textures/particles/sparkles_main.dds"
    streak.Color=ColorSequence.new(hex("ffffff"),hex("9ff3ff"))
    streak.LightEmission=.8
    streak.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,.18),NumberSequenceKeypoint.new(1,.05)})
    streak.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.2),NumberSequenceKeypoint.new(1,1)})
    streak.Lifetime=NumberRange.new(.35,.5)
    streak.Speed=NumberRange.new(16,22)
    streak.SpreadAngle=Vector2.new(0,0)
    streak.EmissionDirection=Enum.NormalId.Back
    streak.Rate=22
    streak.Parent=emitterPart("Streak",V(belt.Size.X*.65,.05,.3),CFrame.new(0,.08,-belt.Size.Z*.42))
    holder.Parent=workspace
    beltFx=holder
end
local function tuneBeltFx(rate)
    if not beltFx then return end
    local dust,streak=beltFx:FindFirstChild("Dust"),beltFx:FindFirstChild("Streak")
    if dust then dust.Dust.Rate=8+rate*6 end
    if streak then streak.Streak.Rate=10+rate*12 streak.Streak.Speed=NumberRange.new(10+rate*5,14+rate*6) end
end
local function release(h)
    if running then
        h.AutoRotate=autoRotate
        if runTrack then runTrack:Stop(.09) end
        stopBeltFx()
    end
    running=false
    F.localTraining=false
    U.training(false)
end
local function training(h,root,belt,carry,dt)
    if runner~=h then
        if runner then release(runner) end
        runner=h
        runTrack,walkingOut,jumpExit=nil,false,false
    end
    local want=h.RigType==Enum.HumanoidRigType.R15 and ((attr("Mill") or 1)>=9 and SPRINT_R15 or RUN_R15) or RUN_R6
    if runTrack and runId~=want then
        runTrack:Stop(.1)
        runTrack:Destroy()
        runTrack=nil
    end
    if not runTrack then
        local animator=h:FindFirstChildOfClass("Animator")
        if animator then
            local anim=Instance.new("Animation")
            anim.AnimationId=want
            runId=want
            runTrack=animator:LoadAnimation(anim)
            runTrack.Priority=Enum.AnimationPriority.Action2
            runTrack.Looped=true
            task.spawn(function() game:GetService("ContentProvider"):PreloadAsync({anim}) end)
        end
    end
    local move=h.MoveDirection
    local pos=root.Position
    local q=belt and belt.CFrame:PointToObjectSpace(pos)
    if not q or carry or math.abs(q.X)>belt.Size.X*.5 or math.abs(q.Z)>belt.Size.Z*.5 then
        walkingOut,jumpExit=false,false
        release(h)
        return false
    end
    if running and (h.Jump or h:GetState()==Enum.HumanoidStateType.Jumping) then
        jumpExit=true
    end
    if jumpExit then
        if move.Magnitude>.15 or (not h.Jump and h.FloorMaterial~=Enum.Material.Air and root.AssemblyLinearVelocity.Y<1) then
            jumpExit=false
        else
            -- A stationary jump dismounts toward the open end. Steering takes over immediately.
            h:Move(-belt.CFrame.LookVector,false)
        end
    end
    -- Ignore only the original approach. A fresh direction walks off, and
    -- stopping short on the belt resumes training without an exit latch.
    if move.Magnitude<.15 then
        entryMove=nil
        walkingOut=false
    elseif running and (not entryMove or entryMove:Dot(move.Unit)<.35) then
        walkingOut=true
    end
    if walkingOut or jumpExit or not style.beltContact(belt,root,h) then
        release(h)
        return false
    end
    if not running then
        entryMove=move.Magnitude>.15 and move.Unit or nil
        autoRotate=h.AutoRotate
        h.AutoRotate=false
        running=true
        U.training(true)
        F.localTraining=true
        startBeltFx(belt)
    end
    if runTrack then
        -- Training raises WalkSpeed on every gain. Retime the belt stride live.
        local rate=math.max(1.18,cadence(h.WalkSpeed))
        if not runTrack.IsPlaying then runTrack:Play(.045,1,rate) else runTrack:AdjustSpeed(rate) end
        tuneBeltFx(rate)
    end
    h:Move(Vector3.zero,false)
    local aim=V(belt.Position.X,pos.Y,belt.Position.Z)
    local target=CFrame.lookAlong(aim,belt.CFrame.LookVector)
    local offset=(aim-pos).Magnitude
    if offset>.002 or root.CFrame.LookVector:Dot(target.LookVector)<.99999 then
        local alpha=math.min(1-math.exp(-16*dt),dt*22/math.max(.01,offset))
        root.CFrame=root.CFrame:Lerp(target,alpha)
    end
    return true
end
local function rootIsSafe()
    local char=p.Character
    local root=char and char:FindFirstChild("HumanoidRootPart")
    return root and root.Position.Z>0
end
local pending=false
p:GetAttributeChangedSignal("Offer"):Connect(function()
    if attr("Offer") then
        pending=true
        task.delay(1.3,function()
            if pending and not U.menu and not attr("Carry") and attr("Offer") and rootIsSafe() then U.open("Runes") F.sound("tap",.07,.91) end
            pending=false
        end)
    end
end)
local tags={}
local function tagScale()
    local screen=workspace.CurrentCamera.ViewportSize
    return math.clamp(math.min(screen.X,screen.Y)/680,.62,1)
end
local function sizeTags()
    local factor=tagScale()
    for gui,original in tags do
        if gui.Parent then
            gui.Size=UDim2.fromOffset(original.X.Offset*factor,original.Y.Offset*factor)
        else
            tags[gui]=nil
        end
    end
end
local function remember(gui)
    if gui:IsA("BillboardGui") and gui.Size.X.Offset>0 then
        tags[gui]=gui.Size
        local factor=tagScale()
        gui.Size=UDim2.fromOffset(gui.Size.X.Offset*factor,gui.Size.Y.Offset*factor)
    end
end
for _,gui in W:GetDescendants() do remember(gui) end
W.DescendantAdded:Connect(remember)
W.DescendantRemoving:Connect(function(gui) tags[gui]=nil end)
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(sizeTags)
-- Give the current target priority over more distant resource labels.
local nextLayout=0
local function layoutLabels()
    if os.clock()<nextLayout then return end
    nextLayout=os.clock()+.12
    local camera=workspace.CurrentCamera
    local visible={}
    for gui in tags do
        if gui.Name~="Info" or not gui.Parent then continue end
        local marker=gui.Parent
        local point,inside=camera:WorldToViewportPoint(marker.Position)
        local distance=(camera.CFrame.Position-marker.Position).Magnitude
        if inside and distance<=gui.MaxDistance then
            local priority=marker.Parent==subject and -1 or distance
            table.insert(visible,{gui=gui,point=point,priority=priority})
        else
            gui.Enabled=false
        end
    end
    table.sort(visible,function(a,b) return a.priority<b.priority end)
    local taken={}
    for text in F.hatchLabels do
        if text.Visible then
            local pos=text.Position
            table.insert(taken,{point=Vector3.new(pos.X.Offset,pos.Y.Offset,0),gui=text})
        end
    end
    for _,item in visible do
        local free=true
        for _,previous in taken do
            local delta=item.point-previous.point
            if math.abs(delta.X)<(item.gui.Size.X.Offset+previous.gui.Size.X.Offset)*.47 and math.abs(delta.Y)<item.gui.Size.Y.Offset then
                free=false
                break
            end
        end
        item.gui.Enabled=free
        if free then table.insert(taken,item) end
    end
end
local stripes={}
local function registerStripe(v)
    if v.Name=="Stripe" and v.Parent.Name=="Mill" then
        local belt=v.Parent:FindFirstChild("Belt")
        if belt then stripes[v]={v.Position,belt.Position.Z} end
    elseif v.Name=="Belt" then
        for _,piece in v.Parent:GetChildren() do if piece.Name=="Stripe" then registerStripe(piece) end end
    end
end
W.Pens.DescendantAdded:Connect(registerStripe)
-- Developer request: every uncollected pet shows a live despawn countdown above it (C.Lifetime, 35 s).
task.spawn(function()
    local folder=W:WaitForChild("Hatchlings")
    while true do
        local now=workspace:GetServerTimeNow()
        for _,m in folder:GetChildren() do
            local expires=m:GetAttribute("Expires")
            local marker=m:FindFirstChild("Marker")
            if not expires or not marker then continue end
            local tag=marker:FindFirstChild("Despawn")
            if not tag then
                tag=Instance.new("BillboardGui")
                tag.Name="Despawn"
                tag.Size=UDim2.fromOffset(92,30)
                tag.StudsOffset=V(0,2.3,0)
                tag.MaxDistance=60
                tag.LightInfluence=0
                local t=Instance.new("TextLabel",tag)
                t.Name="Time"
                t.BackgroundTransparency=1
                t.Size=UDim2.fromScale(1,1)
                t.Font=Enum.Font.FredokaOne
                t.TextScaled=true
                local s=Instance.new("UIStroke",t)
                s.Thickness=2.4
                s.Color=hex("201527")
                tag.Parent=marker
            end
            local left=math.max(0,math.ceil(expires-now))
            tag.Time.Text="⏱ "..left.."s"
            tag.Time.TextColor3=hex(left<=10 and "ff5a4a" or "ffffff")
        end
        task.wait(.2)
    end
end)
-- Playtest stage 6: active treadmill bonus. Clicks/taps while running fill a charge bar (the server
-- counts and caps them); a full bar gives a timed training multiplier.
local K=require(R.UiKit)
local boostOuter,boostInner=K.pill(U.gui,UDim2.new(.5,0,1,-150),UDim2.fromOffset(300,40),K.navy)
boostOuter.AnchorPoint=Vector2.new(.5,1)
boostOuter.Visible=false
local boostFill=Instance.new("Frame",boostInner)
boostFill.BackgroundColor3=hex("45dfff")
boostFill.BorderSizePixel=0
boostFill.Size=UDim2.fromScale(0,1)
Instance.new("UICorner",boostFill).CornerRadius=UDim.new(1,0)
local boostText=K.text(boostInner,{Size=UDim2.fromScale(1,1),Text="",ZIndex=2})
local boostPop=Instance.new("UIScale",boostOuter)
local lastPump=0
Input.InputBegan:Connect(function(io,processed)
    if processed or not running then return end
    local t=io.UserInputType
    if t~=Enum.UserInputType.MouseButton1 and t~=Enum.UserInputType.Touch and io.KeyCode~=Enum.KeyCode.ButtonR2 then return end
    if os.clock()-lastPump<.11 or (attr("Boost") or 0)>workspace:GetServerTimeNow() then return end
    lastPump=os.clock()
    signal:FireServer("Pump")
    boostPop.Scale=1.07
    game:GetService("TweenService"):Create(boostPop,TweenInfo.new(.12),{Scale=1}):Play()
end)
Run.RenderStepped:Connect(function()
    local left=(attr("Boost") or 0)-workspace:GetServerTimeNow()
    local boosting=left>0
    boostOuter.Visible=(running or boosting) and not U.menu
    if not boostOuter.Visible then return end
    if boosting then
        boostFill.Size=UDim2.fromScale(math.clamp(left/C.Boost.duration,0,1),1)
        boostFill.BackgroundColor3=hex("ffd23f")
        boostText.Text="x"..C.Boost.mult.." BOOST  "..math.ceil(left).."s"
    else
        local charge=attr("BoostCharge") or 0
        boostFill.Size=UDim2.fromScale(math.clamp(charge,0,1),1)
        boostFill.BackgroundColor3=hex("45dfff")
        local verb=Input.PreferredInput==Enum.PreferredInput.Touch and "TAP" or "CLICK"
        boostText.Text=verb.." TO CHARGE  x"..C.Boost.mult
    end
end)
W.Pens.DescendantRemoving:Connect(function(v) stripes[v]=nil end)
for _,pen in W.Pens:GetChildren() do
    local mill=pen:FindFirstChild("Mill")
    if mill and mill:FindFirstChild("Belt") then registerStripe(mill.Belt) end
end
-- One local emitter follows the viewer, independent of streamed landscape size.
local motes=Instance.new("Part")
motes.Name="Airborne"
motes.Anchored=true
motes.CanCollide=false
motes.CanQuery=false
motes.CanTouch=false
motes.Transparency=1
motes.Size=V(44,11,45)
motes.Parent=workspace
local air=Instance.new("ParticleEmitter")
air.Texture="rbxasset://textures/particles/sparkles_main.dds"
air.Rate=3
air.Size=NumberSequence.new(.15)
air.LightEmission=.32
air.Lifetime=NumberRange.new(3,5)
air.Speed=NumberRange.new(.45,1.04)
air.Acceleration=V(.22,0,-.07)
air.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.4,.48),NumberSequenceKeypoint.new(1,1)})
air.Color=ColorSequence.new(hex("fff6b8"))
air.Parent=motes
-- One bounded, viewer-local layer. No weather or lighting controllers per landscape.
local dustStyles={
    jungle={"fff8a0",1.08,1.1}, valley={"ffbbfc",1.26,.55}, plush={"fff0bf",1.4,-.78},
    cursed={"63ffcd",1.18,1.48}, factory={"ff943a",.78,2.4}, celestial={"fff5a8",1.34,.38},
    savanna={"ffdc82",.85,.25}, frost={"edffff",.72,-2.1}, marble={"fff3cc",.94,-.66},
    neon={"30fff9",.76,1.88}, vault={"ffde46",1.14,-1.25},
}
local currentZone=0
local TS=game:GetService("TweenService")
local mix=C.ChaseMusic
local background=Instance.new("SoundGroup")
background.Name="ExpeditionBackground"
background.Parent=game.SoundService
-- One map-wide track; biomes no longer swap music, lighting or weather.
local music=Instance.new("Sound")
music.Name="BackgroundMusic"
music.SoundId="rbxassetid://"..C.Music.asset
music.Volume=C.Music.volume
music.Looped=true
music.SoundGroup=background
music.Parent=game.SoundService
music:Play()
local chase=Instance.new("Sound")
chase.Name="GuardianChase"
chase.SoundId="rbxassetid://"..mix.asset
chase.Volume=0
chase.Looped=true
chase.PlaybackSpeed=mix.playback
chase.Parent=game.SoundService
task.spawn(function() game:GetService("ContentProvider"):PreloadAsync({chase}) end)
local pursuing=false
local function mixChase()
    local active=attr("Danger")~=nil and attr("Pursued")==attr("Danger")
    if pursuing==active then return end
    pursuing=active
    local info=TweenInfo.new(active and .09 or mix.fade)
    TS:Create(background,info,{Volume=active and mix.duck or 1}):Play()
    if active and not chase.IsPlaying then chase:Play() end
    local ramp=TS:Create(chase,info,{Volume=active and mix.volume or 0})
    if not active then
        ramp.Completed:Once(function(state)
            if state==Enum.PlaybackState.Completed and not pursuing then chase:Stop() end
        end)
    end
    ramp:Play()
end
p:GetAttributeChangedSignal("Pursued"):Connect(mixChase)
p:GetAttributeChangedSignal("Danger"):Connect(mixChase)
mixChase()
local function transition(index)
    if currentZone==index then return end
    currentZone=index
    local zone=C.Zones[index]
    local style=zone and dustStyles[zone.id]
    air.Color=ColorSequence.new(hex(style and style[1] or "fff6b8"))
    air.Size=NumberSequence.new(style and style[2] or .15)
    air.Rate=style and (zone.theme=="frost" and 14 or 7) or 3
    air.EmissionDirection=style and style[3]<0 and Enum.NormalId.Bottom or Enum.NormalId.Top
    local drift=style and math.abs(style[3]) or .72
    air.Speed=NumberRange.new(drift*.6,drift*1.35)
    air.Acceleration=V(zone and zone.theme=="savanna" and 1.65 or .22,0,-.07)
    U.zone(index)
    if zone then
        F.sound("pluck",.066,zone.soundPitch)
        task.spawn(function()
            for _,id in zone.animals do require(R.Content.Models).warm(C.Animals[id][1]) end
        end)
    end
end
local targeted
local function showHP(model,visible)
    local info=model and model:FindFirstChild("Marker") and model.Marker:FindFirstChild("Info")
    if info and info:FindFirstChild("Bar") then info.Bar.Visible=visible end
end

local preview=Instance.new("Part")
preview.Name="PlacementGuide"
preview.Anchored=true
preview.CanCollide=false
preview.CanTouch=false
preview.CanQuery=false
preview.Shape=Enum.PartType.Cylinder
preview.Material=Enum.Material.Neon
preview.Size=V(.07,7,7)
preview.Parent=workspace
-- Leave locomotion poses to Animate. Retime only its active run cycle from
-- the trained walk speed and never retime action tracks.
local gait,windRoot
local streaks={}
local function wind(root)
    windRoot=root
    table.clear(streaks)
    for side=-1,1,2 do
        local top=Instance.new("Attachment",root)
        top.Position=V(side*1.03,side*.44,.2)
        local bottom=Instance.new("Attachment",root)
        bottom.Position=top.Position-V(0,.085,0)
        local streak=Instance.new("Trail",top)
        streak.Name="Slipstream"
        streak.Attachment0=top
        streak.Attachment1=bottom
        streak.FaceCamera=true
        streak.LightEmission=.85
        streak.Color=ColorSequence.new(hex("fffce0"),hex("85edff"))
        streak.Transparency=NumberSequence.new(.35,1)
        streak.WidthScale=NumberSequence.new(1,0)
        streak.Enabled=false
        table.insert(streaks,streak)
    end
end
local fovOffset,lastFov=0,nil
local function movement(root,h,onBelt,dt)
    local cam=workspace.CurrentCamera
    local speed=0
    if root and not onBelt and not attr("Slow") and h.MoveDirection.Magnitude>.08 then
        speed=math.min(h.WalkSpeed,(root.AssemblyLinearVelocity*V(1,0,1)).Magnitude)
    end
    local amount=U.reduced and 0 or math.clamp((speed-C.StartSpeed)/32,0,1)
    if root and root~=windRoot then wind(root) gait=nil end
    for _,trail in streaks do
        trail.Enabled=amount>.26
        if trail.Enabled then trail.Lifetime=.065+amount*.072 end
    end
    if speed>C.StartSpeed+.5 and h.FloorMaterial~=Enum.Material.Air then
        local animator=h:FindFirstChildOfClass("Animator")
        if animator and (not gait or not gait.IsPlaying) then
            gait=nil
            for _,track in animator:GetPlayingAnimationTracks() do
                local name=track.Animation and string.lower(track.Animation.Name)
                if name=="runanim" or name=="run" or (h.RigType==Enum.HumanoidRigType.R6 and name=="walkanim") then
                    gait=track
                    break
                end
            end
        end
        -- Partial stick input slows the stride proportionally.
        if gait then gait:AdjustSpeed(cadence(h.WalkSpeed)*math.clamp(speed/math.max(1,h.WalkSpeed),.45,1)) end
    elseif gait then
        if gait.IsPlaying then gait:AdjustSpeed(1) end
        gait=nil
    end
    -- Apply an additive lens offset without accumulating drift or fighting upgrades.
    if cam.CameraType~=Enum.CameraType.Custom or F.zooming then
        lastFov=nil
        fovOffset=0
        return
    end
    local base=cam.FieldOfView
    if lastFov and math.abs(base-lastFov)<.01 then base-=fovOffset end
    fovOffset+=(amount*7-fovOffset)*(1-math.exp(-7*dt))
    if fovOffset<.001 then fovOffset=0 end
    cam.FieldOfView=base+fovOffset
    lastFov=cam.FieldOfView
    F.runFov=fovOffset
end
-- Lawn offset under a screen point, or nil when the ray misses the lawn.
local function lawnSpot(pen,x,y,viewport)
    local cam=workspace.CurrentCamera
    local ray=viewport and cam:ViewportPointToRay(x,y) or cam:ScreenPointToRay(x,y)
    local lawn=pen.Lawn
    local height=lawn.Position.Y+.3
    if math.abs(ray.Direction.Y)<1e-4 then return end
    local t=(height-ray.Origin.Y)/ray.Direction.Y
    if t<=0 or t>400 then return end
    local hit=ray.Origin+ray.Direction*t-lawn.Position
    if math.abs(hit.X)>C.RanchBounds.X+2 or math.abs(hit.Z)>C.RanchBounds.Y+2 then return end
    return Vector2.new(hit.X,hit.Z)
end
local tapSpot
Input.TouchTapInWorld:Connect(function(position,processed)
    if processed or U.menu then return end
    local pen=W.Pens:FindFirstChild(tostring(attr("Pen")))
    if not pen or not pen:FindFirstChild("Lawn") or attr("Danger") then return end
    tapSpot=lawnSpot(pen,position.X,position.Y,false)
end)
local function frame(dt)
    preview.Transparency=1
    placeSpot=nil
    air.Enabled=not U.reduced
    motes.CFrame=workspace.CurrentCamera.CFrame*CFrame.new(0,3,-23)
    F.reduced=U.reduced
    F.step(dt)
    layoutLabels()
    local char=p.Character
    local root=char and char:FindFirstChild("HumanoidRootPart")
    local h=char and char:FindFirstChildOfClass("Humanoid")
    if not root or not h or h.Health<=0 or not attr("Tier") then
        if runner then release(runner) end
        movement(nil,nil,false,dt)
        arrow.Visible=false
        updateRoute(nil,nil,dt)
        return
    end
    local pos=root.Position
    transition(pos.Z<0 and math.clamp(1+math.floor(-pos.Z/C.Depth),1,#C.Zones) or 0)
    U.pulse.Visible=pos.Z<0 and not attr("Carry")
    local carry=attr("Carry")
    local home=W.Pens:FindFirstChild(tostring(attr("Pen")))
    local mill=home and home:FindFirstChild("Mill")
    local onBelt=training(h,root,mill and mill:FindFirstChild("Belt"),carry,dt)
    movement(root,h,onBelt,dt)
    local sign=home and home:FindFirstChild("Training")
    if sign and sign:FindFirstChild("Sign") then sign.Sign.Enabled=not onBelt end
    routeGoal=nil
    for v,data in stripes do
        local base,z=data[1],data[2]
        if v.Parent and (base-pos).Magnitude<65 and (v.Parent.Parent==home and onBelt or v.Parent.Parent:GetAttribute("Running")) then v.Position=V(base.X,base.Y,z+(base.Z-z+os.clock()*9+5)%10-5) end
    end
    local near=(pos-V(-39,2,17)).Magnitude<6.7 and "Shop" or (pos-V(39,2,17)).Magnitude<6.7 and "Trails"
    if near and not wasNear and not carry and not U.menu then U.open(near) end
    if (U.menu=="Shop" or U.menu=="Trails") and near~=U.menu then U.close() end
    wasNear=near
    arrow.Visible=false
    nearPet=nil
    active=nil
    subject=nil
    -- While the first-session guide runs its step card carries the objective, so the default line stays quiet.
    local guided=(attr("Tutorial") or 99)<=#C.Tutorial.steps
    local hint=guided and "" or "Cross the red line • Find an egg!"
    U.hint.TextColor3=hex("ffffff")
    if carry then
        if attr("Danger") then
            hint="RUN!  Cross the red line!"
            U.hint.TextColor3=hex("ff604f")
            guide(root,V(pos.X,2,6))
        else
            local pen=W.Pens:FindFirstChild(tostring(attr("Pen")))
            local gate=pen and pen:FindFirstChild("Gate")
            hint=pos.Z<0 and "Select the drill to excavate" or "Bring "..C.Animals[carry][2].." to your ranch"
            if gate then
                guide(root,gate.Position)
                if pen:FindFirstChild("Lawn") and (pos-pen.Lawn.Position).Magnitude<42 then
                    arrow.Visible=false
                    local animal={carry,1,attr("CarrySize") or 2}
                    local list=game.HttpService:JSONDecode(attr("Owned") or "[]")
                    local mode=Input.PreferredInput
                    local spot
                    if mode==Enum.PreferredInput.KeyboardAndMouse then
                        local m=Input:GetMouseLocation()
                        spot=lawnSpot(pen,m.X,m.Y,true)
                    elseif mode==Enum.PreferredInput.Touch then
                        spot=tapSpot
                    end
                    local x,z,valid
                    if spot then
                        x,z,valid=style.point(pen,root,list,animal,spot.X,spot.Y)
                    else
                        x,z,valid=style.aim(pen,root,list,animal)
                    end
                    placeSpot=spot and Vector2.new(x,z) or nil
                    local diameter=style.radius(animal)*2
                    preview.Size=V(.07,diameter,diameter)
                    local full=#list>=C.RanchSlots[attr("Ranch")]
                    valid=valid and not full
                    preview.CFrame=CFrame.new(pen.Lawn.Position+V(x,.34,z))*CFrame.Angles(0,0,math.pi/2)
                    preview.Transparency=.52
                    preview.Color=hex(valid and "58ff88" or "ff515a")
                    local pointer=mode==Enum.PreferredInput.KeyboardAndMouse and "Click" or mode==Enum.PreferredInput.Touch and "Tap" or nil
                    hint=full and "Ranch full • Upgrade at the sign or swap" or valid and (pointer and pointer.." to place here" or "Face an open spot to place")
                        or (pointer and pointer.." an open spot on your lawn" or "Choose a clear spot inside your ranch")
                    if valid then
                        active="Place" subject=attr("Selected")
                        if spot and spot==tapSpot then
                            tapSpot=nil
                            interact()
                        end
                    end
                end
            end
        end
    elseif onBelt then
        hint="Jump to leave the treadmill"
    elseif pos.Z<0 then
        local loose=nearest(W.Hatchlings,pos,9.7)
        local m=nearest(W.Fossils,pos,C.Range-.2)
        local hit=mouse.Target
        while hit and hit~=workspace and hit.Parent~=W.Fossils do hit=hit.Parent end
        if hit and hit.Parent==W.Fossils and (hit:GetPivot().Position-pos).Magnitude<C.Range then m=hit end
        if m then
            hint=""
            active="Mine" subject=m
            nearPet=loose
        elseif loose then
            hint=""
            active="Pick" subject=loose
        else
            hint=""
        end
    else
        -- First-session guide (playtest stage 5): route to the goal of the current step.
        local step=attr("Tutorial") or 99
        local pen=W.Pens:FindFirstChild(tostring(attr("Pen")))
        if step==6 and pen and pen:FindFirstChild("Mill") then
            hint=""
            guide(root,pen.Mill.Belt.Position)
        elseif step==7 and wasNear~="Shop" then
            hint=""
            guide(root,V(-39,2,17))
        elseif step==8 and wasNear~="Trails" then
            hint=""
            guide(root,V(39,2,17))
        elseif attr("Income")~="0" then
            local nextTier=C.Drills[attr("Drill")+1]
            hint=nextTier and (nextTier[1].." drill  •  $"..N.fmt(nextTier[3]).."  |  Train for speed") or "Seek a Starfall Egg!"
        else
            guide(root,V(1,2,-10))
        end
    end
    if Run:IsStudio() and pos.Z>=0 and not carry and not onBelt then
        local loose=nearest(W.Hatchlings,pos,9.7)
        if loose and loose:GetAttribute("StudioSpawn") then
            active="Pick" subject=loose
        end
    end
    updateRoute(pos,arrow.Visible and routeGoal or nil,dt)
    if not active and not carry and not onBelt and pos.Z>25 then
        local pet=nearest(W.Residents,pos,8)
        if pet and pet:GetAttribute("Owner")=="User_"..p.UserId then
            active="Pet"
            subject=tonumber(pet.Name:match("_(%d+)$"))
        end
    end
    U.hint.Text=(os.clock()<revealing or U.toast.Text~="") and "" or hint
    local touch=Input.PreferredInput==Enum.PreferredInput.Touch
    local pickTarget=active=="Pick" and subject or nearPet
    showPickup(not touch and not U.menu and not carry and pickTarget or nil,active=="Pick" and "E" or "Q")
    U.extra.Visible=touch and not U.menu and not carry and nearPet~=nil
    U.extraText.Text=pickupText(nearPet)
    U.action.Visible=active~=nil and not U.menu and not (active=="Pick" and not touch)
    U.runes.Visible=attr("Offer")~=nil and not carry
    if U.menu=="Runes" and not U.runes.Visible then U.close() end
    U.verb.Text=(Input.PreferredInput==Enum.PreferredInput.Touch and "" or "[E]  ")..(active=="Mine" and "Hold to drill" or active=="Pick" and pickupText(subject) or active=="Pet" and "Pet animal" or "Place animal")
    local target=active=="Mine" and subject or nil
    if target~=targeted then showHP(targeted,false) showHP(target,true) targeted=target end
    highlight.Adornee=typeof(subject)=="Instance" and subject or nil
    highlight.Enabled=highlight.Adornee~=nil and not U.menu
    if U.menu or active~="Mine" then held=false end
    if (held or U.auto and active=="Mine" and not U.menu) and os.clock()-lastShot>=.082 then
        lastShot=os.clock()
        signal:FireServer("Mine",subject)
    end
end
Run:BindToRenderStep("Expedition",Enum.RenderPriority.Camera.Value+1,frame)
