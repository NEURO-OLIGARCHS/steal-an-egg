-- Shared HUD window. The client can request a roll or a quote, never a reward.
local Rep=game.ReplicatedStorage
local C=require(Rep.Balance)
local N=require(Rep.Amount)
local R=C.Rift
local H=require(Rep.HudStyle)
local UI=require(Rep.StudUI)
local player=game.Players.LocalPlayer
local signal=Rep:WaitForChild("ExpeditionSignal")
local Http=game:GetService("HttpService")
local px,hex=UDim2.fromOffset,Color3.fromHex
local Menu={}
local tab,result,target,quote,pending
local function read(k)
    return Http:JSONDecode(player:GetAttribute(k) or "{}")
end
local function text(p,key,value,x,y,w,h,size,color,left)
    local label=H.text(p,key,value,px(x,y),px(w,h),size,hex(color or "ffffff"),left and Enum.TextXAlignment.Left or Enum.TextXAlignment.Center)
    label.ZIndex=6
    return label
end
local function panel(p,name,x,y,w,h,tint,edge)
    local card=H.box(p,name,px(x,y),px(w,h),hex(tint or "292142"),14,2)
    UI.Stroke(card,hex(edge or "0c071c"),2)
    return card
end
local function button(p,key,title,theme,x,y,w,h,callback)
    local b=H.action(p,key,title,theme,px(x+w/2,y+h/2),w,h,math.min(24,h*.48),callback)
    b.ZIndex=8
    return b
end
local function nameOf(row)
    if row.kind=="pet" then return C.Animals[row.id][2] end
    if row.kind=="boost" then return "2× income • 2 min" end
    return C.Mutations[row.id][1].." mutation"
end
local function preview(parent,a,x,y,w,h,ui)
    return require(Rep.RanchMenu).preview(parent,a,x,y,w,h,false,ui)
end
local function ask(op,serial,revision,payload)
    if pending then return end
    local stamp=os.clock()
    pending=stamp
    signal:FireServer(op,serial,revision,payload)
    task.delay(3,function() if pending==stamp then pending=nil end end)
end
local function mutations(ui,f,w,h,r)
    local a=target and target.a
    if not a or player:GetAttribute("Revision")~=target.revision then
        text(f,"Changed","Selection changed. Choose an animal again.",15,80,w-30,55,26)
        button(f,"Back","Ranch","blue",w/2-110,170,220,60,function() ui.open("Ranch") end)
        return
    end
    local portrait=w<700
    local left=portrait and w-24 or 336
    local height=portrait and 247 or h-101
    local model=panel(f,"Pet",12,12,left,height,"23143e")
    text(model,"Name",C.Animals[a[1]][2],8,6,left-16,38,28)
    local width=portrait and left*.46 or left
    preview(model,a,4,43,width-8,portrait and 190 or height-164,ui)
    local x=portrait and width or 10
    local y=portrait and 56 or height-120
    local tw=left-x-10
    local old=a[2]==1 and "None" or C.Mutations[a[2]][1]
    text(model,"Current","Current • "..old,x,y,tw,26,19,"e3d8ff")
    text(model,"Before","$"..N.fmt(quote and quote.old or C.rate(a)).."/s",x,y+27,tw,27,22,"a2ff92")
    if target.mutation then
        text(model,"New","Replace with "..C.Mutations[target.mutation][1],x,y+57,tw,26,19,"ffd561")
        text(model,"After",quote and "$"..N.fmt(quote.new).."/s" or "Checking…",x,y+84,tw,30,22,"a2ff92")
    end
    local tx,ty=portrait and 12 or left+28,portrait and height+24 or 12
    local rw=w-tx-12
    text(f,"Inventory","Choose one item",tx,ty,rw,38,26)
    local n=0
    for id=2,#C.Mutations do
        local count=r.items[tostring(id)] or 0
        if count<=0 then continue end
        local mw=rw/2
        local buttonText=C.Mutations[id][1].."  ×"..count
        button(f,"Item"..id,buttonText,id==a[2] and "gray" or target.mutation==id and "green" or "purple",
            tx+n%2*mw+3,ty+46+math.floor(n/2)*53,mw-7,47,function()
                if id==a[2] then ui.message("This mutation is already active.") return end
                if pending then return end
                quote=nil
                target.mutation=id
                ask("RiftConfirm",r.serial,target.revision,{index=target.index,owned=target.owned,mutation=id,
                    species=a[1],before=a[2],size=a[3]})
                ui.open("Mutate",Vector2.zero)
            end)
        n+=1
    end
    if n==0 then
        text(f,"Empty","Earn mutation items from Rift Eggs.",tx,ty+108,rw,60,24,"cbb6ff")
        button(f,"Rewards","Rewards","purple",tx+rw/2-102,ty+178,204,49,function() ui.rift() end)
    end
    text(f,"Rule","Uses one item • Replaces the current mutation • Size stays the same",tx,h-151,rw,60,18,"dbd6fa")
    button(f,"Cancel","Cancel","red",14,h-72,w*.32,59,function() ui.open(target.owned and "Ranch" or "Pack") end)
    button(f,"Apply",quote and "Confirm replacement" or "Select a mutation",quote and "green" or "gray",
        w*.34+14,h-72,w*.66-28,59,function()
            if quote then ask("RiftApply",quote.serial,quote.revision,quote.token) end
        end)
