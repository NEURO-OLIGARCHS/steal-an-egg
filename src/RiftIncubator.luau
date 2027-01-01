-- Build the permanent sculpture in Edit. Only the small moving layers run on clients.
local Rift={}
local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local pi,sin,cos=math.pi,math.sin,math.cos
local hex=Color3.fromHex
local stone,metal,neon=Enum.Material.Slate,Enum.Material.Metal,Enum.Material.Neon
local obsidian,edge,gold="342749","594074","ffb648"
local origin=V(49,0,41)
local frame=CFrame.lookAt(origin,origin+V(49,0,17))
local portal=CF(0,9.85,-3.65)
local tear=CF(0,14.69,-5.03)
local core=CF(0,9.32,1.3)
Rift.frame=frame
local pulse
local ready=false
function Rift.setReady(value)
    ready=value
end
function Rift.pulse(impact)
    if not pulse or os.clock()-pulse.start>pulse.hit+.35 then
        pulse={start=os.clock(),hit=impact}
    end
end

local function piece(parent,name,size,cf,color,material,solid,shape)
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.CanCollide=solid or false
    p.CanQuery=p.CanCollide
    p.CanTouch=false
    p.CastShadow=material~=neon
    p.Shape=shape or Enum.PartType.Block
    p.Material=material or stone
    p.Color=hex(color)
    p.Size=size
    p.CFrame=cf
    p.Parent=parent
    return p
end

local function sign(part,text,w,h,border)
    local gui=Instance.new("SurfaceGui")
    gui.Name="Inscription"
    gui.Face=Enum.NormalId.Back
    gui.CanvasSize=Vector2.new(w,h)
    gui.LightInfluence=0
    gui.MaxDistance=170
    gui.Parent=part
    local label=Instance.new("TextLabel")
    label.Name="Title"
    label.Size=UDim2.fromScale(.96,.91)
    label.Position=UDim2.fromScale(.02,.045)
    label.BackgroundTransparency=1
    label.Text=text
    label.Font=Enum.Font.GothamBlack
    label.TextScaled=true
    label.TextColor3=hex("fffaff")
    local rim=Instance.new("UIStroke")
    rim.Thickness=5
    rim.Color=hex(border)
    rim.Parent=label
    label.Parent=gui
end

