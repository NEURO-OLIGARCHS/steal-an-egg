local Players=game:GetService("Players")
local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Http=game:GetService("HttpService")
local p=Players.LocalPlayer
local C=require(R.Balance)
local cutter=require(R.Cutter)
local signal=R:WaitForChild("ExpeditionSignal")
local K=require(R.UiKit)
local UI=require(R.StudUI)
local Motion=require(R.StudMotion)
local H=require(R.HudStyle)
local Clock=require(R.Content.EventClock)
local Achievements=require(R.Content.Achievements)
local icons=R.Library.Icons
local hex=Color3.fromHex
local scale,offset=UDim2.fromScale,UDim2.fromOffset
local function tween(obj,t,props)
    local anim=TS:Create(obj,TweenInfo.new(t,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),props)
    anim:Play()
    return anim
end
local function create(class,parent,props)
    local v=Instance.new(class)
    for k,value in props do v[k]=value end
    v.Parent=parent
    return v
end
local finish=H.surface
local function label(parent,text,x,y,w,h,tint)
    local t=create("TextLabel",parent,{BackgroundTransparency=1,Position=scale(x,y),Size=scale(w,h),
        FontFace=H.font,TextScaled=true,Text=text,TextColor3=hex(tint or "ffffff")})
    create("UIStroke",t,{Thickness=2.2,Color=H.ink})
    return t
end
local function rarityLabel(parent,rank,x,y,w,h)
    return K.rarity(label(parent,C.Tiers[rank],x,y,w,h),rank)
end
local function icon(parent,name,x,y,w,h)
    local img=create("ImageLabel",parent,{BackgroundTransparency=1,Image=icons:GetAttribute(name) or "",
        ScaleType=Enum.ScaleType.Fit,Size=scale(w,h),Position=scale(x,y)})
    if name=="LockClosed" then img.Image=H.icons.Lock end
    if name=="Speed" then img.Image=H.icons.Speed end
    return img
end
local function button(parent,title,color,position,size,callback)
    local btn=create("TextButton",parent,{Name=title,Text="",Position=position,Size=size,AutoButtonColor=false})
    finish(btn,color)
    local press=Motion.BindButton(btn,1.04,nil,callback)
    press.Name="UIScale"
    return btn
end
local function portrait(parent,model,isTool)
    local frame=create("ViewportFrame",parent,{Size=scale(.95,.58),Position=scale(.025,.16),
        BackgroundTransparency=1,Ambient=hex("eeeeff"),LightColor=hex("fff8df"),LightDirection=Vector3.new(-1,-1,-1)})
    local cam=Instance.new("Camera",frame)
    cam.FieldOfView=36
    frame.CurrentCamera=cam
    model:PivotTo(CFrame.Angles(0,isTool and 2.03 or -.25,isTool and .42 or 0))
    model.Parent=frame
    local center,size=model:GetBoundingBox()
    local radius=math.max(size.X,size.Y,size.Z)*(isTool and 1.55 or 1.73)
    cam.CFrame=CFrame.lookAt(center.Position+Vector3.new(0,.26,1)*radius,center.Position)
    return frame
end
local function read(k)
    return Http:JSONDecode(p:GetAttribute(k) or "[]")
