-- Playtest stage 5: first-session guide on the client. The server owns the step (player attribute
-- Tutorial, advanced by real actions in Ranch tutorial()); this script only presents it: a skippable
-- intro flyover for brand-new players, a step card, one-time explanations and quiet "can afford" badges.
-- Live joins replicate in stages. Wait for the initial snapshot before indexing the map.
if not game:IsLoaded() then game.Loaded:Wait() end
local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Input=game:GetService("UserInputService")
local p=game.Players.LocalPlayer
local signal=R:WaitForChild("ExpeditionSignal")
local C=require(R:WaitForChild("Balance"))
local N=require(R:WaitForChild("Amount"))
local K=require(R:WaitForChild("UiKit"))
local S=require(R:WaitForChild("Specimens"))
local HUD=require(R.HudStyle)
local U=require(R:WaitForChild("Interface"))
local W=workspace:WaitForChild("Expedition")
local V,CF,hex=Vector3.new,CFrame.new,Color3.fromHex
local create=K.create
local T=C.Tutorial
local steps=#T.steps
local function attr(k) return p:GetAttribute(k) end
while attr("Tutorial")==nil or attr("Pen")==nil do task.wait(.2) end
local gui=create("ScreenGui",p.PlayerGui,{Name="Guide",ResetOnSpawn=false,DisplayOrder=6,ScreenInsets=Enum.ScreenInsets.None,
    ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
gui.RootLocalizationTable=HUD.locale
local function text(parent,props)
    local stroke=props.stroke
    props.stroke=nil
    local t=K.text(parent,props)
    t.FontFace=HUD.font
    t.UIStroke.Color=HUD.ink
    if stroke then t.UIStroke.Thickness=stroke t.UIStroke.Enabled=stroke>0 end
    return t
end
local function tween(obj,t,goal,style)
    local tw=TS:Create(obj,TweenInfo.new(t,style or Enum.EasingStyle.Quad,Enum.EasingDirection.Out),goal)
    tw:Play()
    return tw
end

-- Intro flyover: biomes, a guardian, then down to the player's own ranch. Any click or key skips it.
local function intro()
    local cam=workspace.CurrentCamera
    local pen=W.Pens:WaitForChild(tostring(attr("Pen")))
    local gate=pen:WaitForChild("Gate").Position
    -- The second guardian patrols, so its shot follows the live position instead of the post.
    local star=W.Guardians:FindFirstChild("2")
    local function spot()
        local pose=star and star:GetAttribute("BasePose")
        return pose and V(pose.X,0,pose.Z) or S.guardPost(2)
    end
    local post=spot()
    local spawn=gate+V(0,3.4,-9)
    local dir=(V(0,0,-30)-spawn)*V(1,0,1)
    dir=dir.Magnitude>1 and dir.Unit or V(0,0,-1)
    local finish=CFrame.lookAt(spawn+V(0,9,0)-dir*14.2,spawn+V(0,1.5,0))
    task.spawn(function() pcall(function() p:RequestStreamAroundAsync(post,4) end) end)
    local layer=create("Frame",gui,{Size=UDim2.fromScale(1,1),BackgroundTransparency=1,ZIndex=20})
    local bars={}
    for i,anchor in {0,1} do
        bars[i]=create("Frame",layer,{AnchorPoint=Vector2.new(0,anchor),Position=UDim2.fromScale(0,anchor),
            Size=UDim2.fromScale(1,0),BackgroundColor3=hex("0d0a18"),BorderSizePixel=0,ZIndex=21})
        tween(bars[i],.45,{Size=UDim2.fromScale(1,.11)})
    end
    local title=text(layer,{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.2),Size=UDim2.fromScale(.6,.1),
        Text="STEAL AN EGG",TextColor3=hex("ffe35b"),TextTransparency=1,ZIndex=22,stroke=4})
    local line=text(layer,{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.29),Size=UDim2.fromScale(.7,.05),
        Text="Crack eggs  •  Outrun guardians  •  Grow your ranch",TextTransparency=1,ZIndex=22})
    local skip=text(layer,{AnchorPoint=Vector2.new(1,1),Position=UDim2.fromScale(.95,.975),Size=UDim2.fromScale(.3,.04),
        Text=Input.PreferredInput==Enum.PreferredInput.Touch and "Tap to skip" or "Click or press any key to skip",TextTransparency=.35,TextXAlignment=Enum.TextXAlignment.Right,ZIndex=22})
    for _,t in {title,line} do tween(t,.6,{TextTransparency=0}) end
    U.gui.Enabled=false
    cam.CameraType=Enum.CameraType.Scriptable
    local skipped=false
    local conn=Input.InputBegan:Connect(function(io)
        local t=io.UserInputType
        if t==Enum.UserInputType.Keyboard or t==Enum.UserInputType.MouseButton1 or t==Enum.UserInputType.Touch
            or t==Enum.UserInputType.Gamepad1 then skipped=true end
    end)
    local shots={
        {CF(V(0,70,40),V(0,0,-260)),CF(V(0,52,-70),V(0,0,-380)),2.6},
        {CF(post+V(26,15,26),post+V(0,6,0)),CF(post+V(-24,11,24),post+V(0,6,0)),2.4,true},
        -- Sweep down over the ranch into the start view (behind the spawn, facing the biomes) so the cut is seamless.
        {CF(gate+V(0,46,58),gate+V(0,0,-30)),finish,2.2},
    }
    for _,shot in shots do
        if skipped then break end
        local drift=shot[4] and spot()-post or V()
        cam.CFrame=shot[1]+drift
        local start=os.clock()
        while not skipped and os.clock()-start<shot[3] do
            local a=(os.clock()-start)/shot[3]
            a=a*a*(3-2*a)
            if shot[4] then drift=drift:Lerp(spot()-post,.12) end
            cam.CFrame=shot[1]:Lerp(shot[2],a)+drift
            task.wait()
        end
    end
    conn:Disconnect()
    for i in bars do tween(bars[i],.3,{Size=UDim2.fromScale(1,0)}) end
    for _,t in {title,line,skip} do tween(t,.25,{TextTransparency=1}) end
    cam.CameraType=Enum.CameraType.Custom
    -- Same framing as the game's start view: behind the player, facing the biome entrance.
    cam.CFrame=finish
    U.gui.Enabled=true
    task.delay(.35,function() layer:Destroy() end)