function Rift.build(parent)
    local model=Instance.new("Model")
    model.Name="RiftIncubator"
    model.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    local function put(name,size,cf,color,material,solid,shape)
        return piece(model,name,size,frame*cf,color,material,solid,shape)
    end
    local function disk(name,r,y,h,color,material,solid)
        return put(name,V(h,r*2,r*2),CF(0,y,0)*A(0,0,pi/2),color,material,solid,Enum.PartType.Cylinder)
    end
    local function jewel(at,d)
        put("Bezel",V(d,d,.49),at*A(0,0,pi/4),gold,metal)
        put("Turquoise",V(d*.68,d*.68,.32),at*CF(0,0,.26)*A(0,0,pi/4),"0bdbfa",neon)
        put("Facet",V(d*.33,d*.33,.18),at*CF(-d*.085,d*.095,.36)*A(0,0,pi/4),"9dffff",neon)
    end
    model.PrimaryPart=disk("Foundation",14.75,.28,.61,"292237",stone,true)
    disk("Dais",13.89,.935,.75,"453554",stone,true)
    disk("Fillet",11.92,1.407,.2,"00dae8",neon)
    disk("Crown",11.94,1.71,.42,"392e50",metal,true)
    disk("Circuit",8.84,1.938,.052,"b348ff",neon)
    disk("Inner",8.55,1.978,.07,"483161",metal)
    disk("Seal",6.45,2.025,.05,"ac4cfa",neon)
    disk("Core",6.26,2.055,.052,"231337",metal)
    disk("Throat",3.1,2.11,.092,"e654ff",neon)
    disk("Lens",2.84,2.17,.071,"731cc9",neon)
    for i=0,19 do
        local t=pi*i/10
        local cf=A(0,t,0)
        put("Keystone",V(4.21,.96,2.42),cf*CF(0,.82,13.07),i%2==0 and obsidian or "433354",stone)
        if i%2==0 then
            put("Clamp",V(1.34,.9,2.56),cf*CF(0,1.576,11.21),edge,metal)
            put("Rune",V(.48,.08,1.41),cf*CF(0,2.045,11.18),"7adaff",neon)
        end
    end
    -- Faceted, broken arch with violet energy crossing the gaps.
    for i=-6,6 do
        local cf=portal*A(0,0,math.rad(18*i))*CF(0,10.36,0)
        put("Arc",V(3.21,1.67,1.94),cf,obsidian,stone,true)
        put("Lining",V(3.05,.241,1.44),cf*CF(0,-.911,0),"af45ff",neon)
        if math.abs(i)==4 or math.abs(i)==2 then
            put("Brace",V(.914,1.946,2.14),cf*CF(.5,0,0),gold,metal)
        end
        if i<6 then
            put("Flux",V(.86,1.13,1.13),portal*A(0,0,math.rad(18*i+9))*CF(0,10.36,0),"d768ff",neon)
        end
    end
    for _,s in {-1,1} do
        local cf=CF(s*10.86,0,-2.14)
        put("Bastion",V(4.21,4.92,5.57),cf*CF(0,3.54,0)*A(0,0,-s*.144),obsidian,stone,true)
        put("Spire",V(2.94,7.83,3.16),cf*CF(s*1.04,6.17,-1)*A(0,0,s*.175),"30243e",stone)
        put("Fin",V(2.1,4,2.76),cf*CF(s*.16,10.814,-1)*A(0,0,-s*.38),edge,stone,false,Enum.PartType.Wedge)
        put("Coupling",V(3.19,.67,3.42),cf*CF(s*.436,9.808,-1)*A(0,0,s*.175),gold,metal)
        put("Shield",V(3.29,5.51,2),cf*CF(-s*.41,4.18,2.44)*A(0,0,-s*.27),"533a6d",metal)
        put("Recess",V(2.63,4.98,.42),cf*CF(-s*.41,4.069,3.37)*A(0,0,-s*.27),"241939",metal)
        local points={V(.22*s,1.9,4),V(.22*s,4.72,4),V(-.35*s,5.36,4),V(-1.26*s,5.36,4)}
        for j=1,3 do
            local u,v=points[j],points[j+1]
            put("Conduit",V((u-v).Magnitude+.14,.51,.51),cf*CF((u+v)/2)*A(0,0,math.atan2(v.Y-u.Y,v.X-u.X)),
                "e559ff",neon,false,Enum.PartType.Cylinder)
        end
        put("Foot",V(1.63,.65,1.42),cf*CF(s*.19,2.19,3.98),gold,metal)
        put("Rail",V(1.89,1.87,4.63),cf*CF(-s*2.39,2.43,3.29)*A(-.23,0,0),edge,stone)
        jewel(cf*CF(-s*2.385,2.869,5.61),.724)
    end
    local function plaque(at,w,h,color,face,text,border)
        put("Frame",V(w-.25,h+.41,.85),at,gold,metal)
        local p=put(face,V(w-.42,h,.6),at*CF(0,0,.25),color,metal)
        for _,s in {-1,1} do
            put("Wing",V(.41,h-.3,.65),at*CF(s*(w/2-.23),0,.193),color,metal)
            for _,u in {-1,1} do
                put("Chamfer",V(.582,h*.605+.156,.978),at*CF(s*(w*.5+.013),u*h*.253,.14)*A(0,0,s*u*.493),gold,metal)
            end
        end
        sign(p,text,600,math.floor(600*h/w),border)
    end
    plaque(CF(0,18.935,-1.882),10.43,3.695,"28173f","Crest","RIFT\nINCUBATOR","9d29fa")
    jewel(CF(0,21.059,-1.56),1.399)
    put("Lectern",V(6.08,2.229,2.573),CF(0,1.117,14.517),obsidian,stone,true)
    put("Plinth",V(6.48,.382,2.78),CF(0,.202,14.55),gold,metal)
    plaque(CF(0,2.864,14.786)*A(-.375,0,0),5.769,1.382,"009abb","OpenEgg","REWARDS","005379")
    jewel(CF(0,1.253,15.777),.986)
    -- Immediate silhouette during streaming and a fallback on mesh-constrained clients.
    local fallback=Instance.new("Model")
    fallback.Name="DormantPortal"
    fallback.Parent=model
    for i=-5,5 do
        local h=25.86-.363*i*i+.66*sin(i*3.41)
        local at=tear*CF(i*1.193,(h-25.86)*.5,.071*math.abs(i))*A(0,0,.033*sin(i))
        local col=math.abs(i)==5 and "8f31d4" or math.abs(i)>=3 and "431486" or "1e073b"
        piece(fallback,"Fold",V(1.74,h,1.35),frame*at,col,neon,false,Enum.PartType.Ball)
    end
    put("DormantEgg",V(6.02,7.55,6.02),core,"992bef",neon,false,Enum.PartType.Ball)
    model.Parent=parent
    return model
