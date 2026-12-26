-- Local presentation only. The fossil, its hit targets and its HP stay server-owned.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local FX=require(R.HatchFX)
local V,CF,A,H=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local sin,cos,pi=math.sin,math.cos,math.pi
local mobile=game:GetService("UserInputService").TouchEnabled
local Ore={}
local names={[25]="CinderCrown",[17]="PolarisGeode"}
local templates={}
for id,name in names do templates[id]=script:WaitForChild(name) end
local function smooth(x)
    x=math.clamp(x,0,1)
    return x*x*(3-2*x)
end
local designs=require(R.Content.EggVisuals).designs
local pending,lastUse={},{}
-- A clone (including one in a hatch) owns its own reference to MeshContent.
-- Drop the unparented source once the entire design has left the camera range.
local function expire(id)
    if os.clock()-lastUse[id]<.35 or (id==9 and pending.Maw) then
        task.delay(.4,expire,id)
        return
    end
    templates[id]:Destroy()
    templates[id],lastUse[id]=nil,nil
end
local busy=false
-- Biome scenes share the mesh budget with up to five guardians, so they load closer.
function Ore.range(id)
    local design=designs[id]
    if design and (design.module=="BiomeEggs" or type(id)=="string") then return 160,190 end
    return 235,315
end
-- A special stone replaces the look of its deposit. HP, pool and rarity stay with Kind.
function Ore.skin(special,zone)
    local key=special=="anomaly" and special..zone or special
    return designs[key] and key or nil
end
-- Main and accent colour of a design, for its distant silhouette.
function Ore.tint(key,kind)
    local design=designs[key]
    local base=H(C.Rocks[kind][6])
    return design and H(design.hue) or base,design and H(design.gleam) or base:Lerp(Color3.new(1,1,1),.5)
end
function Ore.key(m)
    local special=m:GetAttribute("Special")
    return special and Ore.skin(special,m:GetAttribute("Zone")) or m:GetAttribute("Kind")
end
function Ore.has(id) return templates[id]~=nil or designs[id]~=nil end

-- Never yield in Motion's update loop. Retain the drillable server art if
-- EditableMesh allocation fails, and avoid retrying every rendered frame.
local function designKey(id,maw)
    return id==9 and maw and designs[id].variant or id
end
function Ore.ready(id,maw,residentOnly)
    local design=designs[id]
    if not design then return templates[id]~=nil end
    if id==9 and maw and not Ore.ready(9,nil,residentOnly) then return false end
    id=designKey(id,maw)
    lastUse[id]=os.clock()
    if templates[id] then return true end
    if not residentOnly and not busy and not pending[id] then
        pending[id]=true
        busy=true
        task.defer(function()
            local ok,result=pcall(function()
                return require(R.Content[design.module])(id=="Maw" and id or design.name,templates[9])
            end)
            busy=false
            if ok then
                templates[id]=result
                pending[id]=nil
                task.delay(.4,expire,id)
            else
                warn("Egg mesh unavailable",id,result)
                task.delay(2,function() pending[id]=nil end)
            end
        end)
    end
    return false
end

-- Give the original lift, stretch and shatter sequence a shell in its usual local space.
function Ore.shell(id,maw)
    local template=templates[designKey(id,maw)]
    if not template then return end
    local egg=template.Heart:Clone()
    egg.Name="Egg"
    -- Tall crowns shift the visual centre away from the shell pivot.
    egg.WorldPivot=egg:GetBoundingBox()
    if id==9 then egg:SetAttribute("Witchglass",true) end
    egg:ScaleTo(egg:GetScale()*4/egg:GetExtentsSize().Y)
    egg:PivotTo(egg:GetPivot().Rotation)
    for _,v in egg:GetChildren() do
        if id==9 and v.Name~="Heart" then v:SetAttribute("Ocular",true) end
        v.Name="Scale"
    end
    return egg
end

-- Height and reach of the visible art above the deposit pivot, at scale 1.
local bounds={}
local function measure(key)
    if bounds[key] then return bounds[key] end
    local template=templates[key]
    local base=template:GetPivot()
    local top,reach=0,0
    for _,p in template:GetDescendants() do
        if not p:IsA("BasePart") or p.Transparency>=1 then continue end
        local cf=base:ToObjectSpace(p.CFrame)
        local half=p.Size/2
        local r,u,b=cf.RightVector,cf.UpVector,cf.LookVector
        top=math.max(top,cf.Y+math.abs(r.Y)*half.X+math.abs(u.Y)*half.Y+math.abs(b.Y)*half.Z)
        reach=math.max(reach,math.abs(cf.Z)+math.abs(r.Z)*half.X+math.abs(u.Z)*half.Y+math.abs(b.Z)*half.Z,
            math.abs(cf.X)+math.abs(r.X)*half.X+math.abs(u.X)*half.Y+math.abs(b.X)*half.Z)
    end
    bounds[key]={top,reach}
    return bounds[key]
