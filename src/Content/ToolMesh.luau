-- Bakes drills exported from Blender (Content.Tools) into MeshParts with EditableMesh.
-- No upload or asset ID is required. The data comes from tools/ExportDrill.py.
-- Drill space: forward is -Z, up is +Y and the bit spins about Z through the origin.
local AssetService=game:GetService("AssetService")
local finish=require(script.Parent.MeshBake)
local V,CF=Vector3.new,CFrame.new
local ToolMesh={}
local cache={}
local busy=false

local function bake(group)
    local deadline=os.clock()+.0015
    local function checkpoint()
        if os.clock()>=deadline then
            task.wait()
            deadline=os.clock()+.0015
        end
    end
    local v,n,t=group.v,group.n,group.t
    local low,high=V(math.huge,math.huge,math.huge),V(-math.huge,-math.huge,-math.huge)
    for i=1,#v,3 do
        local p=V(v[i],v[i+1],v[i+2])
        low,high=low:Min(p),high:Max(p)
    end
    local center=(low+high)/2
    local mesh=assert(AssetService:CreateEditableMesh(),"Mesh memory budget exhausted")
    local points,normals={},{}
    for i=1,#v/3 do
        if i%256==0 then checkpoint() end
        points[i]=mesh:AddVertex(V(v[i*3-2],v[i*3-1],v[i*3])-center)
    end
    for i=1,#n/3 do
        if i%256==0 then checkpoint() end
        normals[i]=mesh:AddNormal(V(n[i*3-2],n[i*3-1],n[i*3]))
    end
    -- Optional baked vertex colours (0..255 RGB per position): gradients, chrome bands and neon cores.
    local c,colors=group.c,nil
    if c then
        colors={}
        for i=1,#c/3 do
            if i%256==0 then checkpoint() end
            colors[i]=mesh:AddColor(Color3.fromRGB(c[i*3-2],c[i*3-1],c[i*3]),1)
        end
    end
    for i=1,#t,6 do
        if i%768==1 then checkpoint() end
        local face=mesh:AddTriangle(points[t[i]],points[t[i+2]],points[t[i+4]])
        mesh:SetFaceNormals(face,{normals[t[i+1]],normals[t[i+3]],normals[t[i+5]]})
        if colors then mesh:SetFaceColors(face,{colors[t[i]],colors[t[i+2]],colors[t[i+4]]}) end
    end
    local part,source=finish(mesh,"Unable to compact drill mesh")
    part.Name=group.name
    part.Anchored=true
    part.CanCollide=false
    part.CanTouch=false
    part.CanQuery=false
    part.CastShadow=false
    part.Color=c and Color3.new(1,1,1) or Color3.fromHex(group.color)
    part.Material=Enum.Material[group.material]
    part.Reflectance=group.reflect or 0
    return {part=part,center=center,mesh=source}
end

-- Also used by the two client-only Oasis shells.
ToolMesh.bake=bake

function ToolMesh.warm(key)
    local entry=cache[key]
    if entry then
        while entry.loading do task.wait() end
        return entry.ready
    end
    entry={loading=true,ready=false,static={},rotor={}}
    cache[key]=entry
    while busy do task.wait() end
    busy=true
    local ok,err=pcall(function()
        local data=require(script.Parent.Tools[key])
        entry.fx=data.fx
        for _,section in {"static","rotor"} do
            for _,group in data[section] do table.insert(entry[section],bake(group)) end
        end
    end)
    busy=false
    entry.ready=ok
    entry.loading=false
    if not ok then
        for _,list in {entry.static,entry.rotor} do
            for _,item in list do
                item.part:Destroy()
                if item.mesh then item.mesh:Destroy() end
            end
        end
        cache[key]=nil
        warn("Unable to build drill "..key,err)
    end
    return ok
end

function ToolMesh.ready(key)
    local entry=cache[key]
    return entry~=nil and entry.ready
end

