local Players=game:GetService("Players")
local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Http=game:GetService("HttpService")
local p=Players.LocalPlayer
local C=require(R.Balance)
local cutter=require(R.Cutter)
local signal=R:WaitForChild("ExpeditionSignal")
local K=require(R.UiKit)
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
-- Candy surface from UiKit: solid colour, ink outline and a darker bottom lip.
local function finish(panel,color,radius)
    panel.BackgroundColor3=hex(color)
    panel.BorderSizePixel=0
    K.corner(panel,radius or 12)
    K.stroke(panel,K.ink,3)
    K.gloss(panel)
end
local function label(parent,text,x,y,w,h,tint)
    local t=create("TextLabel",parent,{BackgroundTransparency=1,Position=scale(x,y),Size=scale(w,h),
        Font=Enum.Font.FredokaOne,TextScaled=true,Text=text,TextColor3=hex(tint or "ffffff")})
    create("UIStroke",t,{Thickness=2.2,Color=K.ink})
    return t
end
local function rarityLabel(parent,rank,x,y,w,h)
    return K.rarity(label(parent,C.Tiers[rank],x,y,w,h),rank)
end
local function icon(parent,name,x,y,w,h)
    local img=create("ImageLabel",parent,{BackgroundTransparency=1,Image=icons:GetAttribute(name) or "",
        ScaleType=Enum.ScaleType.Fit,Size=scale(w,h),Position=scale(x,y)})
    if name~="Studs" then
        local symbols={Shop="$",Power="⚡",Speed="➜",CashIcon="$",Index="★",Inventory="◆",Trail="✦",LockClosed="?",House="⌂",Pets="♥",Star="★",Accept="✓",BlueGift="★"}
        local alt=label(img,symbols[name] or "✦",.04,.04,.92,.92,"fff48c")
        alt.Visible=not img.IsLoaded
        img:GetPropertyChangedSignal("IsLoaded"):Connect(function() alt.Visible=not img.IsLoaded end)
    end
    return img
end
local function button(parent,title,color,position,size,callback)
    local btn=create("TextButton",parent,{Name=title,Text="",Position=position,Size=size,AutoButtonColor=false})
    finish(btn,color)
    local sizeFx=Instance.new("UIScale",btn)
    btn.MouseEnter:Connect(function() tween(sizeFx,.12,{Scale=1.045}) end)
    btn.MouseLeave:Connect(function() tween(sizeFx,.12,{Scale=1}) end)
    btn.MouseButton1Down:Connect(function() tween(sizeFx,.08,{Scale=.94}) end)
    btn.Activated:Connect(function()
        tween(sizeFx,.1,{Scale=1})
        callback()
    end)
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
local canvas=create("Frame",gui,{Name="HUD",BackgroundTransparency=1})
local sizing=Instance.new("UIScale",canvas)
local U={gui=gui}
local function resize()
    local size=gui.AbsoluteSize
    local s=math.clamp(math.min(size.X/710,size.Y/630),.46,1.24)
    sizing.Scale=s
    canvas.Size=offset(size.X/s,size.Y/s)
    if U.action then
        local small=size.Y<550 or size.X<760
        U.wallet.Position=small and UDim2.new(1,-262,0,85) or UDim2.new(0,14,1,-104)
        U.action.Position=UDim2.new(.5,-111,1,-151)
        if U.menu then U.close() end
    end
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()
local N=require(R.Amount)
-- Wallet: money and Speed always visible bottom-left, as navy pills with an icon
-- badge, a counting value and a small rate line. Big jumps float a "+N" above.
U.wallet=create("Frame",canvas,{Name="Wallet",BackgroundTransparency=1,Position=UDim2.new(0,14,1,-104),Size=offset(248,92)})
local function wallet(y,iconName,badge,tint)
    local outer,inner=K.pill(U.wallet,offset(18,y),offset(228,42))
    local disc=create("Frame",U.wallet,{Position=offset(0,y-3),Size=offset(48,48),BackgroundColor3=hex(badge),ZIndex=2})
    finish(disc,badge,999)
    icon(disc,iconName,.14,.14,.72,.72).ZIndex=3
    local value=label(inner,"0",.17,.06,.55,.88,tint)
    value.TextXAlignment=Enum.TextXAlignment.Left
    local rate=label(inner,"",.7,.2,.28,.6,"d7e3ff")
    rate.TextXAlignment=Enum.TextXAlignment.Right
    rate.UIStroke.Thickness=1.6
    return value,rate,outer
end
local cashValue,cashRate,cashPill=wallet(2,"CashIcon","62d64a","9dff6e")
local speedValue,speedRate=wallet(50,"Speed","2fb6ff","8df3ff")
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
    local pattern=icon(card,"Studs",.01,.01,.98,.98)
    pattern.ImageTransparency=.78
    pattern.ScaleType=Enum.ScaleType.Tile
    pattern.TileSize=offset(37,37)
    Instance.new("UICorner",pattern)
end
local track=create("Frame",canvas,{Position=UDim2.new(.5,-178,0,5),Size=offset(356,36)})
track.Name="SpeedProgress"
track.Visible=false
local shown=track.Position
local hidden=UDim2.new(.5,-178,0,-68)
track.Position=hidden
local showing=false
function U.training(active)
    if active==showing then return end
    showing=active
    track.Visible=true
    local slide=tween(track,.18,{Position=active and shown or hidden})
    if not active then
        slide.Completed:Once(function()
            if not showing then track.Visible=false end
        end)
    end
end
finish(track,"49365b",16)
local fill=create("Frame",track,{Size=scale(0,1),BorderSizePixel=0,BackgroundColor3=hex("00ddfc")})
create("UICorner",fill,{CornerRadius=UDim.new(0,15)})
icon(track,"Speed",-.05,-.18,.16,1.36)
U.speed=label(track,"0 / 30 Speed",.09,.05,.86,.88)
local currentGoal
local changing=false
local function counters()
    local speed=attr("Speed") or "0"
    local goal=C.target(speed)
    U.speed.Text=N.fmt(speed).." / "..N.fmt(goal).."  Speed"
    setSpeed(speed)
    speedRate.Text="Speed"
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
p:GetAttributeChangedSignal("Speed"):Connect(counters)
counters()
-- Guidance pill: the objective line sits in a navy pill that sizes to its text and
-- pops whenever the objective changes. Toasts use a gold-edged pill below it.
local function hintPill(y,tint,edge,z)
    local outer,inner=K.pill(canvas,UDim2.new(.5,0,0,y),offset(200,40))
    outer.AnchorPoint=Vector2.new(.5,0)
    outer.Visible=false
    outer.ZIndex=z
    inner.UIStroke.Color=hex(edge)
    local t=create("TextLabel",inner,{BackgroundTransparency=1,Size=scale(1,1),Font=K.font,TextSize=21,TextColor3=hex(tint),Text="",ZIndex=z})
    create("UIStroke",t,{Thickness=2,Color=K.ink})
    local pop=create("UIScale",outer,{})
    local last=""
    t:GetPropertyChangedSignal("Text"):Connect(function()
        local text=t.Text
        outer.Visible=text~=""
        if text=="" or text==last then last=text return end
        last=text
        outer.Size=offset(math.min(620,t.TextBounds.X+46),40)
        pop.Scale=.85
        TS:Create(pop,TweenInfo.new(.25,Enum.EasingStyle.Back),{Scale=1}):Play()
    end)
    return t,outer
