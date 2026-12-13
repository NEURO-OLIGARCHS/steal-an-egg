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
local function place(parent,name,pos,height,yaw)
    local m=lib[name]:Clone()
    m:ScaleTo(height/m:GetExtentsSize().Y)
    m:PivotTo(CF(pos+V(0,height/2,0))*rot(0,math.rad(yaw or 0),0))
    m.Parent=parent
    return m
end
local function ring(parent,pos,r,tint)
    local p=block(parent,"Inlay",V(.1,r*2,r*2),CF(pos)*rot(0,0,math.pi/2),tint,"Light")
    p.Shape=Enum.PartType.Cylinder
    p.Transparency=.28
    return p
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
L.ClockTime=13.7
L.GeographicLatitude=22
L.Brightness=2.35
L.Ambient=hex("9994be")
L.OutdoorAmbient=hex("b3bad5")
L.EnvironmentDiffuseScale=.45
L.EnvironmentSpecularScale=.35
L.ShadowSoftness=.32
for _,v in L:GetChildren() do if v:IsA("PostEffect") or v:IsA("Atmosphere") then v:Destroy() end end
local cc=Instance.new("ColorCorrectionEffect",L)
cc.Saturation=.12
cc.Contrast=.025
local bloom=Instance.new("BloomEffect",L)
bloom.Intensity=.18
bloom.Size=20
bloom.Threshold=1.65
local haze=Instance.new("Atmosphere",L)
haze.Color=hex("c8eaff")
haze.Decay=hex("779adc")
haze.Density=.19
haze.Offset=.1
haze.Haze=1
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
        local chimney=block(foliage,"Boiler",V(6,h,6),c*CF(0,h/2,0),pal[3],nil)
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
    local name=theme=="jungle" and (rand(0,1)<.47 and "Palm_1" or "Tall Birch") or def.art
    local m=place(foliage,name,V(x,y,z),h,rand(-45,45))
    if theme=="valley" then
        for _,p in m:GetDescendants() do
            if p:IsA("BasePart") and p.Color.R>p.Color.G*1.32 then p.Color=hex(rand(0,1)<.5 and "ff52b9" or "ba5bff") end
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
    if theme=="cursed" or theme=="celestial" then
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
                cog(base*CF(9*side,8,0)*rot(0,0,.29),4)
                for k=1,2 do
                    local tube=metal("Copper",V(52,1.2,1.2),CF(side*56,17+k*2,z-26)*rot(0,math.pi/2,0),"ce6842")
                    tube.Shape=Enum.PartType.Cylinder
                end
            end
        elseif def.theme=="cursed" then
            for _,z in {top-8,top-80} do
                local base=CF(side*51,0,z)*rot(0,-side*.63,0)
                for k=-1,1,2 do
                    block(group,"Pier",V(3,19,4),base*CF(k*9,9,0),"30224d","Stud")
                    for _,y in {2,15,19} do block(group,"Band",V(4,1.35,5),base*CF(k*9,y,0),"704999") end
                end
                for i=-6,6 do
                    local a=base*CF(0,19,0)*rot(0,0,i*math.pi/12)*CF(0,9,0)
                    block(group,"Arch",V(2.45,i==0 and 5 or 3,4),a,i%2==0 and "694185" or "563787")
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
            block(ground,"Rim",V(24,2.4,14),CF(side*81,h,z),colors[5],"Stud",true)
            if j%2==1 then tree(zone,side*76,h+1,z,rand(15,27)) end
            if j%3~=0 then
                local ledge=rand(7,22)
                block(ground,"Outcrop",V(9,ledge,13),CF(side*68,ledge/2,z),colors[4])
                block(ground,"Turf",V(10,1,13),CF(side*68,ledge,z),colors[5],"Stud")
                cluster(zone,side*66,ledge+.5,z)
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
                local p=block(ground,"Spring",V(8,.12,26),CF(side*59,.04,z),colors[6],"Stud")
                p.Material=Enum.Material.Glass
                for k=1,4 do
                    block(ground,"Ripple",V(rand(.5,2.5),.03,.22),CF(side*rand(56,62),.13,z+rand(-11,11)),"ccffff","Light")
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
    block(ground,"Glacier",V(15,h,10),CF(i*14,h/2-2,-#C.Zones*C.Depth-4),"779fcc","Stud",true)
    block(ground,"Snowcap",V(15.3,3,11),CF(i*14,h-2,-#C.Zones*C.Depth-4),"e6faff","Stud")
end
for x=-70,70,14 do tree(#C.Zones,x,0,-#C.Zones*C.Depth+8,rand(20,40)) end
tiles(140,14,10,{"fff4e8","f1e8f9"})
for _,side in {-1,1} do
    block(ground,"Promenade",V(1,.08,106),CF(side*8,.025,77),"ffc76e","Stud")
    for j=1,7 do
        local x=side*52
        local z=39+j*12
        if j%4~=0 then
            place(foliage,"Low Poly bush",V(x,0,z),2.6)
            place(foliage,"Grass",V(x+2,0,z+1),1.6)
            if j%2==1 then place(foliage,"Dogwood Tree",V(x,0,z),12,j*35) end
        end
    end
end
for _,side in {-1,1} do
    block(ground,"Plaza wall",V(10,30,140),CF(side*103,14,70),"bd694b",nil,true)
    for j=1,6 do tree(1,side*98,29,j*22,rand(14,25)) end
end
block(ground,"Rear",V(202,32,8),CF(0,15,142),"a95640",nil,true)
for j=-16,16 do
    local x=j*5
    local y=28-4*math.cos(x*.17)
    local color=({"ff5474","fff04b","29f8ff","ae77ff"})[j%4+1]
    block(ground,"Cable",V(5.2,.2,.2),CF(x,y,136)*rot(0,0,math.atan(.68*math.sin(x*.17))),"392139")
    block(ground,"Bulb",V(.96,1.3,.96),CF(x,y-1,136),color,"Light").Shape=Enum.PartType.Ball
end
for j=-5,5 do tree(1,j*15,30,142,rand(15,27)) end
block(ground,"SafeLine",V(144,.24,1.2),CF(0,.01,0),"ff2345","Light")
for _,side in {-1,1} do
    block(ground,"Gate",V(16,12,3),CF(side*77,5,0),"995034","Stud",true)
    for _,x in {32,66} do
        block(ground,"Beacon",V(1.4,6,1.4),CF(side*x,3,0),"472841","Stud")
        block(ground,"Lamp",V(1.7,1.7,1.7),CF(side*x,6,0),"ff4360","Light")
    end
end
local pens=folder(world,"Pens")
for row=0,1 do
    for i,x in C.PenX do
        local n=i+row*4
        local z=65+row*48
        local pen=folder(pens,tostring(n))
        local color=({"ff9848","1fbeff","f858a0","895aff"})[i]
        block(pen,"Trim",V(36,.4,29),CF(x,.2,z),color,"Stud",true)
        block(pen,"Lawn",V(35,.4,28),CF(x,.42,z),"b5e974","Stud",true)
        for _,side in {-1,1} do
            for k=-2,2 do place(pen,"fence1",V(x+side*16.8,.5,z+k*5.4),4.15) end
            for j=1,2 do place(pen,"fence1",V(x+side*(8.1+(j-1)*5.45),.5,z-13.4),4.15,90) end
            for j=1,3 do place(pen,"fence1",V(x+side*(2.7+(j-1)*5.45),.5,z+13.4),4.15,90) end
            block(pen,"Post",V(1.3,5,1.3),CF(x+side*5,3,z-13.4),"773e2a","Stud")
            block(pen,"Light",V(1.5,1.35,1.5),CF(x+side*5,6,z-13.4),"ffed93","Light")
            block(pen,"Cap",V(1.85,.5,1.85),CF(x+side*5,6.85,z-13.4),color,"Stud")
        end
        ring(pen,V(x,.69,z-11),4,color).Name="Gate"
        sign(pen,"Owner",V(x,8.5,z-13),"Open ranch","ffffff",14,45)
        local tx,tz=x+11,z-3
        local m=place(pen,"x3 Treadmill",V(tx,.62,tz),5,180)
        m.Name="Mill"
        block(m,"Belt",V(5,1.2,9.2),CF(tx,1.2,tz),"243953","Stud",true)
        block(m,"Panel",V(2.6,.9,.16),CF(tx,4.76,tz-4.62),"1c2846")
        for j=-2,2 do block(m,"Stripe",V(4.8,.07,.33),CF(tx,1.84,tz+j*1.72),"7dff53","Light") end
        for j=1,4 do block(m,"Gauge",V(.39,.13+j*.12,.16),CF(tx-1.42+j*.56,4.53+j*.06,tz-4.49),"95ff7a","Light") end
        sign(pen,"Training",V(tx,7,tz-4),"Speed  +1","58eeff",12,29)
        cluster(1,x+13,.6,z+10)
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
        block(booth,"Canvas",V(14,.46,1.355),CF(x,9.3,z)*rot(0,0,.115*side),col,"Stud")
        block(booth,"Fringe",V(.52,1.14,1.355),CF(x-side*6.79,8.07,z),col)
    end
    for _,sx in {-1,1} do
        for _,sz in {-1,1} do
            block(booth,"Timber",V(.58,9,.58),CF(x+sx*4.9,4.5,17+sz*6.6),"713722","Stud")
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
title.Text="STARFALL  •  30:00"
title.TextColor3=hex("ffdc4a")
title.Font=Enum.Font.FredokaOne
title.TextSize=82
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