local R=game.ReplicatedStorage
local C=require(R.Balance)
local lib=R.Library
local V,CF,rot,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local S={}
local N=require(R.Amount)
function S.label(model,offset,title,tint,range,width)
    local p=Instance.new("Part")
    p.Name="Marker"
    p.Anchored=true
    p.CanCollide=false
    p.CanQuery=false
    p.CanTouch=false
    p.Transparency=1
    p.Size=V(.1,.1,.1)
    p.CFrame=CF(offset)
    p.Parent=model
    local gui=Instance.new("BillboardGui",p)
    gui.Name="Info"
    gui.Size=UDim2.fromOffset(width or 184,80)
    gui.MaxDistance=range or 42
    gui.LightInfluence=0
    local function line(name,content,color,y,h)
        local text=Instance.new("TextLabel",gui)
        text.Name=name
        text.Position=UDim2.fromScale(0,y)
        text.Size=UDim2.fromScale(1,h)
        text.BackgroundTransparency=1
        text.TextScaled=true
        text.Font=Enum.Font.FredokaOne
        text.TextColor3=hex(color)
        text.Text=content
        local stroke=Instance.new("UIStroke",text)
        stroke.Thickness=2.7
        stroke.Color=hex("251732")
        return text
    end
    line("Title",title,tint,0,.34)
    line("Detail","","ffffff",.35,.27)
    return gui
end
function S.petLabel(gui,rarity,rate,loose)
    gui.Size=UDim2.fromOffset(168,loose and 72 or 48)
    local title=gui.Title
    title.Position=UDim2.fromScale(0,loose and 1/3 or 0)
    title.Size=UDim2.fromScale(1,loose and 1/3 or .5)
    title.Text=C.Tiers[rarity]
    title.TextColor3=hex(C.Colors[rarity])
    local income=gui.Detail
    income.Name="Yield"
    income.Position=UDim2.fromScale(0,loose and 2/3 or .5)
    income.Size=title.Size
    income.Text="$"..rate.."/s"
    income.TextColor3=hex("82ff39")
    for _,line in {title,income} do
        line.UIStroke.Thickness=2.35
        line.UIStroke.Color=hex("1d1229")
    end
    if loose then
        local time=title:Clone()
        time.Name="Time"
        time.Position=UDim2.fromScale(0,0)
        time.TextColor3=hex("37ceff")
        time.Text="⏳ "..C.Lifetime.."s"
        time.Parent=gui
    end
end
function S.particles(part,tint,rate)
    local e=Instance.new("ParticleEmitter")
    e.Texture="rbxasset://textures/particles/sparkles_main.dds"
    e.Color=ColorSequence.new(hex(tint))
    e.Lifetime=NumberRange.new(.45,1.1)
    e.Speed=NumberRange.new(1.2,3)
    e.SpreadAngle=Vector2.new(45,45)
    e.LightEmission=.75
    e.Rate=rate
    e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.4,.8),NumberSequenceKeypoint.new(1,0)})
    e.Parent=part
    return e
end
local eggRandom=Random.new()
function S.prepareEgg(m)
    local id=m:GetAttribute("Kind")
    local rock=C.Rocks[id]
    local eggSize=C.eggSize(eggRandom:NextInteger(1,100),id)
    local egg=C.sizesFor(id)[eggSize]
    m:SetAttribute("EggSize",eggSize)
    m:SetAttribute("HP",C.eggHP(m:GetAttribute("Kind"),eggSize))
    m:ScaleTo(egg[3])
    -- Keep the exact Edit preview in the place. Only replicate its transform
    -- and scale in Play, alongside the authoritative deposit, foot and HP.
    local preview=m:FindFirstChild("Egg")
    if preview and game:GetService("RunService"):IsRunning() and game:GetService("RunService"):IsServer() then
        m:SetAttribute("ShellPose",m:GetPivot():ToObjectSpace(preview:GetPivot()))
        m:SetAttribute("ShellScale",preview:GetScale())
        preview:Destroy()
    end
    local ui=m.Marker.Info
    local tier=C.eggTier(id,eggSize)
    ui.Detail.Text=C.Tiers[tier]
    ui.Detail.TextColor3=hex(C.Colors[tier])
    ui.Title.Text=(eggSize==2 and "" or egg[1].." ")..rock[1].." Egg"
end
function S.fossil(id,pos,zone)
    local spec=C.Rocks[id]
    local tier=spec[2]
    local m=Instance.new("Model")
    m.Name=spec[1]
    m.WorldPivot=CF(pos)
    m.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    m:SetAttribute("Kind",id)
    m:SetAttribute("Zone",zone)
    m:SetAttribute("HP",spec[3])
    local markerHeight,core=require(R.EggArt).deposit(m,pos,id)
    local sparkle=S.particles(core,spec[6],spec.event and 18 or 2+tier*1.4)
    sparkle.Speed=NumberRange.new(1.5,4)
    sparkle.SpreadAngle=Vector2.new(180,180)
    local ui=S.label(m,pos+V(0,markerHeight,0),spec[1].." Egg","ffffff",spec.event~=nil and 140 or 78,168)
    local bar=Instance.new("Frame",ui)
    bar.Name="Bar"
    bar.BackgroundColor3=hex("321b3b")
    bar.Size=UDim2.fromScale(.89,.2)
    bar.Position=UDim2.fromScale(.055,.74)
    bar.BorderSizePixel=0
    Instance.new("UICorner",bar)
    local fill=bar:Clone()
    fill.Name="Fill"
    fill.Size=UDim2.fromScale(1,1)
    fill.Position=UDim2.new()
    fill.BackgroundColor3=hex("19aaff")
    fill.Parent=bar
    local hp=ui.Title:Clone()
    hp.Name="Value"
    hp.Text=N.fmt(spec[3]).."/"..N.fmt(spec[3])
    hp.Size=UDim2.fromScale(1,1.34)
    hp.Position=UDim2.fromScale(0,-.17)
    hp.ZIndex=3
    hp.Parent=bar
    bar.Visible=false
    Instance.new("UIStroke",bar).Thickness=2.6
    S.prepareEgg(m)
    return m
