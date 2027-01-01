-- Plaza presentation: snowfall, toy train, tree lights and the turning exhibits of the ranches.
-- The server removes Hub.Christmas out of season. Exhibits are not seasonal.
local R=game.ReplicatedStorage
local Clock=require(R.Content.EventClock)
local Models=require(R.Content.Models)
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local touch=game:GetService("UserInputService").TouchEnabled
local Festive={}
local world,snow,emitters
local exhibits={}
local cars={}
local star,starHome
local bulbs={}
local cursor,beat=1,0
local palette={hex("ff4058"),hex("ffce2e"),hex("2fd468"),hex("2fb4ff")}
local function weather()
    snow=Instance.new("Part")
    snow.Name="Snowfall"
    snow.Anchored=true
    snow.CanCollide=false
    snow.CanQuery=false
    snow.CanTouch=false
    snow.CastShadow=false
    snow.Transparency=1
    snow.Size=V(110,1,110)
    snow.Parent=workspace
    emitters={}
    for i,row in {{"72386418035129",.34,58},{"89027255295106",.55,16}} do
        local e=Instance.new("ParticleEmitter")
        e.Texture="rbxassetid://"..row[1]
        e.EmissionDirection=Enum.NormalId.Bottom
        e.Lifetime=NumberRange.new(6,8)
        e.Speed=NumberRange.new(4.2,6)
        e.SpreadAngle=Vector2.new(14,14)
        e.Acceleration=V(.35,0,.2)
        e.Rotation=NumberRange.new(0,360)
        e.RotSpeed=NumberRange.new(-50,50)
        e.LightInfluence=.4
        e.LightEmission=.15
        e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,row[2]*.8,row[2]*.3),NumberSequenceKeypoint.new(1,row[2],row[2]*.3)})
        e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.08,.12),NumberSequenceKeypoint.new(.85,.2),NumberSequenceKeypoint.new(1,1)})
        e.Rate=0
        e.Parent=snow
        emitters[i]={e=e,rate=row[3]}
    end
end
local function illumination(stand,m)
    local C=require(R.Balance)
    local id=m:GetAttribute("Animal")
    local tier=C.Animals[id][4]
    local tint=hex(C.Rift.pets[id] and "b24aff" or tier==C.SecretTier and "ff4286" or "ffbc41")
    local tip=hex(C.Rift.pets[id] and "ff9bff" or "fff491")
    local stage=stand:GetAttribute("Stage")
    local gems={}
    for _,piece in stand:GetChildren() do
        if piece.Name=="Halo" or piece.Name=="Inlay" or piece.Name=="Jewel" then
            piece.Color=tint
            table.insert(gems,piece)
        end
    end
    local holder=Instance.new("Folder")
    holder.Name="TrophyLight"
    holder.Parent=stand
    local orbs={}
    for i=1,3 do
        local orb=Instance.new("Part")
        orb.Name="Spark"
        orb.Anchored=true
        orb.CastShadow=false
        orb.CanTouch=false
        orb.CanCollide=false
        orb.CanQuery=false
        orb.Material=Enum.Material.Neon
        orb.Size=V(.25,.46,.25)
        orb.Color=tip
        orb.Transparency=1
        orb.CFrame=stage
        orb.Parent=holder
        local trail=Instance.new("Trail")
        local a,b=Instance.new("Attachment",orb),Instance.new("Attachment",orb)
        a.Position=V(0,.14,0)
        b.Position=-a.Position
        trail.Attachment0=a
        trail.Attachment1=b
        trail.FaceCamera=true
        trail.Lifetime=.46
        trail.LightEmission=1
        trail.Color=ColorSequence.new(tip,tint)
        trail.Transparency=NumberSequence.new(.2,1)
        trail.Enabled=false
        trail.Parent=orb
        orbs[i]=orb
    end
    local light=Instance.new("PointLight")
    light.Color=tint
    light.Brightness=1.6
    light.Range=12
    light.Enabled=false
    light.Parent=stand.Mirror
    local active=false
    local function step(now,enabled)
        if enabled~=active then
            active=enabled
            light.Enabled=active
            for _,orb in orbs do
                orb.Transparency=active and 0 or 1
                orb.Trail.Enabled=active
            end
        end
        if not active then return end
        for i,orb in orbs do
            local angle=now*1.16+i*math.pi*2/3
            orb.CFrame=stage*A(0,angle,0)*CF(4.32,.48+.58*math.sin(2*angle),0)*A(.62,angle,.7)
        end
    end
    local function clear()
        holder:Destroy()
        light:Destroy()
        for _,piece in gems do
            piece.Color=hex(piece.Name=="Halo" and "ffcd4a" or piece.Name=="Jewel" and "ffe77d" or "ffce56")
        end
    end
    return step,clear
