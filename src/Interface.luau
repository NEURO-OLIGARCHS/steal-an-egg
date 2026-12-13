local Players=game:GetService("Players")
local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Http=game:GetService("HttpService")
local p=Players.LocalPlayer
local C=require(R.Balance)
local cutter=require(R.Cutter)
local signal=R:WaitForChild("ExpeditionSignal")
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
local function finish(panel,color,radius)
    panel.BackgroundColor3=hex(color)
    panel.BorderSizePixel=0
    create("UICorner",panel,{CornerRadius=UDim.new(0,radius or 13)})
    create("UIStroke",panel,{Color=hex("201330"),Thickness=3,ApplyStrokeMode=Enum.ApplyStrokeMode.Border})
    create("UIGradient",panel,{Rotation=90,Color=ColorSequence.new({
        ColorSequenceKeypoint.new(0,hex("ffffff")),ColorSequenceKeypoint.new(.47,hex("f7ffff")),
        ColorSequenceKeypoint.new(.49,hex("d2dbee")),ColorSequenceKeypoint.new(1,hex("ad9ebc"))})})
end
local function label(parent,text,x,y,w,h,tint)
    local t=create("TextLabel",parent,{BackgroundTransparency=1,Position=scale(x,y),Size=scale(w,h),
        Font=Enum.Font.FredokaOne,TextScaled=true,Text=text,TextColor3=hex(tint or "ffffff")})
    create("UIStroke",t,{Thickness=2.2,Color=hex("201430")})
    return t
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
        U.cash.Parent.Position=small and UDim2.new(1,-230,0,85) or UDim2.new(0,14,1,-57)
        U.cash.Parent.Size=offset(small and 220 or 245,37)
        U.action.Position=UDim2.new(.5,-111,1,-151)
        if U.menu then U.close() end
    end
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()
local function row(name,title,tint,y)
    local frame=create("Frame",canvas,{BackgroundTransparency=1,Position=UDim2.new(0,14,1,y),Size=offset(290,36)})
    icon(frame,name,0,0,.15,1)
    local t=label(frame,title,.16,.03,.84,.91,tint)
    t.TextXAlignment=Enum.TextXAlignment.Left
    return t
end
U.cash=row("CashIcon","$0","87ff66",-50)
local N=require(R.Amount)
local function attr(k) return p:GetAttribute(k) end
local function studs(card)
    local pattern=icon(card,"Studs",.01,.01,.98,.98)
    pattern.ImageTransparency=.78
    pattern.ScaleType=Enum.ScaleType.Tile
    pattern.TileSize=offset(37,37)
    Instance.new("UICorner",pattern)
end
local track=create("Frame",canvas,{Position=UDim2.new(.5,-178,0,5),Size=offset(356,36)})
finish(track,"49365b",16)
local fill=create("Frame",track,{Size=scale(0,1),BorderSizePixel=0,BackgroundColor3=hex("00ddfc")})
create("UICorner",fill,{CornerRadius=UDim.new(0,15)})
icon(track,"Speed",-.05,-.18,.16,1.36)
U.speed=label(track,"0 / 30 Speed",.09,.05,.86,.88)
local function counters()
    local speed=attr("Speed") or "0"
    local goal=C.target(speed)
    U.speed.Text=N.fmt(speed).." / "..N.fmt(goal).."  Speed"
    tween(fill,.28,{Size=scale(math.min(1,N.ratio(speed,goal)),1)})
