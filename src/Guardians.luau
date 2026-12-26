local C=require(game.ReplicatedStorage.Balance)
local V=Vector3.new
local T=C.Chase
-- Steering uses the original course units. Only longitudinal distances were stretched.
local route=V(1,1,C.RouteScale)
local function transition(g,name,now)
    g.previous=nil
    g.phase=name
    g.since=now
    g.model:SetAttribute("State",name)
end
-- Two lanes between the four columns of deposits, linked by semicircular turns.
local function terracePatrol(g,i,dt)
    local radius,margin=28,16
    local entry,depth=C.entry(i),C.zoneDepth(i)
    local straight=depth-2*(margin+radius)
    local bend=math.pi*radius
    local lap=2*(straight+bend)
    local start=-g.home.Position.Z-entry-margin-radius
    local distance=g.travel
    local s=(distance+start)%lap
    local side=s<straight+bend and 1 or -1
    s=s%(straight+bend)
    local x,d,dx,dd=-radius,s,0,1
    if s>straight then
        local angle=(s-straight)/radius
        x,d=-radius*math.cos(angle),straight+radius*math.sin(angle)
        dx,dd=math.sin(angle),math.cos(angle)
    end
    x*=side
    d=margin+radius+(side==1 and d or straight-d)
    local u=math.min(1,distance/22)
    local offset=g.home.Position.X+radius
    x+=offset*(1-u*u*(3-2*u))
    local z=-entry-d
    local forward=V(dx*side-offset*6*u*(1-u)/22,0,-dd*side)
    local height=g.home.Position.Y-C.floorY(g.home.Position.Z)
    local point=V(x,height+C.floorY(z),z)
    -- AI distance stays in horizontal course units, as in chase and return.
    g.pos=V(x,g.home.Position.Y,z)/route
    g.travel+=dt*6.4/forward.Magnitude
    g.model:SetAttribute("BasePose",CFrame.lookAt(point,point-forward))
end

-- Closed two-lane loop for flat biomes. Returns the lane point (x, depth) and its direction.
local laneRadius,laneMargin=28,16
local function lane(depth,s)
    local straight=depth-2*(laneMargin+laneRadius)
    local half=straight+math.pi*laneRadius
    s%=2*half
    local back=s>=half
    if back then s-=half end
    local p,t=Vector2.new(-laneRadius,s),Vector2.yAxis
    if s>straight then
        local angle=(s-straight)/laneRadius
        p=Vector2.new(-laneRadius*math.cos(angle),straight+laneRadius*math.sin(angle))
        t=Vector2.new(math.sin(angle),math.cos(angle))
    end
    if back then p,t=Vector2.new(-p.X,straight-p.Y),-t end
    return p+Vector2.new(0,laneMargin+laneRadius),t,half,straight
end
-- Lateral offset that passes the deposits just ahead, or 0 on a free lane.
-- Each deposit is projected onto the loop once, so bends are measured along the path.
local sites=setmetatable({},{__mode="k"})
local function sidestep(world,g,i)
    local depth=C.zoneDepth(i)
    local _,_,half=lane(depth,0)
    local blocks,options={},{0}
    for _,m in world.Fossils:GetChildren() do
        if m:GetAttribute("Zone")~=i then continue end
        local site=sites[m]
        if not site then
            local at=m:GetPivot().Position
            local point=Vector2.new(at.X,-at.Z-C.entry(i))
            local near=math.huge
            for s=0,2*half,3 do
                local p,t=lane(depth,s)
                local away=(point-p).Magnitude
                if away<near then near=away site={s,(point-p):Dot(Vector2.new(t.Y,-t.X)),8.5+m:GetExtentsSize().X/2} end
            end
            sites[m]=site
        end
        local ahead=(site[1]-g.lane+15)%(2*half)-15
        if ahead>46 or math.abs(site[2])>34 then continue end
        table.insert(blocks,{site[2],site[3],ahead})
        table.insert(options,site[2]+site[3])
        table.insert(options,site[2]-site[3])
    end
    local best,least=0,math.huge
    for _,c in options do
        -- Stay clear of the side walls and the ends of the biome.
        if c<-12 or c>20 then continue end
        local cost=math.abs(c)+.6*math.abs(c-g.off)
        for _,b in blocks do
            cost+=100*math.max(0,b[2]-.1-math.abs(b[1]-c))
            -- Never cut across a deposit that is already alongside.
            if b[3]<20 and (g.off-b[1])*(c-b[1])<0 then cost+=1000 end
        end
        if cost<least then best,least=c,cost end
    end
    return best
