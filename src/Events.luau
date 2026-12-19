local C=require(game.ReplicatedStorage.Balance)
local S=require(game.ReplicatedStorage.Specimens)
-- Overhead sign across the biome entrance for luck events (developer screenshot): rainbow title and a
-- live countdown, built at runtime so the world builder stays unchanged.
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
        p.Size=size
        p.CFrame=cf
        p.Color=Color3.fromHex(color)
        p.Material=Enum.Material.Wood
        p.TopSurface=Enum.SurfaceType.Smooth
        p.Parent=sign
        return p
    end
    local base=CFrame.new(0,19,-2)*CFrame.Angles(0,math.pi,0)
    local board=block("Board",Vector3.new(30,8,.9),base,"a5602f")
    block("Frame",Vector3.new(31.4,9.4,.6),base*CFrame.new(0,0,.3),"6b3a1c")
    for side=-1,1,2 do
        block("Chain",Vector3.new(.35,8,.35),base*CFrame.new(side*12,8,0),"3b2a22").Material=Enum.Material.Metal
    end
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
    local title=text("Title","??? "..event.name,.04,.5,"ffffff")
    local g=Instance.new("UIGradient")
    g.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,Color3.fromHex("ff4d6d")),ColorSequenceKeypoint.new(.25,Color3.fromHex("ffd23f")),
        ColorSequenceKeypoint.new(.5,Color3.fromHex("5cf27a")),ColorSequenceKeypoint.new(.75,Color3.fromHex("45b8ff")),ColorSequenceKeypoint.new(1,Color3.fromHex("c46bff"))})
    g.Parent=title
    text("Timer","",.58,.36,"ffffff")
    sign.Parent=world
    return gui
end
return function(world,signal,valid)
    local function run(event,display)
        local clock=function() return workspace:GetServerTimeNow() end
        local active
        local sign=event.luck and luckSign(world,event)
        while event.ends==0 or clock()<event.ends do
            local deadline=math.max(event.starts,clock()+event.interval)
            repeat
                local left=math.max(0,math.ceil(deadline-clock()))
                if display then world.Board.SurfaceGui.Timer.Text=string.format("%s  •  %02d:%02d",string.upper(event.name),math.floor(left/60),left%60) end
                if sign then
                    local live=active and active.Parent
                    sign.Timer.Text=live and "Find it in "..C.Zones[active:GetAttribute("Zone")].name.."!"
                        or string.format("Spawns in %d:%02d",math.floor(left/60),left%60)
                end
                task.wait(1)
            until clock()>=deadline
            if event.ends>0 and clock()>=event.ends then break end
            local possible={}
            for i,z in C.Zones do
                if z.events and (#event.eligible==0 or table.find(event.eligible,z.id)) then table.insert(possible,i) end
            end
            if #possible==0 then continue end
            local index=possible[math.random(#possible)]
            for _=1,28 do
                local point=Vector3.new(math.random(-37,37),0,-(index-1)*C.Depth-math.random(18,C.Depth-18))
                if not valid(point,index) then continue end
                if active and active.Parent then active:Destroy() end
                local kind=event.fossil
                if event.luck then
                    -- Reuse the biome's top regular egg; Ranch rolls it at the fixed event luck.
                    local nodes=C.Zones[index].nodes
                    kind=nodes[#nodes]
                end
                local fossil=S.fossil(kind,point,index)
                if event.luck then
                    fossil:SetAttribute("LuckBoost",event.luck)
                    fossil:SetAttribute("EventEgg",true)
                    local info=fossil:FindFirstChild("Marker") and fossil.Marker:FindFirstChild("Info")
                    if info and info:FindFirstChild("Title") then
                        info.Title.Text="??? x"..event.luck.." Egg"
                        info.Title.TextColor3=Color3.fromHex("ffd23f")
                        info.MaxDistance=160
                    end
                end
                fossil:SetAttribute("Born",clock())
                fossil.Parent=world.Fossils
                active=fossil
                local duration=event.ends==0 and event.duration or math.min(event.duration,event.ends-clock())
                task.delay(duration,function() if fossil.Parent then fossil:Destroy() end end)
                signal:FireAllClients("Message",string.format(event.announcement,C.Zones[index].name),"upgrade")
                break
            end
        end
    end
    for i,event in C.Events do if event.enabled then task.spawn(run,event,i==1) end end
end