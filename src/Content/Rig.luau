-- Runtime for creatures authored in Blender with CreaturePipeline (data under Content.Rigs).
-- Bakes the exported geometry into MeshParts with EditableMesh (no upload needed), builds the bone hierarchy
-- as Motor6D joints and plays the exported clips. Rig space: origin at the rest bounding-box centre, faces +Z.
local AssetService=game:GetService("AssetService")
local TweenService=game:GetService("TweenService")
local Debris=game:GetService("Debris")
local V,CF=Vector3.new,CFrame.new
local Rig={}
local cache={}
-- Strong keys on purpose: a weak-keyed table loses the entry when Luau collects the model's userdata wrapper,
-- which froze the animation after a few seconds. Entries are removed in Model.Destroying.
local live={}
local busy=false
local TEX_SPARK="rbxasset://textures/particles/sparkles_main.dds"
local TEX_SMOKE="rbxasset://textures/particles/smoke_main.dds"

local function bake(g)
    local v,n,c,t=g.v,g.n,g.c,g.t
    local mesh=assert(AssetService:CreateEditableMesh(),"Mesh memory budget exhausted")
    local points,normals,colors={},{},{}
    for i=1,#v/3 do points[i]=mesh:AddVertex(V(v[i*3-2],v[i*3-1],v[i*3])) end
    for i=1,#n/3 do normals[i]=mesh:AddNormal(V(n[i*3-2],n[i*3-1],n[i*3])) end
    for i,hex in c do colors[i]=mesh:AddColor(Color3.fromHex(hex),1) end
    for i=1,#t,9 do
        local face=mesh:AddTriangle(points[t[i]],points[t[i+3]],points[t[i+6]])
        mesh:SetFaceNormals(face,{normals[t[i+1]],normals[t[i+4]],normals[t[i+7]]})
        mesh:SetFaceColors(face,{colors[t[i+2]],colors[t[i+5]],colors[t[i+8]]})
    end
    local baked=AssetService:CreateEditableMeshAsync(Content.fromObject(mesh),{FixedSize=true})
    mesh:Destroy()
    mesh=assert(baked,"Unable to compact rig mesh")
    local part=AssetService:CreateMeshPartAsync(Content.fromObject(mesh),{CollisionFidelity=Enum.CollisionFidelity.Box})
    part.Name=g.id
    part.Anchored=false
    part.Massless=true
    part.CanCollide=false
    part.CanTouch=false
    part.CanQuery=false
    part.CastShadow=g.material~="Neon"
    part.Color=Color3.new(1,1,1)
    part.Material=Enum.Material[g.material]
    return part
end

local function compileClips(data)
    local out={}
    for name,clip in data do
        local compiled={rate=clip.fps,keys=clip.keys,loop=clip.loop,length=clip.length,speed=clip.speed,events=clip.events,tracks={}}
        for bone,track in clip.tracks do
            local entry={}
            if track.r then
                local r=track.r
                entry.rot={}
                for k=1,clip.keys do
                    local i=(k-1)*4
                    entry.rot[k]=CFrame.new(0,0,0,r[i+1],r[i+2],r[i+3],r[i+4])
                end
            end
            if track.p then
                local p=track.p
                entry.pos={}
                for k=1,clip.keys do
                    local i=(k-1)*3
                    entry.pos[k]=V(p[i+1],p[i+2],p[i+3])
                end
            end
            compiled.tracks[bone]=entry
        end
        out[name]=compiled
    end
    return out
end

-- Yields while baking. Returns true when the rig can be built.
function Rig.warm(key)
    local entry=cache[key]
    if entry then
        while entry.loading do task.wait() end
        return entry.ready
    end
    entry={loading=true,ready=false,parts={}}
    cache[key]=entry
    while busy do task.wait() end
    busy=true
    local ok,err=pcall(function()
        local folder=script.Parent.Rigs[key]
        local data=require(folder)
        entry.data=data
        local modules={}
        for _,item in data.parts do
            local mod=modules[item.module]
            if not mod then
                mod=require(folder["Mesh"..item.module])
                modules[item.module]=mod
            end
            local group
            for _,g in mod do
                if g.id==item.id then group=g break end
            end
            assert(group,"Missing geometry "..item.id)
            entry.parts[item.id]={part=bake(group),center=V(unpack(item.center)),bone=item.bone,material=item.material,id=item.id}
        end
        entry.clips=compileClips(require(folder.Clips))
    end)
    busy=false
    entry.ready=ok
    entry.loading=false
    if not ok then warn("Unable to build rig "..key..". Check Mesh / Image APIs and mesh memory.",err) end
    return ok