end
local function lanePatrol(world,g,i,dt,now)
    local depth,entry=C.zoneDepth(i),C.entry(i)
    if not g.lane then
        local _,_,half,straight=lane(depth,0)
        local d=-g.home.Position.Z-entry-laneMargin-laneRadius
        g.lane=g.home.Position.X<0 and d or half+straight-d
        local p,t=lane(depth,g.lane)
        g.at=Vector2.new(g.home.Position.X,-g.home.Position.Z-entry)
        g.off=(g.at-p):Dot(Vector2.new(t.Y,-t.X))
        g.drift,g.aim,g.scan=0,0,0
    end
    local length=dt*6.4
    if length<=0 then return end
    if now>=g.scan then
        g.scan=now+.3
        g.aim=sidestep(world,g,i)
    end
    -- Heavy walker: bounded sideways speed and acceleration, easing out before the target.
    local miss=g.aim-g.off
    local want=math.sign(miss)*math.min(4.8,math.sqrt(10*math.abs(miss)),1.4*math.abs(miss))
    g.drift+=math.clamp(want-g.drift,-7*dt,7*dt)
    g.off+=g.drift*dt
    local p,t=lane(depth,g.lane+length)
    local span=(p+Vector2.new(t.Y,-t.X)*g.off-g.at).Magnitude
    g.lane+=length*math.min(1.6,length/math.max(span,.001))
    p,t=lane(depth,g.lane)
    local at=p+Vector2.new(t.Y,-t.X)*g.off
    local step=at-g.at
    g.at=at
    local z=-entry-at.Y
    local height=g.home.Position.Y-C.floorY(g.home.Position.Z)
    local point=V(at.X,height+C.floorY(z),z)
    local forward=step.Magnitude>.001 and V(step.X,0,-step.Y) or V(t.X,0,-t.Y)
    g.pos=V(at.X,g.home.Position.Y,z)/route
    g.model:SetAttribute("BasePose",CFrame.lookAt(point,point-forward))
end