end

local function anchor(host,pos)
    local a=Instance.new("Attachment")
    a.Position=pos
    a.Parent=host
    return a
end
local function particles(host,pos,texture,rate,size,speed,base,tip)
    local e=Instance.new("ParticleEmitter")
    e.Texture=texture
    e.Rate=rate*(mobile and .55 or 1)
    e.Lifetime=NumberRange.new(1.05,1.9)
    e.Speed=NumberRange.new(speed*.7,speed*1.25)
    e.SpreadAngle=Vector2.new(32,32)
    e.Rotation=NumberRange.new(-16,16)
    e.RotSpeed=NumberRange.new(-20,20)
    e.LightEmission=.88
    e.LightInfluence=0
    e.Color=ColorSequence.new(H(base),H(tip))
    e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.18,size),NumberSequenceKeypoint.new(1,0)})
    e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.14,.08),NumberSequenceKeypoint.new(.74,.26),NumberSequenceKeypoint.new(1,1)})
    e.Parent=anchor(host,pos)
    return e
end
local function insideCursed(s,m)
    local z=s.origin.Position.Z
    local margin=8*s.k
    return m:GetAttribute("Zone")==4 and m:GetAttribute("Kind")==9
        and -z>=C.entry(4)+margin and -z<=C.entry(5)-margin
end

-- Reuse one short segmented arc per nearby shell. No world lighting or loose debris.
local function storm(s,active,now)
    local f=s.storm
    if not active then
        if f.live then
            for _,e in s.emitters do e.Enabled=false e:Clear() end
            for _,b in f.bolts do b.Enabled=false end
            f.live=false
            f.start=nil
            f.next=0
        end
        return
    end
    if not f.live then
        for _,e in s.emitters do e.Enabled=true end
        f.live=true
    end
    if not f.start then
        if now<f.next then return end
        f.start=now
        f.angle=f.rng:NextInteger(0,1)*pi+f.rng:NextNumber(-.24,.24)
        for i,node in f.nodes do
            local u=(i-1)/5
            local angle=f.angle+(u-.5)*1.24+f.rng:NextNumber(-.25,.25)
            local r=2.05+1.22*sin(pi*u)
            f.path[i]=V(r*cos(angle),6.36-u*4.68+f.rng:NextNumber(-.21,.21),r*sin(angle))*s.k
        end
        for _,b in f.bolts do b.Enabled=true end
    end
    local u=math.min(1,(now-f.start)/.44)
    local power=smooth(u/.22)*smooth((1-u)/.48)*(.86+.14*sin(u*13))
    for i,node in f.nodes do
        local phase=u*5-i*1.35
        node.Position=f.path[i]+V(.14*sin(phase),-.34*u,.22*cos(phase))*s.k
    end
    for _,b in f.bolts do
        b.Brightness=5*power
        b.Width0=b:GetAttribute("PeakWidth")*power
        b.Width1=b.Width0
    end
    for _,e in s.emitters do e.Brightness=1.1+3.5*power end
    if u>=1 then
        for _,b in f.bolts do b.Enabled=false end
        f.start=nil
        f.next=now+f.rng:NextNumber(.16,.47)
    end
end

