local C=require(game.ReplicatedStorage.Balance)
local S=require(game.ReplicatedStorage.Specimens)
-- One shared countdown above the biome entrance.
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
    local base=CFrame.new(0,30,-8)*CFrame.Angles(0,math.pi,0)
    local board=block("Board",Vector3.new(15,4.6,.6),base,"aa6536")
    block("Frame",Vector3.new(15.4,5,.45),base*CFrame.new(0,0,.2),"6b3a1c")
    local gui=Instance.new("SurfaceGui")
    gui.Name="SurfaceGui"
    gui.Face=Enum.NormalId.Front
    gui.CanvasSize=Vector2.new(900,240)
    gui.LightInfluence=0
    local translations=Instance.new("LocalizationTable")
    translations.SourceLocaleId="en-us"
    translations:SetEntryValue("","??? ×50 / ×100 Eggs","","ru","??? ×50 / ×100 Яйца")
    translations:SetEntryValue("","Spawns in {time}","","ru","Появятся через {time}")
    translations.Parent=gui
    gui.RootLocalizationTable=translations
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
    local title=text("Title","??? ×50 / ×100 Eggs",.1,.43,"ffffff")
    local g=Instance.new("UIGradient")
    g.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,Color3.fromHex("ffe047")),
        ColorSequenceKeypoint.new(.32,Color3.fromHex("48ff8b")),ColorSequenceKeypoint.new(.58,Color3.fromHex("32ddff")),
        ColorSequenceKeypoint.new(.78,Color3.fromHex("df88ff")),ColorSequenceKeypoint.new(1,Color3.fromHex("ff5252"))})
    g.Parent=title
    text("Timer","",.55,.36,"ffffff")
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
        local active={}
        while world.Parent and (event.ends==0 or clock()<event.ends) do
            local remaining=deadline-clock()
            if remaining>0 then
                if sign then
                    local left=math.ceil(remaining)
                    sign.Timer.Text=string.format("Spawns in %02d:%02d",math.floor(left/60),left%60)
                end
                task.wait(math.min(1,remaining))
                continue
            end
            local pool=table.clone(eligible)
            local sites={}
            for _,luck in event.luck do
                local index,point=freeSite(pool)
                if not index then break end
                table.remove(pool,table.find(pool,index))
                table.insert(sites,{zone=index,point=point,luck=luck})
            end
            if #sites<#event.luck then
                task.wait(1)
                continue
            end
            for _,egg in active do egg:Destroy() end
            table.clear(active)
            local names={}
            for _,site in sites do
                local zone=C.Zones[site.zone]
                local egg=S.fossil(zone.nodes[#zone.nodes],site.point,site.zone)
                egg:SetAttribute("LuckBoost",site.luck)
                egg:SetAttribute("EventEgg",true)
                egg:SetAttribute("Born",clock())
                egg.Parent=world.Fossils
                table.insert(active,egg)
                table.insert(names,"×"..site.luck.." "..zone.name)
            end
            signal:FireAllClients("Message",table.concat(names,"  •  "),"upgrade")
            -- Keep the schedule anchored even when multiple sites were occupied.
            repeat deadline+=event.interval until deadline>clock()
        end
        for _,egg in active do egg:Destroy() end
        if sign and sign.Parent then sign.Parent.Parent:Destroy() end
    end
    for _,event in C.Events do if event.enabled then task.spawn(run,event) end end
end
