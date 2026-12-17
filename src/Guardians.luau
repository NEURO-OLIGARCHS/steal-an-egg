local C=require(game.ReplicatedStorage.Balance)
local V=Vector3.new
local function transition(g,name,now)
    g.phase=name
    g.since=now
    g.model:SetAttribute("State",name)
end
return function(world,states,character,onCatch)
    local group={}
    for i,zone in C.Zones do
        local m=world.Guardians[tostring(i)]
        -- BasePose travels while the replicated bounds stay at the post.
        m.ModelStreamingMode=Enum.ModelStreamingMode.PersistentPerPlayer
        local home=m:GetPivot()
        group[i]={model=m,home=home,pos=home.Position,phase="Idle",since=0,speed=0,zone=zone}
        m:SetAttribute("State","Idle")
        m:SetAttribute("BasePose",home)
    end
    local function target(g,i)
        local best,dist,goal=nil,math.huge,nil
        for p,s in states do
            if s.zone~=i then continue end
            local root=character(p)
            if not root or root.Position.Z>=0 then continue end
            local point=V(root.Position.X,g.pos.Y,root.Position.Z)
            local length=(point-g.pos).Magnitude
            if length<dist then best,dist,goal=p,length,point end
        end
        return best,dist,goal
    end
    local function move(g,goal,dt)
        local delta=goal-g.pos
        if delta.Magnitude<.15 then return end
        local dir=delta.Unit
        g.pos+=dir*math.min(delta.Magnitude,g.speed*dt)
        g.model:SetAttribute("BasePose",CFrame.lookAt(g.pos,g.pos-dir))
    end
    local function pursue(g,i,p)
        if g.listener==p then return end
        if g.listener and g.listener:GetAttribute("Pursued")==i then g.listener:SetAttribute("Pursued",nil) end
        g.listener=p
        if p then p:SetAttribute("Pursued",i) end
    end
    local function step(g,i,dt,now)
        local z=g.zone
        local age=now-g.since
        if g.phase=="Attack" then
            if age>=.54 then transition(g,"Recovery",now) end
            return
        end
        local p,dist,goal=target(g,i)
        if g.phase=="Recovery" then
            g.speed=z.speed*1.35
            move(g,g.home.Position,dt)
            if age>=z.recovery then transition(g,"Return",now) end
            return
        end
        if not p then
            pursue(g,i,nil)
            if g.phase=="Idle" then return end
            if g.phase~="Return" then transition(g,"Return",now) end
            g.speed=z.speed*1.45
            move(g,g.home.Position,dt)
            if (g.pos-g.home.Position).Magnitude<.2 then
                g.speed=0
                g.pos=g.home.Position
                g.model:SetAttribute("BasePose",g.home)
                transition(g,"Idle",now)
            end
        elseif g.phase=="Idle" or g.phase=="Return" then
            g.speed=0
            transition(g,"Alert",now)
        elseif g.phase=="Alert" then
            if age>=.38 then transition(g,"Chase",now) pursue(g,i,p) end
        elseif g.phase=="Chase" then
            g.speed=math.min(z.speed,g.speed+dt*z.accel)
            if dist<=z.reach and states[p].deadline<=now then
                pursue(g,i,nil)
                transition(g,"Attack",now)
                onCatch(p,states[p],i,z,now)
            else
                pursue(g,i,p)
                move(g,V(goal.X,goal.Y,math.min(-4,goal.Z)),dt)
            end
        end
    end
    return function(dt,now)
        for i,g in group do
            step(g,i,dt,now)
            -- Pin just the moving guardians through the return, including for late joins.
            if g.phase~="Idle" then
                g.viewers=g.viewers or {}
                for p in g.viewers do
                    if not p.Parent then g.viewers[p]=nil end
                end
                for p in states do
                    if p.Parent and not g.viewers[p] then
                        g.model:AddPersistentPlayer(p)
                        g.viewers[p]=true
                    end
                end
            elseif g.viewers then
                for p in g.viewers do
                    if p.Parent then g.model:RemovePersistentPlayer(p) end
                end
                g.viewers=nil
            end
        end
    end
end