local function effects(s)
    local k,host=s.k,s.model.Aura
    local function add(...)
        local e=particles(host,...)
        table.insert(s.emitters,e)
        return e
    end
    if s.id==9 then
        s.storm={path={},nodes={},bolts={},next=0,rng=Random.new()}
        for i=1,6 do
            local node=anchor(host,Vector3.zero)
            s.storm.nodes[i]=node
            if i==1 then continue end
            for layer=1,2 do
                local b=Instance.new("Beam")
                b.Name="BloodArc"
                b.Enabled=false
                b.Attachment0=s.storm.nodes[i-1]
                b.Attachment1=node
                b.FaceCamera=true
                b.Segments=1
                b.Width0=(layer==1 and .43 or .092)*k
                b:SetAttribute("PeakWidth",b.Width0)
                b.Width1=b.Width0
                b.Color=ColorSequence.new(H(layer==1 and "ff0015" or "ff7050"))
                b.Transparency=NumberSequence.new(layer==1 and .51 or .025)
                b.LightEmission=1
                b.Brightness=3.8
                b.Parent=host
                table.insert(s.storm.bolts,b)
            end
        end
    end
    local style=s.design and s.design.particles
    for _,side in {-1,1} do
        if s.storm then
            local fog=add(V(2.86*side,1.46,.36*side)*k,"rbxasset://textures/particles/smoke_main.dds",9,4.35*k,1.77*k,"5a0310","f20a21")
            fog.Name="BloodMist"
            fog.Enabled=false
            fog.LockedToPart=true
            fog.Lifetime=NumberRange.new(1.95,2.56)
            fog.SpreadAngle=Vector2.new(4,4)
            fog.LightEmission=.32
            fog.Rotation=NumberRange.new(0,360)
            fog.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.24,.35),NumberSequenceKeypoint.new(.68,.55),NumberSequenceKeypoint.new(1,1)})
        elseif s.id==25 then
            local flame=add(V(2*side,1.62,.9)*k,"rbxasset://textures/particles/fire_main.dds",16,2.1*k,2.3*k,"ffdf54","ff3304")
            flame.Lifetime=NumberRange.new(.58,1.07)
            flame.SpreadAngle=Vector2.new(12,12)
            local sparks=add(V(2*side,1.7,1)*k,"rbxassetid://15153511168",10,.17*k,3*k,"fff9a4","ff5209")
            sparks.Acceleration=V(.65*side,1,0)
            sparks.Squash=NumberSequence.new(-.38)
        elseif style=="sand" then
            local sand=add(V(2.66*side,.94,2.22)*k,"rbxassetid://15153511168",5,.11*k,1.18*k,"ffe699","efa948")
            sand.Name="Sand"
            sand.LightEmission=.32
            sand.Lifetime=NumberRange.new(.85,1.45)
            sand.Acceleration=V(1.55,-.53,.1)*k
        elseif style=="gold" then
            local gold=add(V(2.35*side,1.15,.85)*k,"rbxassetid://14960943986",4,.43*k,2.5*k,"fff9b2","ffae30")
            gold.Lifetime=NumberRange.new(1.6,2.5)
            gold.RotSpeed=NumberRange.new(-95,95)
        elseif style=="pollen" then
            local pollen=add(V(2.4*side,1.38,1.2)*k,"rbxassetid://15153511168",10,.23*k,1.76*k,"fff7af","91ffce")
            pollen.Lifetime=NumberRange.new(1.5,2.65)
            pollen.Acceleration=V(.53*side,.22,0)
        else
            local pair=s.design and s.design.spark or {"92ffff","df8aff"}
            local stars=add(V(2.35*side,1.15,.85)*k,"rbxassetid://14960943986",8,.56*k,2.5*k,pair[1],pair[2])
            stars.Lifetime=NumberRange.new(1.6,2.5)
            stars.RotSpeed=NumberRange.new(-95,95)
        end
    end
    -- A narrow curved reflection travels across the shell, never across its pedestal.
    local pos=host.CFrame:PointToObjectSpace(s.model.Heart:GetPivot().Position)
    local sheen=Instance.new("Beam")
    sheen.Enabled=not s.storm
    sheen.Name="Opal"
    sheen.Attachment0=anchor(host,pos)
    sheen.Attachment1=anchor(host,pos)
    sheen.Width0=.72*k
    sheen.Width1=.25*k
    sheen.Texture="rbxassetid://13305806509"
    sheen.TextureMode=Enum.TextureMode.Stretch
    sheen.Segments=14
    sheen.LightEmission=1
    sheen.Brightness=2
    sheen.TextureSpeed=0
    sheen.Parent=host
    s.sheen=sheen
    s.focus=pos
    if s.luck>=25 then
        local core=anchor(host,V(0,3.8,1)*k)
        s.lucky=FX.egg(core,s.luck,k*.8)
    end
end

-- Cache one cut of the geode per client. Keep the intact mesh if CSG isn't available.
local pieces,cutting
local function cut()
    local geo=templates[17].Geo:FindFirstChildWhichIsA("BasePart")
    local sites={}
    local count=mobile and 6 or 10
    for i=1,count do
        local t=2*pi*i/count
        sites[i]=geo.Position+V(3*sin(t),3*cos(t),i%2==0 and 1 or -1)
    end
    local ok,result=pcall(function()
        return game:GetService("GeometryService"):FragmentAsync(geo,sites,{SplitApart=false,CollisionFidelity=Enum.CollisionFidelity.Box})
    end)
    if not ok or #result<2 then return end
    pieces={}
    for _,r in result do
        local v=r.Instance
        v.Anchored=true
        v.CastShadow=false
        v.CanCollide=false
        v.CanQuery=false
        v.CanTouch=false
        table.insert(pieces,{part=v,dir=(sites[r.Index]-geo.Position).Unit})
    end
end

local function stone(s,v,dir,order)
    table.insert(s.rocks,{part=v,base=s.origin:ToObjectSpace(v.CFrame),dir=dir,order=order})