end

-- Small vector stickers reuse the HUD palette and scale with the window.
local function spray(parent,x,y,rift)
    local can=H.box(parent,"Spray",px(x,y),px(46,66),nil,nil,5)
    can.AnchorPoint=Vector2.new(.5,.5)
    can.Rotation=-16
    local function part(name,left,top,w,h,color)
        local p=H.box(can,name,px(left,top),px(w,h),hex(color),5,5)
        UI.Stroke(p,hex("150e31"),3)
        return p
    end
    part("Nozzle",15,0,18,14,"f9ffff")
    part("Cap",7,11,32,14,rift and "f381ff" or "ffe451")
    local body=part("Can",3,19,40,46,"ffffff")
    UI.Gradient(body,rift and UI.seq(hex("ee77ff"),hex("6121ef")) or
        UI.seq({0,hex("ff5097")},{.35,hex("ffda45")},{.63,hex("3dfddd")},{1,hex("6381ff")}),55)
    if rift then
        H.image(body,"rbxassetid://134244641375149",px(20,23),37,0,7)
    else
        text(body,"Mark","?",0,0,40,43,32)
    end
    for i=-1,1 do
        H.box(can,"Mist",px(39+math.abs(i)*7,4+i*8),px(6,6),hex(rift and "ffadff" or "fff491"),3,6)
    end
end

local function showcase(ui,f,w,top,space,portrait)
    local gap=10
    local strip=portrait and 122 or 87
    local grid=space-strip-gap
    local heroW=portrait and w-24 or math.floor(w*.4)
    local heroH=portrait and math.floor(grid*.46) or grid
    local x0=portrait and 12 or 12+heroW+gap
    local y0=portrait and top+heroH+gap or top
    local cellW=(w-x0-12-gap)/2
    local cellH=(top+grid-y0-gap)/2
    for id=R.first,R.dragon do
        local hero=id==R.dragon
        local i=id-R.first
        local x=hero and 12 or x0+i%2*(cellW+gap)
        local y=hero and top or y0+math.floor(i/2)*(cellH+gap)
        local cw,ch=hero and heroW or cellW,hero and heroH or cellH
        local card=panel(f,"Pet"..id,x,y,cw,ch,"ffffff",hero and "ffd076" or "7955c2")
        UI.Gradient(card,UI.seq(hex(hero and "391360" or "211744"),hex(hero and "a238df" or "533292")),65)
        local rays=H.box(card,"Light",px(3,3),px(cw-6,ch-6),nil,nil,3)
        rays.ClipsDescendants=true
        local burst=UI.Sunburst(rays,math.max(cw,ch)*1.45,{Transparency=hero and .76 or .92,ZIndex=3})
        if hero and not ui.reduced then
            local spin=game:GetService("TweenService"):Create(burst,TweenInfo.new(45,Enum.EasingStyle.Linear,Enum.EasingDirection.InOut,-1),{Rotation=360})
            spin:Play()
            card.Destroying:Once(function() spin:Cancel() end)
        end
        local foot=hero and 43 or 31
        preview(card,{id,1,2},hero and 4 or 21,3,hero and cw-8 or cw-42,ch-foot,ui)
        local badge=panel(card,"Chance",7,7,hero and 99 or 71,hero and 40 or 30,hero and "ffad28" or "281b53",hero and "ffe998" or "ac84ff")
        badge.ZIndex=5
        text(badge,"Percent",R.pets[id].odds.."%",0,0,badge.Size.X.Offset,badge.Size.Y.Offset,hero and 28 or 22,hero and "ffffff" or "ffe782")
        text(card,"PetName",C.Animals[id][2],4,ch-foot,cw-8,foot-2,hero and 33 or 23,hero and "ffe586" or "ffffff")
    end
    local width=(w-44)/3
    for i,data in {{"Random Mutation","25%","244279","52e5ff"},{"Rift Mutation","5%","552278","ee83ff"},{"×2 Cash · 2 min","15%","125261","4effbd"}} do
        local tile=panel(f,"Bonus"..i,12+(i-1)*(width+gap),top+grid+gap,width,strip,data[3],data[4])
        H.pattern(tile,14).ImageTransparency=.93
        local cx=portrait and width*.26 or 48
        if i==3 then H.image(tile,"rbxassetid://88694661500877",px(cx,42),78,-9)
        else spray(tile,cx,42,i==2) end
        text(tile,"Percent",data[2],portrait and width*.47 or 88,portrait and 18 or 6,portrait and width*.51 or width-96,42,33,data[4])
        text(tile,"Name",data[1],portrait and 4 or 88,strip-39,portrait and width-8 or width-96,33,22)
    end
