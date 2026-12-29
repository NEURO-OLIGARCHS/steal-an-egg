-- Mutation looks. FX.color and FX.looks recolor bodies on both sides.
-- FX.dress adds particles, orbits, a ground seal and light on the client only.
local content=script.Parent
local run=game:GetService("RunService")
local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local hex=Color3.fromHex
local FX={reduced=false}

-- shade: body ramp from shadow through the main tone to the highlight. The original
-- brightness picks the spot, so markings survive while the pet reads as one color.
-- ramp: optional stops {brightness,color} for looks that need separate color blocks.
local looks={
    [2]={shade={"8a3c00","ffa000","ffe56a"},neon="fff2a0",material="SmoothPlastic",reflect=.06,light="ffc83a"},
    [3]={shade={"0a5fa0","22cdf0","c8f8ff"},neon="b8fbff",material="Glass",transparency=.16,reflect=.08,light="54faff"},
    [4]={shade={"8f1f58","ff62a3","ffcfe2"},neon="ffd0e4",material="SmoothPlastic",light="ff9cc6"},
    [5]={shade={"8a8a8a","e2e2e2","ffffff"},neon="ffffff",material="SmoothPlastic",rainbow=true,light="ffffff"},
    [6]={shade={"081a6e","0f5cf5","74caff"},neon="d6f7ff",material="SmoothPlastic",reflect=.05,light="7fc8ff"},
    [7]={shade={"220b09","a3210c","ffa42e"},neon="ffd34a",material="SmoothPlastic",light="ff7a22",flicker=true},
    [8]={shade={"07040f","2a1550","8a55ee"},neon="d59bff",material="SmoothPlastic",light="9a4dff"},
    [9]={shade={"3a34c4","9a92ff","ffedb0"},neon="fff3a0",material="SmoothPlastic",reflect=.06,light="fff0a0"},
    -- Void: nearly black violet. Only the lightest parts catch the cyan rim.
    [10]={shade={"030108","1b0a3c","7af2ff"},ramp={{0,"030108"},{.42,"12062a"},{.8,"2b1062"},{.92,"4c2ab4"},{1,"7af2ff"}},
        neon="7af2ff",material="SmoothPlastic",reflect=.1,light="6f4dff"},
    [12]={shade={"100921","54228c","e9acff"},ramp={{0,"080517"},{.35,"201036"},{.47,"482172"},{.5,"be59ff"},{.54,"311555"},{.76,"673399"},{.81,"e7afff"},{.85,"9142de"},{1,"f7d8ff"}},
        neon="e691ff",material="SmoothPlastic",light="9b42ee"},
    -- Christmas: evergreen shadows, red coat, snow on top. Narrow steps keep green and red from mixing into brown.
    [11]={shade={"0a4a2b","e02634","ffffff"},ramp={{0,"062f1d"},{.36,"0f6b3a"},{.48,"168a47"},{.55,"b01526"},{.85,"ee2c3d"},{.92,"fff0ec"},{1,"ffffff"}},
        neon="ffe08a",material="SmoothPlastic",reflect=.04,light="ffbe66"},
}
FX.looks=looks
for _,look in looks do
    for i,c in look.shade do look.shade[i]=hex(c) end
    for _,stop in look.ramp or {} do stop[2]=hex(stop[2]) end
    look.neon=hex(look.neon)
    look.light=hex(look.light)
    look.material=Enum.Material[look.material]
