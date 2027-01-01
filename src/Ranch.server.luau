local Players=game:GetService("Players")
local R=game.ReplicatedStorage
local Run=game:GetService("RunService")
local Http=game:GetService("HttpService")
local C=require(R.Balance)
local S=require(R.Specimens)
local Profiles=require(script.Parent.Profiles)
local Rift=require(script.Parent.RiftService)
local function checkpoint(s)
    -- Coalesce rapid openings. Release still snapshots the whole profile on disconnect.
    if s.riftSave then s.riftDirty=true return end
    s.riftSave=true
    task.defer(function()
        if not s.profile.closing then Profiles.save(s.profile,false) end
        task.delay(6,function()
            s.riftSave=nil
            if s.riftDirty and not s.profile.closing then
                s.riftDirty=nil
                checkpoint(s)
            end
        end)
    end)
end
local W=workspace.Expedition
local V,CF,hex=Vector3.new,CFrame.new,Color3.fromHex
local random=Random.new()
local Roll=require(script.Parent.HatchRoll)
-- Roll once at spawn. Keep ordinary rolls private until the shell breaks.
local rolls={}
local director
local function seed(m)
    local luck=Roll.luck(random,m:GetAttribute("Zone"))
    rolls[m]=luck
    m:SetAttribute("LuckBoost",luck>=25 and luck or nil)