end
local function record(s,g,p)
    local name=g.Name
    local cf=s.origin:ToObjectSpace(p.CFrame)
    local pos=cf.Position
    local side=pos.X>0 and 1 or -1
    local phase=g:GetAttribute("Phase")
    if name=="Mossy" or name=="Geo" then
        if name=="Geo" and pieces and s.target<1 then
            for i,chunk in pieces do
                local v=chunk.part:Clone()
                v.Size*=s.k
                v.CFrame=s.origin*CF(chunk.part.Position*s.k)*chunk.part.CFrame.Rotation
                v.Parent=g
                stone(s,v,chunk.dir,(i-1)/#pieces)
            end
            p:Destroy()
            return
        end
        local order=math.clamp(.5-.105*pos.Y/s.k+.27*sin(phase),0,.74)
        if g:GetAttribute("Inset") or name=="Geo" then order=0 elseif pos.Y<.2*s.k and p.Size.X>6*s.k then order=.91 end
        stone(s,p,V(side*.8,.25,sin(phase)),order)
        if s.id==25 and p.Size.Y>2*s.k then
            local d=Instance.new("Decal")
            d.Name="Fissures"
            local localNormal=p.CFrame:VectorToObjectSpace(V(0,.5,1))
            local best=-1
            for _,face in Enum.NormalId:GetEnumItems() do
                local score=Vector3.FromNormalId(face):Dot(localNormal)
                if score>best then d.Face=face best=score end
            end
            d.Texture="rbxassetid://10517580193"
            d.Color3=H("ff7820")
            d.Parent=p
            s.rocks[#s.rocks].lava=d
        end
    elseif name=="Heart" and (s.id~=9 or p.Name=="Heart") then
        table.insert(s.shell,{p,p.Color})
    elseif s.id==9 and g:GetAttribute("Root") then
        local root=CF(g:GetAttribute("Root")*s.k)
        local tip=g:GetAttribute("Tip")*s.k-root.Position
        table.insert(s.motion,{part=p,root=root,offset=root:ToObjectSpace(cf),phase=phase,side=side,
            size=p.Size,scale=1,tip=tip,limit=tip.Y<0 and 1.22 or 1.08})
    elseif name=="Spin" then
        table.insert(s.motion,{part=p,cf=cf,side=g:GetAttribute("Turn"),phase=phase,kind=name,
            axis=g:GetAttribute("Axis")=="Y" and Vector3.yAxis or Vector3.zAxis})
    elseif name=="Monarch" or name=="Lotus" or name=="Ivy" or name=="Feather" then
        table.insert(s.motion,{part=p,cf=cf,side=side,phase=phase,kind=name})
    elseif name=="Ice" then
        table.insert(s.gems,{p,p.Color,phase})
    end
end

-- Only the local Witchglass display reacts. Leave collision and mining bounds alone.
local function stalk(s,now,dt,active)
    local r=s.reach
    local character=game.Players.LocalPlayer.Character
    local root=active and character and character:FindFirstChild("HumanoidRootPart")
    local target=root and s.origin:PointToObjectSpace(root.Position)
    local distance=target and target.Magnitude or math.huge
    local k=s.k
    local focus=smooth((22*k+3-distance)/(7*k))
    if distance>13*k+2 then r.armed=true end
    if r.armed and distance<9*k+2 and now>=r.ready then
        r.start=now
        r.ready=now+2.35
        r.armed=false
        r.target=target
    end
    if target and focus>0 then
        r.target=r.target:Lerp(target,1-math.exp(-11*dt))
    end
    -- Turn the nearer eye toward the player, with a dead band when crossing the flank.
    local v=r.target
    if math.abs(v.Z)>.85 then r.sign=v.Z>0 and 1 or -1 end
    local heading=math.atan2(v.X*r.sign,math.max(.1,v.Z*r.sign))
    local desired=math.clamp(heading*.8,-1.23,1.23)*focus
    r.yaw+=(desired-r.yaw)*(1-math.exp(-6*dt))
    if not active then r.yaw=0 r.start=-10 end
    r.face=s.origin*A(0,r.yaw,0)
    r.shell.CFrame=r.face*r.home
    r.focus=focus
    r.head=r.face:PointToObjectSpace(s.origin*(v+V(0,1.35,0)))
    r.age=now-r.start
end

local function grasp(s,q,idle)
    local r=s.reach
    local u=r.age-.085*(1+sin(q.phase))
    local strength=smooth(u/.48)*(1-smooth((u-.79)/.84))*r.focus
    local base=q.root.Position
    local outward=V(base.X,0,base.Z).Unit
    local aim=r.target-base
    local dir=aim/math.max(aim.Magnitude,.01)
    -- Only arms on the approaching side reach out. The others keep swaying.
    strength*=smooth((outward:Dot(dir)+.18)/.77)
    local scale=1
    if strength>.001 then
        local close=smooth((u-.31)/.43)
        aim+=outward:Cross(Vector3.yAxis)*math.sin(q.phase)*(1.55-1.95*close)*s.k
        aim+=V(0,(.72+.48*cos(q.phase))*s.k,0)
        local axis=q.tip:Cross(aim)
        if axis.Magnitude>.001 then
            local angle=math.min(q.limit,math.atan2(axis.Magnitude,q.tip:Dot(aim)))
            idle=idle:Lerp(CFrame.fromAxisAngle(axis.Unit,angle),strength)
        end
        scale+=strength*math.clamp(aim.Magnitude/q.tip.Magnitude-1,0,.52)
    end
    if q.scale~=scale then
        q.part.Size=q.size*scale
        q.scale=scale
    end
    return q.root*idle*CF(q.offset.Position*scale)*q.offset.Rotation
end


-- Eyelids rotate about the globe center. Only nearby eggs need a gaze update.
local function watch(s,now,active)
    local eyes=s.eyes
    if not active and not eyes.awake then return end
    eyes.awake=active
    local yaw,pitch,open=0,0,1
    if active then
        local rng=eyes.rng
        if now>=eyes.nextLook then
            eyes.from=eyes.look
            eyes.look=Vector2.new(rng:NextNumber(-.49,.49),rng:NextNumber(-.21,.23))
            eyes.start=now
            eyes.nextLook=now+rng:NextNumber(.85,2.9)
        end
        local gaze=eyes.from:Lerp(eyes.look,smooth((now-eyes.start)/.16))
        yaw,pitch=gaze.X,gaze.Y
        local age=now-eyes.blink
        if age>=.32 then
            eyes.blink=now+rng:NextNumber(2.2,5.7)
        elseif age>=0 then
            open=age<.1 and 1-smooth(age/.1) or smooth((age-.14)/.18)
        end
    end
    for i,eye in eyes.parts do
        local pivot=(s.jaw and s.jaw.face or s.reach.face)*eye.center
        local x,y=pitch,yaw
        if s.reach and s.reach.focus>0 then
            local v=eye.center:PointToObjectSpace(s.reach.head)
            local w=s.reach.focus*smooth((v.Z+.6)/1.4)
            x+=(math.clamp(-math.atan2(v.Y,math.max(.1,v.Z)),-.34,.34)-x)*w
            y+=(math.clamp(math.atan2(v.X,math.max(.1,v.Z)),-.56,.56)-y)*w
        end
        eye.globe.CFrame=pivot*A(x,y,0)*eye.offset
        eye.top.CFrame=pivot*A(-.61*open,0,0)*eye.lid
        eye.bottom.CFrame=pivot*A(.51*open,0,pi)*eye.lid
    end
end

-- Client-only display. The mining target and server-owned egg never move.
local function bite(s,now,dt,active)
    local jaw=s.jaw
    if not active and not jaw.awake then return end
    jaw.awake=active
    local character=game.Players.LocalPlayer.Character
    local root=character and character:FindFirstChild("HumanoidRootPart")
    local delta=active and root and s.origin:PointToObjectSpace(root.Position)
    local distance=delta and delta.Magnitude or math.huge
    if distance>13*s.k+2 then jaw.armed=true end
    if distance<9*s.k+2 and jaw.armed and now>=jaw.ready then
        jaw.armed=false
        jaw.start=now
        jaw.ready=now+2.6
    end
    local age=now-jaw.start
    local t=now+s.seed
    local target=0
    if distance<17*s.k+2 then target=math.atan2(delta.X,delta.Z) end
    local diff=target-jaw.yaw
    jaw.yaw+=math.atan2(sin(diff),cos(diff))*(1-math.exp(-9*dt))
    local snap=smooth((age-.39)/.14)*(1-smooth((age-.62)/.47))
    local wind=smooth(age/.36)*(1-smooth((age-.39)/.13))
    local reach=smooth((age-.26)/.22)*(1-smooth((age-.51)/.45))
    local retract=smooth((age-.19)/.19)*(1-smooth((age-.68)/.44))
    local idle=.5+.5*sin(t*1.67+.34*sin(t*.82))
    local opening=(.29+.68*idle)*(1-wind)+1.08*wind
    opening=opening*(1-snap)+.14*snap
    if not active then
        jaw.yaw,opening,reach,wind,retract=0,.8,0,0,0
        jaw.start=-10
    end
    -- Lean from the buried base, keeping the socket and teeth on the same frame.
    local k=s.k
    local face=s.origin*A(0,jaw.yaw,0)*CF(0,1.24*k,0)*A(.21*reach-.055*wind,0,0)*CF(0,-1.24*k,0)
    jaw.face=face
    jaw.shell.CFrame=face*jaw.home
    for _,q in jaw.rows do
        local yScale=q.skin and opening or math.min(1,opening*1.32)
        q.part.Size=q.size*V(1,yScale,1)
        local y=3.24*k+(q.pos.Y-3.24*k)*opening
        q.part.CFrame=face*CF(q.pos.X,y,q.pos.Z+.18*k*(1-opening))
    end
    local length=(.09+.91*smooth((opening-.28)/.46))*(1-.96*retract)
    local joint=face*CF(0,(3.24-.52*opening)*k,(2.19-.53*retract)*k)
    for i,q in jaw.tongue do
        local wave=t*3.65-i*.82
        joint*=A((.12+.17*sin(wave))*length,.22*cos(wave*.84)*length,0)
        q.part.Size=q.size*V(.55+.45*length,math.min(1,opening*1.6),length)
        q.part.CFrame=joint*CF(0,0,.54*length*k)
        q.part.LocalTransparencyModifier=1-smooth((length-.08)/.19)
        joint*=CF(0,0,.83*length*k)
    end
end


function Ore.attach(m,ratio)
    local kind=m:GetAttribute("Kind")
    local id=Ore.key(m)
    local tier=C.Rocks[kind][2]
    local maw=id==9 and m:GetAttribute("Maw")
    local model=templates[designKey(id,maw)]:Clone()
    local origin=m:GetPivot()
    local k=C.sizesFor(kind)[m:GetAttribute("EggSize")][3]
    if not designs[id] then k*=(1+(tier-1)*.056)*.93 end
    local luck=m:GetAttribute("LuckBoost") or 1
    local size=measure(designKey(id,maw))
    local s={artTop=size[1]*k,artReach=size[2]*k,id=id,design=designs[id],model=model,origin=origin,k=k,seed=origin.Z*.37,luck=luck,born=os.clock(),
        tint=H(C.Colors[tier]),power=math.clamp(tier/12+C.luckStep(luck)*.055,.16,1),
        rocks={},motion={},gems={},shell={},beams={},emitters={},next=0,hp=ratio,target=ratio}
    model:ScaleTo(k)
    model:PivotTo(origin)
    if id==9 then
        local heart=model.Heart
        if maw then
            local jaw={shell=heart.Heart,home=origin:ToObjectSpace(heart.Heart.CFrame),
                face=origin,rows={},tongue={},yaw=0,start=-10,ready=0,armed=true}
            for _,label in {"Mouth","UpperFangs","LowerFangs"} do
                local part=heart[label]
                table.insert(jaw.rows,{part=part,size=part.Size,skin=label=="Mouth",pos=origin:PointToObjectSpace(part.Position)})
            end
            for i=1,3 do
                local part=heart["Tongue"..i]
                jaw.tongue[i]={part=part,size=part.Size}
            end
            s.jaw=jaw
        else
            s.reach={shell=heart.Heart,home=origin:ToObjectSpace(heart.Heart.CFrame),
                target=V(0,3,8),sign=1,yaw=0,armed=true,start=-10,ready=0}
        end
        local rng=Random.new()
        s.eyes={parts={},rng=rng,look=Vector2.zero,nextLook=0,blink=os.clock()+rng:NextNumber(.4,3.8)}
        for i=1,maw and 1 or 2 do
            local center=maw and CF(0,5.24*k,1.36*k) or CF(0,4.13*k,(i==1 and 1.59 or -1.59)*k)*A(0,(i-1)*pi,0)
            local pivot=origin*center
            local globe,top=heart["Eye"..i],heart["Upper"..i]
            s.eyes.parts[i]={center=center,globe=globe,top=top,bottom=heart["Lower"..i],
                offset=pivot:ToObjectSpace(globe.CFrame),lid=(pivot*A(-.61,0,0)):ToObjectSpace(top.CFrame)}
        end
    end
    for _,g in model:GetChildren() do
        if g:IsA("Model") then
            for _,p in g:GetChildren() do record(s,g,p) end
        end
    end
    if id==17 and not cutting then cutting=true task.defer(cut) end
    for _,v in model.Aura:GetDescendants() do
        if v:IsA("Beam") then
            table.insert(s.beams,{v,v.Color.Keypoints[1].Value,v.Brightness,v.Attachment0.Position,v.Attachment1.Position})
        elseif v:IsA("PointLight") then
            s.light=v
            s.lightColor=v.Color
        end
    end
    if s.design and s.design.bob then s.home=origin:ToObjectSpace(model.Heart:GetPivot()) end
    effects(s)
    model.Parent=workspace
    return s
end

local function crumble(s,t,kick)
    kick=kick or 0
    for _,r in s.rocks do
        local a=smooth(((1-s.hp)*1.32-r.order)/(#s.rocks==1 and 1.24 or .39))
        if a~=r.last or kick~=s.lastKick then
            r.last=a
            local v=r.part
            v.Transparency=a
            local off=r.dir*(.83*a)+V(0,.27*sin(pi*a)-1.4*a*a,0)
            local jolt=kick*(1-a)
            off+=(r.dir*.21+V(0,-.17,0))*jolt
            v.CFrame=s.origin*(r.base+off*s.k)*A(a*.4+jolt*.037,0,-r.dir.X*(a*.52+jolt*.085))
        end
        if r.lava then
            r.lava.Color3=H("ff5010"):Lerp(H("ffdf47"),.5+.5*sin(t*3+r.order*9))
            r.lava.Transparency=a+(1-a)*(.18+.15*sin(t*4+r.order*7))
        end
    end
    s.lastKick=kick
end

local function animate(s,t)
    local k=s.k
    for _,q in s.motion do
        local cf=q.cf
        local wave=t+q.phase
        if q.axis then
            -- Turning parts follow the bobbing shell.
            cf=(cf+(s.lift or Vector3.zero))*CFrame.fromAxisAngle(q.axis,q.side*t*(s.design.spin or .4))
        elseif q.root then
            local sway=.092*sin(1.47*t+q.phase)+.032*sin(2.42*t+q.phase*.67)
            local curl=.105*cos(1.23*t+q.phase)+.036*sin(wave*2.1)
            cf=grasp(s,q,A(.064*sin(wave*1.54),curl,q.side*sway))
        elseif q.kind=="Monarch" then
            local beat=sin(21*t+q.phase)
            local offset=V(q.side*.84*sin(wave*1.33),.47*cos(wave*2.35)+beat*.045,.62*sin(wave*1.9))
            cf=(cf+offset*k)*A(.16*sin(2*wave),.5*cos(wave*1.33),.24*beat+.25*sin(wave))
        elseif q.kind=="Feather" and s.design and s.design.wings then
            local beat=sin(2.85*t)+.18*sin(5.7*t+.55)
            local pivot=CF(-q.side*1.75*k,0,0)
            cf=cf*pivot*A(.08*beat,q.side*.11*cos(2.85*t),q.side*.14*beat)*pivot:Inverse()+V(0,.14*k*beat,0)
        elseif q.kind=="Feather" then
            local beat=sin(2.85*t)+.18*sin(5.7*t+.55)
            local pivot=CF(0,-.52*k,-.22*k)
            cf=cf*pivot*A(.48*beat,.075*cos(2.85*t),.05*cos(t*1.45))*pivot:Inverse()+V(0,.14*k*beat,0)
        else
            local h=q.part.Size.Y*(q.kind=="Ivy" and .47 or -.41)
            cf=cf*CF(0,h,0)*A(.048*sin(wave*1.5),0,.068*sin(wave*1.8))*CF(0,-h,0)
        end
        q.part.CFrame=s.origin*cf
    end
end

local function shine(s,t)
    local phase=t*(.105+s.power*.065)
    local hue=s.tint:Lerp(Color3.fromHSV(phase%1,.68,1),.43+.4*s.power)
    local gleam=Color3.fromHSV((phase+.23)%1,.53,1)
    if s.model.Name=="Maw" then hue,gleam=H("ffdad4"),H("ff3040")
    elseif s.design then hue,gleam=H(s.design.hue),H(s.design.gleam) end
    local pulse=.5+.5*sin(t*2.8)
    for _,q in s.shell do q[1].Color=q[2]:Lerp(hue,.13+.18*pulse) end
    for _,q in s.gems do
        local u=.5+.5*sin(t*3+q[3])
        q[1].Color=q[2]:Lerp(gleam,.08+u^4*.5)
    end
    if s.light then
        s.light.Color=s.lightColor:Lerp(hue,.17+.18*pulse)
        s.light.Brightness=1.48+pulse*.78+(s.id==25 and .32*sin(t*13) or 0)
    end
    if s.storm then return end
    local gradient=ColorSequence.new(hue,gleam)
    local sweep=(t*(.33+.13*s.power))%1
    local offset=(sweep-.5)*3.9
    local radius=s.k*(s.id==25 and 1.84 or 2)*math.sqrt(1-(offset/2.42)^2)
    local cf=CF(s.focus)*A(0,0,.33)*CF(0,offset*s.k,0)
    local b=s.sheen
    b.Attachment0.CFrame=cf*CF(-radius,0,0)*A(0,-pi/2,0)
    b.Attachment1.CFrame=cf*CF(radius,0,0)*A(0,pi/2,0)
    b.CurveSize0=radius*1.35
    b.CurveSize1=b.CurveSize0
    b.Transparency=NumberSequence.new(1-(.34+.42*s.power)*sin(sweep*pi)^2)
    b.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,hue),ColorSequenceKeypoint.new(.45,gleam),ColorSequenceKeypoint.new(.65,H("fffce8")),ColorSequenceKeypoint.new(1,hue)})
    for i,q in s.beams do
        local b=q[1]
        local glint=b.Name=="Still 30" or b.Name=="Still 41"
        b.Brightness=q[3]*(.66+.36*sin(t*3.1+i*.7))
        if glint then b.Color=gradient end
        if b.Name=="Nugget" then b.Enabled=s.hp>.96 end
        if b.Name=="Mirage" then
            b.Attachment1.Position=q[5]+V(.14*sin(1.7*t+i),.43*sin(2*t+i),0)*s.k
        end
        if b.Name=="Still 32" or b.Name=="Still 55" then
            local offset=V(0,.19*s.k*sin(t*1.6),0)
            b.Attachment0.Position=q[4]+offset
            b.Attachment1.Position=q[5]+offset
            b.Color=gradient
        end
    end
end

function Ore.step(s,m,now,d,reduced)
    if now+.001<s.next then return end
    local near=d<(mobile and 60 or 86)
    local active=near and not reduced
    local dt=math.min(.15,now-(s.last or now))
    s.last=now
    s.next=now+(near and (mobile and 1/30 or 1/60) or .18)
    if s.home and reduced and near then s.next=now+.083 end
    local frame=m:GetPivot()
    if frame~=s.origin then
        s.origin=frame
        s.model:PivotTo(frame)
    end
    local t=now+s.seed
    if active~=s.active then
        s.active=active
        if not s.storm then
            s.sheen.Enabled=active
            for _,e in s.emitters do e.Enabled=active end
        end
        for _,q in s.beams do q[1].Enabled=active end
        if s.light then s.light.Enabled=active end
    end
    if s.storm then storm(s,active and insideCursed(s,m),now) end
    if s.reach and (active or s.eyes.awake) then
        stalk(s,now,dt,active)
        if not active then animate(s,t) end
    end
    if s.jaw then bite(s,now,dt,active) end
    if s.eyes then watch(s,os.clock(),active) end
    if s.lucky then s.lucky(now,active,now-s.born) end
    if s.id==17 and s.target<1 and pieces and #s.rocks==1 then
        local v=s.rocks[1].part
        table.clear(s.rocks)
        record(s,v.Parent,v)
        s.damage=nil
    end
    if active and s.target<(s.previous or s.hp) then s.hit=now end
    s.previous=s.target
    local kick=0
    if s.hit and active and now-s.hit<.19 then
        local u=(now-s.hit)/.19
        kick=sin(.35+u*6)*(1-u)^2*1.42
    end
    if s.home and near then
        local pose=s.home*CF(0,s.k*(.083*sin(t*2.2)-.31*kick),0)*A(0,.056*sin(t*1.6),.028*sin(2*t)+.145*kick)
        s.model.Heart:PivotTo(frame*pose)
        s.focus=pose.Position
        s.lift=pose.Position-s.home.Position
        if reduced then animate(s,t) end
    end
    if s.hp~=s.target then
        s.hp+=(s.target-s.hp)*(1-math.exp(-11*dt))
        if math.abs(s.hp-s.target)<.001 then s.hp=s.target end
    end
    if s.damage~=s.hp or kick~=s.lastKick or (active and s.id==25 and now>=(s.shineAt or 0)) then
        s.damage=s.hp
        crumble(s,t,kick)
    end
    if not active then return end
    animate(s,t)
    if now>=(s.shineAt or 0) then
        s.shineAt=now+(mobile and .1 or .05)
        shine(s,t)
    end
end

-- The server may destroy a one-hit deposit before the final HP change replicates.
function Ore.release(s)
    if s.storm then storm(s,false,0) end
    if not s.active then s.model:Destroy() return end
    s.model.Heart:Destroy()
    for _,e in s.emitters do e.Enabled=false end
    s.sheen.Enabled=false
    local start=os.clock()
    task.spawn(function()
        local remaining=s.hp
        repeat
            local u=math.min(1,(os.clock()-start)/.32)
            s.hp=remaining*(1-smooth(u))
            crumble(s,start)
            for _,g in s.model:GetChildren() do
                if g:IsA("Model") and g.Name~="Mossy" and g.Name~="Geo" then
                    for _,v in g:GetChildren() do v.LocalTransparencyModifier=smooth(u) end
                end
            end
            for _,q in s.beams do q[1].Brightness=q[3]*(1-u) end
            if u>=1 then break end
            task.wait()
        until not s.model.Parent
        s.model:Destroy()
    end)
end
return Ore