-- Sparks, chips and the core light exported from Blender. Emitters are created idle: Motion raises their rate
-- while the drill works (Attribute Rate) and keeps the Idle share running otherwise. Blender values are tuned
-- for a still render, so SPEED, SIZE and RATE scale them up for the game camera.
local SPEED,SIZE,RATE=4.5,10,5
local function emitters(model,fx)
    local function anchor(name,pos,size)
        local p=Instance.new("Part")
        p.Name=name
        p.Size=size
        p.Transparency=1
        p.Anchored=true
        p.CanCollide=false
        p.CanQuery=false
        p.CanTouch=false
        p.CastShadow=false
        p.CFrame=CF(pos)
        p.Parent=model
        return p
    end
    for index,row in fx.emitters do
        local holder=anchor("Fx"..index,V(unpack(row.pos)),V(unpack(row.box)))
        local e=Instance.new("ParticleEmitter")
        e.Name="DrillFx"
        e.Enabled=false
        e.Rate=0
        e:SetAttribute("Rate",row.rate*RATE)
        e:SetAttribute("Idle",row.idle or 0)
        e.Texture="rbxasset://textures/particles/sparkles_main.dds"
        e.Lifetime=NumberRange.new(row.life[1]*.5,row.life[2]*.5)
        e.Speed=NumberRange.new(row.speed[1]*SPEED,row.speed[2]*SPEED)
        e.Acceleration=V(row.accel[1],row.accel[2],row.accel[3])
        e.Color=ColorSequence.new(Color3.fromHex(row.color))
        e.LightEmission=row.glow
        e.Rotation=NumberRange.new(0,360)
        e.RotSpeed=NumberRange.new(-240,240)
        e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,row.size*SIZE),NumberSequenceKeypoint.new(1,0)})
        e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.8,.15),NumberSequenceKeypoint.new(1,1)})
        if row.at=="volume" then
            e.Shape=Enum.ParticleEmitterShape.Box
            e.ShapeStyle=Enum.ParticleEmitterShapeStyle.Surface
            e.ShapeInOut=Enum.ParticleEmitterShapeInOut.Outward
            e.SpreadAngle=Vector2.new(180,180)
        else
            e.EmissionDirection=Enum.NormalId.Front
            e.SpreadAngle=Vector2.new(70,70)
        end
        e.Parent=holder
    end
    local light=fx.light
    if light then
        local holder=anchor("FxLight",V(unpack(light.pos)),V(.2,.2,.2))
        local l=Instance.new("PointLight")
        l.Name="DrillFx"
        l.Color=Color3.fromHex(light.color)
        l.Range=light.range
        l.Brightness=0
        l.Shadows=false
        l:SetAttribute("Base",light.brightness)
        l.Parent=holder
    end
end

-- Never yields. Returns nil until warm has finished, so callers can fall back.
function ToolMesh.build(key,name)
    local entry=cache[key]
    if not entry then task.defer(ToolMesh.warm,key) return nil end
    if not entry.ready then return nil end
    local model=Instance.new("Model")
    model.Name=name
    model.WorldPivot=CF()
    local rotor=Instance.new("Model")
    rotor.Name="Rotor"
    rotor.WorldPivot=CF()
    rotor.Parent=model
    for section,parent in {static=model,rotor=rotor} do
        for _,item in entry[section] do
            local part=item.part:Clone()
            part.CFrame=CF(item.center)
            part.Parent=parent
        end
    end
    local hub=Instance.new("Part")
    hub.Name="Hub"
    hub.Size=V(.1,.1,.1)
    hub.Transparency=1
    hub.Anchored=true
    hub.CanCollide=false
    hub.CanQuery=false
    hub.CanTouch=false
    hub.CFrame=CF()
    hub.Parent=model
    model.PrimaryPart=hub
    local fx=entry.fx
    if fx then emitters(model,fx) end
    return model
end
return ToolMesh
