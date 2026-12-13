local R=game.ReplicatedStorage
local C=require(R.Balance)
local lib=R.Library
local V,CF,rot,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local S={}
local N=require(R.Amount)
function S.label(model,offset,title,tint,range,width)
    local p=Instance.new("Part")
    p.Name="Marker"
    p.Anchored=true
    p.CanCollide=false
    p.CanQuery=false
    p.CanTouch=false
    p.Transparency=1
    p.Size=V(.1,.1,.1)
    p.CFrame=CF(offset)
    p.Parent=model
    local gui=Instance.new("BillboardGui",p)
    gui.Name="Info"
    gui.Size=UDim2.fromOffset(width or 184,80)
    gui.MaxDistance=range or 42
    gui.LightInfluence=0
    local function line(name,content,color,y,h)
        local text=Instance.new("TextLabel",gui)
        text.Name=name
        text.Position=UDim2.fromScale(0,y)
        text.Size=UDim2.fromScale(1,h)
        text.BackgroundTransparency=1
        text.TextScaled=true
        text.Font=Enum.Font.FredokaOne
        text.TextColor3=hex(color)
        text.Text=content
        local stroke=Instance.new("UIStroke",text)
        stroke.Thickness=2.7
        stroke.Color=hex("251732")
        return text
    end
    line("Title",title,tint,0,.34)
    line("Detail","","ffffff",.35,.27)
    return gui
end
function S.particles(part,tint,rate)
    local e=Instance.new("ParticleEmitter")
    e.Texture="rbxasset://textures/particles/sparkles_main.dds"
    e.Color=ColorSequence.new(hex(tint))
    e.Lifetime=NumberRange.new(.45,1.1)
    e.Speed=NumberRange.new(1.2,3)
    e.SpreadAngle=Vector2.new(45,45)
    e.LightEmission=.75
    e.Rate=rate
    e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.4,.8),NumberSequenceKeypoint.new(1,0)})
    e.Parent=part
    return e
end
function S.egg(id)
    local spec=C.Rocks[id]
    local egg=lib.GoldenEgg:Clone()
    local core=egg:GetChildren()[1]
    core.Color=hex(spec[6]):Lerp(hex("ffffff"),.21)
    core.Material=Enum.Material.Glass
    core.Transparency=.09
    local center=egg:GetPivot()
    local size=core.Size
    local z=spec[7] and C.Zones[spec[7]]
    local accent=hex(z and z.palette[6] or "fff477")
    for band=1,2 do
        for i=1,8 do
            local angle=i*math.pi/4+band*.37
            local flake=Instance.new("Part")
            flake.Name="Inclusion"
            flake.Anchored=true
            flake.CanCollide=false
            flake.CanTouch=false
            flake.CanQuery=false
            flake.Size=V(.107,.107,.026)*size.X
            flake.CFrame=center*rot(0,angle,0)*CF(0,(band==1 and -.11 or .135)*size.Y,size.Z*(band==1 and .49 or .431))*rot(0,0,.785)
            flake.Material=Enum.Material.Neon
            flake.Color=band==1 and accent or hex("fff6c1")
            flake.Parent=egg
        end
    end
    return egg
