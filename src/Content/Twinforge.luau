local R=game.ReplicatedStorage
local C=require(R.Balance)
local rock=R.Library["Rock 1"]["Rock 1"]
local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos=math.sin,math.cos
local G={}
local rigs={}
local colors={"29252d","413c40","373338","211f25","51484a"}
function G.attach(m)
    local model=Instance.new("Model")
    model.Name="Sculpt"
    local rng=Random.new(458)
    local rig={phase=0,attack=0,lean=0}
    local function joint(name)
        local j=Instance.new("Model")
        j.Name=name
        j.WorldPivot=CF()
        j.Parent=model
        rig[name]=j
        return j
    end
    local function shard(j,x,y,z,w,h,d,r,color,shape)
        local p=shape and Instance.new("Part") or rock:Clone()
        if shape then p.Shape=Enum.PartType.Ball else
            p:ClearAllChildren()
            p.TextureID=""
            p.PivotOffset=CF()
        end
        p.Name=color and "Magma" or "Basalt"
        p.Anchored=true
        p.CanQuery=false
        p.CanCollide=false
        p.CanTouch=false
        p.CastShadow=not color
        p.Material=color and Enum.Material.Neon or Enum.Material.Slate
        p.Color=Color3.fromHex(color or colors[rng:NextInteger(1,#colors)])
        p.Size=V(w,h,d)
        p.CFrame=CF(x,y,z)*A(shape and 0 or rng:NextNumber(-.16,.16),shape and 0 or rng:NextNumber(-.22,.22),r or 0)
        p.Parent=j
        return p
    end
    local function lava(j,x,y,z,w,h,d,r)
        local p=shard(j,x,y,z,w,h,d,r,"ff3014",true)
        if w>2 then
            p.Size*=V(.88,.96,.85)
            p.Material=Enum.Material.SmoothPlastic
            p.Color=Color3.fromHex("991526")
        end
        return p
    end
    local chest=joint("Chest")
    local core=lava(chest,0,3.8,0,8.9,5.9,4.7)
    local light=Instance.new("PointLight",core)
    light.Color=Color3.fromHex("ff420e")
    light.Range=9
    rig.light=light
    lava(chest,0,1,0,5.1,5,3.65)
    shard(chest,0,3.5,2.38,1.15,2.4,.62,.1)
    shard(chest,0,4.6,-2,2,4,1.3,0)
    for s=-1,1,2 do
        local k=tostring(s)
        shard(chest,2.24*s,3.56,1.63,3.95,2.85,2.05,.14*s)
        shard(chest,2.5*s,5.33,1.07,4.15,1.49,2.45,.31*s)
        shard(chest,2.15*s,4,-1.4,4.1,4.85,2.44,-.23*s)
        shard(chest,1.53*s,-.6,0,3.24,2.19,3.94,.37*s)
        for i=0,2 do
            shard(chest,s*(.83+.14*i),.03+i*.93,1.62,1.66,1.1,1,-.28*s)
            shard(chest,s*(2.15+.36*i),.44+i*1.04,-.2,1.46,1.56,3.23,-.52*s)
        end
        local head=joint("Head"..k)
        lava(head,0,1.32,0,2.54,2.85,2.61)
        shard(head,0,1.66,-.49,2.99,3.19,2.44,.09*s)
        shard(head,0,2.42,.58,2.56,1.79,1.69,-.18*s)
        shard(head,0,1.68,1.27,.64,1.28,.8,.06*s)
        shard(head,0,.47,1.01,2.04,.98,1.45,.03*s)
        for b=-1,1,2 do
            shard(head,b*1.1,1.48,.3,.85,1.94,1.99,-b*.17)
            shard(head,b*.79,1.05,1.12,1.07,.75,.93,b*.36)
            shard(head,b*.71,2.02,1.22,1.46,.65,.95,b*.34)
            shard(head,b*.66,1.63,1.49,.95,.47,.44,b*.32,"ff3806",true)
            shard(head,b*.66,1.64,1.69,.55,.23,.13,b*.32,"ffe081",true).Name="Eye"
            shard(head,b*.36,.76,1.61,.62,.41,.42,b*.09)
        end
        local arm=joint("Arm"..k)
        lava(arm,.49*s,-1.27,0,3.35,5.41,3.32,s*.32)
        shard(arm,0,.15,0,3.9,3.92,4.07,.22*s)
        shard(arm,.77*s,1.48,-.4,1.6,2.46,1.91,-.51*s)
        shard(arm,1.21*s,-2,.53,2.58,3.23,2.97,.28*s)
        shard(arm,.45*s,-2.61,-.94,2.2,3.28,1.8,.22*s)
        local fist=joint("Fist"..k)
        lava(fist,.43*s,-1.64,0,3.01,4.92,3.21,.2*s)
        shard(fist,.72*s,-1.45,.75,2.96,3.66,2.35,.27*s)
        shard(fist,.41*s,-1.58,-.94,2.84,3.83,1.89,.1*s)
        shard(fist,.92*s,-3.69,.02,2.61,2.49,2.82,-.12*s)
        for i=-1,1 do
            shard(fist,.89*s,-4.88+.2*math.abs(i),i*.85,1.53,1.69,.94,-.24*s)
        end
        shard(fist,-.19*s,-4,1.03,1.15,1.73,1.12,-.55*s)
        local leg=joint("Thigh"..k)
        lava(leg,0,-1.79,0,3.4,5.85,3.78)
        shard(leg,0,-1.88,.89,3.34,4.13,2.52,-.13*s)
        shard(leg,.35*s,-1.63,-1,3.56,4.41,2.34,.14*s)
        local shin=joint("Shin"..k)
        lava(shin,0,2.89,0,3.27,5.7,3.52)
        shard(shin,0,4.46,1,3.37,2.17,2.34,.06*s)
        shard(shin,0,2.46,.78,3.08,3.41,2.41,.2*s)
        shard(shin,0,2.76,-.88,3.79,4.32,2.43,-.11*s)
        shard(shin,0,1.08,.43,3.86,2.14,4.17,0)
        for i=-1,1 do shard(shin,i*1.18,.69,2.02,1.32,1.34,2.07,0) end
    end
    -- Keep the original stone layout deterministic. All relief follows existing joints.
    local function plate(j,x,y,z,w,h,d,r)
        local p=shard(j,x,y,z,w,h,d,r)
        p.CastShadow=false
        return p
    end
    local function seam(j,a,b,width,color)
        width*=.52
        local p=shard(j,0,0,0,width,width,(b-a).Magnitude+width*.48,0,color or "ff3310",true)
        p.Name="Fissure"
        p.CFrame=CFrame.lookAt((a+b)*.5,b)
        return p
    end
    -- Hot facets inside a split obsidian breastplate.
    local heart=plate(chest,0,4.35,2.38,1.6,1.83,.77,.78)
    heart.Color=Color3.fromHex("19151f")
    lava(chest,0,4.35,2.73,.53,.83,.33,.79)
    rig.ember=seam(chest,V(-.18,4.56,2.91),V(.18,4.14,2.91),.22,"ffdc66")
    for i=0,3 do
        plate(chest,0,2.13+i*1.17,-2.36,.98,1.22,1.06,0)
    end
    for s=-1,1,2 do
        local k=tostring(s)
        local head,arm,fist=rig["Head"..k],rig["Arm"..k],rig["Fist"..k]
        local thigh,shin=rig["Thigh"..k],rig["Shin"..k]
        -- Offset crests and split jaws distinguish the two faces at a distance.
        plate(head,.38*s,2.96,-.12,1.13,s==1 and 1.67 or 1.18,1.68,-s*.43)
        plate(head,-.54*s,2.94,-.22,.84,1.05,1.35,s*.14)
        plate(head,0,2.37,1.38,.73,.85,.67,.68)
        seam(head,V(0,2.66,1.68),V(.16*s,2.34,1.73),.087)
        seam(head,V(-.82,.91,1.65),V(.82,.91,1.65),.11,"ff4216")
        for b=-1,1,2 do
            plate(head,.83*b,1.96,1.62,1.15,.27,.39,b*.33).Color=Color3.fromHex("18141c")
            plate(head,.83*b,.65,1.46,.48,.86,.61,-b*.28)
            plate(head,.49*b,.29,1.48,.65,.59,.65,b*.32)
            seam(head,V(.84*b,1.37,1.65),V(1.19*b,1.18,1.44),.085)
        end
        plate(chest,1.53*s,3.98,2.38,2.09,1.16,.79,s*.3)
        plate(chest,2.98*s,3.29,2.15,1.99,1.55,.97,s*.42)
        local fork=V(1.94*s,3.45,2.61)
        seam(chest,V(.45*s,3.92,2.69),fork,.15)
        seam(chest,fork,V(3.49*s,4.16,2.39),.11)
        seam(chest,fork,V(2.26*s,2.83,2.44),.089)
        plate(chest,2.53*s,4.83,-2.15,2.66,2.48,1.34,s*.46)
        plate(chest,1.76*s,2.82,-2.16,2.12,1.87,1.06,-s*.43)
        seam(chest,V(.47*s,4.16,-2.57),V(2.87*s,3.65,-2.55),.14)
        -- Swept shoulder ridges, elbow guards and individually capped fingers.
        plate(arm,1.62*s,.99,-.67,1.16,2.58,1.56,-s*.76)
        plate(arm,.29*s,.45,1.55,2.78,2.24,1.33,s*.42)
        plate(arm,1.53*s,-.86,1.11,1.63,1.75,1.42,s*.18)
        seam(arm,V(-.77*s,-.93,1.72),V(1.38*s,-.44,2.01),.16)
        plate(fist,1.39*s,-.38,-1.16,1.63,2.42,1.81,s*.57)
        plate(fist,1.37*s,-2.43,1.27,1.87,2.07,1.22,s*.45)
        seam(fist,V(-.13*s,-2.72,1.41),V(1.78*s,-1.58,1.94),.13)
        for i=-1,1 do
            plate(fist,1.69*s,-4.24+.19*math.abs(i),i*.85,.96,1.17,.92,-.27*s)
            plate(fist,.55*s,-5.43+.21*math.abs(i),i*.85,1.19,.87,.79,-.55*s)
        end
        plate(thigh,1.11*s,-1.59,1.56,1.79,3.02,1.53,-s*.24)
        plate(shin,0,4.53,1.97,2.18,1.77,1.09,.73)
        plate(shin,.83*s,2.71,1.63,1.59,2.36,1.03,-.21*s)
        seam(shin,V(-1.28*s,4.09,1.92),V(0,3.53,2.22),.15)
        seam(shin,V(0,3.53,2.22),V(1.39*s,4.05,1.89),.12)
    end
    -- Short, tapering faults stay on one articulated segment at a time.
    for s=-1,1,2 do
        local k=tostring(s)
        local function fault(j,a,b,c,d)
            local function segment(u,v,w,tint)
                seam(j,u*V(s,1,1),v*V(s,1,1),w,tint)
            end
            segment(a,b,.148,"ff2912")
            segment(b,c,.114,"ff6418")
            if d then segment(b,d,.081,"ff2011") end
        end
        local head,arm,fist=rig["Head"..k],rig["Arm"..k],rig["Fist"..k]
        local thigh,shin=rig["Thigh"..k],rig["Shin"..k]
        fault(head,V(.15,2.38,1.7),V(.73,2.61,1.39),V(.93,2.41,1.18),V(.64,2.93,1.01))
        fault(head,V(.05,2.49,-1.55),V(.51,1.93,-1.69),V(1.23,1.7,-1.11))
        fault(chest,V(.32,4.76,2.39),V(1.82,4.67,2.26),V(3.57,5.27,2.15),V(2.42,5.57,2.21))
        fault(chest,V(.01,2.42,2),V(.87,1.52,2.09),V(1.63,1.85,1.91),V(.55,.53,2.1))
        fault(chest,V(.55,.53,2.1),V(1.87,.22,1.95),V(2.68,.78,1.31))
        fault(chest,V(.24,1.49,-2.36),V(1.29,1.97,-2.38),V(2.65,2.26,-2.46),V(1.54,1.03,-1.81))
        fault(chest,V(2.87,3.65,-2.55),V(3.44,4.33,-2.53),V(3.77,5.78,-1.58))
        fault(arm,V(.32,1.72,1.24),V(1.39,.77,1.95),V(1.38,-.44,2.01),V(2.05,.81,.62))
        fault(arm,V(1.31,-.58,-1.31),V(.47,-1.59,-1.86),V(.81,-2.94,-1.78))
        fault(arm,V(.21,-1.43,1.62),V(1.01,-2.34,1.94),V(2.12,-2.72,1.51))
        fault(fist,V(1.78,-1.58,1.94),V(2.15,-1.17,.77),V(1.89,-1.59,-.76),V(2.14,-.38,.42))
        fault(fist,V(-.63,-1.51,-1.58),V(.67,-2.05,-1.91),V(1.23,-3.18,-1.31))
        fault(fist,V(-.14,-3.62,1.41),V(.81,-4.18,1.35),V(1.79,-3.96,1.15),V(.94,-5.22,1.23))
        fault(thigh,V(-1.17,-1.39,1.68),V(.33,-2.08,2.16),V(1.24,-3.19,1.92),V(.93,-.95,2.29))
        fault(thigh,V(-.86,-2.24,-1.83),V(.62,-1.82,-2.19),V(1.71,-.92,-1.74))
        fault(shin,V(0,3.53,2.22),V(-.38,2.14,1.99),V(.51,1.68,2.35))
        fault(shin,V(.06,4.32,-1.73),V(.84,3.16,-2.02),V(.51,1.28,-1.77),V(1.73,2.63,-1.38))
        fault(shin,V(-1.54,1.14,2.52),V(-.61,1.26,2.39),V(.64,1.25,2.44),V(-.6,.59,2.97))
    end
    rigs[m]=rig
    model.Destroying:Once(function() rigs[m]=nil end)
    model.Parent=m
end

function G.update(m,cf,state,dt,t,weight,printStep)
    local r=rigs[m]
    if not r then return end
    local pos=cf.Position
    local root=CF(pos.X,C.floorY(pos.Z),pos.Z)*cf.Rotation
    local chase=state=="Chase" or state=="Return"
    if state~=r.state then r.state=state r.start=t end
    local age=t-r.start
    local old=r.phase
    local rate=chase and 11 or 4.65
    r.phase+=dt*rate*weight
    local a=r.phase
    local swing=sin(a)*weight
    local hit=state=="Attack" and math.sin(math.pi*math.min(1,age/.54))^2 or 0
    local wind=state=="Alert" and 1 or 0
    r.lean+=(wind-r.lean)*(1-math.exp(-9*dt))
    local breath=sin(t*2.15)
    local body=root*CF(.28*swing,9.12+.11*breath-.28*swing*swing-.94*hit,0)
        *A(.08+.45*hit-.2*r.lean,.12*swing,-.045*swing)
    r.Chest:PivotTo(body)
    r.ember.Color=Color3.fromRGB(255,185+34*breath+35*hit,79+49*hit)
    r.light.Brightness=1.6+.47*breath+hit*3
    for s=-1,1,2 do
        local k=tostring(s)
        local scan=s==1 and sin(t*1.21)+.36*sin(t*2.1) or sin(t*.82+2)+.32*sin(t*1.73)
        local yaw=s*.24+scan*.51
        if chase or state=="Attack" then yaw=s==1 and .18*scan or -.06-.12*swing end
        local key="yaw"..k
        r[key]=(r[key] or yaw)+(yaw-(r[key] or yaw))*(1-math.exp(-6*dt))
        local nod=.13*sin(t*(1.71+s*.43)+s)-.26*hit
        r["Head"..k]:PivotTo(body*CF(1.86*s,6,1.02)*A(nod,r[key],s*.06))
        local arm=body*CF(5*s,4.76,0)*A(.39*s*swing-1.95*r.lean-1.53*hit,.12*s*hit,s*(.12+.26*r.lean))
        r["Arm"..k]:PivotTo(arm)
        r["Fist"..k]:PivotTo(arm*CF(1.17*s,-3.81,0)*A(-.23-.13*s*swing-.44*r.lean,0,0))
        local lift=math.max(0,s*cos(a))*weight
        local foot=root*CF(2.15*s,0,s*swing*(chase and 2.15 or 1.38))
        local z=foot.Position.Z
        local y=C.floorY(z)
        foot=CF(foot.Position.X,y+lift*(chase and 1.45 or .87),z)
            *A(math.atan((C.floorY(z-1)-C.floorY(z+1))*.5),0,0)*root.Rotation
        r["Shin"..k]:PivotTo(foot*A(-.11*lift,0,0))
        local hip=body*CF(1.94*s,-.39,0)
        local knee=hip:PointToObjectSpace(foot:PointToWorldSpace(V(0,4.47,.56)))
        r["Thigh"..k]:PivotTo(hip*A(math.atan2(-knee.Z,-knee.Y),0,0))
        if printStep and weight>.5 and s*cos(old)>0 and s*cos(a)<=0 then printStep(foot,1.52) end
    end
end
return G
