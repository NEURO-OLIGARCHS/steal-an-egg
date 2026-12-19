local content=script.Parent
local library=content.Parent.Library
local run=game:GetService("RunService")
local paint=require(content.Sculpt)
local cache={}
local Models={}
local busy=false
local petMeshes=content:FindFirstChild("PetMeshes")
local petArt=require(content.PetArt)
local readyPets=library.RanchPets
local petCache={}
local petJoints=setmetatable({},{__mode="k"})
local idlePetLimit=1
local function releasePet(key,entry)
    petCache[key]=nil
    entry.ready=false
    for _,item in entry.parts do
        item.part:Destroy()
        item.mesh:Destroy()
    end
end
local function trimPets()
    local idle={}
    for key,entry in petCache do
        if entry.ready and entry.users==0 then table.insert(idle,{key=key,entry=entry}) end
    end
    if #idle<=idlePetLimit then return end
    table.sort(idle,function(a,b) return a.entry.used>b.entry.used end)
    for i=idlePetLimit+1,#idle do releasePet(idle[i].key,idle[i].entry) end
end
local function resolvePet(key,module)
    local entry=petCache[key]
    if entry then
        while entry.loading do task.wait() end
        return entry.ready and entry or nil
    end
    entry={loading=true,parts={},users=0,used=os.clock()}
    petCache[key]=entry
    while busy do task.wait() end
    busy=true
    trimPets()
    local ok,message=pcall(function()
        local data=petArt.has(key) and petArt.build(key) or require(module)
        entry.height=data.height
        entry.pivots=data.pivots
        local bake=require(content.Rig).bakeMesh
        for _,geometry in data.parts do
            local part,mesh=bake(geometry)
            part.Anchored=true
            table.insert(entry.parts,{part=part,mesh=mesh,center=Vector3.new(unpack(geometry.center)),section=geometry.bone})
        end
    end)
    busy=false
    entry.ready=ok
    entry.loading=false
    if ok then
        -- A scrolled-away preview may no longer need its freshly baked parts.
        task.defer(trimPets)
        return entry
    end
    releasePet(key,entry)
    warn("Unable to bake pet "..key,message)
end
local function expire(key,entry)
    task.delay(4,function()
        if cache[key]~=entry or entry.users>0 then return end
        cache[key]=nil
        entry.part:Destroy()
        entry.source:Destroy()
    end)
end
local function resolve(key)
    local cached=cache[key]
    if cached then
        while cached.loading do task.wait() end
        return cached.part and cached
    end
    cached={loading=true,users=0}
    cache[key]=cached
    while busy do task.wait() end
    busy=true
    local ok,part,source=pcall(function() return paint(require(content.Sculptures[key])) end)
    busy=false
    if ok then
        cached.part=part
        cached.source=source
        expire(key,cached)
    else
        cache[key]=nil
        warn("Unable to build "..key..". Check Mesh / Image APIs and mesh memory.",part)
    end
    cached.loading=false
    return cached.part and cached
end
function Models.clone(key,portrait)
    local module=content.Sculptures:FindFirstChild(key)
    local rigged=content.Rigs:FindFirstChild(key)~=nil
    local pet=petMeshes and petMeshes:FindFirstChild(key)
    if not module and not rigged and not pet and not petArt.has(key) and not readyPets:FindFirstChild(key) then
        local source=portrait and library.Portraits:FindFirstChild(key) or library[key]
        return source:Clone()
    end
    local m=Instance.new("Model")
    m.Name=key
    m.WorldPivot=CFrame.identity
    m:SetAttribute("Sculpture",key)
    if rigged then m:SetAttribute("Rigged",true) end
    local root=Instance.new("Part")
    root.Name="Bounds"
    root.Anchored=true
    root.CanQuery=false
    root.CanCollide=false
    root.CanTouch=false
    root.Transparency=1
    root.Size=Vector3.one
    root.Parent=m
    if run:IsRunning() and run:IsClient() then Models.attach(m) end
    return m
