-- Run once in Studio edit mode with the curated Library present.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local lib=R.Library
local V,CF,rot,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local rng=Random.new(71)
local function rand(a,b) return rng:NextNumber(a,b) end
local function folder(parent,name)
    local f=Instance.new("Folder")
    f.Name=name
    f.Parent=parent
    return f
end
local world=folder(nil,"Expedition")
local function block(parent,name,size,cf,color,finish,solid)
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.Size=size
    p.CFrame=cf
    p.Color=hex(color)
    p.CanCollide=solid or false
    p.CanQuery=p.CanCollide
    p.CanTouch=false
    p.Material=finish=="Light" and Enum.Material.Neon or Enum.Material.Plastic
    if finish=="Stud" then p.TopSurface=Enum.SurfaceType.Studs end
    p.Parent=parent
    return p
end
-- Imported stud builds sometimes stack parts with the same exposed face.
-- Resolve only overlapping rectangles on cloned models, before placing them.
local function separateFaces(model,secondPass)
    local planes={}
    local basis={V(1,0,0),V(0,1,0),V(0,0,1)}
    local function overlap(a,b)
        local d=a.p-b.p
        for _,axis in {a.x,a.y,b.x,b.y} do
            local extent=math.abs(a.x:Dot(axis))*a.w+math.abs(a.y:Dot(axis))*a.h+
                math.abs(b.x:Dot(axis))*b.w+math.abs(b.y:Dot(axis))*b.h
            if math.abs(d:Dot(axis))+.002>=extent then return false end
        end
        return true
    end
    for _,piece in model:GetDescendants() do
        if not piece:IsA("Part") or piece.Shape~=Enum.PartType.Block or piece.Transparency>=.97 then continue end
        local cf=piece.CFrame
        local axes={cf.RightVector,cf.UpVector,-cf.LookVector}
        for j=1,3 do
            local u,v=j%3+1,(j+1)%3+1
            for _,side in {-1,1} do
                local size=piece.Size
                local dims={size.X,size.Y,size.Z}
                local normal=axes[j]*side
                local key=math.round(normal.X*1000)..","..math.round(normal.Y*1000)..","..math.round(normal.Z*1000)
                local group=planes[key] or {}
                planes[key]=group
                local face={p=piece.Position+normal*dims[j]*.5,x=axes[u],y=axes[v],w=dims[u]*.5,h=dims[v]*.5}
                local gaps={}
                for _,prev in group do
                    local gap=(face.p-prev.p):Dot(normal)
                    if gap>-.02 and gap<.5 and overlap(face,prev) then table.insert(gaps,gap) end
                end
                table.sort(gaps)
                local shift=0
                for _,gap in gaps do
                    if gap>shift+.02 then break end
                    shift=gap+.025
                end
                if shift>0 and dims[j]-shift<=.008 and secondPass then
                    shift=-.018
                end
                if shift~=0 and dims[j]-shift>.008 then
                    piece.Size-=basis[j]*shift
                    piece.CFrame-=normal*(shift/2)
                    face.p-=normal*shift
                end
                table.insert(group,face)
            end
        end
    end
end
local function place(parent,name,pos,height,yaw)
    local m=lib[name]:Clone()
    m:ScaleTo(height/m:GetExtentsSize().Y)
    m:PivotTo(CF(pos+V(0,height/2,0))*rot(0,math.rad(yaw or 0),0))
    if name=="Stall" or name=="Tall Birch" or name=="Rough Pine" or name=="Dogwood Tree" then separateFaces(m) end
    if name=="Stall" then separateFaces(m,true) end
    m.Parent=parent
    return m
end
local function ring(parent,pos,r,tint)
    local p=block(parent,"Inlay",V(.1,r*2,r*2),CF(pos)*rot(0,0,math.pi/2),tint,"Light")
    p.Shape=Enum.PartType.Cylinder
    p.Transparency=.28
    return p
end
local function ball(parent,name,d,cf,color,finish)
    local p=block(parent,name,V(d,d,d),cf,color,finish)
    p.Shape=Enum.PartType.Ball
    return p
end
-- Cylinder whose axis follows the CFrame's up vector.
local function column(parent,name,length,radius,cf,color,finish)
    local p=block(parent,name,V(length,radius*2,radius*2),cf*rot(0,0,math.pi/2),color,finish)
    p.Shape=Enum.PartType.Cylinder
    return p
end
-- Straight segment between two points, used for bones, arcs and light rails.
local function beam(parent,name,a,b,width,color,finish,thick)
    return block(parent,name,V(width,thick or width,(b-a).Magnitude+width*.6),CFrame.lookAt((a+b)/2,b),color,finish)
end
local function sign(parent,name,pos,words,color,width,dist)
    local p=block(parent,name,V(.2,.2,.2),CF(pos),"ffffff")
    p.Transparency=1
    local b=Instance.new("BillboardGui",p)
    b.Name="Sign"
    b.Size=UDim2.fromOffset(math.min(280,width*11),math.min(46,width*1.95))
    b.MaxDistance=dist or 110
    b.LightInfluence=0
    local t=Instance.new("TextLabel",b)
    t.Name="Title"
    t.Size=UDim2.fromScale(1,1)
    t.Text=words
    t.BackgroundTransparency=1
    t.TextColor3=hex(color)
    t.TextScaled=true
    t.Font=Enum.Font.FredokaOne
    local stroke=Instance.new("UIStroke",t)
    stroke.Color=hex("261637")
    stroke.Thickness=2.6
    return p
end
local L=game.Lighting
L.LightingStyle=Enum.LightingStyle.Realistic
L.GlobalShadows=true
L.PrioritizeLightingQuality=true
L.ClockTime=15.15
L.GeographicLatitude=34
L.Brightness=2.58
L.ExposureCompensation=-.12
L.Ambient=hex("696486")
L.OutdoorAmbient=hex("929bb9")
L.EnvironmentDiffuseScale=.45
L.EnvironmentSpecularScale=.35
L.ShadowSoftness=.42
L.ColorShift_Top=hex("201409")
for _,v in L:GetChildren() do if v:IsA("PostEffect") or v:IsA("Atmosphere") then v:Destroy() end end
local cc=Instance.new("ColorCorrectionEffect",L)
cc.Saturation=.065
cc.TintColor=hex("fffbf6")
cc.Contrast=.025
local bloom=Instance.new("BloomEffect",L)
bloom.Intensity=.085
bloom.Size=16
bloom.Threshold=1.65
local haze=Instance.new("Atmosphere",L)
haze.Color=hex("c8eaff")
haze.Decay=hex("779adc")
haze.Density=.245
haze.Offset=.1
haze.Haze=1.22
haze.Glare=.09
local rays=Instance.new("SunRaysEffect",L)
rays.Intensity=.032
rays.Spread=.74
local ground=folder(world,"Terrain")
local foliage=folder(world,"Foliage")
local function tiles(z,w,d,colors)
    for i=1,w do
        for j=1,d do
            block(ground,"Tile",V(14,2,14),CF((i-(w+1)/2)*14,-1,z-(j-.5)*14),colors[1+(i+j)%2],"Stud",true)
        end
    end