end
p:GetAttributeChangedSignal("Speed"):Connect(counters)
counters()
local hint=create("Frame",canvas,{Position=UDim2.new(.5,-184,0,48),Size=offset(368,32),BackgroundTransparency=1})
U.hint=label(hint,"",0,0,1,1)
U.toast=label(canvas,"",.21,.17,.58,.055,"ffed64")
U.toast.ZIndex=10
local toastId=0
function U.message(text)
    toastId+=1
    local id=toastId
    U.toast.Text=text
    U.toast.Position=scale(.21,.07)
    tween(U.toast,.18,{Position=scale(.21,U.menu and .002 or .13)})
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
        local tile=button(dock,"Slot"..i,chosen and "464560" or "262333",offset(i*stride+3,0),offset(stride-7,77),function() U.select(at) end)
        tile.BackgroundTransparency=chosen and .06 or .32
        tile.UIStroke.Color=hex(danger and "ff354e" or chosen and "ffe457" or "161125")
        tile.UIStroke.Thickness=chosen and 4 or 2
        if chosen then tile.UIScale.Scale=.88 tween(tile.UIScale,.18,{Scale=1.06}) end
        if a or i==0 then
            local spec=a and C.Animals[a[1]]
            local view=a and petView(tile,a[1]) or portrait(tile,cutter(tier),true)
            view.Size=scale(1,.79)
            view.Position=scale(0,.01)
            label(tile,danger and "ESCAPE!" or (a and spec[2] or C.Drills[tier][1]),.02,.73,.96,.24,a and C.Colors[spec[4]] or "ffffff")
            if a and a[2]>1 then label(tile,"★",.68,0,.32,.32,C.Mutations[a[2]][3]) end
        end
        if not danger then label(tile,tostring(i+1),-.02,-.04,.26,.29) end
    end