end

-- The guide shares the HUD scale and stays clear of the right-hand menu.
local card,inner=K.pill(U.gui.HUD,UDim2.new(1,-16-U.gear,0,11),UDim2.fromOffset(319,86),HUD.navy)
card.Name="GuideCard"
HUD.pattern(inner,16).ImageTransparency=.93
HUD.image(inner,HUD.icons.Star,UDim2.fromOffset(5,6),42,-14)
card.AnchorPoint=Vector2.new(1,0)
card.Visible=false
local cardCorner=card:FindFirstChildOfClass("UICorner")
if cardCorner then cardCorner.CornerRadius=UDim.new(0,18) end
local innerCorner=inner:FindFirstChildOfClass("UICorner")
if innerCorner then innerCorner.CornerRadius=UDim.new(0,15) end
inner.UIStroke.Color=hex("ffd24a")
local stepLabel=text(inner,{Position=UDim2.fromOffset(30,5),Size=UDim2.new(1,-40,0,18),Text="",TextColor3=hex("ffd24a"),
    TextXAlignment=Enum.TextXAlignment.Left})
local stepText=text(inner,{Position=UDim2.fromOffset(14,26),Size=UDim2.new(1,-26,0,38),Text="",TextWrapped=true,
    TextXAlignment=Enum.TextXAlignment.Left,TextYAlignment=Enum.TextYAlignment.Top})
local barBack=create("Frame",inner,{Position=UDim2.new(0,12,1,-12),Size=UDim2.new(1,-24,0,6),BackgroundColor3=K.ink,BorderSizePixel=0})
K.corner(barBack,3)
local barFill=create("Frame",barBack,{Size=UDim2.fromScale(0,1),BackgroundColor3=K.active,BorderSizePixel=0})
K.corner(barFill,3)
-- The shared HUD scale leaves this text too small on short phone screens.
local function cardScale() return U.phone and 1.28 or 1 end
local pop=create("UIScale",card,{Scale=cardScale()})
local shown=attr("Tutorial")
local completeUntil=0
local ready=false -- set after the intro, so the card never shows empty over the flyover
local function render(animate)
    local step=attr("Tutorial")
    if step>steps then
        if card.Visible and animate then
            stepLabel.Text="GUIDE COMPLETE"
            stepText.Text="You know the basics. Go find rarer eggs!"
            tween(barFill,.3,{Size=UDim2.fromScale(1,1)})
            completeUntil=os.clock()+4
        else
            card.Visible=false
        end
        return
    end
    card.Visible=true
    stepLabel.Text="STEP "..step.." / "..steps
    stepText.Text=T.steps[step][2]
    tween(barFill,.35,{Size=UDim2.fromScale((step-1)/steps,1)})
    if animate then
        pop.Scale=.86*cardScale()
        tween(pop,.3,{Scale=cardScale()},Enum.EasingStyle.Back)
    end
end
p:GetAttributeChangedSignal("Tutorial"):Connect(function()
    local step=attr("Tutorial")
    if step>shown and shown<=steps then U.message("Step complete!") end
    shown=step
    render(true)
end)