end
local function tree(zone,x,y,z,h)
    local def=C.Zones[zone]
    local theme=def.theme
    local pal=def.palette
    if theme=="factory" then
        local c=CF(x,y,z)
        local chimney=block(foliage,"Boiler",V(6,h+.15,6),c*CF(0,h/2-.075,0),pal[3],nil)
        chimney.Material=Enum.Material.DiamondPlate
        for i=1,4 do
            local band=block(foliage,"Collar",V(6.6,.68,6.6),c*CF(0,h*i/4,0),i==4 and pal[6] or pal[5],i==4 and "Light")
            block(foliage,"Gauge",V(6.21,.33,5),c*CF(0,h*i/4-1.6,0),pal[7],"Light")
        end
        local steam=Instance.new("Smoke",chimney)
        steam.RiseVelocity=4
        steam.Opacity=.16
        steam.Size=7
        return
    end
    -- Only procedural themes draw a yaw, so earlier biomes keep their seeded layout.
    local procedural=theme=="savanna" or theme=="marble" or theme=="neon" or theme=="vault"
    local c=procedural and CF(x,y,z)*rot(0,rand(0,math.pi*2),0)
    if theme=="savanna" then
        if rand(0,1)<.45 then
            -- Baobab: a swollen trunk with short limbs and clumped crowns.
            local girth=h*.17
            column(foliage,"Trunk",h*.62,girth,c*CF(0,h*.31,0),"a47554").Material=Enum.Material.Wood
            column(foliage,"Bulge",h*.3,girth*1.2,c*CF(0,h*.2,0),"b38262").Material=Enum.Material.Wood
            for i=1,6 do
                local limb=c*CF(0,h*.58,0)*rot(0,i*math.pi/3,0)*rot(.8,0,0)
                column(foliage,"Limb",h*.26,girth*.26,limb*CF(0,h*.13,0),"9b6a4a").Material=Enum.Material.Wood
                ball(foliage,"Crown",h*.2,limb*CF(0,h*.27,0),i%2==0 and "8fb347" or "a9c95a")
            end
        else
            -- Acacia: a leaning trunk under a wide layered parasol.
            local lean=c*rot(0,0,.13)
            column(foliage,"Trunk",h*.72,h*.045,lean*CF(0,h*.36,0),"8a5a3c").Material=Enum.Material.Wood
            local top=lean*CF(0,h*.72,0)
            for i,r in {h*.38,h*.31,h*.2} do
                column(foliage,"Canopy",h*.075,r,top*CF(0,(i-1)*h*.065,0),i==3 and "c3d465" or i==2 and "a5c14f" or "8aa83e")
            end
        end
        return
    elseif theme=="marble" then
        if rand(0,1)<.5 then
            -- Fluted column with a gilded capital carrying a sun orb.
            local hh=h*.8
            block(foliage,"Plinth",V(5.4,1.2,5.4),c*CF(0,.6,0),"e7e2ee").Material=Enum.Material.Marble
            column(foliage,"Shaft",hh,1.7,c*CF(0,1.2+hh/2,0),"f7f4ef").Material=Enum.Material.Marble
            for i=0,7 do
                block(foliage,"Flute",V(.36,hh*.94,.36),c*rot(0,i*math.pi/4,0)*CF(0,1.2+hh/2,1.64),"e3ddeb")
            end
            block(foliage,"Capital",V(4.8,1.1,4.8),c*CF(0,1.75+hh,0),"ffd25a").Material=Enum.Material.Metal
            ball(foliage,"Sun",2.8,c*CF(0,3.7+hh,0),"ffe27a","Light")
        else
            -- Clipped topiary in a gilded marble planter.
            column(foliage,"Planter",2.6,2.8,c*CF(0,1.3,0),"f3efe8").Material=Enum.Material.Marble
            column(foliage,"Band",.4,2.95,c*CF(0,2.5,0),"ffd25a").Material=Enum.Material.Metal
            for i=1,4 do
                ball(foliage,"Topiary",h*(.36-i*.06),c*CF(0,2.2+i*h*.17,0),i%2==0 and "7cc76a" or "95da7d")
            end
            ball(foliage,"Finial",1.2,c*CF(0,2.9+h*.8,0),"ffd25a").Material=Enum.Material.Metal
        end
        return
    elseif theme=="neon" then
        if rand(0,1)<.5 then
            -- Dark obelisk with light seams and a spinning-cube tip.
            block(foliage,"Obelisk",V(3.2,h,3.2),c*CF(0,h/2,0),"17183c")
            for _,s in {-1,1} do
                for _,t in {-1,1} do
                    block(foliage,"Seam",V(.24,h*.96,.24),c*CF(s*1.62,h/2,t*1.62),s==t and "3df6ff" or "ff3fd6","Light")
                end
            end
            block(foliage,"Tip",V(2.2,2.2,2.2),c*CF(0,h+1.4,0)*rot(.62,.785,0),"3df6ff","Light")
        else
            -- Holographic tree: a dark mast with stacked light discs.
            column(foliage,"Mast",h,.45,c*CF(0,h/2,0),"202256")
            for i=1,4 do
                local disc=column(foliage,"Halo",.24,(5-i)*h*.055+1.2,c*CF(0,h*(.3+i*.15),0),i%2==0 and "ff3fd6" or "3df6ff","Light")
                disc.Transparency=.38
            end
        end
        return
    elseif theme=="vault" then
        if rand(0,1)<.55 then
            -- Onyx spire banded in gold with a floating emerald.
            local spire=block(foliage,"Spire",V(3.4,h,3.4),c*CF(0,h/2,0),"241c2c")
            spire.Material=Enum.Material.Marble
            for i=1,3 do
                block(foliage,"Collar",V(3.9,.7,3.9),c*CF(0,h*i/3.4,0),"ffc93c").Material=Enum.Material.Metal
            end
            block(foliage,"Cap",V(2.6,2.6,2.6),c*CF(0,h+.2,0)*rot(.62,.785,0),"ffc93c").Material=Enum.Material.Metal
            local gem=place(foliage,"LargeDiamond",V(x,y+h+2.4,z),3.6,rand(-80,80))
            for _,v in gem:GetChildren() do v.Color=hex("1fe67e") v.Material=Enum.Material.Glass end
        else
            -- Leaning stacks of minted coins.
            local t,r=h*.04,h*.1
            for s=0,2 do
                local base=c*CF((s-1)*r*2.2,0,rand(-1,1))
                for k=1,math.floor(rand(6,15)) do
                    column(foliage,"Coin",t,r,base*CF(rand(-.1,.1)*r,(k-.5)*t,rand(-.1,.1)*r),k%3==0 and "ffdb6e" or "ffc93c").Material=Enum.Material.Metal
                end
            end
        end
        return
    end
    local name=theme=="jungle" and (rand(0,1)<.47 and "Palm_1" or "Tall Birch") or def.art
    local m=place(foliage,name,V(x,y,z),h,rand(-45,45))
    if theme=="valley" then
        for _,p in m:GetDescendants() do
            if p:IsA("BasePart") and p.Color.R>p.Color.G*1.32 then p.Color=hex(rand(0,1)<.5 and "ff52b9" or "ba5bff") end
        end
    elseif theme=="frost" then
        -- Dark evergreen tiers with snow settling on the crown and random boughs.
        for _,p in m:GetDescendants() do
            if p:IsA("BasePart") and p.Color.G>p.Color.R then
                local snow=p.Position.Y>y+h*.7 or rand(0,1)<.3
                p.Color=hex(snow and "f2f9ff" or rand(0,1)<.5 and "2b5669" or "36687a")
                if snow then p.Material=Enum.Material.Snow end
            end
        end
    else
        for _,p in m:GetDescendants() do
            if p:IsA("BasePart") and p.Color.G>p.Color.R then
                local bright=p.Position.Y>y+h*.76
                p.Color=hex(bright and pal[5] or pal[1])
                if theme=="plush" then p.Material=Enum.Material.Fabric end
            end
        end
    end
    if theme=="cursed" or theme=="celestial" or theme=="frost" then
        local crystal=place(foliage,"LargeDiamond",V(x*.88,y+rand(3,10),z+4),rand(4,9),rand(-80,80))
        for _,v in crystal:GetChildren() do v.Color=hex(pal[7]) v.Material=Enum.Material.Glass end
    end
