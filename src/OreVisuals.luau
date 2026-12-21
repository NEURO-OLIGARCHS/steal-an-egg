-- Local presentation only. The fossil, its hit targets and its HP stay server-owned.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local FX=require(R.HatchFX)
local V,CF,A,H=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local sin,cos,pi=math.sin,math.cos,math.pi
local mobile=game:GetService("UserInputService").TouchEnabled
local Ore={}
local names={[10]="CinderCrown",[17]="PolarisGeode"}
local templates={}
for id,name in names do templates[id]=script:WaitForChild(name) end
local function smooth(x)
    x=math.clamp(x,0,1)
    return x*x*(3-2*x)
end
local designs=require(R.Content.EggVisuals).designs
local pending={}
local busy=false
function Ore.has(id) return templates[id]~=nil or designs[id]~=nil end

-- Never yield in Motion's update loop. Retain the drillable server art if
-- EditableMesh allocation fails, and avoid retrying every rendered frame.
function Ore.ready(id)
    if templates[id] then return true end
    local design=designs[id]
    if design and not busy and not pending[id] then
        pending[id]=true
        busy=true
        task.defer(function()
            local ok,result=pcall(function()
                return require(R.Content[design.module])(design.name)
            end)
            busy=false
            if not ok and id==2 then templates[id]=script.JadeBloom end
            if ok then templates[id]=result else warn("Egg mesh unavailable",id,result) end
        end)
    end
    return false
end

-- Give the original lift, stretch and shatter sequence a shell in its usual local space.
function Ore.shell(id)
    local template=templates[id]
    if not template then return end
    local egg=template.Heart:Clone()
    egg.Name="Egg"
    egg:ScaleTo(egg:GetScale()*4/egg:GetExtentsSize().Y)
    egg:PivotTo(egg:GetPivot().Rotation)
    for _,v in egg:GetChildren() do v.Name="Scale" end
    return egg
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
local function effects(s)
    local k,host=s.k,s.model.Aura
    local function add(...)
        local e=particles(host,...)
        table.insert(s.emitters,e)
        return e
    end
    local style=s.design and s.design.particles
    for _,side in {-1,1} do
        if s.id==10 then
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
            local stars=add(V(2.35*side,1.15,.85)*k,"rbxassetid://14960943986",8,.56*k,2.5*k,"92ffff","df8aff")
            stars.Lifetime=NumberRange.new(1.6,2.5)
            stars.RotSpeed=NumberRange.new(-95,95)
        end
    end
    -- A narrow curved reflection travels across the shell, never across its pedestal.
    local pos=host.CFrame:PointToObjectSpace(s.model.Heart:GetPivot().Position)
    local sheen=Instance.new("Beam")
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
        if s.id==10 and p.Size.Y>2*s.k then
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
    elseif name=="Heart" then
        table.insert(s.shell,{p,p.Color})
    elseif name=="Monarch" or name=="Lotus" or name=="Ivy" or name=="Feather" then
        table.insert(s.motion,{part=p,cf=cf,side=side,phase=phase,kind=name})
    elseif name=="Ice" then
        table.insert(s.gems,{p,p.Color,phase})
    end
end

function Ore.attach(m,ratio)
    local id=m:GetAttribute("Kind")
    local tier=C.Rocks[id][2]
    local model=templates[id]:Clone()
    local origin=m:GetPivot()
    local k=C.sizesFor(id)[m:GetAttribute("EggSize")][3]
    if not designs[id] then k*=(1+(tier-1)*.056)*.93 end
    local luck=m:GetAttribute("LuckBoost") or 1
    local s={id=id,design=designs[id],model=model,origin=origin,k=k,seed=origin.Z*.37,luck=luck,born=os.clock(),
        tint=H(C.Colors[tier]),power=math.clamp(tier/12+C.luckStep(luck)*.055,.16,1),
        rocks={},motion={},gems={},shell={},beams={},emitters={},next=0,hp=ratio,target=ratio}
    model:ScaleTo(k)
    model:PivotTo(origin)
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

local function crumble(s,t)
    for _,r in s.rocks do
        local a=smooth(((1-s.hp)*1.32-r.order)/(#s.rocks==1 and 1.24 or .39))
        if a~=r.last then
            r.last=a
            local v=r.part
            v.Transparency=a
            local off=r.dir*(.83*a)+V(0,.27*sin(pi*a)-1.4*a*a,0)
            v.CFrame=s.origin*(r.base+off*s.k)*A(a*.4,0,-r.dir.X*a*.52)
        end
        if r.lava then
            r.lava.Color3=H("ff5010"):Lerp(H("ffdf47"),.5+.5*sin(t*3+r.order*9))
            r.lava.Transparency=a+(1-a)*(.18+.15*sin(t*4+r.order*7))
        end
    end
end

local function animate(s,t)
    local k=s.k
    for _,q in s.motion do
        local cf=q.cf
        local wave=t+q.phase
        if q.kind=="Monarch" then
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
    if s.design then hue,gleam=H(s.design.hue),H(s.design.gleam) end
    local pulse=.5+.5*sin(t*2.8)
    for _,q in s.shell do q[1].Color=q[2]:Lerp(hue,.13+.18*pulse) end
    for _,q in s.gems do
        local u=.5+.5*sin(t*3+q[3])
        q[1].Color=q[2]:Lerp(gleam,.08+u^4*.5)
    end
    if s.light then
        s.light.Color=s.lightColor:Lerp(hue,.17+.18*pulse)
        s.light.Brightness=1.48+pulse*.78+(s.id==10 and .32*sin(t*13) or 0)
    end
    local gradient=ColorSequence.new(hue,gleam)
    local sweep=(t*(.33+.13*s.power))%1
    local offset=(sweep-.5)*3.9
    local radius=s.k*(s.id==10 and 1.84 or 2)*math.sqrt(1-(offset/2.42)^2)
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
        s.sheen.Enabled=active
        for _,e in s.emitters do e.Enabled=active end
        for _,q in s.beams do q[1].Enabled=active end
        if s.light then s.light.Enabled=active end
    end
    if s.lucky then s.lucky(now,active,now-s.born) end
    if s.id==17 and s.target<1 and pieces and #s.rocks==1 then
        local v=s.rocks[1].part
        table.clear(s.rocks)
        record(s,v.Parent,v)
        s.damage=nil
    end
    if s.home and near then
        if s.target<(s.previous or s.hp) then s.hit=now end
        s.previous=s.target
        local u=math.min(1,(now-(s.hit or -1))/.26)
        local kick=sin(pi*u)*(1-u)
        local pose=s.home*CF(0,s.k*(.083*sin(t*2.2)-.35*kick),0)*A(0,.056*sin(t*1.6),.028*sin(2*t)+.18*kick)
        s.model.Heart:PivotTo(frame*pose)
        s.focus=pose.Position
        if reduced then animate(s,t) end
    end
    if s.hp~=s.target then
        s.hp+=(s.target-s.hp)*(1-math.exp(-11*dt))
        if math.abs(s.hp-s.target)<.001 then s.hp=s.target end
    end
    if s.damage~=s.hp or (active and s.id==10 and now>=(s.shineAt or 0)) then
        s.damage=s.hp
        crumble(s,t)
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
