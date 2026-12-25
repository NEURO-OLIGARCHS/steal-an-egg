-- Play client. Set the folder's Kind attribute to switch designs without reloading.
local R=game.ReplicatedStorage
local ore=require(R.OreVisuals)
local designs=require(R.Content.EggVisuals).designs
local V,CF=Vector3.new,CFrame.new
local run=game.RunService
local camera=workspace.CurrentCamera
local ids={} -- Limit large batches here, e.g. {4,6}. Empty selects all.
if #ids==0 then
    for id in designs do if type(id)=="number" then table.insert(ids,id) end end
end
table.sort(ids)
local old=workspace:FindFirstChild("EggReview")
if old then old:Destroy() end
local folder=Instance.new("Folder",workspace)
folder.Name="EggReview"
local stage=Instance.new("Part")
stage.Size=V(2048,2,2048)
stage.Position=V(0,3999,0)
stage.Color=Color3.fromHex("132043")
stage.Material=Enum.Material.Slate
stage.Anchored=true
stage.CanCollide=false
stage.CanQuery=false
stage.CanTouch=false
stage.Parent=folder
local positions,states,hidden={},{},{}
local fov=camera.FieldOfView
local function restore()
    run:UnbindFromRenderStep("EggReview")
    camera.FieldOfView=fov
    for _,g in hidden do if g.Parent then g.Enabled=true end end
end
folder.Destroying:Connect(restore)

local function prepare()
    for i,id in ids do
        local d=designs[id]
        local deadline=os.clock()+25
        while not ore.ready(id) do
            assert(os.clock()<deadline,"Unable to load "..d.name)
            task.wait()
        end
        local x=(i-1)*110
        positions[id]=x
        for size=2,3 do
            local marker=Instance.new("Model",folder)
            marker.Name="DrillTarget"..id.."x"..size
            marker:SetAttribute("Kind",id)
            marker:SetAttribute("EggSize",size)
            marker.WorldPivot=CF(x+(size==3 and 6.25 or -8.55),4000,0)
            local s=ore.attach(marker,1)
            s.model.Parent=folder
            assert(s.model.Name==d.name and #s.rocks>0 and #s.beams>0,d.name.." fallback")
            local t=os.clock()-1
            ore.step(s,marker,t,25,false)
            local beam=s.sheen.Attachment0.Position
            local part=s.motion[1] and s.motion[1].part or s.shell[1][1]
            local start=part.CFrame
            s.target=.05
            ore.step(s,marker,t+.2,25,false)
            assert(s.sheen.Enabled and s.emitters[1].Enabled and beam~=s.sheen.Attachment0.Position,d.name.." FX")
            local crumbled=false
            for _,r in s.rocks do
                if r.part.Transparency>0 then crumbled=true break end
            end
            assert(crumbled and s.hp<1 and (part.CFrame~=start or not s.motion[1]),d.name.." motion")
            ore.step(s,marker,t+.4,220,false)
            assert(not s.sheen.Enabled and not s.emitters[1].Enabled,d.name.." culling")
            local pose=s.model.Heart:GetPivot()
            ore.step(s,marker,t+.7,25,true)
            assert(not s.sheen.Enabled and (not d.bob or pose~=s.model.Heart:GetPivot()),d.name.." reduced")
            local shell=assert(ore.shell(id))
            assert(math.abs(shell:GetExtentsSize().Y-4)<.01,d.name.." hatch")
            shell:Destroy()
            s.hp,s.target=1,1
            table.insert(states,{s,marker})
        end
    end
    for _,g in game.Players.LocalPlayer.PlayerGui:GetChildren() do
        if g:IsA("ScreenGui") and g.Enabled then
            table.insert(hidden,g)
            g.Enabled=false
        end
    end
    folder:SetAttribute("Kind",ids[1])
    run:BindToRenderStep("EggReview",9999,function()
        local x=positions[folder:GetAttribute("Kind")] or 0
        camera.FieldOfView=29
        camera.CFrame=CFrame.lookAt(V(x+3,4014,36),V(x,4004.7,0))
        local now=os.clock()
        for _,pair in states do
            local s,m=pair[1],pair[2]
            s.target=m:GetAttribute("Ratio") or 1
            ore.step(s,m,now,(camera.CFrame.Position-m:GetPivot().Position).Magnitude,false)
        end
    end)
    task.wait(1.3)
    assert((camera.CFrame.Position-V(3,4014,36)).Magnitude<.1,"Camera failed")
    return game.HttpService:JSONEncode({ids=ids,variants=#states})
end
local ok,result=pcall(prepare)
if not ok then folder:Destroy() error(result) end
return result