end
local function cluster(zone,x,y,z)
    local v=V(x,y,z)
    place(foliage,"Rock 1",v,rand(1.3,3.8),rand(0,180))
    if C.Zones[zone].theme=="jungle" or C.Zones[zone].theme=="plush" then
        place(foliage,"Low Poly bush",v+V(2,0,1),rand(1.8,3.2))
        place(foliage,"Grass",v+V(-2,0,1),2)
        if C.Zones[zone].theme=='jungle' then place(foliage,"(Editable) Low Poly Mushrooms",v+V(0,0,2),1.3) end
    end
end
local function landmarks(zone,def,area)
    local group=folder(area,"Landmarks")
    local top=-(zone-1)*C.Depth
    local function metal(name,size,cf,color)
        local m=block(group,name,size,cf,color)
        m.Material=Enum.Material.Metal
        return m
    end
    for side=-1,1,2 do
        if def.theme=="factory" then
            local function cog(base,r)
                local function plate(radius,d,col)
                    metal("Wheel",V(d,radius*2,radius*2),base*rot(0,math.pi/2,0),col).Shape=Enum.PartType.Cylinder
                end
                plate(r,1.8,"ba5726")
                plate(.78*r,1.95,"382955")
                plate(.54*r,2.1,"e59528")
                plate(.26*r,2.3,"4b395a")
                for i=1,10 do
                    local a=base*rot(0,0,i*math.pi/5)
                    metal("Cog",V(.35*r,.33*r,1.65),a*CF(0,r,0),"ffae2c")
                    if i%2==0 then block(group,"Signal",V(.11*r,.18*r,2.15),a*CF(0,r*.67,0),"5bfdff","Light") end
                end
            end
            for _,z in {top-12,top-97} do
                local base=CF(side*52,24,z)*rot(0,-side*.67,0)
                metal("Column",V(4,26,4),base*CF(0,-11,-3),"262139")
                cog(base,8)
                cog(base*CF(9*side,8,.21)*rot(0,0,.29),4)
                for k=1,2 do
                    local tube=metal("Copper",V(52,1.2,1.2),CF(side*56,17+k*2,z-26)*rot(0,math.pi/2,0),"ce6842")
                    tube.Shape=Enum.PartType.Cylinder
                end
            end
        elseif def.theme=="cursed" then
            for _,z in {top-8,top-80} do
                local base=CF(side*51,0,z)*rot(0,-side*.63,0)
                for k=-1,1,2 do
                    block(group,"Pier",V(3.15,19,4),base*CF(k*9,9,0),"30224d","Stud")
                    for _,y in {2,15,19} do block(group,"Band",V(4,1.35,5),base*CF(k*9,y,0),"704999") end
                end
                for i=-6,6 do
                    local a=base*CF(0,19,0)*rot(0,0,i*math.pi/12)*CF(0,9,0)
                    block(group,"Arch",V(2.45,i==0 and 5 or 3,4.14+math.abs(i)*.08),a,i%2==0 and "694185" or "563787")
                    block(group,"Inscription",V(.4,1.5,4.2),a,"63ffe7","Light")
                end
                local jewel=block(group,"Seal",V(3.2,3.2,1),base*CF(0,20,0)*rot(0,0,math.pi/4),"ff468c","Light")
                require(R.Specimens).particles(jewel,"ec6497",5)
            end
        elseif def.theme=="celestial" then
            for j=1,4 do
                local base=CF(side*(45+j%2*6),19+7*(j%3),top-34*j)
                for k=-1,1 do
                    local puff=block(group,"Cloud",V(11,7-3*math.abs(k),9),base*CF(k*6,0,0),"fff6fb")
                    puff.Shape=Enum.PartType.Ball
                end
                local star=base*CF(0,8,0)*rot(0,-side*.7,0)
                for _,turn in {0,math.pi/2} do
                    block(group,"Star",V(1.9,10,1.9),star*rot(0,0,turn),"ffe879","Light").Shape=Enum.PartType.Ball
                end
                block(group,"Jewel",V(3,3,3),star*rot(0,0,.785),"fff5bd","Light")
            end
        elseif def.theme=="savanna" then
            -- Sun-bleached rib cages half buried along the verge.
            for _,z0 in {top-30,top-112} do
                local cx=side*57
                local spine
                for k=0,5 do
                    local z=z0-k*4.2
                    local span=10.5-math.abs(k-2.5)*1.2
                    local height=17.5-math.abs(k-2.5)*.9
                    local last
                    for i=0,8 do
                        local t=i/8*math.pi
                        local p=V(cx-side*math.cos(t)*span,math.sin(t)*height,z)
                        if last then beam(group,"Rib",last,p,1.15,"f1e4c6") end
                        last=p
                    end
                    local vertebra=V(cx,height+.5,z)
                    ball(group,"Vertebra",2.2,CF(vertebra),"f7ecd3")
                    if spine then beam(group,"Spine",spine,vertebra,1.5,"e6d5b0") end
                    spine=vertebra
                end
            end
        elseif def.theme=="frost" then
            -- Glacier crystal spires under a drifting aurora.
            for j=1,3 do
                local z=top-20-j*42
                for _,spec in {{rand(50,58),rand(16,24),0},{rand(45,49),rand(6,10),6}} do
                    local crystal=place(group,"LargeDiamond",V(side*spec[1],0,z+spec[3]),spec[2],rand(-60,60))
                    for _,v in crystal:GetChildren() do
                        v.Color=hex(j%2==0 and "a9ecff" or "d2e3ff")
                        v.Material=Enum.Material.Glass
                        v.Transparency=.12
                    end
                end
            end
            -- Aurora ribbons: stacked light beams fade softly at the ends and toward the edges.
            local anchor=block(group,"Aurora",V(.2,.2,.2),CF(side*40,60,top-C.Depth/2),"ffffff")
            anchor.Transparency=1
            local hue=ColorSequence.new({ColorSequenceKeypoint.new(0,hex("5fffc9")),ColorSequenceKeypoint.new(.55,hex("7af7ff")),ColorSequenceKeypoint.new(1,hex("9b7bff"))})
            for i=1,3 do
                local a0=Instance.new("Attachment",anchor)
                a0.WorldPosition=V(side*(28+i*6),54+i*4,top-8-i*6)
                local a1=Instance.new("Attachment",anchor)
                a1.WorldPosition=V(side*(34+i*5),57+i*3,top-C.Depth+12+i*8)
                for _,layer in {{5,.45},{10,.7},{17,.86}} do
                    local ribbon=Instance.new("Beam",anchor)
                    ribbon.Attachment0,ribbon.Attachment1=a0,a1
                    ribbon.Width0,ribbon.Width1=layer[1],layer[1]*.75
                    ribbon.CurveSize0=(i%2==0 and -16 or 16)
                    ribbon.CurveSize1=(i%2==0 and 12 or -12)
                    ribbon.Segments=24
                    ribbon.FaceCamera=false
                    ribbon.LightEmission=1
                    ribbon.LightInfluence=0
                    ribbon.Color=hue
                    ribbon.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.22,layer[2]),
                        NumberSequenceKeypoint.new(.78,layer[2]),NumberSequenceKeypoint.new(1,1)})
                end
            end
        elseif def.theme=="marble" then
            -- Colonnade gateways crowned with a gilded sun.
            for _,z in {top-26,top-104} do
                local base=CF(side*53,0,z)*rot(0,-side*.6,0)
                for k=-1,1,2 do
                    block(group,"Base",V(5,1.6,5),base*CF(k*9,.8,0),"e7e2ee").Material=Enum.Material.Marble
                    column(group,"Shaft",19,1.8,base*CF(k*9,11.1,0),"f8f5f0").Material=Enum.Material.Marble
                    block(group,"Capital",V(5,1.2,5),base*CF(k*9,21.2,0),"ffd25a").Material=Enum.Material.Metal
                    block(group,"Pediment",V(13.6,1.4,5.2),base*CF(k*5.9,25.4,0)*rot(0,0,-k*.36),"f8f5f0").Material=Enum.Material.Marble
                end
                block(group,"Architrave",V(24,2.4,5.4),base*CF(0,23,0),"f3efe8").Material=Enum.Material.Marble
                block(group,"Frieze",V(24.2,.5,5.6),base*CF(0,21.9,0),"ffd25a").Material=Enum.Material.Metal
                local sun=base*CF(0,31.5,0)
                column(group,"Sun",.7,2.8,sun*rot(math.pi/2,0,0),"ffe27a","Light")
                for i=0,11 do
                    block(group,"Ray",V(.55,2.3,.45),sun*rot(0,0,i*math.pi/6)*CF(0,4.2,0),"ffd25a","Light")
                end
            end
        elseif def.theme=="neon" then
            -- Floating light rings framing the circuit.
            for _,z in {top-30,top-100} do
                local base=CF(side*52,16,z)*rot(0,-side*.55,0)
                for i=0,23 do
                    block(group,"Arc",V(3.1,.7,.7),base*rot(0,0,i*math.pi/12)*CF(0,11,0),i%2==0 and "3df6ff" or "ff3fd6","Light")
                end
                for i=0,11 do
                    block(group,"Inner",V(3.6,.5,.5),base*rot(0,0,i*math.pi/6+.2)*CF(0,7,0),"7a62ff","Light").Transparency=.25
                end
                block(group,"Core",V(3,3,3),base*rot(.62,.785,0),"ffffff","Light")
            end
        elseif def.theme=="vault" then
            -- Black-gold treasury towers topped with emerald beacons.
            for _,z in {top-34,top-112} do
                local base=CF(side*55,0,z)*rot(0,-side*.5,0)
                block(group,"Tower",V(9,34,9),base*CF(0,17,0),"231b2b").Material=Enum.Material.Marble
                for _,y in {3,12,21,30} do
                    block(group,"Band",V(9.8,1.1,9.8),base*CF(0,y,0),"ffc93c").Material=Enum.Material.Metal
                end
                for _,k in {-1,1} do
                    for _,t in {-1,1} do
                        block(group,"Edge",V(.5,34,.5),base*CF(k*4.6,17,t*4.6),"ffd96b").Material=Enum.Material.Metal
                    end
                end
                for _,y in {7.5,16.5,25.5} do
                    block(group,"Window",V(2.2,3.6,9.3),base*CF(0,y,0),"1fe67e","Light")
                end
                local roof=block(group,"Roof",V(6.6,6.6,6.6),base*CF(0,36.4,0)*rot(.62,.785,0),"ffc93c")
                roof.Material=Enum.Material.Metal
                require(R.Specimens).particles(roof,"ffd96b",5)
                local gem=place(group,"LargeDiamond",(base*CF(0,41,0)).Position,7,30)
                for _,v in gem:GetChildren() do v.Color=hex("1fe67e") v.Material=Enum.Material.Glass end
            end
        end
    end
    -- Entrance gates frame the path into each late-game biome.
    local gate=({savanna={"c8372d","ffc04a",Enum.Material.SmoothPlastic},frost={"3a2f4a","eef8ff",Enum.Material.Wood},
        marble={"f6f2ec","ffd25a",Enum.Material.Marble},neon={"17183c","3df6ff",Enum.Material.SmoothPlastic},
        vault={"231b2b","ffc93c",Enum.Material.Marble}})[def.theme]
    if gate then
        local main,trim,finish=gate[1],gate[2],gate[3]
        local glow=def.theme=="neon" and "Light" or nil
        local function frame(name,size,cf,color,light)
            local p=block(group,name,size,cf,color,light)
            if not light then p.Material=color==main and finish or Enum.Material.Metal end
            return p
        end
        for k=-1,1,2 do
            frame("Gatepost",V(3.4,22,3.4),CF(k*47,11,top-3),main)
            frame("Footing",V(4.6,1.4,4.6),CF(k*47,.7,top-3),trim,glow)
            frame("Collar",V(4,.8,4),CF(k*47,16.6,top-3),trim,glow)
        end
        frame("Crossbar",V(98,1.3,2.4),CF(0,18.8,top-3),trim,glow)
        frame("Lintel",V(104,2.2,3),CF(0,22.6,top-3),main)
        for k=-1,1,2 do
            frame("Flare",V(10,1.6,3.6),CF(k*53.6,24.2,top-3)*rot(0,0,k*.14),main)
        end
        frame("Crown",V(98,1.4,3.6),CF(0,24.4,top-3),main)
        -- Nameplates on both faces, readable when entering and when returning.
        for _,spec in {{-1.4,-.12,Enum.NormalId.Back},{-4.6,.12,Enum.NormalId.Front}} do
            local plaque=frame("Plaque",V(16,4.4,.7),CF(0,20.9,top+spec[1]),main)
            frame("Border",V(16.9,5.3,.5),CF(0,20.9,top+spec[1]+spec[2]),trim,glow)
            local gui=Instance.new("SurfaceGui",plaque)
            gui.Face=spec[3]
            gui.CanvasSize=Vector2.new(640,176)
            gui.LightInfluence=0
            local text=Instance.new("TextLabel",gui)
            text.Size=UDim2.fromScale(.92,.78)
            text.Position=UDim2.fromScale(.04,.11)
            text.BackgroundTransparency=1
            text.Text=string.upper(def.name)
            text.TextColor3=hex(def.color)
            text.Font=Enum.Font.FredokaOne
            text.TextScaled=true
            local stroke=Instance.new("UIStroke",text)
            stroke.Color=hex("261637")
            stroke.Thickness=4
        end
    end
    if def.theme=="neon" then
        -- Circuit grid traced along the tile seams.
        for j=1,11 do
            block(group,"Grid",V(98,.05,.2),CF(0,.03,top-j*14),"3df6ff","Light").Transparency=.45
        end
        for _,x in {-42,-28,-14,14,28,42} do
            block(group,"Grid",V(.2,.05,C.Depth),CF(x,.03,top-C.Depth/2),"ff3fd6","Light").Transparency=.5
        end
    end
    if #group:GetChildren()==0 then group:Destroy() end
