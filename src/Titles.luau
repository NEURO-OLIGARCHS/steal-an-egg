-- Achievement titles above player names. The server owns the Title attribute and every client draws
-- its own captions, so nothing extra is replicated. Interface starts this module.
local R=game.ReplicatedStorage
local Players=game:GetService("Players")
local A=require(R.Content.Achievements)
local H=require(R.HudStyle)
local me=Players.LocalPlayer
local folder=Instance.new("Folder")
folder.Name="Titles"
folder.Parent=me:WaitForChild("PlayerGui")
local tags={}
local function build(row,p)
    local gui=Instance.new("BillboardGui")
    gui.Name=p.Name
    gui.ResetOnSpawn=false
    gui.RootLocalizationTable=H.locale
    gui.Size=UDim2.fromOffset(190,52)
    -- The lower 30 pixels stay free for the default name label, which keeps its pixel height at any distance.
    gui.SizeOffset=Vector2.new(0,.5)
    gui.StudsOffsetWorldSpace=Vector3.new(0,1.5,0)
    gui.LightInfluence=0
    gui.MaxDistance=70
    local text=H.text(gui,"Title",row.title,UDim2.fromOffset(0,0),UDim2.new(1,0,0,22),18,Color3.fromHex(row.color))
    text.UIStroke.Thickness=2.2
    gui.Parent=folder
    return gui
end
local function refresh(p)
    local index=p:GetAttribute("Title") or 0
    local row=A.list[index]
    local head=p.Character and p.Character:FindFirstChild("Head")
    local tag=tags[p]
    if tag and tag.index~=index then
        tag.gui:Destroy()
        tag,tags[p]=nil,nil
    end
    if not row then return end
    if not tag then
        tag={index=index,gui=build(row,p)}
        tags[p]=tag
    end
    -- A carried animal sits over the head with its own caption, and the Speed tally uses the spot on the belt.
    tag.gui.Adornee=head
    tag.gui.Enabled=head~=nil and p:GetAttribute("Carry")==nil and not (p==me and p:GetAttribute("Training"))
end
Players.PlayerRemoving:Connect(function(p)
    if tags[p] then tags[p].gui:Destroy() tags[p]=nil end
end)
task.spawn(function()
    -- A slow poll also covers respawns and characters that stream in again.
    while folder.Parent do
        for _,p in Players:GetPlayers() do refresh(p) end
        task.wait(.25)
    end
end)
return true