end

function Rig.ready(key)
    local entry=cache[key]
    return entry~=nil and entry.ready
end

local function emitter(parent,props)
    local e=Instance.new("ParticleEmitter")
    e.Texture=props.texture or TEX_SPARK
    e.Color=ColorSequence.new(Color3.fromHex(props.color))
    e.LightEmission=props.glow or 0
    e.Lifetime=NumberRange.new(props.life[1],props.life[2])
    e.Speed=NumberRange.new(props.speed[1],props.speed[2])
    e.SpreadAngle=Vector2.new(props.spread or 25,props.spread or 25)
    e.EmissionDirection=Enum.NormalId.Front
    e.Rate=0
    e.Acceleration=props.accel or V(0,0,0)
    e.Rotation=NumberRange.new(0,360)
    e.RotSpeed=NumberRange.new(-120,120)
    e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,props.size*.4),NumberSequenceKeypoint.new(.25,props.size),NumberSequenceKeypoint.new(1,0)})
    e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,props.fade or 0),NumberSequenceKeypoint.new(.7,.3),NumberSequenceKeypoint.new(1,1)})
    e.Name=props.name
    e.Parent=parent
    return e
end

-- Builds the visible rig inside m (a model made by Content.Models for a rigged creature) at m.Bounds.
function Rig.attach(m)
    local key=m:GetAttribute("Sculpture")
    if not key or m:GetAttribute("RigBuilt") then return end
    m:SetAttribute("RigBuilt",true)
    if not Rig.warm(key) then m:SetAttribute("RigBuilt",nil) return end
    local entry=cache[key]
    local data=entry.data
    local bounds=m:FindFirstChild("Bounds")
    if not bounds then return end
    local s=bounds.Size.Y/data.height
    local primary,partOf,extra={},{},{}
    for _,item in data.parts do
        local info=entry.parts[item.id]
        local isGlow=item.id:sub(-5)=="_Glow"
        if isGlow then
            extra[item.bone]=info
        else
            primary[item.bone]=info
        end
    end
    for bone,info in extra do
        if not primary[bone] then primary[bone]=info extra[bone]=nil end
    end
    local pivots={}
    for _,j in data.joints do pivots[j.name]=V(unpack(j.pivot))*s end
    local centers={}
    local frame=bounds.CFrame
    local function place(info)
        local part=info.part:Clone()
        part.Size=info.part.Size*s
        part.CFrame=frame*CF(info.center*s)
        part.Parent=m
        return part
    end
    local motors={}
    for _,j in data.joints do
        local info=primary[j.name]
        if not info then
            partOf[j.name]=j.parent and partOf[j.parent] or bounds
            centers[j.name]=j.parent and centers[j.parent] or V()
            continue
        end
        local part=place(info)
        partOf[j.name]=part
        centers[j.name]=info.center*s
        local motor=Instance.new("Motor6D")
        motor.Name=j.name
        local parentPart=j.parent and partOf[j.parent] or bounds
        local parentCenter=j.parent and centers[j.parent] or V()
        motor.Part0=parentPart
        motor.Part1=part
        motor.C0=CF(pivots[j.name]-parentCenter)
        motor.C1=CF(pivots[j.name]-centers[j.name])
        motor.Parent=part
        motors[j.name]=motor
        local glow=extra[j.name]
        if glow then
            local g=place(glow)
            local weld=Instance.new("Weld")
            weld.Part0=part
            weld.Part1=g
            weld.C0=CF(glow.center*s-info.center*s)
            weld.Parent=g
        end
    end
    -- effect anchors
    local anchors={}
    for _,f in data.fx do
        local host=partOf[f.bone]
        local a=Instance.new("Attachment")
        a.Name="Fx"..f.name
        local pos=V(unpack(f.pos))*s
        local dir=V(unpack(f.dir))
        a.CFrame=CF(pos-centers[f.bone],pos-centers[f.bone]+dir)
        a.Parent=host
        anchors[f.name]=a
    end
    local fx={}
    local function ember(name,anchor,color,rate,size,speed,spread)
        local e=emitter(anchor,{name=name,color=color,glow=1,life={.9,1.7},speed=speed,size=size,spread=spread or 28,accel=V(0,2,0)})
        e:SetAttribute("Rate",rate)
        e.Rate=rate
        fx[name]=e
        return e
    end
    ember("CrownEmbers",anchors.Crown,"ffb534",5,.9,{2.5,5})
    ember("TailEmbers",anchors.TailTip,"ff7a1f",7,1.2,{3,6})
    ember("BackEmbers",anchors.Back,"ffd34a",0,.8,{3,7},50).Enabled=true
    fx.Dust=emitter(anchors.FootL,{name="Dust",texture=TEX_SMOKE,color="d9b98a",life={.5,.9},speed={4,9},size=3.4,spread=70,accel=V(0,-4,0),fade=.35})
    fx.DustR=emitter(anchors.FootR,{name="Dust",texture=TEX_SMOKE,color="d9b98a",life={.5,.9},speed={4,9},size=3.4,spread=70,accel=V(0,-4,0),fade=.35})
    fx.Roar=emitter(anchors.Mouth,{name="Roar",color="ffcf5a",glow=1,life={.35,.7},speed={18,34},size=1.5,spread=30})
    fx.Impact=emitter(anchors.Impact,{name="Impact",color="ffb534",glow=1,life={.3,.7},speed={14,28},size=1.4,spread=75})
    local light=Instance.new("PointLight")
    light.Name="GemLight"
    light.Color=Color3.fromHex("ffb04a")
    light.Range=15
    light.Brightness=.9
    light.Shadows=false
    light.Parent=anchors.Gem
    live[m]={
        s=s,motors=motors,fx=fx,anchors=anchors,light=light,clips=entry.clips,data=data,bones=data.joints,
        idleT=0,phase=0,speed=0,last=nil,prevState="Idle",over=nil,overW=0,overT=0,time=0,
    }
    m.Destroying:Once(function() live[m]=nil end)
    m:SetAttribute("RigReady",true)