-- States: Idle -> Alert -> Chase -> Attack -> Recovery (short stun) -> Guard (circles the animal
-- that was knocked loose) -> Return (fast, retargets carriers) -> Idle. Only carriers of this
-- zone are targets, so a player who lost the pet is never pursued again.
return function(world,states,character,onCatch)
    local group={}
    for i,zone in C.Zones do
        local m=world.Guardians[tostring(i)]
        -- Only Bounds and Marker replicate. Their server position remains at
        -- the post even while the locally drawn guardian crosses the map.
        m.ModelStreamingMode=Enum.ModelStreamingMode.Persistent
        local home=m:GetPivot()
        group[i]={model=m,home=home,pos=home.Position/route,phase="Idle",since=0,speed=0,zone=zone}
        m:SetAttribute("State","Idle")
        m:SetAttribute("BasePose",home)
        m:SetAttribute("ChaseSpeed",zone.speed*C.RouteScale)
    end
    local function target(g,i)
        local best,dist,goal,root=nil,math.huge,nil,nil
        for p,s in states do
            if s.zone~=i then continue end
            local r=character(p)
            if not r or r.Position.Z>=0 then continue end
            local point=V(r.Position.X,g.pos.Y,r.Position.Z/C.RouteScale)
            local length=(point-g.pos).Magnitude
            if length<dist then best,dist,goal,root=p,length,point,r end
        end
        return best,dist,goal,root
    end
    local function move(g,goal,dt)
        local delta=goal-g.pos
        if delta.Magnitude<.15 then return end
        local dir=delta.Unit
        g.pos+=dir*math.min(delta.Magnitude,g.speed*dt)
        local point=g.pos*route
        local lift=V(0,C.floorY(point.Z)-C.floorY(g.home.Position.Z),0)
        g.model:SetAttribute("BasePose",CFrame.lookAt(point+lift,(g.pos-dir)*route+lift))
    end
    local function pursue(g,i,p)
        if g.listener==p then return end
        if g.listener and g.listener:GetAttribute("Pursued")==i then g.listener:SetAttribute("Pursued",nil) end
        g.previous=nil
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
        local p,dist,goal,root=target(g,i)
        if g.phase=="Recovery" then
            -- Short stun after a catch; then chase another carrier or rush home.
            g.speed=0
            if age>=T.stun then transition(g,p and "Alert" or "Return",now) end
            return
        end
        if not p then
            pursue(g,i,nil)
            if z.patrol and (g.phase=="Idle" or g.phase=="Patrol") then
                if g.phase=="Idle" then
                    transition(g,"Patrol",now)
                    g.angle=0
                    g.travel=0
                    g.lane=nil
                end
                if z.patrol=="terraces" then terracePatrol(g,i,dt) return end
                if z.patrol=="lanes" then lanePatrol(world,g,i,dt,now) return end
                -- Closed circuit through the post. Normalize the tangent for even walking speed.
                local center=V(0,g.home.Position.Y,-C.entry(i)-C.zoneDepth(i)*.5)
                local a,b=g.home.Position-center,V(24,0,C.zoneDepth(i)*.3)
                local c,s=math.cos(g.angle),math.sin(g.angle)
                local point=center+a*c+b*s
                local tangent=b*c-a*s
                g.angle=(g.angle+dt*5.6/tangent.Magnitude)%(2*math.pi)
                g.pos=point/route
                g.model:SetAttribute("BasePose",CFrame.lookAt(point,point-tangent))
                return
            end
            if g.phase=="Idle" then return end
            local hold=g.hold
            if hold and (now>=hold.till or not hold.model.Parent) then hold=nil g.hold=nil end
            if hold then
                -- Stay with the dropped animal for a while, outside its pickup reach.
                if g.phase~="Guard" then
                    transition(g,"Guard",now)
                    -- Clients know the walking gait of this state already.
                    g.model:SetAttribute("State","Patrol")
                    local away=g.pos-hold.pos
                    g.angle=math.atan2(away.Z,away.X)
                end
                g.angle+=dt*math.min(g.zone.speed,82)*.32/T.ring
                g.speed=math.min(z.speed,82)*.55
                local spot=hold.pos+V(math.cos(g.angle),0,math.sin(g.angle))*T.ring
                move(g,V(math.clamp(spot.X,-62,62),g.pos.Y,math.min(-8/C.RouteScale,spot.Z)),dt)
                return
            end
            if g.phase~="Return" then transition(g,"Return",now) end
            g.speed=z.speed*T.returnBoost
            move(g,g.home.Position/route,dt)
            if (g.pos-g.home.Position/route).Magnitude<.2 then
                g.speed=0
                g.pos=g.home.Position/route
                g.model:SetAttribute("BasePose",g.home)
                transition(g,"Idle",now)
            end
        elseif g.phase=="Idle" or g.phase=="Patrol" or g.phase=="Return" or g.phase=="Guard" then
            g.speed=0
            transition(g,"Alert",now)
        elseif g.phase=="Alert" then
            if age>=.38 then transition(g,"Chase",now) pursue(g,i,p) end
        elseif g.phase=="Chase" then
            -- Rubber band: falling behind raises the top speed, so outrunning needs
            -- real speed rather than the alert delay or a re-pick head start.
            pursue(g,i,p)
            local s=states[p]
            local walk=s.speed/(s.inExpedition and C.RouteScale or 1)
            -- Measure the gap at the same instant, before either actor advances.
            local gap=g.previous and g.previous.Magnitude or dist
            -- Keep roughly two server samples of separation at high speed.
            -- Accelerating all the way to a fixed gap overshoots a fast runner.
            local cushion=math.max(0,z.speed-55)*T.sampleWindow
            local band=1+math.clamp((gap-T.near-cushion)*T.pull,0,T.cap)
            local top=z.speed*band
            if i~=1 or (s.chaseScale or 1)==1 then
                top=math.max(top,C.chaseTop(i,walk))
                -- A stolen guardian cub enrages its elder.
                if s.carry and C.Animals[s.carry[1]][4]==C.GuardianTier then top*=1.04 end
            else top*=s.chaseScale end
            g.speed=math.min(top,g.speed+dt*z.accel*band)
            local v=root.AssemblyLinearVelocity*V(1,0,1)/route
            local aim=goal+v*math.min(T.lead,dist/math.max(g.speed,1))
            local protected=s.deadline>now
            local away=g.pos-goal
            local buffer=z.reach+T.shadow+cushion
            if protected and dist>.1 and dist<buffer+g.speed*dt then
                aim=goal+away.Unit*buffer
            end
            move(g,V(aim.X,goal.Y,math.min(-4/C.RouteScale,aim.Z)),dt)
            -- A fast carrier can cover several catch radii in one server update.
            -- Sweep relative movement, excluding all time covered by pickup grace.
            local delta=goal-g.pos
            local nearest=delta*route
            if g.previous and s.deadline<=now-dt then
                local change=(delta-g.previous)*route
                local u=math.clamp(nearest:Dot(change)/math.max(.0001,change:Dot(change)),0,1)
                nearest-=change*u
            end
            g.previous=delta
            if not protected and nearest.Magnitude<=z.reach then
                pursue(g,i,nil)
                transition(g,"Attack",now)
                g.hold=nil
                local model,spot=onCatch(p,states[p],i,z,now,g.pos*route)
                if model then g.hold={model=model,pos=V(spot.X,g.pos.Y,spot.Z/C.RouteScale),till=now+T.guard} end
            end
        end
    end
    -- Second result: keep a guardian beside an animal its carrier put down.
    return function(dt,now)
        for i,g in group do
            step(g,i,dt,now)
        end
    end,function(i,model,pos,now)
        local g=group[i]
        if g then g.hold={model=model,pos=V(pos.X,g.home.Position.Y,pos.Z/C.RouteScale),till=now+T.guard} end
    end
end
