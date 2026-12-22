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
-- Recess coincident rectangular faces on static art. Never resize gameplay colliders.
local function separateFaces(model,secondPass,scenery)
    local gapLimit=scenery and .055 or .02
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
        if scenery and (piece:FindFirstAncestor("Terrain") or piece.CanCollide or piece:FindFirstChildOfClass("SpecialMesh")) then continue end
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
                    if gap> -gapLimit and gap<.5 and overlap(face,prev) then table.insert(gaps,gap) end
                end
                table.sort(gaps)
                local shift=0
                for _,gap in gaps do
                    if gap>shift+gapLimit then break end
                    shift=gap+gapLimit+.005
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
local sky=L:FindFirstChildOfClass("Sky")
if sky then
    sky.SkyboxOrientation=V(0,145,0)
    sky.CelestialBodiesShown=false
end
local clouds=workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
clouds.Cover=.47
clouds.Density=.24
clouds.Color=hex("fff5ff")
clouds.Parent=workspace.Terrain
workspace.StreamingMinRadius=192
workspace.StreamingTargetRadius=768
L.LightingStyle=Enum.LightingStyle.Realistic
L.GlobalShadows=true
L.PrioritizeLightingQuality=true
L.ClockTime=14.2
L.GeographicLatitude=34
L.Brightness=2.58
L.ExposureCompensation=-.04
L.Ambient=hex("806f9a")
L.OutdoorAmbient=hex("98add0")
L.EnvironmentDiffuseScale=.45
L.EnvironmentSpecularScale=.22
L.ShadowSoftness=.86
L.ColorShift_Top=hex("201409")
for _,v in L:GetChildren() do if v:IsA("PostEffect") or v:IsA("Atmosphere") then v:Destroy() end end
local cc=Instance.new("ColorCorrectionEffect",L)
cc.Saturation=.105
cc.TintColor=hex("fffaff")
cc.Contrast=.025
local bloom=Instance.new("BloomEffect",L)
bloom.Intensity=.085
bloom.Size=16
bloom.Threshold=1.65
local haze=Instance.new("Atmosphere",L)
haze.Color=hex("abdfff")
haze.Decay=hex("8076d8")
haze.Density=.39
haze.Offset=.04
haze.Haze=2.04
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
    local name=theme=="jungle" and (rand(0,1)<.47 and "Palm_1" or "Tall Birch") or def.art
    local m=place(foliage,name,V(x,y,z),h,rand(-45,45))
    for _,p in m:GetDescendants() do
        if p:IsA("BasePart") and p.Color.G>p.Color.R then
            local bright=p.Position.Y>y+h*.76
            p.Color=hex(bright and pal[5] or pal[1])
            if theme=="plush" then p.Material=Enum.Material.Fabric end
        end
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
local function assembly(parent,name)
    local model=Instance.new("Model")
    model.Name=name
    model.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    model.Parent=parent
    return model
end
local function landmarks(zone,def,area)
    local landmarksRoot=folder(area,"Landmarks")
    local top=-C.entry(zone)
    local length=C.zoneDepth(zone)
    local function sites(side)
        if def.theme=="factory" then return side==1 and {top-45,top-length+63} or {top-length*.45} end
        return {top-length*.46}
    end
    local function metal(name,size,cf,color)
        local m=block(group,name,size,cf,color)
        m.Material=Enum.Material.Metal
        return m
    end
    for side=-1,1,2 do
        local group=assembly(landmarksRoot,side<0 and "West" or "East")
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
            for _,z in sites(side) do
                local base=CF(side*71,27,z)*rot(0,-side*.67,0)
                metal("Column",V(4,29,4),base*CF(0,-12.5,-3),"262139")
                cog(base,8)
                cog(base*CF(9*side,8,.21)*rot(0,0,.29),4)
                for k=1,2 do
                    local tube=metal("Copper",V(52,1.2,1.2),CF(side*74,17+k*2,z-26)*rot(0,math.pi/2,0),"ce6842")
                    tube.Shape=Enum.PartType.Cylinder
                end
            end
        elseif def.theme=="cursed" then
            for _,z in sites(side) do
                local base=CF(side*71,0,z)*rot(0,-side*.63,0)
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
                require(R.Specimens).particles(jewel,"ec6497",2)
            end
        elseif def.theme=="celestial" then
            -- One instrument and one beacon per bank, both rooted at the verge.
            local harp=CF(side*74,0,top-length*.29)*rot(0,-side*.82,0)
            for _,v in {{2,4,32,"7162b7"},{5,2,29,"ffc652"},{7,2,25,"fff5df"}} do
                block(group,"Dais",V(v[3],v[2],12),harp*CF(0,v[1],0),v[4])
            end
            local function rail(name,x,y,u,v,w,color)
                beam(group,name,(harp*CF(side*x,y,0)).Position,(harp*CF(side*u,v,0)).Position,w,color,"Metal")
            end
            rail("Pillar",-11,8,-11,52,4,"ffc452")
            rail("Soundboard",10,8,-9,48,4.6,"fff2da")
            rail("Neck",-11,53,10,42,3.8,"ffbd42")
            rail("Frame",10,42,10,8,2.4,"ffe278")
            for k=0,4 do
                local x=-6+k*3.25
                rail("String",x,40-k*6.8,x,50-k*1.72,.68,"fff2a1")
            end
            ball(group,"Finial",6,harp*CF(-11*side,55,0),"ffda65")
            local tower=CF(side*76,0,top-length*.76)
            for _,v in {{5,10,12,"7062c2"},{11,2,13,"ffc855"},{30,36,9,"fff1ff"},
                {49,2,11,"e3a038"},{53,6,9,"7675d9"},{57,2,12,"ffe17d"}} do
                column(group,"Beacon",v[2],v[3],tower*CF(0,v[1],0),v[4])
            end
            for k=0,5 do
                local frame=tower*rot(0,k*math.pi/3,0)
                block(group,"Lancet",V(4,23,1.3),frame*CF(0,32,8.85),"7675cf")
                block(group,"Apex",V(3,3,1.2),frame*CF(0,43.6,8.85)*rot(0,0,.785),"7675cf")
            end
            block(group,"North star",V(11,11,11),tower*CF(0,65,0)*rot(0,.64,.785),"ffe379","Light")
        elseif def.theme=="savanna" then
            -- Sun-bleached rib cages half buried along the verge.
            for _,z0 in sites(side) do
                local cx=side*74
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
            for _,j in {1,3} do
                local z=top-length*j/4
                for _,spec in {{rand(50,58),rand(16,24),0},{rand(45,49),rand(6,10),6}} do
                    local crystal=place(group,"LargeDiamond",V(side*(spec[1]+22),0,z+spec[3]),spec[2],rand(-60,60))
                    for _,v in crystal:GetChildren() do
                        v.Color=hex(j%2==0 and "a9ecff" or "d2e3ff")
                        v.Material=Enum.Material.Glass
                        v.Transparency=.12
                    end
                end
            end
            -- Aurora ribbons: stacked light beams fade softly at the ends and toward the edges.
            local anchor=block(group,"Aurora",V(.2,.2,.2),CF(side*58,85,top-length/2),"ffffff")
            anchor.Transparency=1
            local hue=ColorSequence.new({ColorSequenceKeypoint.new(0,hex("5fffc9")),ColorSequenceKeypoint.new(.55,hex("7af7ff")),ColorSequenceKeypoint.new(1,hex("9b7bff"))})
            for i=1,3 do
                local a0=Instance.new("Attachment",anchor)
                local depth=top-length*(side==1 and .39 or .82)-i*9
                a0.WorldCFrame=CF(-102,71+i*5,depth-27)*rot(0,.92,0)
                local a1=Instance.new("Attachment",anchor)
                a1.WorldCFrame=CF(102,68+i*4,depth+21)*rot(0,.76,0)
                for _,layer in {{13,.5},{32,.82}} do
                    local ribbon=Instance.new("Beam",anchor)
                    ribbon.Attachment0,ribbon.Attachment1=a0,a1
                    ribbon.Width0,ribbon.Width1=layer[1],layer[1]*.75
                    ribbon.CurveSize0=79+i*8
                    ribbon.CurveSize1=74+i*6
                    ribbon.Segments=24
                    ribbon.FaceCamera=true
                    ribbon.LightEmission=1
                    ribbon.LightInfluence=0
                    ribbon.Color=hue
                    ribbon.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.22,layer[2]),
                        NumberSequenceKeypoint.new(.78,layer[2]),NumberSequenceKeypoint.new(1,1)})
                end
            end
        elseif def.theme=="marble" then
            -- Marble colonnade.
            for _,z in sites(side) do
                local base=CF(side*72,0,z)*rot(0,-side*.6,0)
                for k=-1,1,2 do
                    block(group,"Base",V(5,1.6,5),base*CF(k*9,.8,0),"e7e2ee").Material=Enum.Material.Marble
                    column(group,"Shaft",19,1.8,base*CF(k*9,11.1,0),"f8f5f0").Material=Enum.Material.Marble
                    block(group,"Capital",V(5,1.2,5),base*CF(k*9,21.2,0),"ffd25a").Material=Enum.Material.Metal
                    block(group,"Pediment",V(13.6,1.4,5.2),base*CF(k*5.9,25.4,0)*rot(0,0,-k*.36),"f8f5f0").Material=Enum.Material.Marble
                end
                block(group,"Architrave",V(24,2.4,5.4),base*CF(0,23,0),"f3efe8").Material=Enum.Material.Marble
                block(group,"Frieze",V(24.2,.5,5.6),base*CF(0,21.9,0),"ffd25a").Material=Enum.Material.Metal
            end
        elseif def.theme=="vault" then
            -- Black-gold treasury towers topped with emerald beacons.
            for _,z in sites(side) do
                local base=CF(side*74,0,z)*rot(0,-side*.5,0)
                block(group,"Tower",V(9,34.4,9),base*CF(0,16.8,0),"231b2b").Material=Enum.Material.Marble
                for _,y in {3,12,21,30} do
                    block(group,"Band",V(9.8,1.1,9.8),base*CF(0,y,0),"ffc93c").Material=Enum.Material.Metal
                end
                for _,k in {-1,1} do
                    for _,t in {-1,1} do
                        block(group,"Edge",V(.5,34.4,.5),base*CF(k*4.6,16.86,t*4.6),"ffd96b").Material=Enum.Material.Metal
                    end
                end
                for _,y in {7.5,16.5,25.5} do
                    block(group,"Window",V(2.2,3.6,9.3),base*CF(0,y,0),"1fe67e","Light")
                end
                local roof=block(group,"Roof",V(6.6,6.6,6.6),base*CF(0,36.4,0)*rot(.62,.785,0),"ffc93c")
                roof.Material=Enum.Material.Metal
                require(R.Specimens).particles(roof,"ffd96b",2)
                local gem=place(group,"LargeDiamond",(base*CF(0,41,0)).Position,7,30)
                for _,v in gem:GetChildren() do v.Color=hex("1fe67e") v.Material=Enum.Material.Glass end
            end
        end
        if #group:GetChildren()==0 then group:Destroy() end
    end
    if #landmarksRoot:GetChildren()==0 then landmarksRoot:Destroy() return end
    for _,p in landmarksRoot:GetDescendants() do
        if p:IsA("BasePart") then
            p.CastShadow=false
            p.CanCollide=false
            p.CanTouch=false
            p.CanQuery=false
        end
    end
