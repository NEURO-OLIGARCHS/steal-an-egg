-- First-session guide. The server owns the step (player attribute Tutorial, advanced by real actions in
-- Ranch tutorial()). This script only points: it finds the live goal of the step and marks it with a 3D
-- arrow and a soft spotlight, or with a glow on the HUD element. ExpeditionClient reads U.goal
-- {caption,pos} and draws the ground ribbon and the short caption. Nothing here blocks input.
-- Live joins replicate in stages. Wait for the initial snapshot before indexing the map.
if not game:IsLoaded() then game.Loaded:Wait() end
local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Run=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local Http=game:GetService("HttpService")
local p=game.Players.LocalPlayer
local C=require(R:WaitForChild("Balance"))
local N=require(R:WaitForChild("Amount"))
local K=require(R:WaitForChild("UiKit"))
local HUD=require(R.HudStyle)
local U=require(R:WaitForChild("Interface"))
local F=require(R:WaitForChild("Motion"))
local W=workspace:WaitForChild("Expedition")
local V,CF,hex=Vector3.new,CFrame.new,Color3.fromHex
local create=K.create
local steps=C.Tutorial.steps
local gold=hex("ffd53d")
local function attr(k) return p:GetAttribute(k) end
while attr("Tutorial")==nil or attr("Pen")==nil do task.wait(.2) end
local function rootPart()
    local char=p.Character
    return char and char:FindFirstChild("HumanoidRootPart")
