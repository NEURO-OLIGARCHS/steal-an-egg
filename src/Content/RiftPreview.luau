-- F4 visual inspection only. These assets have no species IDs or server rewards.
local Run=game:GetService("RunService")
assert(Run:IsStudio() and Run:IsClient())
local Rig=require(script.Parent.Rig)
local C=require(game.ReplicatedStorage.Balance)
local player=game.Players.LocalPlayer
-- Visual base heights in studs. Apply the existing size trait once, after these.
local heights={
    GlowFox=3.4*2, RiftTurtle=3.3*2,
    RiftGorilla=5*3, RiftLeviathan=3.8*3,
    EclipseDragon=5.8*3.5,
}
local names={}
for key in heights do names[key:lower()]=key end

local function placement(root,key,height)
    local data=require(script.Parent.Rigs[key])
    local scale=height/data.height
    local depth=data.size[3]*scale
    local spot=root.Position+root.CFrame.LookVector*math.max(7,depth*.7+3)
    -- Keep space for wing strokes and tail motion even when facing a corner.
    -- The preview never moves a resident or changes the gameplay placement grid.
    local margin=Vector2.new(data.size[1],data.size[3]).Magnitude*scale*.56
    for _,pen in workspace.Expedition.Pens:GetChildren() do
        local lawn=pen:FindFirstChild("Lawn")
        if not lawn then continue end
        local d=root.Position-lawn.Position
        local x,z=lawn.Size.X/2,lawn.Size.Z/2
        if math.abs(d.X)<=x and math.abs(d.Z)<=z then
            local aim=spot-lawn.Position
            x,z=math.max(0,x-margin),math.max(0,z-margin)
            return lawn.Position+Vector3.new(math.clamp(aim.X,-x,x),(lawn.Size.Y+height)/2,math.clamp(aim.Z,-z,z))
        end
    end
    return Vector3.new(spot.X,C.floorY(spot.Z)+height/2,spot.Z)
end

local current
local function clear()
    if current then
        current:Destroy()
        current=nil
    end
end
player.CharacterRemoving:Connect(clear)

return function(text,ui)
    local query=text:lower():gsub("%s+","")
    if query=="clear" then
        clear()
        ui.studioStatus.Text="Rift preview cleared."
        return true
    end
    local name,size=query:match("^(.-)@(%d+)$")
    local key=names[name or query]
    if not key then return false end

    local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
    if not root then
        ui.studioStatus.Text="Wait for your character."
        return true
    end
    local height=heights[key]*(C.Sizes[tonumber(size) or 2] or C.Sizes[2])[2]
    local center=placement(root,key,height)
    local bounds=Instance.new("Part")
    bounds.Name="Bounds"
    bounds.Transparency=1
    bounds.Anchored=true
    bounds.CanCollide,bounds.CanQuery,bounds.CanTouch=false,false,false
    bounds.Size=Vector3.new(1,height,1)
    -- Rig faces +Z. Angle it slightly so both the face and the silhouette read.
    bounds.CFrame=CFrame.lookAt(center,center+root.CFrame.LookVector)*CFrame.Angles(0,.35,0)
    local model=Instance.new("Model")
    model.Name="StudioRiftPreview"
    model:SetAttribute("Sculpture",key)
    bounds.Parent=model
    model.PrimaryPart=bounds
    clear()
    current=model
    model.Parent=workspace
    ui.studioStatus.Text="Loading "..key.."..."
    Rig.attach(model,true)
    if current~=model then return true end
    if not Rig.state(model) then
        clear()
        ui.studioStatus.Text="Mesh unavailable. Try Spawn again."
        return true
    end
    local time=0
    local connection=Run.PreSimulation:Connect(function(dt)
        time+=dt
        Rig.pose(model,"Idle",time,ui.reduced)
    end)
    model.Destroying:Once(function() connection:Disconnect() end)
    ui.studioStatus.Text=key.." preview • Type clear to remove"
    return true
end