end
-- Floor, cliff and stream palettes are authored together. All zones share one sun and sky.
-- Fields: turf, bank, channel, cascade, crest, ridge, rock, light, channel material.
local landscapes={
    jungle={"4ed532","fff3bc","23d8ff","33dff7","b8ffff","21785a","733828","d7ffff"},
    valley={"ff7abf","ffccfb","29edda","20dbc8","9ffff3","483085","512578","ffedb9"},
    plush={"fff3be","fff7e2","ff79b5","ff81bb","ffd5eb","8975c6","be78a2","ffffff","Fabric"},
    cursed={"93f12b","171928","6cff32","4edd31","c4ff52","252146","382958","85ffce","Neon"},
    factory={"ff992d","392c41","ff6521","ff511b","ffcf39","373349","332335","ffda57","Neon"},
    celestial={"fff5ff","fff5bb","61c6ff","8deaff","f7ffff","5657aa","6766b4","fff7ae"},
    savanna={"ffc15a","fff2b0","2ddac6","12d3c4","98ffeb","ad4c33","a3422a","fff8c7"},
    frost={"f8fdff","c3ecff","76ceff","7ddcff","eaffff","414e92","526bb4","ffffff","Glacier"},
    marble={"fff9f1","ffcb56","45cbef","45d4f9","dcffff","8278a9","a697b6","fff7c0"},
    neon={"30ebf7","12142c","ff32cd","ff27b2","ff8bf6","292355","422175","34ffff","Neon"},
    vault={"ffca36","ffdf6e","14d196","13e299","80ffcf","362648","201727","fff193"},
}