end

-- Shared client mesh baker. Positions are local to the moving object's pivot.
local function surface(id,material)
    local g={id=id,material=material,v={},t={},n={},c={}}
    local colors={}
    local function vertex(p,n,c)
        if not colors[c] then
            table.insert(g.c,c)
            colors[c]=#g.c
        end
        local v,i=g.v,#g.v
        v[i+1],v[i+2],v[i+3]=p.X,p.Y,p.Z
        g.n[i+1],g.n[i+2],g.n[i+3]=n.X,n.Y,n.Z
        return {i/3+1,colors[c]}
    end
    local function tri(a,b,c)
        local t,i=g.t,#g.t
        t[i+1],t[i+2],t[i+3]=a[1],a[1],a[2]
        t[i+4],t[i+5],t[i+6]=b[1],b[1],b[2]
        t[i+7],t[i+8],t[i+9]=c[1],c[1],c[2]
    end
    return g,vertex,tri
end

-- A receding vertical fissure. The two lips use different contours, with the
-- brightest ridges folded towards the viewer and the throat well behind them.
local function edgeAt(y,s)
    local f=(y+13)/26
    local taper=math.clamp((1-f)*4.84,0,1)^.62*math.clamp(.56+f*4,0,1)
    local curl=.609*sin(.798*y+s)+.345*sin(1.61*y-2*s)+.162*sin(3.973*y+s)
    return (.405*sin(.532*y)+s*(7.074+curl+.424*sin(y*.395+s)))*taper
end