end
local landscape=folder(world,"Biomes")
local plazaGround,plazaFoliage=ground,foliage
for zone,def in C.Zones do
    local area=folder(landscape,def.id)
    landmarks(zone,def,area)
    ground=folder(area,"Terrain")
    foliage=folder(area,"Scenery")
    local top=-(zone-1)*C.Depth
    local colors=def.palette
    tiles(top,10,C.Depth/14,colors)
    for _,side in {-1,1} do
        for j=1,C.Depth/14 do
            local z=top-(j-.5)*14
            local h=rand(40,52)
            block(ground,"Bedrock",V(22,h+2,14),CF(side*81,h/2-1,z),colors[3+j%2],nil,true)
            block(ground,"Rim",V(24,2.4,13.94),CF(side*81,h+1.2,z),colors[5],"Stud",true)
            if j%2==1 then tree(zone,side*76,h+1,z,rand(15,27)) end
            if j%3~=0 then
                local ledge=rand(7,22)
                block(ground,"Outcrop",V(9,ledge,13),CF(side*68,ledge/2,z),colors[4])
                block(ground,"Turf",V(10,1,13.32),CF(side*68,ledge+.5,z),colors[5],"Stud")
                cluster(zone,side*66,ledge+1,z)
                if C.Zones[zone].theme=='jungle' then
                    for k=1,3 do
                        local len=rand(4,ledge)
                        block(foliage,"Ivy",V(.5,len,rand(.65,1.3)),CF(side*62.9,ledge-len/2,z+k*1.6),"429737")
                    end
                end
            end
            if j%2==1 then tree(zone,side*rand(53,60),0,z,rand(15,24)) end
            cluster(zone,side*rand(49,60),0,z+rand(-6,6))
        end
        if def.theme~="factory" then
            for j=1,6 do
                local z=top-19-(j-1)*26
                local p=block(ground,"Spring",V(8,.23,25.96),CF(side*59,.045,z),colors[6],"Stud")
                p.Material=Enum.Material.Glass
                for k=1,4 do
                    block(ground,"Ripple",V(rand(.5,2.5),.03,.22),CF(side*rand(56,62),.21,z-12+k*4.8+rand(-1.5,1.5)),"ccffff","Light")
                end
            end
        end
    end
    for side=-1,1,2 do
        for j=1,6 do
            local z=top-j*25
            if def.theme=="factory" then
                local x=side*48
                block(foliage,"Conveyor",V(5,.6,25),CF(x,.3,z),"343450","Stud")
                for k=1,6 do block(foliage,"Signal",V(5,.1,1.3),CF(x,.64,z+k*4-12)*rot(0,.35,0),colors[5]) end
            elseif def.theme=="plush" then
                place(foliage,"(Editable) Low Poly Mushrooms",V(side*47,0,z),rand(5,9),j*90)
            elseif def.theme=="cursed" then
                local height=rand(7,15)
                local x=side*48
                block(foliage,"Pillar",V(3,height,3),CF(x,height/2,z)*rot(.12,0,.05),colors[3]).Material=Enum.Material.Slate
                block(foliage,"Rune",V(3.2,.51,3.2),CF(x,height,z),colors[6],"Light")
            elseif def.theme=="savanna" then
                -- Dry grass tufts with a termite mound on alternate stops.
                for k=1,9 do
                    local blade=block(foliage,"Blade",V(.3,rand(2.2,4.4),.3),CF(side*48+rand(-1.6,1.6),0,z+rand(-1.6,1.6))*rot(rand(-.4,.4),0,rand(-.4,.4)),k%2==0 and "e2c25a" or "c9a443")
                    blade.CFrame*=CF(0,blade.Size.Y/2,0)
                end
                if j%2==0 then
                    ball(foliage,"Mound",rand(3.6,4.6),CF(side*50,.4,z+7),"c9774a")
                    for k=1,3 do
                        local spire=block(foliage,"Mound",V(1.3,rand(3.5,6),1.3),CF(side*50+rand(-.9,.9),0,z+7+rand(-.9,.9))*rot(rand(-.12,.12),0,rand(-.12,.12)),"b9683f")
                        spire.CFrame*=CF(0,spire.Size.Y/2,0)
                    end
                end
            elseif def.theme=="frost" then
                -- Lantern posts glowing over drifts of snow.
                local x=side*48
                column(foliage,"Post",7.5,.32,CF(x,3.75,z),"2f2a40").Material=Enum.Material.Wood
                block(foliage,"Arm",V(.4,.4,2.6),CF(x,7.3,z-1.1),"2f2a40").Material=Enum.Material.Wood
                block(foliage,"Lantern",V(1.3,1.7,1.3),CF(x,6.3,z-2.2),"ffcf7a","Light")
                block(foliage,"Hood",V(1.8,.4,1.8),CF(x,7.35,z-2.2),"2f2a40")
                ball(foliage,"Drift",rand(3.6,5.2),CF(x+side*1.5,-1,z+2.5),"f4faff").Material=Enum.Material.Snow
            elseif def.theme=="marble" then
                local x=side*48
                if j%2==1 then
                    -- Tiered fountain with a glowing jet.
                    column(foliage,"Basin",1.3,3.4,CF(x,.65,z),"f6f2ec").Material=Enum.Material.Marble
                    local pool=column(foliage,"Pool",.2,3.05,CF(x,1.25,z),"7fdcff")
                    pool.Material=Enum.Material.Glass
                    pool.Transparency=.2
                    column(foliage,"Stem",3.2,.55,CF(x,2.6,z),"f6f2ec").Material=Enum.Material.Marble
                    column(foliage,"Bowl",.6,1.5,CF(x,4.3,z),"ffd25a").Material=Enum.Material.Metal
                    column(foliage,"Jet",2.4,.22,CF(x,5.7,z),"bff2ff","Light").Transparency=.35
                    ball(foliage,"Spray",1.4,CF(x,7,z),"e8fbff","Light").Transparency=.45
                else
                    -- Gilded twin lamp.
                    column(foliage,"Lamppost",8,.3,CF(x,4,z),"d6ad4f").Material=Enum.Material.Metal
                    block(foliage,"Crossarm",V(.3,.3,3.3),CF(x,7.9,z),"d6ad4f").Material=Enum.Material.Metal
                    for k=-1,1,2 do ball(foliage,"Globe",1.3,CF(x,7.3,z+k*1.6),"fff1c4","Light") end
                end
            elseif def.theme=="neon" then
                -- Light bollards and floor chevrons pointing deeper.
                local x=side*48
                block(foliage,"Bollard",V(1.4,3,1.4),CF(x,1.5,z),"17183c")
                block(foliage,"Beacon",V(1.5,.5,1.5),CF(x,2.7,z),j%2==0 and "ff3fd6" or "3df6ff","Light")
                for k=0,2 do
                    local tip=V(x-side*4,.04,z+7-k*3)
                    for _,s in {-1,1} do beam(foliage,"Chevron",tip,tip+V(s*1.4,0,1.6),.35,"3df6ff","Light",.06) end
                end
            elseif def.theme=="vault" then
                -- Gold bullion pyramids beside scattered gems.
                local x=side*48
                for row=0,2 do
                    for k=0,2-row do
                        block(foliage,"Bullion",V(1.2,.8,2.6),CF(x+(k-(2-row)/2)*1.35,.4+row*.8,z),"ffc93c").Material=Enum.Material.Metal
                    end
                end
                for k=1,3 do
                    block(foliage,"Gem",V(.8,.8,.8),CF(x+rand(-2,2),.4,z+rand(2,5))*rot(.6,rand(0,3),.6),k==2 and "ff3f6e" or "1fe67e").Material=Enum.Material.Glass
                end
            end
        end
    end
    block(ground,"Threshold",V(138,.08,.56),CF(0,.02,top-.4),colors[6],"Light")
    local zoneInfo=C.Zones[zone]
    sign(world,"Zone"..zone,V(40,19,top-18),zoneInfo.name..(zone==1 and "  •  EASY" or "  •  "..require(R.Amount).fmt(zoneInfo.recommended).." SPD"),zoneInfo.color,25,76)
    task.wait()