end
function S.creature(key,pos,height)
    local m=require(R.Content.Models).clone(key)
    m:ScaleTo(height/m:GetExtentsSize().Y)
    m:PivotTo(CF(pos+V(0,height/2,0)))
    m.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    return m
end
-- Use the same clearance tests on first build, seasonal arrivals and replacements.
function S.guardPost(zone,depth)
    -- Preserve the fractional position of each guard and seeded egg site.
    depth=depth or C.zoneDepth(zone)
    local z=-C.entry(zone)-depth/2+(zone==1 and 39 or 32)*C.RouteScale
    return V(zone%2==1 and 14 or -14,C.floorY(z),z)
end
local function routeDistance(delta)
    return V(delta.X,0,delta.Z/C.RouteScale).Magnitude
end
function S.clear(pos,zone,points)
    local depth=-pos.Z-C.entry(zone)
    if math.abs(pos.X)>43 or depth<(zone==1 and C.FirstDepth or 17*C.RouteScale) or depth>C.zoneDepth(zone)-15*C.RouteScale then return false end
    if routeDistance(pos-S.guardPost(zone))<16 then return false end
    for _,other in points do
        -- Reserve both maximum footprints even before rolling sizes (includes moving ivy).
        if zone==1 and ((pos-other)*V(1,0,1)).Magnitude<2*6.6*C.Biomes.jungle.eggSizes[3][3]+1 then return false end
        if routeDistance(pos-other)<C.FossilSpacing then return false end
    end
    return true
end
function S.scatter(rng,zone,points,starter)
    local entry=-C.entry(zone)
    if zone==12 then
        -- Fill each landing evenly. A fourth column leaves room for event spawns.
        local first=rng:NextInteger(0,15)
        local best,least=nil,5
        for i=0,15 do
            local slot=(i+first)%16
            local level=math.floor(slot/4)
            local z=entry-87-106*level-rng:NextNumber(-1,1)
            local point=V((slot%4-1.5)*28+rng:NextNumber(-.75,.75),C.floorY(z),z)
            if S.clear(point,zone,points) then
                local count=0
                for _,other in points do if math.abs(other.Z-z)<42 then count+=1 end end
                if count<least then best,least=point,count end
            end
        end
        return best
    end
    local best,score=nil,-1
    local length=C.zoneDepth(zone)
    for i=1,240 do
        local center=starter and i<=70
        local x=center and rng:NextNumber(-16,0) or rng:NextNumber(-43,43)
        local d=center and rng:NextNumber(C.FirstDepth,C.FirstDepth+12*C.RouteScale)
            or rng:NextNumber(zone==1 and C.FirstDepth or 17*C.RouteScale,C.zoneDepth(zone)-15*C.RouteScale)
        local point=V(x,0,entry-d)
        if S.clear(point,zone,points) then
            if center then return point end
            -- Favor gaps along the route, including when a harvested site respawns.
            local gap=math.min(d,length-d)
            for _,other in points do gap=math.min(gap,math.abs(other.Z-point.Z)) end
            if gap>score then best,score=point,gap end
        end
        if best and i>=18 then break end
    end
    return best
end
function S.populate(world,only)
    for _,key in {"Fossils","Guardians"} do
        if only then continue end
        if world:FindFirstChild(key) then world[key]:Destroy() end
        local folder=Instance.new("Folder",world)
        folder.Name=key
    end
    local random=Random.new(328)
    for zone,z in C.Zones do
        if only and zone~=only then continue end
        local y=z.height
        local pos=S.guardPost(zone)
        local g=S.creature(z.guardian,pos,y)
        g.Name=tostring(zone)
        -- Motion fills Title with a difficulty face and Detail with the chase state.
        S.label(g,pos+V(0,y+3,0),"",z.color,105,184)
        g:SetAttribute("Zone",zone)
        g.Parent=world.Guardians
        g:SetAttribute("State","Idle")
        local points={}
        local count=C.siteCount(zone)
        for slot=1,count do
            local starter=zone==1 and slot==1
            local point=assert(S.scatter(random,zone,points,starter),"No clear fossil site in "..z.id)
            table.insert(points,point)
            local id=z.nodes[1+(slot-1)%#z.nodes]
            local m=S.fossil(id,point,zone)
            m:SetAttribute("Starter",starter)
            m.Parent=world.Fossils
        end
    end
end
return S
