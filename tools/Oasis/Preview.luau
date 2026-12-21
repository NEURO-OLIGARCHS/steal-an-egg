-- Studio Play client only. Stop Play to discard the comparison stage.
-- Look at (40, 4004.7, 0) for Oasis and (80, 4004.7, 0) for Scarab.
local R=game.ReplicatedStorage
local ore=require(R.OreVisuals)
local V,CF,H=Vector3.new,CFrame.new,Color3.fromHex
local deadline=os.clock()+25
for _,id in {4,6} do
    while not ore.ready(id) do
        assert(os.clock()<deadline,"Unable to load Oasis mesh")
        task.wait()
    end
end
local old=workspace:FindFirstChild("OasisReview")
if old then old:Destroy() end
local folder=Instance.new("Folder",workspace)
folder.Name="OasisReview"
local states={}
for i,id in {4,6,4,6} do
    local marker=Instance.new("Model",folder)
    local size=i>2 and 3 or 2
    marker.Name="DrillTarget"..id.."x"..size
    marker:SetAttribute("Kind",id)
    marker:SetAttribute("EggSize",size)
    marker.WorldPivot=CF((id==4 and 40 or 80)+(size==3 and 5.45 or -7.4),4000,0)
    local s=ore.attach(marker,1)
    if size==3 then s.model.Name="Large"..s.model.Name end
    s.model.Parent=folder
    table.insert(states,{s,marker})
end
local stage=Instance.new("Part")
stage.Size=V(2048,2,2048)
stage.Position=V(60,3999,0)
stage.Color=H("132043")
stage.Material=Enum.Material.Slate
stage.Anchored=true
stage.CanCollide=false
stage.CanQuery=false
stage.CanTouch=false
stage.Parent=folder
local conn
conn=game:GetService("RunService").Heartbeat:Connect(function()
    if not folder.Parent then conn:Disconnect() return end
    for _,pair in states do
        local s,m=unpack(pair)
        s.target=m:GetAttribute("Ratio") or 1
        ore.step(s,m,os.clock(),(workspace.CurrentCamera.CFrame.Position-m:GetPivot().Position).Magnitude,false)
    end
end)
return {#folder.Oasis:GetDescendants(),#folder.Scarab:GetDescendants()}

