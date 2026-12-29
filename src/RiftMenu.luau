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
local function panel(p,name,x,y,w,h,tint)
    local card=H.box(p,name,px(x,y),px(w,h),hex(tint or "292142"),14,2)
    UI.Stroke(card,hex("0c071c"),2)
    return card
end
local function button(p,key,title,theme,x,y,w,h,callback)
    local b=H.action(p,key,title,theme,px(x+w/2,y+h/2),w,h,math.min(24,h*.48),callback)
    b.ZIndex=8
    return b
end
local function nameOf(row)
    if row.kind=="pet" then return C.Animals[row.id][2] end
    if row.kind=="boost" then return "2× income • 60s" end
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
        button(f,"Odds","View odds","purple",tx+rw/2-102,ty+178,204,49,function() ui.rift("Odds") end)
    end
    text(f,"Rule","Uses one item • Replaces the current mutation • Size stays the same",tx,ty+height-69,rw,60,18,"dbd6fa")
    button(f,"Cancel","Cancel","red",14,h-72,w*.32,59,function() ui.open(target.owned and "Ranch" or "Pack") end)
    button(f,"Apply",quote and "Confirm replacement" or "Select a mutation",quote and "green" or "gray",
        w*.34+14,h-72,w*.66-28,59,function()
            if quote then ask("RiftApply",quote.serial,quote.revision,quote.token) end
        end)
end

function Menu.draw(ui,f,w,h)
    local r=read("Rift")
    if not r.items then return end
    if ui.menu=="Mutate" then mutations(ui,f,w,h,r) return end
    local portrait=w<700
    local zone=R.nextZone(r)
    local level=C.highest(player:GetAttribute("Speed"))
    local source=zone or level
    local total,items=0,0
    for _,v in r.caps do total+=v end
    for _,v in r.items do items+=v end
    local bar=panel(f,"Progress",12,10,w-24,85,"39235c")
    H.pattern(bar,14).ImageTransparency=.93
    local bw=w-24
    local progress=r.used and r.progress or r.initial
    local goal=r.used and 10 or 3
    local title=r.used and C.Zones[level].name.." deliveries" or "First free egg"
    text(bar,"Goal",title.."   "..progress.." / "..goal,16,6,bw*.58,32,22,"ffffff",true)
    local track=H.box(bar,"Track",px(16,49),px(bw*.54,18),hex("140d28"),9,4)
    if progress>0 then H.box(track,"Fill",px(0,0),px(bw*.54*progress/goal,18),hex("50efda"),9,5) end
    text(bar,"Capsules","Capsules  ×"..total,bw*.59,6,bw*.4,33,23,"ffdd64")
    local sub=r.used and "Free egg claimed" or zone and "Free egg ready!" or progress==3 and "Finish the tutorial" or "Complete tutorial + 3 rescues"
    text(bar,"Free",sub,bw*.58,42,bw*.41,30,18,"c4faff")
    local tabs={"Pets","Odds","Items"}
    for i,k in tabs do
        local width=(w-20)/3
        button(f,k,k=="Items" and "Items  ×"..items or k,tab==k and "purple" or "blue",13+(i-1)*width,106,width-7,47,function() ui.rift(k) end)
    end
    local top,space=164,h-256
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
    elseif tab=="Odds" then
        local rows=math.ceil(#C.RiftPool/2)
        local width=(w-23)/2
        local stride=space/rows
        for i,row in C.RiftPool do
            local x=11+math.floor((i-1)/rows)*width
            local y=top+(i-1)%rows*stride
            local line=panel(f,"Odds"..i,x,y,width-6,stride-4,row.id==R.dragon and "672b8b" or i%2==0 and "292543" or "202039")
            text(line,"Reward",nameOf(row),10,1,width*.65,stride-6,19,"ffffff",true)
            text(line,"Odds",R.odds(row),width*.68,1,width*.28,stride-6,19,"ffdc66")
        end
    elseif tab=="Items" then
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
        local columns=portrait and 3 or 5
        local width=(w-18)/columns
        local height=(space-37)/(portrait and 2 or 1)
        for id=R.first,R.dragon do
            local i=id-R.first
            local left=12+(i%columns)*width+(portrait and i>=3 and width/2 or 0)
            local card=panel(f,"Pet"..id,left,top+math.floor(i/columns)*height,width-6,height-6,id==R.dragon and "522076" or "29204d")
            UI.Stroke(card,hex(id==R.dragon and "ffcd66" or "8c52d1"),2)
            text(card,"Odds",R.pets[id].odds.."%",6,4,width-18,26,22,"ffdf73")
            preview(card,{id,1,2},4,31,width-14,height-101,ui)
            text(card,"PetName",C.Animals[id][2],4,height-67,width-14,29,21)
            text(card,"Income","$"..N.fmt(C.base({id,[9]=source})).."/s",4,height-37,width-14,24,18,"98fcad")
        end
        text(f,"Other","Mutation items 25%   •   2× income 15%   •   Rift mutation 5%",12,top+space-35,w-24,30,18,"d7cbff")
    end
    local line=zone and (r.used and "Next capsule • " or "Free egg • ")..C.Zones[zone].name or "Base income • "..C.Zones[source].name
    text(f,"Biome",line,16,h-83,w*.51,34,21,"b9fcff",true)
    local small=text(f,"Boost","",16,h-49,w*.51,29,17,"ffdf90",true)
    local function tickBoost()
        local remaining=math.ceil(r.boostEnd-workspace:GetServerTimeNow())
        small.Text=remaining>0 and "2× income • "..remaining.."s left" or r.used and "10 top-biome deliveries per capsule" or "Complete the tutorial and 3 rescues"
        if remaining>0 and small.Parent then task.delay(1,tickBoost) end
    end
    tickBoost()
    button(f,"Open",zone and (r.used and "Open capsule" or "Open free egg") or "Egg locked",zone and "green" or "gray",
        w*.55,h-78,w*.45-13,66,function()
            if zone then ask("RiftOpen",r.serial,player:GetAttribute("Revision"),zone) end
        end)
end

function Menu.bind(ui)
    function ui.rift(page)
        tab=page or "Pets"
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
            result=a
            if ui.menu=="Rift" then ui.open("Rift",Vector2.zero)
            else ui.message("Rift reward • "..nameOf(a)) end
            if a.kind=="pet" then task.defer(ui.capture,a.id,a.new) end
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
        if host:FindFirstChild("Odds") and hits(host.Odds,.44) then ui.rift("Odds") return true end
        if hits(host.OpenEgg,.48) then ui.rift("Pets") return true end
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