end
ground,foliage=plazaGround,plazaFoliage
for i=-5,5 do
    local h=32+16*math.cos(i*1.75)
    block(ground,"Glacier",V(14,h,10),CF(i*14,h/2-2.14,-#C.Zones*C.Depth-5.01),"779fcc","Stud",true)
    block(ground,"Snowcap",V(13.96,3,11),CF(i*14,h-1.6,-#C.Zones*C.Depth-5.01),"e6faff","Stud")
end
for x=-70,70,14 do tree(#C.Zones,x,0,-#C.Zones*C.Depth+8,rand(20,40)) end
local depth,width=C.Plaza.depth,C.Plaza.width
tiles(depth,width/14,depth/14,{"fff7f4","f9f2f6"})
for side=-1,1,2 do
    block(ground,"Plaza wall",V(10,38,depth),CF(side*(width/2+5),18,depth/2),"b95439","Stud",true)
    block(ground,"Verge",V(9,1,depth-.08),CF(side*191,0,depth/2),"6fca4d","Stud")
    block(ground,"Cap",V(12,2,depth-.2),CF(side*201,38,depth/2),"78d740","Stud")
    block(ground,"Front",V(104,38,6),CF(side*144,18,-3),"b65435","Stud",true)
    block(ground,"Top",V(104,2,7.85),CF(side*144,38.08,-3.15),"78d740","Stud")
    for j=1,5 do
        local x=side*(94+j*17)
        local y=11+(j%3)*3.2
        block(ground,"Sandstone",V(12,y,3.7),CF(x,y/2,1.84),"bc603d","Stud")
        block(ground,"Shelf",V(12.6,1.25,4.6),CF(x,y+.625,1.95),"88cd45","Stud")
        place(foliage,"Low Poly bush",V(x,y+1.24,2.7),3.7,j*20)
    end
    for j=1,10 do
        tree(1,side*191,0,j*26,rand(14,28))
        cluster(1,side*189,.5,j*26-6)
    end
    for _,x in {59} do
        for j=1,18 do
            block(ground,"Inlay",V(.55,.09,11),CF(x*side,.045,j*14+4),"f9c781","Stud")
        end
    end
    for _,z in {32,114,151,226,264} do
        local x=side*59
        block(ground,"Planter",V(11,1.3,9),CF(x,.45,z),"eaa365","Stud")
        block(ground,"Grass",V(10,.5,8),CF(x,1.2,z),"7ddb50","Stud")
        place(foliage,"Dogwood Tree",V(x,1.4,z),17,45)
        for k=-1,1,2 do place(foliage,"Low Poly bush",V(x+k*3,1.4,z),3) end
    end
end
block(ground,"Rear",V(402,40,8),CF(0,19,284),"c06040","Stud",true)
block(ground,"Crown",V(404,2,9),CF(0,39,284),"9ae345","Stud")
for j=-18,18 do
    local x=j*10
    local y=32-3*math.cos(x*.11)
    block(ground,"Cable",V(10.6,.18,j%2==0 and .18 or .27),CF(x,y,278)*rot(0,0,math.atan(.33*math.sin(x*.11))),"392139")
    block(ground,"Bulb",V(1.3,1.8,1.3),CF(x,y-1,278),({"ff5474","fff04b","29f8ff","ae77ff"})[j%4+1],"Light").Shape=Enum.PartType.Ball
    if j%2==0 then tree(1,x,40,284,rand(14,22)) end
end
block(ground,"SafeLine",V(144,.24,1.2),CF(0,.01,0),"ff2345","Light")
for _,side in {-1,1} do
    block(ground,"Gate",V(16,11.08,2.8),CF(side*77,5.54,1.4),"995034","Stud",true)
    for _,x in {32,66} do
        block(ground,"Beacon",V(1.4,6,1.4),CF(side*x,3.04,.91),"472841","Stud")
        block(ground,"Lamp",V(1.7,1.7,1.7),CF(side*x,6,.91),"ff4360","Light")
    end
end
local pens=folder(world,"Pens")
for row=0,1 do
    for i,x in C.PenX do
        local n=i+row*#C.PenX
        local z=89+row*105
        local pen=folder(pens,tostring(n))
        local color="ffb437"
        block(pen,"Trim",V(68,.4,58),CF(x,.2,z),"9ea4b7","Stud",true)
        block(pen,"Lawn",V(66,.4,56),CF(x,.42,z),"fffaf1","Stud",true)
        for stripe=-2,2 do
            for lane=-2,2 do
                local pos=CF(x+lane*12.6,.66,z+stripe*10)
                block(pen,"Paving",V(12.54,.08,9.94),pos,(stripe+lane)%2==0 and "fff7e5" or "fffdf5","Stud")
            end
        end
        for side=-1,1,2 do
            block(pen,"Border",V(.24,.08,50),CF(x+31*side,.72,z),"ffcf74")
            block(pen,"Border",V(61.72,.08,.24),CF(x,.72,z+24.9*side),"ffcf74")
        end
        local posts={}
        local function fence(cx,cz,angle,count)
            local cf=CF(cx,0,cz)*rot(0,angle,0)
            local length=count*13
            block(pen,"Sill",V(length-1.95,1,1.55),cf*CF(0,1,0),"ffe1ae","Stud")
            block(pen,"Rail",V(length-1.95,.35,.47),cf*CF(0,3.55,0),"94512d")
            for j=0,count do
                local c=cf*CF(j*13-length/2,0,0)
                local key=math.round(c.X*2).."_"..math.round(c.Z*2)
                if posts[key] then continue end
                posts[key]=true
                block(pen,"Plinth",V(2.42,.82,2.42),c*CF(0,.94,0),"edb477","Stud")
                block(pen,"Collar",V(2.13,.37,2.13),c*CF(0,4.61,0),"f1aa42")
                block(pen,"Pier",V(1.9,4.7,1.9),c*CF(0,2.7,0),"ffdaaa","Stud")
                block(pen,"Cornice",V(2.4,.53,2.4),c*CF(0,5,0),"fff2d6","Stud")
                if j%2==0 then
                    block(pen,"Glow",V(.9,1.15,.9),c*CF(0,5.89,0),"ffed9c","Light")
                    block(pen,"Hood",V(1.38,.26,1.38),c*CF(0,6.53,0),"88472c")
                    block(pen,"Cap",V(.56,.52,.56),c*CF(0,6.9,0)*rot(0,.78,0),color)
                else
                    block(pen,"Cap",V(.88,.9,.88),c*CF(0,5.75,0)*rot(0,.78,0),color)
                end
            end
            for j=1,count*6 do
                local c=cf*CF((j-.5)*13/6-length/2,0,0)
                block(pen,"Rail",V(.28,2.4,.32),c*CF(0,2.5,0),"985635")
                block(pen,"Finial",V(.51,.57,.51),c*CF(0,3.95,0)*rot(0,.78,0),color)
            end
        end
        fence(x,z+26,0,5)
        for side=-1,1,2 do
            fence(x+side*32.5,z,math.pi/2,4)
            fence(x+side*19.5,z-26,0,2)
        end
        ring(pen,V(x,.77,z-25),4,color).Name="Gate"
        sign(pen,"Owner",V(x,9,z-26),"Open ranch","ffffff",18,64)
        local tx,tz=x+18,z-35
        local m=Instance.new("Model",pen)
        m.Name="Mill"
        local function gym(name,w,h,d,y,dz,col,angle,dx)
            local p=block(m,name,V(w,h,d),CF(tx+(dx or 0),y,tz+dz)*rot(angle or 0,0,0),col,nil,name=="Belt")
            p.Material=Enum.Material.SmoothPlastic
            return p
        end
        local function roller(name,width,r,y,dz,col)
            local p=gym(name,width,r,r,y,dz,col)
            p.Shape=Enum.PartType.Cylinder
            return p
        end
        gym("Foot",8.6,.48,13.2,.26,0,"28283f")
        gym("Frame",8.35,.86,12.65,.83,0,"e74536")
        gym("Belt",6.3,1.24,11,.85,0,"19403a")
        gym("Tread",5.86,.04,10.95,1.493,0,"249a4f")
        for j=-4,5 do gym("Stripe",5.82,.045,.78,1.527,j-.5,"55e654") end
        for _,side in {-1,1} do
            roller("Roller",6.3,.8,1,side*5.45,"27313e")
            gym("Edge",.9,.58,12.42,1.29,0,"ef5032",0,side*3.59)
            gym("Footrest",.59,.07,10.75,1.61,.12,"542e36",0,side*3.59)
            gym("Upright",.51,5.45,.64,3.83,-3.78,"d43925",-.26,side*3.58)
            gym("Socket",.81,.68,.89,1.8,-3.23,"41283b",0,side*3.58)
            gym("Part",.58,.58,6.54,4.85,-1.34,"41f656",.055,side*3.58)
            gym("Grip",.64,.64,2.03,4.71,.86,"213643",.055,side*3.58)
            gym("Part",.55,.5,.26,4.64,1.96,"55ff5f",0,side*3.58)
            gym("Brace",.43,3.95,.49,3.15,.71,"a83824",.54,side*3.58)
            for i=-2,2 do gym("Notch",.5,.08,.13,1.65,i*1.72,"f77344",0,side*3.59) end
        end
        gym("Panel",8.1,2.89,1.17,6.29,-4.95,"e7452f",-.3)
        gym("Bezel",5.28,2.53,.32,6.43,-4.31,"232338",-.3)
        gym("Screen",4.87,2.03,.22,6.5,-4.15,"15382d",-.3)
        for j=1,8 do
            local h=.27+(.16*j)
            gym("Part",.36,h,.21,5.8+h*.5,-4.18+h*.155,"52ff53",-.3,j*.53-2.37)
        end
        for side=-1,1,2 do
            gym("Button",.89,.83,.3,6.48,-4.18,side==1 and "5dff48" or "ffca29",-.3,side*3.24)
            gym("Vent",.82,.34,.31,5.77,-4.41,"512232",-.3,side*3.24)
        end
        roller("Bar",7.75,.39,4.97,-3.82,"46c83c")
        sign(pen,"Training",V(tx,9,tz-4),"Speed  +2","58eeff",16,50)
        local function board(kind,x,z,angle)
            local cf=CF(x,4.35,z)*rot(0,angle,0)
            local post=block(pen,"Stake",V(.96,1.74,.68),cf*CF(0,-3.56,0),"864123","Stud")
            post.Material=Enum.Material.Wood
            local face=block(pen,kind.."Board",V(9,5.25,.62),cf,"c36a35")
            face.Material=Enum.Material.Wood
            face.CanQuery=true
            face:SetAttribute("Kind",kind)
            face:SetAttribute("Slot",n)
            for _,side in {-1,1} do
                local edge=block(pen,"Oak",V(9.42,.34,.83),cf*CF(0,2.63*side,0),side==1 and "f69e52" or "74301e","Stud")
                edge.Material=Enum.Material.Wood
                block(pen,"Oak",V(.26,5,.79),cf*CF(4.5*side,0,0),"803b21","Stud")
                for _,h in {-1,1} do
                    local bolt=block(pen,"Rivet",V(.19,.19,.81),cf*CF(4.18*side,h*2.22,0),"ffc365")
                    bolt.Material=Enum.Material.Metal
                end
            end
        end
        board("Ranch",x-14,z-29.4,-.14)
        board("Mill",tx+9.85,tz-.5,.2)
        require(R.RanchStyle).apply(pen,1,1)
    end
end
for _,side in {-1,1} do
    local x=side*48
    local tint=side==-1 and "ff691f" or "198aff"
    local bright=side==-1 and "ffcf2a" or "39eaff"
    local booth=place(world,"Stall",V(x,0,17),9,side==-1 and 90 or -90)
    for _,v in booth:GetChildren() do
        if v.Color.R>.9 and v.Color.G>.85 then v.Color=hex("bb814b") end
    end
    for j=-6,6 do
        local z=17+j*1.35
        local col=j%2==0 and tint or "fff5da"
        block(booth,"Canvas",V(14,.46,1.35),CF(x,9.3,z)*rot(0,0,.115*side),col,"Stud")
        block(booth,"Fringe",V(.52,1.14,1.31),CF(x-side*6.79,8.07,z),col)
    end
    for _,sx in {-1,1} do
        for _,sz in {-1,1} do
            block(booth,"Timber",V(.58,9.3,.58),CF(x+sx*4.9,4.49,17+sz*6.6),"713722","Stud")
        end
    end
    block(booth,"Counter",V(3,.55,14.4),CF(x-side*4.4,3.8,17),"995027","Stud")
    block(booth,"Wall",V(10,6,14),CF(x,3,17),"542a28",nil,true).Transparency=1
    ring(world,V(x-side*9,.11,17),5.8,bright).Name=side==-1 and "ShopPad" or "TrailPad"
    sign(world,side==-1 and "ShopTitle" or "TrailTitle",V(x-side*3,13,17),side==-1 and "Drill Shop" or "Trail Shop",bright,22,82)
end
for _,side in {-1,1} do
    for j=1,3 do
        local x=side*(8+j*4)
        block(ground,"Paver",V(3.2,.09,.75),CF(x,.05,30),"ccbee0","Stud")
    end
    cluster(1,70*side,.06,9)
    tree(1,70*side,0,8,14)
end
local hall=Instance.new("Model")
hall.Name="Standings"
hall.ModelStreamingMode=Enum.ModelStreamingMode.Persistent
for i,k in {"Money","Speed","Time"} do
    local x=(i-2)*39
    local tint=({"57bb34","176cf8","ff851f"})[i]
    block(hall,"Frame",V(37,34,2),CF(x,17,274),tint,"Stud",true)
    block(hall,k,V(35,32,.4),CF(x,17,272.85),"181633",nil,true)
    block(hall,"Plinth",V(38,1,4),CF(x,.51,274),tint,"Stud",true)
    block(hall,"Strip",V(33,.29,.3),CF(x,.63,271.98),"fff1ba","Light")
end
hall.Parent=world
local board=block(world,"Board",V(28,7,.9),CF(-29,10,-1),"482551","Stud")
for _,x in {-41,-17} do block(world,"Leg",V(1,9,1),CF(x,4,-1),"7c432e") end
for _,y in {6.5,13.5} do block(world,"Trim",V(28.6,.5,1.2),CF(-29,y,-1),"ffbd27","Light") end
local face=Instance.new("SurfaceGui",board)
face.Face=Enum.NormalId.Back
face.CanvasSize=Vector2.new(900,225)
face.LightInfluence=0
local title=Instance.new("TextLabel",face)
title.Name="Timer"
title.Size=UDim2.fromScale(1,1)
title.BackgroundTransparency=1
title.Text="ANIMAL INDEX  •  CLAIM REWARDS"
title.TextColor3=hex("ffdc4a")
title.Font=Enum.Font.FredokaOne
title.TextScaled=true
Instance.new("UIStroke",title).Thickness=5
local spawnPoint=workspace.SpawnLocation
spawnPoint.Transparency=1
spawnPoint.CanCollide=false
spawnPoint:ClearAllChildren()
spawnPoint.Duration=0
spawnPoint.CFrame=CF(0,.15,24)
spawnPoint.Size=V(5,.25,5)
local old=workspace:FindFirstChild("Expedition")
require(R.Specimens).populate(world)
world.Parent=workspace
if old and old~=world then old:Destroy() end
local base=workspace:FindFirstChild("Baseplate")
if base then base:Destroy() end
workspace.CurrentCamera.CFrame=CFrame.lookAt(V(16,26,54),V(0,6,-35))
return #world:GetDescendants()