end

local function sample(L,clip,bone,t)
    local track=clip.tracks[bone]
    if not track then return nil end
    local keys=clip.keys
    local u=t*clip.rate
    local i,a,j
    if clip.loop then
        local f=u%keys
        i=math.floor(f)
        a=f-i
        j=(i+1)%keys
    else
        u=math.clamp(u,0,keys-1)
        i=math.floor(u)
        a=u-i
        j=math.min(i+1,keys-1)
    end
    i+=1
    j+=1
    local cf
    local r=track.rot
    if r then cf=r[i]:Lerp(r[j],a) end
    local p=track.pos
    if p then
        local q=p[i]:Lerp(p[j],a)*L.s
        cf=cf and CF(q)*cf or CF(q)
    end
    return cf
end

local function crossed(prev,now,at)
    return prev<at and now>=at
end

local function smooth(x)
    x=math.clamp(x,0,1)
    return x*x*(3-2*x)
end

local function ring(pos,color,size,life)
    local p=Instance.new("Part")
    p.Anchored=true
    p.CanCollide=false
    p.CanQuery=false
    p.CanTouch=false
    p.CastShadow=false
    p.Material=Enum.Material.Neon
    p.Color=Color3.fromHex(color)
    p.Transparency=.35
    p.Shape=Enum.PartType.Cylinder
    p.Size=V(.18,2,2)
    p.CFrame=CF(pos)*CFrame.Angles(0,0,math.pi/2)
    p.Parent=workspace
    TweenService:Create(p,TweenInfo.new(life,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),{Size=V(.05,size,size),Transparency=1}):Play()
    Debris:AddItem(p,life+.05)
end