-- One explanation per system, only while the guide is running.
local tips={
    Shop="Stronger drills crack eggs faster, and deeper biomes need them",
    Trails="Trails multiply the Speed you gain on the treadmill",
    Index="Every new pet you find pays a one-time cash and Speed reward here",
    Training="Speed makes you faster. Match a biome's recommended Speed to escape its guardian",
}
local told={}
-- Tips sit top right under the step card; while a menu is open the card hides and the tip moves to the
-- free bottom-right corner, so neither covers shop cards or the close button.
local tipOuter,tipInner=K.pill(U.gui,UDim2.new(1,-12,0,103),UDim2.fromOffset(330,58),HUD.navy)
tipOuter.ZIndex=9
local tipScale=create("UIScale",tipOuter,{})
tipOuter.AnchorPoint=Vector2.new(1,0)
tipOuter.Visible=false
local tipCorner=tipOuter:FindFirstChildOfClass("UICorner")
if tipCorner then tipCorner.CornerRadius=UDim.new(0,18) end
local tipInnerCorner=tipInner:FindFirstChildOfClass("UICorner")
if tipInnerCorner then tipInnerCorner.CornerRadius=UDim.new(0,15) end
tipInner.UIStroke.Color=hex("7fd8ff")
local tipText=text(tipInner,{Position=UDim2.fromOffset(12,6),Size=UDim2.new(1,-24,1,-12),Text="",TextWrapped=true,
    TextXAlignment=Enum.TextXAlignment.Left})
local function tipSlot(dx)
    local s=U.gui.AbsoluteSize
    tipScale.Scale=math.min(s.X/440,s.Y/645,1.08)
    if U.menu then return UDim2.new(.5,dx or 0,1,-2),Vector2.new(.5,1) end
    return UDim2.new(1,-12+(dx or 0),0,math.max(103*tipScale.Scale,card.AbsolutePosition.Y+card.AbsoluteSize.Y+6)),Vector2.new(1,0)
end
local tipId=0
local function tip(key)
    if told[key] or attr("Tutorial")>steps then return end
    told[key]=true
    tipId+=1
    local id=tipId
    tipText.Text=tips[key]
    tipOuter.Visible=true
    local from,anchor=tipSlot(52)
    tipOuter.AnchorPoint=anchor
    tipOuter.Position=from
    tween(tipOuter,.3,{Position=(tipSlot())},Enum.EasingStyle.Back)
    task.delay(6,function() if tipId==id then tipOuter.Visible=false end end)
end
p:GetAttributeChangedSignal("Training"):Connect(function() if attr("Training") then tip("Training") end end)
local opened={}
task.spawn(function()
    while true do
        task.wait(.25)
        local menu=U.menu
        card.Visible=ready and not menu and (attr("Tutorial")<=steps or os.clock()<completeUntil)
        local slot,anchor=tipSlot()
        if tipOuter.Visible and menu and not tips[menu] then tipOuter.Visible=false end
        if tipOuter.Visible and tipOuter.AnchorPoint~=anchor then tipOuter.Position,tipOuter.AnchorPoint=slot,anchor end
        if menu and tips[menu] then tip(menu) end
        if menu then opened[menu]=true end
        if attr("Tutorial")==steps and opened.Trails and opened.Index then
            opened.Trails=nil
            signal:FireServer("Tutor",steps)
        end
    end
end)

-- Quiet "can afford" badges above the player's own upgrade signs. Drills and trails use the unlock card
-- (U.unlock) instead, once per item per session.
local function badge(adornee,offset)
    local b=create("BillboardGui",gui,{Adornee=adornee,Size=UDim2.fromOffset(46,46),StudsOffset=offset,AlwaysOnTop=true,
        LightInfluence=0,MaxDistance=140,Enabled=false})
    local disc=create("Frame",b,{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.5),Size=UDim2.fromScale(.9,.9),
        BackgroundColor3=hex("ffd23f"),BorderSizePixel=0})
    K.corner(disc,999)
    K.stroke(disc,K.ink,3)
    text(disc,{Size=UDim2.fromScale(1,1),Text="!",TextColor3=K.ink,stroke=0})
    TS:Create(disc,TweenInfo.new(.6,Enum.EasingStyle.Sine,Enum.EasingDirection.InOut,-1,true),{Position=UDim2.fromScale(.5,.38)}):Play()
    return b
end
local pen=W.Pens:WaitForChild(tostring(attr("Pen")))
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
        local busy=attr("Danger") or U.menu
        if ready and not busy then offerUnlocks(cash) end
        for _,row in badges do
            local price=row[2]()
            row[1].Enabled=not busy and price~=nil and price~=false and not N.less(cash,price)
        end
        task.wait(.5)
    end
end)

if attr("Tutorial")==1 then intro() end
render(false)
ready=true