end
-- Mutation reskins: material, tint blend, optional fixed color override and emitter style.
-- Dark details such as eyes keep their color so faces stay readable.
-- Playtest stage 4: stronger tints, reflectance and see-through crystal so each mutation reads at a glance.
local looks={
    [2]={material=Enum.Material.Metal,blend=.68,reflect=.18},
    [3]={material=Enum.Material.Glass,blend=.6,transparency=.22,reflect=.1},
    [4]={material=Enum.Material.SmoothPlastic,blend=.42,particle="petal"},
    [5]={material=Enum.Material.SmoothPlastic,blend=.55,rainbow=true},
    [6]={material=Enum.Material.Ice,blend=.62,particle="snow",reflect=.08},
    [7]={material=Enum.Material.CrackedLava,blend=.58,base="3a1208",particle="fire"},
    [8]={material=Enum.Material.SmoothPlastic,blend=.78,base="1e1030",particle="smoke"},
    [9]={material=Enum.Material.Foil,blend=.6,particle="star",reflect=.2},
}
Models.looks=looks
function Models.finish(part,variant)
    local look=looks[variant]
    if not look or part.Name=="cubo_231e1e" then return end
    local c=part.Color
    if c.R+c.G+c.B<=.38 then return end
    local tint=Color3.fromHex(require(content.Parent.Balance).Mutations[variant][3])
    if look.rainbow then
        local p=part.Position
        tint=Color3.fromHSV(((p.X+p.Y*1.7+p.Z)*.09)%1,.62,1)
    end
    part.Material=look.material
    if look.base then
        -- Charred or shadowed body with a hint of the mutation colour. Pet meshes carry
        -- vertex colour under a white part colour, so this multiplier darkens them too.
        part.Color=Color3.fromHex(look.base):Lerp(tint,.35)
    else
        part.Color=c:Lerp(tint,look.blend)
    end
    if look.reflect then part.Reflectance=look.reflect end
    if look.transparency then part.Transparency=math.max(part.Transparency,look.transparency) end
    if look.rainbow then part:SetAttribute("RainbowHue",((part.Position.X+part.Position.Y*1.7+part.Position.Z)*.09)%1) end
