-- Live joins replicate in stages. Wait for the initial snapshot before indexing the map.
if not game:IsLoaded() then game.Loaded:Wait() end
local R=game.ReplicatedStorage
local Run=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local p=game.Players.LocalPlayer
local mouse=p:GetMouse()
local W=workspace:WaitForChild("Expedition")
local signal=R:WaitForChild("ExpeditionSignal")
local C=require(R:WaitForChild("Balance"))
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
local Festive=require(R:WaitForChild("FestiveClient"))
local Board=require(R:WaitForChild("ScheduleBoard"))
local HUD=require(R.HudStyle)
local V,hex=Vector3.new,Color3.fromHex
local held,active,subject,wasNear=false,nil,nil,false
local holder -- The finger or mouse button that started the hold.
local lastShot=0
local revealing=0
local nearPet
-- Compact pickup badge. The countdown lives on the pet.
-- Touch keeps the on-screen buttons because they are the tap targets.
local pickTag=Instance.new("BillboardGui")
pickTag.Name="PickupTag"
pickTag.Size=UDim2.fromOffset(42,42)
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
pickKey.FontFace=HUD.font
pickKey.TextSize=24
Instance.new("UICorner",pickKey).CornerRadius=UDim.new(.3,0)
local keyStroke=Instance.new("UIStroke",pickKey)
keyStroke.ApplyStrokeMode=Enum.ApplyStrokeMode.Border
keyStroke.Color=Color3.fromHex("2a1b3d")
keyStroke.Thickness=2.5
pickTag.Parent=p:WaitForChild("PlayerGui")
local pickModel,pickHeight
local function showPickup(model,keyName)
    if model~=pickModel then
        pickModel=model
        pickHeight=model and -math.min(2,model:GetExtentsSize().Y*.22) or 0
    end
    local host=model and (model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart"))
    pickTag.Adornee=host
    pickTag.Enabled=host~=nil
    if not host then return end
    pickTag.StudsOffsetWorldSpace=Vector3.new(0,pickHeight-(host.Position.Y-model:GetPivot().Position.Y),0)
    pickKey.Text=keyName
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
direction.FontFace=HUD.font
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
            -- Two short bars form an arrowhead that slides along the ribbon.
            local left=Instance.new("Part")
            left.Name="Flow"
            left.Size=V(.34,.16,1.25)
            left.Material=Enum.Material.Neon
            left.Color=hex("fff3a0")
            left.CanQuery=false
            left.CanCollide=false
            left.CanTouch=false
            left.CastShadow=false
            left.Anchored=true
            left.Transparency=1
            local right=left:Clone()
            right.Parent=left
            left.Parent=route
            light={left=left,right=right}
            lights[slot]=light
        end
        if nodes then
            light.fade=0
            if j>=first and j<first+total and (nodes[j+1]-nodes[j]).Magnitude<2.6 then
                local t=s/1.35-j+1
                local point=nodes[j]:Lerp(nodes[j+1],t)+V(0,.07,0)
                -- Blend the heading into the next segment so the arrow turns smoothly.
                local heading=(nodes[j+1]-nodes[j]):Lerp((nodes[j+2] or nodes[j+1]*2-nodes[j])-nodes[j+1],t)
                local cf=CFrame.lookAlong(point,heading.Magnitude>.01 and heading or V(0,0,-1))
                light.left.CFrame=cf*CFrame.new(-.36,0,.2)*CFrame.Angles(0,-.72,0)
                light.right.CFrame=cf*CFrame.new(.36,0,.2)*CFrame.Angles(0,.72,0)
                light.fade=math.clamp((s-progress-2)/3,0,1)*math.clamp((56-s+progress)/12,0,1)
                    *math.clamp((#nodes-j-1)/2,0,1)
            end
        end
        local alpha=(light.fade or 0)*opacity
        light.left.Transparency=1-alpha
        light.right.Transparency=1-alpha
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
-- routed keeps the ground ribbon independent of the screen arrow. The first-session guide marks its
-- goal in the world, so its screen arrow only helps while that goal is out of view.
local routed=false
local function guide(root,goal,marked)
    routeGoal=goal
    direction.Visible=not arrow.IsLoaded
    local cam=workspace.CurrentCamera
    local rel=goal-root.Position
    local x=rel:Dot(cam.CFrame.RightVector)
    local z=rel:Dot(cam.CFrame.LookVector)
    local angle=math.atan2(x,z)
    arrow.Rotation=math.deg(angle)
    arrow.Position=UDim2.fromScale(.5+math.sin(angle)*.15,.46-math.cos(angle)*.19)
    routed=rel.Magnitude>10 and not U.menu
    local _,seen=cam:WorldToViewportPoint(goal)
    arrow.Visible=routed and not (marked and seen)
end
local function nearest(folder,pos,limit)
    local result
    for _,m in folder:GetChildren() do
        if m:GetAttribute("Reserved") and m:GetAttribute("Reserved")~=p.UserId and m:GetAttribute("Release")>workspace:GetServerTimeNow() then continue end
        if (m:GetAttribute("Locked") or 0)>workspace:GetServerTimeNow() then continue end
        -- A personal egg can only be drilled by its owner.
        if (m:GetAttribute("OwnerId") or p.UserId)~=p.UserId then continue end
        -- Hatchlings measure on the ground and subtract their size reach (big pets pivot high up).
        local d=(m:GetPivot().Position-pos).Magnitude
        if folder==W.Hatchlings then d=((m:GetPivot().Position-pos)*V(1,0,1)).Magnitude-C.reach(m:GetAttribute("SizeId"),m:GetAttribute("Animal")) end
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
    if input.UserInputType==Enum.UserInputType.MouseButton1 or input.UserInputType==Enum.UserInputType.Touch then
        holder=input
        interact()
    end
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
    -- Lifting the movement or camera finger must not stop a drill held by another one.
    if key==holder or key.UserInputType==Enum.UserInputType.MouseButton1 or key.KeyCode==Enum.KeyCode.E or key.KeyCode==Enum.KeyCode.ButtonX then held=false end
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
    elseif event=="Meteor" then F.meteors(a)
    elseif event=="Message" then
        U.message(a)
        if b=="secured" or b=="upgrade" then F.chime(b) else F.sound(b) end
        if b=="secured" then F.secured() end
    elseif event=="Milestone" then U.milestone(C.Biomes[a],F.chime)
    elseif event=="Upgrade" then
        if a==p and (b=="Ranch" or b=="Mill") and U.menu~="Runes" then U.close() end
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
Festive.init(W)
Board.init(W)
function U.eventWarning() F.sound("slotRun",.12,1.1) end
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
-- Without a HUD shortcut, keep the automatic prompt queued while another window is open.
local pendingOffer
local function queueOffer()
    pendingOffer=attr("Offer") and os.clock()+1.3 or nil
end
p:GetAttributeChangedSignal("Offer"):Connect(queueOffer)
queueOffer()
-- Sample the standard controls after input and belt handling. Keep a separate
-- steering velocity so a solver impulse never becomes the next input speed.
do
    local horizontal=V(1,0,1)
    local cast=RaycastParams.new()
    cast.RespectCanCollide=true
    cast.IncludeInstances={W}
    cast.ExcludeInstances={W.Biomes.volcano.Terrain}
    -- Start inside the avatar so a sweep still sees a wall after physical contact.
    local body=V(1.4,1.6,1.4)
    local margin=.95
    local current,velocity,contact,flight=nil,V(),nil,nil
    local function steer(v,target,limit,dt)
        local delta=target-v
        local seconds=target.Magnitude<.01 and .085 or .135
        if target:Dot(v)<0 then seconds=.072 end
        local step=limit*dt/seconds
        if delta.Magnitude<=step then return target end
        return v+delta.Unit*step
    end
    local function slide(pos,v,dt)
        local touching
        for _=1,2 do
            if v.Magnitude<.01 then break end
            local hit=workspace:Blockcast(CFrame.new(pos),body,v*dt+v.Unit*margin,cast)
            if not hit or math.abs(hit.Normal.Y)>.5 then break end
            local n=(hit.Normal*horizontal).Unit
            local impact=-v:Dot(n)
            if impact<.01 then break end
            local gap=math.max(0,hit.Distance*impact/v.Magnitude-margin)
            local inward=math.min(impact,gap/dt)
            if gap<.06 then
                touching=n
                if impact>12 and (not contact or contact:Dot(n)<.9) then
                    inward=-math.min(7,impact*.12)
                end
            end
            v+=n*(impact-inward)
            if inward>0 then break end
        end
        contact=touching
        return v
    end
    local controlled,jumped,stateConnection,sweptTime
    Run:BindToRenderStep("ExpeditionSteering",Enum.RenderPriority.Last.Value,function(dt)
        controlled=nil
        local char=p.Character
        local h=char and char:FindFirstChildOfClass("Humanoid")
        local root=h and h.RootPart
        if not root or h.Health<=0 or dt<=0 then return end
        if current~=root then
            current,velocity,contact,flight,jumped=root,V(),nil,nil,false
            h:SetStateEnabled(Enum.HumanoidStateType.FallingDown,false)
            h:SetStateEnabled(Enum.HumanoidStateType.Ragdoll,false)
            if stateConnection then stateConnection:Disconnect() end
            stateConnection=h.StateChanged:Connect(function(_,state)
                if state==Enum.HumanoidStateType.Jumping then jumped=true end
                if state==Enum.HumanoidStateType.Landed or state==Enum.HumanoidStateType.Running then jumped=false end
            end)
        end
        local knock=root:GetAttribute("KnockUntil")
        local now=workspace:GetServerTimeNow()
        local grounded=h.FloorMaterial~=Enum.Material.Air
        if root:FindFirstChildOfClass("LinearVelocity") then
            velocity=V()
            return
        end
        if knock and now<knock and flight~=knock then
            -- Leave the entire launch and ballistic arc to the original impulse.
            if not grounded or now<knock-C.Fling.flight+C.Fling.push+.1 then
                velocity=V()
                return
            end
            flight=knock
        end
        if running or root.Anchored or h.Sit or h.WalkSpeed<=0 or p.GameplayPaused then
            velocity=V()
            return
        end
        local speed=h.WalkSpeed
        local requested=h:GetMoveVelocity()*horizontal
        velocity=steer(velocity,requested,speed,dt)
        if velocity.Magnitude>speed then velocity=velocity.Unit*speed end
        sweptTime=math.max(dt,1/60)
        velocity=slide(root.Position,velocity,sweptTime)
        -- The Humanoid samples its drive before PreSimulation. Send the filtered
        -- analog vector here and keep the original WalkSpeed for the UI and belt.
        h:Move(contact and velocity:Dot(requested)<0 and V() or velocity/speed,false)
        controlled=h
    end)
    Run.PreSimulation:Connect(function(dt)
        local h=controlled
        local root=h and h.RootPart
        if not root or dt<=0 or root:FindFirstChildOfClass("LinearVelocity") then return end
        -- Physics can consume more time than the last render on a stalled frame.
        if dt>sweptTime+.0001 then velocity=slide(root.Position,velocity,dt) end
        local grounded=h.FloorMaterial~=Enum.Material.Air
        local y=root.AssemblyLinearVelocity.Y
        if not jumped and not h.Jump and h:GetState()~=Enum.HumanoidStateType.Jumping then
            -- Match runway rise while grounded, and shed any leftover uphill
            -- impulse at a crest. A real jump keeps its normal ballistic arc.
            local z=root.Position.Z
            local floor=C.floorY(z)
            local rise=(C.floorY(z+velocity.Z*dt)-floor)/dt
            if grounded then
                y=rise
            elseif floor>0 and velocity.Z>0 then
                -- On a fast descent FloorMaterial can lag the next terrace.
                local hip=h.RigType==Enum.HumanoidRigType.R6 and 2 or h.HipHeight
                local gap=math.max(0,root.Position.Y-floor-hip-root.Size.Y*.5)
                y=math.clamp(y,rise-gap/dt,rise)
            else
                y=math.min(y,math.max(0,rise))
            end
        end
        root.AssemblyLinearVelocity=velocity+V(0,y,0)
    end)
    Run.PostSimulation:Connect(function()
        if not controlled then return end
        local root=controlled.RootPart
        if not root then return end
        local spin=root.AssemblyAngularVelocity
        if spin.Magnitude>12 or math.abs(spin.X)+math.abs(spin.Z)>.5 then
            root.AssemblyAngularVelocity=V(0,math.clamp(spin.Y,-12,12),0)
        end
    end)
end
local tags={}
local warnings={}
local function tagScale()
    local screen=workspace.CurrentCamera.ViewportSize
    return math.clamp(math.min(screen.X,screen.Y)/680,.62,1)
end
local function sizeTags()
    local factor=tagScale()
    for gui,original in tags do
        if gui.Parent then
            gui.Size=UDim2.new(original.X.Scale,original.X.Offset*factor,original.Y.Scale,original.Y.Offset*factor)
        else
            tags[gui]=nil
        end
    end
end
local function remember(gui)
    if gui:IsA("BillboardGui") and gui.Size.X.Offset>0 then
        if gui:IsDescendantOf(W.Guardians) then
            gui.AlwaysOnTop=false
            gui.MaxDistance=165
            gui.SizeOffset=Vector2.new(0,.5)
            warnings[gui]=gui.Parent.Parent
            return
        elseif gui.Name=="Info" and gui:IsDescendantOf(W.Fossils) then
            -- A small pixel floor keeps distant names legible as the stud portion recedes.
            gui.Size=UDim2.new(15,120,3.3,33)
            gui.SizeOffset=Vector2.new(0,.26)
            gui.Brightness=1.3
            local marker=gui.Parent
            gui.StudsOffsetWorldSpace=V(0,-.28*(marker.Position.Y-marker.Parent:GetPivot().Position.Y),0)
        end
        local size=gui.Size
        tags[gui]=size
        local factor=tagScale()
        gui.Size=UDim2.new(size.X.Scale,size.X.Offset*factor,size.Y.Scale,size.Y.Offset*factor)
    end
end
for _,gui in W:GetDescendants() do remember(gui) end
W.DescendantAdded:Connect(remember)
W.DescendantRemoving:Connect(function(gui) tags[gui]=nil warnings[gui]=nil end)
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(sizeTags)
-- Measure only visible geometry. The invisible marker and cubic gameplay bounds
-- can extend several studs beyond the actual ears or horns.
local function projectedTop(cameraFrame,cf,size)
    local box=cameraFrame:ToObjectSpace(cf)
    local half=size*.5
    local top=-math.huge
    for x=-1,1,2 do
        for y=-1,1,2 do
            for z=-1,1,2 do
                local corner=box*V(x*half.X,y*half.Y,z*half.Z)
                top=math.max(top,corner.Y/math.max(.01,-corner.Z))
            end
        end
    end
    return top
end
local function placeWarning(camera,gui,model,focal,headerWidth,headerBottom)
    local pivot=model:GetPivot().Position
    local view=camera.CFrame
    local center=view:PointToObjectSpace(pivot)
    local depth=-center.Z
    if depth<=0 or center.Magnitude>gui.MaxDistance then
        gui.Enabled=false
        return
    end
    local top=-math.huge
    for _,part in model:GetChildren() do
        if part:IsA("BasePart") and part.Transparency<1 then
            top=math.max(top,projectedTop(view,part.CFrame,part.Size))
        elseif part:IsA("Model") then
            top=math.max(top,projectedTop(view,part:GetBoundingBox()))
        end
    end
    local bounds=model.Bounds
    if top==-math.huge then top=projectedTop(view,bounds.CFrame,bounds.Size) end
    local height=bounds.Size.Y
    local rise=top*depth-center.Y+height*.105
    local anchor=pivot+view.UpVector*rise
    local point,inside=camera:WorldToViewportPoint(anchor)
    local screen=camera.ViewportSize
    local h=math.min(math.max(focal*height*.53/depth,44*tagScale()),screen.Y*.22)
    local limit=4
    if headerWidth and math.abs(point.X-screen.X*.5)<headerWidth+math.max(gui.Detail.TextBounds.X*.55,h) then
        limit=headerBottom
    end
    h=math.floor(math.min(h,point.Y-limit))
    gui.Enabled=inside and h>=36*tagScale()
    if not gui.Enabled then return end
    gui.StudsOffsetWorldSpace=anchor-gui.Parent.Position
    gui.Size=UDim2.fromOffset(h*4.4,h)
    return point-V(0,h*.5,0)
end
local function labelWidth(gui)
    return math.max(gui.Title.TextBounds.X,gui.Detail.TextBounds.X)+10
end
-- Egg captions sit above the art. Close to a tall egg they slide down, still in
-- front of it, instead of leaving the screen or meeting the biome header.
local function placeEggLabel(camera,gui,focal,headerWidth,headerBottom)
    local lift=gui:GetAttribute("Lift")
    if not lift or not gui.Parent then return end
    local base=gui.Parent.Position
    local point=camera:WorldToViewportPoint(base+V(0,lift,0))
    local drop=0
    local push=math.clamp(point.Z-5,0,gui:GetAttribute("Reach"))
    if point.Z>0 and point.Z<60 then
        -- The caption is drawn closer to the camera, so it covers more pixels.
        local depth=math.max(1,point.Z-push)
        local mid=camera.ViewportSize*.5
        local x=(point.X-mid.X)*point.Z/depth
        local y=mid.Y+(point.Y-mid.Y)*point.Z/depth
        local h=gui.Size.Y.Offset+gui.Size.Y.Scale*focal/depth
        local limit=6
        if headerWidth and math.abs(x)<headerWidth+math.max(labelWidth(gui)*.5,h) then limit=headerBottom+6 end
        local over=limit-(y-(gui:FindFirstChild("Luck") and .76 or .47)*h)
        if over>0 then drop=math.min(over*depth/focal,lift+base.Y-gui.Parent.Parent:GetPivot().Position.Y-2.5) end
    end
    local offset=V(0,lift-math.max(0,drop),0)
    if (gui.StudsOffsetWorldSpace-offset).Magnitude>.02 then gui.StudsOffsetWorldSpace=offset end
    if math.abs(gui.StudsOffset.Z-push)>.05 then gui.StudsOffset=V(0,0,push) end
end
-- Give the current target priority over more distant resource labels.
local nextLayout=0
local function layoutLabels()
    local camera=workspace.CurrentCamera
    local focal=camera.ViewportSize.Y/(2*math.tan(math.rad(camera.FieldOfView)*.5))
    local refresh=os.clock()>=nextLayout
    local taken=refresh and {} or nil
    local headerWidth,headerBottom=U.zoneBounds()
    if refresh and headerWidth then
        table.insert(taken,{point=V(camera.ViewportSize.X*.5,headerBottom*.5,0),w=headerWidth*2,h=headerBottom})
    end
    for gui,model in warnings do
        local point=placeWarning(camera,gui,model,focal,headerWidth,headerBottom)
        if point and refresh then
            table.insert(taken,{point=point,w=labelWidth(gui),h=gui.Size.Y.Offset})
        end
    end
    local target=typeof(subject)=="Instance" and subject.Parent==W.Fossils and subject:FindFirstChild("Marker")
    if target and target:FindFirstChild("Info") then placeEggLabel(camera,target.Info,focal,headerWidth,headerBottom) end
    if not refresh then return end
    nextLayout=os.clock()+.12
    local visible={}
    for gui in tags do
        if gui.Name~="Info" or not gui.Parent then continue end
        local marker=gui.Parent
        if gui:GetAttribute("Lift") and (camera.CFrame.Position-marker.Position).Magnitude<gui.MaxDistance+20 then
            placeEggLabel(camera,gui,focal,headerWidth,headerBottom)
        end
        local anchor=marker.Position+gui.StudsOffsetWorldSpace+camera.CFrame:VectorToWorldSpace(gui.StudsOffset)
        local point,inside=camera:WorldToViewportPoint(anchor)
        local distance=(camera.CFrame.Position-anchor).Magnitude
        local model=marker.Parent
        if not model then continue end
        if inside and distance<=gui.MaxDistance then
            local priority=distance
            local w,h=gui.Size.X.Offset,gui.Size.Y.Offset
            if model==subject then priority=-500
            elseif model:GetAttribute("Expires") then priority-=340
            elseif model:GetAttribute("LuckBoost") then priority-=160 end
            if model.Parent==W.Fossils then
                h+=gui.Size.Y.Scale*focal/point.Z
                w=math.max(labelWidth(gui),h*1.65)
                local luck=gui:FindFirstChild("Luck")
                local bar=gui.Bar.Visible
                if luck then w=math.max(w,luck.Multiplier.TextBounds.X+luck.Caption.TextBounds.X+h*.36+10) end
                if bar then w=math.max(w,h*2.5) end
                local above=luck and .76 or .45
                local below=bar and .21 or 0
                point-=V(0,(above-below)*.5*h,0)
                h*=(above+below)
            end
            table.insert(visible,{gui=gui,point=point,priority=priority,w=w,h=h})
        else
            gui.Enabled=false
        end
    end
    table.sort(visible,function(a,b) return a.priority<b.priority end)
    for text,point in F.hatchLabels do
        if text.Visible then
            local size=text.Parent.Size
            table.insert(taken,{point=point,w=size.X.Offset,h=size.Y.Offset})
        end
    end
    for _,item in visible do
        local free=true
        for _,previous in taken do
            local delta=item.point-previous.point
            if math.abs(delta.X)<(item.w+previous.w)*.5 and math.abs(delta.Y)<(item.h+previous.h)*.5+3 then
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
-- Full 35 seconds after the server unlocks the hatchling.
task.spawn(function()
    local folder=W:WaitForChild("Hatchlings")
    while true do
        local now=workspace:GetServerTimeNow()
        for _,m in folder:GetChildren() do
            local expires=m:GetAttribute("Expires")
            local marker=m:FindFirstChild("Marker")
            local info=marker and marker:FindFirstChild("Info")
            local timer=info and info:FindFirstChild("Time")
            if timer and expires then
                local left=math.clamp(math.ceil(expires-now),0,C.Lifetime)
                timer.Text="⏳ "..left.."s"
                timer.TextColor3=hex(left<=10 and "ff6157" or "37ceff")
            end
        end
        task.wait(.2)
    end
end)
-- Playtest stage 6: active treadmill bonus. Clicks/taps while running fill a charge bar (the server
-- counts and caps them); a full bar gives a timed training multiplier.
local K=require(R.UiKit)
local boostOuter,boostInner=K.pill(U.gui.HUD,UDim2.new(.5,0,1,-104),UDim2.fromOffset(310,44),HUD.navy)
boostOuter.AnchorPoint=Vector2.new(.5,1)
boostOuter.Visible=false
local boostFill=Instance.new("Frame",boostInner)
boostFill.BackgroundColor3=hex("45dfff")
boostFill.BorderSizePixel=0
boostFill.Size=UDim2.fromScale(0,1)
Instance.new("UICorner",boostFill).CornerRadius=UDim.new(1,0)
local boostText=K.text(boostInner,{Size=UDim2.fromScale(1,1),Text="",ZIndex=2})
boostText.FontFace=HUD.font
boostInner.UIStroke.Color=hex("44dbff")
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
    volcano={"ff922f",.47,3.8},
    jungle={"fff8a0",1.08,1.1}, valley={"ffbbfc",1.26,.55}, plush={"fff0bf",1.4,-.78},
    cursed={"fa4a55",.47,.76}, factory={"ff943a",.78,2.4}, celestial={"fff5a8",1.34,.38},
    savanna={"ffdc82",.85,.25}, frost={"edffff",.72,-2.1}, marble={"fff3cc",.94,-.66},
    neon={"30fff9",.76,1.88}, vault={"ffde46",1.14,-1.25},
}
local currentZone=0
local TS=game:GetService("TweenService")
local mix=C.ChaseMusic
-- Settings mutes the whole score. Ducking during a chase stays independent.
local score=Instance.new("SoundGroup")
score.Name="ExpeditionScore"
score.Parent=game.SoundService
function U.musicChanged(on) score.Volume=on and 1 or 0 end
local background=Instance.new("SoundGroup")
background.Name="ExpeditionBackground"
background.Parent=score
-- One map-wide track.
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
chase.SoundGroup=score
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
-- Restore the actual lighting settings when the player leaves Cursed Lands.
local function districtFog()
    local lighting=game:GetService("Lighting")
    local atmosphere=lighting:FindFirstChildOfClass("Atmosphere")
    local normal=atmosphere and {Density=atmosphere.Density,Haze=atmosphere.Haze,
        Color=atmosphere.Color,Decay=atmosphere.Decay}
    local grade=Instance.new("ColorCorrectionEffect")
    grade.Name="CursedDusk"
    grade.Parent=lighting
    local active=false
    return function(inside)
        if inside==active then return end
        active=inside
        local fade=TweenInfo.new(inside and 1.35 or 0,Enum.EasingStyle.Sine,Enum.EasingDirection.InOut)
        TS:Create(grade,fade,inside and {Brightness=-.055,Contrast=.09,Saturation=-.18,TintColor=hex("e1d3e8")}
            or {Brightness=0,Contrast=0,Saturation=0,TintColor=hex("ffffff")}):Play()
        if atmosphere then
            TS:Create(atmosphere,fade,inside and {Density=.485,Haze=2.88,Color=hex("aca0b9"),Decay=hex("653853")}
                or normal):Play()
        end
    end
end
local setFog=districtFog()
local heat=Instance.new("ColorCorrectionEffect")
heat.Name="CalderaSunset"
heat.TintColor=hex("ffb28e")
heat.Contrast=.09
heat.Saturation=.15
heat.Enabled=false
heat.Parent=game.Lighting
local function transition(index)
    if currentZone==index then return end
    currentZone=index
    local zone=C.Zones[index]
    heat.Enabled=zone~=nil and zone.id=="volcano"
    setFog(zone~=nil and zone.theme=="cursed")
    local style=zone and dustStyles[zone.id]
    air.Color=ColorSequence.new(hex(style and style[1] or "fff6b8"))
    air.Size=NumberSequence.new(style and style[2] or .15)
    air.Rate=heat.Enabled and 19 or style and (zone.theme=="frost" and 14 or 7) or 3
    air.EmissionDirection=style and style[3]<0 and Enum.NormalId.Bottom or Enum.NormalId.Top
    local drift=style and math.abs(style[3]) or .72
    air.Speed=NumberRange.new(drift*.6,drift*1.35)
    air.Acceleration=V(zone and zone.theme=="savanna" and 1.65 or .22,0,-.07)
    U.zone(index)
    if zone then
        F.sound("pluck",.066,zone.soundPitch)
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
        -- A cutscene may start mid-stride. Hand the lens over without the running offset.
        if lastFov and not F.zooming and math.abs(cam.FieldOfView-lastFov)<.01 then cam.FieldOfView-=fovOffset end
        lastFov=nil
        fovOffset=0
        F.runFov=0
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
    local view=workspace.CurrentCamera.CFrame.Position
    Festive.step(os.clock(),dt,view,U.reduced)
    Board.step(os.clock())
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
    transition(pos.Z<0 and C.zoneAt(pos.Z) or 0)
    U.pulse.Visible=pos.Z<0 and not attr("Carry")
    U.rune.Visible=pos.Z>=0 and not attr("Carry") and attr("Offer")~=nil
    local carry=attr("Carry")
    local home=W.Pens:FindFirstChild(tostring(attr("Pen")))
    local mill=home and home:FindFirstChild("Mill")
    local onBelt=training(h,root,mill and mill:FindFirstChild("Belt"),carry,dt)
    movement(root,h,onBelt,dt)
    local sign=home and home:FindFirstChild("Training")
    if sign and sign:FindFirstChild("Sign") then sign.Sign.Enabled=not onBelt end
    routeGoal,routed=nil,false
    for v,data in stripes do
        local base,z=data[1],data[2]
        if v.Parent and (base-pos).Magnitude<65 and (v.Parent.Parent==home and onBelt or v.Parent.Parent:GetAttribute("Running")) then v.Position=V(base.X,base.Y,z+(base.Z-z+os.clock()*9+5)%10-5) end
    end
    local near
    for key,name in {Shop="ShopPad",Trails="TrailPad"} do
        local pad=W:FindFirstChild(name)
        if pad and ((pos-pad.Position)*V(1,0,1)).Magnitude<6.7 then near=key end
    end
    if near and not wasNear and not carry and not U.menu then U.open(near,nil,near) end
    if U.stall and near~=U.stall then U.close() end
    wasNear=near
    arrow.Visible=false
    nearPet=nil
    active=nil
    subject=nil
    local guided=(attr("Tutorial") or 99)<=#C.Tutorial.steps
    local hint="Cross the red line • Find an egg!"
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
                    arrow.Visible,routed=false,false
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
        if attr("Income")~="0" then
            local nextTier=C.Drills[attr("Drill")+1]
            hint=nextTier and (nextTier[1].." drill  •  $"..N.fmt(nextTier[3]).."  |  Train for speed") or "Check the ×50 / ×100 egg timer!"
        else
            guide(root,V(1,2,-10))
        end
    end
    -- First-session guide: Tutorial finds the live goal of the step, this draws its caption and the way there.
    if guided then
        local aim=U.goal
        hint=aim and aim.caption or ""
        arrow.Visible,routed=false,false
        if aim and aim.pos then guide(root,aim.pos,true) end
    end
    if Run:IsStudio() and pos.Z>=0 and not carry and not onBelt then
        local loose=nearest(W.Hatchlings,pos,9.7)
        if loose and loose:GetAttribute("StudioSpawn") then
            active="Pick" subject=loose
        end
    end
    updateRoute(pos,routed and routeGoal or nil,dt)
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
    U.extraText.Text="Pick up"
    U.action.Visible=active~=nil and not U.menu and not (active=="Pick" and not touch)
    if U.menu=="Runes" and (not attr("Offer") or carry) then U.close() end
    if pendingOffer and os.clock()>=pendingOffer and not U.menu and not carry and rootIsSafe() then
        pendingOffer=nil
        U.open("Runes")
        F.sound("tap",.07,.91)
    end
    U.verb.Text=(Input.PreferredInput==Enum.PreferredInput.Touch and "" or "[E]  ")..(active=="Mine" and "Hold to drill" or active=="Pick" and "Pick up" or active=="Pet" and "Pet animal" or "Place animal")
    local target=active=="Mine" and subject or nil
    if target~=targeted then showHP(targeted,false) showHP(target,true) targeted=target end
    local target=typeof(subject)=="Instance" and F.outline(subject) or nil
    if highlight.Adornee~=target then highlight.Adornee=target end
    highlight.Enabled=highlight.Adornee~=nil and not U.menu
    if U.menu or active~="Mine" then held=false end
    if (held or U.auto and active=="Mine" and not U.menu) and os.clock()-lastShot>=.082 then
        lastShot=os.clock()
        signal:FireServer("Mine",subject)
    end
end
Run:BindToRenderStep("Expedition",Enum.RenderPriority.Camera.Value+1,frame)