end
local overlay=create("Frame",canvas,{Name="Menu",Visible=false,Size=scale(1,1),ZIndex=8,BackgroundColor3=hex("180e32"),BackgroundTransparency=.48,Active=true})
function U.close()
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
local function shop(f,w,h,trail)
    local list=trail and C.Trails or C.Drills
    local kind=trail and "Trail" or "Drill"
    local unlocked=attr(trail and "Trails" or "Drill")
    local equipped=attr(trail and "Trail" or "Tier")
    local width=math.floor((w-18)/math.clamp(math.floor(w/200),3,4))
    f.CanvasSize=offset(#list*width+18,0)
    f.ScrollingDirection=Enum.ScrollingDirection.X
    for i,item in list do
        local rarity=trail and item[4] or math.ceil(i/2)
        local locked=i>unlocked+1
        local card=tile(f,C.Colors[rarity],11+(i-1)*width,12,width-14,h-33)
        label(card,item[1],.035,.02,.93,.12)
        label(card,C.Tiers[rarity],.08,.15,.84,.075,C.Colors[rarity])
        if trail then icon(card,item[2],.06,.22,.88,.38)
        else
            local view=portrait(card,cutter(i),true)
            view.Position=scale(.01,.22)
            view.Size=scale(.98,.39)
        end
        if locked then icon(card,"LockClosed",.69,.39,.26,.22) end
        icon(card,trail and "Speed" or "Power",.065,.61,.21,.14)
        label(card,trail and "+"..item[3].."% Gain" or N.fmt(item[2]).." DMG",.28,.615,.69,.14,"fff984")
        local price="$"..N.fmt(C.cost(kind,i))
        local text=i==equipped and "Equipped" or i<=unlocked and "Equip" or price
        cta(card,text,locked and "786e89" or i==equipped and "ffb129" or i<=unlocked and "36caff" or "76f33c",function()
            if locked then U.message("Unlock "..list[unlocked+1][1].." first") elseif i~=equipped then signal:FireServer(kind,i) end
        end)
    end
    f.CanvasPosition=Vector2.new(math.max(0,unlocked-1)*width*sizing.Scale,0)
end
local function index(f,w)
    local found,variants,claims=read("Found"),read("Variants"),read("Claims")
    local sections={}
    local top=7
    local maxColumns=math.max(2,math.floor((w-26)/158))
    for zone,z in C.Zones do
        local columns=math.min(maxColumns,#z.animals)
        local extra=170*(math.ceil(#z.animals/columns)-1)
        sections[zone]={y=top,columns=columns,height=304+extra}
        top+=304+extra
    end
    local function draw(f,zone,section)
        local z=C.Zones[zone]
        local y=0
        local count=0
        local width=math.floor((w-26)/section.columns)
        local header=tile(f,z.color,9,y,w-30,54)
        local tree=R.Library[z.art]:Clone()
        for _,v in tree:GetDescendants() do
            if v:IsA("BasePart") and v.Color.G>=v.Color.R*.86 then v.Color=hex(z.color) end
        end
        local view=portrait(header,tree,false)
        view.Size=scale(.16,1.22)
        view.Position=scale(-.012,-.11)
        for i,id in z.animals do
            local spec=C.Animals[id]
            local known=found[tostring(id)]
            if known then count+=1 end
            local card=tile(f,known and C.Colors[spec[4]] or "655781",10+(i-1)%section.columns*width,y+66+170*math.floor((i-1)/section.columns),width-10,161)
            if not f.Parent then return end
            local pet=petView(card,id)
            if not known then pet.ImageColor3=hex("221635") label(card,"?",.34,.27,.32,.32,"ffffff") end
            label(card,known and spec[2] or "???",.02,.01,.96,.16)
            label(card,C.Tiers[spec[4]],.02,.685,.96,.14,C.Colors[spec[4]])
            local badges={}
            for j=2,#C.Mutations do
                if variants["a"..id.."m"..j] then table.insert(badges,C.Mutations[j][1]) end
            end
            label(card,not known and "Undiscovered" or #badges>0 and table.concat(badges," • ") or "$"..N.fmt(spec[3]).."/s",.025,.84,.95,.135,"a7ff62")
        end
        label(header,z.name,.15,.08,.51,.84)
        label(header,count.." / "..#z.animals.." found",.69,.13,.28,.74,"ffef5c")
        for i,reward in C.Rewards do
            if reward.zone~=zone then continue end
            local complete=C.eligible(reward,found)
            local done=claims[reward.key]
            local stride=math.floor((w-26)/3)
            local btn=button(f,"Reward"..i,done and "4fb9ec" or complete and "76ef41" or "827199",offset(10+(i-1)%3*stride,section.height-65),offset(stride-11,49),function()
                if not done and complete then signal:FireServer("Claim",i) end
            end)
            icon(btn,done and "Accept" or complete and "BlueGift" or "LockClosed",.015,.08,.22,.84)
            label(btn,reward.name,.23,.02,.75,.43)
            label(btn,done and "Claimed" or (complete and "Claim  $" or "Locked  $")..N.fmt(reward.cash),.23,.46,.75,.5,"fff071")
        end
    end
    local function visible()
        local start=f.CanvasPosition.Y/sizing.Scale
        local bottom=start+f.AbsoluteSize.Y/sizing.Scale
        for zone,section in sections do
            if section.y<=bottom+90 and section.y+section.height>=start-90 then
                if section.panel then continue end
                local holder=create("Frame",f,{Name="Zone_"..C.Zones[zone].id,BackgroundTransparency=1,
                    Position=offset(0,section.y),Size=offset(w,section.height)})
                section.panel=holder
                task.defer(function()
                    if holder.Parent then draw(holder,zone,section) end
                end)
            elseif section.panel then
                section.panel:Destroy()
                section.panel=nil
            end
        end
    end
    f:GetPropertyChangedSignal("CanvasPosition"):Connect(visible)
    f:GetPropertyChangedSignal("AbsoluteSize"):Connect(visible)
    visible()
    return top+3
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
local function ranch(f,w)
    local animals=read("Owned")
    local selected=attr("Selected")
    local bag=read("Bag")
    local stride=math.floor((w-24)/2)
    for i,kind in {"Ranch","Mill"} do
        local lv=attr(kind)
        local base=i==1
        local more=lv<(base and #C.RanchSlots or #C.Economy)
        local function stat(level)
            return base and tostring(C.RanchSlots[level]) or "+"..N.fmt(C.training(level,attr("Trail")))
        end
        local card=tile(f,base and "66e36e" or "41cdff",10+(i-1)*stride,10,stride-12,182)
        icon(card,base and "House" or "Speed",.02,.05,.28,.52)
        label(card,(base and "Ranch" or "Treadmill").." Lv. "..lv,.31,.05,.66,.23)
        label(card,stat(lv)..(more and " → "..stat(lv+1) or "")..(base and " slots" or " / sec"),.30,.31,.68,.21,"fff464")
        local btn=cta(card,more and "Upgrade   $"..N.fmt(C.cost(kind,lv+1)) or "Max level","87f23c",function()
            if more then signal:FireServer(kind,lv+1) end
        end)
        btn.Position=scale(.06,.61)
        btn.Size=scale(.88,.31)
    end
    local msg=label(f,#animals.." / "..C.RanchSlots[attr("Ranch")].." residents  •  Manage at home",0,0,1,1)
    msg.Position=offset(12,203)
    msg.Size=offset(w-35,31)
    local y=244
    if bag[selected] and not bag[selected][4] then
        local a=bag[selected]
        local confirm=false
        local version=attr("Revision")
        local btn=button(f,"Release","ff664d",offset(12,y),offset(w-38,42),function()
            if confirm then signal:FireServer("Trade",selected,version) else confirm=true f.Release.TextLabel.Text="Confirm permanent release" end
        end)
        label(btn,"Release "..C.Animals[a[1]][2].." for $"..N.fmt(N.scale(C.rate(a),3)),.01,.04,.98,.92)
        y+=55
    end
    local width=math.floor((w-24)/4)
    for i,a in animals do
        local spec=C.Animals[a[1]]
        local card=tile(f,C.Colors[spec[4]],10+(i-1)%4*width,y+math.floor((i-1)/4)*204,width-12,192)
        label(card,C.Mutations[a[2]][1].." "..spec[2],.02,.01,.96,.15)
        local pet=petView(card,a[1])
        pet.Size=scale(.95,.49)
        label(card,"$"..N.fmt(C.rate(a)).."/s",.02,.63,.96,.14,"7dff4e")
        cta(card,selected>0 and "Swap" or "Pack","23caff",function()
            local root=p.Character and p.Character.PrimaryPart
            if root and (workspace.Expedition.Pens[tostring(attr("Pen"))].Lawn.Position-root.Position).Magnitude<=25 then
                signal:FireServer("Manage",i)
            else U.message("Stand on your ranch first") end
        end)
    end
    f.CanvasSize=offset(0,y+math.ceil(#animals/4)*204)
end
local function runes(f,w,h)
    local stride=math.floor((w-22)/3)
    for i,id in read("Offer") do
        local r=C.Runes[id]
        local card=tile(f,C.Colors[r[3]],12+(i-1)*stride,12,stride-14,h-27)
        label(card,r[1],.035,.04,.93,.12)
        label(card,C.Tiers[r[3]],.06,.17,.88,.08,C.Colors[r[3]])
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
local function pack(f,w)
    local list={}
    local selected=attr("Selected")
    local version=attr("Revision")
    local total="0"
    for i,a in read("Bag") do
        if not filter or a[2]>1 or a[4] or C.Animals[a[1]][4]>=4 then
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
    tool(1,sortIncome and "Income ↓" or "By slot","28bcff",function() sortIncome=not sortIncome U.open("Pack") end)
    tool(2,filter and "Rare / locked" or "All pets","b569ff",function() filter=not filter U.open("Pack") end)
    local bulk
    local confirm=false
    bulk=tool(3,filter and "Show all to sell" or "Quick sell  $"..N.fmt(total),"ff8752",function()
        if total=="0" or filter then return end
        if confirm then signal:FireServer("Bulk",0,version) else
            confirm=true
            bulk.TextLabel.Text="Confirm all safe sales"
        end
    end)
    local info=label(f,"Bulk keeps equipped, locked, Epic+, large, event and mutated pets.",0,0,1,1,"ffe590")
    info.Position=offset(11,60)
    info.Size=offset(w-35,25)
    for n,item in list do
        local a,i=item.a,item.index
        local pet=C.Animals[a[1]]
        local card=tile(f,C.Colors[pet[4]],10+(n-1)%3*stride,98+math.floor((n-1)/3)*252,stride-12,238)
        label(card,pet[2],.03,.02,.94,.124)
        local view=petView(card,a[1])
        view.Size=scale(.95,.39)
        label(card,C.Sizes[a[3]][1].." "..C.Mutations[a[2]][1].."  $"..N.fmt(item.rate).."/s",.01,.538,.98,.109,"9dff55")
        local lock=button(card,"Lock","36adff",scale(.04,.67),scale(.35,.15),function() signal:FireServer("Lock",i,version) end)
        label(lock,a[4] and "Unlock" or "Lock",.02,.08,.96,.84)
        local sell
        local yes=false
        sell=button(card,"Sell","ff6453",scale(.42,.67),scale(.54,.15),function()
            if a[4] or selected==i then return end
            if yes then signal:FireServer("Sell",i,version) else yes=true sell.TextLabel.Text="Confirm?" end
        end)
        label(sell,(a[4] or selected==i) and "Protected" or "Sell $"..N.fmt(N.scale(item.rate,3)),.03,.06,.94,.88)
        local equip=cta(card,selected==i and "Unequip" or "Equip","78f134",function()
            signal:FireServer("Select",selected==i and 0 or i)
            U.close()
        end)
        equip.Position=scale(.05,.846)
        equip.Size=scale(.9,.13)
    end
    f.CanvasSize=offset(0,104+math.ceil(#list/3)*252)
end
local function leaders(f,w)
    local board=Http:JSONDecode(workspace:GetAttribute("Rankings") or "{}")
    local stride=math.floor((w-24)/3)
    local rows=1
    for i,key in {"Money","Speed","Time"} do
        local col=tile(f,({"78eb5a","32c4ff","b579ff"})[i],10+(i-1)*stride,12,stride-13,48)
        label(col,key=="Time" and "Playtime" or key,.04,.04,.92,.92)
        for j,row in board[key] or {} do
            local item=tile(f,"655886",10+(i-1)*stride,71+(j-1)*65,stride-13,54)
            label(item,j..". "..row.name,.02,.02,.96,.45)
            local number=key=="Time" and math.floor(tonumber(row.score)/60).." min" or N.fmt(row.score)
            label(item,number,.04,.48,.92,.48,"ffeb78")
            rows=math.max(rows,j)
        end
    end
    f.CanvasSize=offset(0,76+rows*65)
end
function U.discover(id)
    local toast=tile(canvas,"ffb824",math.floor(canvas.Size.X.Offset/2)-144,102,288,76)
    local v=petView(toast,id)
    v.Size=scale(.32,1)
    v.Position=scale(0,0)
    label(toast,"NEW DISCOVERY",.32,.08,.65,.36,"fffe85")
    label(toast,C.Animals[id][2],.32,.47,.65,.44)
    task.delay(1.15,function()
        tween(toast,.43,{Position=UDim2.new(0,16,.18,95)})
        tween(Instance.new("UIScale",toast),.45,{Scale=.01})
        game.Debris:AddItem(toast,.46)
    end)
end
local titles={Pack="Backpack",Leaders="Top explorers",Shop="Drill Shop",Trails="Trail Shop",Ranch="My Ranch",Index="Animal Index",Runes="Choose a Rune"}
function U.open(mode,keep)
    if attr("Danger") or not attr("Tier") then return end
    local root=p.Character and p.Character.PrimaryPart
    if root and root.Position.Z<0 then U.message("Cross the line to use this menu") return end
    U.close()
    U.menu=mode
    if not keep then U.toast.Text="" end
    overlay.Visible=true
    local w=math.floor(math.min(canvas.Size.X.Offset-40,mode=="Runes" and 745 or 890))
    local h=math.floor(math.min(canvas.Size.Y.Offset-40,(mode=="Index" or mode=="Ranch") and 575 or 461))
    local panel=create("Frame",overlay,{AnchorPoint=Vector2.new(.5,.5),Position=scale(.5,keep and .5 or .55),Size=offset(w,h)})
    finish(panel,"322852",18)
    if not keep then tween(panel,.19,{Position=scale(.5,.5)}) end
    local banner=tile(panel,mode=="Runes" and "bd60ff" or mode=="Shop" and "ff9427" or "26baff",0,0,w,64)
    icon(banner,mode=="Runes" and "Star" or mode=="Shop" and "Power" or mode=="Trails" and "Trail" or "Pets",0,.04,.1,.92)
    label(banner,titles[mode],.11,.1,.49,.8).TextXAlignment=Enum.TextXAlignment.Left
    U.title=label(banner,"$"..N.fmt(attr("Cash") or "0"),.615,.18,.27,.64,"a4ff57")
    local close=button(banner,"Close","ff4a59",UDim2.new(1,-60,0,6),offset(52,52),U.close)
    label(close,"X",.08,.04,.84,.88)
    local f=create("ScrollingFrame",panel,{Position=offset(3,68),Size=offset(w-6,h-72),BackgroundTransparency=1,BorderSizePixel=0,ScrollBarThickness=8,CanvasSize=offset(0,0),ScrollBarImageColor3=hex("ffc647")})
    U.scroll=f
    if mode=="Runes" then runes(f,w-6,h-72)
    elseif mode=="Pack" then pack(f,w-6)
    elseif mode=="Leaders" then leaders(f,w-6)
    elseif mode=="Index" then limited(f,w-6,index(f,w-6))
    elseif mode=="Ranch" then ranch(f,w-6)
    else shop(f,w-6,h-72,mode=="Trails") end
    if keep then f.CanvasPosition=keep end
end
for i,data in {{"Shop","Shop","92ef39"},{"Trails","Trail","2dc5ff"},{"Index","Index","bd63ff"},{"Ranch","House","32ccff"},{"Slow","Speed","ffab38"},{"Runes","Star","ffae35"}} do
    local btn=button(canvas,data[1],data[3],UDim2.new(0,12,.18,(i-1)*50),offset(119,42),function()
        if i==5 then signal:FireServer("Slow") else U.open(data[1]) end
    end)
    icon(btn,data[2],.01,.035,.34,.93)
    local title=label(btn,data[1],.35,.13,.61,.74)
    if i==5 then
        local function slow()
            title.Text=attr("Slow") and "Slow ON" or "Slow"
            btn.BackgroundColor3=hex(attr("Slow") and "8bec46" or data[3])
        end
        p:GetAttributeChangedSignal("Slow"):Connect(slow)
        slow()
    elseif i==6 then U.runes=btn btn.Visible=false end
end
for i,k in {"Pack","Leaders"} do
    local b=button(canvas,k,i==1 and "ffae40" or "a375ff",UDim2.new(1,-117,0,128+i*50),offset(108,43),function() U.open(k) end)
    icon(b,i==1 and "Inventory" or "Star",.02,.03,.35,.94)
    label(b,k,.35,.1,.61,.8)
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
    canvas.Effects.TextLabel.Text=U.reduced and "FX Low" or "FX Full"
end)
label(fx,"FX Full",.04,.04,.92,.92)
local function money()
    local cash="$"..N.fmt(attr("Cash") or "0")
    U.cash.Text=cash.."   +"..N.fmt(attr("Income") or "0").."/s"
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
        if U.menu=="Runes" and not attr("Offer") or attr("Danger") then U.close()
        elseif U.menu and U.menu~="Runes" then U.open(U.menu,U.scroll.CanvasPosition) end
    end)
end
for _,k in {"Bag","Tier","Trail","Selected","Danger","Offer","Owned","Claims","Mill","Ranch","Found","Carry"} do
    p:GetAttributeChangedSignal(k):Connect(refresh)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(refresh)
resize()
refresh()
money()
return U