end
-- Mutation props on the client (playtest stage 4): each variant gets a silhouette cue,
-- a light and, for some, a little motion, so rarity is visible on the pet itself.
local dressed=setmetatable({},{__mode="k"})
function Models.dress(m)
    local variant=m:GetAttribute("Mutation")
    if not variant or variant<=1 or m:FindFirstChild("MutationDress") or not run:IsClient() then return end
    local C=require(content.Parent.Balance)
    local tint=Color3.fromHex(C.Mutations[variant][3])
    local cf,size=m:GetBoundingBox()
    local h,s=size.Y,math.max(size.X,size.Z)
    local root=Instance.new("Model")
    root.Name="MutationDress"
    local anchor
    local function piece(name,shape,sz,offset,color,material,transparency)
        local p=Instance.new("Part")
        p.Name=name
        p.Shape=shape or Enum.PartType.Block
        p.Size=sz
        p.CFrame=cf*offset
        p.Color=color
        p.Material=material or Enum.Material.Neon
        p.Transparency=transparency or 0
        p.Anchored=true
        p.CanCollide=false
        p.CanQuery=false
        p.CanTouch=false
        p.CastShadow=false
        p.Parent=root
        anchor=anchor or p
        return p
    end
    local entry={model=m,variant=variant,parts={}}
    local top=CFrame.new(0,h*.5,0)
    if variant==2 then
        -- Golden: a soft glint sparkle and warm light.
        local glint=piece("Glint",nil,Vector3.new(.2,.2,.2),top,tint,nil,1)
        local e=Instance.new("ParticleEmitter",glint)
        e.Texture="rbxasset://textures/particles/sparkles_main.dds"
        e.Color=ColorSequence.new(Color3.new(1,1,1),tint)
        e.LightEmission=1
        e.Rate=5
        e.Lifetime=NumberRange.new(.4,.8)
        e.Speed=NumberRange.new(0)
        e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.5,h*.14),NumberSequenceKeypoint.new(1,0)})
        e.Shape=Enum.ParticleEmitterShape.Box
        glint.Size=size*.8
        glint.CFrame=cf
    elseif variant==3 then
        -- Crystal: three faceted shards growing from the back.
        for i,a in {-.35,0,.35} do
            piece("Shard",nil,Vector3.new(s*.09,h*(.32-math.abs(a)*.3),s*.09),
                CFrame.new(a*s*.6,h*.42,-size.Z*.22)*CFrame.Angles(.3,a*1.4,a*.9),tint:Lerp(Color3.new(1,1,1),.3),Enum.Material.Glass,.15)
        end
    elseif variant==4 then
        -- Sakura: a blossom tucked on the head.
        local c0=CFrame.new(s*.18,h*.47,0)
        for i=0,4 do
            local a=i*math.pi*2/5
            piece("Petal",Enum.PartType.Ball,Vector3.new(h*.1,h*.1,h*.1),c0*CFrame.new(math.cos(a)*h*.07,0,math.sin(a)*h*.07),Color3.fromHex("ffb3d1"),Enum.Material.SmoothPlastic)
        end
        piece("Heart",Enum.PartType.Ball,Vector3.new(h*.07,h*.07,h*.07),c0*CFrame.new(0,h*.02,0),Color3.fromHex("ffe27a"))
    elseif variant==5 then
        -- Rainbow: the body cycles hue (see the loop below) and a tiny arc floats overhead.
        for i=0,6 do
            local a=math.pi*i/6
            piece("Arc",nil,Vector3.new(s*.1,s*.1,s*.1),top*CFrame.new(math.cos(a)*s*.32,h*.08+math.sin(a)*s*.22,0),Color3.fromHSV(i/7,.7,1))
        end
        for _,p in m:GetDescendants() do
            if p:IsA("BasePart") and p:GetAttribute("RainbowHue") then table.insert(entry.parts,p) end
        end
    elseif variant==6 then
        -- Frozen: icicles under the chin and belly.
        for i,x in {-.25,0,.25} do
            piece("Icicle",nil,Vector3.new(s*.06,h*.16,s*.06),CFrame.new(x*s,-h*.12,size.Z*.25)*CFrame.Angles(0,0,math.pi/4),
                Color3.fromHex("d8f6ff"),Enum.Material.Ice,.1)
        end
    elseif variant==7 then
        -- Infernal: a flickering ember crest along the back.
        for i=0,2 do
            local p=piece("Ember",nil,Vector3.new(s*.1,h*(.12+i%2*.06),s*.1),CFrame.new(0,h*.42,(i-1)*size.Z*.18)*CFrame.Angles(0,math.pi/4,0),
                Color3.fromHex(i%2==0 and "ffb347" or "ff5a1f"))
            table.insert(entry.parts,p)
        end
    elseif variant==8 then
        -- Shadow: twin violet wisps rising from the shoulders.
        for _,x in {-.3,.3} do
            local p=piece("Wisp",nil,Vector3.new(.2,.2,.2),CFrame.new(x*s,h*.3,0),tint,nil,1)
            local e=Instance.new("ParticleEmitter",p)
            e.Texture="rbxasset://textures/particles/smoke_main.dds"
            e.Color=ColorSequence.new(tint,Color3.fromHex("1e1030"))
            e.LightEmission=.5
            e.Rate=8
            e.Lifetime=NumberRange.new(.8,1.3)
            e.Speed=NumberRange.new(1.5,2.5)
            e.Size=NumberSequence.new(h*.12,h*.03)
            e.Transparency=NumberSequence.new(.3,1)
        end
    elseif variant==9 then
        -- Celestial: a glowing halo and a few orbiting stars.
        for i=0,11 do
            local a=i*math.pi/6
            piece("Halo",nil,Vector3.new(s*.07,s*.04,s*.07),top*CFrame.new(math.cos(a)*s*.25,h*.12,math.sin(a)*s*.25),Color3.fromHex("fff3b0"))
        end
        for i=1,3 do
            table.insert(entry.parts,piece("Star",Enum.PartType.Ball,Vector3.new(s*.06,s*.06,s*.06),CFrame.new(0,h*.2,0),Color3.fromHex("ffffff")))
        end
    end
    if anchor then
        local light=Instance.new("PointLight",anchor)
        light.Color=tint
        light.Range=math.clamp(h*1.6,8,24)
        light.Brightness=variant==8 and .6 or 1.2
        light.Shadows=false
        entry.light=light
    end
    root.Parent=m
    dressed[m]=entry