end
local hintFrame
U.hint,hintFrame=hintPill(46,"ffffff","7fd8ff",5)
local toastFrame
U.toast,toastFrame=hintPill(96,"ffed64","ffd24a",10)
local toastId=0
function U.message(text)
    toastId+=1
    local id=toastId
    U.toast.Text=text
    task.delay(2.1,function() if toastId==id then U.toast.Text="" end end)
end
U.action=button(canvas,"Interact","ffb332",UDim2.new(.5,-111,1,-127),offset(222,50),function() end)
U.action.Visible=false
U.extra=button(canvas,"Secondary","33c6fd",UDim2.new(.5,-111,1,-208),offset(222,47),function() if U.secondary then U.secondary() end end)
U.extra.Visible=false
U.extraText=label(U.extra,"",.04,.09,.92,.82)
U.verb=label(U.action,"",.04,.09,.92,.82)
local dock=create("Frame",canvas,{AnchorPoint=Vector2.new(.5,1),Position=UDim2.new(.5,0,1,-9),BackgroundTransparency=1})
function U.select(i)
    if not U.menu and not attr("Danger") then signal:FireServer("Select",i) end
end
local function petView(parent,id)
    local pet=C.Animals[id]
    return portrait(parent,require(R.Content.Models).clone(pet[1],true),false)
