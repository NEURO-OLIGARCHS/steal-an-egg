local C=require(game.ReplicatedStorage.Balance)
local S=require(game.ReplicatedStorage.Specimens)
-- Keep the event countdown on the plaza wall, clear of the playable entrance.
local function luckSign(world,event)
    local old=world:FindFirstChild("LuckSign")
    if old then old:Destroy() end
    local sign=Instance.new("Model")
    sign.Name="LuckSign"
    local function block(name,size,cf,color)
        local p=Instance.new("Part")
        p.Name=name
        p.Anchored=true
        p.CanCollide=false
        p.CanQuery=false
        p.CanTouch=false
        p.CastShadow=false
        p.Size=size
        p.CFrame=cf
        p.Color=Color3.fromHex(color)
        p.Material=Enum.Material.Wood
        p.TopSurface=Enum.SurfaceType.Smooth
        p.Parent=sign
        return p
    end
    local base=CFrame.new(130,26,1)*CFrame.Angles(0,math.pi,0)
    local board=block("Board",Vector3.new(30,8,.9),base,"a5602f")
    block("Frame",Vector3.new(31.4,9.4,.6),base*CFrame.new(0,0,.3),"6b3a1c")
    local gui=Instance.new("SurfaceGui")
    gui.Name="SurfaceGui"
    gui.Face=Enum.NormalId.Front
    gui.CanvasSize=Vector2.new(900,240)
    gui.LightInfluence=0
    gui.Parent=board
    local function text(name,content,y,h,color)
        local t=Instance.new("TextLabel")
        t.Name=name
        t.BackgroundTransparency=1
        t.Position=UDim2.fromScale(.03,y)
        t.Size=UDim2.fromScale(.94,h)
        t.Font=Enum.Font.FredokaOne
        t.TextScaled=true
        t.Text=content
        t.TextColor3=Color3.fromHex(color)
        local s=Instance.new("UIStroke",t)
        s.Thickness=6
        s.Color=Color3.fromHex("2a1610")
        t.Parent=gui
        return t
    end
    local title=text("Title",event.name,.04,.5,"ffffff")
    local g=Instance.new("UIGradient")
    g.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,Color3.fromHex("ff4d6d")),ColorSequenceKeypoint.new(.25,Color3.fromHex("ffd23f")),
        ColorSequenceKeypoint.new(.5,Color3.fromHex("5cf27a")),ColorSequenceKeypoint.new(.75,Color3.fromHex("45b8ff")),ColorSequenceKeypoint.new(1,Color3.fromHex("c46bff"))})
    g.Parent=title
    text("Timer","",.58,.36,"ffffff")
    sign.Parent=world
    return gui
end
local function clock() return workspace:GetServerTimeNow() end
return function(world,signal,valid)
    local random=Random.new()
    local function freeSite(eligible)
        local choices=table.clone(eligible)
        while #choices>0 do
            local index=table.remove(choices,random:NextInteger(1,#choices))
            local occupied={}
            for _,egg in world.Fossils:GetChildren() do
                if egg:GetAttribute("Zone")==index then table.insert(occupied,egg:GetPivot().Position) end
            end
            local point=S.scatter(random,index,occupied)
            if point and valid(point,index) then return index,point end
        end
    end
    local function run(event)
        local eligible={}
        for i,z in C.Zones do
            if z.events and (#event.eligible==0 or table.find(event.eligible,z.id)) then table.insert(eligible,i) end
        end
        if #eligible==0 then return end
        local offset=event.offset or 0
        local deadline=math.max(event.starts,(math.floor((clock()-offset)/event.interval)+1)*event.interval+offset)
        local sign=event.luck and luckSign(world,event)
        local active,location
        while world.Parent and (event.ends==0 or clock()<event.ends) do
            local remaining=deadline-clock()
            if remaining>0 then
                if sign then
                    local left=math.ceil(remaining)
                    sign.Title.Text=active and active.Parent and location or event.name
                    sign.Timer.Text=string.format("Next egg in %02d:%02d",math.floor(left/60),left%60)
                end
                task.wait(math.min(1,remaining))
                continue
            end
            local index,point=freeSite(eligible)
            if not index then
                if sign then sign.Timer.Text="Spawning…" end
                task.wait(1)
                continue
            end
            local zone=C.Zones[index]
            local luck=event.luck
            if type(luck)=="table" then luck=luck[random:NextInteger(1,#luck)] end
            local kind=luck and zone.nodes[#zone.nodes] or event.fossil
            local fossil=S.fossil(kind,point,index)
            if luck then
                fossil:SetAttribute("LuckBoost",luck)
                fossil:SetAttribute("EventEgg",true)
                location=string.format("×%d Egg  •  %s",luck,zone.name)
            end
            fossil:SetAttribute("Born",clock())
            if active and active.Parent then active:Destroy() end
            fossil.Parent=world.Fossils
            active=fossil
            if event.duration<event.interval then
                task.delay(event.duration,function() if fossil.Parent then fossil:Destroy() end end)
            end
            signal:FireAllClients("Message",string.format(event.announcement,zone.name,luck),"upgrade")
            -- Keep the schedule anchored even when multiple sites were occupied.
            repeat deadline+=event.interval until deadline>clock()
        end
        if active and active.Parent then active:Destroy() end
        if sign and sign.Parent then sign.Parent.Parent:Destroy() end
    end
    for _,event in C.Events do if event.enabled then task.spawn(run,event) end end
end