end
-- Models is shared with the server; only clients animate the props.
if run:IsClient() then run.RenderStepped:Connect(function()
    local t=os.clock()
    for m,entry in dressed do
        if not m.Parent then dressed[m]=nil continue end
        if entry.variant==5 then
            for _,p in entry.parts do p.Color=Color3.fromHSV((p:GetAttribute("RainbowHue")+t*.12)%1,.62,1) end
        elseif entry.variant==7 then
            if entry.light then entry.light.Brightness=1+.5*math.sin(t*17)+.3*math.sin(t*29) end
        elseif entry.variant==9 then
            local cf,size=m:GetBoundingBox()
            for i,p in entry.parts do
                local a=t*1.6+i*math.pi*2/3
                p.CFrame=cf*CFrame.new(math.cos(a)*size.X*.55,math.sin(a*2)*size.Y*.15,math.sin(a)*size.Z*.55)
            end
        end
    end
end) end
-- Persistent mutation emitter on a resident or hatchling. Returns the emitter.
function Models.aura(core,variant,rate)
    local look=looks[variant] or {}
    local tint=Color3.fromHex(require(content.Parent.Balance).Mutations[variant][3])
    local e=Instance.new("ParticleEmitter")
    e.Name="MutationAura"
    e.Texture="rbxasset://textures/particles/sparkles_main.dds"
    e.Color=ColorSequence.new(tint)
    e.Lifetime=NumberRange.new(.6,1.3)
    e.Speed=NumberRange.new(1,2.6)
    e.SpreadAngle=Vector2.new(60,60)
    e.LightEmission=.7
    e.Rate=rate
    e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.4,.7),NumberSequenceKeypoint.new(1,0)})
    if look.particle=="petal" or look.particle=="smoke" then
        e.Texture="rbxasset://textures/particles/smoke_main.dds"
        e.Acceleration=Vector3.new(1.5,look.particle=="petal" and -3 or 1.5,0)
        e.RotSpeed=NumberRange.new(-95,95)
        e.SpreadAngle=Vector2.new(90,90)
        e.LightEmission=look.particle=="smoke" and 0 or .4
        e.Transparency=NumberSequence.new(look.particle=="smoke" and .45 or .1,1)
    elseif look.particle=="fire" then
        e.Texture="rbxasset://textures/particles/fire_main.dds"
        e.Acceleration=Vector3.new(0,5,0)
        e.Color=ColorSequence.new(Color3.fromHex("ffd34a"),tint)
        e.LightEmission=1
    elseif look.particle=="snow" then
        e.Acceleration=Vector3.new(0,-2.5,0)
        e.Color=ColorSequence.new(Color3.new(1,1,1),tint)
    elseif look.particle=="star" then
        e.Texture="rbxasset://textures/particles/sparkles_main.dds"
        e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.3,1.1),NumberSequenceKeypoint.new(1,0)})
        e.LightEmission=1
    elseif look.rainbow then
        local seq={}
        for i=0,6 do table.insert(seq,ColorSequenceKeypoint.new(i/6,Color3.fromHSV(i/6,.75,1))) end
        e.Color=ColorSequence.new(seq)
    end
    e.Parent=core
    return e