end
local function hotbar()
    dock:ClearAllChildren()
    local bag=read("Bag")
    local danger=attr("Danger")
    local count=danger and 1 or math.clamp(#bag+1,3,9)
    local tier=attr("Tier") or 1
    local stride=math.min(87,math.floor(canvas.Size.X.Offset*.68/count))
    dock.Size=offset(count*stride,78)
    for i=0,count-1 do
        local at=i==8 and math.max(8,attr("Selected") or 0) or i
        local a=bag[at]
        if danger then a={attr("Carry") or 1,attr("Variant") or 1} end
        local chosen=danger or at==(attr("Selected") or 0)
        local tile=button(dock,"Slot"..i,chosen and "3d3752" or "2b2638",offset(i*stride+3,0),offset(stride-7,77),function() U.select(at) end)
        tile.BackgroundTransparency=chosen and 0 or .12
        tile.UIStroke.Color=hex(danger and "ff354e" or chosen and "9fe26f" or "1c1730")
        tile.UIStroke.Thickness=chosen and 4 or 2
        if chosen then tile.UIScale.Scale=.88 tween(tile.UIScale,.18,{Scale=1.06}) end
        if a or i==0 then
            local spec=a and C.Animals[a[1]]
            local view=a and petView(tile,a[1]) or portrait(tile,cutter(tier),true)
            view.Size=scale(1,.79)
            view.Position=scale(0,.01)
            local name=label(tile,danger and "ESCAPE!" or (a and spec[2] or C.Drills[tier][1]),.02,.73,.96,.24)
            if a and not danger then
                K.rarity(name,spec[4])
                if spec[4]>=3 and not chosen then tile.UIStroke.Color=hex(C.Colors[spec[4]]) end
            end
            if a and a[2]>1 then label(tile,"★",.68,0,.32,.32,C.Mutations[a[2]][3]) end
        end
        if not danger then label(tile,tostring(i+1),-.02,-.04,.26,.29) end
    end
end
local overlay=create("Frame",canvas,{Name="Menu",Visible=false,Size=scale(1,1),ZIndex=8,BackgroundColor3=hex("180e32"),BackgroundTransparency=.48,Active=true})
local drillButtons={}
function U.close()
    table.clear(drillButtons)
    U.menu=nil
    U.scroll=nil
    U.title=nil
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
local function reveal(card,i)
    local endPos=card.Position
    local sizeFx=create("UIScale",card,{Scale=0})
    card.Position=endPos+offset(0,45)
    task.delay(.085*i,function()
        if not card.Parent then return end
        tween(card,.26,{Position=endPos})
        TS:Create(sizeFx,TweenInfo.new(.32,Enum.EasingStyle.Back),{Scale=1}):Play()
    end)
end
local pending={}
local playing=false
function U.milestone(z,chime)
    if not z then return end
    table.insert(pending,z)
    if playing then return end
    playing=true
    while #pending>0 do
        local zone=table.remove(pending,1)
        local banner=tile(canvas,"473578",0,0,388,86)
        banner.ZIndex=14
        banner.AnchorPoint=Vector2.new(.5,0)
        banner.Position=UDim2.new(.5,0,0,-100)
        icon(banner,"Speed",.02,.08,.2,.84)
        label(banner,N.fmt(zone.recommended).." SPEED!",.23,.04,.73,.51,"ffea62")
        label(banner,zone.name.."  •  Ready to explore",.19,.57,.79,.34,"acff92")
        tween(banner,.32,{Position=UDim2.new(.5,0,0,89)})
        chime("milestone")
        if not U.reduced then
            local colors={"ffcc27","fe659b","79f264","58efff","e496ff"}
            for i=1,36 do
                local dir=i%2==0 and 1 or -1
                local chip=create("Frame",canvas,{BackgroundColor3=hex(colors[i%5+1]),BorderSizePixel=0,ZIndex=13,
                    Position=UDim2.new(.5,dir*160,0,146),Size=offset(8,15)})
                local x=dir*math.random(90,323)
                tween(chip,.32,{Position=UDim2.new(.5,x,0,math.random(8,108)),Rotation=i*56})
                task.delay(.33,function()
                    TS:Create(chip,TweenInfo.new(math.random(74,115)/100,Enum.EasingStyle.Quad,Enum.EasingDirection.In),
                        {Position=UDim2.new(.5,x*1.17,0,math.random(255,450)),Rotation=i*92,BackgroundTransparency=1}):Play()
                    game.Debris:AddItem(chip,1.3)
                end)
            end
        end
        task.wait(2.1)
        tween(banner,.26,{Position=UDim2.new(.5,0,0,-100)})
        task.wait(.3)
        banner:Destroy()
    end
    playing=false
end
local function standings()
    local hall=workspace.Expedition:WaitForChild("Standings")
    for i,k in {"Money","Speed","Time"} do
        local tint=({"9af955","55ccff","ffb648"})[i]
        local gui=create("SurfaceGui",p.PlayerGui,{Name="Ranking"..k,Adornee=hall:WaitForChild(k),Face=Enum.NormalId.Front,
            CanvasSize=Vector2.new(760,700),ResetOnSpawn=false,LightInfluence=0,Active=true,MaxDistance=205})
        label(gui,({"MONEY","SPEED","PLAYTIME"})[i],.02,.001,.96,.116,tint)
        local scope=label(gui,"Loading…",.07,.117,.86,.057)
        local f=create("ScrollingFrame",gui,{Size=offset(732,416),Position=offset(14,132),Active=true,BackgroundTransparency=1,BorderSizePixel=0,ScrollBarThickness=14,ScrollBarImageColor3=hex(tint)})
        local personal=tile(gui,tint,16,565,728,119)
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
                local bar=create("Frame",f,{Size=offset(707,132),Position=offset(0,(j-1)*140),BackgroundColor3=hex(j%2==1 and "30275c" or "131436"),BorderSizePixel=0})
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
    local width=math.floor((w-18)/math.clamp(math.floor(w/200),3,4))
    f.CanvasSize=offset(#list*width+18,0)
    f.ScrollingDirection=Enum.ScrollingDirection.X
    for i,item in list do
        local rarity=trail and item[4] or C.drillTier(i)
        local locked=trail and i>unlocked+1
        local owned=(trail and i<=unlocked) or (not trail and read("DrillSet")[tostring(i)])
        local card=tile(f,C.Colors[rarity],11+(i-1)*width,12,width-14,h-33)
        if rarity>=3 and not U.reduced then K.shimmer(card,.3,.35) end
        label(card,item[1],.035,.02,.93,.12)
        -- A dark plate keeps the tier readable on a card of the same colour.
        local plate=create("Frame",card,{Position=scale(.09,.142),Size=scale(.82,.09),BackgroundColor3=K.ink,BackgroundTransparency=.1,BorderSizePixel=0})
        K.corner(plate,999)
        K.rarity(rarityLabel(plate,rarity,.05,.06,.9,.88),rarity,true)
        -- Upgrade size against what is equipped now, so a step up reads at a glance.
        if i>equipped and (not trail or equipped>0) then
            local gain=trail and string.format("%.2fx vs now",item[3]/(equipped>0 and list[equipped][3] or 1))
                or "x"..string.format("%.1f",N.ratio(item[2],list[equipped][2])).." damage"
            local chip=create("Frame",card,{Position=scale(.14,.535),Size=scale(.72,.07),BackgroundColor3=K.ink,BackgroundTransparency=.25,BorderSizePixel=0})
            K.corner(chip,999)
            label(chip,gain,.05,.06,.9,.88,"9fe26f")
        end
        if i==(unlocked or 0)+1 and not owned then
            local badge=create("Frame",card,{AnchorPoint=Vector2.new(.5,.5),Position=scale(.86,.035),Size=offset(58,26),Rotation=8,BackgroundColor3=K.active,BorderSizePixel=0,ZIndex=3})
            finish(badge,"9fe26f",999)
            label(badge,"NEXT",.08,.08,.84,.84).ZIndex=4
        end
        if trail then icon(card,item[2],.06,.22,.88,.38)
        else
            local view=portrait(card,cutter(i),true)
            view.Position=scale(.01,.22)
            view.Size=scale(.98,.39)
        end
        if locked then icon(card,"LockClosed",.69,.39,.26,.22) end
        icon(card,trail and "Speed" or "Power",.065,.61,.21,.14)
        label(card,trail and "×"..item[3].." Gain" or N.fmt(item[2]).." DMG",.28,.615,.69,.14,"fff984")
        local price="$"..N.fmt(C.cost(kind,i))
        local text=i==equipped and "Equipped" or owned and "Equip" or price
        local buy=cta(card,text,locked and "786e89" or i==equipped and "ffb129" or owned and "36caff" or "76f33c",function()
            if not owned and not locked and N.less(attr("Cash") or "0",C.cost(kind,i)) then return end
            if locked then U.message("Unlock "..list[unlocked+1][1].." first") elseif i~=equipped then signal:FireServer(kind,i) end
        end)
        if not owned and not locked and i~=equipped then
            local lock=create("ImageLabel",buy,{Name="PriceLock",BackgroundTransparency=1,
                Image=icons:GetAttribute("LockClosed"),ScaleType=Enum.ScaleType.Fit,
                Position=scale(.045,.16),Size=scale(.2,.68)})
            local caption=buy:FindFirstChildOfClass("TextLabel")
            local cost=C.cost(kind,i)
            local function update()
                local canBuy=not N.less(attr("Cash") or "0",cost)
                buy.Interactable=canBuy
                buy.Selectable=canBuy
                buy.BackgroundColor3=hex(canBuy and "76f33c" or "858596")
                local sheen=buy:FindFirstChild("Shimmer")
                if canBuy and not sheen and not U.reduced then K.shimmer(buy,.55,.8) elseif not canBuy and sheen then sheen:Destroy() end
                if not canBuy then buy.UIScale.Scale=1 end
                lock.Visible=not canBuy
                caption.Position=scale(canBuy and .04 or .26,.09)
                caption.Size=scale(canBuy and .92 or .7,.82)
            end
            table.insert(drillButtons,update)
            update()
        end
    end
    f.CanvasPosition=Vector2.new(math.max(0,unlocked-1)*width*sizing.Scale,0)
    -- Page arrows on the field edges for mouse users.
    local field=f.Parent
    for side=-1,1,2 do
        local b=button(field,side<0 and "PrevPage" or "NextPage","26304f",UDim2.new(side<0 and 0 or 1,side<0 and -14 or -32,.5,-23),offset(46,46),function()
            local step=width*2*sizing.Scale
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
local function index(field,cw,ch,f)
    local found,variants,claims=read("Found"),read("Variants"),read("Claims")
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
    -- Collection progress bar on the frame header.
    local barW=math.floor(panel.Size.X.Offset*.3)
    local _,track=K.pill(panel,UDim2.new(.5,-barW/2-40,0,15),offset(barW,34))
    local fillBar=create("Frame",track,{Size=scale(total>0 and known/total or 0,1),BackgroundColor3=K.active,BorderSizePixel=0})
    K.corner(fillBar,999)
    label(track,known.." / "..total.." found",.05,.08,.9,.84)
    local hasEvent=false
    for _,r in C.Rewards do if r.zone==0 then hasEvent=true break end end
    local zone=U.indexZone or 1
    if zone==0 and not hasEvent then zone=1 end
    U.indexZone=zone
    local detailW=math.clamp(math.floor(cw*.3),220,270)
    local leftW=cw-detailW-24
    -- Biome tab bar.
    local _,bar=K.pill(field,offset(8,8),offset(leftW,48))
    local tabs=create("ScrollingFrame",bar,{Size=scale(1,1),BackgroundTransparency=1,BorderSizePixel=0,ScrollBarThickness=0,
        ScrollingDirection=Enum.ScrollingDirection.X,CanvasSize=offset(0,0)})
    local x=4
    local function tab(id,text,active,tint)
        local wTab=math.max(112,#text*8+26)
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
    for id,z in C.Zones do
        if z.collection then continue end
        tab(id,z.name.."  "..counts[id].."/"..#z.animals,id==zone)
        if id==zone then focus=x end
    end
    if hasEvent then tab(0,"Limited",zone==0,"8a3fbf") end
    tabs.CanvasSize=offset(x+4,0)
    tabs.CanvasPosition=Vector2.new(math.max(0,focus-leftW*.6)*sizing.Scale,0)
    f.Position=offset(8,62)
    f.Size=offset(leftW,ch-70)
    f.ScrollingDirection=Enum.ScrollingDirection.Y
    -- Selected pet panel.
    local detail=create("Frame",field,{Name="Detail",Position=offset(leftW+16,8),Size=offset(detailW,ch-16),BorderSizePixel=0})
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
        local tint=isKnown and C.Colors[spec[4]] or "3a3352"
        finish(detail,tint,16)
        K.pattern(detail,icons:GetAttribute("Studs"),.8,32)
        label(detail,isKnown and spec[2] or "???",.05,.02,.9,.09)
        if isKnown then rarityBadge(detail,spec[4],.19,.112,.62,.063)
        else label(detail,"Undiscovered",.13,.115,.74,.055,"b8b0d8") end
        local stage=create("Frame",detail,{Position=scale(.05,.185),Size=scale(.9,.42),BackgroundColor3=K.ink,BackgroundTransparency=.55,BorderSizePixel=0})
        K.corner(stage,14)
        local model=require(R.Content.Models).clone(spec[1],true)
        local view=portrait(stage,model,false)
        view.Size=scale(1,1)
        view.Position=scale(0,0)
        -- The stage is taller than a card, so pull the camera back to fit the whole body.
        local focus=model:GetBoundingBox().Position
        local cam=view.CurrentCamera
        cam.CFrame=CFrame.lookAt(focus+(cam.CFrame.Position-focus)*1.55,focus)
        if not isKnown then
            view.ImageColor3=hex("1c1730")
            label(stage,"?",.38,.3,.24,.4)
        else
            local base=model:GetPivot()
            local center=model:GetBoundingBox().Position
            spin=Run.RenderStepped:Connect(function()
                if not stage.Parent then spin:Disconnect() return end
                local a=os.clock()*.8
                model:PivotTo(CFrame.new(center)*CFrame.Angles(0,a,0)*CFrame.new(-center)*base)
            end)
        end
        local stats=create("Frame",detail,{Position=scale(.05,.63),Size=scale(.9,.22),BackgroundColor3=K.ink,BackgroundTransparency=.35,BorderSizePixel=0})
        K.corner(stats,12)
        local home=C.Zones[1].name
        for _,zz in C.Zones do if table.find(zz.animals,id) then home=zz.name break end end
        local owned=0
        for j=2,#C.Mutations do if variants["a"..id.."m"..j] then owned+=1 end end
        local rows=isKnown and {{"Income","$"..N.fmt(spec[3]).."/s","9dff6e"},{"Biome",home,"ffffff"},{"Variants",owned.." / "..(#C.Mutations-1),"ffef5c"}}
            or {{"Biome",home,"ffffff"},{"Hint","Drill eggs there","d7d0f0"}}
        for r,row in rows do
            local y=.06+(r-1)*.31
            local k=label(stats,row[1],.06,y,.4,.26,"cfc8ea")
            k.TextXAlignment=Enum.TextXAlignment.Left
            local v=label(stats,row[2],.42,y,.52,.26,row[3])
            v.TextXAlignment=Enum.TextXAlignment.Right
        end
        -- Variant dots: lit when that mutation was ever found.
        local count=#C.Mutations-1
        local step=1/count
        for j=2,#C.Mutations do
            local m=C.Mutations[j]
            local lit=variants["a"..id.."m"..j]
            local dot=create("Frame",detail,{AnchorPoint=Vector2.new(.5,.5),Position=scale(.08+(j-2)*step*.84+step*.42,.91),
                Size=offset(20,20),BackgroundColor3=lit and hex(m[3]) or hex("2b2638"),BorderSizePixel=0})
            K.corner(dot,999)
            K.stroke(dot,K.ink,2)
            if lit and j==5 then K.rainbow(create("UIGradient",dot,{})) end
        end
        label(detail,owned>0 and "Variants found" or "No variants yet",.05,.945,.9,.045,"e8e2ff")
    end
    if zone==0 then
        show(nil)
        limited(f,leftW,8)
        return
    end
    -- Card grid.
    local z=C.Zones[zone]
    local columns=math.max(2,math.floor((leftW-8)/112))
    local cardW=math.floor((leftW-8)/columns)
    local cardH=math.floor(cardW*1.16)
    local cards={}
    local function select(id)
        U.indexPet=id
        for cid,card in cards do
            card.UIStroke.Color=cid==id and K.white or K.ink
            card.UIStroke.Thickness=cid==id and 4 or 3
        end
        show(id)
    end
    for i,id in z.animals do
        local spec=C.Animals[id]
        local isKnown=found[tostring(id)]
        local card=button(f,"Card"..id,isKnown and C.Colors[spec[4]] or "2b2638",
            offset(4+(i-1)%columns*cardW,4+math.floor((i-1)/columns)*(cardH+6)),offset(cardW-8,cardH),function() select(id) end)
        cards[id]=card
        if isKnown then K.pattern(card,icons:GetAttribute("Studs"),.84,26) end
        local pet=petView(card,id)
        pet.Size=scale(.92,.57)
        pet.Position=scale(.04,.025)
        if not isKnown then
            pet.ImageColor3=hex("1c1730")
            label(card,"?",.36,.2,.28,.3,"b8b0d8")
        end
        label(card,isKnown and spec[2] or "???",.04,.605,.92,.17)
        if isKnown then rarityBadge(card,spec[4],.045,.79,.91,.175)
        else label(card,"Locked",.06,.8,.88,.15,"b8b0d8").UIStroke.Thickness=1.6 end
    end
    local y=8+math.ceil(#z.animals/columns)*(cardH+6)
    -- Zone rewards.
    local stride=math.floor((leftW-8)/3)
    local slot=0
    for i,reward in C.Rewards do
        if reward.zone~=zone then continue end
        local complete=C.eligible(reward,found)
        local done=claims[reward.key]
        local btn=button(f,"Reward"..i,done and "4fb9ec" or complete and "76ef41" or "4b4560",offset(4+(slot%3)*stride,y+math.floor(slot/3)*58),offset(stride-8,52),function()
            if not done and complete then signal:FireServer("Claim",i) end
        end)
        slot+=1
        icon(btn,done and "Accept" or complete and "BlueGift" or "LockClosed",.03,.12,.22,.76)
        label(btn,reward.name,.26,.04,.72,.44)
        label(btn,done and "Claimed" or "$"..N.fmt(reward.cash).."  +"..N.fmt(reward.speed),.26,.48,.72,.44,"fff071")
        if complete and not done and not U.reduced then K.shimmer(btn,.5,.7) end
    end
    f.CanvasSize=offset(0,y+math.ceil(slot/3)*58+6)
    local chosen=U.indexPet
    if not chosen or not table.find(z.animals,chosen) then chosen=z.animals[1] end
    select(chosen)
end
-- Client SurfaceGuis keep the button clickable and follow streamed boards.
local boards={}
local function mount(face)
    if not (face.Name=="MillBoard" or face.Name=="RanchBoard") or boards[face] then return end
    local kind=face:GetAttribute("Kind")
    if not kind then return end
    local ranch=kind=="Ranch"
    local title=ranch and "Upgrade Ranch" or "Upgrade Treadmill"
    local limit=ranch and #C.RanchSlots or #C.Economy
    local record={}
    boards[face]=record
    for _,side in {Enum.NormalId.Front,Enum.NormalId.Back} do
        local sign=create("SurfaceGui",p.PlayerGui,{Name=kind.."Upgrade",Adornee=face,Face=side,Active=true,
            ResetOnSpawn=false,CanvasSize=Vector2.new(720,420),LightInfluence=0,MaxDistance=72})
        local top=label(sign,title,.04,.034,.92,.257)
        top.UIStroke.Thickness=9
        local tier=label(sign,"",.05,.323,.9,.205,"94ff44")
        tier.UIStroke.Thickness=7
        local buy=button(sign,"Buy","82ff23",scale(.09,.595),scale(.82,.343),function()
            -- The pen folder is the source of truth; the board's Slot attribute can be stale in the saved place.
            if tostring(attr("Pen"))~=face.Parent.Name then U.message("Visit your own ranch to upgrade") return end
            local level=face:GetAttribute("Level")
            if level and level<limit then signal:FireServer(kind,level+1) end
        end)
        buy.UIStroke.Thickness=7
        studs(buy)
        local price=label(buy,"",.05,.035,.9,.93)
        price.UIStroke.Thickness=9
        table.insert(record,{sign,tier,buy,price})
    end
    local function refreshBoard()
        local level=face:GetAttribute("Level") or 1
        local max=level>=limit
        for _,row in record do
            -- Name the gain, not just the level: slots for the ranch, Speed per step for the mill.
            local function worth(l) return ranch and C.RanchSlots[l].." slots" or "+"..N.fmt(C.training(l,attr("Trail") or 0)).." Speed" end
            row[2].Text=max and "Lv "..level.."  •  "..worth(level) or worth(level).."  →  "..worth(level+1)
            row[3].BackgroundColor3=hex(max and "ffcf44" or "82ff23")
            row[4].Text=max and "MAX" or "$"..N.fmt(C.cost(kind,level+1))
        end
    end
    local conn=face:GetAttributeChangedSignal("Level"):Connect(refreshBoard)
    refreshBoard()
    face.AncestryChanged:Connect(function()
        if face:IsDescendantOf(workspace) then return end
        conn:Disconnect()
        for _,row in record do row[1]:Destroy() end
        boards[face]=nil
    end)
end
task.spawn(function()
    local pens=workspace:WaitForChild("Expedition"):WaitForChild("Pens")
    pens.DescendantAdded:Connect(mount)
    for _,pen in pens:GetChildren() do
        for _,v in pen:GetChildren() do mount(v) end
    end
end)
local function runes(f,w,h)
    local stride=math.floor((w-22)/3)
    for i,id in read("Offer") do
        local r=C.Runes[id]
        local card=tile(f,C.Colors[r[3]],12+(i-1)*stride,12,stride-14,h-27)
        if r[3]>=3 and not U.reduced then K.shimmer(card,.32,.4) end
        label(card,r[1],.035,.04,.93,.12)
        rarityLabel(card,r[3],.06,.17,.88,.08)
        local pic=icon(card,r[2],.13,.27,.74,.34)
        if r[3]>=4 then TS:Create(pic,TweenInfo.new(1,Enum.EasingStyle.Sine,Enum.EasingDirection.InOut,-1,true),{Rotation=10}):Play() end
        label(card,r[4],.02,.64,.96,.104,"fff977")
        cta(card,"Choose","71f037",function()
            tween(card.UIScale,.11,{Scale=1.05})
            signal:FireServer("Rune",id)
        end)
        reveal(card,i-1)
    end
end
local sortIncome,filter=false,false
local function roster(f,w,placed)
    local list={}
    local selected=attr("Selected")
    local version=attr("Revision")
    local total="0"
    local pets=read(placed and "Owned" or "Bag")
    for i,a in pets do
        if placed or not filter or a[2]>1 or a[4] or C.Animals[a[1]][4]>=4 then
            table.insert(list,{a=a,index=i,rate=C.rate(a)})
        end
        if i~=selected and C.bulkSafe(a) then total=N.add(total,N.scale(C.rate(a),3)) end
    end
    if sortIncome then table.sort(list,function(a,b) return N.less(b.rate,a.rate) end) end
    local stride=math.floor((w-26)/3)
    local function tool(i,title,color,callback)
        local b=button(f,title,color,offset(10+(i-1)*stride,9),offset(stride-12,44),callback)
        label(b,title,.03,.08,.94,.84)
        return b
    end
    local mode=placed and "Ranch" or "Pack"
    local header=placed and "Residents earn even while you explore. Remove to reposition." or "Quick sell keeps equipped, locked, Epic+, large, event and mutated pets."
    local info=label(f,header,0,0,1,1,"ffe590")
    info.Position=offset(11,60)
    info.Size=offset(w-35,25)
    tool(1,sortIncome and "Income ↓" or "By slot","28bcff",function() sortIncome=not sortIncome U.open(mode) end)
    if placed then
        local rate=label(f,"+$"..N.fmt(attr("Income")).."/sec",0,0,1,1,"aeff6d")
        rate.Position=offset(10+stride,10)
        rate.Size=offset(stride-12,40)
        tool(3,"Equip Best","7af044",function() signal:FireServer("Best",0,version) end)
    else
        tool(2,filter and "Rare / locked" or "All pets","b569ff",function() filter=not filter U.open(mode) end)
        local bulk
        local confirm=false
        bulk=tool(3,filter and "Show all to sell" or "Quick sell  $"..N.fmt(total),"ff8752",function()
            if total=="0" or filter then return end
            if confirm then signal:FireServer("Bulk",0,version) else
                confirm=true
                bulk.TextLabel.Text="Confirm all safe sales"
            end
        end)
    end
    if #list==0 then
        local empty=tile(f,"534478",12,99,w-40,198)
        icon(empty,placed and "House" or "Inventory",.39,.06,.22,.52)
        label(empty,placed and "Place a pet from your pack or choose Equip Best" or filter and "No matches" or "Bring a creature across the red line",.04,.64,.92,.19)
    end
    for n,item in list do
        local a,i=item.a,item.index
        local pet=C.Animals[a[1]]
        local card=tile(f,C.Colors[pet[4]],10+(n-1)%3*stride,98+math.floor((n-1)/3)*252,stride-12,238)
        label(card,pet[2],.03,.015,.94,.13)
        local view=petView(card,a[1])
        view.Size=scale(.95,.30)
        view.Position=scale(.025,.146)
        local mutation=a[2]==1 and "Normal" or C.Mutations[a[2]][1]
        rarityBadge(card,pet[4],.035,.445,.49,.102)
        label(card,mutation,.54,.45,.43,.095,C.Mutations[a[2]][3])
        label(card,C.Sizes[a[3]][1].."  $"..N.fmt(item.rate).."/s",.02,.546,.96,.103,"9dff55")
        local lock=button(card,"Lock","36adff",scale(.04,.67),scale(.35,.15),function()
            if placed then
                if selected>0 then signal:FireServer("Swap",i,version) end
            else signal:FireServer("Lock",i,version) end
        end)
        label(lock,placed and (selected>0 and "Swap" or "Placed") or a[4] and "Unlock" or "Lock",.02,.08,.96,.84)
        local sell
        local yes=false
        sell=button(card,"Sell",a[4] and "827199" or "ff6453",scale(.42,.67),scale(.54,.15),function()
            if a[4] then return end
            if yes then signal:FireServer(placed and "SellResident" or selected==i and "Trade" or "Sell",i,version)
            else yes=true sell.TextLabel.Text="Confirm?" end
        end)
        label(sell,a[4] and "Protected" or "Sell $"..N.fmt(N.scale(item.rate,3)),.03,.06,.94,.88)
        local equip=cta(card,placed and "Remove" or selected==i and "In hand" or "Place",placed and "ffb933" or "78f134",function()
            if placed then signal:FireServer("Remove",i,version) return end
            signal:FireServer("Select",i)
            U.close()
            U.message("Face a clear spot in your ranch, then place")
        end)
        equip.Position=scale(.05,.846)
        equip.Size=scale(.9,.13)
    end
    f.CanvasSize=offset(0,104+math.max(1,math.ceil(#list/3))*252)
end
function U.discover(id)
    local pet=C.Animals[id]
    local toast=tile(canvas,C.Colors[pet[4]],math.floor(canvas.Size.X.Offset/2)-144,140,288,76)
    local v=petView(toast,id)
    v.Size=scale(.32,1)
    v.Position=scale(0,0)
    label(toast,"NEW DISCOVERY",.32,.08,.65,.36,"fffe85")
    K.rarity(label(toast,pet[2],.32,.47,.65,.44),pet[4])
    task.delay(1.15,function()
        tween(toast,.43,{Position=UDim2.new(0,16,.18,95)})
        tween(Instance.new("UIScale",toast),.45,{Scale=.01})
        game.Debris:AddItem(toast,.46)
    end)
end
local titles={Pack="Ranch",Shop="Drill Shop",Trails="Trail Shop",Ranch="Ranch",Index="Index",Runes="Choose a Rune",Premium="Premium"}
function U.open(mode,keep)
    if not attr("Tier") then return end
    local isRanch=mode=="Ranch" or mode=="Pack"
    if attr("Danger") and isRanch and not keep then U.message("Return safely before making changes") end
    U.close()
    U.menu=mode
    if not keep then U.toast.Text="" end
    overlay.Visible=true
    local w=math.floor(math.min(canvas.Size.X.Offset-40,mode=="Runes" and 745 or 890))
    local h=math.floor(math.min(canvas.Size.Y.Offset-40,(mode=="Index" or isRanch) and 575 or 461))
    -- Framed window: accent frame with a texture, a dark patterned field, the title
    -- on the frame, a money pill and a glossy close button on the corner.
    local accent=K.accents[mode] or "26baff"
    local panel=create("Frame",overlay,{AnchorPoint=Vector2.new(.5,.5),Position=scale(.5,keep and .5 or .55),Size=offset(w,h)})
    finish(panel,accent,22)
    K.pattern(panel,icons:GetAttribute("Studs"),.82,40)
    if not keep then
        tween(panel,.19,{Position=scale(.5,.5)})
        local pop=create("UIScale",panel,{Scale=.92})
        TS:Create(pop,TweenInfo.new(.24,Enum.EasingStyle.Back),{Scale=1}):Play()
    end
    local title=label(panel,titles[mode],0,0,1,1)
    title.Position=offset(18,6)
    title.Size=offset(math.floor(w*.42),50)
    title.TextXAlignment=Enum.TextXAlignment.Left
    title.UIStroke.Thickness=3.4
    local _,money=K.pill(panel,UDim2.new(1,-268,0,13),offset(196,38))
    U.title=label(money,"$"..N.fmt(attr("Cash") or "0"),.06,.1,.88,.8,"a4ff57")
    local close=button(panel,"Close","ee4a5c",UDim2.new(1,-50,0,-14),offset(60,60),U.close)
    close.Rotation=4
    label(close,"X",.18,.12,.64,.72)
    local cw,ch=w-24,h-74
    local field=create("Frame",panel,{Name="Field",Position=offset(12,62),Size=offset(cw,ch),BorderSizePixel=0,
        BackgroundColor3=hex(accent):Lerp(K.ink,.8)})
    K.corner(field,16)
    K.stroke(field,K.ink,3)
    K.pattern(field,icons:GetAttribute("Studs"),.93,28)
    local f=create("ScrollingFrame",field,{Position=offset(3,3),Size=offset(cw-6,ch-6),BackgroundTransparency=1,BorderSizePixel=0,ScrollBarThickness=8,CanvasSize=offset(0,0),ScrollBarImageColor3=hex(accent)})
    U.scroll=f
    if mode=="Runes" then runes(f,cw-6,ch-6)
    elseif isRanch then
        -- Navy tab bar with the active tab in pastel green.
        local _,bar=K.pill(field,offset(8,8),offset(cw-16,50))
        local stride=math.floor((cw-28)/2)
        for i,k in {"Ranch","Pack"} do
            local names={"Placed  "..#read("Owned").."/"..C.RanchSlots[attr("Ranch")],"Pack  "..#read("Bag").."/"..C.BagLimit}
            local tab=button(bar,k,k==mode and "9fe26f" or "26304f",offset(4+(i-1)*stride,3),offset(stride-4,36),function() U.open(k) end)
            if k~=mode then tab.UIStroke.Transparency=1 end
            label(tab,names[i],.04,.1,.92,.8)
        end
        f.Position=offset(3,62)
        f.Size=offset(cw-6,ch-66)
        roster(f,cw-6,mode=="Ranch")
    elseif mode=="Premium" then
        icon(f,"BlueGift",.32,.08,.36,.52)
        label(f,"Coming soon",.08,.64,.84,.18,"ffed64")
    elseif mode=="Index" then index(field,cw,ch,f)
    else shop(f,cw-6,ch-6,mode=="Trails") end
    if keep then f.CanvasPosition=keep end
end
for i,data in {{"Index","Index","bd63ff"},{"Ranch","House","32ccff"},{"Premium","BlueGift","ffae35"},{"Slow","Speed","ff8051"},{"Runes","Star","ffae35"}} do
    local btn=button(canvas,data[1],data[3],UDim2.new(0,12,.21,(i-1)*58),offset(126,49),function()
        if i==4 then signal:FireServer("Slow") else U.open(data[1]) end
    end)
    icon(btn,data[2],.01,.035,.34,.93)
    local title=label(btn,data[1],.35,.13,.61,.74)
    if i==4 then
        local function slow()
            title.Text=attr("Slow") and "Slow ON" or "Slow OFF"
            btn.BackgroundColor3=hex(attr("Slow") and "8bec46" or data[3])
        end
        p:GetAttributeChangedSignal("Slow"):Connect(slow)
        slow()
    elseif i==5 then U.runes=btn btn.Visible=false end
end
local auto=button(canvas,"Auto","27bed5",UDim2.new(1,-117,0,278),offset(108,43),function()
    U.auto=not U.auto
    canvas.Auto.TextLabel.Text=U.auto and "Auto ON" or "Auto"
end)
label(auto,"Auto",.04,.09,.92,.82)
U.pulse=button(canvas,"Pulse","ff785a",UDim2.new(1,-117,0,328),offset(108,43),function() signal:FireServer("Bounce") end)
label(U.pulse,"Bounce",.02,.08,.96,.84)
local fx=button(canvas,"Effects","7358b4",UDim2.new(1,-96,0,9),offset(86,35),function()
    U.reduced=not U.reduced
    K.setReduced(U.reduced)
    canvas.Effects.TextLabel.Text=U.reduced and "FX Low" or "FX Full"
end)
label(fx,"FX Full",.04,.04,.92,.92)
local function money()
    for _,update in drillButtons do update() end
    local cash="$"..N.fmt(attr("Cash") or "0")
    lastIncome=tonumber(attr("Income") or "0") or 0
    setCash(attr("Cash") or "0")
    cashRate.Text="+"..N.fmt(attr("Income") or "0").."/s"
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
        if U.menu=="Runes" and not attr("Offer") then U.close()
        elseif U.menu and U.menu~="Runes" then U.open(U.menu,U.scroll.CanvasPosition) end
    end)
end
for _,k in {"Revision","Bag","DrillSet","Tier","Trail","Selected","Danger","Offer","Owned","Claims","Mill","Ranch","Found","Carry"} do
    p:GetAttributeChangedSignal(k):Connect(refresh)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(refresh)
if game:GetService("RunService"):IsStudio() then
    local panel=create("Frame",canvas,{Name="StudioPanel",Visible=false,Active=true,ZIndex=30,
        AnchorPoint=Vector2.new(1,.5),Position=UDim2.new(1,-16,.5,0),Size=offset(340,398)})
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
    local function spawnPet(text) signal:FireServer("Studio","Spawn",text,mutation) end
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
    for i=1,#C.Mutations+1 do
        local id=i<=#C.Mutations and i or 0
        local name=id==0 and "All" or id==1 and "None" or C.Mutations[id][1]
        chips[id]=control(name,16+(i-1)%5*62.5,273+(i-1)//5*42,58,"201c39",function() choose(id) end)
    end
    choose(1)
    U.studioStatus=caption("Temporary session • No saves",14,362,312,21,"ffefac")
end
-- Unlock card (developer reference): appears bottom right when the next drill or trail becomes affordable.
-- Purple header with close, portrait, "YOU CAN NOW BUY", name, price, BUY and a draining timer bar.
local unlockCard
function U.unlock(kind,index)
    local trail=kind=="Trail"
    local item=trail and C.Trails[index] or C.Drills[index]
    if not item then return end
    if unlockCard then unlockCard:Destroy() end
    local card=create("Frame",canvas,{Name="Unlock",AnchorPoint=Vector2.new(.5,0),Position=UDim2.new(.5,0,0,70),
        Size=offset(430,172),BackgroundColor3=K.ink,BorderSizePixel=0,ZIndex=20})
    K.corner(card,18)
    local cardPop=create("UIScale",card,{Scale=.6})
    unlockCard=card
    local function close()
        if unlockCard==card then unlockCard=nil end
        tween(cardPop,.16,{Scale=0})
        task.delay(.17,function() card:Destroy() end)
    end
    local head=create("Frame",card,{Position=offset(4,4),Size=UDim2.new(1,-8,0,54)})
    finish(head,"b458f0",15)
    label(head,"NEW "..(trail and "TRAIL" or "DRILL").." UNLOCKED!",.04,.14,.74,.72)
    local x=button(head,"Close","ee4a5c",UDim2.new(1,-50,0,5),offset(44,44),close)
    label(x,"X",.15,.1,.7,.8)
    local body=create("Frame",card,{Position=offset(4,62),Size=UDim2.new(1,-8,1,-80),BackgroundColor3=hex("1f2440"),BorderSizePixel=0})
    K.corner(body,14)
    local rarity=trail and item[4] or C.drillTier(index)
    local square=create("Frame",body,{Position=offset(8,6),Size=offset(80,80)})
    finish(square,C.Colors[rarity],12)
    if trail then icon(square,item[2],.08,.08,.84,.84)
    else
        local view=portrait(square,cutter(index),true)
        view.Position=scale(0,0)
        view.Size=scale(1,1)
    end
    local caption=label(body,"YOU CAN NOW BUY",.25,.08,.42,.2,"b8c2e0")
    caption.TextXAlignment=Enum.TextXAlignment.Left
    local name=label(body,item[1]..(trail and " Trail" or " Drill"),.25,.3,.44,.32,"6fc8ff")
    name.TextXAlignment=Enum.TextXAlignment.Left
    local cost=C.cost(kind,index)
    icon(body,"CashIcon",.25,.66,.07,.26)
    local price=label(body,N.fmt(cost),.33,.66,.3,.26,"9fe26f")
    price.TextXAlignment=Enum.TextXAlignment.Left
    local buy=button(body,"Buy","76f33c",UDim2.new(1,-128,.5,-24),offset(118,48),function()
        local root=p.Character and p.Character:FindFirstChild("HumanoidRootPart")
        if root and root.Position.Z<0 then U.message("Return to the plaza to buy") return end
        signal:FireServer(kind,index)
        close()
    end)
    label(buy,"BUY",.1,.12,.8,.76)
    if not U.reduced then K.shimmer(buy,.55,.8) end
    local barBack=create("Frame",card,{Position=UDim2.new(0,10,1,-14),Size=UDim2.new(1,-20,0,7),BackgroundColor3=hex("3a3050"),BorderSizePixel=0})
    K.corner(barBack,4)
    local bar=create("Frame",barBack,{Size=scale(1,1),BackgroundColor3=hex("ff9a2e"),BorderSizePixel=0})
    K.corner(bar,4)
    TS:Create(cardPop,TweenInfo.new(.3,Enum.EasingStyle.Back),{Scale=1}):Play()
    TS:Create(bar,TweenInfo.new(9,Enum.EasingStyle.Linear),{Size=scale(0,1)}):Play()
    task.delay(9,function() if unlockCard==card then close() end end)
end
-- Biome header (developer video): top centre, difficulty emoji and biome name in its colour, with the
-- recommended Speed below. The top-centre stack (header, unlock card, objective, toast) is laid out every
-- frame so nothing overlaps.
local zoneFrame=create("Frame",canvas,{Name="Zone",AnchorPoint=Vector2.new(.5,0),Position=UDim2.new(.5,0,0,6),
    Size=offset(560,58),BackgroundTransparency=1,Visible=false})
local function zoneRow(name,y,h)
    return create("Frame",zoneFrame,{Name=name,BackgroundTransparency=1,Position=scale(0,y),Size=scale(1,h)})
end
local heading=zoneRow("Heading",0,.56)
local face=K.caption(label(heading,"",0,0,1,1),.065)
face.AutoLocalize=false
local zoneTitle=K.caption(label(heading,"",0,0,1,1),.09)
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
    if not zoneFrame.Visible or U.menu then return end
    local width=math.max(face.TextBounds.X+zoneTitle.TextBounds.X,prompt.TextBounds.X+zoneSpeed.TextBounds.X+shoe.AbsoluteSize.X)
    local inset=game:GetService("GuiService"):GetGuiInset()
    return width*.5+14,zoneFrame.AbsolutePosition.Y+zoneFrame.AbsoluteSize.Y+inset.Y+6
end
function U.zone(index)
    local z=C.Zones[index]
    zoneFrame.Visible=z~=nil
    if not z then return end
    K.face(face,C.difficulty(index)[2])
    zoneTitle.Text=z.name
    zoneTitle.TextColor3=hex(z.color)
    zoneSpeed.Text=z.recommended=="0" and "any" or N.fmt(z.recommended)
    zoneSpeed.AutoLocalize=z.recommended=="0"
    zonePop.Scale=.7
    TS:Create(zonePop,TweenInfo.new(.3,Enum.EasingStyle.Back),{Scale=1}):Play()
end
game:GetService("RunService").RenderStepped:Connect(function()
    if U.menu then
        toastFrame.Position=UDim2.new(.5,0,0,4)
        zoneFrame.Position=UDim2.new(.5,0,0,-200)
        if unlockCard then unlockCard.Visible=false end
        return
    end
    local y=6
    zoneFrame.Position=UDim2.new(.5,0,0,y)
    if zoneFrame.Visible then y+=64 end
    if unlockCard then
        unlockCard.Visible=true
        unlockCard.Position=UDim2.new(.5,0,0,y)
        y+=unlockCard.Size.Y.Offset+8
    end
    hintFrame.Position=UDim2.new(.5,0,0,math.max(46,y))
    if hintFrame.Visible then y=math.max(46,y)+48 else y=math.max(46,y) end
    toastFrame.Position=UDim2.new(.5,0,0,math.max(96,y))
end)
resize()
refresh()
money()
return U