-- Advances the animation. state is the replicated guardian state, root the world CFrame the model is drawn at.
-- Returns the list of animation events fired this frame so the caller can add audio.
function Rig.update(m,dt,state,root,reduced)
    local L=live[m]
    if not L then return {} end
    dt=math.min(dt,.1)
    local events={}
    local pos=root.Position
    if L.last then
        local raw=(pos-L.last).Magnitude/math.max(dt,1/240)
        if raw>90 then raw=L.speed end
        L.speed+=(raw-L.speed)*(1-math.exp(-12*dt))
    end
    L.last=pos
    local speed=L.speed
    local clips=L.clips
    -- one-shot overlays follow the authoritative state
    if state~=L.prevState then
        if state=="Alert" then L.over,L.overT="Alert",0
        elseif state=="Attack" then L.over,L.overT="Attack",0 end
        L.prevState=state
    end
    local wantOver=(state=="Alert" and L.over=="Alert") or (state=="Attack" and L.over=="Attack")
    local prevOverT=L.overT
    L.overT+=dt
    local rise=state=="Alert" and 16 or 24
    if wantOver then L.overW=math.min(1,L.overW+dt*rise) else L.overW=math.max(0,L.overW-dt*6) end
    -- locomotion mix
    local wRun=smooth((speed-7)/5)
    local wMove=smooth((speed-.4)/2.2)
    local wWalk=wMove*(1-wRun)
    local moving=wMove>.01
    local walk,run,idle=clips.Walk,clips.Run,clips.Idle
    if moving then
        local walkRate=math.clamp(speed/math.max(walk.speed,.1),.4,2.6)/walk.length
        local runRate=math.clamp(speed/math.max(run.speed,.1),.6,1.9)/run.length
        local rate=(walkRate*(1-wRun)+runRate*wRun)
        local prev=L.phase
        L.phase=(L.phase+dt*rate)%1
        local now=L.phase
        local fired=wMove>.5 and speed>2.5
        if fired then
            if prev>now then table.insert(events,"StepL") end
            if crossed(prev,now,.5) then table.insert(events,"StepR") end
        end
    end
    L.idleT+=dt
    local overClip=L.over and clips[L.over]
    local overT=L.overT
    if overClip and overClip.events then
        for _,e in overClip.events do
            if crossed(prevOverT,overT,e.t) then table.insert(events,e.name) end
        end
    end
    local wMoveTotal=wWalk+wRun
    local runShare=wMoveTotal>0 and wRun/wMoveTotal or 0
    for bone,motor in L.motors do
        local base=sample(L,idle,bone,L.idleT) or CFrame.identity
        if moving then
            local w=sample(L,walk,bone,L.phase*walk.length)
            local r=sample(L,run,bone,L.phase*run.length)
            local loco
            if w and r then loco=w:Lerp(r,runShare) else loco=w or r end
            if loco then base=base:Lerp(loco,wMove) else base=base:Lerp(CFrame.identity,wMove) end
        end
        if L.overW>.001 and overClip then
            local o=sample(L,overClip,bone,overT) or CFrame.identity
            base=base:Lerp(o,L.overW)
        end
        motor.Transform=base
    end
    -- effects
    local fx=L.fx
    local chase=state=="Chase"
    local calm=reduced and .4 or 1
    fx.CrownEmbers.Rate=fx.CrownEmbers:GetAttribute("Rate")*(chase and 2.2 or 1)*calm
    fx.TailEmbers.Rate=fx.TailEmbers:GetAttribute("Rate")*(chase and 3.5 or 1)*calm
    fx.BackEmbers.Rate=(chase and 18 or (state=="Alert" and 26 or 0))*calm
    local target=chase and 2.4 or state=="Alert" and 3.2 or .9
    L.light.Brightness+=(target-L.light.Brightness)*(1-math.exp(-8*dt))
    for _,e in events do
        if e=="StepL" or e=="StepR" then
            local dust=e=="StepL" and fx.Dust or fx.DustR
            dust:Emit(reduced and 2 or (speed>9 and 7 or 3))
        elseif e=="Roar" then
            fx.Roar:Emit(reduced and 6 or 28)
            if not reduced then
                ring(pos-V(0,L.data.height*L.s*.5-.4,0),"ffb534",30,.65)
            end
        elseif e=="Impact" then
            fx.Impact:Emit(reduced and 6 or 26)
            if not reduced then
                ring(pos-V(0,L.data.height*L.s*.5-.4,0)-root.LookVector*L.data.size[3]*L.s*.5,"ffcf5a",16,.4)
            end
        end
    end
    return events
end

function Rig.state(m)
    return live[m]
end

return Rig