end
function Models.attach(m,streamed)
    local key=m:GetAttribute("Sculpture")
    if not key or m:FindFirstChild("Sculpt") then return end
    if m:GetAttribute("Rigged") then
        require(content.Rig).attach(m,streamed)
        return
    end
    local pet=petMeshes and petMeshes:FindFirstChild(key)
    local guardian=m:GetAttribute("Zone") and m:GetAttribute("State")
    local template=not guardian and readyPets:FindFirstChild(key)
    if template then
        local bounds=m:FindFirstChild("Bounds")
        if not bounds then return end
        local model=template:Clone()
        model.Name="Sculpt"
        model:ScaleTo(bounds.Size.Y/template:GetAttribute("PetHeight"))
        model:PivotTo(bounds.CFrame)
        local joints={}
        for _,v in model:GetDescendants() do
            if v:IsA("MeshPart") then
                Models.finish(v,m:GetAttribute("Mutation"))
            elseif v:IsA("Bone") then
                local name=v.Name:gsub("_","")
                local wing=name:match("^Wing[LR]1?$")
                if wing or name:match("^Leg[FB]?[LR]$") or name:match("^UpperLeg[LR]$")
                    or name:match("^Thigh[LR]$") or name:match("Leg[LR]Upper$") or name:match("^%a+Leg[LR]$") and not name:find("Lower") then
                    local side=name:find("L1?$") or name:find("LUpper$")
                    local back=name:find("Back") or name:find("LegB")
                    local axis=wing and Vector3.zAxis or Vector3.xAxis
                    table.insert(joints,{bone=v,wing=wing,side=(side and 1 or -1)*(back and -1 or 1),
                        axis=v.WorldCFrame:VectorToObjectSpace(bounds.CFrame:VectorToWorldSpace(axis))})
                end
            end
        end
        model.Parent=m
        if #joints>0 then
            petJoints[m]=joints
            model.Destroying:Once(function() if petJoints[m]==joints then petJoints[m]=nil end end)
        end
        return
    end
    if not guardian and (petArt.has(key) or pet) then
        local entry=resolvePet(key,pet)
        local bounds=m:FindFirstChild("Bounds")
        if not entry or not bounds or streamed and not m.Parent or m:FindFirstChild("Sculpt") then return end
        entry.users+=1
        entry.used=os.clock()
        local joints={}
        local pieces={}
        local function release()
            if petJoints[m]==joints then petJoints[m]=nil end
            entry.users-=1
            entry.used=os.clock()
            task.defer(trimPets)
        end
        local scale=bounds.Size.Y/entry.height
        for _,item in entry.parts do
            local part=item.part:Clone()
            part.Name=item.part.Name=="Body" and "Sculpt" or item.part.Name
            part.Size*=scale
            part.CFrame=bounds.CFrame*CFrame.new(item.center*scale)
            Models.finish(part,m:GetAttribute("Mutation"))
            part.Parent=m
            table.insert(pieces,part)
            local pivot=entry.pivots[item.section]
            if pivot then
                local side=item.section:sub(-1)=="L" and 1 or -1
                local wing=item.section:sub(1,5)=="Wing_"
                if item.section:sub(1,6)=="Leg_B_" then side=-side end
                table.insert(joints,{part=part,pivot=Vector3.new(unpack(pivot))/entry.height,
                    center=item.center/entry.height,side=side,wing=wing})
            end
        end
        local body=m:FindFirstChild("Sculpt") or pieces[1]
        body.Destroying:Once(function()
            for _,piece in pieces do if piece.Parent then piece:Destroy() end end
            release()
        end)
        if #joints>0 then petJoints[m]=joints end
        return
    end
    local entry=resolve(key)
    if not entry or streamed and not m.Parent or not m:FindFirstChild("Bounds") or m:FindFirstChild("Sculpt") then return end
    local source=entry.part
    local part=source:Clone()
    part.Size=source.Size*(m.Bounds.Size.Y/source.Size.Y)
    part.CFrame=m.Bounds.CFrame
    Models.finish(part,m:GetAttribute("Mutation"))
    entry.users+=1
    part.Destroying:Once(function()
        entry.users-=1
        if entry.users==0 then expire(key,entry) end
    end)
    part.Parent=m
end
function Models.detach(m)
    if m:GetAttribute("Rigged") then require(content.Rig).detach(m) end
    local sculpt=m:FindFirstChild("Sculpt")
    if sculpt then sculpt:Destroy() end
    petJoints[m]=nil
end
function Models.posePet(m,flap,step)
    local joints=petJoints[m]
    if not joints then return end
    local bounds=m.Bounds
    local frame,height=bounds.CFrame,bounds.Size.Y
    for _,joint in joints do
        if joint.bone then
            joint.bone.Transform=CFrame.fromAxisAngle(joint.axis,(joint.wing and flap or step)*joint.side)
            continue
        end
        local turn=joint.wing and CFrame.Angles(0,0,flap*joint.side) or CFrame.Angles(step*joint.side,0,0)
        joint.part.CFrame=frame*CFrame.new(joint.pivot*height)*turn
            *CFrame.new((joint.center-joint.pivot)*height)
    end
end
function Models.warm(key)
    if readyPets:FindFirstChild(key) then return end
    if content.Rigs:FindFirstChild(key) then require(content.Rig).warm(key) return end
    if content.Sculptures:FindFirstChild(key) then resolve(key) end
end
return Models