end
function S.fossil(id,pos,zone)
    local spec=C.Rocks[id]
    local tier=spec[2]
    local theme=if spec.event then "event" else C.Zones[zone].theme
    local accents={plush="ff89b7",cursed="914dff",factory="ffa428",celestial="fff9eb"}
    local inlay=accents[theme] or spec[6]
    local m=Instance.new("Model")
    m.Name=spec[1]
    m.WorldPivot=CF(pos)
    m.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    m:SetAttribute("Kind",id)
    m:SetAttribute("Zone",zone)
    m:SetAttribute("HP",spec[3])
    local rock=lib[spec[4]]:Clone()
    rock.Name="Shell"
    local h=2.2+tier*.36
    rock:ScaleTo(h/rock:GetExtentsSize().Y)
    rock:PivotTo(CF(pos+V(0,h*.38,0))*rot(0,id*1.7,0))
    rock.Parent=m
    for _,v in rock:GetChildren() do
        v.CanQuery=true
        if v.Size.X<h*.82 then
            v.Color=hex(spec[6])
        else
            v.Color=hex(C.Zones[zone].palette[3])
            if C.Zones[zone].theme=="jungle" then
                v.Material=Enum.Material.Rock
                v.MaterialVariant="SunAmber"
                v.Color=hex("ffcc83")
            end
        end
    end
    local egg=S.egg(id)
    egg.Name="Egg"
    egg:ScaleTo((h+.62)/egg:GetExtentsSize().Y)
    egg:PivotTo(CF(pos+V(0,h*.96,0))*rot(0,id,math.rad(id%2==1 and 9 or -8)))
    egg.Parent=m
    local core=egg:GetChildren()[1]
    core.CanQuery=true

    S.particles(core,spec[6],tier*1.5)
    for i=1,tier+2 do
        local a=math.pi*2*i/(tier+2)
        local p=Instance.new("Part")
        p.Anchored=true
        p.CanCollide=false
        p.CanTouch=false
        p.Name="Shard"
        p.Color=hex(i%2==1 and inlay or spec[6])
        p.Material=i%2==0 and Enum.Material.Neon or Enum.Material.Glass
        local height=h*(.45+.13*(i%3))
        p.Size=V(h*.24,height,h*.24)
        p.CFrame=CF(pos)*rot(0,a,0)*CF(0,h*.45,h*.57)*rot(.42,.7,0)
        if theme=="plush" then
            p.Shape=Enum.PartType.Ball
            p.Color=hex(i%2==0 and "ff9abc" or "fff1b6")
            p.Size=V(h*.55,h*.94,h*.46)
            p.Material=Enum.Material.Fabric
        elseif theme=="factory" then
            p.Size=V(h*.36,h*.34,h*.38)
            p.CFrame=CF(pos)*rot(0,a,0)*CF(0,h*.64,h*.72)
            p.Color=hex("ffaf32")
            p.Material=Enum.Material.Metal
        end
        p.Parent=rock
    end
    if theme=="factory" then
        for i,col in {"262137","ff8730","393955"} do
            local band=Instance.new("Part")
            band.Name="Rim"
            band.Shape=Enum.PartType.Cylinder
            band.Size=V(.14*h,1.53*h,1.53*h)
            band.CFrame=CF(pos+V(0,(.26+i*.13)*h,0))*rot(0,0,math.pi/2)
            band.Anchored=true
            band.CanCollide=false
            band.CanTouch=false
            band.Material=i==2 and Enum.Material.Neon or Enum.Material.Metal
            band.Color=hex(col)
            band.Parent=rock
        end
    end
    if tier>=3 and theme~="plush" and theme~="factory" then
        for i=1,tier do
            local angle=i*2*math.pi/tier
            local shard=Instance.new("WedgePart")
            shard.Name="Shard"
            shard.Anchored=true
            shard.CanCollide=false
            shard.CanTouch=false
            shard.Size=V(h*.32,h*(.78+.17*(i%3)),h*.42)
            shard.Color=hex(inlay)
            shard.Material=theme=="celestial" and Enum.Material.Marble or Enum.Material.Glass
            shard.CFrame=CF(pos)*rot(0,angle,0)*CF(0,.61*h,-h*.67)*rot(-.35,0,0)
            if theme=="cursed" then
                shard.Size=V(h*.28,h*1.3,h*.28)
                shard.CFrame=CF(pos)*rot(0,angle,0)*CF(0,h*.89,-h*.64)*rot(.26,0,0)
            end
            shard.Parent=rock
        end
    end
    if spec.event~=nil then
        for i=1,2 do
            local halo=Instance.new("Part")
            halo.Shape=Enum.PartType.Cylinder
            halo.Anchored=true
            halo.CanCollide=false
            halo.CanQuery=false
            halo.Size=V(.07,10+i,10+i)
            halo.Material=Enum.Material.Neon
            halo.Color=hex(i==1 and "ff42ba" or "fff394")
            halo.Transparency=.64
            halo.CFrame=CF(pos+V(0,1.8,0))*rot(0,0,math.pi/2+(-1)^i*.24)
            halo.Parent=rock
        end
        S.particles(core,"ff50d4",24)
    end
    local ui=S.label(m,pos+V(0,h*1.65+2.25,0),spec[1].." Egg","ffffff",spec.event~=nil and 140 or 78,168)
    ui.Detail.Text=C.Tiers[tier]
    ui.Detail.TextColor3=hex(C.Colors[tier])
    local bar=Instance.new("Frame",ui)
    bar.Name="Bar"
    bar.BackgroundColor3=hex("321b3b")
    bar.Size=UDim2.fromScale(.89,.2)
    bar.Position=UDim2.fromScale(.055,.74)
    bar.BorderSizePixel=0
    Instance.new("UICorner",bar)
    local fill=bar:Clone()
    fill.Name="Fill"
    fill.Size=UDim2.fromScale(1,1)
    fill.Position=UDim2.new()
    fill.BackgroundColor3=hex("19caff")
    fill.Parent=bar
    local hp=ui.Title:Clone()
    hp.Name="Value"
    hp.Text=N.fmt(spec[3]).."/"..N.fmt(spec[3])
    hp.Size=UDim2.fromScale(1,1.34)
    hp.Position=UDim2.fromScale(0,-.17)
    hp.ZIndex=3
    hp.Parent=bar
    bar.Visible=false
    Instance.new("UIStroke",bar).Thickness=2.6
    return m
end
function S.creature(key,pos,height)
    local m=require(R.Content.Models).clone(key)
    m:ScaleTo(height/m:GetExtentsSize().Y)
    m:PivotTo(CF(pos+V(0,height/2,0)))
    m.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    return m
end
function S.populate(world)
    for _,key in {"Fossils","Guardians"} do
        if world:FindFirstChild(key) then world[key]:Destroy() end
        local folder=Instance.new("Folder",world)
        folder.Name=key
    end
    local random=Random.new(328)
    for zone,z in C.Zones do
        local entry=-(zone-1)*C.Depth
        local y=z.height
        local pos=V(10,0,entry-58)
        local g=S.creature(z.guardian,pos,y)
        g.Name=tostring(zone)
        local gui=S.label(g,pos+V(0,y+3,0),z.title,z.color,105,184)
        gui.Detail.Text=z.name
        g:SetAttribute("Zone",zone)
        g.Parent=world.Guardians
        g:SetAttribute("State","Idle")
        for slot=1,C.Nodes do
            local row=math.floor((slot-1)/C.Columns)
            local col=(slot-1)%C.Columns
            local x=(col-(C.Columns-1)/2)*(96/C.Columns)
            local point=V(x+random:NextNumber(-6,6),0,entry-16-row*(C.Depth-32)/(C.Rows-1)+random:NextNumber(-5,5))
            local id=z.nodes[1+(slot-1)%#z.nodes]
            if zone==1 and slot==2 then id=z.nodes[1] point=V(0,0,-12) end
            local m=S.fossil(id,point,zone)
            m:SetAttribute("Anchor",point)
            m.Parent=world.Fossils
        end
    end
end
return S