local function landscape(zone,def,area)
    local terrain,art=folder(area,"Terrain"),folder(area,"Scenery")
    local scenery=art
    local theme,pal=def.theme,def.palette
    local turf,bank,water,flow,foam,ridge,rock,light,finish=unpack(landscapes[theme])
    local machine=theme=="factory" or theme=="neon" or theme=="vault"
    local winter=theme=="frost"
    local jungle=theme=="jungle"
    local ledges={20,21,21,18,20,19,17,20}
    local seed=Random.new(158+zone*17)
    local top=-C.entry(zone)
    local step=C.zoneDepth(zone)/8
    local function range(a,b) return seed:NextNumber(a,b) end
    local offset=0
    local function part(name,size,cf,color,surface)
        local p=block(art,name,size,cf+V(offset,0,top),color,surface)
        if surface and surface~="Stud" and surface~="Light" then p.Material=Enum.Material[surface] end
        p.CastShadow=false
        return p
    end
    local function box(name,x,y,z,w,h,d,color,surface)
        return part(name,V(w,h,d),CF(x,y,z),color,surface)
    end
    local footing=PhysicalProperties.new(Enum.Material.Plastic)
    -- One level contact surface per biome. The visible mosaic carries no physics.
    local path=block(terrain,"Path",V(176,2,C.zoneDepth(zone)),CF(0,-1,top-C.zoneDepth(zone)/2),"ffffff",nil,true)
    path.Transparency=1
    path.CastShadow=false
    path.CustomPhysicalProperties=footing
    local stretches={}
    for i=1,8 do stretches[i]=assembly(terrain,"Surface"..i) end
    local function solid(name,x,y,z,w,h,d,color,surface)
        local p=box(name,x,y,z,w,h,d,color,surface)
        p.CustomPhysicalProperties=footing
        p.CanCollide=name=="Bedrock"
        p.CanQuery=p.CanCollide
        p.Parent=p.CanCollide and terrain or stretches[math.clamp(math.ceil(-z/step),1,8)]
        return p
    end
    local function oval(name,cf,size,color)
        local p=part(name,size,cf,color)
        local m=Instance.new("SpecialMesh")
        m.MeshType=Enum.MeshType.Sphere
        m.Parent=p
        return p
    end
    -- Fit the bank and channel into the floor instead of layering thin planes on top.
    local bends={-4,-4,-1,3,7,10,10,8,4,3,5,9,10,8,4,1,-2,-2,1,5,5,2,-2,-3,-5,-7,-7,-3,1,2,-1,-4}
    local row=step/4
    local function bend(i)
        local x=bends[i]
        if theme=="neon" then return 0 end
        if machine then return math.floor(x/5)*4 end
        if not jungle and zone%2==0 then return -bends[33-i] end
        if theme=="marble" then return math.round(x/4)*3 end
        return x
    end
    local groundFinish=({plush="Fabric",marble="Marble",factory="Metal",frost="Snow"})[theme] or "SmoothPlastic"
    local groundA,groundB=jungle and "9cea52" or pal[1],jungle and "88df4e" or pal[2]
    if theme=="valley" then groundA,groundB,bank="ffcf77","ffc568","fff1be" end
    if theme=="neon" then groundA,groundB="14132b","1b1935" end
    if theme=="cursed" then groundA,groundB="29243c","34314a" end
    local function floorColor(i,col) return (math.ceil(i/2)+col)%2==0 and groundA or groundB end
    -- Both banks taper to the same centered ten-stud mouth at every border.
    local radius=theme=="neon" and 1.15 or theme=="cursed" and 3.5 or machine and 4 or 6
    local function course(i)
        local t=math.min(1,(i-1)/4,(#bends-i)/4)
        local width=5+(radius-5)*t
        if theme=="valley" then
            width+=math.max(0,6-math.abs(i-8)*1.6,5-math.abs(i-21)*1.25)
        end
        return math.round(bend(i)*t),width
    end
    for i=1,#bends do
        local x,r=course(i)
        local z=(.5-i)*row
        -- Split the terminal row, never overlay a second surface on the river.
        local neighbor=i==1 and C.Zones[zone-1] or i==#bends and C.Zones[zone+1]
        local colors=neighbor and landscapes[neighbor.theme]
        local function reach(name,cx,width,color,material,index)
            if theme=="valley" and colors and index==2 then color=landscapes.valley[2] end
            local sections=colors and 4 or 1
            local dz=row/sections
            for n=1,sections do
                local segment=solid(name,cx,-1,z+row/2-(n-.5)*dz,width,2,dz,color,material)
                if colors then
                    local t=(i==1 and sections-n or n-1)/6
                    local here,there=hex(color),hex(colors[index])
                    segment.Color=i==1 and there:Lerp(here,1-t) or here:Lerp(there,t)
                end
            end
        end
        reach("Channel",x,2*r,water,finish or "SmoothPlastic",3)
        for _,sign in {-1,1} do
            local inner=r+sign*x
            reach("Bank",sign*(inner+1),2,bank,machine and "Metal" or "SmoothPlastic",2)
            -- Short transverse runs complete the stepped shoreline at each corner.
            local a,b=0,0
            for _,dir in {-1,1} do
                local u,other=course(math.clamp(i+dir,1,#bends))
                local extend=math.max(0,sign*(u-x)+other-r)
                if dir==-1 then a=extend else b=extend end
            end
            local left=inner+2
            local col=sign==1 and 1 or 0
            local function strip(dz,len,extra)
                if extra>0 then solid("Bank",sign*(left+extra/2),-1,z+dz,extra,2,len,bank,machine and "Metal" or "SmoothPlastic") end
                local start=left+extra
                solid("Tile",sign*(start+23)/2,-1,z+dz,23-start,2,len,floorColor(i,col),groundFinish)
            end
            if a>0 then strip(row/2-1,2,a) end
            if b>0 then strip(1-row/2,2,b) end
            local head,tail=a>0 and 1 or 0,b>0 and 1 or 0
            strip(tail-head,row-2*(head+tail),0)
            if i%2==0 then
                for k=1,4 do
                    local width=k==4 and 17 or 16
                    solid("Tile",sign*(23+16*(k-1)+width/2),-1,z+row/2,width,2,row*2,
                        k==4 and theme~="valley" and (jungle and "67c73c" or pal[1]) or floorColor(i,col+k),groundFinish)
                end
            end
        end
        if theme=="neon" then
            if i%4==0 then
                for _,side in {-1,1} do box("Grid",side*42,.065,z,70,.06,.22,turf,"Light") end
            end
        elseif i%3==0 or winter and i%2==0 then
            local at=CF(x+range(-2,2),.065,z+range(-1,1))
            part("Glint",V(range(1,3),.06,.28),at*rot(0,winter and .74 or 0,0),light,"Light")
            if winter then part("Fissure",V(1.7,.058,.17),at*CF(1.55,.058,-.8)*rot(0,-.38,0),"c4faff") end
        end
    end
    if jungle then
        for _,i in {4,6,17,23,29} do
            local x,z=course(i)+(i%2==0 and 3 or -3),(.5-i)*row
            part("Lily pad",V(2.4,.11,2.4),CF(x,.09,z)*rot(0,i*.7,0),"5acf40")
            box("Lotus",x,.44,z,.69,.65,.69,"ff86cd")
            box("Lotus",x,.82,z,.36,.25,.36,"fff195")
        end
    end

    if theme=="valley" then
        -- Keep the original invisible path and boundary colliders. All dressing is static.
        local function mesh(name,x,y,z,height,color)
            local m=lib[name]:Clone()
            m:ScaleTo(m:GetScale()*height/m:GetExtentsSize().Y)
            m:PivotTo(rot(0,range(-3,3),0))
            local cf,size=m:GetBoundingBox()
            m:PivotTo(m:GetPivot()+(V(x,y+size.Y/2,top+z)-cf.Position))
            for _,p in m:GetDescendants() do
                if p:IsA("BasePart") then
                    p.Anchored=true
                    p.CanCollide=false
                    p.CanQuery=false
                    p.CanTouch=false
                    p.CastShadow=false
                    if name~="Palm_1" or p.Color.G>p.Color.R then p.Color=hex(color) end
                end
            end
            m.Parent=art
        end
        local function cactus(x,z,s)
            local base=CF(x,0,z)*rot(0,range(.45,1.3),0)
            local function pad(dx,y,h,w,angle,color)
                oval("Prickly pear",base*CF(dx*s,y*s,0)*rot(0,0,angle),V(w,h,w*.79)*s,color)
            end
            pad(0,3,7,3.8,0,"22ad77")
            pad(-2,5,4.6,2.6,.57,"60d74c")
            pad(1.7,7,5.6,3,-.48,"91e83b")
            for k=-1,1 do
                pad(2.6+k*.78,9.8,2,1.24,-k*.68,k==0 and "ffb516" or "ff2872")
            end
        end
        local function shrine(side,z,h)
            local root=CF(side*80,0,z)*rot(0,-side*math.pi/2,0)
            local function stone(name,x,y,d,w,a,b,c,angle)
                part(name,V(w,a,b),root*CF(x,y,d)*rot(0,0,angle or 0),c)
            end
            for _,k in {-1,1} do
                stone("Plinth",k*10,2,0,8,4,9,"e49042")
                stone("Pillar",k*10,h/2,0,5,h,6,"ffe2a0")
                stone("Faience",k*10,h-4,0,5.4,2,6.4,"008c99")
                stone("Capital",k*10,h-1,0,7,4,8,"ffb731")
                stone("Corbel",k*6,h-2,0,4,9,5,"ffcf79",k*-.76)
            end
            stone("Lintel",0,h+2,0,30,4,8,"ffdc90")
            stone("Frieze",0,h+5,0,32,2,9,"0e999c")
            stone("Cornice",0,h+7,0,34,2,10,"ffba39")
            stone("Sun",0,h+4,5,9,9,2,"ff980f",math.pi/4)
            stone("Heart",0,h+4,6.2,5.8,5.8,1,"23f0da",math.pi/4)
            stone("Spring",0,h/2,0,12,h,3,flow)
            stone("Silk",-3,h*.48,1.6,2,h*.96,.35,"72ffff")
            stone("Basin",0,.125,5,17,.25,13,water)
            for k=-2,2 do
                oval("Spray",root*CF(k*2.7,.5,2.5),V(4,range(2,5),4),foam)
            end
        end
        for _,side in {-1,1} do
            local heights=side<0 and {26,48,64,39,33,57,76,31} or {43,30,37,72,56,32,46,54}
            for i,peak in heights do
                local z=(.5-i)*step
                art=assembly(scenery,(side<0 and "West" or "East")..i)
                local h=math.floor(peak*.38)
                local wall=solid("Bedrock",side*99,23,z,22,50,step,"d87742")
                local face=Instance.new("BlockMesh",wall)
                face.Scale=V(1,(h+2)/50,1)
                face.Offset=V(0,(h-48)*.5,0)
                local function mesa(x,dz,w,d,a,angle,c)
                    local cf=CF(side*x,0,z+dz)*rot(0,angle,0)
                    part("Sandstone",V(w,a,d),cf*CF(0,a/2,0),c)
                    part("Ochre",V(w+.6,2.3,d+.6),cf*CF(0,a-4,0),"ef9049")
                    part("Sunlit ledge",V(w+2,2.6,d+2),cf*CF(0,a,0),"ffc36a")
                end
                mesa(111,0,range(30,40),(i==1 or i==8) and step-8 or step+1,peak,range(-.16,.16),i%2==0 and "c75538" or "df6939")
                mesa(92,range(-3,3),range(15,21),step*.89,h,range(-.28,.28),"ec8747")
                if peak>50 then
                    mesa(97,-6,14,16,peak*.72,.31,"ee7843")
                    mesh("Palm_1",side*110,peak+1,z,range(18,30),"91e92f")
                end
                if i%3~=1 then
                    local stone=lib["Rock 1"]:Clone()
                    local p=stone:FindFirstChildWhichIsA("MeshPart")
                    p.Size=V(16,h+9,13)
                    p.CFrame=CF(side*88,h*.42,top+z+5)*rot(.14,i,-side*.11)
                    p.Color=hex("f8984e")
                    p.Anchored=true
                    p.CanCollide=false
                    p.CanTouch=false
                    p.CanQuery=false
                    p.CastShadow=false
                    stone.Parent=art
                end
                local gate=side<0 and i==5 or side>0 and i==3
                if gate then
                    shrine(side,z,side<0 and 29 or 21)
                elseif (i+side)%3==0 then
                    for k=1,2 do
                        local a=k==1 and 16 or 7
                        box("Broken column",side*74,a/2,z+k*9-13,5,a,5,"ffdc91")
                        box("Band",side*74,a-1,z+k*9-13,5.6,1.5,5.6,"1fa198")
                    end
                else
                    mesh("Palm_1",side*range(68,76),-.35,z,range(26,39),i%2==0 and "5ee438" or "22cc79")
                    if peak<55 then mesh("Palm_1",side*79,-.3,z-7,17,"a1ed28") end
                end
                local verge=side*range(64,71)
                if gate or peak>43 then
                    mesh("Palm_1",verge,-.35,z+(gate and -11 or 9),range(19,28),"6eef32")
                    mesh("Low Poly bush",verge,-.7,z+(gate and -10 or 8),6,"22b45d")
                end
                if not gate then
                    mesh("Rock 1",side*85,-3,z-5,range(10,17),"db693c")
                    mesh("Low Poly bush",side*79,-1,z-6,7,"28bd69")
                end
                local x=side*range(55,64)
                local dz=z+range(-8,8)
                if gate then dz=z+11 end
                if (i+side*2)%3~=0 then cactus(x,dz,range(.9,1.48)) end
                mesh("Rock 1",x+side*6,-1,dz+2,range(4,8),"f0974f")
                mesh("Low Poly bush",x+side*3,-.4,dz-2,range(3,6),"65d930")
                mesh("Grass",x-side*3,-.2,dz+2,range(2,4),"b3e934")
            end
        end
        -- Dress the existing banks in place. Keep all terrain and river instances intact.
        local function dressOasis()
            seed=Random.new(572)
            local function move(m,x,y,z,height,tilt)
                m:ScaleTo(m:GetScale()*height/m:GetExtentsSize().Y)
                m:PivotTo(rot(0,x*.74,tilt or 0))
                local pivot,size=m:GetBoundingBox()
                m:PivotTo(m:GetPivot()+(V(x,y+size.Y/2,top+z)-pivot.Position))
            end
            local function relocate(group,name,index,x,y,z,height,tilt)
                local matches={}
                for _,obj in group:GetChildren() do
                    if obj.Name==name and obj:GetPivot().Position.Y<45 then table.insert(matches,obj) end
                end
                table.sort(matches,function(a,b) return a:GetExtentsSize().Y>b:GetExtentsSize().Y end)
                move(matches[index],x,y,z,height,tilt)
            end
            local w,e=scenery.West5,scenery.East3
            -- A terraced spring replaces the western duplicate of the sun gate.
            art=w
            for _,p in w:GetChildren() do
                if table.find({"Sun","Heart","Frieze","Cornice","Lintel","Pillar","Faience","Corbel","Capital","Plinth"},p.Name) then
                    p:Destroy()
                end
            end
            local z=-step*4.5
            w.Spring.Size=V(3,24,12)
            w.Silk.Size=V(.35,21,2)
            box("Spillway",-86,22,z,11,4,16,"ec8747")
            box("Crest",-84.5,24,z,12,.54,12,foam)
            for _,spec in {{-84,0,9,24},{-82,-2,-10,21},{-76,-2,10,14},{-71,-1,-8,8}} do
                mesh("Rock 1",spec[1],spec[2],z+spec[3],spec[4],"d87742")
            end
            for _,spec in {{-83,22,6,6},{-80,18,-9,5},{-74,10,10,6},{-70,-1,-7,7}} do
                mesh("Low Poly bush",spec[1],spec[2],z+spec[3],spec[4],"22b45d")
            end
            w.Spring.CFrame=CF(-76,12,top+z)
            w.Silk.CFrame=CF(-74.4,10.5,top+z-3)
            w.Crest.Size=V(16,.54,12)
            w.Crest.Position=V(-82,24,top+z)
            w.Basin.Size=V(19,.25,17)
            w.Basin.CFrame=CF(-72,.125,top+z)
            for _,p in w:GetChildren() do
                if p.Name=="Spray" then p.CFrame+=V(5,0,0) end
            end
            box("Terrace",-76,5,z,10,10,14,"d87742")
            box("Lip",-74,10,z,9.5,.65,13,foam)
            box("Cascade",-70,5,z,1.6,10,12,flow)
            box("Veil",-69,4.6,z+3,.5,9.2,3,water)
            box("Veil",-69.1,4.9,z-2,.4,9.8,1,foam)
            for k=-2,2 do
                oval("Mist",CF(-68,1,z+k*2.7),V(4,3.8-k%2,4),foam)
            end
            local ivy=R.OreVisuals.JadeBloom.Ivy
            for _,spec in {{-76,20,7,9},{-75,17,-8,6},{-74,11,9,7}} do
                local vine=ivy:Clone()
                move(vine,spec[1],spec[2]-spec[4],z+spec[3],spec[4])
                vine.Parent=w
            end
            -- Group trees into groves and leave stretches of exposed stone.
            relocate(scenery.East1,"Palm_1",1,68,-1,-17,35,.23)
            relocate(scenery.East1,"Palm_1",2,76,-.7,-10,12,-.1)
            relocate(scenery.East4,"Palm_1",2,64,-.8,-84,16,-.18)
            relocate(scenery.East4,"Palm_1",1,72,-1,-82,33,.25)
            relocate(scenery.West2,"Palm_1",1,-73,-1,-43,36,-.19)
            relocate(scenery.West2,"Palm_1",3,-65,-.4,-28,13,.1)
            relocate(scenery.West3,"Palm_1",1,-78,-1,-57,20,.17)
            relocate(scenery.West6,"Palm_1",1,-72,-1,-134,32,-.27)
            relocate(scenery.East7,"Palm_1",1,77,-1,-174,28,.32)
            relocate(scenery.East7,"Palm_1",2,65,-.6,-168,14,-.12)
            relocate(scenery.East6,"Palm_1",1,81,-.6,-143,21,-.12)
            relocate(scenery.East6,"Palm_1",2,59,-.3,-151,10,.07)
            for _,group in {scenery.East2,scenery.West6,scenery.East8} do
                for _,p in group:GetChildren() do
                    if p.Name=="Prickly pear" then p:Destroy() end
                end
            end
            art=scenery.West3
            cactus(-64,-56,.57)
            art=scenery.East6
            cactus(56,-135,.61)
            cactus(65,-144,1.56)
            for _,group in {scenery.East4,scenery.West6,scenery.West7} do
                for _,p in group:GetChildren() do
                    if p.Name=="Palm_1" and p:GetPivot().Position.Y>45 then p:Destroy() end
                end
            end
            -- Fallen colonnade, leaning relics and a single sun needle.
            for _,spec in {{scenery.East2,1.49,2.1},{scenery.West1,-.28,7},{scenery.West4,-1.38,3},
                    {scenery.East5,.18,7.2},{scenery.West7,.74,5},{scenery.East8,-1.52,2}} do
                local group,angle,height=unpack(spec)
                for _,p in group:GetChildren() do
                    if p.Name=="Broken column" or p.Name=="Band" then
                        local high=p.Position.Y>7
                        if high then
                            local at=CF(p.Position.X,height,p.Position.Z)*rot(0,angle*.47,angle)
                            p.CFrame=at*CF(0,p.Name=="Band" and 7 or 0,0)
                        elseif group==scenery.East2 or group==scenery.West7 then
                            p:Destroy()
                        end
                    end
                end
            end
            art=scenery.East5
            local at=CF(79,0,-103)*rot(0,.35,0)
            for _,q in {{2,4,10,"d87742"},{5,2,8,"ffb731"},{15,18,6,"ffe2a0"},{25,2,6.4,"008c99"},{27,2,5,"ffb731"}} do
                part("Sun needle",V(q[3],q[2],q[3]),at*CF(0,q[1],0),q[4])
            end
            part("Sunstone",V(4,4,4),at*CF(0,30,0)*rot(.62,0,.785),"23f0da")
            art=e
            for _,side in {-1,1} do
                for j=1,3 do
                    local h=({6,9,4})[j]
                    box("Temple silk",75,23-h/2,-step*2.5+side*(11+j),.4,h,.96,"008c99")
                    box("Gold fringe",75,23-h,-step*2.5+side*(11+j),.5,.7,1,"ffb731")
                end
            end
        end
        dressOasis()
        return
    end

    local function tree(x,y,z,s,yaw)
        local root=CF(x,y,z)*rot(0,yaw,0)
        local function piece(name,offset,size,color,finish)
            return part(name,size*s,root*CF(offset*s),color,finish)
        end
        piece("Trunk",V(0,5,0),V(2.6,10.2,2.6),"854126")
        piece("Roots",V(0,1,0),V(3.9,2,3.8),"713625")
        for _,side in {-1,1} do
            part("Fork",V(1.7,6,1.7)*s,root*CF(V(side*2.35,7.6,0)*s)*rot(0,0,-side*.82),"9b502c")
        end
        piece("Crown",V(0,12,0),V(11,5.5,10),"219840","Stud")
        piece("Crown",V(0,15,0),V(8.5,3.4,8),"6ede32","Stud")
        piece("Crown",V(-4.9,11.3,.5),V(6,4.7,7),"44c42a","Stud")
        piece("Crown",V(4.5,12,-.7),V(5.8,5.2,8.5),"63d62c","Stud")
        piece("Crown",V(.8,11.8,4),V(6.6,4.4,4),"4cd532","Stud")
        piece("Sunlit leaves",V(-1,17,1),V(5.5,1.3,5.5),"a5ef3d","Stud")
    end
    local function palm(x,y,z,s)
        local root=CF(x,y,z)*rot(0,range(0,6),0)
        local tip=root
        for i=1,3 do
            local lean=tip*rot(0,0,i==1 and .18 or -.14)
            part("Palm",V(2.1-i*.22,4.7,2.1-i*.22)*s,lean*CF(0,2.2*s,0),i==2 and "b96130" or "95502b")
            tip=lean*CF(0,4.4*s,0)
        end
        for i=1,7 do
            local leaf=tip*rot(0,i*math.pi*2/7,0)*rot(i%2==0 and .73 or .3,0,0)
            local col=i%2==0 and "98ed31" or "32cd46"
            part("Frond",V(3,.8,4.6)*s,leaf*CF(0,0,-2*s),col,"Stud")
            local bend=leaf*CF(0,0,-4*s)*rot(-.81,0,0)
            part("Frond",V(3.7,.74,4.6)*s,bend*CF(0,0,-2.1*s),i%2==0 and "69de2d" or "22b44a","Stud")
            part("Tip",V(2,.68,2.8)*s,bend*CF(0,0,-4.13*s)*rot(-.6,0,0)*CF(0,0,-1.25*s),"2dba37")
        end
        for i=1,3 do
            oval("Fruit",tip*rot(0,i*2.09,0)*CF(0,-s,1.22*s),V(1.8,2.2,1.8)*s,"ff9926")
        end
    end
    local function bloom(x,y,z,s,color)
        local base=CF(x,y,z)*rot(0,range(0,6),0)
        for k=1,5 do
            local angle=base*rot(0,k*1.257,0)
            part("Leaf",V(.92,.56,2.8)*s,angle*rot(.5,0,0)*CF(0,0,-1.25*s),k%2==0 and "51bf29" or "1c9c46")
            part("Petal",V(.86,.61,1.34)*s,angle*CF(0,1.6*s,0)*rot(.38,0,0)*CF(0,0,-.8*s),color)
        end
        part("Pollen",V(1,1.15,1)*s,base*CF(0,2*s,0),"ffdb34")
    end
    -- Reuse a silhouette at three scales, from ground clusters to the high skyline.
    local function accent(x,y,z,s,variant)
        local at=CF(x,y,z)*rot(0,range(-.34,.34),0)
        local function piece(name,dx,dy,dz,w,h,d,color,mat,roll)
            return part(name,V(w,h,d)*s,at*CF(dx*s,dy*s,dz*s)*rot(0,0,roll or 0),color,mat)
        end
        local function disc(name,dy,r,h,color,mat)
            local p=piece(name,0,dy,0,h,2*r,2*r,color,mat,math.pi*.5)
            p.Shape=Enum.PartType.Cylinder
            return p
        end
        local function puff(dx,dy,dz,w,h,d,col)
            return oval("Tuft",at*CF(dx*s,dy*s,dz*s),V(w,h,d)*s,col)
        end
        if jungle then
            tree(x,y,z,s,range(-.5,.5))
        elseif theme=="plush" then
            disc("Spool",4.7,1.28,9.5,"ffa777","Wood")
            for k=1,5 do
                local t=k*math.pi*.4
                puff(4*math.cos(t),11+3.9*math.sin(t),0,6.4,6.4,5.6,variant and "ff799f" or "6ae1ef")
            end
            local button=piece("Button",0,11,0,4.4,7.2,7.2,"fff09b","Fabric")
            button.CFrame=button.CFrame*rot(0,math.pi*.5,0)
            button.Shape=Enum.PartType.Cylinder
            for _,u in {-1,1} do
                piece("Thread",0,11,0,.7,4,4.65,"e27386","Fabric",u*.79)
            end
        elseif theme=="cursed" then
            piece("Withered trunk",0,6.5,0,2.8,13.2,2.7,"251d3c","Wood",.08)
            for _,u in {-1,1} do
                local h=9+u*1.6
                piece("Fork",u*3,h,0,1.6,7,1.7,"37214c","Wood",-u*.92)
                piece("Thorn",u*5.4,h+4.2,0,1.3,5,1.3,"4b2a5a","Wood",.18*u)
                piece("Wisp",u*5.9,h+7,0,1.5,2.8,1.6,variant and "4cffce" or "ff488c","Light",u*.3)
            end
            piece("Hollow",0,6,1.4,.74,2,.48,"ff5898","Light")
        elseif theme=="factory" then
            disc("Furnace",5,4,10,"51506c","DiamondPlate")
            disc("Stack",13,2.6,8,"353047","Metal")
            for i=1,4 do disc("Hoop",i*4.2,i<3 and 4.35 or 3,.9,i==4 and light or turf,i==4 and "Light" or "Metal") end
            for i=-1,1 do
                piece("Vent",i*1.8,6,3.82,.85,2.6,.68,"ff7724","Light")
            end
        elseif theme=="celestial" or theme=="marble" then
            disc("Plinth",1.3,3.6,2.6,theme=="marble" and "faf5fe" or "8683da","Marble")
            disc("Gilt rim",2.7,3.86,.6,"ffcc4b","Metal")
            if theme=="marble" then
                disc("Cypress",7.4,2.95,9.4,"128a79")
                puff(0,12,0,5.9,11.2,5.9,variant and "34b589" or "1e9e84")
                disc("Laurel",6.4,3.07,.42,"ffd772","Metal")
            else
                piece("Starlight",0,9,0,3.6,9,3.6,"ffdd64","Light",.73)
                piece("Starlight",0,9,0,3.35,9.3,3.35,"fff5ad","Light",-.73)
                for k=-1,1 do
                    for n=1,3 do piece("Wing",k*(3+n*1.48),8+n,0,1.66,4+n,1.8,"fff7fa","Stud",-k*.34) end
                end
            end
        elseif theme=="savanna" then
            if variant then
                disc("Baobab",5,2,10,"9f4b29","Wood")
                for k=-1,1 do
                    piece("Bough",k*2.7,9,0,1.4,6,1.4,"8c4026","Wood",-.94*k)
                    puff(5*k,12.5-math.abs(k)*1.6,0,10,5,11,k==0 and "ced342" or "9fb333")
                end
            else
                disc("Cactus",7,1.9,14,"35ab6c")
                for _,k in {-1,1} do
                    piece("Arm",k*2.6,6+k,0,4,2.6,2.6,"2e905c",nil,k*.45)
                    piece("Arm",k*4,8.5+k,0,2.6,5.4,2.6,"45b66b")
                    puff(k*4,11.5+k,0,2.8,1.8,2.8,"ff5960")
                end
            end
        elseif winter then
            disc("Pine",4.1,1.3,8.2,"664560")
            for i=1,4 do
                local w=15-i*2.65
                local cf=at*CF(0,(i*3.2+1.5)*s,0)*rot(0,i*.62,0)
                part("Spruce",V(w,3.9,w)*s,cf,variant and "145570" or "21828c")
                part("Powder",V(w+.45,1.65,w+.45)*s,cf*CF(0,1.54*s,0),"f4fdff","Snow")
            end
            piece("Snowtip",0,17,0,2.45,3.4,2.45,"e1fdff","Snow")
        elseif theme=="neon" then
            for k=-1,1 do
                local h=k==0 and 18 or k==1 and 13 or 9
                piece("Tower",k*3.5,h*.5,k*.6,3.45,h,4,"191537","Metal")
                piece("Trace",k*3.5,h*.5,k*.6+2.08,.64,h-.8,.25,k==0 and turf or water,"Light")
                piece("Beacon",k*3.5,h,k*.6,3.58,.65,4.1,k==0 and water or turf,"Light")
            end
        elseif theme=="vault" then
            disc("Onyx",4.5,3.6,9,"251f37","Marble")
            for k=1,3 do disc("Gold",k*3,3.86,.69,"ffc233","Metal") end
            for k=-1,1 do
                piece("Emerald",k*2,11.8-math.abs(k),0,2.3,k==0 and 7 or 5,2.4,k==0 and "4dffba" or "15c694",nil,-k*.32)
            end
        end
    end

    local function cascade(side,z,h)
        local x=side*66
        box("Lip",side*70,h-.42,z,9.76,1.14,10.22,flow,finish)
        for k=-1,1 do
            local cx=x+side*math.abs(k)*.68
            box("Falls",cx,h/2+.065,z+k*3.3,2,h-.13,3.3,k==0 and water or flow,finish)
            local len=range(5,12)
            box("Veil",cx-side*1.13,h-len/2,z+k*3.3-.75,.24,len,.6,foam,finish)
            if winter then
                part("Icicle",V(1.25,range(6,13),1.25),CF(cx-side*1.7,h-2,z+k*3.3)*rot(0,.75,0),foam,"Glacier")
            end
        end
        if machine then
            box("Spillway",side*67,h+1.5,z,6,3,14,rock,"Metal")
            box("Indicator",side*63.9,h+1.5,z,.35,.75,11,light,"Light")
        end
        for i=1,3 do
            local w=i==2 and 11 or 8
            box("Pool",side*(70-w/2),.088,z+(i-2)*6,w,.176,6,water,finish)
        end
        for i=1,6 do
            local f=CF(x-side*range(1,3),.65,z-7+i*2)
            if winter or machine then
                part("Shard",V(1.45,range(2,5),1.32),f*rot(range(-.65,.65),.7,0),i%2==0 and foam or flow,finish)
            else
                oval("Foam",f,V(3,range(1.8,3.5),3),i%2==0 and foam or flow)
            end
        end
    end
    local wallFinish=machine and "Metal" or theme=="plush" and "Fabric" or theme=="marble" and "Marble" or nil
    for _,side in {-1,1} do
        -- Translate the whole bank, keeping trees, foam and structures at their original scale.
        offset=side*18
        local factory=theme=="factory"
        local firstFall=factory and (side==1 and 2 or 4) or (jungle and 2 or 2+zone%2)
        for i=1,8 do
            local z=(.5-i)*step
            art=assembly(scenery,(side<0 and "West" or "East")..i)
            local j=(not factory or side==1) and i or 9-i
            local h=ledges[j]
            local high=({36,39,34,32,31,37,35,38})[j]+range(-2.8,3.8)
            local back=({56,52,48,55,59,50,53,57})[j]+range(-4,6)
            if not factory then
                h=math.max(jungle and 18 or 11,ledges[j]+math.round(6*math.sin(zone*2+i*1.6)))
                back=({43,66,34,47,78,40,67,48})[1+(i+zone)%8]
            end
            local edge=70
            local cliff=jungle and (j%2==0 and "9c512f" or "aa5932") or pal[3+j%2]
            local wall=solid("Bedrock",side*81,23,z,22,50,step,cliff,wallFinish)
            local face=Instance.new("BlockMesh")
            face.Scale=V(1,(h+2)/50,1)
            face.Offset=V(0,(h-48)*.5,0)
            face.Parent=wall
            -- End the first tier behind the plaza fascia. Each outer layer recedes
            -- farther so its exposed end cannot share a plane with another layer.
            local function tier(name,cx,y,w,height,inset,color,surface)
                local front=i==1 and inset or inset*.28
                local rear=i==8 and inset*.3 or -inset*.28
                box(name,side*cx,y,z+(rear-front)*.5,w,height,step-front-rear,color,surface)
            end
            tier("Stratum",77.7,h-2,16,3,.18,rock,wallFinish)
            tier("Rim",77,h,18,2.7,.45,turf,groundFinish)
            if factory then
                tier("Bluff",86+i*.12,high/2,16,high,1.3,jungle and "bc623a" or pal[4],wallFinish)
                tier("Shelf",85,high,20,2.5,1.7,jungle and "6ae336" or turf,groundFinish)
                tier("Ridge",103+j*.22,back/2-.5,23,back+1,7.8,ridge,wallFinish)
                tier("Ridge cap",102,back,26,3,7.4,jungle and "53c649" or turf,groundFinish)
                if i%2==0 then
                    local peak=back+range(10,26)
                    box("Mesa",side*134,peak/2-1,z+7,42,peak+2,40,ridge,wallFinish)
                    box("Mesa cap",side*134,peak,z+7,45,3,41,jungle and "65d459" or turf,groundFinish)
                end
            else
                -- Large silhouettes read from the previous biome. Keep the foreground open.
                local function mass(name,x,y,dz,w,height,d,color,surface)
                    box(name,side*x,y,z+dz,w,height,d,color,surface)
                end
                local focus=i==3 or i==6
                if jungle then
                    mass("Outcrop",96,back*.36,0,31,back*.72,step-.4,ridge)
                    if focus or i==1 or (jungle and i==8) then
                        accent(side*95,back*.72,z,focus and 2.6 or 1.65,i==3)
                    end
                elseif theme=="plush" or theme=="celestial" then
                    local felt=theme=="plush"
                    if (felt and (focus or i==1 or i==8)) or (not felt and (i==2 or i==5 or i==8)) then
                        for k=-1,1 do
                            local height=k==0 and (felt and 73 or 61) or 36
                            oval(felt and "Quilt" or "Cloudbank",CF(side*(100+k*5),h-4,z+k*step*.61),
                                V(43,height,step*1.48),felt and (k==0 and "ff94c3" or "ffc6df") or (k==0 and "fffaff" or "cdcfff"))
                        end
                    end
                    if felt and focus then accent(side*74,h+1.35,z,2.05,i==3) end
                elseif theme=="savanna" then
                    local peak=focus and 85 or back*.76
                    mass("Butte",99,peak/2,0,34,peak,step*.92,ridge)
                    if focus or i==1 then
                        mass("Sandstone",98,peak-7,0,36,4,step*.95,"ec803e")
                        mass("Cornice",98,peak,0,39,4,step*.98,turf)
                        accent(side*92,peak+2,z,2,i~=6)
                    end
                elseif winter or theme=="cursed" then
                    for _,k in (focus and {-1,0,1} or {0}) do
                        local height=back*(k==0 and 1.26 or .87)
                        local base=CF(side*(95+k*5),0,z+k*step*.33)*rot(k*.18,.24,-side*.09)
                        part("Pinnacle",V(21,height,step*.56),base*CF(0,height/2,0),k==0 and ridge or rock,wallFinish)
                        part("Crest",V(22,6,step*.57),base*CF(0,height,0),winter and turf or pal[4],winter and "Snow" or nil)
                        if winter and k==0 and (focus or i==1) then
                            part("Summit",V(16,16,step*.42),base*CF(0,height+7,0)*rot(0,0,.785),turf,"Snow")
                        end
                    end
                elseif theme=="marble" or theme=="vault" then
                    local marble=theme=="marble"
                    local height=focus and 81 or (i<5 and 45 or 54)
                    mass("Gallery",107,height/2,0,28,height,step,ridge,wallFinish)
                    mass("Entablature",96,height,0,31,4,step,"ffc958","Metal")
                    for _,d in (focus and {-1,1} or (i==1 or i==8) and {0} or {}) do
                        column(art,"Pillar",height,4,CF(side*81+offset,height/2,top+z+d*step*.34),marble and turf or rock).CastShadow=false
                        mass("Capital",81,height-3,d*step*.34,10,3,10,"ffce56","Metal")
                    end
                    if focus then
                        part("Inlay",V(3,14,14),CF(side*92.5,height*.68,z)*rot(.785,0,0),marble and water or flow,"Light")
                    end
                end
            end
            for k=1,(winter or jungle or theme=="cursed") and i%3~=2 and 4 or 0 do
                if theme~="cursed" and range(0,1)<.34 then continue end
                local drop=machine and 3+k%2*4 or range(2,winter and 9 or 6)
                local width=machine and 1.15 or range(1.7,3.8)
                box("Fringe",side*68.22,h-drop/2,z+(k-3)*step*.17,1.35,drop,width,
                    jungle and (k%3==0 and "6fe833" or "43d732") or turf,machine and "Metal" or nil)
            end
            if theme=="neon" then
                local height=back+16
                local x=side*80
                local cz=z-step*.16
                box("Skyline",side*104,back*.45,z+step*.14,18,back*.9,step*.65,ridge,"Metal")
                local hue=i%3==1 and water or turf
                local span=i==3 and 29 or i==6 and 24 or 17
                box("Highrise",x,height/2,cz,16,height,span,"13132c","Metal")
                for _,d in {-1,1} do
                    box("Facade",x-side*8.15,height/2,cz+d*(span/2-1.5),.7,height,1.08,hue,"Light")
                end
                for k=1,(i==3 or i==6) and 4 or 0 do
                    box("Window",x-side*8.2,height-k*4,cz,.5,1.25,9,hue,"Light")
                end
                box("Rail",side*68.9,2,z,1.2,.85,step,hue,"Light")
            elseif theme=="cursed" and i%2==1 then
                for k=1,3 do
                    local len=range(3,13)
                    box("Slime",side*67.4,h-len/2,z+(k-3)*step*.17,1.65,len,range(1,3),turf,"Light")
                end
            end
            if j==firstFall or (zone>=7 and i==7) then
                cascade(side,z,h+1.4)
            elseif jungle and (j==3 or j==6) then
                -- Recessed grotto framed by stepped basalt and hanging vines.
                box("Grotto",side*(edge-.2),4,z,.6,8,14,"3b2128")
                box("Grotto",side*(edge-.22),9,z,.61,2,10,"3b2128")
                for _,d in {-1,1} do
                    box("Stone",side*(edge-1.85),3.7,z+d*7.7,4.1,7.6,2.6,"77402a")
                    box("Stone",side*(edge-1.82),8.65,z+d*5.96,4.2,2.42,3.7,"945237")
                    box("Moss",side*(edge-2.25),9.98,z+d*6.4,4,.86,3.8,"75dd32","Stud")
                    box("Ivy",side*(edge-4.1),8.8,z+d*6.7,.7,3,1,"42ca32")
                end
                if j==3 then
                    -- A sabre-toothed fossil above the hollow.
                    local function bone(name,dx,y,dz,w,height,depth,col)
                        box(name,side*(edge-dx),y,z+dz,w,height,depth,col or "ffedbe","Stud")
                    end
                    bone("Brow",3.1,14.4,0,6.6,3.8,12.4)
                    bone("Muzzle",4.4,10.6,0,6.6,3.2,10.7)
                    bone("Nose",7.8,10.25,0,.4,1.5,2,"643935")
                    bone("Crest",3,16.9,0,5.6,1.5,8.5,"fff5d5")
                    for _,d in {-1,1} do
                        bone("Cheek",3.3,11.4,d*6,5.4,4.5,3.6,"eacc99")
                        bone("Socket",6.4,13.4,d*3.75,.6,3.1,3.1,"50302c")
                        bone("Brow",6.5,15.2,d*3.75,1,1.15,4.2)
                        bone("Fang",6.4,7.3,d*4.25,2,4.3,1.65,"fff8df")
                        bone("Fang",6.2,4.55,d*4.25,1.36,1.25,1.2,"fff8df")
                        bone("Tooth",6.6,8.5,d*1.35,1.4,1.2,1.6,"fff8df")
                    end
                else
                    box("Keystone",side*(edge-2),11,z,4.2,2.1,9,"a55c36")
                    box("Moss",side*(edge-2.5),12.5,z,4.3,1.25,10,"84ee39","Stud")
                end
                for k=1,3 do
                    local base=CF(side*(edge-5),1,z+4+k*1.4)*rot(.42-k*.25,0,.24)
                    part("Amber",V(1.4,2+k%2,1.4),base,"ffab21","Stud")
                    part("Amber tip",V(1.1,.65,1.1),base*CF(0,1.2+k%2*.5,0),"ffe053","Light")
                end
            elseif jungle and (j==1 or j==5 or j==8 and side==1) then
                palm(side*57,0,z,range(.96,1.24))
            elseif factory and (i==4 or i==7) then
                accent(side*58,0,z,1.18,true)
            elseif not jungle and theme~="celestial" and (i==1 or i==6) then
                accent(side*57,0,z+step*.18,i==1 and 1.25 or 1.65,i==1)
            end
            if factory then
                if i==1 or i==4 or i==7 then accent(side*85,high+1.25,z,1.35,true) end
            elseif theme~="celestial" and theme~="plush" and (i==4 or i==8) then
                accent(side*73,h+1.35,z,1.56,i==4)
            end
            if theme=="celestial" or i==3 or i==6 or (not jungle and i~=2 and i~=5 and i~=8) then continue end
            if jungle then
                for k=1,2 do
                    local b=range(2.6,5.6)
                    local x=side*range(55,59)
                    part("Basalt",V(b,b*.85,b*.95),CF(x,b*.31,z-6-k*1.3)*rot(.15,range(.1,2),-.18),k%2==0 and "82989b" or "67707c","Stud")
                    box("Fern",x-side*2,b*.36,z-8-k*.85,b,b*.7,b*.8,k%2==0 and "5fcb27" or "34b638","Stud")
                end
                for k=1,2 do
                    local base=CF(side*(51+k%2*3),0,z+(k-1.5)*9)
                    for n=-1,1 do
                        local blade=base*rot(.12*k,n*.7,.61*n)*CF(0,1.1,0)
                        part("Understory",V(.96,3+k%2,.86),blade,n==0 and "aeeb28" or "349d37","Stud")
                    end
                end
                bloom(side*49,0,z-8,range(.8,1.24),j%2==0 and "ff5462" or "fff8e4")
                bloom(side*53,0,z+9,range(.65,1),j%2==0 and "ff9733" or "ff5a96")
            else
                local base=CF(side*51,0,z+(i==1 and -3 or 8))*rot(0,i*.7,0)
                for k=-1,1 do
                    local col=k==0 and pal[7] or turf
                    local ht=k==0 and 4 or 2.4
                    if theme=="plush" then
                        oval("Candy",base*CF(1.7*k,ht*.31,k),V(2.6,ht,2.6),k==0 and foam or pal[7])
                    elseif machine then
                        part("Relay",V(1.7,ht,1.7),base*CF(k*1.92,ht*.5,0),rock,"Metal")
                        part("Inset",V(1.8,.52,1.8),base*CF(k*1.92,ht,0),col,"Light")
                    else
                        part("Cluster",V(1.45,ht,1.55),base*CF(k*1.36,ht*.4,0)*rot(0,.27,-k*.43),col,winter and "Glacier" or "Stud")
                    end
                end
            end
        end
    end
    offset=0
    art=scenery
    if theme=="factory" then
        for _,side in {-1,1} do
            art=assembly(scenery,"Crane")
            local base=CF(side*73,56,-C.zoneDepth(zone)*.64+side*25)
            part("Crane",V(5,76,6),base*CF(0,-18,0),rock,"DiamondPlate")
            part("Gantry",V(44,4,5),base*CF(-side*10,12,0),"ff9626","Metal")
            for k=1,6 do
                part("Hazard",V(2,4.52,5.25),base*CF(-side*k*5,12,0)*rot(0,0,-.4),"292441")
            end
            for _,k in {-1,1} do
                part("Cable",V(.55,14,.55),base*CF(-side*28+k*4,3,0),"222132")
            end
            part("Crucible",V(12,9,10),base*CF(-side*28,-7,0),"413644","Metal")
            part("Smelt",V(12.6,2,10.6),base*CF(-side*28,-4,0),"ff7627","Light")
        end
    end
    if not jungle then return end
    -- One arch, drawn in six strips instead of overlapping transparent domes.
    local sky=box("Sunbow",0,19,-C.zoneDepth(zone)*.8,1,1,1,"ffffff")
    sky.Transparency=1
    for i,c in {"ff5864","ffad3e","fff153","67ef77","39d9ff","a773ff"} do
        local r=127-i*3.35
        local a,b=Instance.new("Attachment"),Instance.new("Attachment")
        a.CFrame=CF(-r,0,0)*rot(0,0,math.pi/2)
        b.CFrame=CF(r,0,0)*rot(0,0,-math.pi/2)
        a.Parent=sky
        b.Parent=sky
        local arc=Instance.new("Beam")
        arc.Attachment0=a
        arc.Attachment1=b
        arc.Width0=3.6
        arc.Width1=3.6
        arc.CurveSize0=1.14*r
        arc.CurveSize1=1.14*r
        arc.FaceCamera=false
        arc.Segments=44
        arc.Transparency=NumberSequence.new(.16)
        arc.Color=ColorSequence.new(hex(c))
        arc.LightEmission=.15
        arc.LightInfluence=0
        arc.Parent=sky
    end
end

-- Local treatment after the common landscape pass. Preserve the shared border samples.
local function cursedDistrict(area,zone)
    local V,CF,H=Vector3.new,CFrame.new,Color3.fromHex
    local depth,start=C.zoneDepth(zone),-C.entry(zone)
    local colors={Pool="a40924",Foam="ff4656",Lip="c41b34",Veil="fa3448",Falls="980e29",
        Rim="442036",Slime="80122e",Fringe="542337",Glint="ff6971",Cluster="64304c",
        Wisp="ff4654",Hollow="ed344e",Inscription="f26367",Seal="ff284e",Band="552a43"}
    for _,p in area:GetDescendants() do
        if not p:IsA("BasePart") then continue end
        if p.Name=="Channel" then
            local d=start-p.Position.Z
            local mix=math.clamp((math.min(d,depth-d)-depth/256)/(depth/40),0,1)
            p.Color=p.Color:Lerp(H("ab0925"),mix)
        elseif colors[p.Name] then
            p.Color=H(colors[p.Name])
        end
    end
    local rng=Random.new(4407)
    local stone={"494353","3d394b","514857","423c52"}
    for _,side in {-1,1} do
        for i=1,6 do
            local tower=Instance.new("Model")
            tower.Name="Derelict"
            tower.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
            local ledge=(side<0 and "West" or "East")..({1,2,3,5,6,7})[i]
            local rim=area.Scenery[ledge].Rim
            tower:SetAttribute("Wall",ledge)
            local floors=({9,13,10,15,12,8})[side==1 and i or 7-i]
            local h=floors*6
            local w=({24,28,21})[i%3+1]
            local base=CF(rim.Position+V(0,rim.Size.Y/2+1.6,0))*CFrame.Angles(0,-side*math.pi/2,0)
            local concrete=stone[rng:NextInteger(1,#stone)]
            local function piece(name,x,y,f,a,b,c,color,roll)
                local p=Instance.new("Part")
                p.Name=name
                p.Anchored=true
                p.CanCollide=false
                p.CanQuery=false
                p.CanTouch=false
                p.CastShadow=false
                p.Material=name=="Ember" and Enum.Material.Neon or Enum.Material.Concrete
                p.Color=H(color)
                p.Size=V(a,b,c)
                p.CFrame=base*CF(x,y,f)*CFrame.Angles(0,0,roll or 0)
                p.Parent=tower
                return p
            end
            -- A recessed dark core shows through the damaged concrete frame.
            piece("Footing",0,-1.13,0,w+1.9,1.42,17.96,"332e40")
            piece("Plinth",0,-.24,0,w+1.52,.62,17.86,concrete)
            local core=piece("Shell",0,h/2,0,w,h,15,"191927")
            for k=-2,2 do
                local lost=k==side and 6 or k==-2 and 3 or 0
                piece("Pier",k*w*.24,(h-lost)/2,7.77,k==0 and 2.8 or 1.56,h-lost,1.18,concrete)
            end
            for floor=1,floors do
                local y=floor*6
                local broken=floor==floors-1 or floor%6==i%4
                local cut=broken and w*.33 or 0
                piece("Slab",side*cut/2,y-.95,7.56,w+.78-cut,2.1,1.34,concrete)
                if broken then
                    piece("Fracture",-side*w*.32,y-1.92,8.35,w*.32,.74,1.25,concrete,side*.34)
                elseif floor%4==1 then
                    piece("Board",w*.12*side,y-3.98,7.96,w*.24,.59,.39,"64404a",.48*side)
                end
                if floor==3+i%3 or floor==floors-2 then
                    piece("Ember",-w*.36*side,y-3.47,7.56,2.64,.52,.19,"ff5637")
                end
            end
            for _,edge in {-1,1} do
                for k=-1,1 do
                    piece("Return",edge*(w/2+.11),h/2,k*6,1,h,2.2,concrete)
                end
                for j=1,math.floor(floors/2) do
                    piece("Landing",edge*(w/2+.15),j*12-1,0,1.38,2.42,15.2,concrete)
                end
            end
            piece("Roof",side*w*.22,h+2,-1,w*.52,5,11,concrete)
            for k=1,4 do
                local height=rng:NextNumber(2,10)
                piece("Rebar",-side*(1+k*1.94),h+height*.5-.4,5,.31,height,.34,"211f2c",rng:NextNumber(-.18,.18))
            end
            if i%2==0 then
                piece("Antenna",side*5,h+11,0,.53,15,.53,"211f2c",.12)
                piece("Aerial",side*5-.6,h+16,0,7,.38,.43,"211f2c",.12)
            end
            local a=Instance.new("Attachment",core)
            a.Position=V(0,1,14)
            local mist=Instance.new("ParticleEmitter")
            mist.Name="FacadeMist"
            mist.Texture="rbxasset://textures/particles/smoke_main.dds"
            mist.Color=ColorSequence.new(H("82778a"),H("675775"))
            mist.LightInfluence=.33
            mist.Rate=1
            mist.Lifetime=NumberRange.new(7,9)
            mist.Speed=NumberRange.new(.85,1.7)
            mist.Rotation=NumberRange.new(0,360)
            mist.RotSpeed=NumberRange.new(-4,4)
            local p=a.WorldPosition
            local z=math.clamp(p.Z,start-depth+42,start-42)
            a.WorldPosition=V(p.X,p.Y,z)
            local width=math.min(96,1.38*math.min(start-z,z-start+depth))
            mist.Size=NumberSequence.new(width*.7,width)
            mist.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.26,.74),
                NumberSequenceKeypoint.new(.68,.78),NumberSequenceKeypoint.new(1,1)})
            mist.Parent=a
            tower.Parent=area.Scenery
        end
    end
end

local function volcanicAscent(area,zone)
    local start=-C.entry(zone)
    local road,art=folder(area,"Terrain"),folder(area,"Scenery")
    local rng=Random.new(121210)
    local function rock(name,x,y,d,w,h,l,color,angle,solid)
        local p=block(art,name,V(w,h,l),CF(x,y,start-d)*(angle or CF()),color,nil,solid)
        p.Material=Enum.Material.Basalt
        return p
    end
    local function glow(name,x,y,d,w,h,l,color,angle)
        local p=block(art,name,V(w,h,l),CF(x,y,start-d)*(angle or CF()),color,"Light")
        p.CastShadow=false
        return p
    end
    local function plume(p,rate,size,velocity)
        local e=Instance.new("ParticleEmitter")
        e.Texture="rbxasset://textures/particles/sparkles_main.dds"
        e.Color=ColorSequence.new(hex("fff58c"),hex("ff3905"))
        e.LightEmission=1
        e.LightInfluence=0
        e.Lifetime=NumberRange.new(1.3,2.6)
        e.Speed=NumberRange.new(velocity*.65,velocity)
        e.Acceleration=V(0,-velocity*.56,0)
        e.SpreadAngle=Vector2.new(29,29)
        e.Size=NumberSequence.new(size,0)
        e.Rate=rate
        e.Parent=p
    end
    local function stream(a,b,width)
        local mid=(a+b)/2
        local axis=CFrame.lookAt(mid,b)
        for i,col in {"ff3a08","ffb522"} do
            local p=block(art,"Magma",V(width*(i==1 and 1 or .49),i==1 and .18 or .21,(a-b).Magnitude+.32),axis,col,"Light")
            p.CastShadow=false
        end
    end
    local function level(d) return C.floorY(start-d) end
    local function xAt(d) return 10*math.sin(d*.044)+4*math.sin(d*.127) end
    local function deck(a,b)
        local h0,h1=level(a),level(b)
        local len=math.sqrt((b-a)^2+(h1-h0)^2)
        local pose=CF(0,(h0+h1)/2,start-(a+b)/2)*rot(math.atan2(h1-h0,b-a),0,0)
        local p=block(road,"Runway",V(116,2,len+.025),pose*CF(0,-1,0),"33232b","Stud",true)
        p.Material=Enum.Material.Slate
        local rows=math.max(1,math.round(len/14))
        for j=1,rows do
            local t=(j-1)/rows
            local z=a+(b-a)*t
            local nextZ=a+(b-a)*j/rows
            for i=-4,3 do
                local tile=block(art,"Paver",V(14.43,.055,len/rows-.05),pose*CF((i+.5)*14.5,.008,len*(.5-t-.5/rows)),(i+j)%2==0 and "513039" or "442934","Stud")
                tile.CastShadow=false
            end
            stream(V(xAt(z),level(z)+.14,start-z),V(xAt(nextZ),level(nextZ)+.14,start-nextZ),3.7)
        end
    end
    for step=0,3 do
        local from=106*step
        local cuts={0,8,56,64,106}
        for i=1,4 do deck(from+cuts[i],from+cuts[i+1]) end
        for side=-1,1,2 do
            local y=(step+1)*12
            local d=from+53
            rock("Cliff",side*68,y+9,d,20,52,106,"251825",nil,true)
            for tier=0,2 do
                local x=side*(70+tier*13)
                local top=y+15+tier*14
                rock("Terrace",x,top/2-5,d,21,top+10,105.8,tier%2==0 and "492231" or "301929")
                glow("Hot seam",x,top-2,d,21.3,.74,105.9,"fa4316")
                rock("Crust",x,top,d,22,2,106,"693036")
            end
            for i=1,7 do
                local z=from+7+(i-1)*15
                local base=level(z)
                local high=rng:NextNumber(6,23)
                local x=side*rng:NextNumber(55,59)
                local yaw=rot(0,rng:NextNumber(-.3,.3),0)
                rock("Column",x,base+high/2-2,z,9,high+4,12,"251724",yaw)
                rock("Cap",x,base+high,z,9.5,1.3,12.5,"69333b",yaw)
                if i%2==0 then
                    glow("Fissure",x-side*4.6,base+high*.5,z,1.4,high,1.5,"ff5716")
                    local vent=glow("Vent",side*49,base+.43,z,4,.65,4,"ff8f17")
                    plume(vent,5,1.7,12)
                    for n=1,3 do
                        local h=rng:NextNumber(3,8)
                        local tilt=rot(.13*n,n,.21*side)
                        rock("Obsidian",side*(48+n),base+h*.4,z+n*1.46,2.5,h,2.6,"201522",tilt)
                        glow("Fracture",side*(48+n),base+h*.64,z+n*1.46,2.56,.36,2.66,"ff4512",tilt)
                    end
                end
            end
            -- Crooked silhouettes and hanging embers along the upper shelves.
            for j=1,2 do
                local x,z=side*(70+13*(j-1)),from+22+j*31
                local foot=y+16+14*(j-1)
                rock("Charred trunk",x,foot+7,z,2.3,15,2.3,"251320",rot(0,0,.14*side))
                for n=1,6 do
                    local a=n*math.pi/3+.7*step
                    local leaf=rock("Ash palm",x-side+5*math.cos(a),foot+14,z+5*math.sin(a),11,1.6,3.8,n%2==0 and "823725" or "492126",rot(0,a,-.26))
                    if n%2==0 then glow("Coal",leaf.Position.X,foot+12,z+5*math.sin(a),1.1,2,1.1,"ff9724") end
                end
            end
        end
    end
    local finish=C.zoneDepth(zone)
    rock("Caldera rim",0,46,finish+4,210,35,8,"251526",nil,true)
    -- Layered octagonal cone and branching incandescent flows behind the playable rim.
    local summit=finish+113
    for i=0,10 do
        local radius=109-i*8
        local y=46+i*10
        for j=0,3 do
            rock("Stratum",0,y,summit,radius*2,12,radius*.84,i%2==0 and "291524" or "40202a",rot(0,j*math.pi/4,0))
        end
    end
    for n=-3,3 do
        local prev
        for i=10,0,-1 do
            local a=n*.395+.045*math.sin(i*1.7+n)
            local r=119-i*8
            local point=V(r*math.sin(a),52+i*10,start-summit+r*math.cos(a))
            if prev then stream(prev,point,n==0 and 8 or 4.5) end
            prev=point
        end
    end
    local crater=glow("Crater",0,154,summit,5,68,68,"ffaf19",rot(0,0,math.pi/2))
    crater.Shape=Enum.PartType.Cylinder
    plume(crater,43,6,56)
    local smoke=Instance.new("ParticleEmitter")
    smoke.Texture="rbxasset://textures/particles/smoke_main.dds"
    smoke.Color=ColorSequence.new(hex("ff6121"),hex("3b1622"))
    smoke.Size=NumberSequence.new(42,105)
    smoke.Transparency=NumberSequence.new(.35,1)
    smoke.Speed=NumberRange.new(21,27)
    smoke.Lifetime=NumberRange.new(4,6)
    smoke.Rate=5
    smoke.RotSpeed=NumberRange.new(-16,16)
    smoke.EmissionDirection=Enum.NormalId.Right
    smoke.Parent=crater
    crater:FindFirstChildOfClass("ParticleEmitter").EmissionDirection=Enum.NormalId.Right
    local sign=rock("Gate",0,22,6,112,5,5,"381d28")
    local gui=Instance.new("SurfaceGui",sign)
    gui.Face=Enum.NormalId.Back
    gui.CanvasSize=Vector2.new(2048,96)
    local title=Instance.new("TextLabel",gui)
    title.Size=UDim2.fromScale(1,1)
    title.BackgroundTransparency=1
    title.Font=Enum.Font.GothamBlack
    title.TextScaled=true
    title.Text="12    •    VOLCANIC ASCENT"
    title.TextColor3=hex("ffbb57")
    for side=-1,1,2 do
        rock("Pillar",side*53,11,6,7,23,7,"351d2c")
        glow("Rune",side*53,11,2.4,1,18,.4,"ff5920")
    end
end

local biomes=folder(world,"Biomes")
for zone,def in C.Zones do
    local area=folder(biomes,def.id)
    if def.id=="volcano" then volcanicAscent(area,zone) continue end
    landscape(zone,def,area)
    landmarks(zone,def,area)
    if def.theme=="cursed" then cursedDistrict(area,zone) end
    for _,v in area:GetDescendants() do
        if v:IsA("Part") then
            v.TopSurface=Enum.SurfaceType.Smooth
            v.BottomSurface=Enum.SurfaceType.Smooth
        end
    end
    separateFaces(area,false,true)
    task.wait()
end
-- The final wall belongs to the treasury, not the snow biome.
local endWall=folder(biomes.volcano,"Treasury")
for i=-6,6 do
    local h=34+10*math.cos(i*1.75)
    local z=-C.RouteLength-5
    block(endWall,"Onyx",V(14,h,10),CF(i*14,h/2-2,z-5),"261d38","Stud",true).CastShadow=false
    block(endWall,"Gilt",V(13.8,2,11),CF(i*14,h-1.6,z-5),"ffc63d","Light").CastShadow=false
    block(endWall,"Seal",V(6,6,1.4),CF(i*14,h*.5,z)*rot(0,0,.785),"24ebb4","Light").CastShadow=false
end
local depth,width=C.Plaza.depth,C.Plaza.width
tiles(depth,width/14,depth/14,{"fff7f4","f9f2f6"})
for side=-1,1,2 do
    block(ground,"Plaza wall",V(10,38,depth),CF(side*(width/2+5),18,depth/2),"b95439","Stud",true)
    block(ground,"Verge",V(9,1,depth-.08),CF(side*191,0,depth/2),"6fca4d","Stud")
    block(ground,"Cap",V(12,2,depth-.2),CF(side*201,38,depth/2),"78d740","Stud")
    block(ground,"Front",V(86,38,6),CF(side*153,18,-3),"b65435","Stud",true)
    block(ground,"Top",V(86,2,7.85),CF(side*153,38.08,-3.15),"78d740","Stud")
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
block(ground,"SafeLine",V(177,.24,1.2),CF(0,.01,0),"ff2345","Light")
for _,side in {-1,1} do
    block(ground,"Beacon",V(1.4,6,1.4),CF(side*86,3.04,.91),"472841","Stud").CastShadow=false
    block(ground,"Lamp",V(1.7,1.7,1.7),CF(side*86,6,.91),"ff4360","Light").CastShadow=false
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
    cluster(1,94*side,.06,9)
    tree(1,94*side,0,8,14)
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
local board=block(world,"Board",V(28,7,.9),CF(-130,26,1),"482551","Stud")
board.CastShadow=false
for _,y in {22.5,29.5} do block(world,"Trim",V(28.6,.5,1.2),CF(-130,y,1),"ffbd27","Light").CastShadow=false end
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
