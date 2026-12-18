local R=game.ReplicatedStorage
local C=require(R.Balance)
local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local pi=math.pi
local ToolMesh=require(R.Content.ToolMesh)
-- Drills with a mesh module in Content.Tools (Bumble and Surge from Blender scenes, 3-17 from
-- tools/BuildDrills.py). Any drill whose mesh is not baked yet uses the procedural build below.
local tools=R.Content:WaitForChild("Tools")
return function(tier)
    local key=C.Drills[tier] and tools:FindFirstChild(C.Drills[tier][1]) and C.Drills[tier][1]
    local custom=key and ToolMesh.build(key,C.Drills[tier][1])
    if custom then return custom end
    local model=Instance.new("Model")
    model.Name=C.Drills[tier][1]
    model.WorldPivot=CF()
    local main=C.Drills[tier][4]
    local dark,edge,white="242440","454466","fff3c9"
    local glow=({"67fbff","76ffdd","ff86ff","ffdf47","98ffff"})[(tier-1)%5+1]
    local rotor=Instance.new("Model",model)
    rotor.Name="Rotor"
    rotor.WorldPivot=CF()
    local function part(name,size,cf,color,material,parent)
        local p=Instance.new("Part")
        p.Name=name
        p.Size=size
        p.CFrame=cf
        p.Anchored=true
        p.CanCollide=false
        p.CanQuery=false
        p.CanTouch=false
        p.CastShadow=false
        p.Color=Color3.fromHex(color)
        p.Material=material or Enum.Material.SmoothPlastic
        p.Parent=parent or model
        return p
    end
    local function disc(z,r,length,color,material,parent)
        local p=part("Coupling",V(length,r,r),CF(0,0,z)*A(0,pi/2,0),color,material,parent)
        p.Shape=Enum.PartType.Cylinder
        return p
    end
    local neon=Enum.Material.Neon
    local metal=Enum.Material.Metal
    disc(.14,1.54,2.1,main)
    disc(1.09,1.63,.32,dark)
    disc(1.3,1.34,.14,edge,metal)
    disc(1.4,1.05,.08,glow,neon)
    disc(1.45,.78,.08,dark)
    disc(1.5,.4,.06,main)
    disc(-.74,1.8,.33,dark)
    disc(-.88,1.83,.08,glow,neon)
    disc(-1,1.46,.21,edge,metal)
    disc(-1.18,1.2,.26,main)
    local head=R.Library.Bore["Drill Head"]:Clone()
    head.Size=V(1.53,1.53,1.53)
    head.CFrame=A(0,pi,0)*CF(0,0,1.94)*head.CFrame.Rotation
    head.Color=Color3.fromHex(tier>=3 and main or "ffbc34")
    head.Material=metal
    head.Parent=rotor
    for i=0,21 do
        local t=i/22
        local r=.71*(1-t)+.06
        part("Flute",V(.22,.15,.25),A(0,0,t*3.6*pi)*CF(0,r,-1.25-t*1.5)*A(.35,-.65,0),i%4==0 and white or edge,metal,rotor)
    end
    for i=1,8 do
        local a=A(0,0,i*pi/4)
        part("Bolt",V(.14,.14,.12),a*CF(0,.72,-.93),white,metal)
        if i%2==1 then
            part("Armor",V(.44,.19,1.41),a*CF(0,.75,.14),main)
            for k=1,3 do
                part("Vent",V(.34,.06,.105),a*CF(0,.85,.77-k*.24),dark)
            end
        end
    end
    for i=1,math.min(4,tier-1) do
        local a=A(0,0,pi/2*(i-1)+pi/4)
        part("Booster",V(.38,.47,1.6),a*CF(0,1,.48),dark)
        part("Cell",V(.25,.13,1.37),a*CF(0,1.24,.48),glow,neon)
    end
    -- A rear pistol grip gives the wrist a clear approach behind the motor.
    part("Bridge",V(.63,.49,1.19),CF(0,-.55,1.49)*A(.12,0,0),main)
    part("Grip",V(.42,1.06,.48),CF(0,-1.08,1.98)*A(-.20,0,0),dark)
    part("Trigger",V(.34,.32,.26),CF(0,-.94,1.62),glow,neon)
    part("Battery",V(.8,.38,1.04),CF(0,-1.64,1.99),main)
    part("Sole",V(.75,.11,.95),CF(0,-1.87,1.99),dark)
    part("Gauge",V(.74,.26,.88),CF(0,.8,.25),dark)
    for i=1,3 do part("LED",V(.13,.04,.5),CF((i-2)*.2,.945,.25),glow,neon) end
    -- Working effects at the bit, coloured per drill: sparks from the start, flames
    -- from tier 5 and a plasma core from tier 9, so each drill reads differently.
    local tip=part("Tip",V(.1,.1,.1),CF(0,0,-2.9),main)
    tip.Transparency=1
    local tint=Color3.fromHex(main)
    local function fx(texture,rate,life,speed,size,spread)
        local e=Instance.new("ParticleEmitter")
        e.Name="DrillFx"
        e.Texture="rbxasset://textures/particles/"..texture
        e.Color=ColorSequence.new(Color3.fromHex(glow),tint)
        e.LightEmission=1
        e.LightInfluence=0
        e.EmissionDirection=Enum.NormalId.Front
        e.SpreadAngle=Vector2.new(spread,spread)
        e.Lifetime=NumberRange.new(life*.6,life)
        e.Speed=NumberRange.new(speed*.6,speed)
        e.Size=NumberSequence.new(size,0)
        e.Transparency=NumberSequence.new(.1,1)
        e.Rate=0
        e.Enabled=false
        e:SetAttribute("Rate",rate)
        e:SetAttribute("Idle",0)
        e.Parent=tip
    end
    fx("sparkles_main.dds",40+tier*3,.3,9,.28,55)
    if tier>=5 then fx("fire_main.dds",30,.25,4,.9,25) end
    if tier>=9 then fx("forcefield_glow_main.dds",22,.18,1,1.4,10) end
    local light=Instance.new("PointLight",tip)
    light.Name="DrillFx"
    light.Color=tint
    light.Range=8
    light.Brightness=0
    light:SetAttribute("Base",1+tier*.06)
    local hub=part("Hub",V(.1,.1,.1),CF(),dark)
    hub.Transparency=1
    model.PrimaryPart=hub
    return model
end