end
-- Rotate the first design on each server so the odd slot is unbiased.
local rotation={}
for zone,z in C.Zones do
    if z.id=="valley" or z.id=="factory" or z.id=="volcano" then rotation[zone]=random:NextInteger(1,#z.nodes) end
end
local junglePoints={}
local mawSlot=false
local jungleSlot=random:NextInteger(1,2)
for _,m in W.Fossils:GetChildren() do
    local zone=m:GetAttribute("Zone")
    local kind=m:GetAttribute("Kind")
    local replacement
    if zone==4 and kind==9 and not m:GetAttribute("EventEgg") then
        mawSlot=not mawSlot
        m:SetAttribute("Maw",mawSlot)
    end
    if zone==1 then
        local starter=m:GetAttribute("Starter")
        local point=m:GetPivot().Position
        if not S.clear(point,zone,junglePoints) then
            point=assert(S.scatter(random,zone,junglePoints,starter),"No clear jungle site")
            m:PivotTo(CF(point))
        end
        table.insert(junglePoints,point)
        replacement=C.Zones[zone].nodes[starter and 1 or jungleSlot]
        if not starter then jungleSlot=3-jungleSlot end
    elseif rotation[zone] and not m:GetAttribute("EventEgg") then
        local nodes=C.Zones[zone].nodes
        replacement=nodes[rotation[zone]]
        rotation[zone]=rotation[zone]%#nodes+1
    elseif kind==24 then
        -- Compatibility with older local scenes that still contain the retired jackpot site.
        replacement=C.Zones[zone].nodes[1]
    end
    if replacement and (zone==1 or replacement~=kind) then
        local normal=S.fossil(replacement,m:GetPivot().Position,zone)
        normal:SetAttribute("Starter",m:GetAttribute("Starter"))
        m:Destroy()
        m=normal
        m.Parent=W.Fossils
    else
        S.prepareEgg(m)
    end
    seed(m)
end
local states,occupied,loose={},{},{}
local N=require(R.Amount)
local Style=require(R.RanchStyle)
local Showcase=require(script.Parent.Showcase)
local Achievements=require(R.Content.Achievements)
local Models=require(R.Content.Models)
local function folder(name)
    local f=Instance.new("Folder",W)
    f.Name=name
    return f
end
local free=folder("Hatchlings")
local residents=folder("Residents")
local signal=Instance.new("RemoteEvent")
signal.Name="ExpeditionSignal"
local function clock() return workspace:GetServerTimeNow() end
local function choose(list) return list[random:NextInteger(1,#list)] end
local function notify(p,message,sound)
    signal:FireClient(p,"Message",message,sound)
end
local function character(p)
    local char=p.Character
    local h=char and char:FindFirstChildOfClass("Humanoid")
    local root=char and char:FindFirstChild("HumanoidRootPart")
    -- A non-finite position passes every range comparison, so treat it as no character.
    if h and root and h.Health>0 and root.Position==root.Position then return root,h end
end
-- Token bucket per player. Bursts of ordinary actions pass, floods do not.
local function allow(s)
    local now=clock()
    local limit=C.Requests
    s.tokens=math.min(limit.burst,(s.tokens or limit.burst)+(now-s.lastRequest)*limit.rate)
    s.lastRequest=now
    if s.tokens<1 then return false end
    s.tokens-=1
    return true
end
local function movementSpeed(s,d)
    if s.testSpeed then
        local boost=math.clamp((s.testSpeed-102)/30,0,1)
        return s.inExpedition and s.testSpeed*C.RouteScale*(1+.97*boost) or s.testSpeed
    end
    local walk=s.slow and C.StartSpeed or C.walk(d.Speed,0)
    return s.inExpedition and walk*C.RouteScale or C.plaza(walk)
end
local function setRoute(p,s,h,inside)
    if s.inExpedition==inside then return end
    s.inExpedition=inside
    s.speed=movementSpeed(s,s.profile.data)
    h.WalkSpeed=s.speed
    p:SetAttribute("Effective",s.speed)
end
local tutorial
local function stats(p,state)
    local d=state.profile.data
    if N.less(d.Peak,d.Cash) then d.Peak=d.Cash end
    Rift.scale(d)
    local chosen=Rift.best(d,C.RanchSlots[d.Ranch])
    local improve=false
    for _,a in d.Bag do
        if chosen[a] then improve=true break end
    end
    p:SetAttribute("CanEquipBest",improve)
    state.income=Rift.income(d,director and director.income,os.time())
    for i,a in d.Animals do
        if a[1]==C.Rift.dragon and state.models[i] then
            local marker=state.models[i]:FindFirstChild("Marker")
            if marker then marker.Info.Yield.Text="$"..N.fmt(C.rate(a)).."/s" end
        end
    end
    state.speed=movementSpeed(state,d)
    state.power=C.Drills[d.Tier][2]
    state.revision=(state.revision or 0)+1
    p:SetAttribute("Revision",state.revision)
    for k,v in {Speed=d.Speed,Effective=state.speed,Slow=state.slow or false,Power=state.power,Cash=d.Cash,Tier=d.Tier,
        Drill=d.Drill,Income=state.income,Pen=state.slot,Selected=state.selected,Mill=d.Mill,Ranch=d.Ranch,Trail=C.TrailRank[d.Trail],Trails=d.Trails,
        Rescues=d.Rescues,Title=d.Title} do
        p:SetAttribute(k,v)
    end
    for k,v in {DrillSet=d.DrillSet,TrailSet=d.TrailSet,Found=d.Found,DiscoveryOrder=d.DiscoveryOrder or {},Variants=d.Variants,Owned=d.Animals,Bag=d.Bag,Claims=d.Claims,Feats=d.Feats} do
        p:SetAttribute(k,Http:JSONEncode(v))
    end
    local _,h=character(p)
    if h then h.WalkSpeed=state.speed end
    tutorial(p,state)
    p:SetAttribute("Rift",Http:JSONEncode(d.Rift))
end
-- First-session guide: skip every step whose goal is already met, so out-of-order play never stalls it.
local steps=#C.Tutorial.steps
function tutorial(p,s)
    local d=s.profile.data
    local f=s.tut or {}
    s.tut=f
    local met={
        function() return f.cracked or s.carry~=nil or d.Rescues>0 or #d.Animals>0 end,
        function() return s.carry~=nil or d.Rescues>0 end,
        function() return d.Rescues>0 end,
        function() return #d.Animals>0 end,
        function() return d.Mill>=1 or not N.less(d.Cash,C.MillUnlock) end,
        function() return d.Mill>=1 end,
        function() return not N.less(d.Speed,C.Zones[2].recommended) end,
        function() return d.Drill>=2 end,
        function() return d.Trails>0 or d.VisitedTrailShop end,
    }
    -- Saved progress is monotonic. Drops and catches only change the live target.
    while d.Tutorial<=steps and met[d.Tutorial]() do
        if d.Tutorial==4 then d.FirstResident=d.Animals[1][1] end
        d.Tutorial+=1
    end
    p:SetAttribute("FirstResident",d.FirstResident)
    s.chaseScale=(d.Rescues==0 and d.Tutorial<=steps) and C.Tutorial.firstChase or 1
    p:SetAttribute("VisitedTrailShop",d.VisitedTrailShop)
    p:SetAttribute("Tutorial",d.Tutorial)
    if Rift.unlock(d) then
        p:SetAttribute("Rift",Http:JSONEncode(d.Rift))
        checkpoint(s)
    end
end
local function appearance(state)
    local d=state.profile.data
    Style.apply(state.pen,d.Ranch,d.Mill,C.TrailRank[d.Trail])
end
local function animal(a,pos,height,loosePet)
    local spec=C.Animals[a[1]]
    local rift=C.Rift.pets[a[1]]
    height=(rift and rift.height or height)*C.scale(a[3],a[1])
    if rift then height=math.min(height,rift.height*1.12) end
    local m=S.creature(spec[1],pos,height)
    m:SetAttribute("SizeId",a[3] or 2)
    local tint=C.Colors[spec[4]]
    if a[2]>1 then
        -- Clients add the particles and light (Content.MutationFX). Set before the model replicates.
        m:SetAttribute("Mutation",a[2])
        for _,part in m:GetDescendants() do
            if part:IsA("BasePart") then Models.finish(part,a[2]) end
        end
    elseif not rift and spec[4]>=4 then
        local glow=Instance.new("Highlight",m)
        glow.FillColor=hex(tint)
        glow.OutlineColor=hex(tint)
        -- Authored bonus animals keep their own colours under a plain outline.
        glow.FillTransparency=spec[4]>=C.EventTier and 1 or .9
        glow.OutlineTransparency=.6
        glow.DepthMode=Enum.HighlightDepthMode.Occluded
        local core=m:FindFirstChildWhichIsA("BasePart")
        S.particles(core,tint,C.petGrade(spec[4]))
        if spec[4]>=5 then
            local light=Instance.new("PointLight",core)
            light.Color=hex(tint)
            light.Brightness=1.5
            light.Range=8
        end
    end
    local gui=S.label(m,pos+V(0,height+(loosePet and 1.94 or 1.48),0),"","ffffff",58)
    S.petLabel(gui,spec[4],N.fmt(C.rate(a)),loosePet)
    if rift then
        gui.Size=UDim2.fromOffset(238,66)
        gui.Title.Size=UDim2.fromScale(1,.32)
        gui.Title.Text=a[1]==C.Rift.dragon and "ECLIPSE DRAGON" or spec[2]
        if a[1]==C.Rift.dragon then
            gui.Title.UIStroke.Color=hex("64169c")
            for _,x in {.08,.92} do
                local moon=Instance.new("Frame")
                moon.Name="Eclipse"
                moon.AnchorPoint=Vector2.one*.5
                moon.Position=UDim2.fromScale(x,.16)
                moon.Size=UDim2.fromOffset(13,13)
                moon.BackgroundColor3=hex("100720")
                moon.BorderSizePixel=0
                Instance.new("UICorner",moon).CornerRadius=UDim.new(1,0)
                local rim=Instance.new("UIStroke",moon)
                rim.Thickness=2
                rim.Color=hex("eb9aff")
                moon.Parent=gui
            end
        end
        gui.Title.TextColor3=hex(a[1]==C.Rift.dragon and "ffe596" or "ffffff")
        local badge=gui.Title:Clone()
        badge.Name="RiftOdds"
        badge.Position=UDim2.fromScale(0,.33)
        badge.Text="RIFT EXCLUSIVE  •  "..rift.odds.."%"
        badge.TextColor3=hex("dc9dff")
        badge.Parent=gui
        gui.Yield.Size=gui.Title.Size
        gui.Yield.Position=UDim2.fromScale(0,.66)
    end
    m:SetAttribute("Animal",a[1])
    m:SetAttribute("Mutation",a[2])
    return m
end
-- The rarest animal ever secured stands beside the ranch gate.
local function exhibit(state)
    local best=state.profile.data.Best
    if not best then Showcase.clear(state.pen) return end
    local a=best.a
    Showcase.set(state.pen,{id=a[1],variant=a[2],title=C.Animals[a[1]][2],tier=C.Animals[a[1]][4],odds=best.odds})
end
local function placeAnimal(state,i,previous)
    local a=state.profile.data.Animals[i]
    local m=animal(a,Style.position(state.pen,state.profile.data.Animals,i),(3.2+C.petGrade(C.Animals[a[1]][4])*.28)*C.PetScale)
    m:PivotTo(m:GetPivot()*CFrame.Angles(0,math.pi,0))
    if C.Rift.pets[a[1]] then
        local center=state.pen.Lawn.Position
        local pad=math.min(27,m.Bounds.Size.Y*C.Animals[a[1]][6]*1.05)
        local cf=m:GetPivot()
        local x=math.clamp(cf.X,center.X-33+pad,center.X+33-pad)
        local z=math.clamp(cf.Z,center.Z-28+pad,center.Z+28-pad)
        m:PivotTo(cf+V(x-cf.X,0,z-cf.Z))
        m:SetAttribute("RiftPad",pad)
    end
    for _,part in m:GetDescendants() do
        if part:IsA("BasePart") then
            part.CanCollide=false
            part.CanTouch=false
            part.CanQuery=false
        end
    end
    m:SetAttribute("Owner",state.profile.key)
    m:SetAttribute("Home",m:GetPivot().Position)
    if previous then
        -- Mutation rebuilds the art, but the same animal keeps walking its current leg.
        for _,name in {"From","To","Depart","Span","Look","RestUntil","Greet"} do
            m:SetAttribute(name,previous:GetAttribute(name))
        end
        previous:Destroy()
    end
    m.Name=state.slot.."_"..i
    m.Parent=residents
    state.models[i]=m
end
local roaming=require(script.Parent.Roaming)
local function selectSlot(p,s,index)
    local a=s.profile.data.Bag[index]
    s.selected=a and index or 0
    p:SetAttribute("CarrySize",a and a[3])
    p:SetAttribute("Selected",s.selected)
    p:SetAttribute("Variant",a and a[2])
    p:SetAttribute("Carry",a and a[1])
end
local function clearCarry(p,state)
    state.carry=nil
    state.carryInfo=nil
    selectSlot(p,state,0)
    state.zone=nil
    p:SetAttribute("CarryAt",nil)
    p:SetAttribute("CarrySize",nil)
    p:SetAttribute("Carry",nil)
    p:SetAttribute("Variant",nil)
    p:SetAttribute("Danger",nil)
end
-- Runners still hit the map, but cannot stack, shove or fling each other.
if not workspace:IsCollisionGroupRegistered("Runners") then workspace:RegisterCollisionGroup("Runners") end
workspace:CollisionGroupSetCollidable("Runners","Runners",false)
local function runnerPart(part)
    if part:IsA("BasePart") then part.CollisionGroup="Runners" end
end
local function home(p,state)
    local root,h=character(p)
    if not root then return end
    clearCarry(p,state)
    -- The first character starts just inside the plaza, facing the first egg.
    local first=state.profile.data.FirstSpawnPending and not state.homeCharacter and not state.last
    state.profile.data.FirstSpawnPending=nil
    state.homeCharacter=p.Character
    local spawnAt=first and V(0,3.4,8) or state.pen.Gate.Position+V(0,3.4,-9)
    root.CFrame=CFrame.lookAt(spawnAt,V(0,spawnAt.Y,-30))
    root.AssemblyLinearVelocity=Vector3.zero
    root.AssemblyAngularVelocity=Vector3.zero
    state.outside=nil
    state.lawnSafe=nil
    state.knockUntil=nil
    root:SetAttribute("KnockUntil",nil)
    setRoute(p,state,h,false)
    h.WalkSpeed=state.speed
    state.last=root.Position
    state.credit=8
end
local function join(p)
    local profile=Profiles.open(p)
    if not profile then p:Kick("Could not safely open your ranch. Please reconnect.") return end
    if not p.Parent then Profiles.save(profile,true) return end
    local slot=table.find(occupied,false)
    if not slot then Profiles.save(profile,true) p:Kick("All ranches are occupied.") return end
    occupied[slot]=true
    local pen=W.Pens[tostring(slot)]
    local state={profile=profile,slot=slot,models={},pen=pen,selected=0,training=0,lastRequest=0,nextHit=0,credit=10}
    states[p]=state
    pen.Owner.Sign.Title.Text=p.DisplayName.."'s Ranch"
    local d=profile.data
    -- Older profiles may still have the original event pet in the pen or pack.
    if not d.EventOrigins then
        d.EventOrigins={}
        for _,list in {d.Animals,d.Bag} do
            for _,a in list do
                local key=tostring(a[1])
                if a[1]>=104 and a[1]<=115 and a[9] and d.Found[key] then
                    d.EventOrigins[key]=d.EventOrigins[key] or a[9]
                end
            end
        end
    end
    p:SetAttribute("EventOrigins",Http:JSONEncode(d.EventOrigins))
    Showcase.restore(d)
    if d.Title>0 and not Achievements.check(d.Title,d.Feats,d) then d.Title=0 end
    appearance(state)
    exhibit(state)
    stats(p,state)
    for i in profile.data.Animals do placeAnimal(state,i) end
    local function spawned(char)
        char.DescendantAdded:Connect(runnerPart)
        for _,part in char:GetDescendants() do runnerPart(part) end
        char:WaitForChild("HumanoidRootPart",10)
        if p.Character==char and states[p]==state and state.homeCharacter~=char then home(p,state) end
    end
    p.CharacterAdded:Connect(spawned)
    if p.Character then task.spawn(spawned,p.Character) end
end
local closing=0
local function leave(p)
    local state=states[p]
    if not state then return end
    states[p]=nil
    occupied[state.slot]=false
    state.pen:SetAttribute("Running",nil)
    state.pen.Owner.Sign.Title.Text="Open ranch"
    Style.apply(state.pen,1,1,0)
    Showcase.clear(state.pen)
    -- An unopened personal egg stays owed in the profile and returns next time.
    for _,m in state.models do m:Destroy() end
    closing+=1
    local ok,err=pcall(Profiles.save,state.profile,true)
    closing-=1
    if not ok then warn("Release save failed",err) end
end
for i=1,#W.Pens:GetChildren() do occupied[i]=false end
Players.PlayerAdded:Connect(join)
Players.PlayerRemoving:Connect(leave)
for _,p in Players:GetPlayers() do task.spawn(join,p) end
game:BindToClose(function()
    for p in states do task.spawn(leave,p) end
    while closing>0 do task.wait(.1) end
end)
task.spawn(function()
    while task.wait(54) do
        for p,state in states do
            -- A short data store outage is retried on the next pass. Only a lost or expired lease ends the session.
            task.spawn(function()
                Profiles.save(state.profile,false)
                if states[p] and not Profiles.safe(state.profile) then p:Kick("Ranch save interrupted. Reconnect to protect progress.") end
            end)
        end
    end
end)
-- extra: pursuitSpeed (voluntary drops only), private (only this player, for its whole life), life in seconds.
local function spawnAnimal(a,pos,zone,owner,finder,lock,extra)
    local height=(3.4+C.petGrade(C.Animals[a[1]][4])*.34)*C.PetScale
    local m=animal(a,pos,height,true)
    local now=clock()
    local lifetime=(extra and extra.life or C.Lifetime)+(finder and lock or 0)
    local info={animal=a,zone=zone,untilTime=now+lifetime,pos=pos,owner=owner or finder,release=now+(owner and (lock or 0)+C.Reserve or (lock or 0)+C.FinderReserve),lock=now+(lock or 0)}
    if extra then
        info.pursuitSpeed=extra.pursuitSpeed
        info.testSpawn=extra.testSpawn
        info.private=extra.private
        if extra.private then info.owner=extra.private info.release=info.untilTime end
    end
    loose[m]=info
    m:SetAttribute("Expires",info.untilTime)
    if lock then m:SetAttribute("Locked",info.lock) end
    if info.owner then
        m:SetAttribute("Fresh",finder~=nil)
        m:SetAttribute("Reserved",info.owner.UserId)
        m:SetAttribute("Release",info.release)
    end
    m.Parent=free
    task.delay(lifetime,function()
        if loose[m] then loose[m]=nil m:Destroy() end
    end)
    return m
end
local refill=table.create(#C.Zones,0)
local revealing={}
local function occupiedSites(zone)
    local points={}
    for _,other in W.Fossils:GetChildren() do
        if other:GetAttribute("Zone")==zone then table.insert(points,other:GetPivot().Position) end
    end
    if zone==1 then for _,pos in revealing do table.insert(points,pos) end end
    return points
end
local function valid(pos,zone)
    if not S.clear(pos,zone,occupiedSites(zone)) then return false end
    for _,info in loose do if (info.pos-pos).Magnitude<10 then return false end end
    return true
end
local function restore(starter,zone,maw)
    local points=occupiedSites(zone)
    for i=1,6 do
        local pos=S.scatter(random,zone,points,starter)
        if not pos then break end
        if not valid(pos,zone) then continue end
        local pool=C.Zones[zone].nodes
        local m=S.fossil((starter and pool[1]) or choose(pool),pos,zone)
        if maw then m:SetAttribute("Maw",true) end
        seed(m)
        m:SetAttribute("Born",clock())
        m:SetAttribute("Starter",starter)
        if not starter and random:NextNumber()<C.Special.anomaly.spawn then
            local hp=N.scale(m:GetAttribute("HP"),C.Special.anomaly.hp,100)
            if N.less(C.MaxEggHP,hp) then hp=C.MaxEggHP end
            m:SetAttribute("MaxHP",hp)
            m:SetAttribute("HP",hp)
            director.mark(m,"anomaly")
            signal:FireAllClients("Message",C.Zones[zone].name.."  •  An anomaly stone has appeared!","upgrade")
        end
        m.Parent=W.Fossils
        return
    end
    task.delay(2,restore,starter,zone,maw)
end
local function footing(pos)
    return V(math.clamp(pos.X,-66,66),C.floorY(pos.Z),math.min(pos.Z,-6))
end
local function mine(p,s,root,m)
    if typeof(m)~="Instance" or m.Parent~=W.Fossils or s.carry or s.selected>0 or clock()<s.nextHit then return end
    local ownerId=m:GetAttribute("OwnerId")
    if ownerId and ownerId~=p.UserId then return end
    local pos=m:GetPivot().Position
    if (pos-root.Position).Magnitude>C.Range or root.Position.Z>0 then return end
    local d=s.profile.data
    s.nextHit=clock()+C.Tick
    local damage,crit,echo=s.power,false,false
    local current=m:GetAttribute("HP")
    if s.oneHit then damage=current end
    local hp=N.less(damage,current) and N.sub(current,damage) or "0"
    m:SetAttribute("HP",hp)
    local id,zone=m:GetAttribute("Kind"),m:GetAttribute("Zone")
    if hp~="0" then
        signal:FireAllClients("Hit",p,pos+V(0,2,0),id,hp,damage,crit,1,0,0,nil,echo,nil,nil,nil,nil,m:GetAttribute("EggSize"))
        return
    end
    local maw=m:GetAttribute("Maw")
    local eggSize=m:GetAttribute("EggSize")
    local starter=m:GetAttribute("Starter")==true
    local fixedLuck=rolls[m] or m:GetAttribute("LuckBoost")
    rolls[m]=nil
    local eventEgg=m:GetAttribute("EventEgg")==true
    local special=m:GetAttribute("Special")
    m:Destroy()
    if d.Tutorial<=1 then s.tut.cracked=true tutorial(p,s) end
    local a,luck=Roll.draw(random,id,0,eggSize,fixedLuck,special,director.id,s.recent)
    s.recent={a[1],s.recent and s.recent[1]}
    local duration,power,tint=C.reveal(a,luck)
    local spots,twin={pos},nil
    local second
    if special=="meteor" then
        -- A second, fully independent animal. Its luck is rolled anew as well.
        local otherLuck
        second,otherLuck=Roll.draw(random,id,0,eggSize,nil,special,director.id,s.recent)
        s.recent={second[1],a[1]}
        duration=math.max(duration,(C.reveal(second,otherLuck)))
        local function half(b) return (3.4+C.petGrade(C.Animals[b[1]][4])*.34)*C.PetScale*C.scale(b[3],b[1])*.55 end
        local gap=half(a)+half(second)+1.5
        local middle=math.clamp(pos.X,gap/2-66,66-gap/2)
        spots={V(middle-gap/2,pos.Y,pos.Z),V(middle+gap/2,pos.Y,pos.Z)}
        twin={size=second[3],mutation=second[2],rarity=C.Animals[second[1]][4],offset=spots[2]-pos,first=spots[1]-pos}
        d.Feats.twins=(d.Feats.twins or 0)+1
    end
    if director.id then
        d.Feats.joined=d.Feats.joined or {}
        if not d.Feats.joined[director.id] then
            d.Feats.joined[director.id]=true
            d.Feats.events=(d.Feats.events or 0)+1
        end
    end
    d.Feats.eggs=(d.Feats.eggs or 0)+1
    if eventEgg then d.Feats.power=(d.Feats.power or 0)+1 end
    local deadlineAt=clock()+duration
    signal:FireAllClients("Hit",p,pos+V(0,2,0),id,hp,damage,crit,luck,duration,power,tint,echo,deadlineAt,a[3],a[2],C.Animals[a[1]][4],eggSize,maw,special,twin)
    if zone==1 then revealing[m]=pos end
    task.delay(duration,function()
        revealing[m]=nil
        spawnAnimal(a,spots[1],zone,nil,p,C.HatchLock)
        if second then spawnAnimal(second,spots[2],zone,nil,p,C.HatchLock) end
    end)
    if C.Rocks[id].event or eventEgg then return end
    local deadline=math.max(clock()+C.Respawn,refill[zone])
    refill[zone]=deadline+C.Refill/(C.Nodes-1)
    task.delay(deadline-clock(),restore,starter,zone,maw)
end
local secure
local function pick(p,s,root,m)
    local info=loose[m]
    if not info or s.carry or s.selected>0 or clock()>=info.untilTime then return end
    -- Horizontal distance plus size reach, so towering pets can be picked up from their edge.
    if ((root.Position-info.pos)*V(1,0,1)).Magnitude>10+C.reach(info.animal[3],info.animal[1]) then return end
    if root.Position.Z>=0 and not info.testSpawn then return end
    if info.owner and info.owner~=p and clock()<info.release then return end
    if info.private and info.private~=p then return end
    if clock()<info.lock then return end
    -- The launch after a catch lifts the speed limit. It must not carry a new pet home.
    if clock()<(s.knockUntil or 0) then
        if root.Position.Y>C.floorY(root.Position.Z)+6 then return end
        s.knockUntil=nil
        s.credit=math.min(s.credit,s.speed*.35+6)
    end
    if #s.profile.data.Bag>=C.BagLimit then notify(p,"Pack full • Place or trade in a pet","pop") return end
    loose[m]=nil
    m:Destroy()
    s.carry=info.animal
    s.carryAt=clock()
    s.carryInfo={pursuitSpeed=info.pursuitSpeed,untilTime=info.untilTime,private=info.private,zone=info.zone,testSpawn=info.testSpawn}
    if info.testSpawn and root.Position.Z>=0 then
        return secure(p,s)
    end
    s.zone=info.zone
    p:SetAttribute("CarryAt",s.carryAt)
    p:SetAttribute("CarrySize",info.animal[3])
    p:SetAttribute("Variant",info.animal[2])
    p:SetAttribute("Danger",info.zone)
    p:SetAttribute("Carry",info.animal[1])
    signal:FireAllClients("Alert",info.zone,p)
    tutorial(p,s)
end
function secure(p,s)
    local d=s.profile.data
    local a=s.carry
    if not a or not s.carryInfo then return end
    local earned=Rift.deliver(d,s.carryInfo)
    table.insert(d.Bag,a)
    local isNew=not d.Found[tostring(a[1])]
    if isNew then
        if a[1]>=104 and a[1]<=115 then
            d.EventOrigins[tostring(a[1])]=a[9] or 1
            p:SetAttribute("EventOrigins",Http:JSONEncode(d.EventOrigins))
        end
        d.DiscoveryOrder=d.DiscoveryOrder or {}
        d.DiscoveryOrder[tostring(a[1])]=d.Rescues+1
    end
    d.Found[tostring(a[1])]=true
    d.Variants["a"..a[1].."m"..a[2]]=true
    d.Rescues+=1
    s.carry=nil
    s.carryInfo=nil
    s.zone=nil
    p:SetAttribute("CarryAt",nil)
    p:SetAttribute("Danger",nil)
    local feats,tier=d.Feats,C.Animals[a[1]][4]
    local function count(key) feats[key]=(feats[key] or 0)+1 end
    if a[2]>1 then count("mutated") end
    if C.sizeRank(a[3])>=5 then count("giants") end
    if a[3]==8 then count("extra") end
    if tier==C.SecretTier then count("secrets") elseif tier==C.GuardianTier then count("guardians") end
    if Showcase.consider(s.profile.data,a) then exhibit(s) end
    selectSlot(p,s,#d.Bag)
    stats(p,s)
    signal:FireClient(p,"Secured",a[1],isNew)
    if earned then
        notify(p,"Rift capsule earned!","coin")
        checkpoint(s)
    end
end
local function deposit(p,s,root,index,spot)
    local d=s.profile.data
    if s.carry or s.selected==0 or index~=s.selected then return end
    if #d.Animals>=C.RanchSlots[d.Ranch] then notify(p,"Ranch full • Upgrade at the sign or swap","pop") return end
    local x,z,valid
    if typeof(spot)=="Vector2" then
        x,z,valid=Style.point(s.pen,root,d.Animals,d.Bag[index],spot.X,spot.Y)
    else
        x,z,valid=Style.aim(s.pen,root,d.Animals,d.Bag[index])
    end
    if not valid then notify(p,"Choose an open spot on your ranch","pop") return end
    local a=table.remove(d.Bag,index)
    a[6],a[7]=x,z
    table.insert(d.Animals,a)
    placeAnimal(s,#d.Animals)
    selectSlot(p,s,0)
    stats(p,s)
    notify(p,"New resident!  +$"..N.fmt(C.rate(a)).."/s","coin")
end
local function manage(p,s,action,index,replace)
    local d=s.profile.data
    local previous={}
    for i,a in d.Animals do previous[a]=s.models[i] end
    local message="Ranch updated"
    if action=="Equip" then
        local a=d.Bag[index]
        if not a then return end
        if #d.Animals>=C.RanchSlots[d.Ranch] then
            if type(replace)~="number" or replace%1~=0 or not d.Animals[replace] then return end
            local outgoing=d.Animals[replace]
            a[6],a[7]=outgoing[6],outgoing[7]
            d.Animals[replace],d.Bag[index]=a,outgoing
        else
            if replace~=nil then return end
            local x,z=Style.find(d.Animals,a)
            if not x then notify(p,"Choose an open spot on your ranch","pop") return end
            a[6],a[7]=x,z
            table.insert(d.Animals,table.remove(d.Bag,index))
        end
    elseif action=="Best" then
        if not p:GetAttribute("CanEquipBest") then return end
        local chosen=Rift.best(d,C.RanchSlots[d.Ranch])
        local residents,bag={},{}
        for _,list in {d.Animals,d.Bag} do
            for _,a in list do
                table.insert(chosen[a] and residents or bag,a)
            end
        end
        -- Preserve the positions of returning residents before filling vacant space.
        for _,a in residents do
            if not table.find(d.Animals,a) then a[6],a[7]=false,false end
        end
        for i,a in residents do
            if not a[6] then
                a[6],a[7]=Style.find(residents,a,i)
                if not a[6] then
                    for _,b in residents do b[6],b[7]=false,false end
                    break
                end
            end
        end
        d.Animals,d.Bag=residents,bag
        message="Best earners placed • "..#bag.." in pack"
    else
        local a=d.Animals[index]
        if not a then return end
        if action=="SellResident" then
            if a[4] then return end
            local sale=N.scale(C.rate(a),3)
            d.Cash=N.add(d.Cash,sale)
            message="Sold  +$"..N.fmt(sale)
            table.remove(d.Animals,index)
        elseif action=="Swap" and d.Bag[s.selected] then
            local incoming=d.Bag[s.selected]
            incoming[6],incoming[7]=a[6],a[7]
            d.Bag[s.selected],d.Animals[index]=a,incoming
        elseif action=="Remove" then
            if #d.Bag>=C.BagLimit then notify(p,"Pack full • Select a pet to swap","pop") return end
            table.insert(d.Bag,table.remove(d.Animals,index))
        else return end
    end
    -- Keep live paths and rigs for every resident that stayed on the lawn.
    table.clear(s.models)
    for i,a in d.Animals do
        local m=previous[a]
        if m then
            previous[a]=nil
            m.Name=s.slot.."_"..i
            s.models[i]=m
        else
            placeAnimal(s,i)
        end
    end
    for _,m in previous do m:Destroy() end
    selectSlot(p,s,0)
    stats(p,s)
    notify(p,message,"coin")
end
local function addSpeed(p,d,amount)
    local old=d.Speed
    d.Speed=N.add(old,amount)
    for _,zone in C.Zones do
        if N.less(old,zone.recommended) and not N.less(d.Speed,zone.recommended) and not d.SpeedAwards[zone.id] then
            d.SpeedAwards[zone.id]=true
            signal:FireClient(p,"Milestone",zone.id)
        end
    end
end
local function claim(p,s,id)
    local d=s.profile.data
    local reward=C.rewardFor(id,d.EventOrigins)
    if not reward or d.Claims[reward.key] then return end
    if not C.eligible(reward,d.Found) then return end
    d.Claims[reward.key]=true
    d.Cash=N.add(d.Cash,reward.cash)
    if reward.speed then
        addSpeed(p,d,reward.speed)
        signal:FireClient(p,"Gain",reward.speed,d.Mill)
    end
    signal:FireClient(p,"Upgrade",p,"Collection",s.slot)
    stats(p,s)
    if reward.zone=="rift" then checkpoint(s) end
    notify(p,"Collection  +$"..N.fmt(reward.cash)..(reward.speed and "  +"..N.fmt(reward.speed).." Speed" or ""),"upgrade")
end
local limits={Drill=#C.Drills,Trail=#C.Trails,Mill=#C.Economy,Ranch=#C.RanchSlots}
local function purchase(p,s,kind,index)
    local d=s.profile.data
    local key=kind=="Trail" and "Trails" or kind
    if index<1 or index>limits[kind] then return end
    local owned=kind=="Drill" and d.DrillSet or kind=="Trail" and d.TrailSet
    local id=kind=="Trail" and C.Trails[index][2] or index
    local upgrade=index==d[key]+1
    if owned then upgrade=not owned[tostring(id)] end
    if upgrade then
        local price=C.cost(kind,index)
        if N.less(d.Cash,price) then notify(p,"Need $"..N.fmt(N.sub(price,d.Cash)).." more","pop") return end
        d.Cash=N.sub(d.Cash,price)
        if owned then owned[tostring(id)]=true end
        d[key]=math.max(d[key],index)
    elseif not owned then return end
    if kind=="Drill" then d.Tier=index end
    if kind=="Trail" then d.Trail=id end
    stats(p,s)
    if kind~="Drill" then appearance(s) end
    if upgrade then signal:FireAllClients("Upgrade",p,kind,s.slot) end
    notify(p,(kind=="Mill" and "Treadmill" or kind)..(upgrade and " upgraded!" or " equipped!"),upgrade and "upgrade" or "coin")
end

local function studioAction(p,s,command,value,mutation)
    if clock()<(s.nextTest or 0) then return end
    s.nextTest=clock()+.1
    local function reply(text)
        signal:FireClient(p,"Studio",text)
    end
    if command=="Speed" then
        if value~=false and (type(value)~="number" or not (value>0 and value<=1000)) then
            return reply("Enter a speed above 0 and up to 1000.")
        end
        s.testSpeed=value or nil
        stats(p,s)
        return reply(value and "Speed set to "..value or "Normal speed restored.")
    elseif command=="OneHit" then
        s.oneHit=not s.oneHit
        p:SetAttribute("StudioOneHit",s.oneHit)
        return reply(s.oneHit and "One hit breaks any rock." or "Normal mining restored.")
    elseif command=="Spawn" and type(value)=="string" and #value<=80 then
        local root=character(p)
        if not root then return reply("Wait for your character.") end
        -- Optional "@<size id>" suffix spawns a specific size (Studio test only).
        local named,sizeText=value:match("^(.-)@(%d+)$")
        local sizeId=tonumber(sizeText)
        if not (sizeId and C.Sizes[sizeId]) then sizeId=2 named=value end
        local query=named:lower():gsub("%s+","")
        for id,pet in C.Animals do
            if not C.Rift.pets[id] and (pet[2]:lower():gsub("%s+","")==query or pet[1]:lower()==query) then
                -- Mutation 0 lays out every mutation in two rows of four.
                local all=mutation==0
                local variant=type(mutation)=="number" and mutation~=C.Rift.mutation and C.Mutations[mutation] and mutation or 1
                for v=all and 2 or variant,all and C.Rift.mutation-1 or variant do
                    local i=v-2
                    local spot=all and V((i%4-1.5)*12,0,-10-i//4*13) or V(0,0,-6)
                    local pos=root.CFrame:PointToWorldSpace(spot)
                    local m=spawnAnimal({id,v,sizeId,false,""},V(pos.X,C.floorY(pos.Z),pos.Z),C.zoneAt(pos.Z),p)
                    loose[m].testSpawn=true
                    m:SetAttribute("StudioSpawn",true)
                end
                return reply("Spawned "..(all and "all mutations of " or variant>1 and C.Mutations[variant][1].." " or "")..pet[2]..".")
            end
        end
        return reply("Unknown species. Check the name.")
    end
end
signal.OnServerEvent:Connect(function(p,action,arg,revision,option)
    local s=states[p]
    if action=="Studio" then
        if Run:IsStudio() and s and not s.profile.closing then studioAction(p,s,arg,revision,option) end
        return
    end
    if not s or s.profile.closing or not allow(s) then return end
    local root=character(p)
    -- Late biomes cover more than 8 studs between two server samples.
    if not root or not s.last or (root.Position-s.last).Magnitude>math.min(math.max(8,s.speed*.12),s.credit+2) then return end
    local d=s.profile.data
    if type(action)~="string" then return end

    if action=="RiftOpen" or action=="RiftConfirm" or action=="RiftApply" then
        if s.carry or root.Position.Z<0 or not Profiles.safe(s.profile) then return end
        local function reject(reason)
            signal:FireClient(p,"RiftError",reason or "Selection changed. Choose the animal again.")
        end
        if revision~=s.revision or arg~=d.Rift.serial then return reject() end
        if action=="RiftOpen" then
            local stand=W.Hub.Permanent.RiftIncubator.OpenEgg
            if not ((root.Position-stand.Position).Magnitude<=C.Rift.range) then return reject("Move closer to the incubator.") end
            if clock()<(s.nextRift or 0) then return reject("Wait a moment.") end
            local result,reason=Rift.open(d,arg,option,os.time())
            if not result then return reject(reason) end
            s.nextRift=clock()+.65
            checkpoint(s)
            if result.kind=="pet" then
                p:SetAttribute("EventOrigins",Http:JSONEncode(d.EventOrigins))
                if Showcase.consider(s.profile.data,d.Bag[#d.Bag]) then exhibit(s) end
            end
            stats(p,s)
            signal:FireClient(p,"RiftResult",result)
            local timing=C.Rift.timing(result)
            signal:FireAllClients("RiftPulse",p,timing.impact)
            if result.kind=="pet" and result.id>=151 then
                local name,id=p.DisplayName,result.id
                task.delay(timing.reveal,function() signal:FireAllClients("RiftDiscovery",name,id) end)
            end
        elseif action=="RiftConfirm" then
            local a=Rift.target(d,arg,option)
            if not a then return reject() end
            local token=Http:GenerateGUID(false)
            s.confirm={animal=a,request=option,token=token,expires=clock()+60,revision=revision,serial=arg}
            local after=table.clone(a)
            after[2]=option.mutation
            signal:FireClient(p,"RiftQuote",token,{old=C.rate(a),new=C.rate(after),revision=revision,serial=arg,
                mutation=option.mutation,index=option.index,owned=option.owned})
        else
            local q=s.confirm
            if not q or q.token~=option or q.revision~=revision or q.serial~=arg or clock()>q.expires
                or Rift.target(d,arg,q.request)~=q.animal then return reject() end
            s.confirm=nil
            local a=Rift.apply(d,arg,q.request)
            if not a then return reject() end
            checkpoint(s)
            if q.request.owned then
                local index=q.request.index
                placeAnimal(s,index,s.models[index])
            elseif s.selected==q.request.index then selectSlot(p,s,s.selected) end
            stats(p,s)
            signal:FireClient(p,"RiftApplied",C.Mutations[a[2]][1])
        end
        return
    end
    if action=="Mine" then mine(p,s,root,arg) return end
    if action=="Pick" and typeof(arg)=="Instance" then pick(p,s,root,arg) return end
    if action=="Drop" then
        local info=s.carryInfo
        if not s.carry or not info or info.struck or not s.zone or root.Position.Z>=-3 or clock()-s.carryAt<C.DropDelay then return end
        if clock()<(s.knockUntil or 0) or root.Position.Y>C.floorY(root.Position.Z)+9 then return end
        local spot=footing(root.Position)
        spawnAnimal(s.carry,spot,s.zone,p,nil,nil,{pursuitSpeed=info.pursuitSpeed or 0,private=info.private,testSpawn=info.testSpawn,
            life=math.clamp(info.untilTime-clock(),12,C.Lifetime)})
        clearCarry(p,s)
        -- Keep the rescue step. The client can guide recovery without rewinding progress.
        stats(p,s)
        return
    end
    if action=="Title" then
        if type(arg)~="number" or arg%1~=0 or arg<0 or arg>#Achievements.list then return end
        if arg==0 or Achievements.check(arg,d.Feats,d) then
            d.Title=arg
            p:SetAttribute("Title",arg)
        end
        return
    end
    if action=="Slow" then
        if clock()<(s.slowAt or 0) then return end
        s.slowAt=clock()+.15
        s.slow=not s.slow
        stats(p,s)
        return
    end
    if s.carry or type(arg)~="number" or arg%1~=0 or arg<0 or arg>math.max(#C.Rewards,C.BagLimit,#C.Drills) then return end
    if action=="Select" and arg<=#d.Bag then selectSlot(p,s,arg) return end
    if root.Position.Z<0 and (action=="Drill" or action=="Trail" or action=="Place" or action=="Pet") then return end
    if action=="Pet" then
        local m=s.models[arg]
        if m and (root.Position-Style.sample(m,clock())).Magnitude<10 and clock()>(s.nextPet or 0) then
            s.nextPet=clock()+2
            roaming.pause(m,root.Position,clock())
            signal:FireAllClients("Pet",p,m)
        end
        return
    end
    if action=="Lock" or action=="LockResident" or action=="Sell" or action=="Bulk" then
        if revision~=s.revision then return end
        if action=="Lock" or action=="LockResident" then
            local a=(action=="Lock" and d.Bag or d.Animals)[arg]
            if not a then return end
            a[4]=not a[4]
        else
            local total="0"
            local selected=s.selected
            for i=#d.Bag,1,-1 do
                local a=d.Bag[i]
                local eligible=action=="Sell" and arg==i or action=="Bulk" and C.bulkSafe(a)
                if eligible and selected~=i and not a[4] then
                    total=N.add(total,N.scale(C.rate(a),3))
                    table.remove(d.Bag,i)
                    if i<selected then selected-=1 end
                end
            end
            selectSlot(p,s,selected)
            d.Cash=N.add(d.Cash,total)
            if total~="0" then notify(p,"Sold  +$"..N.fmt(total),"coin") end
        end
        stats(p,s)
        return
    end
    if action=="Place" then deposit(p,s,root,arg,revision)
    elseif action=="Remove" or action=="SellResident" or action=="Best" or action=="Swap" or action=="Equip" then
        if revision==s.revision and clock()>=(s.manageAt or 0) then
            s.manageAt=clock()+.35
            manage(p,s,action,arg,option)
        end
    elseif action=="Claim" then claim(p,s,arg)
    elseif action=="Trade" and revision==s.revision and d.Bag[arg] and s.selected==arg and not d.Bag[arg][4] then
        local a=table.remove(d.Bag,arg)
        local payout=N.scale(C.rate(a),3)
        d.Cash=N.add(d.Cash,payout)
        selectSlot(p,s,0)
        stats(p,s)
        notify(p,"Released  +$"..N.fmt(payout),"coin")
    elseif limits[action] then
        if action=="Mill" or action=="Ranch" then
            local board=s.pen:FindFirstChild(action.."Board")
            if not board or (root.Position-board.Position).Magnitude>C.SignRange then
                notify(p,"Move closer to your upgrade sign","pop")
                return
            end
        end
        purchase(p,s,action,arg)
    end
end)
local function capture(p,s,i,z,now,from)
    local root=character(p)
    local spot=footing(root.Position)
    spawnAnimal(s.carry,spot,s.carryInfo.zone,p,nil,C.Chase.catchLock,
        {private=s.carryInfo.private,testSpawn=s.carryInfo.testSpawn})
    clearCarry(p,s)

    s.knockUntil=now+C.Fling.flight
    root:SetAttribute("KnockUntil",s.knockUntil)
    -- The owning client applies the impulse when the strike lands.
    local away=from and (root.Position-from)*V(1,0,1) or V()
    away=away.Magnitude>.1 and away.Unit or V()
    local dir=(V(0,0,1)+V(away.X,0,0)*.35).Unit
    local launch=dir*z.kick*C.Fling.horizontal+V(0,C.Fling.lift+z.kick*C.Fling.liftPerKick,0)
    signal:FireAllClients("Caught",i,p,launch)
    notify(p,"Caught!  Your animal is where you dropped it")
end
local guardians
guardians=require(script.Parent.Guardians)(W,states,character,capture)
director=require(script.Parent.EventDirector)(W,signal,function()
    -- Golden Rush changes the income shown on the HUD.
    for p,s in states do stats(p,s) end
end)
local function train(p,s,dt,h)
    local d=s.profile.data
    s.training+=dt
    if s.training<C.TrainSeconds then return end
    s.training-=C.TrainSeconds
    local amount=C.training(d.Mill,C.TrailRank[d.Trail])
    local before=C.highest(d.Speed)
    addSpeed(p,d,amount)
    if C.highest(d.Speed)~=before then stats(p,s) end
    s.speed=movementSpeed(s,d)
    h.WalkSpeed=s.speed
    p:SetAttribute("Speed",d.Speed)
    p:SetAttribute("Effective",s.speed)
    signal:FireClient(p,"Gain",amount,d.Mill)
    if d.Tutorial<=steps then tutorial(p,s) end
end
local walls=RaycastParams.new()
walls.RespectCanCollide=true
-- A chord between replicated samples can cut through a ramp seam even
-- when the runner followed the surface. The volcanic walls live in Scenery.
walls.IncludeInstances={W}
walls.ExcludeInstances={W.Biomes.volcano.Terrain,residents}
local function update(p,s,dt)
    local root,h=character(p)
    if not root then
        if s.carry then clearCarry(p,s) end
        return
    end
    local pos=root.Position
    if s.homeCharacter~=p.Character or not s.last then home(p,s) return end
    local floor=C.floorY(pos.Z)
    -- A last sample over the void is not a safe respawn point. Clear the
    -- unbanked rescue before evaluating a crossing of the finish line.
    if pos.Y<floor-6 or pos.Z>C.Plaza.depth or pos.Z< -C.RouteLength
        or math.abs(pos.X)>(pos.Z<0 and 110 or C.Plaza.width/2) then
        -- A single extrapolated sample can overshoot a wall at speed. Never
        -- bank it or use it for recovery. A fall below the world is definitive.
        local now=clock()
        s.outside=s.outside or now
        if pos.Y< -6 or now-s.outside>=.4 then
            -- A bad physics sample on the lawn must not trigger the spawn routine.
            if s.lawnSafe and not s.zone and not s.carry then
                root.CFrame=root.CFrame.Rotation+s.lawnSafe
                root.AssemblyLinearVelocity=V()
                root.AssemblyAngularVelocity=V()
                s.last=s.lawnSafe
                s.outside=nil
                s.credit=4
            else
                home(p,s)
            end
        end
        return
    end
    s.outside=nil
    local delta=pos-s.last
    local distance=(delta*V(1,0,1)).Magnitude
    local knocked=clock()<(s.knockUntil or 0)
    local limit=knocked and math.max(s.speed,C.Fling.maxSpeed) or s.speed
    -- Keep credit for batched replication. Charge the elapsed interval before
    -- capping the remainder so a long frame cannot reject normal movement.
    local remaining=s.credit+limit*dt*1.14-distance
    local hit=distance>1 and workspace:Raycast(s.last,delta,walls)
    if remaining<0 or pos.Y>floor+(knocked and C.Fling.maxHeight or 23) or (hit and math.abs(hit.Normal.Y)<.5) then
        local safeY=math.max(s.last.Y,C.floorY(s.last.Z)+3)
        root.CFrame=root.CFrame.Rotation+V(s.last.X,safeY,s.last.Z)
        root.AssemblyLinearVelocity=V()
        root.AssemblyAngularVelocity=V()
        s.credit=4
        return
    end
    s.credit=math.min(limit*.35+6,remaining)
    s.last=pos
    local offset=pos-s.pen.Lawn.Position
    if math.abs(offset.X)>32 or math.abs(offset.Z)>26 then
        s.lawnSafe=nil
    elseif offset.Y>=2 and offset.Y<=6 and h.FloorMaterial~=Enum.Material.Air then
        s.lawnSafe=pos
    end
    setRoute(p,s,h,pos.Z<0)
    if s.zone and pos.Z>=0 and not s.carryInfo.struck then secure(p,s) end
    local zone=pos.Z<0 and C.zoneAt(pos.Z) or 0
    local d=s.profile.data
    if zone>(d.Feats.deepest or 0) then
        d.Feats.deepest=zone
        stats(p,s)
    end
    -- Visiting the stall is enough. Purchasing a trail is optional.
    if d.Tutorial==steps and not d.VisitedTrailShop and d.Trails==0
        and not s.carry and pos.Z>2 and not N.less(d.Cash,C.cost("Trail",1))
        and W:FindFirstChild("TrailPad") and ((pos-W.TrailPad.Position)*V(1,0,1)).Magnitude<6.7 then
        d.VisitedTrailShop=true
        tutorial(p,s)
    end
    local on=d.Mill>=1 and not s.carry and Style.beltContact(s.pen.Mill.Belt,root,h)
    if on then train(p,s,dt,h) end
    if on~=s.onBelt then s.onBelt=on s.pen:SetAttribute("Running",on or nil) p:SetAttribute("Training",on or nil) end
end
local tickTime,bank=0,0
Run.Heartbeat:Connect(function(dt)
    tickTime+=dt
    bank+=dt
    -- Sample only pending blows between the 20 Hz simulation ticks.
    if tickTime<.05 then guardians(dt,clock(),true) return end
    local step=tickTime
    tickTime=0
    local now=clock()
    local seconds=math.floor(bank)
    bank-=seconds
    for p,s in states do
        -- One broken character must not freeze income, saves and guardians for the whole server.
        local ok,err=pcall(update,p,s,step)
        if not ok and now>=(s.faultAt or 0) then
            s.faultAt=now+10
            warn("Player update failed for "..p.Name,err)
        end
        -- A resident that is still loading must never stall movement validation.
        if now>=(s.think or 0) then
            local walked,why=pcall(roaming.step,s,now)
            if not walked then
                s.think=now+2
                warn("Ranch walk failed",why)
            end
        end
        s.profile.data.Playtime+=seconds
        local data=s.profile.data
        if seconds>0 and data.Rift.boostEnd>0 and data.Rift.boostEnd<=os.time() then
            data.Rift.boostEnd=0
            stats(p,s)
        end
        if seconds>0 and s.income~="0" then
            s.profile.data.Cash=N.add(s.profile.data.Cash,N.scale(s.income,seconds))
            p:SetAttribute("Cash",s.profile.data.Cash)
            if s.profile.data.Tutorial==5 then tutorial(p,s) end
        end
    end
    guardians(step,now)
    if seconds>0 then director.step(now) end
end)
signal.Parent=R
task.spawn(require(script.Parent.Rankings),states)
require(script.Parent.Events)(W,signal,valid)