end
local function watch(stand)
    local function show(m)
        if m.Name~="Exhibit" then return end
        local home=m:GetPivot()
        local delay=.8
        repeat
            local ok=pcall(Models.attach,m,true)
            if not m.Parent then return end
            if ok and Models.visible(m) then break end
            task.wait(delay)
            delay=math.min(delay*2,8)
        until not m.Parent
        if m.Parent~=stand then return end
        Models.dress(m)
        local step,clear=illumination(stand,m)
        exhibits[m]={home=home,step=step,clear=clear}
    end
    local plate=stand:FindFirstChild("Plate")
    local gui=plate and plate:FindFirstChildOfClass("SurfaceGui")
    if gui then gui.RootLocalizationTable=require(R.HudLocale) end
    stand.ChildAdded:Connect(show)
    stand.ChildRemoved:Connect(function(m)
        if exhibits[m] then exhibits[m].clear() exhibits[m]=nil end
        if m:GetAttribute("Sculpture") then Models.detach(m) end
    end)
    for _,m in stand:GetChildren() do task.spawn(show,m) end
end
local function ornament(v)
    if v.Name:match("^Bulb%d$") then table.insert(bulbs,v)
    elseif v.Name=="Chassis" then
        local set=v.Parent.Parent
        local center=set:GetAttribute("Center")
        if not center then return end
        local angle=v.Parent:GetAttribute("Angle")
        local frame=CF(center)*A(0,angle,0)*CF(set:GetAttribute("Radius"),0,0)
        cars[v]={angle=angle,center=center,radius=set:GetAttribute("Radius"),offset=frame:ToObjectSpace(v.CFrame)}
    elseif v.Name=="StarCore" and v.Parent.Name=="TreeStar" then star,starHome=v,v.CFrame end
end
function Festive.init(root)
    world=root
    for _,pen in world:WaitForChild("Pens"):GetChildren() do
        pen.ChildAdded:Connect(function(v) if v.Name=="Showcase" then watch(v) end end)
        if pen:FindFirstChild("Showcase") then watch(pen.Showcase) end
    end
    task.spawn(function()
        local folder=world:WaitForChild("Hub"):WaitForChild("Christmas",30)
        if not folder then return end
        folder.DescendantAdded:Connect(ornament)
        for _,v in folder:GetDescendants() do ornament(v) end
    end)
end
function Festive.step(now,_,camera,reduced)
    local at=camera
    -- Exhibits turn slowly and only near the camera.
    for m,item in exhibits do
        if not m.Parent then item.clear() exhibits[m]=nil continue end
        local home=item.home
        local distance=(home.Position-at).Magnitude
        item.step(now,not reduced and distance<68)
        if distance<85 then
            local lift=reduced and 0 or math.sin(now*1.65+home.X)*.19
            m:PivotTo(home*CF(0,lift,0)*A(0,now*.43,0))
            if m:GetAttribute("RigReady") then require(R.Content.Rig).pose(m,"Idle",now,reduced) end
        end
    end
    local over=at.Z>5 and at.Y<75 and Clock.season("christmas")
    if over and not snow then weather() end
    if snow then
        if over then snow.CFrame=CF(at+V(0,26,0)) end
        for _,row in emitters do
            local rate=over and row.rate*(reduced and .25 or touch and .45 or 1) or 0
            if row.e.Rate~=rate then row.e.Rate=rate end
        end
    end
    if not over or at.Z<-20 then return end
    for v,car in cars do
        if not v.Parent then cars[v]=nil continue end
        if (car.center-at).Magnitude<130 then
            v.CFrame=CF(car.center)*A(0,car.angle+now*.32,0)*CF(car.radius,0,0)*car.offset
        end
    end
    if star and star.Parent then star.CFrame=CF(starHome.Position)*A(0,now*.6,0)*starHome.Rotation end
    -- Light strings step their colours one after another, a few bulbs per frame.
    if reduced or #bulbs==0 then return end
    for _=1,touch and 4 or 9 do
        local p=bulbs[cursor]
        if p and p.Parent then
            p.Color=palette[(tonumber(p.Name:sub(5))+beat)%4+1]
            cursor+=1
        else
            bulbs[cursor]=bulbs[#bulbs]
            bulbs[#bulbs]=nil
        end
        if cursor>#bulbs then cursor=1 beat+=1 break end
    end
end
return Festive