end
local gui=create("ScreenGui",p.PlayerGui,{Name="Excavation",ResetOnSpawn=false,DisplayOrder=4,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
gui.ScreenInsets=Enum.ScreenInsets.CoreUISafeInsets
gui.SafeAreaCompatibility=Enum.SafeAreaCompatibility.None
gui.ClipToDeviceSafeArea=true
gui.RootLocalizationTable=H.locale
local canvas=create("Frame",gui,{Name="HUD",BackgroundTransparency=1})
local sizing=Instance.new("UIScale",canvas)
local U={gui=gui}
local layoutNav,placeDrill,fitHints
local input=game:GetService("UserInputService")
local function resize()
    local size=gui.AbsoluteSize
    U.console=game:GetService("GuiService"):IsTenFootInterface()
    local pad=U.console and Vector2.new(math.floor(size.X*.035),math.floor(size.Y*.028)) or Vector2.zero
    size-=pad*2
    canvas.Position=offset(pad.X,pad.Y)
    U.phone=input.TouchEnabled and math.min(size.X,size.Y)<440
    local s=math.clamp(math.min(size.X/750,size.Y/(U.phone and 555 or 650)),.25,1.38)
    sizing.Scale=s
    local w,h=size.X/s,size.Y/s
    canvas.Size=offset(w,h)
    local vertical=w<h
    U.portrait=vertical
    U.compact=input.TouchEnabled or size.Y<520 or w<1010
    U.stackBelow=w<985
    if placeDrill then task.defer(placeDrill) end
    if fitHints then fitHints() end
    if layoutNav then
        layoutNav(w,h,vertical)
        U.wallet.Position=offset(16,U.compact and 13 or h-149)
        U.action.Position=UDim2.new(.5,0,1,-127)
        U.extra.Position=UDim2.new(.5,0,1,-187)
        U.drop.Position=UDim2.new(1,-111,.45,82)
    end
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
input:GetPropertyChangedSignal("PreferredInput"):Connect(resize)
resize()
local N=require(R.Amount)
local wallet,cashValue,cashRate,cashPill,speedValue,speedRate=H.wallet(canvas)
U.wallet=wallet
U.cash=cashValue
local function float(pill,text,tint)
    if U.reduced then return end
    local t=label(U.wallet,text,0,0,1,1,tint)
    t.Size=offset(150,26)
    t.Position=offset(pill.Position.X.Offset+70,pill.Position.Y.Offset-6)
    t.ZIndex=4
    t.TextXAlignment=Enum.TextXAlignment.Left
    tween(t,.75,{Position=t.Position-offset(0,34)})
    task.delay(.45,function()
        tween(t,.3,{TextTransparency=1})
        tween(t.UIStroke,.3,{Transparency=1})
    end)
    game.Debris:AddItem(t,.8)
end
local lastIncome=0
local setCash=K.counter(cashValue,function(v) return "$"..N.fmt(type(v)=="number" and math.floor(v) or v) end,function(rise)
    -- Passive income ticks every second; only sales, claims and rewards float.
    if rise>lastIncome*1.6+1 then float(cashPill,"+$"..N.fmt(math.floor(rise)),"9dff6e") end
end)
local setSpeed=K.counter(speedValue,function(v) return N.fmt(type(v)=="number" and math.floor(v) or v) end)
local function attr(k) return p:GetAttribute(k) end
local function studs(card)
    H.pattern(card,13)
end
local track=create("Frame",canvas,{Position=UDim2.new(.5,-166,0,6),Size=offset(332,40)})
track.Name="SpeedProgress"
track.Visible=false
local shown=track.Position
local hidden=UDim2.new(.5,-178,0,-68)
track.Position=hidden
local showing=false
function U.training(active)
    if active==showing then return end
    showing=active
    track.Visible=not U.awardActive
    shown=UDim2.new(.5,-166,0,U.stackBelow and 149 or 6)
    local slide=tween(track,.18,{Position=active and shown or hidden})
    if not active then
        slide.Completed:Once(function()
            if not showing then track.Visible=false end
        end)
    end
end
finish(track,"182035",16)
local fill=create("Frame",track,{Size=scale(0,1),BorderSizePixel=0,BackgroundColor3=hex("00ddfc")})
create("UICorner",fill,{CornerRadius=UDim.new(0,15)})
H.image(track,H.icons.Speed,offset(10,18),54,-11)
U.speed=label(track,"0 / 30 Speed",.09,.05,.86,.88)
local currentGoal
local changing=false
local function counters()
    local speed=attr("Speed") or "0"
    local goal=C.target(speed)
    U.speed.Text=N.fmt(speed).." / "..N.fmt(goal).."  Speed"
    setSpeed(speed)
    local gain=attr("Training") and C.training(attr("Mill") or 0,attr("Trail") or 0) or "0"
    speedRate.Text="+"..N.fmt(gain).."/s"
    if changing then return end
    if currentGoal and currentGoal~=goal then
        changing=true
        tween(fill,.18,{Size=scale(1,1),BackgroundColor3=hex("adff55")})
        task.delay(.32,function()
            currentGoal=goal
            changing=false
            fill.Size=scale(0,1)
            counters()
        end)
    else
        currentGoal=goal
        tween(fill,.33,{Size=scale(math.min(1,N.ratio(speed,goal)),1),BackgroundColor3=hex("00ddfc")})
    end
end
for _,key in {"Speed","Training","Mill","Trail"} do p:GetAttributeChangedSignal(key):Connect(counters) end
counters()
-- Guidance pill: the objective line sits in a navy pill that sizes to its text and
-- pops whenever the objective changes. Toasts use a gold-edged pill below it.
local function hintPill(y,tint,edge,z)
    local outer,inner=K.pill(canvas,UDim2.new(.5,0,0,y),offset(200,40))
    outer.AnchorPoint=Vector2.new(.5,0)
    outer.Visible=false
    outer.ZIndex=z
    inner.UIStroke.Color=hex(edge)
    inner.BackgroundColor3=H.navy
    local t=H.text(inner,"Caption","",offset(12,2),UDim2.new(1,-24,1,-4),20,hex(tint))
    local pop=create("UIScale",outer,{})
    local last=""
    local look={height=44,letter=12}
    function look.fit()
        local available=canvas.Size.X.Offset
        if not U.stackBelow and not U.menu then available-=720 end
        outer.Size=offset(math.clamp(utf8.len(t.Text)*look.letter+62,248,math.clamp(available,254,610)),look.height)
    end
    t:GetPropertyChangedSignal("Text"):Connect(function()
        local text=t.Text
        outer.Visible=text~=""
        if text=="" or text==last then last=text return end
        last=text
        look.fit()
        local target=U.window and math.min(1,gui.AbsoluteSize.X/640) or 1
        pop.Scale=target*.85
        TS:Create(pop,TweenInfo.new(.25,Enum.EasingStyle.Back),{Scale=target}):Play()
    end)
    return t,outer,look
end
local hintFrame,hintLook
U.hint,hintFrame,hintLook=hintPill(46,"ffffff","7fd8ff",5)
-- The objective shares the top lane with the biome and training counters.
local hintBar=create("Frame",U.hint.Parent,{Name="Progress",AnchorPoint=Vector2.new(0,1),Position=UDim2.new(0,22,1,-7),
    Size=UDim2.new(1,-44,0,7),BackgroundColor3=H.ink,BorderSizePixel=0,Visible=false})
K.corner(hintBar,4)
local hintFill=create("Frame",hintBar,{Size=scale(0,1),BackgroundColor3=K.active,BorderSizePixel=0})
K.corner(hintFill,4)
local guiding=false
function U.guideHint(on,progress)
    if on~=guiding then
        guiding=on
        hintLook.height,hintLook.letter=on and 58 or 44,on and 17 or 12
        U.hint.UITextSizeConstraint.MaxTextSize=on and 29 or 20
        U.hint.Parent.UIStroke.Color=hex(on and "963CFF" or "7fd8ff")
        hintLook.fit()
    end
    local bar=on and progress~=nil
    if hintBar.Visible~=bar then
        hintBar.Visible=bar
        U.hint.Size=UDim2.new(1,-24,1,bar and -15 or -4)
        hintFill.Size=scale(progress or 0,1)
    elseif bar then tween(hintFill,.2,{Size=scale(progress,1)}) end
end
-- A caption may be obscured by a menu or toast. Resume the same lifetime
-- when it clears instead of starting another announcement every frame.
local hintKey,started
local seenHints={}
local function fadeHint(a)
    local inner=U.hint.Parent
    hintFrame.BackgroundTransparency=a
    inner.BackgroundTransparency=a
    inner.UIStroke.Transparency=.2+.8*a
    U.hint.TextTransparency=a
    local stroke=U.hint:FindFirstChildOfClass("UIStroke")
    if stroke then stroke.Transparency=a end
    hintBar.BackgroundTransparency=a
    hintFill.BackgroundTransparency=a
end
function U.showHint(text,key,blocked)
    if blocked or text=="" then
        if U.hint.Text~="" then U.hint.Text="" end
        return
    end
    local now=os.clock()
    if key~=hintKey then
        hintKey=key
        started=seenHints[key] or now
        seenHints[key]=started
    end
    -- Keep Collect cash and its progress bar visible until the goal changes.
    local age=key=="lessonEarn" and 0 or now-started
    if age>=3.3 then
        if U.hint.Text~="" then U.hint.Text="" end
        return
    end
    if U.hint.Text~=text then U.hint.Text=text end
    local t=math.clamp((age-2.85)/.45,0,1)
    fadeHint(t*t*(3-2*t))
end
local toastFrame
local toastLook
U.toast,toastFrame,toastLook=hintPill(96,"ffed64","ffd24a",10)
fitHints=function()
    hintLook.fit()
    toastLook.fit()
end
local toastId=0
function U.message(text,duration)
    toastId+=1
    local id=toastId
    U.toast.Text=text
    task.delay(duration or 2.1,function() if toastId==id then U.toast.Text="" end end)
end
U.action=H.action(canvas,"Interact",nil,"Ranch",scale(.5,.8),252,56,24,function() end)
U.action.Visible=false
-- Reserve the space next to the stock jump button in physical GUI pixels.
U.drill=H.action(gui,"HoldDrill",nil,"Ranch",scale(.8,.75),100,80,24,function() end)
U.drill.Visible=false
U.drill.Selectable=false
H.pattern(U.drill.Face,16).ImageTransparency=.68
H.text(U.drill,"Hold","HOLD",offset(5,6),offset(90,22),17)
H.text(U.drill,"Drill","DRILL",offset(4,25),offset(92,35),27)
U.drillDown=H.box(U.drill,"Pressed",offset(13,62),offset(74,5),hex("ffffff"),3,12)
U.drillDown.Visible=false
local jump
local function bindJump(button)
    if button.Name~="JumpButton" or not button:IsA("GuiObject") then return end
    jump=button
    button:GetPropertyChangedSignal("AbsolutePosition"):Connect(placeDrill)
    button:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeDrill)
    placeDrill()
end
placeDrill=function()
    local size=gui.AbsoluteSize
    local small=math.min(size.X,size.Y)<490
    local diameter=small and 70 or 104
    local x,y=size.X-diameter*.5-26,size.Y-diameter*.5-35
    if jump and jump.Parent and jump.AbsoluteSize.X>0 then
        local center=jump.AbsolutePosition-gui.AbsolutePosition+jump.AbsoluteSize*.5
        x,y=center.X,center.Y
        diameter=jump.AbsoluteSize.X
    end
    local factor=math.clamp(diameter/100,.73,1.12)
    local half=50*factor
    local dx=x-diameter*.5-half-14
    local dy=y-diameter*.28
    if size.X<size.Y then
        dx=x
        dy=y-diameter*.5-40*factor-16
    end

    U.drill.Position=offset(math.clamp(dx,half+6,math.max(half+6,size.X-half-6)),
        math.clamp(dy,half+6,math.max(half+6,size.Y-half-6)))
    U.drillScale=factor
    U.drill.ButtonScale.Scale=factor*(U.drillDown.Visible and .94 or 1)
end
local touchGui=p.PlayerGui:FindFirstChild("TouchGui")
if touchGui then
    local button=touchGui:FindFirstChild("JumpButton",true)
    if button then bindJump(button) end
end
p.PlayerGui.DescendantAdded:Connect(bindJump)
U.drill:GetPropertyChangedSignal("Visible"):Connect(function()
    if U.drill.Visible then placeDrill() end
end)
U.extra=H.action(canvas,"Secondary",nil,"Index",scale(.5,.7),222,54,24,function() if U.secondary then U.secondary() end end)
U.extra.Visible=false
U.extraText=H.text(U.extra,"Verb","",offset(9,3),offset(204,40),24)
U.verb=H.text(U.action,"Verb","",offset(9,3),offset(234,42),24)
local dock=create("Frame",canvas,{Name="Hotbar",AnchorPoint=Vector2.new(.5,1),Position=UDim2.new(.5,0,1,-9),BackgroundTransparency=1})
function U.select(i)
    if not U.menu and not attr("Danger") then signal:FireServer("Select",i) end
end
local function petView(parent,id)
    local pet=C.Animals[id]
    return portrait(parent,require(R.Content.Models).clone(pet[1],true),false)
end
local function hotbar()
    if U.ranch or U.window then return end
    dock:ClearAllChildren()
    local bag=read("Bag")
    local danger=attr("Danger")
    local count=danger and 1 or math.clamp(#bag+1,3,9)
    local tier=attr("Tier") or 1
    local width=canvas.Size.X.Offset
    local margin=U.portrait and 36 or U.compact and math.min(width*.55,460/sizing.Scale) or 568
    local stride=math.min(83,math.floor((width-margin)/count))
    dock.Position=UDim2.new(.5,0,1,U.portrait and -math.ceil((count>3 and 210 or 14)/sizing.Scale) or -12)
    U.action.Position=UDim2.new(.5,0,1,dock.Position.Y.Offset-118)
    U.extra.Position=UDim2.new(.5,0,1,dock.Position.Y.Offset-178)
    dock.Size=offset(count*stride,math.min(78,stride))
    for i=0,count-1 do
        local at=i==8 and math.max(8,attr("Selected") or 0) or i
        local a=bag[at]
        if danger then a={attr("Carry") or 1,attr("Variant") or 1} end
        local chosen=danger or at==(attr("Selected") or 0)
        local side=math.min(74,stride-6)
        local tile=button(dock,"Slot"..i,chosen and "1764bc" or "1c2234",offset((i+.5)*stride,0),offset(side,side),function() U.select(at) end)
        tile.AnchorPoint=Vector2.new(.5,0)
        tile.BackgroundTransparency=chosen and 0 or .09
        tile.UIStroke.Color=hex(danger and "ff354e" or chosen and "82faff" or "090e20")
        tile.UIStroke.Thickness=chosen and 4 or 2.5
        local inner=H.box(tile,"Inset",offset(3,3),UDim2.new(1,-6,1,-6),nil,10)
        UI.Stroke(inner,chosen and hex("dcffff") or hex("657397"),1.5,.28)
        if chosen then
            UI.Gradient(tile.UIStroke,UI.seq(hex("36faff"),K.white,hex("20beff")),60)
            UI.Sunburst(tile,side-4,{Transparency=.74,ZIndex=1})
            tile.UIScale.Scale=.88
            tween(tile.UIScale,.18,{Scale=1.04})
        end
        if a or i==0 then
            local spec=a and C.Animals[a[1]]
            local view=a and petView(tile,a[1]) or portrait(tile,cutter(tier),true)
            -- A pet bake can yield across another inventory refresh or opening the ranch.
            if not tile.Parent then view:Destroy() return end
            view.Size=scale(1,.77)
            view.Position=scale(0,.01)
            local name=label(tile,danger and "ESCAPE!" or (a and spec[2] or C.Drills[tier][1]),.02,.73,.96,.24)
            if a and not danger then
                K.rarity(name,spec[4])
                if spec[4]>=3 and not chosen then tile.UIStroke.Color=hex(C.Colors[spec[4]]) end
            end
            if a and a[2]>1 then
                local star=H.image(tile,H.icons.Star,scale(.85,.13),math.floor(side*.32),12)
                star.ImageColor3=hex(C.Mutations[a[2]][3])
            end
        end
        if not danger then label(tile,tostring(i+1),.01,.01,.23,.26,chosen and "ffff92" or "ebf4ff") end
    end
end
local overlay=create("Frame",canvas,{Name="Menu",Visible=false,Size=scale(1,1),ZIndex=8,BackgroundColor3=hex("180e32"),BackgroundTransparency=.48,Active=true})
-- Dim the whole display, including the top bar strip and the notch margins outside the safe area.
local shade=create("ScreenGui",p.PlayerGui,{Name="MenuShade",ResetOnSpawn=false,DisplayOrder=3,Enabled=false,
    ScreenInsets=Enum.ScreenInsets.None})
create("Frame",shade,{Size=scale(1,1),BackgroundColor3=overlay.BackgroundColor3,BackgroundTransparency=overlay.BackgroundTransparency,BorderSizePixel=0})
overlay.BackgroundTransparency=1
local guiService=game:GetService("GuiService")
local savedControls
overlay:GetPropertyChangedSignal("Visible"):Connect(function()
    shade.Enabled=overlay.Visible
    if overlay.Visible and savedControls==nil then
        savedControls=guiService.TouchControlsEnabled
        guiService.TouchControlsEnabled=false
    elseif not overlay.Visible and savedControls~=nil then
        guiService.TouchControlsEnabled=savedControls
        savedControls=nil
    end
end)
local drillButtons={}
function U.close()
    if U.window then
        U.window=nil
        U.stall=nil
        if U.focus then U.focus:Destroy() U.focus=nil end
        overlay.Parent=canvas
        toastFrame.Parent=canvas
        toastFrame.UIScale.Scale=1
        canvas.Visible=true
        task.defer(hotbar)
    end
    if U.ranch then
        U.ranch:destroy()
        U.ranch=nil
        overlay.Parent=canvas
        canvas.Visible=true
        task.defer(hotbar)
    end
    table.clear(drillButtons)
    U.menu=nil
    U.scroll=nil
    U.title=nil
    U.nextBuy=nil
    overlay.Visible=false
    overlay:ClearAllChildren()
end
local function tile(parent,tint,x,y,w,h)
    local frame=create("Frame",parent,{Size=offset(w,h),Position=offset(x,y)})
    finish(frame,tint,15)
    studs(frame)
    return frame
end
local function cta(card,title,tint,callback)
    local btn=button(card,"Action",tint,scale(.06,.791),scale(.88,.17),callback)
    label(btn,title,.04,.09,.92,.82)
    return btn
end
do
    local badge=H.box(canvas,"BiomeReady",offset(0,0),offset(332,40),H.navy,20,14)
    badge.AnchorPoint=Vector2.new(.5,0)
    badge.Visible=false
    K.stroke(badge,hex("78ecc9"),2)
    H.image(badge,H.icons.Star,offset(24,20),32,-10)
    local title=label(badge,"",.135,.13,.82,.72,"a3ffdb")
    local zoom=Instance.new("UIScale",badge)
    local serial=0
    function U.milestone(z,fx)
        if not z then return end
        serial+=1
        local id=serial
        local fresh=not U.awardActive
        U.awardActive=true
        track.Visible=false
        fx.setTallyHidden(true)
        title.Text=z.name.." unlocked!"
        badge.Position=UDim2.new(.5,0,0,U.stackBelow and 149 or 6)
        badge.Visible=true
        zoom.Scale=U.reduced and 1 or .94
        tween(zoom,.18,{Scale=1})
        if fresh then
            fx.sound("pluck",.055,1.08)
            task.delay(.16,function() fx.sound("pluck",.038,1.35) end)
        end
        task.delay(2.4,function()
            if serial~=id then return end
            if not U.reduced then tween(zoom,.14,{Scale=.94}) task.wait(.14) end
            if serial~=id then return end
            badge.Visible=false
            U.awardActive=false
            fx.setTallyHidden(false)
            track.Visible=showing
        end)
    end
end
local function standings()
    local hall=workspace.Expedition:WaitForChild("Standings")
    for i,k in {"Money","Speed","Time"} do
        local tint=({"9af955","55ccff","ffb648"})[i]
        local gui=create("SurfaceGui",p.PlayerGui,{Name="Ranking"..k,Adornee=hall:WaitForChild(k),Face=Enum.NormalId.Front,
            CanvasSize=Vector2.new(760,700),ResetOnSpawn=false,LightInfluence=0,Active=true,MaxDistance=205})
        gui.RootLocalizationTable=H.locale
        label(gui,({"MONEY","SPEED","PLAYTIME"})[i],.02,.001,.96,.116,tint)
        local scope=label(gui,"Loading…",.07,.117,.86,.057)
        local f=create("ScrollingFrame",gui,{Size=offset(732,416),Position=offset(14,132),Active=true,BackgroundTransparency=1,BorderSizePixel=0,ScrollBarThickness=14,ScrollBarImageColor3=hex(tint)})
        local personal=tile(gui,tint,16,565,728,119)
        H.foil(personal,hex(tint),false)
        local myRank=label(personal,"—",.015,.15,.245,.7)
        local me=label(personal,"YOU",.27,.09,.69,.36)
        local score=label(personal,"",.24,.46,.74,.5,"fff8bd")
        local function fmt(value)
            if k=="Time" then
                local t=tonumber(value)
                return string.format("%dh %02dm %02ds",math.floor(t/3600),math.floor(t/60)%60,t%60)
            end
            return (k=="Money" and "$" or "")..N.fmt(value)
        end
        local function refresh()
            local data=Http:JSONDecode(workspace:GetAttribute("Rankings") or "{}")[k] or {}
            local rank="—"
            scope.Text=workspace:GetAttribute("RankScope") or "Loading…"
            local scroll=f.CanvasPosition
            f:ClearAllChildren()
            f.CanvasSize=offset(0,#data*140)
            for j,row in data do
                local bar=create("Frame",f,{Size=offset(707,132),Position=offset(0,(j-1)*140),BackgroundColor3=hex(j%2==1 and "263454" or "131929"),BorderSizePixel=0})
                K.corner(bar,17)
                label(bar,"#"..j,.008,.16,.238,.68,({"ffda40","c8e3ff","ff9e59"})[j] or "ffffff")
                label(bar,"@"..row.name,.25,.025,.73,.431)
                label(bar,fmt(row.score),.24,.47,.74,.5,tint)
                if row.id==p.UserId then rank="#"..j end
            end
            f.CanvasPosition=scroll
            myRank.Text=rank
            me.Text="YOU   @"..p.Name
            score.Text=fmt(attr(k=="Money" and "Peak" or k) or "0")
        end
        workspace:GetAttributeChangedSignal("Rankings"):Connect(refresh)
        workspace:GetAttributeChangedSignal("RankScope"):Connect(refresh)
        p:GetAttributeChangedSignal(k=="Money" and "Peak" or k):Connect(refresh)
        refresh()
    end
end
task.spawn(standings)
local function shop(f,w,h,trail)
    local list=trail and C.Trails or C.Drills
    local kind=trail and "Trail" or "Drill"
    local unlocked=attr(trail and "Trails" or "Drill")
    local equipped=attr(trail and "Trail" or "Tier")
    local width=math.ceil((w-8)/math.clamp(math.floor(w/206),2,4))
    f.CanvasSize=offset(#list*width+18,0)
    f.ScrollingDirection=Enum.ScrollingDirection.X
    local purchases=read(trail and "TrailSet" or "DrillSet")
    local sprites,portraits
    local options={}
    if trail then
        sprites=require(R.Content.TrailIcons)
        portraits=require(R.RanchPortraits).new()
        f.Destroying:Once(function() portraits:destroy() end)
    end
    for i,item in list do
        local rarity=trail and item[4] or C.drillTier(i)
        local owned=purchases[tostring(trail and item[2] or i)]
        local card=tile(f,C.Colors[rarity],11+(i-1)*width,16,width-16,h-39)
        H.foil(card,hex(rarity==1 and "81cfde" or C.Colors[rarity]),false)
        local rays=UI.Sunburst(card,width-18,{Position=scale(.5,.4),Transparency=.49,ZIndex=1})
        if not U.reduced then
            TS:Create(rays,TweenInfo.new(36,Enum.EasingStyle.Linear,Enum.EasingDirection.InOut,-1),{Rotation=360}):Play()
        end
        if rarity>=3 and not U.reduced then K.shimmer(card,.3,.35) end
        label(card,item[1],.05,.029,.9,.098)
        -- A dark plate keeps the tier readable on a card of the same colour.
        local plate=create("Frame",card,{Position=scale(.09,.142),Size=scale(.82,.09),BackgroundColor3=K.ink,BackgroundTransparency=.1,BorderSizePixel=0})
        K.corner(plate,999)
        K.rarity(rarityLabel(plate,rarity,.05,.06,.9,.88),rarity,true)
        -- Upgrade size against what is equipped now, so a step up reads at a glance.
        if i>equipped and (not trail or equipped>0) then
            local ratio=trail and item[3]/list[equipped][3]
            local gain=trail and (ratio>=1000 and N.fmt(math.floor(ratio)) or string.format("%.3g",ratio)).."x vs now"
                or "x"..string.format("%.1f",N.ratio(item[2],list[equipped][2])).." damage"
            local chip=create("Frame",card,{Position=scale(.14,.535),Size=scale(.72,.07),BackgroundColor3=K.ink,BackgroundTransparency=.25,BorderSizePixel=0})
            K.corner(chip,999)
            label(chip,gain,.05,.06,.9,.88,"9fe26f")
        end
        local badge
        if i>unlocked and not owned then
            badge=create("Frame",card,{AnchorPoint=Vector2.new(.5,.5),Position=scale(.85,.005),Size=offset(58,26),Rotation=8,BackgroundColor3=K.active,BorderSizePixel=0,ZIndex=3})
            finish(badge,"9fe26f",999)
            label(badge,"NEXT",.08,.08,.84,.84).ZIndex=4
        end
        if trail then
            local art=portraits:static(card,item[1],1,sprites)
            if not art then
                art=icon(card,"TrailWhite",0,0,1,1)
                art.ImageColor3=hex(item[5])
            end
            art.Name="TrailIcon"
            art.ZIndex=1
            art.Size=scale(.95,.36)
            art.Position=scale(.025,.229)
        else
            local view=portrait(card,cutter(i),true)
            view.Position=scale(.01,.22)
            view.Size=scale(.98,.39)
        end
        icon(card,trail and "Speed" or "Power",.065,.61,.21,.14)
        label(card,trail and "×"..N.fmt(item[3]).." Speed" or N.fmt(item[2]).." DMG",.28,.615,.69,.14,"fff984")
        local price="$"..N.fmt(C.cost(kind,i))
        local text=i==equipped and "Equipped" or owned and "Equip" or price
        local theme=i==equipped and "Ranch" or owned and "Index" or "green"
        local buy=H.action(card,"Action",text,theme,scale(.5,.876),width-40,69,28,function()
            if p.Character and p.Character.PrimaryPart and p.Character.PrimaryPart.Position.Z<0 then U.message("Return to the plaza to buy") return end
            if not owned and N.less(attr("Cash") or "0",C.cost(kind,i)) then return end
            if i~=equipped then signal:FireServer(kind,i) end
        end)
        if badge then options[i]={badge=badge,buy=buy} end
        if not owned and i~=equipped then
            local lock=create("ImageLabel",buy,{Name="PriceLock",BackgroundTransparency=1,
                Image=H.icons.Lock,ScaleType=Enum.ScaleType.Fit,
                Position=scale(.045,.16),Size=scale(.2,.68)})
            lock.ZIndex=14
            local cost=C.cost(kind,i)
            local function update()
                local canBuy=not N.less(attr("Cash") or "0",cost)
                buy.Interactable=canBuy
                buy.Selectable=canBuy
                UI.Recolor(buy,canBuy and "green" or "gray")
                local sheen=buy:FindFirstChild("Shimmer")
                if canBuy and not sheen and not U.reduced then K.shimmer(buy,.55,.8) elseif not canBuy and sheen then sheen:Destroy() end
                if not canBuy then buy.ButtonScale.Scale=1 end
                lock.Visible=not canBuy
                for _,caption in {buy.Texte,buy.Ombre} do
                    caption.Position=UDim2.new(canBuy and .5 or .59,0,.5,caption==buy.Ombre and 0 or -2)
                    caption.Size=scale(canBuy and .92 or .7,.68)
                end
            end
            table.insert(drillButtons,update)
            update()
        end
    end
    -- The server allows direct purchases. Track the highest affordable rank,
    -- even if income changes while the player is browsing the store.
    local function recommend()
        local cash=attr("Cash") or "0"
        local best
        for i=#list,unlocked+1,-1 do
            if options[i] and not N.less(cash,C.cost(kind,i)) then best=i break end
        end
        for i,option in options do option.badge.Visible=i==(best or unlocked+1) end
        U.nextBuy=best and options[best].buy
        U.buyOffset=best and math.max(0,best-2)*width*U.windowScale
    end
    table.insert(drillButtons,recommend)
    recommend()
    f.CanvasPosition=Vector2.new(math.max(0,unlocked-1)*width*U.windowScale,0)
    -- Page arrows on the field edges for mouse users.
    local field=f.Parent
    for side=-1,1,2 do
        local b=button(field,side<0 and "PrevPage" or "NextPage","26304f",UDim2.new(side<0 and 0 or 1,side<0 and -14 or -32,.5,-23),offset(46,46),function()
            local step=width*2*U.windowScale
            tween(f,.25,{CanvasPosition=Vector2.new(math.max(0,f.CanvasPosition.X+side*step),0)})
        end)
        b.ZIndex=4
        label(b,side<0 and "<" or ">",.15,.1,.7,.8).ZIndex=5
    end
end
local function limited(f,w,y)
    local found,claims=read("Found"),read("Claims")
    for i,r in C.Rewards do
        if r.zone~=0 then continue end
        local id=r.ids[1]
        local done=claims[r.key]
        local known=C.eligible(r,found)
        local panel=tile(f,"804ac7",9,y,w-30,134)
        local view=petView(panel,id)
        view.Size=scale(.24,.94)
        view.Position=scale(.01,.02)
        if not known then view.ImageColor3=hex("221635") end
        label(panel,r.name.."  •  Limited",.26,.08,.43,.38,"ffe280")
        label(panel,known and C.Animals[id][2] or "Mystery guest",.26,.51,.43,.35)
        local b=button(panel,"Collect",known and "76ed55" or "827199",scale(.71,.22),scale(.27,.56),function()
            if known and not done then signal:FireServer("Claim",i) end
        end)
        label(b,done and "Claimed" or known and "Claim $"..N.fmt(r.cash) or "Locked",.03,.12,.94,.76)
        y+=150
    end
    f.CanvasSize=offset(0,y)
end
-- Keep the tier readable against both bright and dark card backgrounds.
local function rarityBadge(parent,rank,x,y,w,h)
    local badge=create("Frame",parent,{Name="Rarity",Position=scale(x,y),Size=scale(w,h),
        BackgroundColor3=K.ink,BackgroundTransparency=.09,BorderSizePixel=0})
    K.corner(badge,999)
    local text=rarityLabel(badge,rank,.045,.06,.91,.88)
    text.UIStroke.Thickness=1.6
end
-- Index: collection progress, biome tabs, cards and a selected-pet panel.
local Run=game:GetService("RunService")
-- Bonus pages list event, guardian and secret species. They never count towards the biome index.
local bonusPages={
    {id="rift",name="Rift Pets",groups={"rift"},tint="7437c2"},
    {id="secret",name="Secrets",groups={"secret"},tint="8c1d7e"},
    {id="guardian",name="Guardians",groups={"guardian"},tint="1f8a57"},
    {id="event",name="Event pets",groups={"christmas","void"},tint="b3394b"},
}
local bonusHints={christmas="Crack gift stones",void="Crack Void stones",guardian="Join Guardian Hunt",secret="Find an anomaly stone"}
local function bonusList(page,found)
    local list={}
    for _,name in page.groups do
        local r=Achievements.groups[name]
        local season=name=="christmas" and not Clock.season(name)
        for id=r[1],r[2] do
            -- Out of season only the animals a player already has stay listed.
            if C.Animals[id] and (not season or found[tostring(id)]) then table.insert(list,id) end
        end
    end
    return list
end
-- Where a species comes from: name, hint and whether it follows an event instead of a biome.
local function origin(id)
    if C.Rift.pets[id] then return "Rift Incubator","Open Rift Eggs",true end
    local group=Achievements.group(id)
    if group=="christmas" or group=="void" then return Clock.events[group].name,bonusHints[group],true end
    local z=group and C.Zones[id-Achievements.groups[group][1]+1]
    if not z then
        for _,zone in C.Zones do if not zone.collection and table.find(zone.animals,id) then z=zone break end end
    end
    return (z or C.Zones[1]).name,bonusHints[group] or "Drill eggs there"
end
local function feats(f,w,data)
    local counters=read("Feats")
    local worn=attr("Title") or 0
    local columns=math.max(1,math.floor(w/420))
    local cardW=math.floor((w-14)/columns)
    local n=0
    for i,row in Achievements.list do
        local value,goal=Achievements.progress(i,counters,data)
        local open=value>=goal
        if row.season and not open and not Clock.season(row.season) then continue end
        local card=tile(f,open and row.color or "2c3557",6+n%columns*cardW,8+math.floor(n/columns)*114,cardW-10,104)
        card.Name="Feat"..i
        n+=1
        if open then H.foil(card,hex(row.color):Lerp(hex("30407c"),.35),false) end
        if i==worn then card.UIStroke.Color=K.white card.UIStroke.Thickness=4 end
        local medal=H.image(card,open and H.icons.Trophy or H.icons.Lock,offset(38,50),open and 66 or 50,-8)
        medal.ImageTransparency=open and 0 or .35
        local textW=cardW-240
        H.text(card,"Name",row.name,offset(76,9),offset(textW,27),22,K.white,Enum.TextXAlignment.Left)
        H.text(card,"Detail",row.detail,offset(76,36),offset(textW,20),15,hex("e4eaff"),Enum.TextXAlignment.Left)
        local track=create("Frame",card,{Name="Track",Position=offset(76,64),Size=offset(textW,22),BackgroundColor3=K.ink,BorderSizePixel=0})
        K.corner(track,11)
        local fillBar=create("Frame",track,{Size=scale(value/goal,1),BackgroundColor3=K.active,BorderSizePixel=0})
        K.corner(fillBar,11)
        H.text(track,"Count",value.." / "..goal,offset(4,1),UDim2.new(1,-8,1,-2),15).AutoLocalize=false
        local plate=create("Frame",card,{Name="Reward",Position=offset(cardW-156,9),Size=offset(138,28),BackgroundColor3=K.ink,BackgroundTransparency=.12,BorderSizePixel=0})
        K.corner(plate,14)
        H.text(plate,"Title",row.title,offset(6,1),UDim2.new(1,-12,1,-2),16,hex(row.color))
        if open then
            H.action(card,"Equip",i==worn and "Remove" or "Equip title",i==worn and "Settings" or "green",offset(cardW-87,67),138,46,19,function()
                signal:FireServer("Title",i==worn and 0 or i)
            end)
        else
            H.text(card,"State","Locked",offset(cardW-156,54),offset(138,28),18,hex("aab4d8"))
        end
    end
    f.CanvasSize=offset(0,8+math.ceil(n/columns)*114)
end
local function oldestReward()
    local found,claims,order=read("Found"),read("Claims"),read("DiscoveryOrder")
    local first=attr("FirstResident")
    local pet,zone,rank
    for key in found do
        local id=tonumber(key)
        local reward=C.discovery(id)
        if not reward or claims[reward.key] or not C.eligible(reward,found) then continue end
        -- Legacy discoveries predate all recorded rescues. Break unknown ties by stable ID.
        local n=order[key] or (id==first and -1 or 0)
        if not rank or n<rank or n==rank and id<pet then
            zone=reward.zone
            pet,rank=id,n
        end
    end
    return pet,zone
end
local function index(field,cw,ch,f,focusReward)
    local found,variants,claims=read("Found"),read("Variants"),read("Claims")
    local thumbnails=require(R.RanchPortraits).new()
    field.Destroying:Once(function() thumbnails:destroy() end)
    local panel=field.Parent
    local total,known=0,0
    local counts={}
    for zone,z in C.Zones do
        if z.collection then continue end
        local c=0
        for _,id in z.animals do
            total+=1
            if found[tostring(id)] then c+=1 known+=1 end
        end
        counts[zone]=c
    end
    local zone=U.indexZone or 1
    local bonus
    for _,page in bonusPages do if page.id==zone then bonus=page end end
    if zone=="feats" then
        total,known=0,0
        local counters,data=read("Feats"),{Found=found,Variants=variants}
        for i in Achievements.list do
            total+=1
            if Achievements.check(i,counters,data) then known+=1 end
        end
    end
    if zone=="rift" then
        total,known=0,0
        for id in C.Rift.pets do
            total+=1
            if found[tostring(id)] then known+=1 end
        end
    end
    -- Collection progress bar on the frame header.
    local barW=math.floor(panel.Size.X.Offset*.27)
    local _,track=K.pill(panel,UDim2.new(.5,-barW/2-30,0,8),offset(barW,38))
    local fillBar=create("Frame",track,{Size=scale(total>0 and known/total or 0,1),BackgroundColor3=K.active,BorderSizePixel=0})
    K.corner(fillBar,999)
    label(track,known.." / "..total..(zone=="feats" and " unlocked" or " found"),.05,.08,.9,.84)
    local hasEvent=false
    for _,r in C.Rewards do if r.zone==0 then hasEvent=true break end end
    if zone==0 and not hasEvent then zone=1 end
    U.indexZone=zone
    local detailW=math.clamp(math.floor(cw*.33),232,303)
    local leftW=zone=="feats" and cw-16 or cw-detailW-24
    -- Biome tab bar.
    local _,bar=K.pill(field,offset(8,8),offset(leftW,48))
    local tabs=create("ScrollingFrame",bar,{Size=scale(1,1),BackgroundTransparency=1,BorderSizePixel=0,ScrollBarThickness=0,
        ScrollingDirection=Enum.ScrollingDirection.X,CanvasSize=offset(0,0)})
    local x=4
    local function tab(id,text,active,tint)
        local wTab=math.max(139,#text*9+55)
        local b=button(tabs,"Tab"..id,active and "9fe26f" or tint or "26304f",offset(x,4),offset(wTab,34),function()
            U.indexZone=id
            U.indexPet=nil
            U.open("Index",nil)
        end)
        if not active then b.UIStroke.Transparency=1 end
        label(b,text,.06,.12,.88,.76)
        x+=wTab+4
        return b
    end
    local focus=0
    local function page(id,text,tint,count,size)
        local b=tab(id,text,id==zone,tint)
        if count then
            b.TextLabel.Size=scale(.65,.76)
            label(b,count.."/"..size,.72,.16,.25,.68,"ffed97").AutoLocalize=false
        end
        if id==zone then focus=x end
    end
    page("feats","Achievements","a8641a")
    local unlocked=bonusList(bonusPages[1],found)
    local nRift=0
    for _,id in unlocked do if found[tostring(id)] then nRift+=1 end end
    page("rift","Rift Pets","7437c2",nRift,#unlocked)
    for id,z in C.Zones do
        if not z.collection then page(id,z.name,nil,counts[id],#z.animals) end
    end
    for _,row in bonusPages do
        if row.id=="rift" then continue end
        local list,have=bonusList(row,found),0
        for _,id in list do if found[tostring(id)] then have+=1 end end
        page(row.id,row.name,row.tint,have,#list)
    end
    if hasEvent then page(0,"Limited","8a3fbf") end
    tabs.CanvasSize=offset(x+4,0)
    tabs.CanvasPosition=Vector2.new(math.max(0,focus-leftW+8)*U.windowScale,0)
    f.Position=offset(8,62)
    f.Size=offset(leftW,ch-70)
    f.ScrollingDirection=Enum.ScrollingDirection.Y
    if zone=="feats" then
        feats(f,leftW,{Found=found,Variants=variants})
        return
    end
    -- Selected pet panel.
    local detailH=math.min(549,ch-28)
    local detail=create("Frame",field,{Name="Detail",Position=offset(leftW+12,math.floor((ch-detailH)/2)),
        Size=offset(detailW,detailH),BorderSizePixel=0,Rotation=1.7})
    local spin
    local function show(id)
        if spin then spin:Disconnect() spin=nil end
        detail:ClearAllChildren()
        if not id then
            finish(detail,"3a3352",16)
            label(detail,zone==0 and "Limited pets" or "Pick a card",.08,.42,.84,.08,"d7d0f0")
            return
        end
        local spec=C.Animals[id]
        local isKnown=found[tostring(id)]
        local rift=C.Rift.pets[id]
        local tint=C.Colors[spec[4]]
        finish(detail,tint,16)
        H.foil(detail,hex(tint),not U.reduced)
        H.pattern(detail,15).ImageTransparency=.91
        if id==C.Rift.dragon then
            label(detail,spec[2],.14,.02,.72,.09,"ffe596")
            for _,x in {.082,.918} do
                local moon=create("Frame",detail,{Name="Eclipse",AnchorPoint=Vector2.one*.5,Position=scale(x,.065),
                    Size=offset(18,18),BackgroundColor3=hex("130b24"),BorderSizePixel=0})
                K.corner(moon,999)
                K.stroke(moon,hex("ffccff"),2)
            end
        else
            label(detail,(isKnown or rift) and spec[2] or "???",.05,.02,.9,.09)
        end
        rarityBadge(detail,spec[4],.19,.112,.62,.063)
        local reward,rewardId=C.discovery(id,read("EventOrigins"))
        local stage=create("Frame",detail,{Position=scale(.05,.185),Size=scale(.9,reward and .315 or .42),BackgroundColor3=K.ink,BackgroundTransparency=.55,BorderSizePixel=0})
        K.corner(stage,14)
        UI.Sunburst(stage,math.min(detailW-15,detailH*(reward and .32 or .43)),{Transparency=.68,ZIndex=1})
        -- Build the interactive panel immediately. Only the current selection needs a live model.
        local placeholder=not rift and thumbnails:static(stage,spec[1],1)
        if placeholder and not isKnown then placeholder.ImageColor3=hex("1c1730") end
        if not isKnown and not rift then label(stage,"?",.38,.3,.24,.4).ZIndex=6 end
        local function preview()
            if not stage.Parent or not detail.Parent then return end
            local model=require(R.Content.Models).clone(spec[1],true)
            if not stage.Parent or not detail.Parent then model:Destroy() return end
            if placeholder and not require(R.Content.Models).visible(model) then model:Destroy() return end
            if placeholder then placeholder:Destroy() end
            local view=portrait(stage,model,false)
            view.Size=scale(1,1)
            view.Position=scale(0,0)
            -- The stage is taller than a card, so pull the camera back to fit the whole body.
            local focus=model:GetBoundingBox().Position
            local cam=view.CurrentCamera
            cam.CFrame=CFrame.lookAt(focus+(cam.CFrame.Position-focus)*1.55,focus)
            if not isKnown and not rift then
                view.ImageColor3=hex("1c1730")
            else
                local base=model:GetPivot()
                local center=model:GetBoundingBox().Position
                spin=Run.RenderStepped:Connect(function()
                    if not stage.Parent then spin:Disconnect() return end
                    local a=U.reduced and 0 or os.clock()*.8
                    model:PivotTo(CFrame.new(center)*CFrame.Angles(0,a,0)*CFrame.new(-center)*base)
                end)
            end
        end
        if rift then
            stage.BackgroundColor3=hex("140932")
            stage.BackgroundTransparency=.05
            require(R.RanchMenu).preview(stage,{id,1,2},0,0,detailW*.9,detailH*.315,false,U)
        elseif isKnown or not placeholder then task.defer(preview) end
        local stats=create("Frame",detail,{Position=scale(.05,reward and .515 or .63),Size=scale(.9,reward and .175 or .22),BackgroundColor3=K.ink,BackgroundTransparency=.35,BorderSizePixel=0})
        K.corner(stats,12)
        local home,hint,event=origin(id)
        local place=event and "Event" or "Biome"
        local owned=0
        local lastMutation=C.Rift.canApply(spec) and #C.Mutations or C.Rift.mutation-1
        for j=2,lastMutation do if variants["a"..id.."m"..j] then owned+=1 end end
        local rows=isKnown and {{"Income",event and "Grows by biome" or "$"..N.fmt(spec[3]).."/s","9dff6e"},{place,home,"ffffff"},{"Variants",owned.." / "..(lastMutation-1),"ffef5c"}}
            or {{place,home,"ffffff"},{"Hint",hint,"d7d0f0"}}
        if rift then
            local source=read("EventOrigins")[tostring(id)] or C.Rift.nextZone(read("Rift")) or C.highest(attr("Speed"))
            local income=C.base({id,[9]=source})
            rows={{"Hatch odds",rift.odds.."%","ffe596"},{"Base income","$"..N.fmt(income).."/s","9dff6e"},{"Biome",C.Zones[source].name,"fafaff"}}
        end
        for r,row in rows do
            local y=.06+(r-1)*.31
            local k=label(stats,row[1],.06,y,.4,.26,"cfc8ea")
            k.TextXAlignment=Enum.TextXAlignment.Left
            local v=label(stats,row[2],.42,y,.52,.26,row[3])
            v.TextXAlignment=Enum.TextXAlignment.Right
        end
        -- Variant dots: lit when that mutation was ever found. Pointing at one names it.
        local summary=owned>0 and "Variants found" or "No variants yet"
        local legend=label(detail,summary,.05,reward and .756 or .945,.9,.045,"e8e2ff")
        local count=lastMutation-1
        local step=1/count
        for j=2,lastMutation do
            local m=C.Mutations[j]
            local lit=variants["a"..id.."m"..j]
            local dot=create("TextButton",detail,{Name=m[1],Text="",AutoButtonColor=false,AnchorPoint=Vector2.new(.5,.5),Position=scale(.08+(j-2)*step*.84+step*.42,reward and .726 or .91),
                Size=offset(20,20),BackgroundColor3=lit and hex(m[3]) or hex("2b2638"),BorderSizePixel=0})
            local function name()
                legend.Text=m[1]
                legend.TextColor3=hex(m[3])
            end
            dot.MouseEnter:Connect(name)
            dot.Activated:Connect(name)
            dot.MouseLeave:Connect(function()
                legend.Text=summary
                legend.TextColor3=hex("e8e2ff")
            end)
            K.corner(dot,999)
            K.stroke(dot,K.ink,2)
            if lit and j==5 then K.rainbow(create("UIGradient",dot,{})) end
        end
        if not reward then return end
        local done=claims[reward.key]
        local ready=isKnown and not done
        local strip=create("Frame",detail,{Name="Rewards",Position=scale(.05,.81),Size=scale(.9,.069),
            BackgroundColor3=K.ink,BackgroundTransparency=.22,BorderSizePixel=0})
        K.corner(strip,10)
        local side=math.floor(detailH*.061)
        if reward.zone=="rift" then
            label(strip,isKnown and "Index reward  +$"..N.fmt(reward.cash) or "Discover at the incubator",.04,.14,.92,.72,"9dff6e")
        elseif reward.zone=="event" and not isKnown then
            label(strip,"Grows by biome",.04,.14,.92,.72,"9dff6e")
        else
            H.image(strip,H.icons.Cash,scale(.085,.5),side,-8)
            H.image(strip,H.icons.Speed,scale(.575,.5),side,-8)
            label(strip,"+$"..N.fmt(reward.cash),.16,.14,.32,.72,"9dff6e").AutoLocalize=false
            label(strip,"+"..N.fmt(reward.speed),.65,.14,.32,.72,"64eaff").AutoLocalize=false
        end
        local b=UI.Button(detail,{Name="ClaimRewards",Text=done and "Claimed" or ready and "Claim Rewards" or "Locked",
            Theme=ready and "green" or "gray",Style="Chunky",Size=Vector2.new(detailW*.9,detailH*.091),
            Position=scale(.5,.938),TextSize=23,TextHeight=.72,TextThickness=2.6,ZIndex=8})
        b.Active=ready==true
        b.Selectable=b.Active
        if ready then
            Motion.BindButton(b,1.035,nil,function() signal:FireServer("Claim",rewardId) end)
        end
    end
    if zone==0 then
        show(nil)
        limited(f,leftW,8)
        return
    end
    -- Card grid.
    local roster=bonus and bonusList(bonus,found) or C.Zones[zone].animals
    local top=0
    if bonus then
        local strip=create("Frame",f,{Name="Bonus",Position=offset(4,4),Size=offset(leftW-20,32),BackgroundColor3=hex(bonus.tint),BorderSizePixel=0})
        K.corner(strip,12)
        label(strip,zone=="rift" and "RIFT EXCLUSIVE  •  Rift Incubator" or "Bonus  •  Not needed for the index",.03,.12,.94,.76,"fff3b0")
        top=36
    end
    local columns=math.max(2,math.floor((leftW-8)/128))
    if zone=="rift" then columns=math.min(columns,3) end
    local cardW=math.floor((leftW-8)/columns)
    local cardH=math.floor(cardW*1.16)
    if zone=="rift" and columns==3 then cardH=math.min(cardH,math.floor((ch-top-96)/2)) end
    local cards={}
    local function select(id)
        U.indexPet=id
        if not detail.Parent then return end
        for cid,card in cards do
            if not card.Parent then continue end
            card.UIStroke.Color=cid==id and K.white or K.ink
            card.UIStroke.Thickness=cid==id and 4 or 3
        end
        show(id)
    end
    for i,id in roster do
        local spec=C.Animals[id]
        local isKnown=found[tostring(id)]
        local gap=zone=="rift" and columns==3 and i>3 and cardW*.5 or 0
        local card=button(f,"Card"..id,C.Colors[spec[4]],
            offset(4+gap+(i-1)%columns*cardW,top+4+math.floor((i-1)/columns)*(cardH+6)),offset(cardW-8,cardH),function() select(id) end)
        cards[id]=card
        H.pattern(card,12).ImageTransparency=.91
        UI.Sunburst(card,cardW-12,{Position=scale(.5,.34),Transparency=.78,ZIndex=1})
        local slot=H.box(card,"Specimen",scale(.04,.01),scale(.92,.6))
        local pet=C.Rift.pets[id] and require(R.RanchMenu).preview(slot,{id,1,2},0,0,(cardW-8)*.92,cardH*.6,false,U)
            or thumbnails:attach(slot,spec[1],1,function()
            local view=petView(slot,id)
            view.Size=scale(1,1)
            view.Position=scale(0,0)
            return view
        end)
        if not isKnown and not C.Rift.pets[id] then
            pet.ImageColor3=hex("1c1730")
            label(card,"?",.36,.2,.28,.3,"b8b0d8").ZIndex=5
        end
        label(card,(isKnown or C.Rift.pets[id]) and spec[2] or "???",.04,.605,.92,.17)
        if C.Rift.pets[id] then
            label(card,(isKnown and "✓  " or "")..C.Rift.pets[id].odds.."%",.045,.79,.91,.175,"ffe596")
        else rarityBadge(card,spec[4],.045,.79,.91,.175) end
    end
    local y=top+8+math.ceil(#roster/columns)*(cardH+6)
    f.CanvasSize=offset(0,y+6)
    local chosen=U.indexPet
    if not chosen or not table.find(roster,chosen) then chosen=roster[1] end
    select(chosen)
    if focusReward and cards[chosen] then
        local center=cards[chosen].Position.Y.Offset+cardH/2
        f.CanvasPosition=Vector2.new(0,math.max(0,center-(ch-70)/2)*U.windowScale)
    end
end
-- Client SurfaceGuis keep the button clickable and follow streamed boards.
local boards={}
local function mount(face)
    if not (face.Name=="MillBoard" or face.Name=="RanchBoard") or boards[face] then return end
    if not face:IsA("BasePart") or not face:IsDescendantOf(workspace) then return end
    local kind=face.Name=="MillBoard" and "Mill" or "Ranch"
    local ranch=kind=="Ranch"
    local limit=ranch and #C.RanchSlots or #C.Economy
    local record={}
    boards[face]=record
    for _,side in {Enum.NormalId.Front,Enum.NormalId.Back} do
        local sign=create("SurfaceGui",p.PlayerGui,{Name=kind.."Upgrade",Adornee=face,Face=side,Active=true,
            ResetOnSpawn=false,CanvasSize=Vector2.new(720,420),LightInfluence=0,MaxDistance=72})
        sign.RootLocalizationTable=H.locale
        local plate=H.box(sign,"Panel",scale(.015,.02),scale(.97,.96),H.navy,38,0)
        UI.Stroke(plate,H.ink,8)
        H.pattern(plate,36)
        local top=label(sign,"",.04,.034,.92,.257)
        top.UIStroke.Thickness=9
        local tier=label(sign,"",.05,.323,.9,.205,"94ff44")
        tier.UIStroke.Thickness=7
        local buy=button(sign,"Buy","82ff23",scale(.09,.595),scale(.82,.343),function()
            -- The pen folder is the source of truth; the board's Slot attribute can be stale in the saved place.
            if not face.Parent or tostring(attr("Pen"))~=face.Parent.Name then U.message("Visit your own ranch to upgrade") return end
            local level=face:GetAttribute("Level")
            if level and level<limit then signal:FireServer(kind,level+1) end
        end)
        buy.UIStroke.Thickness=7
        studs(buy)
        local price=label(buy,"",.05,.035,.9,.93)
        price.UIStroke.Thickness=9
        table.insert(record,{sign,tier,buy,price,top})
    end
    local function refreshBoard()
        local level=face:GetAttribute("Level") or 1
        local max=level>=limit
        for _,row in ipairs(record) do
            -- Name the gain, not just the level: slots for the ranch, Speed per step for the mill.
            local function worth(l) return ranch and C.RanchSlots[l].." slots" or "+"..N.fmt(C.training(l,attr("Trail") or 0)).." Speed" end
            -- Level 0: a new player has no treadmill yet.
            row[5].Text=ranch and "Upgrade Ranch" or level>0 and "Upgrade Treadmill" or "Buy Treadmill"
            row[2].Text=max and "Lv "..level.."  •  "..worth(level) or level>0 and worth(level).."  →  "..worth(level+1) or worth(1)
            row[3].BackgroundColor3=hex(max and "ffcf44" or "82ff23")
            row[4].Text=max and "MAX" or "$"..N.fmt(C.cost(kind,level+1))
        end
    end
    record.refresh=refreshBoard
    record.level=face:GetAttributeChangedSignal("Level"):Connect(refreshBoard)
    refreshBoard()
end
local function unmount(face)
    local record=boards[face]
    if not record then return end
    boards[face]=nil
    record.level:Disconnect()
    for _,row in ipairs(record) do row[1]:Destroy() end
end
task.spawn(function()
    local pens=workspace:WaitForChild("Expedition"):WaitForChild("Pens")
    pens.DescendantAdded:Connect(mount)
    pens.DescendantRemoving:Connect(unmount)
    p:GetAttributeChangedSignal("Trail"):Connect(function()
        for _,record in boards do record.refresh() end
    end)
    for _,pen in pens:GetChildren() do
        for _,v in pen:GetChildren() do mount(v) end
    end
end)
do
    local notice=label(canvas,"New pet added to the Index!",0,0,1,1)
    notice.Name="Discovery"
    notice.AnchorPoint=Vector2.new(.5,1)
    notice.Size=UDim2.new(.94,0,0,36)
    notice.ZIndex=22
    notice.UIStroke.Thickness=3
    notice.Visible=false
    create("UITextSizeConstraint",notice,{MaxTextSize=28})
    local card
    function U.capture(id,isNew)
        if card then card:Destroy() end
        local pet=C.Animals[id]
        local current=tile(canvas,C.Colors[pet[4]],0,0,96,98)
        card=current
        current.Name="CapturedPet"
        current.AnchorPoint=Vector2.new(.5,1)
        current.ZIndex=21
        local zoom=Instance.new("UIScale",current)
        local function layout()
            local y=U.extra.Visible and U.extra.Position.Y.Offset-34 or U.action.Visible and U.action.Position.Y.Offset-34
                or dock.Position.Y.Offset-dock.Size.Y.Offset-9
            notice.Position=UDim2.new(.5,0,1,y)
            notice.Size=offset(math.min(690,canvas.Size.X.Offset-(U.compact and 36 or 588)),34)
            current.Position=UDim2.new(.5,0,1,y-(isNew and 40 or 0))
        end
        notice.Visible=isNew
        layout()
        local follow=Run.RenderStepped:Connect(layout)
        current.Destroying:Once(function() follow:Disconnect() end)
        label(current,pet[2],.04,.025,.92,.235).ZIndex=3
        if not U.reduced then
            zoom.Scale=.7
            TS:Create(zoom,TweenInfo.new(.24,Enum.EasingStyle.Back),{Scale=1}):Play()
        end
        task.delay(2.4,function()
            if card~=current then return end
            notice.Visible=false
            if not U.reduced then tween(zoom,.17,{Scale=.01}) task.wait(.18) end
            if card==current then current:Destroy() card=nil end
        end)
        local model=require(R.Content.Models).clone(pet[1],true)
        if card~=current then model:Destroy() return end
        local view=portrait(current,model,false)
        view.Size=scale(.95,.73)
        view.Position=scale(.025,.25)
        view.ZIndex=2
    end
end
local RiftMenu=require(R.RiftMenu)
RiftMenu.bind(U)
local titles={Rift="Rift Incubator",Mutate="Mutation items",Shop="Shop",Trails="Shop",Gift="7-Day Rewards",Index="Index",Settings="Settings"}
local function settings(field)
    local function option(i,name,caption,enabled,change)
        local y=12+(i-1)*88
        local row=H.box(field,name,offset(12,y),UDim2.new(1,-24,0,78),hex("242d43"),17,2)
        H.text(row,"Label",caption,offset(18,9),offset(292,60),26,K.white,Enum.TextXAlignment.Left)
        local b
        local function update()
            local on=enabled()
            UI.Recolor(b,on and "green" or "gray")
            UI.SetButtonText(b,name=="Effects" and (on and "Full" or "Low") or (on and "On" or "Off"))
        end
        b=H.action(row,"Toggle","Off","gray",UDim2.new(1,-91,.5,0),152,58,25,function()
            change()
            update()
        end)
        update()
        if name=="Slow" then
            local conn=p:GetAttributeChangedSignal("Slow"):Connect(update)
            row.Destroying:Once(function() conn:Disconnect() end)
        end
    end
    option(1,"Auto","Auto drill",function() return U.auto end,function() U.auto=not U.auto end)
    option(2,"Slow","Slow mode",function() return attr("Slow") end,function() signal:FireServer("Slow") end)
    option(3,"Effects","Effects",function() return not U.reduced end,function()
        U.reduced=not U.reduced
        K.setReduced(U.reduced)
        U.syncIndexMotion()
    end)
    option(4,"Music","Music",function() return not U.muted end,function()
        U.muted=not U.muted
        if U.musicChanged then U.musicChanged(not U.muted) end
    end)
end
function U.open(mode,keep,stall)
    if U.hatching or not attr("Tier") then return end
    local focusReward=mode=="Index" and U.menu~="Index" and not keep
    if focusReward then
        local pet,zone=oldestReward()
        if pet then U.indexPet,U.indexZone=pet,zone else focusReward=false end
    end
    local isRanch=mode=="Ranch" or mode=="Pack"
    if attr("Danger") and isRanch then U.message("Return safely before making changes") return end
    U.close()
    U.menu=mode
    U.drill.Visible=false
    if not keep then U.toast.Text="" end
    overlay.Visible=true
    overlay.Parent=gui
    canvas.Visible=false
    dock:ClearAllChildren()
    if isRanch then
        U.ranch=require(R.RanchMenu).open(overlay,U,mode=="Pack")
        return
    end
    U.window=true
    U.stall=stall
    toastFrame.Parent=gui
    toastFrame.UIScale.Scale=math.min(1,gui.AbsoluteSize.X/640)
    if not U.reduced then
        U.focus=create("BlurEffect",game.Lighting,{Name="MenuFocus",Size=0})
        tween(U.focus,.18,{Size=18})
    end
    local store=mode=="Shop" or mode=="Trails"
    local portraitMode=gui.AbsoluteSize.X<gui.AbsoluteSize.Y
    local w,h=920,566
    if mode=="Rift" or mode=="Mutate" then w,h=portraitMode and 600 or 942,portraitMode and 840 or 578
    elseif mode=="Gift" then w,h=750,424
    elseif mode=="Settings" then w,h=548,442
    elseif mode=="Index" then w,h=portraitMode and 695 or 980,portraitMode and 822 or 591
    elseif portraitMode then w,h=608,686 end
    U.windowScale=math.min(gui.AbsoluteSize.X/(w+86),gui.AbsoluteSize.Y/(h+(U.phone and 74 or 111)),1.38)
    local panel,field=H.window(overlay,U,mode,titles[mode],w,h,U.windowScale,keep)
    local cw,ch=field.Size.X.Offset,field.Size.Y.Offset
    if store or mode=="Index" then
        local _,money=K.pill(panel,UDim2.new(1,-237,0,3),offset(165,43),H.navy)
        H.image(money,H.icons.Coin,offset(13,17),37,-10)
        U.title=label(money,"$"..N.fmt(attr("Cash") or "0"),.21,.09,.75,.82,"a4ff57")
        U.title.AutoLocalize=false
    end
    if store then
        local x=portraitMode and 83 or 269
        local stride=portraitMode and 221 or 156
        for i,k in {"Shop","Trails"} do
            local active=mode==k
            local t=H.action(panel,k,i==1 and "Drills" or "Trails",active and "Shop" or "Settings",
                offset(x+(i-.5)*stride,portraitMode and 82 or 23),stride-9,portraitMode and 58 or 50,25,function()
                    if not active then U.open(k,nil,stall) end
                end)
            t.Name=k.."Tab"
        end
    end
    local f=create("ScrollingFrame",field,{Name="Items",Position=offset(3,3),Size=offset(cw-6,ch-6),BackgroundTransparency=1,
        BorderSizePixel=0,ScrollBarThickness=8,CanvasSize=offset(0,0),ScrollBarImageColor3=hex("49dfff")})
    U.scroll=f
    if mode=="Rift" or mode=="Mutate" then
        f.Visible=false
        RiftMenu.draw(U,field,cw,ch)
    elseif mode=="Gift" then
        f.Visible=false
    elseif mode=="Settings" then
        f.Visible=false
        settings(field)
    elseif mode=="Index" then index(field,cw,ch,f,focusReward)
    else shop(f,cw-6,ch-6,mode=="Trails") end
    if keep then f.CanvasPosition=keep end
end
layoutNav=H.navigation(canvas,U)
do
    local badge=create("Frame",canvas.Index,{Name="Unclaimed",AnchorPoint=Vector2.new(.5,.5),
        Position=scale(.965,.05),Size=offset(37,37),BackgroundColor3=hex("ff2449"),BorderSizePixel=0,ZIndex=18,Visible=false})
    K.corner(badge,999)
    K.stroke(badge,hex("580d24"),3)
    local count=label(badge,"",.06,.08,.88,.8)
    count.ZIndex=19
    count.UIStroke.Color=hex("580d24")
    local button=canvas.Index
    local zoom=button.ButtonScale
    local pulse=create("UIScale",badge,{Name="Pulse"})
    local halo=create("Frame",button,{Name="RewardRipple",AnchorPoint=badge.AnchorPoint,
        Position=badge.Position,BackgroundColor3=badge.BackgroundColor3,BorderSizePixel=0,ZIndex=17,Visible=false})
    K.corner(halo,999)
    local over,pressed=false,false
    local hover=TweenInfo.new(.34,Enum.EasingStyle.Elastic,Enum.EasingDirection.Out)
    local function respond()
        local active=badge.Visible and not U.reduced
        local target=active and (pressed and .92 or over and 1.05) or 1
        TS:Create(zoom,active and (pressed and Motion.PRESS or hover) or Motion.HOVER,{Scale=target}):Play()
    end
    button.MouseEnter:Connect(function() over=true respond() end)
    button.MouseLeave:Connect(function() over=false pressed=false respond() end)
    button.MouseButton1Down:Connect(function() pressed=true respond() end)
    button.MouseButton1Up:Connect(function() pressed=false respond() end)

    -- At 60 fps the badge compresses for four frames, then rebounds over eighteen.
    local elapsed=0
    local function resetPulse()
        elapsed=0
        pulse.Scale=1
        halo.Visible=false
        respond()
    end
    local function animate(dt)
        elapsed+=dt
        local t=elapsed-5.4
        if t<0 then return end
        if t<.067 then
            pulse.Scale=1-.14*math.sin(t/.067*math.pi/2)
        elseif t<.39 then
            local u=(t-.067)/.323
            pulse.Scale=1-.14*math.exp(-4*u)*math.cos(3*math.pi*u)
            local size=37*(1.12+.55*(1-(1-u)^2))
            halo.Size=offset(size,size)
            halo.BackgroundTransparency=.22+.78*u
            halo.Visible=true
        else
            pulse.Scale=1
            halo.Visible=false
            elapsed=t
        end
    end
    local connection
    local function syncMotion()
        if badge.Visible and not U.reduced then
            if not connection then
                respond()
                connection=Run.RenderStepped:Connect(animate)
            end
        elseif connection then
            connection:Disconnect()
            connection=nil
            resetPulse()
        end
    end
    U.syncIndexMotion=syncMotion
    local function updateBadge()
        local found,claims=read("Found"),read("Claims")
        local n=0
        for _,reward in C.Rewards do
            if not claims[reward.key] and C.eligible(reward,found) then n+=1 end
        end
        count.Text=tostring(n)
        badge.Visible=n>0
        syncMotion()
    end
    p:GetAttributeChangedSignal("Found"):Connect(updateBadge)
    p:GetAttributeChangedSignal("Claims"):Connect(updateBadge)
    updateBadge()
end
-- Two future shortcuts fit between the event panel and Ranch.
local shortcuts=H.box(canvas,"RewardSlots",UDim2.new(1,-204,0,122),offset(184,76))
shortcuts.Visible=false
-- Put the carried animal down. The server allows it C.DropDelay seconds after the pickup.
local nextDrop=0
local function dropWait()
    return (attr("CarryAt") or 0)+(C.DropDelay or 3)-workspace:GetServerTimeNow()
end
local function drop()
    if U.menu or not attr("Danger") or not attr("CarryAt") or dropWait()>0 or os.clock()<nextDrop then return end
    nextDrop=os.clock()+.4
    signal:FireServer("Drop")
end
U.drop=H.action(canvas,"Drop",nil,"Ranch",scale(.9,.6),158,54,24,drop)
U.drop.Visible=false
local dropChip=H.box(U.drop,"Key",offset(11,9),offset(34,34),H.navy,10,12)
local dropKey=H.text(dropChip,"Caption","",offset(2,2),offset(30,30),21)
dropKey.AutoLocalize=false
local dropVerb=H.text(U.drop,"Verb","Drop",offset(48,4),offset(100,42),24)
local dropLook
local function dropControl()
    local carrying=attr("Danger")~=nil and attr("CarryAt")~=nil
    if U.drop.Visible~=carrying then U.drop.Visible=carrying end
    if not carrying then dropLook=nil return end
    local wait=math.ceil(dropWait())
    local mode=input.PreferredInput
    local text=wait>0 and tostring(wait) or U.console and "B" or mode==Enum.PreferredInput.Touch and "" or mode==Enum.PreferredInput.Gamepad and "B" or "G"
    if text==dropLook then return end
    dropLook=text
    UI.Recolor(U.drop,wait>0 and "gray" or "yellow")
    dropKey.Text=text
    dropChip.Visible=text~=""
    dropVerb.Position=offset(text~="" and 48 or 9,4)
    dropVerb.Size=offset(text~="" and 100 or 140,42)
end
input.InputBegan:Connect(function(key,consumed)
    if consumed then return end
    if key.KeyCode==Enum.KeyCode.ButtonB and U.menu then U.close() return end
    if key.KeyCode==Enum.KeyCode.G or key.KeyCode==Enum.KeyCode.ButtonB then drop() end
end)
-- Event pill. U.eventChanged(id,phase,event) runs on every change of the event or of its phase ("next",
-- "soon", "active"); U.eventWarning(id) runs once when the last ten seconds begin. U.event keeps the current state.
local showEvent=H.event(canvas,U)
task.defer(function()
    local last
    while gui.Parent do
        local e,phase,left=Clock.focus()
        if e then
            local spec=Clock.events[e.id]
            showEvent({id=e.id,name=spec.name,color=spec.color,detail=spec.detail,length=e.ends-e.starts},phase,left)
            local state=e.id..phase..e.starts
            if state~=last then
                last=state
                U.event={id=e.id,phase=phase,starts=e.starts,ends=e.ends}
                if U.eventChanged then task.spawn(U.eventChanged,e.id,phase,U.event) end
                if phase=="soon" and U.eventWarning then task.spawn(U.eventWarning,e.id) end
            end
        else showEvent() end
        -- Wake just after the next whole second.
        task.wait(e and math.clamp(left%1+.02,.05,.5) or 1)
    end
end)
local function drilling(event,player,pos,_,hp,_,_,_,duration)
    if event=="Hit" and player==p and hp=="0" then
        U.cracked={pos=pos,till=os.clock()+duration+C.HatchLock+1}
    end
end
task.spawn(function()
    -- The first listener receives everything sent while loading, and that must be ExpeditionClient.
    -- It assigns U.musicChanged after it has connected.
    while not U.musicChanged do task.wait(.2) end
    signal.OnClientEvent:Connect(drilling)
end)
require(R.Titles)
resize()
local function money()
    for _,update in drillButtons do update() end
    local cash="$"..N.fmt(attr("Cash") or "0")
    lastIncome=tonumber(attr("Income") or "0") or 0
    setCash(attr("Cash") or "0")
    local ru=game.LocalizationService.RobloxLocaleId:sub(1,2)=="ru"
    cashRate.Text="+"..N.fmt(attr("Income") or "0")..(ru and "/с" or "/s")
    if U.ranch then U.ranch:updateIncome() end
    if U.title then U.title.Text=cash end
end
for _,k in {"Cash","Income"} do p:GetAttributeChangedSignal(k):Connect(money) end
local queued=false
local function refresh()
    if queued then return end
    queued=true
    task.defer(function()
        queued=false
        hotbar()
        if U.ranch then
            if attr("Danger") then U.close() else U.ranch:refresh() end
        elseif U.menu then U.open(U.menu,U.scroll.CanvasPosition,U.stall) end
    end)
end
for _,k in {"Revision","Bag","DrillSet","TrailSet","Tier","Trail","Selected","Danger","Owned","Claims","Mill","Ranch","Found","Carry","EventOrigins","Rift"} do
    p:GetAttributeChangedSignal(k):Connect(refresh)
end
-- Counters change with every cracked egg, so only an open achievement page follows them.
for _,k in {"Feats","Title"} do
    p:GetAttributeChangedSignal(k):Connect(function()
        if U.menu=="Index" and U.indexZone=="feats" then refresh() end
    end)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(refresh)
if game:GetService("RunService"):IsStudio() then
    local panel=create("Frame",canvas,{Name="StudioPanel",Visible=false,Active=true,ZIndex=30,
        AnchorPoint=Vector2.new(1,.5),Position=UDim2.new(1,-16,.5,0),Size=offset(340,314+math.ceil((#C.Mutations+1)/5)*42)})
    finish(panel,"39315d")
    local function caption(text,x,y,w,h,tint)
        local t=label(panel,text,0,0,1,1,tint)
        t.Position=offset(x,y)
        t.Size=offset(w,h)
        return t
    end
    local function field(name,y,w,placeholder,submit)
        local box=create("TextBox",panel,{Name=name=="Spawn" and "Species" or name,Position=offset(16,y),Size=offset(w,38),
            BackgroundColor3=hex("201c39"),BorderSizePixel=0,Text="",PlaceholderText=placeholder,
            ClearTextOnFocus=false,Font=Enum.Font.GothamMedium,TextSize=16,TextColor3=hex("ffffff"),
            PlaceholderColor3=hex("c8c0db")})
        create("UICorner",box,{CornerRadius=UDim.new(0,8)})
        box.FocusLost:Connect(function(enter)
            if enter then submit(box.Text) end
        end)
        return box
    end
    local function control(text,x,y,w,color,callback)
        local b=button(panel,text,color,offset(x,y),offset(w,36),callback)
        return label(b,text,.04,.18,.92,.64)
    end
    function U.toggleStudio()
        panel.Visible=not panel.Visible
        if not panel.Visible then
            local focus=game:GetService("UserInputService"):GetFocusedTextBox()
            if focus and focus:IsDescendantOf(panel) then focus:ReleaseFocus() end
        end
    end
    caption("Studio  •  F4",16,12,146,26,"ffe576")
    control("×",289,9,35,"cd4875",U.toggleStudio)
    caption("Walk speed",16,49,102,18)
    local function setSpeed(text) signal:FireServer("Studio","Speed",tonumber(text)) end
    local speed=field("Speed",73,124,"Studs/s",setSpeed)
    control("Apply",151,74,79,"3788de",function() setSpeed(speed.Text) end)
    control("Reset",241,74,83,"7661c2",function()
        speed.Text=""
        signal:FireServer("Studio","Speed",false)
    end)
    local toggle=control("One-hit mining",16,125,308,"7052b8",function()
        signal:FireServer("Studio","OneHit")
    end)
    local function updateToggle()
        local on=p:GetAttribute("StudioOneHit")
        toggle.Text="One-hit mining  •  "..(on and "ON" or "OFF")
        toggle.TextColor3=hex(on and "83ff94" or "ffffff")
    end
    updateToggle()
    p:GetAttributeChangedSignal("StudioOneHit"):Connect(updateToggle)
    caption("Pet species",16,174,102,18)
    -- Mutation ID for the next spawn. 0 spawns one of each.
    local mutation=1
    local function spawnPet(text)
        if require(R.Content.RiftPreview)(text,U) then return end
        signal:FireServer("Studio","Spawn",text,mutation)
    end
    local species=field("Spawn",199,204,"e.g. Frosttusk",spawnPet)
    control("Spawn",231,200,93,"27ae81",function() spawnPet(species.Text) end)
    caption("Mutation",16,248,102,18)
    local chips={}
    local function choose(id)
        mutation=id
        for other,text in chips do
            local on=other==id
            text.Parent.BackgroundColor3=hex(on and "27ae81" or "201c39")
            text.TextColor3=hex(other>1 and not on and C.Mutations[other][3] or "ffffff")
        end
    end
    for i=1,C.Rift.mutation do
        local id=i<C.Rift.mutation and i or 0
        local name=id==0 and "All" or id==1 and "None" or C.Mutations[id][1]
        chips[id]=control(name,16+(i-1)%5*62.5,273+(i-1)//5*42,58,"201c39",function() choose(id) end)
    end
    choose(1)
    U.studioStatus=caption("Temporary session • No saves",14,278+math.ceil((#C.Mutations+1)/5)*42,312,21,"ffefac")
end
-- Stack the biome header, objective and toast without overlap.
local zoneFrame=create("Frame",canvas,{Name="Zone",AnchorPoint=Vector2.new(.5,0),Position=UDim2.new(.5,0,0,6),
    Size=offset(560,58),BackgroundTransparency=1,Visible=false})
local function zoneRow(name,y,h)
    return create("Frame",zoneFrame,{Name=name,BackgroundTransparency=1,Position=scale(0,y),Size=scale(1,h)})
end
local heading=zoneRow("Heading",0,.56)
local face=K.caption(label(heading,"",0,0,1,1),.065)
face.AutoLocalize=false
local zoneTitle=K.caption(label(heading,"",0,0,1,1),.09)
zoneTitle.FontFace=H.font
K.captionPair(face,zoneTitle,.11,.26)
local recommendation=zoneRow("Recommendation",.57,.43)
local prompt=K.caption(label(recommendation,"Recommended Speed:",0,0,1,1))
local zoneSpeed=K.caption(label(recommendation,"",0,0,1,1,"826aff"),.11,hex("110947"))
zoneSpeed.Font=Enum.Font.GothamBlack
zoneSpeed.AutoLocalize=false
local shoe=icon(zoneSpeed,"Speed",-.035,-.08,1,1.16)
shoe.AnchorPoint=Vector2.new(1,0)
create("UIAspectRatioConstraint",shoe,{AspectRatio=1.2,DominantAxis=Enum.DominantAxis.Height})
K.captionPair(prompt,zoneSpeed,.76,1.92)
shoe.Image="rbxassetid://98292714980053"
local zonePop=create("UIScale",zoneFrame,{})
function U.zoneBounds()
    if U.menu then return end
    if hintFrame.Visible or toastFrame.Visible then
        local bottom=toastFrame.Visible and toastFrame or hintFrame
        local inset=game:GetService("GuiService"):GetGuiInset()
        return math.max(hintFrame.AbsoluteSize.X,toastFrame.AbsoluteSize.X)*.5+10,bottom.AbsolutePosition.Y+bottom.AbsoluteSize.Y+inset.Y+5
    end
    if not zoneFrame.Visible then return end
    local width=math.max(face.TextBounds.X+zoneTitle.TextBounds.X,prompt.TextBounds.X+zoneSpeed.TextBounds.X+shoe.AbsoluteSize.X)
    local inset=game:GetService("GuiService"):GetGuiInset()
    return width*.5+14,zoneFrame.AbsolutePosition.Y+zoneFrame.AbsoluteSize.Y+inset.Y+6
end
local zoneTimer
function U.zone(index)
    if zoneTimer then
        task.cancel(zoneTimer)
        zoneTimer=nil
    end
    local z=C.Zones[index]
    zoneFrame.Visible=z~=nil
    if not z then return end
    zoneTimer=task.delay(3,function()
        zoneTimer=nil
        zoneFrame.Visible=false
    end)
    K.face(face,C.difficulty(index)[2])
    zoneTitle.Text=z.name
    zoneTitle.TextColor3=hex(z.color)
    zoneSpeed.Text=z.recommended=="0" and "any" or N.fmt(z.recommended)
    zoneSpeed.AutoLocalize=z.recommended=="0"
    zonePop.Scale=.7
    TS:Create(zonePop,TweenInfo.new(.3,Enum.EasingStyle.Back),{Scale=1}):Play()
end
game:GetService("RunService").RenderStepped:Connect(function()
    dropControl()
    if U.menu then
        toastFrame.Position=UDim2.new(.5,0,0,4)
        zoneFrame.Position=UDim2.new(.5,0,0,-200)
        return
    end
    local y=U.stackBelow and 148 or 9
    zoneFrame.Size=offset(math.min(560,canvas.Size.X.Offset-(U.stackBelow and 40 or 720)),58)
    if showing or U.awardActive then y+=50 end
    zoneFrame.Position=UDim2.new(.5,0,0,y)
    if zoneFrame.Visible then y+=64 end
    hintFrame.Position=UDim2.new(.5,0,0,y)
    y+=hintFrame.Visible and hintLook.height+9 or 0
    toastFrame.Position=UDim2.new(.5,0,0,y)
end)
resize()
refresh()
money()
return U
