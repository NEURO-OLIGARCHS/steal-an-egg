local content=script.Parent
local library=content.Parent.Library
local run=game:GetService("RunService")
local paint=require(content.Sculpt)
local cache={}
local Models={}
local busy=false
local petMeshes=content:FindFirstChild("PetMeshes")
local petArt=require(content.PetArt)
local mutations=require(content.MutationFX)
local readyPets=library.RanchPets
local unpackMesh=require(content.MeshPack)
local sculpt=require(content.SculptPack)
local petCache={}
local petJoints=setmetatable({},{__mode="k"})
local idlePetLimit=1
function Models.visible(m)
    return not m:GetAttribute("Sculpture") or m:FindFirstChild("Sculpt")~=nil or m:GetAttribute("RigReady")==true
end
local function releasePet(key,entry)
    petCache[key]=nil
    entry.ready=false
    for _,item in entry.parts do
        item.part:Destroy()
        if item.mesh then item.mesh:Destroy() end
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
-- Vertex colors cannot be tinted cleanly afterwards, so a mutated species bakes its own copy.
local function resolvePet(species,module,variant)
    local key=mutations.looks[variant] and species.."/"..variant or species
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
        -- An authored mesh replaces any earlier voxel art of the same species.
        if module and require(module).sculpt then
            local made=sculpt(module,key~=species and function(code) return mutations.vertex(code,variant) end or nil)
            entry.height,entry.pivots,entry.parts=made.height,made.pivots,made.parts
            return
        end
        local data=module and unpackMesh(module) or petArt.build(species)
        entry.height=data.height
        entry.pivots=data.pivots
        local bake=require(content.Rig).bakeMesh
        for _,geometry in data.parts do
            if key~=species then
                geometry=table.clone(geometry)
                geometry.c=table.clone(geometry.c)
                for i,code in geometry.c do geometry.c[i]=mutations.vertex(code,variant) end
            end
            local part,mesh=bake(geometry)
            part:SetAttribute("Painted",true)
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
    task.delay(.3,function()
        if cache[key]~=entry or entry.users>0 then return end
        cache[key]=nil
        entry.part:Destroy()
        if entry.source then entry.source:Destroy() end
    end)
end
local function resolve(species,variant)
    local key=mutations.looks[variant] and species.."/"..variant or species
    local cached=cache[key]
    if cached then
        while cached.loading do task.wait() end
        return cached.part and cached,key
    end
    cached={loading=true,users=0}
    cache[key]=cached
    while busy do task.wait() end
    busy=true
    local ok,part,source=pcall(function() return paint(require(content.Sculptures[species]),key~=species and function(code) return mutations.vertex(code,variant) end) end)
    busy=false
    if ok then
        part:SetAttribute("Painted",true)
        cached.part=part
        cached.source=source
        expire(key,cached)
    else
        cache[key]=nil
        warn("Unable to build "..key..". Check Mesh / Image APIs and mesh memory.",part)
    end
    cached.loading=false
    return cached.part and cached,key
end
function Models.clone(key,portrait,variant)
    local module=content.Sculptures:FindFirstChild(key)
    local rigged=content.Rigs:FindFirstChild(key)~=nil
    local pet=petMeshes and petMeshes:FindFirstChild(key)
    if key~="Twinforge" and not module and not rigged and not pet and not petArt.has(key) and not readyPets:FindFirstChild(key) then
        local source=portrait and library.Portraits:FindFirstChild(key) or library:FindFirstChild(key)
        if source then return source:Clone() end
        -- A species without art must never break a hatch, a ranch or a menu.
        warn("Missing model for "..key)
        key="Fluffkit"
    end
    local m=Instance.new("Model")
    m.Name=key
    m.WorldPivot=CFrame.identity
    m:SetAttribute("Sculpture",key)
    if variant and variant>1 then m:SetAttribute("Mutation",variant) end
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
-- Mutation reskin of one part. Baked pets carry the ramp in their vertices already.
-- Named eyes, mouths and teeth keep their color so faces stay readable.
local faces={"Eye","Iris","Pupil","Mouth","Fang","Tooth","Teeth","Glint","Shine","Tongue"}
function Models.finish(part,variant)
    local look=mutations.looks[variant]
    if part.Name=="Moon" or part.Name=="Moon_Glow" then return end
    if not look or part.Name=="Bounds" or part.Name=="cubo_231e1e" or part.Transparency>=1 then return end
    if part:GetAttribute("Finished") then return end
    part:SetAttribute("Finished",true)
    local painted=part:GetAttribute("Painted")
    if not painted then
        for _,name in faces do if part.Name:find(name) then return end end
        part.Color=part.Material==Enum.Material.Neon and look.neon or mutations.color(part.Color,variant)
    end
    if look.rainbow then part:SetAttribute("Rainbow",true) end
    if part.Material==Enum.Material.Neon then return end
    part.Material=look.material
    if look.material~=Enum.Material.SmoothPlastic then
        -- A normal map would replace the glass.
        local skin=part:FindFirstChildOfClass("SurfaceAppearance")
        if skin then skin:Destroy() end
    end
    if look.reflect then part.Reflectance=look.reflect end
    if look.transparency then part.Transparency=math.max(part.Transparency,look.transparency) end
end
-- Particles, orbits and light. Clients only.
function Models.dress(m)
    if mutations.dress then mutations.dress(m) end
end
function Models.attach(m,streamed)
    local key=m:GetAttribute("Sculpture")
    if not key or m:FindFirstChild("Sculpt") then return end
    if key=="Twinforge" then return require(content.Twinforge).attach(m) end
    if m:GetAttribute("Rigged") then
        local rig=require(content.Rig)
        rig.attach(m,streamed)
        local state=rig.state(m)
        local variant=m:GetAttribute("Mutation")
        if state and (state.data.family=="Rift" or state.data.family=="rift") then
            for _,part in state.pieces do Models.finish(part,variant) end
        end
        return
    end
    local pet=petMeshes and petMeshes:FindFirstChild(key)
    local guardian=m:GetAttribute("Zone") and m:GetAttribute("State") and content.Sculptures:FindFirstChild(key)
    local template=not guardian and not pet and readyPets:FindFirstChild(key)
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
        local entry=resolvePet(key,pet,m:GetAttribute("Mutation"))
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
        body.Name="Sculpt"
        body.Destroying:Once(function()
            for _,piece in pieces do if piece.Parent then piece:Destroy() end end
            release()
        end)
        if #joints>0 then petJoints[m]=joints end
        return
    end
    local entry,cached=resolve(key,m:GetAttribute("Mutation"))
    if not entry or streamed and not m.Parent or not m:FindFirstChild("Bounds") or m:FindFirstChild("Sculpt") then return end
    local source=entry.part
    local part=source:Clone()
    part.Size=source.Size*(m.Bounds.Size.Y/source.Size.Y)
    part.CFrame=m.Bounds.CFrame
    Models.finish(part,m:GetAttribute("Mutation"))
    entry.users+=1
    part.Destroying:Once(function()
        entry.users-=1
        if entry.users==0 then expire(cached,entry) end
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
    local bounds=m:FindFirstChild("Bounds")
    if not bounds then return end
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
    if readyPets:FindFirstChild(key) or petMeshes and petMeshes:FindFirstChild(key) then return end
    if content.Rigs:FindFirstChild(key) then require(content.Rig).warm(key) return end
    if content.Sculptures:FindFirstChild(key) then resolve(key) end
end
return Models
