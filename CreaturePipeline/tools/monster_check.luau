-- Run once in Studio Edit. Everything created here belongs to this check.
local Run=game:GetService("RunService")
assert(not Run:IsRunning(),"Use Edit")
local content=game.ReplicatedStorage.Content
local Rig=require(content.Rig)
local key="@NAME@_QA_"..game:GetService("HttpService"):GenerateGUID(false)
local pack=Instance.new("ModuleScript")
local model=Instance.new("Model")
local function module(name,source)
    local m=name=="@NAME@" and pack or Instance.new("ModuleScript")
    m.Name=name
    m.Source=source
    if m~=pack then m.Parent=pack end
end
local ok,result=xpcall(function()
    -- @MODULES@
    pack.Name=key
    pack.Parent=content.Rigs
    local data=require(pack)
    local clips=require(pack.Clips)
    assert(data.name=="@NAME@" and data.height>0)
    local bounds=Instance.new("Part")
    bounds.Name="Bounds"
    bounds.Transparency=1
    bounds.Anchored=true
    bounds.CanCollide=false
    bounds.CanTouch=false
    bounds.CanQuery=false
    bounds.Size=Vector3.new(1,data.height,1)
    bounds.CFrame=CFrame.new(0,-500,0)
    bounds.Parent=model
    model.Name=key
    model.PrimaryPart=bounds
    model.Archivable=false
    model:SetAttribute("Sculpture",key)
    model:SetAttribute("Rigged",true)
    model.Parent=workspace
    Rig.attach(model,false)
    local state=assert(Rig.state(model),"Rig.attach failed")
    assert(model:GetAttribute("RigReady") and #state.pieces==#data.parts)
    local joints,frames,count=0,0,0
    for _,p in state.pieces do
        assert(p:IsA("MeshPart") and not p.CanCollide and not p.CanTouch,p.Name)
    end
    for name,m in state.motors do
        assert(m.Part0 and m.Part1 and m.Part1:IsDescendantOf(model),name)
        joints+=1
    end
    for _,f in data.fx do assert(state.anchors[f.name],f.name) end
    for name,c in clips do
        assert(c.keys>=2 and c.fps>0,name)
        for bone,track in c.tracks do
            assert((not track.r or #track.r==4*c.keys) and (not track.p or #track.p==3*c.keys),bone)
        end
        local moved=false
        for i=0,c.keys-1 do
            Rig.pose(model,name,i/c.fps)
            for bone,m in state.motors do
                local cf=m.Transform
                assert(cf.Position.Magnitude<2*data.height and math.abs(cf.LookVector.Magnitude-1)<.001,bone)
                moved=moved or cf~=CFrame.identity
            end
            frames+=1
        end
        assert(moved,name)
        count+=1
    end
    return {name=data.name,parts=#state.pieces,joints=joints,clips=count,frames=frames}
end,debug.traceback)
model:Destroy()
pack:Destroy()
assert(ok,result)
assert(not workspace:FindFirstChild(key) and not content.Rigs:FindFirstChild(key))
return result
