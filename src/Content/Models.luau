local content=script.Parent
local library=content.Parent.Library
local run=game:GetService("RunService")
local paint=require(content.Sculpt)
local cache={}
local Models={}
local busy=false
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
    if not module and not rigged then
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
    local source=resolve(key)
    if not source or not m:FindFirstChild("Bounds") or m:FindFirstChild("Sculpt") then return end
    local part=source:Clone()
    part.Size=source.Size*(m.Bounds.Size.Y/source.Size.Y)
    part.CFrame=m.Bounds.CFrame
    Models.finish(part,m:GetAttribute("Mutation"))
    part.Parent=m
end
function Models.warm(key)
    if content.Rigs:FindFirstChild(key) then require(content.Rig).warm(key) return end
    if content.Sculptures:FindFirstChild(key) then resolve(key) end
end
return Models