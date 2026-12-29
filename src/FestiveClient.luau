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
local function watch(stand)
    local function show(m)
        if m.Name~="Exhibit" then return end
        Models.attach(m,true)
        Models.dress(m)
        if m.Parent then exhibits[m]=m:GetPivot() end
    end
    local plate=stand:FindFirstChild("Plate")
    local gui=plate and plate:FindFirstChildOfClass("SurfaceGui")
    if gui then gui.RootLocalizationTable=require(R.HudLocale) end
    stand.ChildAdded:Connect(show)
    stand.ChildRemoved:Connect(function(m)
        exhibits[m]=nil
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
    for m,home in exhibits do
        if not m.Parent then exhibits[m]=nil continue end
        if (home.Position-at).Magnitude<85 then
            m:PivotTo(home*CF(0,math.sin(now*1.3+home.X)*.06,0)*A(0,now*.55,0))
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
