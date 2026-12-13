local C=require(game.ReplicatedStorage.Balance)
local S=require(game.ReplicatedStorage.Specimens)
return function(world,signal,valid)
    local function run(event,display)
        local clock=function() return workspace:GetServerTimeNow() end
        local active
        while event.ends==0 or clock()<event.ends do
            local deadline=math.max(event.starts,clock()+event.interval)
            repeat
                local left=math.max(0,math.ceil(deadline-clock()))
                if display then world.Board.SurfaceGui.Timer.Text=string.format("%s  •  %02d:%02d",string.upper(event.name),math.floor(left/60),left%60) end
                task.wait(1)
            until clock()>=deadline
            if event.ends>0 and clock()>=event.ends then break end
            local possible={}
            for i,z in C.Zones do
                if z.events and (#event.eligible==0 or table.find(event.eligible,z.id)) then table.insert(possible,i) end
            end
            if #possible==0 then continue end
            local index=possible[math.random(#possible)]
            for _=1,28 do
                local point=Vector3.new(math.random(-37,37),0,-(index-1)*C.Depth-math.random(18,C.Depth-18))
                if not valid(point,index) then continue end
                if active and active.Parent then active:Destroy() end
                local fossil=S.fossil(event.fossil,point,index)
                fossil:SetAttribute("Born",clock())
                fossil.Parent=world.Fossils
                active=fossil
                local duration=event.ends==0 and event.duration or math.min(event.duration,event.ends-clock())
                task.delay(duration,function() if fossil.Parent then fossil:Destroy() end end)
                signal:FireAllClients("Message",string.format(event.announcement,C.Zones[index].name),"upgrade")
                break
            end
        end
    end
    for i,event in C.Events do if event.enabled then task.spawn(run,event,i==1) end end
end