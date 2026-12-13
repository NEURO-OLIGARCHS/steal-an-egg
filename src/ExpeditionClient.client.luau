local R=game.ReplicatedStorage
local Run=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local p=game.Players.LocalPlayer
local mouse=p:GetMouse()
local W=workspace:WaitForChild("Expedition")
local signal=R:WaitForChild("ExpeditionSignal")
local C=require(R:WaitForChild("Balance"))
local U=require(R:WaitForChild("Interface"))
local F=require(R:WaitForChild("Motion"))
local V,hex=Vector3.new,Color3.fromHex
local held,active,subject,wasNear=false,nil,nil,false
local lastShot=0
local revealing=0
local hatchId,nearPet
U.secondary=function()
    if U.menu then return end
    if hatchId and workspace:GetServerTimeNow()<hatchId then
        signal:FireServer("Hasten",hatchId)
    elseif nearPet then signal:FireServer("Pick",nearPet) end
end
-- A raised starting view keeps the first excavation clear of the avatar.
task.spawn(function()
    local char=p.Character or p.CharacterAdded:Wait()
    local root=char:WaitForChild("HumanoidRootPart")
    Run.RenderStepped:Wait()
    if not root.Parent then return end
    local cam=workspace.CurrentCamera
    local focus=root.Position+V(0,1.5,0)
    cam.CFrame=CFrame.lookAt(focus+V(0,7.5,14.2),focus)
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
local function guide(root,goal)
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
        local d=(m:GetPivot().Position-pos).Magnitude
        if d<limit then result=m limit=d end
    end
    return result
end
local function interact()
    if U.menu then return end
    if active=="Mine" then held=true
    elseif active then signal:FireServer(active,subject) end
end
U.action.InputBegan:Connect(function(input)
    if input.UserInputType==Enum.UserInputType.MouseButton1 or input.UserInputType==Enum.UserInputType.Touch then interact() end
end)
U.action.Activated:Connect(function() held=false end)
Input.InputBegan:Connect(function(key,consumed)
    if consumed then return end
    if key.KeyCode==Enum.KeyCode.Q or key.KeyCode==Enum.KeyCode.ButtonY then U.secondary() return end
    if key.KeyCode==Enum.KeyCode.E or key.KeyCode==Enum.KeyCode.ButtonX then interact()
    elseif key.UserInputType==Enum.UserInputType.MouseButton1 then
        if active=="Mine" then held=true end
    elseif key.KeyCode.Value>=Enum.KeyCode.One.Value and key.KeyCode.Value<=Enum.KeyCode.Nine.Value then U.select(key.KeyCode.Value-Enum.KeyCode.One.Value) end
end)
Input.InputEnded:Connect(function(key)
    if key.UserInputType==Enum.UserInputType.MouseButton1 or key.UserInputType==Enum.UserInputType.Touch or key.KeyCode==Enum.KeyCode.E or key.KeyCode==Enum.KeyCode.ButtonX then held=false end
end)
Input.WindowFocusReleased:Connect(function() held=false end)
signal.OnClientEvent:Connect(function(event,a,b,...)
    if event=="Discovery" then U.discover(a)
    elseif event=="Pet" then F.pet(a,b)
    elseif event=="Bounce" and a==p then
        U.message("Bounced! Recover your animal")
    elseif event=="Hasten" then
        F.hasten(a,b)
        if hatchId==a then hatchId=nil revealing=os.clock()+.18 end
    elseif event=="Hit" then
        local _,hp,_,_,_,duration=...
        if a==p and hp=="0" then hatchId=select(10,...) revealing=os.clock()+duration+.25 end
        F.hit(a,b,...)
    elseif event=="Message" then U.message(a) F.sound(b)
    elseif event=="Upgrade" then
        if a==p and (b=="Ranch" or b=="Mill") then U.close() end
        F.upgrade(a,b,...)
    elseif event=="Gain" then F.gain(a,b)
    elseif event=="Alert" or event=="Caught" then
        F.alert(a,event=="Caught")
        if b==p then U.close() held=false F.sound("alert",.29) end
    end
end)
local function attr(k) return p:GetAttribute(k) end
local runTrack
local function training(h,yes)
    if runTrack and (not yes or not runTrack.IsPlaying) then runTrack:Stop() runTrack=nil end
    if yes and not runTrack then
        local animator=h:FindFirstChildOfClass("Animator")
        if not animator then return end
        local anim=Instance.new("Animation")
        anim.AnimationId=h.RigType==Enum.HumanoidRigType.R15 and "rbxassetid://507767714" or "rbxassetid://180426354"
        runTrack=animator:LoadAnimation(anim)
        runTrack.Priority=Enum.AnimationPriority.Action
        runTrack.Looped=true
        runTrack:Play(.2,1,1.4)
    end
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
            if pending and not U.menu and not attr("Carry") and attr("Offer") and rootIsSafe() then U.open("Runes") F.sound("sparkle") end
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
for _,pen in W.Pens:GetChildren() do
    local mill=pen:FindFirstChild("Mill")
    if not mill then continue end
    for _,v in mill:GetChildren() do
        if v.Name=="Stripe" then stripes[v]={v.Position,mill.Belt.Position.Z} end
    end
end
local currentZone=0
local lighting=game.Lighting
local TS=game:GetService("TweenService")
local ambience
local function transition(index)
    if currentZone==index then return end
    currentZone=index
    local zone=C.Zones[index]
    local style=zone and zone.lighting or {hour=13.7,density=.19,tint="ffffff"}
    local info=TweenInfo.new(.82)
    if ambience then
        TS:Create(ambience,info,{Volume=0}):Play()
        game:GetService("Debris"):AddItem(ambience,1)
        ambience=nil
    end
    if zone and zone.ambience then
        ambience=Instance.new("Sound")
        ambience.Name="BiomeAmbience"
        ambience.SoundId="rbxassetid://"..zone.ambience
        ambience.Volume=0
        ambience.Looped=true
        ambience.Parent=game.SoundService
        ambience:Play()
        TS:Create(ambience,info,{Volume=.052}):Play()
    end
    TS:Create(lighting,info,{ClockTime=style.hour}):Play()
    TS:Create(lighting:FindFirstChildOfClass("ColorCorrectionEffect"),info,{TintColor=hex(style.tint)}):Play()
    TS:Create(lighting:FindFirstChildOfClass("Atmosphere"),info,{Density=style.density}):Play()
    if zone then
        U.message(zone.name.."  •  "..N.fmt(zone.recommended).." Speed")
        F.sound("hatch",.115,zone.soundPitch)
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
local function frame(dt)
    F.reduced=U.reduced
    F.step(dt)
    layoutLabels()
    local char=p.Character
    local root=char and char:FindFirstChild("HumanoidRootPart")
    local h=char and char:FindFirstChildOfClass("Humanoid")
    if not root or not h or not attr("Tier") then return end
    local pos=root.Position
    transition(pos.Z<0 and math.clamp(1+math.floor(-pos.Z/C.Depth),1,#C.Zones) or 0)
    U.pulse.Visible=pos.Z<0 and not attr("Carry")
    local carry=attr("Carry")
    local onBelt=attr("Training")
    training(h,onBelt~=nil)
    local home=W.Pens:FindFirstChild(tostring(attr("Pen")))
    local sign=home and home:FindFirstChild("Training")
    if sign and sign:FindFirstChild("Sign") then sign.Sign.Enabled=not onBelt end
    if onBelt and home and home:FindFirstChild("Mill") then
        h:Move(Vector3.zero,false)
        local belt=home.Mill.Belt.Position
        local aim=V(belt.X,pos.Y,belt.Z)
        root.CFrame=root.CFrame:Lerp(CFrame.lookAt(aim,aim-V(0,0,1)),math.min(1,dt*11))
    end
    for v,data in stripes do
        local base,z=data[1],data[2]
        if v.Parent and (base-pos).Magnitude<65 then v.Position=V(base.X,base.Y,z+(base.Z-z+os.clock()*5+4)%8-4) end
    end
    local near=(pos-V(-39,2,17)).Magnitude<6.7 and "Shop" or (pos-V(39,2,17)).Magnitude<6.7 and "Trails"
    if near and not wasNear and not carry and not U.menu then U.open(near) end
    if U.menu and pos.Z<0 then U.close() end
    wasNear=near
    arrow.Visible=false
    nearPet=nil
    active=nil
    subject=nil
    local hint="Cross the red line • Find a fossil!"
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
                if (pos-gate.Position).Magnitude<11.8 then active="Place" subject=attr("Selected") end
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
            hint=nextTier and (nextTier[1].." drill  •  $"..N.fmt(nextTier[3]).."  |  Train for speed") or "Seek a Starfall Egg!"
        else
            guide(root,V(1,2,-10))
        end
    end
    if not active and not carry and not onBelt and pos.Z>25 then
        local pet=nearest(W.Residents,pos,8)
        if pet and pet:GetAttribute("Owner")=="User_"..p.UserId then
            active="Pet"
            subject=tonumber(pet.Name:match("_(%d+)$"))
        end
    end
    U.hint.Text=(os.clock()<revealing or U.toast.Text~="") and "" or hint
    if hatchId and workspace:GetServerTimeNow()>=hatchId then hatchId=nil end
    U.extra.Visible=not U.menu and not carry and (hatchId~=nil or nearPet~=nil)
    U.extraText.Text=(Input.PreferredInput==Enum.PreferredInput.Touch and "" or "[Q]  ")..(hatchId and "Hatch faster!" or "Pick up")
    U.action.Visible=active~=nil and not U.menu
    U.runes.Visible=attr("Offer")~=nil and not carry and pos.Z>0
    if U.menu=="Runes" and not U.runes.Visible then U.close() end
    U.verb.Text=(Input.PreferredInput==Enum.PreferredInput.Touch and "" or "[E]  ")..(active=="Mine" and "Hold to drill" or active=="Pick" and "Pick up" or active=="Pet" and "Pet animal" or "Place animal")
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
Input.JumpRequest:Connect(function()
    if attr("Training") then signal:FireServer("LeaveBelt") end
end)
Run:BindToRenderStep("Expedition",Enum.RenderPriority.Camera.Value+1,frame)