local function fissure()
    local g,v,tri=surface("Rift","Neon")
    local rng=Random.new(245)
    local colors={"09031b","170536","280855","400f85","6617b2","892ade","b349fd","e58aff"}
    local levels={1,1,1,2,2,3,2,3,4,5,4,6,7,5,3}
    for _,s in {-1,1} do
        local prev
        for i=0,72 do
            local y=i*26/72-13
            local edge=edgeAt(y,s)+s*rng:NextNumber(-.265,.265)
            local row={}
            for j,level in levels do
                local t=(j-1)/14
                local noise=sin(y*1.216+s*3+t*14)+.521*cos(3*y+t*11)+rng:NextNumber(-1.06,1.06)
                local x=edge*t+.21*noise*sin(pi*t)
                local z=-3.71*(1-t)^1.42+.151*t*noise
                local col=math.clamp(math.floor(level+noise*(.29+t*.565)+.5),1,#colors)
                row[j]=v(V(x,y,z),V(0,0,1),colors[col])
                if prev and j>1 then
                    tri(prev[j-1],prev[j],row[j])
                    tri(prev[j-1],row[j],row[j-1])
                end
            end
            prev=row
        end
    end
    return g
end

-- A separate mesh slides up the folded edge. Thin ribbons narrow into sparks.
local function currents()
    local g,v,tri=surface("Current","Neon")
    local rng=Random.new(453)
    for _,s in {-1,1} do
        for i=1,19 do
            local y0=rng:NextNumber(-12,8)
            local length=math.min(11.25-y0,rng:NextNumber(2.77,8.08))
            local depth=rng:NextNumber(.572,.975)
            local lastL,lastR
            for j=0,11 do
                local u=j/11
                local y=y0+u*length
                local x=edgeAt(y,s)*depth+.264*sin(y*1.728+i)+rng:NextNumber(-.126,.126)
                local width=.008+.104*sin(pi*u)^2*(1+.513*cos(y*3))
                local c=j>7 and "ea9aff" or i%3==0 and "bb52ff" or "7622cb"
                local l=v(V(x-width,y,.068*depth),V(0,0,1),c)
                local r=v(V(x+width,y,.068*depth),V(0,0,1),c)
                if lastL then tri(lastL,lastR,r) tri(lastL,r,l) end
                lastL,lastR=l,r
            end
        end
    end
    return g
end

local function crystal()
    local g,v,tri=surface("RiftEgg","Neon")
    local rng=Random.new(706)
    local tones={"290a61","471195","5315ac","7121cc","963ce0","b66aef","edacff"}
    local rings={}
    local count=22
    -- Continuous turquoise veins cross the crystal along two irregular cleavage planes.
    for i=0,14 do
        local row={}
        for j=1,count do
            local t=j*2*pi/count
            local u=math.sin(t*3+.4)*.68+.362*math.sin(5*t)+.202*math.sin(9*t)
            local a=(i/14-.5)*pi
            local seam=i==9 or i==10 or i==5 or i==4
            local bend=math.clamp(math.min(i,14-i)/4,0,1)
            a+=.229*bend*(u+(seam and .01 or rng:NextNumber(-.227,.227)))
            if i==4 or i==9 then a+=.034 end
            if i==5 or i==10 then a-=.034 end
            local r=math.max(.006,cos(a)*3.11*(1-.206*sin(a)))
            local b=t+(.5*(i%2)+rng:NextNumber(-.173,.173))*2*pi/count
            row[j]=V(r*sin(b),3.824*sin(a),r*cos(b))
        end
        rings[i]=row
    end
    local function facet(p,q,r,bright)
        local center=(p+q+r)/3
        local normal=(q-p):Cross(r-p).Unit
        local k=math.clamp(math.floor(2.73+math.abs(center.Y)*.56+rng:NextNumber(-1.21,.91)),2,6)
        local function corner(x,shift)
            local c=bright and (shift>0 and "61edff" or shift<0 and "0569d6" or "02b8ec") or tones[k+shift]
            return v(x,normal,c)
        end
        local gleam=rng:NextNumber()>.49 and 1 or -1
        tri(corner(p,gleam),corner(q,-gleam),corner(r,0))
        -- Catch light on a subset of facet edges.
        if bright or rng:NextNumber()<.27 then
            local color=bright and "b5ffff" or "d796ff"
            local lift=center.Unit*.007
            local a=v(p+lift,normal,color)
            local b=v(q+lift,normal,color)
            local c=v((p+q)*.5+lift+(r-p)*.023,normal,color)
            tri(a,b,c)
        end
    end
    for i=1,14 do
        for j=1,count do
            local k=j%count+1
            local a,b=rings[i-1],rings[i]
            local vein=i==10 or i==5 and sin(j*2*pi/count)>.034
            if i%2==1 then
                facet(a[j],a[k],b[j],vein)
                facet(b[j],a[k],b[k],vein)
            else
                facet(a[j],a[k],b[k],vein)
                facet(a[j],b[k],b[j],vein)
            end
        end
    end
    return g
end

local function orbit()
    local g,v,tri=surface("Orbit","Metal")
    local cross={{-.35,-.24},{-.245,-.374},{.24,-.374},{.35,-.24},{.35,.24},{.24,.374},{-.24,.374},{-.35,.24}}
    for j=0,63 do
        local brace=j%16<2
        local function point(index,section)
            local angle=index*pi/32
            local k=index%16<=2 and 1.16 or 1
            local x,y=unpack(cross[section])
            local r=5.62+x*k
            local u=V(sin(angle),0,cos(angle))
            local col=brace and (section%2==1 and "f69b2e" or "ffdb77") or
                (section==4 or section==5) and "433555" or "9677b2"
            return v(u*r+V(0,y*k,0),(u*x+V(0,y,0)).Unit,col)
        end
        for t=1,8 do
            local nextT=t%8+1
            local p,q,r,s=point(j,t),point(j+1,t),point(j+1,nextT),point(j,nextT)
            tri(p,q,r)
            tri(p,r,s)
        end
    end
    return g
end

local function channel()
    local g,v,tri=surface("Channel","Neon")
    for i=0,39 do
        local function point(j,y)
            local t=j*pi/20
            local u=V(sin(t),0,cos(t))
            return v(u*5.187+V(0,y,0),-u,"de67ff")
        end
        local a,b,c,d=point(i,-.087),point(i,.087),point(i+1,.087),point(i+1,-.087)
        tri(a,b,c)
        tri(c,d,a)
    end
    return g
end

local function shard()
    local g,v,tri=surface("Shard","Slate")
    local high=v(V(.193,1.27,0),V(0,1,0),"9469b1")
    local low=v(V(-.125,-1.27,0),V(0,-1,0),"291649")
    local rim={}
    for i=1,6 do
        local t=i*pi/3
        local normal=V(sin(t),0,cos(t))
        rim[i]=v(normal*(.67+.12*sin(2*t))+V(0,.29*cos(3*t),0),normal,i%2==1 and "573d82" or "32234f")
    end
    for i=1,6 do
        tri(rim[i],rim[i%6+1],high)
        tri(rim[i%6+1],rim[i],low)
    end
    return g
end

local function animate(model,layer)
    local bake=require(script.Parent.Content.Rig).bakeMesh
    local function mesh(data)
        local part,source=bake(data)
        if source then layer.Destroying:Once(function() source:Destroy() end) end
        part.Anchored=true
        part.DoubleSided=true
        part.Parent=layer
        return part
    end
    local egg=mesh(crystal())
    local gate=mesh(fissure())
    local flow=mesh(currents())
    local ring=mesh(orbit())
    local glow=mesh(channel())
    local rock=mesh(shard())
    local light=Instance.new("PointLight")
    light.Color=hex("ce5aff")
    light.Range=15
    light.Shadows=false
    light.Parent=egg
    local bounce=light:Clone()
    bounce.Color=hex("9639ff")
    bounce.Range=18
    bounce.Parent=gate
    local belt={}
    for j=1,2 do
        local m=Instance.new("Model")
        m.Name="Orbit"..j
        local p=j==1 and ring or ring:Clone()
        p.CFrame=CF()
        p.Parent=m
        m.PrimaryPart=p
        for i=1,4 do
            local at=A(0,(i+.545)*pi/2,0)*CF(0,0,5.956)*A(0,0,pi/4)
            piece(m,"Prism",V(.612,.612,.218),at,"25ebff",neon)
        end
        -- Thin light channel recessed into the inside of the casting.
        local inside=j==1 and glow or glow:Clone()
        inside.CFrame=CF()
        inside.Parent=m
        m.Parent=layer
        belt[j]=m
    end
    local rocks={}
    local offsets={{-7,12.6,1.4,.83},{7.136,10.43,1.736,1.07},{-7,6.544,1.066,.941},
        {8.767,16.9,-1,1.264},{-6.657,19.732,-3,1.176},{11.91,13.964,-1,.729},{-11.79,11,-.516,.562}}
    local size=rock.Size
    for i,d in offsets do
        local p=i==1 and rock or rock:Clone()
        p.Size=size*d[4]
        p.Parent=layer
        rocks[i]=p
    end
    local focus=piece(layer,"Fountain",V(2.92,.1,2.92),frame*CF(0,2.25,.78),"ffffff")
    focus.Transparency=1
    local motes=Instance.new("ParticleEmitter")
    motes.Texture="rbxasset://textures/particles/sparkles_main.dds"
    motes.Lifetime=NumberRange.new(.58,1.05)
    motes.Speed=NumberRange.new(3,5.56)
    motes.Color=ColorSequence.new(hex("fff5ff"),hex("c25aff"))
    motes.LightEmission=1
    motes.Size=NumberSequence.new(.35,0)
    motes.SpreadAngle=Vector2.new(16,16)
    motes.Parent=focus
    for j=-2,2 do
        local shaft=Instance.new("Beam")
        local base,tip=Instance.new("Attachment"),Instance.new("Attachment")
        base.Position=V(j*.38,0,0)
        base.Parent=focus
        tip.Position=V(j*.71,-1.68,0)
        tip.Parent=egg
        shaft.Attachment0=base
        shaft.Attachment1=tip
        shaft.FaceCamera=true
        shaft.Width0=.19
        shaft.Width1=.642
        shaft.LightEmission=1
        shaft.Color=ColorSequence.new(hex("f25dff"),hex("9422ff"))
        shaft.Transparency=NumberSequence.new(.21,1)
        shaft.Parent=focus
    end
    local function step(t,reduced)
        local wave=sin(t*1.45)
        local charge,burst,turn=0,0,0
        if pulse then
            local age=t-pulse.start
            local u=math.clamp(age/pulse.hit,0,1)
            local tail=math.clamp((age-pulse.hit)/.65,0,1)
            charge=u*u*(1-tail)
            burst=math.sin(tail*pi)^2
            turn=2*pi*(.45*u^3+.55*(1-(1-tail)^3))
            if tail==1 then pulse=nil end
        end
        local energy=ready and not pulse and (.75+.25*sin(t*3)) or 0
        local fold=frame*tear*CF(.197*sin(t*.718),.148*wave,-1.7)*A(0,.059*sin(t*.77),.022*sin(t*.903))
        gate.CFrame=fold
        flow.CFrame=fold*CF(.176*cos(t*1.111),.69*sin(t*.851),2.061)
        flow.Transparency=(reduced and .87 or .334+.164*sin(t*1.607))-energy*.155
        egg.CFrame=frame*core*CF(0,wave*.293+charge*1.1,0)*A(.055*wave,t*.36+turn,.046*cos(t)+.09*charge*sin(t*16))
        light.Brightness=reduced and (ready and 1.3 or .69) or 2.606+energy*2.7+.485*wave+charge*2+burst*5
        bounce.Brightness=reduced and .42 or 1.85+energy*2+.331*sin(t*1.98)
        motes.Rate=reduced and 0 or 9+energy*12+charge*15+burst*30
        for j,m in belt do
            local s=j==1 and 1 or -1
            m:PivotTo(frame*core*CF(0,s*(2.787+burst*1.3)+wave*.201,0)*A(-.047*s+.091*cos(t*.634),0,.258+.067*sin(t*.71+j))*A(0,s*(t*.429+turn),0))
        end
        for i,p in rocks do
            local d=offsets[i]
            p.CFrame=frame*CF(d[1],d[2]+charge*1.28+.428*sin(i*3+t*1.195),d[3])*A(i*.705+t*.148,i+t*.321,.37*sin(t+i))
        end
    end
    step(0,false)
    assert(model.Parent,"Incubator streamed out")
    for _,p in model.DormantPortal:GetChildren() do p.LocalTransparencyModifier=1 end
    model.DormantEgg.LocalTransparencyModifier=1
    layer.Parent=model
    return step
end

function Rift.start(world)
    local host,step
    -- Let the spawn rigs and egg templates finish their transient editable copies first.
    local nextTick,again,busy=0,os.clock()+4.5,false
    local retries=0
    return function(now,camera,reduced)
        if not camera or now<nextTick then return end
        local distance=(camera.CFrame.Position-origin).Magnitude
        if Rift.positionMeter then Rift.positionMeter(camera,distance) end
        if distance>225 then nextTick=now+.35 return end
        nextTick=now+(distance>105 and .09 or reduced and .05 or 1/60-.002)
        if host and host.Parent and step then
            step(now,reduced)
        elseif not busy and now>=again then
            local hub=world:FindFirstChild("Hub")
            local permanent=hub and hub:FindFirstChild("Permanent")
            host=permanent and permanent:FindFirstChild("RiftIncubator")
            if not host then again=now+.35 return end
            busy=true
            step=nil
            task.spawn(function()
                local layer=Instance.new("Model")
                layer.Name="RiftMotion"
                local ok,result=pcall(animate,host,layer)
                if ok then
                    step=result
                    retries=0
                else
                    layer:Destroy()
                    retries+=1
                    again=now+math.min(15,2^math.min(4,retries-1))
                    if retries==3 then warn("Rift Incubator",result) end
                end
                busy=false
            end)
        end
    end
end

return Rift