end

local function details(f,w,h)
    local shade=H.box(f,"Details",px(0,0),px(w,h),hex("0d0625"),20,20)
    shade.BackgroundTransparency=.22
    shade.Active=true
    local pw,ph=math.min(w-32,494),394
    local box=panel(shade,"Rates",(w-pw)/2,(h-ph)/2,pw,ph,"261948","bc89ff")
    text(box,"Heading","Random Mutation · 25%",10,6,pw-20,39,26,"ffe995")
    local y=49
    for _,row in C.RiftPool do
        if row.kind~="item" or row.id==R.mutation then continue end
        local m=C.Mutations[row.id]
        text(box,"Name",m[1],24,y,pw*.6,29,21,m[3],true)
        text(box,"Rate",R.odds(row),pw-137,y,119,29,21)
        y+=30
    end
    button(box,"Dismiss","OK","blue",pw/2-85,ph-63,170,52,function() shade:Destroy() end)
end

function Menu.draw(ui,f,w,h)
    local r=read("Rift")
    if not r.items then return end
    if ui.menu=="Mutate" then mutations(ui,f,w,h,r) return end
    local portrait=w<700
    local zone=R.nextZone(r)
    local level=C.highest(player:GetAttribute("Speed"))
    local total=0
    for _,v in r.caps do total+=v end
    local header=f.Parent
    header.BackgroundColor3=hex("301c56")
    f.BackgroundColor3=hex("170e31")
    header.Emblem.Image="rbxassetid://134244641375149"
    header.Title.Size=px(w-311,63)
    header.Title.UIGradient.Color=UI.seq(hex("ffffff"),hex("c18aff"))
    local bag=button(header,"Inventory",tab=="Items" and "<" or "","purple",w-121,-21,68,69,function()
        if tab=="Items" then tab=nil else tab="Items" end
        result=nil
        ui.open("Rift",Vector2.zero)
    end)
    if tab~="Items" then H.image(bag,"rbxassetid://128512969418141",px(34,31),61,-10,15) end
    button(header,"Info","i","blue",w-200,-21,68,69,function()
        if f:FindFirstChild("Details") then f.Details:Destroy() else details(f,w,h) end
    end)
    local top,space=12,h-105
    if result then
        local card=panel(f,"Reward",13,top,w-26,space,"271448")
        local pet=result.kind=="pet"
        local left=pet and (portrait and 0 or w*.4) or 0
        local width=w-left-26
        local y=portrait and pet and space*.47 or space*.12
        if pet then
            preview(card,{result.id,1,result.size},8,4,portrait and width-16 or left-10,portrait and y-8 or space-8,ui)
        end
        text(card,"Heading",result.new and "NEW PET ADDED TO THE INDEX!" or "RIFT REWARD",left+8,y,width-16,32,21,"eeb1ff")
        text(card,"Title",nameOf(result),left+8,y+39,width-16,52,36,"ffffff")
        local details=pet and C.Sizes[result.size][1].."  •  $"..N.fmt(result.rate).."/s  •  In pack"
            or result.kind=="item" and "Saved to mutation items" or "Income bonus active"
        text(card,"RewardInfo",details,left+8,y+100,width-16,36,22,"a0ff83")
        text(card,"Chance",result.odds.."  •  "..C.Zones[result.zone].name,left+8,y+143,width-16,30,19,"e9defd")
    elseif tab=="Items" then
        text(f,"Inventory","Mutation items",12,top,w-24,38,28)
        top+=45
        space-=45
        local count=0
        for id=2,#C.Mutations do
            local amount=r.items[tostring(id)]
            if not amount then continue end
            local width=(w-24)/3
            local card=panel(f,"Item"..id,12+count%3*width,top+math.floor(count/3)*57,width-6,51)
            text(card,"Name",C.Mutations[id][1].."  ×"..amount,4,1,width-14,26,19,C.Mutations[id][3])
            text(card,"Income","×"..C.Mutations[id][2]/100 .." income",4,26,width-14,22,16,"baf9c5")
            count+=1
        end
        if count==0 then text(f,"Empty","No mutation items yet",10,top+31,w-20,48,29,"d2bffb") end
        text(f,"How","Select a pet in Ranch or tap it on your lawn to replace its mutation.",12,top+space-76,w-24,32,19)
        button(f,"Ranch","Open Ranch","green",w/2-119,top+space-42,238,43,function() ui.open("Ranch") end)
    else
        showcase(ui,f,w,top,space,portrait)
    end
    local bw=portrait and 221 or 350
    local lw=w-bw-42
    local title=zone and (r.used and C.Zones[zone].name or "Free Rift Egg") or
        (r.used and C.Zones[level].name.." deliveries" or "First free egg")
    text(f,"Biome",title,17,h-82,lw,35,24,"c6faff",true)
    local remaining=(r.used and C.Rift.deliveries-r.progress or 3-r.initial)
    local small=text(f,"Boost","",17,h-46,lw,30,19,"ffdf90",true)
    local function tickBoost()
        if not small.Parent then return end
        local seconds=math.ceil(r.boostEnd-workspace:GetServerTimeNow())
        small.Text=seconds>0 and string.format("×2 Cash  %d:%02d",seconds//60,seconds%60)
            or zone and (r.used and (total==1 and "Capsule ready" or total.." capsules ready") or C.Zones[zone].name)
            or remaining==0 and "Finish the tutorial" or remaining.." more "..(remaining==1 and "delivery" or "deliveries")
        if seconds>0 then task.delay(1,tickBoost) end
    end
    tickBoost()
    button(f,"Open",result and "Rewards" or zone and (r.used and "Open capsule" or "Open free egg") or "Locked",
        result and "blue" or zone and "green" or "gray",w-bw-13,h-79,bw,66,function()
            if result then ui.rift()
            elseif zone then ask("RiftOpen",r.serial,player:GetAttribute("Revision"),zone) end
        end)
end

local function trackDeliveries(ui)
    local stand=require(Rep.RiftIncubator)
    local bar=panel(ui.gui,"RiftDeliveries",0,0,230,51,"24133f","b668ff")
    bar.Visible=false
    bar.AnchorPoint=Vector2.new(.5,1)
    local scale=UI.new("UIScale",{},bar)
    local label=text(bar,"Label","",4,1,222,28,21)
    local fill=H.box(bar,"Fill",px(8,32),px(0,11),hex("53fff2"),6,5)
    H.box(bar,"Track",px(8,32),px(214,11),hex("130b20"),6,3)
    local available=false
    local anchor=stand.frame:PointToWorldSpace(Vector3.new(0,22,-1.882))
    -- Share the portal's distance and frame throttle. Keep the meter in reach at the lectern.
    stand.positionMeter=function(camera,distance)
        if not available or distance>105 or ui.menu or ui.hatching then
            bar.Visible=false
            return
        end
        local point=camera:WorldToScreenPoint(anchor)
        local size=ui.gui.AbsoluteSize
        local factor=math.clamp(size.Y/760,.62,1)
        local margin=118*factor
        bar.Visible=point.Z>0 and point.X>margin and point.X<size.X-margin and point.Y<size.Y
        if bar.Visible then
            scale.Scale=factor
            bar.Position=px(point.X,math.max(58*factor,point.Y))
        end
    end
    local function update()
        local r=read("Rift")
        available=r.items~=nil
        if not available then return end
        local ready=R.nextZone(r)~=nil
        stand.setReady(ready)
        local goal=r.used and C.Rift.deliveries or 3
        local done=r.used and r.progress or r.initial
        label.Text=ready and "EGG READY!" or done==goal and "Finish tutorial" or done==goal-1 and "1 delivery left" or (goal-done).." deliveries left"
        label.TextColor3=hex(ready and "ffe271" or "ffffff")
        fill.Size=px(214*done/goal,11)
        fill.Visible=done>0
        fill.BackgroundColor3=hex(ready and "ffcb46" or "53fff2")
    end
    player:GetAttributeChangedSignal("Rift"):Connect(update)
    update()
end

function Menu.bind(ui)
    trackDeliveries(ui)
    function ui.rift()
        tab=nil
        result=nil
        ui.open("Rift")
    end
    function ui.mutate(owned,index,revision)
        if revision~=player:GetAttribute("Revision") then return end
        local a=read(owned and "Owned" or "Bag")[index]
        if not a or not R.canApply(C.Animals[a[1]]) then return end
        target={owned=owned,index=index,a=a,revision=revision}
        quote=nil
        ui.open("Mutate")
    end
    local function ready()
        local r=read("Rift")
        ui.freeRift=r.freeZone and not r.used
        if ui.freeRift and not ui.riftNotified then
            ui.riftNotified=true
            task.delay(.8,function()
                if ui.freeRift then ui.message("Your free Rift Egg is ready!") end
            end)
        end
    end
    player:GetAttributeChangedSignal("Rift"):Connect(ready)
    task.defer(ready)
    signal.OnClientEvent:Connect(function(event,a,b)
        if event=="RiftResult" then
            pending=nil
            local function complete(reopen)
                tab=nil
                result=a
                if reopen then ui.open("Rift",Vector2.zero)
                else ui.message("Rift reward • "..nameOf(a)) end
                if a.kind=="pet" then task.defer(ui.capture,a.id,a.new) end
            end
            if ui.menu=="Rift" then
                require(Rep.RiftHatch).play(ui,a,nameOf(a),complete)
            else complete(false) end
        elseif event=="RiftPulse" then
            local camera=workspace.CurrentCamera
            local stand=require(Rep.RiftIncubator)
            if camera and (camera.CFrame.Position-stand.frame.Position).Magnitude<105 then stand.pulse(b) end
        elseif event=="RiftDiscovery" then
            local msg=a.." hatched "..C.Animals[b][2].." ("..R.pets[b].odds.."%)!"
            local channels=game:GetService("TextChatService"):FindFirstChild("TextChannels")
            local channel=channels and channels:FindFirstChild("RBXGeneral")
            if channel then channel:DisplaySystemMessage(msg) end
            if not ui.hatching then ui.message(msg,4) end
        elseif event=="RiftQuote" then
            pending=nil
            if ui.menu=="Mutate" and target and target.revision==b.revision and target.mutation==b.mutation
                and target.index==b.index and target.owned==b.owned then
                quote=b
                quote.token=a
                ui.open("Mutate",Vector2.zero)
            end
        elseif event=="RiftApplied" then
            pending=nil
            if ui.menu=="Mutate" then ui.close() end
            ui.message(a.." mutation applied!")
        elseif event=="RiftError" then
            pending=nil
            quote=nil
            if ui.menu=="Mutate" then ui.close() end
            ui.message(a)
        end
    end)
end
-- Project a pointer ray onto the rendered parts without making them collide or affect mining.
function Menu.tap(ui,x,y,touch)
    if ui.menu or player:GetAttribute("Danger") then return false end
    local root=player.Character and player.Character.PrimaryPart
    if not root then return false end
    local cam=workspace.CurrentCamera
    local ray=touch and cam:ViewportPointToRay(x,y) or cam:ScreenPointToRay(x,y)
    local function hits(part,pad)
        local origin=part.CFrame:PointToObjectSpace(ray.Origin)
        local dir=part.CFrame:VectorToObjectSpace(ray.Direction)
        local half=part.Size*.5+Vector3.one*pad
        local start,finish=0,200
        for _,axis in {"X","Y","Z"} do
            local d=dir[axis]
            if math.abs(d)<.00001 then
                if math.abs(origin[axis])>half[axis] then return end
            else
                local a,b=(-half[axis]-origin[axis])/d,(half[axis]-origin[axis])/d
                start=math.max(start,math.min(a,b))
                finish=math.min(finish,math.max(a,b))
                if finish<start then return end
            end
        end
        return start
    end
    local world=workspace.Expedition
    local hub=world.Hub:FindFirstChild("Permanent")
    local host=hub and hub:FindFirstChild("RiftIncubator")
    if host and host:FindFirstChild("OpenEgg") and (root.Position-host.OpenEgg.Position).Magnitude<=42 then
        if hits(host.OpenEgg,.48) then ui.rift() return true end
    end
    if player:GetAttribute("Carry") or root.Position.Z<25 then return false end
    local index,best=nil,math.huge
    for _,m in world.Residents:GetChildren() do
        if m:GetAttribute("Owner")~="User_"..player.UserId or not R.canApply(C.Animals[m:GetAttribute("Animal")]) then continue end
        if ((root.Position-m:GetPivot().Position)*Vector3.new(1,0,1)).Magnitude>math.max(11,m:GetExtentsSize().X*.6) then continue end
        for _,part in m:GetDescendants() do
            if not part:IsA("BasePart") or part.Transparency>=1 then continue end
            local t=hits(part,.04)
            if t and t<best then best=t index=tonumber(m.Name:match("_(%d+)$")) end
        end
    end
    if index then ui.mutate(true,index,player:GetAttribute("Revision")) return true end
    return false
end
return Menu
