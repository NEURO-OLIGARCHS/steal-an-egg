local Egg=require(game.ReplicatedStorage.Content.EggVisuals)

return function(name,base)
    local model=Egg.build(script,name,"e50710","ff7833")
    for _,group in model:GetChildren() do
        if group:IsA("Model") and group.Name~="Mossy" then
            local part=group:FindFirstChildWhichIsA("MeshPart")
            part.Reflectance=group.Name=="Heart" and .13 or .035
        end
    end
    if name=="Maw" then
        -- Share the baked stone and articulated eye, including its original pivot offsets.
        -- All mouth pieces travel with the shell during the hatch.
        for _,label in {"Mouth","UpperFangs","LowerFangs","Tongue1","Tongue2","Tongue3"} do
            local group=model[label]
            group:FindFirstChildWhichIsA("MeshPart").Parent=model.Heart
            group:Destroy()
        end
        base.Mossy:Clone().Parent=model
        for _,label in {"Eye1","Upper1","Lower1"} do
            local part=base.Heart[label]:Clone()
            local rel=CFrame.new(0,4.13,1.59):ToObjectSpace(part.CFrame)
            part.Size*=.69
            part.CFrame=CFrame.new(0,5.24,1.36)*CFrame.new(rel.Position*.69)*rel.Rotation
            part.Parent=model.Heart
        end
        return model
    end
    local globe=model.Globe:FindFirstChildWhichIsA("MeshPart")
    local lid=model.Lid:FindFirstChildWhichIsA("MeshPart")
    local function add(source,label,pose)
        local part=source:Clone()
        part.Name=label
        part.CFrame=pose*source.CFrame
        part.Parent=model.Heart
    end
    for i=1,2 do
        local center=CFrame.new(0,4.13,i==1 and 1.59 or -1.59)*CFrame.Angles(0,(i-1)*math.pi,0)
        add(globe,"Eye"..i,center)
        add(lid,"Upper"..i,center*CFrame.Angles(-.61,0,0))
        add(lid,"Lower"..i,center*CFrame.Angles(.51,0,math.pi))
    end
    model.Globe:Destroy()
    model.Lid:Destroy()
    return model
end