end
function FX.color(c,variant)
    local s,ramp=looks[variant].shade,looks[variant].ramp
    local t=(c.R*.3+c.G*.59+c.B*.11)^.7
    if ramp then
        for i=2,#ramp do
            local a,b=ramp[i-1],ramp[i]
            if t<=b[1] then return a[2]:Lerp(b[2],math.clamp((t-a[1])/(b[1]-a[1]),0,1)) end
        end
        return ramp[#ramp][2]
    end
    -- Most fur is light. Hold the main tone long and keep the highlight for near-white parts.
    return t<.55 and s[1]:Lerp(s[2],t/.55) or s[2]:Lerp(s[3],((t-.55)/.45)^1.8)
end
-- Vertex-colored pets: near-black eyes and outlines keep their color.
function FX.vertex(code,variant)
    local c=hex(code)
    if not looks[variant] or c.R+c.G+c.B<=.34 then return code end
    return FX.color(c,variant):ToHex()
end
if not run:IsClient() then return FX end

------------------------------------------------------------------ sprites
-- Original art from tools/Mutations/Bake.py. White sprites take the row color.
local art={
    Glint=73520285905010,SnowIce=75417119989299,FlakeIce=89027255295106,PetalPink=111453453051854,
    BlossomPink=136993110243124,GemAqua=122163857247320,Star=132517113169526,StarSun=138581695385337,
    CoinGold=128270030939665,MoonDusk=99538742093987,Puff=72386418035129,Ring=115026245303253,
    Sigil=133170132143617,FlameFire=119263203549929,FlameVoid=118476138626509,
    -- Built-in soft disc for light behind the body.
    Glow="rbxasset://textures/particles/explosion01_implosion_main.dds",
}

FX.art=art

------------------------------------------------------------------ layers
-- on: field (body box), foot (ground), ring (flat, locked), top, halo (flat, over the head),
-- core (body center) or well (sphere around the body, for inward rows).
-- still keeps one camera-facing sprite in place.
-- size, speed and accel are fractions of the pet's average width; rate is per second.
local white="ffffff"
local layers={
    [2]={
        {on="field",art="Glint",rate=7,life={.45,.9},size=.3,pulse=true,front=.5,color="fffbe0",glow=1,spin=40},
        {on="field",art="CoinGold",rate=3,life={.9,1.3},size=.12,speed={.9,1.4},spread=38,gravity=-1.9,spin=220,tumble=true},
        {on="foot",art="Glint",rate=5,life={1,1.7},size=.09,pulse=true,speed={.35,.7},color="ffd54a",glow=1},
    },
    [3]={
        {on="field",art="GemAqua",rate=3.2,life={1.1,1.8},size=.15,pulse=true,speed={.15,.4},spread=30,spin=50},
        {on="field",art="Glint",rate=8,life={.35,.7},size=.26,pulse=true,front=.5,color="eaffff",glow=1,spin=60},
        {on="foot",art="Glint",rate=5,life={1,1.7},size=.08,pulse=true,speed={.35,.7},color="8ff4ff",glow=1},
    },
    [4]={
        {on="top",art="PetalPink",rate=7,life={2,2.8},size=.115,speed={.15,.4},spread=80,gravity=-.24,wind=.16,spin=130,tumble=true},
        {on="field",art="BlossomPink",rate=1.8,life={1.2,1.9},size=.17,pulse=true,speed={.1,.3},spread=60,spin=60,front=.5},
        {on="foot",art="PetalPink",rate=2.5,life={1,1.6},size=.09,speed={.4,.8},spread=70,gravity=-.4,spin=170,tumble=true},
    },
    [5]={
        {on="field",art="Star",rate=2.2,life={.8,1.4},size=.13,pulse=true,speed={.4,.8},spread=60,spin=90,color="ff5470"},
        {on="field",art="Star",rate=2.2,life={.8,1.4},size=.13,pulse=true,speed={.4,.8},spread=60,spin=90,color="ffd23e"},
        {on="field",art="Star",rate=2.2,life={.8,1.4},size=.13,pulse=true,speed={.4,.8},spread=60,spin=90,color="55e86b"},
        {on="field",art="Star",rate=2.2,life={.8,1.4},size=.13,pulse=true,speed={.4,.8},spread=60,spin=90,color="4cb8ff"},
        {on="field",art="Glint",rate=6,life={.4,.8},size=.24,pulse=true,front=.5,color=white,glow=1,spin=50},
    },
    [6]={
        {on="field",art="SnowIce",rate=6,life={1.2,2},size=.27,pulse=true,speed={.05,.2},spread=70,gravity=-.12,spin=55,front=.55},
        {on="top",art="FlakeIce",rate=7,life={1.8,2.6},size=.13,speed={.1,.3},spread=80,gravity=-.26,wind=.08,spin=90},
        {on="foot",art="Puff",rate=4,life={1.5,2.3},size=.28,speed={.06,.16},spread=60,color="cfefff",fade=.72,behind=.2},
        {on="field",art="Glint",rate=3,life={.35,.7},size=.17,pulse=true,front=.5,color=white,glow=1},
    },
    [7]={
        {on="field",art="FlameFire",rate=18,life={.55,.85},size=.42,speed={.45,.8},behind=.55,glow=.1,lean=9},
        {on="field",art="FlameFire",rate=4,life={.45,.7},size=.2,speed={.4,.7},front=.45,glow=.35,lean=12},
        {on="field",art="Glint",rate=11,life={.7,1.3},size=.055,speed={.8,1.6},spread=25,wind=.2,gravity=.5,color="ffc04a",glow=1},
        {on="top",art="Puff",color="2b1410",rate=1.6,life={.9,1.3},size=.15,speed={.5,.8},spread=14,fade=.6,behind=.6,spin=40},
    },
    [8]={
        {on="field",art="FlameVoid",rate=22,life={.6,.95},size=.44,speed={.45,.85},behind=.55,glow=.1,lean=9},
        {on="field",art="FlameVoid",rate=3,life={.45,.7},size=.17,speed={.35,.6},front=.45,glow=.25,lean=12},
        {on="foot",art="Puff",color="2c1052",rate=6,life={1.2,1.9},size=.28,speed={.06,.2},spread=60,fade=.4,spin=35},
        {on="field",art="Glint",rate=6,life={.6,1.1},size=.08,pulse=true,speed={.4,.9},spread=40,color="e3b0ff",glow=1},
        {on="ring",art="Sigil",size=.98,color="a04dff",spin=26,fade=.15},
    },
    [9]={
        {on="field",art="StarSun",rate=4,life={.9,1.5},size=.15,pulse=true,speed={.25,.55},spread=50,spin=70,front=.4},
        {on="top",art="MoonDusk",rate=1.3,life={1.3,1.9},size=.15,pulse=true,speed={.15,.35},spread=60,spin=30},
        {on="field",art="Glint",rate=9,life={.4,.9},size=.24,pulse=true,front=.5,color="fffdf0",glow=1,spin=40},
        {on="foot",art="Glint",rate=6,life={1.2,2},size=.075,speed={.6,1.1},spread=8,color="ffe98a",glow=1},
        {on="ring",art="Sigil",size=1.05,color="ffd65c",spin=-20,fade=.05},
        {on="halo",art="Ring",size=.42,color="ffc928",spin=0,fade=0},
    },
    [10]={
        {on="core",art="Glow",still=true,size=1.3,color="1fc4ff",glow=1,fade=.42,behind=.8,spin=0},
        {on="well",art="Glint",rate=13,life={.75,1.05},size=.075,inward=true,speed={.8,.95},color="86f4ff",glow=1},
        {on="well",art="Glint",rate=8,life={.8,1.1},size=.1,inward=true,speed={.75,.9},color="a56bff",glow=1},
        {on="field",art="FlameVoid",rate=11,life={.65,1},size=.34,speed={.35,.7},behind=.55,glow=.1,lean=9},
        {on="foot",art="Puff",color="150830",rate=5,life={1.2,1.9},size=.27,speed={.05,.16},spread=60,fade=.35,spin=35},
        {on="ring",art="Ring",size=1.04,color="5ff0ff",spin=30,fade=.05},
        {on="ring",art="Ring",size=.84,color="7d3cff",spin=-45,fade=.3},
    },
    [12]={
        {on="field",art="Glint",rate=4,life={.7,1.3},size=.12,pulse=true,color="f1abff",glow=.85,spin=45},
        {on="foot",art="FlameVoid",rate=3,life={.8,1.25},size=.19,speed={.18,.49},color="9f45ff",fade=.4},
    },
    [11]={
        {on="top",art="FlakeIce",rate=7,life={1.8,2.6},size=.11,speed={.1,.3},spread=80,gravity=-.26,wind=.08,spin=90},
        {on="field",art="SnowIce",rate=3,life={1.2,2},size=.17,pulse=true,speed={.05,.2},spread=70,gravity=-.12,spin=55,front=.5},
        {on="field",art="Glint",rate=5,life={.4,.8},size=.2,pulse=true,front=.5,color="ffe9a8",glow=1,spin=40},
        {on="foot",art="Puff",rate=4,life={1.4,2.2},size=.24,speed={.05,.15},spread=60,color="ffffff",fade=.6,behind=.2},
        {on="halo",art="StarSun",still=true,size=.19,spin=0},
    },
}
local key,curve,colorKey=NumberSequenceKeypoint.new,NumberSequence.new,ColorSequenceKeypoint.new
local function emitter(host,row,s,depth)
    local flat=row.still or row.on=="ring" or row.on=="halo"
    local e=Instance.new("ParticleEmitter")
    e.Name=row.art
    local source=art[row.art]
    e.Texture=type(source)=="number" and "rbxassetid://"..source or source
    e.Color=ColorSequence.new(hex(row.color or white))
    e.LightInfluence=0
    e.LightEmission=row.glow or 0
    e.Brightness=1.3
    local size=row.size*s
    local fade=row.fade or 0
    if flat then
        -- Overlapping long lives keep one seal steadily visible while it turns.
        e.Shape=Enum.ParticleEmitterShape.Box
        e.EmissionDirection=Enum.NormalId.Top
        if row.still then
            e.ZOffset=(row.front or -(row.behind or 0))*depth
        else
            e.Orientation=Enum.ParticleOrientation.VelocityPerpendicular
        end
        e.LockedToPart=true
        e.Speed=NumberRange.new(.01)
        e.Lifetime=NumberRange.new(3)
        e.Rate=.5
        e.RotSpeed=NumberRange.new(row.spin)
        e.Size=curve(size)
        e.Transparency=curve({key(0,1),key(.333,fade),key(.667,fade),key(1,1)})
        e:SetAttribute("Flat",true)
        e.Parent=host
        return e
    end
    e.Rate=row.rate
    e.Lifetime=NumberRange.new(row.life[1],row.life[2])
    local speed=row.speed or {0,0}
    e.Speed=NumberRange.new(speed[1]*s,speed[2]*s)
    e.SpreadAngle=Vector2.new(row.spread or 10,row.spread or 10)
    e.EmissionDirection=Enum.NormalId.Top
    e.Acceleration=V((row.wind or 0)*s,(row.gravity or 0)*s,(row.wind or 0)*s*.4)
    e.ZOffset=(row.front or -(row.behind or 0))*depth
    if row.inward then
        -- Motes start on the sphere and fall into the body, growing as they come closer.
        e.Shape=Enum.ParticleEmitterShape.Sphere
        e.ShapeStyle=Enum.ParticleEmitterShapeStyle.Surface
        e.ShapeInOut=Enum.ParticleEmitterShapeInOut.Inward
        e.SpreadAngle=Vector2.new(4,4)
        e.Size=curve({key(0,0),key(.7,size,size*.25),key(1,size*.3)})
        e.Transparency=curve({key(0,1),key(.3,fade),key(1,fade)})
        e.Rotation=NumberRange.new(-12,12)
        e.Parent=host
        return e
    end
    if row.lean then
        e.FlipbookLayout=Enum.ParticleFlipbookLayout.Grid4x4
        e.FlipbookMode=Enum.ParticleFlipbookMode.OneShot
        e.Size=curve({key(0,size,size*.25),key(1,size*.8,size*.2)})
        e.Rotation=NumberRange.new(-row.lean,row.lean)
    else
        if row.pulse then
            e.Size=curve({key(0,0),key(.3,size,size*.25),key(.65,size*.85,size*.2),key(1,0)})
            e.Transparency=curve(fade)
        else
            e.Size=curve({key(0,size*.3),key(.18,size,size*.2),key(1,size*(fade>0 and 1.25 or .55))})
            e.Transparency=curve({key(0,fade>0 and 1 or 0),key(.2,fade),key(.7,fade),key(1,1)})
        end
        local spin=row.spin or 0
        e.RotSpeed=NumberRange.new(-spin,spin)
        -- A glint keeps its cross upright. Everything else starts at any angle.
        e.Rotation=row.art=="Glint" and NumberRange.new(-12,12) or NumberRange.new(row.art=="GemAqua" and -35 or -180,row.art=="GemAqua" and 35 or 180)
        if row.tumble then
            -- Squash turns a flat sprite into a coin or petal that flips in the air.
            e.Squash=curve({key(0,0),key(.2,.75),key(.4,0),key(.6,.75),key(.8,0),key(1,.6)})
        end
    end
    e.Parent=host
    return e
end

------------------------------------------------------------------ orbits
local gemPart
local function gem()
    while gemPart=="loading" do task.wait() end
    if gemPart~=nil then return gemPart end
    gemPart="loading"
    local ok,part=pcall(function()
        local v,n,t={0,1,0,0,-1,0},{},{}
        for _,y in {.42,-.5} do
            for i=0,5 do
                local a=i*math.pi/3
                for _,q in {math.cos(a)*.36,y,math.sin(a)*.36} do table.insert(v,q) end
            end
        end
        local function at(i) return V(v[i*3-2],v[i*3-1],v[i*3]) end
        local function face(a,b,c)
            local d=(at(b)-at(a)):Cross(at(c)-at(a)).Unit
            if d:Dot(at(a)+at(b)+at(c))<0 then b,c=c,b d=-d end
            for _,q in {d.X,d.Y,d.Z} do table.insert(n,q) end
            for _,q in {a,b,c,#n/3,(#n/3)%2+1} do table.insert(t,q) end
        end
        for i=0,5 do
            local j=(i+1)%6
            face(1,3+i,3+j)
            face(2,9+i,9+j)
            face(3+i,3+j,9+i)
            face(3+j,9+j,9+i)
        end
        return (require(content.Rig).bakeMesh({id="Gem",material="SmoothPlastic",v=v,n=n,c={"ffffff","a9f3ff"},t=t,flat=true}))
    end)
    gemPart=ok and part or false
    return gemPart
end
local function orb(parent,name,size)
    local p=Instance.new("Part")
    p.Name=name
    p.Size=size
    p.Transparency=1
    p.Anchored=true
    p.CanCollide=false
    p.CanQuery=false
    p.CanTouch=false
    p.CastShadow=false
    p.Parent=parent
    return p
end
local function ribbon(p,width,colors,life)
    local a,b=Instance.new("Attachment",p),Instance.new("Attachment",p)
    a.Position=V(0,width/2,0)
    b.Position=V(0,-width/2,0)
    local trail=Instance.new("Trail")
    trail.Attachment0=a
    trail.Attachment1=b
    trail.Lifetime=life
    trail.MinLength=.05
    trail.FaceCamera=true
    trail.LightInfluence=0
    trail.LightEmission=.3
    trail.Color=colors
    trail.Transparency=curve({key(0,.05),key(.6,.25),key(1,1)})
    trail.WidthScale=curve({key(0,1),key(1,0)})
    trail.Parent=p
    return trail
end
local spectrum={}
for i=0,6 do spectrum[i+1]=colorKey(i/6,Color3.fromHSV(i/7,.72,1)) end
spectrum=ColorSequence.new(spectrum)

local active=setmetatable({},{__mode="k"})
-- Body size without the server's cubic Bounds.
local function extents(m,frame)
    local low,high=V(1,1,1)*math.huge,V(1,1,1)*-math.huge
    for _,p in m:GetDescendants() do
        if p:IsA("BasePart") and p.Name~="Bounds" and p.Transparency<1 then
            local rel=frame:ToObjectSpace(p.CFrame)
            local h=p.Size/2
            local r=V(math.abs(rel.RightVector.X)*h.X+math.abs(rel.UpVector.X)*h.Y+math.abs(rel.LookVector.X)*h.Z,
                math.abs(rel.RightVector.Y)*h.X+math.abs(rel.UpVector.Y)*h.Y+math.abs(rel.LookVector.Y)*h.Z,
                math.abs(rel.RightVector.Z)*h.X+math.abs(rel.UpVector.Z)*h.Y+math.abs(rel.LookVector.Z)*h.Z)
            low=low:Min(rel.Position-r)
            high=high:Max(rel.Position+r)
        end
    end
    if low.X>high.X then return end
    return (low+high)/2,high-low
end
function FX.dress(m)
    local variant=m:GetAttribute("Mutation")
    local look=looks[variant]
    if not look or m:FindFirstChild("MutationDress") then return end
    local frame=m:GetPivot()
    local center,size=extents(m,frame)
    if not center then return end
    local s=(size.X+size.Y+size.Z)/3
    local root=Instance.new("Model")
    root.Name="MutationDress"
    local hosts={}
    local function host(name)
        if hosts[name] then return hosts[name] end
        local sz,at=size*V(.86,.8,.86),center
        if name=="foot" then sz,at=V(size.X*1.15,.1,size.Z*1.15),center-V(0,size.Y*.34,0)
        elseif name=="ring" then sz,at=V(.05,.05,.05),center-V(0,size.Y*.5-.12,0)
        elseif name=="halo" then sz,at=V(.05,.05,.05),center+V(0,size.Y*.5+s*.14,0)
        elseif name=="top" then sz,at=V(size.X*1.1,.1,size.Z*1.1),center+V(0,size.Y*.5,0)
        elseif name=="core" then sz=V(.05,.05,.05)
        elseif name=="well" then sz=V(1,1,1)*s*1.9 end
        local p=orb(root,name,sz)
        p.CFrame=frame*CF(at)
        hosts[name]=p
        return p
    end
    local entry={model=m,variant=variant,look=look,emitters={},parts={},orbits={},phase=math.random()*6,next=0,
        base=m:GetScale(),center=center,size=size,s=s}
    -- Seals follow the larger footprint so the ring always clears the paws.
    local reach=math.min(math.max(size.X,size.Z)*.72,s*.95)
    for _,row in layers[variant] or {} do
        local e=emitter(host(row.on),row,row.on=="ring" and reach or s,math.min(size.X,size.Z))
        table.insert(entry.emitters,{e=e,rate=e.Rate,flat=e:GetAttribute("Flat")})
    end
    local light=Instance.new("PointLight",host("field"))
    light.Color=look.light
    light.Range=math.clamp(s*2.2,8,26)
    light.Brightness=.75
    light.Shadows=false
    entry.light=light
    if look.rainbow then
        for _,p in m:GetDescendants() do
            if p:IsA("BasePart") and p:GetAttribute("Rainbow") then
                -- The hue runs diagonally over the body, with a step between sections.
                local at=(frame:PointToObjectSpace(p.Position)-center)/size
                table.insert(entry.parts,{p,at.Y*.5+at.Z*.5+at.X*.2+#entry.parts%5*.11,p.Color})
            end
        end
    end
    local radius=V(math.max(size.X,s*.8),size.Y,math.max(size.Z,s*.8))*.5+V(1,0,1)*s*.16
    entry.radius=radius
    if variant==5 or variant==9 then
        for i=1,variant==5 and 2 or 3 do
            local p=orb(root,"Orbit",V(.1,.1,.1))
            local colors=variant==5 and spectrum or ColorSequence.new(hex("fffbe0"),hex(i%2==0 and "8f9bff" or "ffd24a"))
            local trail=ribbon(p,s*(variant==5 and .15 or .075),colors,variant==5 and .75 or .5)
            if variant==9 then
                local e=emitter(p,{on="field",art="StarSun",rate=9,life={.14,.16},size=.1},s,1)
                e.LockedToPart=true
                e.Size=curve(s*.1)
                e.Transparency=curve(0)
                e.Rotation=NumberRange.new(0)
                table.insert(entry.emitters,{e=e,rate=9,near=true})
            end
            table.insert(entry.orbits,{p=p,trail=trail,a=i*math.pi*2/(variant==5 and 2 or 3)})
        end
    end
    if variant==12 then
        -- Two asymmetric lightning fissures hug the flanks, scaled to the visible mesh.
        for _,sign in {-1,1} do
            local prev
            local field=host("field")
            for i,point in {V(.29,-.29,.29),V(.4,-.14,.24),V(.37,-.04,.28),V(.43,.11,.21),V(.29,.25,.23)} do
                local knot=Instance.new("Attachment")
                knot.Position=point*V(sign,1,1)*size
                knot.Parent=field
                if prev then
                    local seam=Instance.new("Beam")
                    seam.Attachment0=prev
                    seam.Attachment1=knot
                    seam.Width0=i==2 and 0 or s*.012
                    seam.Width1=i==5 and 0 or s*.012
                    seam.LightEmission=.78
                    seam.Color=ColorSequence.new(hex("ac48ff"),hex("ecaaff"))
                    seam.Segments=1
                    seam.FaceCamera=true
                    seam.Parent=field
                end
                prev=knot
            end
        end
    end
    if variant==11 then
        -- Warm bulbs on a dark wire wind around the body from the paws to the head.
        local warm={hex("ffd257"),hex("ff7038"),hex("ffeab4"),hex("ff4a43")}
        local last
        for i=1,7 do
            local p=orb(root,"Bulb",V(1,1,1)*s*.105)
            p.Shape=Enum.PartType.Ball
            p.Material=Enum.Material.Neon
            p.Color=warm[i%4+1]
            p.Transparency=0
            local knot=Instance.new("Attachment",p)
            if last then
                local wire=Instance.new("Beam")
                wire.Attachment0=last
                wire.Attachment1=knot
                wire.Width0=s*.028
                wire.Width1=s*.028
                wire.Segments=1
                wire.FaceCamera=true
                wire.Color=ColorSequence.new(hex("0c4a2a"))
                wire.LightInfluence=1
                wire.Parent=p
            end
            last=knot
            table.insert(entry.orbits,{p=p,a=(i-1)/6,bulb=i,color=p.Color})
        end
    end
    root.Parent=m
    active[m]=entry
    if variant==3 or variant==10 then
        task.spawn(function()
            local source=gem()
            if not source or active[m]~=entry or not root.Parent then return end
            local void=variant==10
            local count=void and 4 or 5
            for i=1,count do
                local p=source:Clone()
                p.Name="Shard"
                p.Anchored=true
                p.CastShadow=false
                p.Material=Enum.Material.Neon
                p.Color=hex(void and (i%2==0 and "62ecff" or "6a2cff") or i%2==0 and "7fefff" or "d4fbff")
                p.Transparency=.12
                p.Size*=s*(i%2==0 and .13 or .19)*m:GetScale()/entry.base
                p.Parent=root
                table.insert(entry.orbits,{p=p,a=i*math.pi*2/count,shard=true})
            end
        end)
    end
end
run.RenderStepped:Connect(function()
    if not next(active) then return end
    local now=os.clock()
    local eye=workspace.CurrentCamera.CFrame.Position
    for m,entry in active do
        local root=m:FindFirstChild("MutationDress")
        if not m.Parent or not root then active[m]=nil continue end
        local pivot=m:GetPivot()
        if now>=entry.next then
            entry.next=now+.3
            local distance=(pivot.Position-eye).Magnitude
            -- Crowded ranches: thin out far pets, then stop them.
            entry.near=distance<120
            local level=distance>230 and 0 or entry.near and 1 or .45
            if FX.reduced then level*=.35 end
            if entry.level~=level then
                entry.level=level
                for _,row in entry.emitters do
                    row.e.Rate=row.flat and row.rate or row.rate*level
                    row.e.Enabled=level>0 and (not row.near or entry.near)
                end
                for _,row in entry.orbits do if row.trail then row.trail.Enabled=level>=.45 end end
                entry.light.Enabled=level>=.45
            end
        end
        if not entry.near then continue end
        local t=now+entry.phase
        for _,row in entry.parts do
            local tint=Color3.fromHSV((row[2]+t*.14)%1,.66,1)
            row[1].Color=Color3.new(tint.R*row[3].R,tint.G*row[3].G,tint.B*row[3].B)
        end
        if entry.look.flicker then entry.light.Brightness=1.1+.3*math.sin(t*13)+.2*math.sin(t*23) end
        local k=m:GetScale()/entry.base
        local r=entry.radius*k
        local center=pivot*CF(entry.center*k)
        for _,row in entry.orbits do
            if row.shard then
                local a=row.a+t*.8
                row.p.CFrame=center*CF(math.cos(a)*r.X,math.sin(a*2+row.a)*r.Y*.3,math.sin(a)*r.Z)*A(.25,t*1.4+row.a,.3)
            elseif row.bulb then
                local a=row.a*8.4+t*.45
                row.p.CFrame=center*CF(math.cos(a)*r.X*.98,(row.a-.5)*r.Y*1.55,math.sin(a)*r.Z*.98)
                -- Each bulb blinks on its own beat. Write the color only when it flips.
                local lit=math.floor(t*1.7+row.bulb*1.31)%3~=0
                if lit~=row.lit then
                    row.lit=lit
                    row.p.Color=lit and row.color or row.color:Lerp(Color3.new(.22,.05,.03),.62)
                end
            elseif entry.variant==5 then
                -- Two ribbons wind up and down around the body in a double helix.
                local a=row.a+t*2.7
                row.p.CFrame=center*CF(math.cos(a)*r.X,math.sin(t*1.15+row.a)*r.Y*.72,math.sin(a)*r.Z)
            else
                local a=row.a+t*1.9
                row.p.CFrame=center*A(.32*math.cos(row.a),0,.32*math.sin(row.a))*CF(math.cos(a)*r.X*1.08,r.Y*.12,math.sin(a)*r.Z*1.08)
            end
        end
    end
end)
return FX