end
local gui=create("ScreenGui",p.PlayerGui,{Name="Guide",ResetOnSpawn=false,DisplayOrder=6,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
gui.RootLocalizationTable=HUD.locale
local pen=W.Pens:WaitForChild(tostring(attr("Pen")))
local function guided() return attr("Tutorial")<=#steps end

-- Newcomers get one short camera settle over the first biome. It follows the runner, any input ends it.
local function settle()
    local cam=workspace.CurrentCamera
    local rate=1/2.4
    local function hurry() rate=6 end
    local conn=Input.InputBegan:Connect(hurry)
    local t=0
    cam.CameraType=Enum.CameraType.Scriptable
    while t<1 do
        t=math.min(1,t+Run.PreRender:Wait()*rate)
        local root=rootPart()
        if not root then break end
        if root.AssemblyLinearVelocity.Magnitude>6 then hurry() end
        local a=1-(1-t)^3
        local focus=root.Position+V(0,1.5,0)
        cam.CFrame=CFrame.lookAt(focus+V(0,30,24),focus+V(0,0,-44)):Lerp(CFrame.lookAt(focus+V(0,7.5,14.2),focus),a)
    end
    conn:Disconnect()
    cam.CameraType=Enum.CameraType.Custom
end

-- One chunky arrow pointing down: a gold body in front of a slightly larger dark plate.
local function buildArrow()
    local m=Instance.new("Model")
    m.Name="GuideArrow"
    local function piece(class,size,cf,color)
        local part=create(class,m,{Anchored=true,CanCollide=false,CanQuery=false,CanTouch=false,CastShadow=false,
            Material=Enum.Material.SmoothPlastic,TopSurface=Enum.SurfaceType.Smooth,BottomSurface=Enum.SurfaceType.Smooth,
            Size=size,CFrame=cf,Color=hex(color)})
        return part
    end
    for _,layer in {{0,.95,"ffcf2e"},{.17,.62,"a8430a"}} do
        local grow,depth,color=unpack(layer)
        local w,h=2.7+grow*3.4,1.5+grow*1.7
        local tip=-grow*1.15
        piece("Part",V(1.15+grow*2,1.5+grow,depth),CF(0,1.5+(1.5+grow)/2,0),color)
        -- A wedge has its right angle at the bottom back edge. Turn it to the top centre of the head.
        piece("WedgePart",V(depth,h,w/2),CFrame.fromMatrix(V(-w/4,tip+h/2,0),V(0,0,1),V(0,-1,0),V(1,0,0)),color)
        piece("WedgePart",V(depth,h,w/2),CFrame.fromMatrix(V(w/4,tip+h/2,0),V(0,0,-1),V(0,-1,0),V(-1,0,0)),color)
    end
    m.WorldPivot=CF()
    return m
end
-- Soft spotlight: a glow on the ground and a faint light shaft. Two static textures, no dynamic light.
local halo="rbxasset://textures/particles/forcefield_glow_main.dds"
local function buildSpot()
    local part=create("Part",nil,{Name="GuideSpot",Anchored=true,CanCollide=false,CanQuery=false,CanTouch=false,CastShadow=false,
        Transparency=1,Size=V(12,.1,12)})
    local floor=create("SurfaceGui",part,{Face=Enum.NormalId.Top,CanvasSize=Vector2.new(256,256),LightInfluence=0,Brightness=1.6,MaxDistance=260})
    local glow=create("ImageLabel",floor,{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.5),Size=UDim2.fromScale(1,1),
        BackgroundTransparency=1,Image=halo,ImageColor3=gold,ImageTransparency=.2})
    local a,b=Instance.new("Attachment",part),Instance.new("Attachment",part)
    b.Position=V(0,17,0)
    create("Beam",part,{Attachment0=a,Attachment1=b,FaceCamera=true,Width0=7,Width1=7,Segments=1,Texture=halo,TextureLength=1,
        TextureMode=Enum.TextureMode.Stretch,LightEmission=1,LightInfluence=0,Color=ColorSequence.new(gold),Transparency=NumberSequence.new(.55)})
    return part,glow
end

-- HUD glow: a rounded frame around the button, soft rings outside it and the same arrow beside it.
local ring=create("Frame",gui,{Name="Spotlight",BackgroundTransparency=1,AnchorPoint=Vector2.new(.5,.5),Visible=false})
K.corner(ring,18)
local ringScale=create("UIScale",ring,{})
K.stroke(ring,gold,4)
for i=1,5 do
    local soft=create("Frame",ring,{BackgroundTransparency=1,Size=UDim2.fromScale(1,1)})
    K.corner(soft,18)
    K.stroke(soft,gold,4+i*5).Transparency=.82
end
local pointer=create("ViewportFrame",gui,{Name="Pointer",BackgroundTransparency=1,AnchorPoint=Vector2.new(.5,.5),
    Size=UDim2.fromOffset(74,74),Ambient=hex("d8d0ff"),LightColor=hex("fff3d2"),LightDirection=V(-.4,-1,-.8),Visible=false})
do
    local model=buildArrow()
    model.Parent=pointer
    local cam=create("Camera",pointer,{FieldOfView=30,CFrame=CFrame.lookAt(V(0,1.5,8.2),V(0,1.5,0))})
    pointer.CurrentCamera=cam
end

-- Live goals. Each returns {pos,top,floor,model,gui,side,progress,step}: pos is the target of the ribbon, top the
-- height of the arrow, floor the height of the glow, model an outline, gui the HUD element to light up and
-- step the caption when it is not the current one.
local egg
local function eligible(m)
    local owner=m:GetAttribute("OwnerId")
    return m.Parent==W.Fossils and m:GetAttribute("Zone")==1 and (not owner or owner==p.UserId)
end
local function crack(pos)
    if not egg or not eligible(egg) then
        local best=math.huge
        egg=nil
        for _,m in W.Fossils:GetChildren() do
            if not eligible(m) then continue end
            -- The starter site waits right behind the red line with the lightest shell.
            local d=(m:GetPivot().Position-pos).Magnitude-(m:GetAttribute("Starter") and 200 or 0)+(m:GetAttribute("Special") and 90 or 0)
            if d<best then egg,best=m,d end
        end
    end
    if not egg then return {step="Crack",pos=V(0,2,-C.FirstDepth),top=9} end
    local at=egg:GetPivot().Position
    local marker=egg:FindFirstChild("Marker")
    local info=marker and marker:FindFirstChild("Info")
    -- Lift is the caption height Motion gives this egg. The arrow floats above the caption.
    return {step="Crack",pos=at,top=(marker and marker.Position.Y or at.Y+7)+(info and info:GetAttribute("Lift") or 0)+3.6}
end
local function hatchling(pos)
    local folder=W:FindFirstChild("Hatchlings")
    local now=workspace:GetServerTimeNow()
    local found,best=nil,220
    for _,m in folder and folder:GetChildren() or {} do
        local own=m:GetAttribute("Reserved")==p.UserId
        if not own and m:GetAttribute("Reserved") and (m:GetAttribute("Release") or 0)>now then continue end
        local d=(m:GetPivot().Position-pos).Magnitude-(own and 400 or 0)
        if d<best then found,best=m,d end
    end
    return found
end
local function saving(price)
    return {step="Earn",gui=U.wallet:FindFirstChild("Cash"),side="right",progress=math.clamp(N.ratio(attr("Cash") or "0",price),0,1)}
end
local function place()
    if attr("Carry") then return {step="Place",pos=pen.Lawn.Position+V(0,0,-9),top=8,floor=pen.Lawn.Position.Y+.4} end
    local dock=U.gui.HUD:FindFirstChild("Hotbar")
    local slot=dock and dock:FindFirstChild("Slot1")
    if slot and attr("Bag")~="[]" then return {step="Place",gui=slot} end
end
local goals={Crack=crack}
function goals.Pick(pos)
    local m=hatchling(pos)
    if m then
        local marker=m:FindFirstChild("Marker")
        local at=m:GetPivot().Position
        return {pos=at,top=(marker and marker.Position.Y or at.Y+4)+3,model=m}
    end
    -- The shell just broke. Stay quiet until the animal lands.
    if U.cracked and os.clock()<U.cracked.till then return {pos=U.cracked.pos,quiet=true} end
    return crack(pos)
end
function goals.Run(pos) return {step="Run",pos=V(math.clamp(pos.X,-66,66),2,6),top=8} end
function goals.Place(pos) return place() or crack(pos) end
function goals.Earn() return saving(C.cost("Mill",1)) end
function goals.Mill(pos)
    if N.less(attr("Cash") or "0",C.cost("Mill",1)) then return saving(C.cost("Mill",1)) end
    local board=pen:FindFirstChild("MillBoard")
    if not board then return {} end
    local front=board.CFrame.LookVector*((pos-board.Position):Dot(board.CFrame.LookVector)<0 and -6 or 6)
    return {pos=(board.Position+front)*V(1,0,1)+V(0,1,0),at=board.Position,top=9.6,model=board}
end
function goals.Train()
    local mill=pen:FindFirstChild("Mill")
    local belt=mill and mill:FindFirstChild("Belt")
    if attr("Training") or not belt then return {} end
    return {pos=belt.Position,top=9.5,floor=belt.Position.Y+belt.Size.Y/2+.1}
end
function goals.Drill()
    local price=C.cost("Drill",math.min(#C.Drills,(attr("Drill") or 1)+1))
    if N.less(attr("Cash") or "0",price) then return saving(price) end
    if U.menu=="Shop" and U.nextBuy and U.nextBuy.Parent then return {gui=U.nextBuy} end
    return {pos=W.ShopPad.Position,top=8}
end
function goals.Go()
    local z=-C.entry(2)-12
    return {pos=V(0,C.floorY(z)+1,z),top=11}
end
local captions={}
for _,row in steps do captions[row[1]]=row[2] end
local function resolve(pos)
    local key=steps[attr("Tutorial")][1]
    local goal
    if attr("Danger") then key="Run" goal=goals.Run(pos)
    elseif attr("Carry") and pos.Z>=0 and key~="Crack" and key~="Pick" and key~="Run"
        and #Http:JSONDecode(attr("Owned") or "[]")<C.RanchSlots[attr("Ranch")] then key="Place" goal=place()
    else goal=goals[key](pos) end
    goal.caption=goal.quiet and "" or captions[goal.step or key] or ""
    return goal
end

-- Drives every marker while the guide runs. Goals refresh a few times a second, motion every frame.
local function run()
    local arrow=buildArrow()
    local spot,glow=buildSpot()
    local outline=create("Highlight",nil,{Name="GuideOutline",FillColor=gold,OutlineColor=hex("fff3b0"),FillTransparency=.82,
        DepthMode=Enum.HighlightDepthMode.Occluded,Enabled=false})
    outline.Parent=workspace
    local goal,nextGoal,current,born={},0,nil,0
    local scale=1
    local conn
    conn=Run.PreRender:Connect(function(dt)
        local now=os.clock()
        local root=rootPart()
        if not guided() then
            conn:Disconnect()
            for _,v in {arrow,spot,outline,ring,pointer} do v:Destroy() end
            U.goal=nil
            U.guideHint(false)
            F.chime("milestone")
            U.message("You're ready!")
            return
        end
        if root and now>=nextGoal then
            nextGoal=now+.12
            goal=resolve(root.Position)
            U.goal=goal
            U.guideHint(true,goal.progress)
        end
        local calm=U.reduced
        -- World marker.
        local pos=goal.pos
        local shown=root~=nil and pos~=nil and not goal.quiet and not U.menu
        if shown then
            local at=goal.at or pos
            local far=((pos-root.Position)*V(1,0,1)).Magnitude
            shown=goal.model~=nil or goal.step=="Crack" or far>7
            local target=V(at.X,goal.top,at.Z)
            if not current or (current-target).Magnitude>45 then current,born=target,now end
            current=current:Lerp(target,1-math.exp(-11*dt))
            -- Keep the arrow readable from a distance, and let it pop in.
            local want=math.clamp((workspace.CurrentCamera.CFrame.Position-current).Magnitude/42,.85,2.6)
                *TS:GetValue(math.clamp((now-born)/.3,.05,1),Enum.EasingStyle.Back,Enum.EasingDirection.Out)
            if math.abs(want-scale)>.03 then scale=math.max(.05,want) arrow:ScaleTo(scale) end
            local bob=calm and 0 or (.5+.5*math.sin(now*4.2))^1.6*1.5
            arrow:PivotTo(CF(current+V(0,bob*scale,0))*CFrame.Angles(0,calm and 0 or now*1.7,0))
            spot.CFrame=CF(current.X,goal.floor or C.floorY(math.min(0,at.Z))+.3,current.Z)
            local pulse=calm and .9 or .86+.14*math.sin(now*3)
            glow.Size=UDim2.fromScale(pulse,pulse)
        else current=nil end
        arrow.Parent=shown and workspace or nil
        spot.Parent=shown and workspace or nil
        -- ExpeditionClient outlines a target within reach by itself.
        local host=shown and goal.model
        if host and host:IsA("Model") and (host:GetPivot().Position-root.Position).Magnitude<11 then host=nil end
        outline.Adornee=host or nil
        outline.Enabled=host~=nil and host~=false
        if outline.Enabled and not calm then outline.FillTransparency=.8+.14*math.sin(now*4) end
        -- HUD marker.
        local target=goal.gui
        if U.menu=="Shop" and (not target or target~=U.nextBuy) then
            -- Nothing left to do in here.
            local window=U.gui:FindFirstChild("Menu")
            target=window and window:FindFirstChild("Close",true)
        end
        local lit=target~=nil and target.Parent~=nil and target:IsDescendantOf(gui.Parent) and (U.menu==nil or U.menu=="Shop")
        ring.Visible,pointer.Visible=lit,lit
        if not lit then return end
        local size=target.AbsoluteSize
        local at=target.AbsolutePosition-gui.AbsolutePosition+size*.5
        ring.Position=UDim2.fromOffset(at.X,at.Y)
        ring.Size=UDim2.fromOffset(size.X+10,size.Y+10)
        ringScale.Scale=calm and 1 or 1.02+.025*math.sin(now*5)
        local reach=43+(calm and 0 or 9*(.5+.5*math.sin(now*5)))
        if goal.side=="right" then
            pointer.Rotation=90
            pointer.Position=UDim2.fromOffset(at.X+size.X*.5+reach,at.Y)
        else
            local above=at.Y-size.Y*.5>96
            pointer.Rotation=above and 0 or 180
            pointer.Position=UDim2.fromOffset(at.X,at.Y+(size.Y*.5+reach)*(above and -1 or 1))
        end
    end)
end

-- Quiet "can afford" badges above the player's own upgrade signs. Drills and trails use the unlock card
-- (U.unlock) instead, once per item per session. Both wait until the guide is done.
local function badge(adornee,offset)
    local b=create("BillboardGui",gui,{Adornee=adornee,Size=UDim2.fromOffset(46,46),StudsOffset=offset,AlwaysOnTop=true,
        LightInfluence=0,MaxDistance=140,Enabled=false})
    local disc=create("Frame",b,{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.5),Size=UDim2.fromScale(.9,.9),
        BackgroundColor3=hex("ffd23f"),BorderSizePixel=0})
    K.corner(disc,999)
    K.stroke(disc,K.ink,3)
    local text=K.text(disc,{Size=UDim2.fromScale(1,1),Text="!",TextColor3=K.ink})
    text.FontFace=HUD.font
    text.UIStroke.Enabled=false
    TS:Create(disc,TweenInfo.new(.6,Enum.EasingStyle.Sine,Enum.EasingDirection.InOut,-1,true),{Position=UDim2.fromScale(.5,.38)}):Play()
    return b
end
local badges={
    Mill={badge(pen:WaitForChild("MillBoard"),V(0,4.4,0)),function()
        local m=attr("Mill")
        return m<#C.Economy and C.cost("Mill",m+1)
    end},
    Ranch={badge(pen:WaitForChild("RanchBoard"),V(0,4.4,0)),function()
        local r=attr("Ranch")
        return r<#C.RanchSlots and C.cost("Ranch",r+1)
    end},
}
local unlocked={}
local function offerUnlocks(cash)
    for _,kind in {"Drill","Trail"} do
        local index=kind=="Drill" and attr("Drill")+1 or attr("Trails")+1
        local list=kind=="Drill" and C.Drills or C.Trails
        local owned=kind=="Drill" and (attr("DrillSet") or ""):find('"'..index..'"') ~= nil
        if list[index] and not owned and not unlocked[kind..index] and not N.less(cash,C.cost(kind,index)) then
            unlocked[kind..index]=true
            U.unlock(kind,index)
            return
        end
    end
end
task.spawn(function()
    while true do
        local cash=attr("Cash") or "0"
        local busy=attr("Danger") or U.menu or guided()
        -- The card covers the view, so it waits until the player is back on the plaza.
        local char=p.Character
        local root=char and char:FindFirstChild("HumanoidRootPart")
        if not busy and root and root.Position.Z>2 then offerUnlocks(cash) end
        for _,row in badges do
            local price=row[2]()
            row[1].Enabled=not busy and price~=nil and price~=false and not N.less(cash,price)
        end
        task.wait(.5)
    end
end)

if guided() then
    if attr("Tutorial")==1 then
        while not rootPart() do task.wait() end
        settle()
    end
    run()
else
    ring:Destroy()
    pointer:Destroy()
end
