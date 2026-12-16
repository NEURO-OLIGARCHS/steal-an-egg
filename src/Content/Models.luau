local content=script.Parent
local library=content.Parent.Library
local run=game:GetService("RunService")
local paint=require(content.Sculpt)
local cache={}
local Models={}
local busy=false
local petMeshes=content:FindFirstChild("PetMeshes")
local petArt=require(content.PetArt)
local petCache={}
local petJoints=setmetatable({},{__mode="k"})
local idlePetLimit=1
local function releasePet(key,entry)
    petCache[key]=nil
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
    if ok then return entry end
    releasePet(key,entry)
    warn("Unable to bake pet "..key,message)
end
local function resolve(key)
    local cached=cache[key]
    if cached then
        while cached.loading do task.wait() end
        return cached.part
    end
    cached={loading=true}
    cache[key]=cached
    while busy do task.wait() end
    busy=true
    local ok,part,source=pcall(paint,require(content.Sculptures[key]))
    busy=false
    if ok then
        cached.part=part
        cached.source=source
    else
        cache[key]=nil
        warn("Unable to build "..key..". Check Mesh / Image APIs and mesh memory.",part)
    end
    cached.loading=false
    return cached.part
end
function Models.clone(key,portrait)
    local module=content.Sculptures:FindFirstChild(key)
    local rigged=content.Rigs:FindFirstChild(key)~=nil
    local pet=petMeshes and petMeshes:FindFirstChild(key)
    if not module and not rigged and not pet and not petArt.has(key) then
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
function Models.finish(part,variant)
    if variant~=2 and variant~=3 then return end
    local tint=require(content.Parent.Balance).Mutations[variant][3]
    part.Material=variant==2 and Enum.Material.Metal or Enum.Material.Glass
    part.Color=part.Color:Lerp(Color3.fromHex(tint),.52)
end
function Models.attach(m)
    local key=m:GetAttribute("Sculpture")
    if not key or m:FindFirstChild("Sculpt") then return end
    if m:GetAttribute("Rigged") then
        require(content.Rig).attach(m)
        return
    end
    local pet=petMeshes and petMeshes:FindFirstChild(key)
    local guardian=m:GetAttribute("Zone") and m:GetAttribute("State")
    if not guardian and (petArt.has(key) or pet) then
        local entry=resolvePet(key,pet)
        local bounds=m:FindFirstChild("Bounds")
        if not entry or not bounds or m:FindFirstChild("Sculpt") then return end
        entry.users+=1
        entry.used=os.clock()
        m.Destroying:Once(function()
            petJoints[m]=nil
            entry.users-=1
            entry.used=os.clock()
            task.defer(trimPets)
        end)
        local scale=bounds.Size.Y/entry.height
        local joints={}
        for _,item in entry.parts do
            local part=item.part:Clone()
            part.Name=item.part.Name=="Body" and "Sculpt" or item.part.Name
            part.Size*=scale
            part.CFrame=bounds.CFrame*CFrame.new(item.center*scale)
            Models.finish(part,m:GetAttribute("Mutation"))
            part.Parent=m
            local pivot=entry.pivots[item.section]
            if pivot then
                local side=item.section:sub(-1)=="L" and 1 or -1
                local wing=item.section:sub(1,5)=="Wing_"
                if item.section:sub(1,6)=="Leg_B_" then side=-side end
                table.insert(joints,{part=part,pivot=Vector3.new(unpack(pivot))/entry.height,
                    center=item.center/entry.height,side=side,wing=wing})
            end
        end
        if #joints>0 then
            petJoints[m]=joints
        end
        return
    end
    local source=resolve(key)
    if not source or not m:FindFirstChild("Bounds") or m:FindFirstChild("Sculpt") then return end
    local part=source:Clone()
    part.Size=source.Size*(m.Bounds.Size.Y/source.Size.Y)
    part.CFrame=m.Bounds.CFrame
    Models.finish(part,m:GetAttribute("Mutation"))
    part.Parent=m
end
function Models.posePet(m,flap,step)
    local joints=petJoints[m]
    if not joints then return end
    local bounds=m.Bounds
    local frame,height=bounds.CFrame,bounds.Size.Y
    for _,joint in joints do
        local turn=joint.wing and CFrame.Angles(0,0,flap*joint.side) or CFrame.Angles(step*joint.side,0,0)
        joint.part.CFrame=frame*CFrame.new(joint.pivot*height)*turn
            *CFrame.new((joint.center-joint.pivot)*height)
    end
end
function Models.warm(key)
    if content.Rigs:FindFirstChild(key) then require(content.Rig).warm(key) return end
    if content.Sculptures:FindFirstChild(key) then resolve(key) end
end
return Models
