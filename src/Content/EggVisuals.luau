-- One client template per design. OreVisuals owns cloning, culling and animation.
local R=game.ReplicatedStorage
local V,CF,A,H=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local Egg={}
Egg.designs={
    [9]={module="CursedEggs",name="Witchglass",variant="Maw",hue="8f1039",gleam="ff802e"},
    [1]={module="JungleEggs",name="Ancient",particles="pollen",bob=true,hue="55ff44",gleam="fff99c"},
    [2]={module="JungleEggs",name="Fern",particles="pollen",bob=true,hue="23ffae",gleam="fff99c"},
    [4]={module="OasisEggs",name="Oasis",particles="sand",hue="37ffd8",gleam="dcfffc"},
    [6]={module="OasisEggs",name="Scarab",particles="gold",wings=true,hue="ffad27",gleam="fff4ac"},
    [7]={module="BiomeEggs",name="Velvet",bob=true,spark={"ffd2ea","ff6fb4"},hue="ff5fa8",gleam="ffe3f2"},
    [8]={module="BiomeEggs",name="Button",bob=true,spark={"fff3b0","ff9cc9"},hue="ffb0d2",gleam="fff6c8"},
    [10]={module="BiomeEggs",name="Clockwork",bob=true,particles="gold",spin=.7,hue="ffa53a",gleam="b8f4ff"},
    [26]={module="BiomeEggs",name="Vat",bob=true,spark={"e6ff8a","6be01e"},hue="8f5cff",gleam="caff5c"},
    [11]={module="BiomeEggs",name="Nebula",bob=true,spin=.38,hue="9a5cff",gleam="9cf0ff"},
    [12]={module="BiomeEggs",name="Crown",bob=true,particles="gold",hue="ffe08a",gleam="d8f6ff"},
    [14]={module="BiomeEggs",name="Dune",bob=true,particles="sand",hue="ffb04a",gleam="c8fff2"},
    [15]={module="BiomeEggs",name="Relic",bob=true,particles="gold",spin=.22,hue="ff9a2a",gleam="fff0a8"},
    [16]={module="BiomeEggs",name="Rime",bob=true,spark={"ffffff","9fe4ff"},hue="6fd0ff",gleam="ffffff"},
    [18]={module="BiomeEggs",name="Font",bob=true,spark={"ffffff","8fe8ff"},hue="e8d0ff",gleam="c8f8ff"},
    [19]={module="BiomeEggs",name="Regal",bob=true,particles="gold",spin=.5,hue="fff0cc",gleam="dcb0ff"},
    [20]={module="BiomeEggs",name="Circuit",bob=true,spark={"a8faff","ff5fdc"},spin=.8,hue="3a7cff",gleam="7ff6ff"},
    [21]={module="BiomeEggs",name="Overclock",bob=true,wings=true,spark={"fff0a0","ff3fd0"},spin=3.4,hue="d03aff",gleam="ffc84a"},
    [22]={module="BiomeEggs",name="Hoard",bob=true,particles="gold",hue="ffc43a",gleam="fffbd0"},
    [27]={module="BiomeEggs",name="Obsidian",bob=true,spark={"ffd757","ff5539"},hue="ff5227",gleam="ffdc74"},
    [23]={module="BiomeEggs",name="Idol",bob=true,spark={"d0ffe0","2ff09a"},hue="2fe08a",gleam="ffe9a0"},
}
-- Special stones use text keys, so they never collide with deposit IDs.
for key,skin in require(R.Content.EggSkins) do Egg.designs[key]=skin end

-- tools/Eggs/Kit.py packs vertices and indices as printable base-91 text.
local function unpack91(info,step)
    local vertices,indices={},{}
    local byte=string.byte
    local function digit(c) return c>92 and c-36 or c-35 end
    local low,scale=info.low,info.span/8280
    local text=info.v
    for i=1,#text,12 do
        if step and i%3072==1 then step() end
        local a,b,c,d,e,f,g,h,k,l,m,n=byte(text,i,i+11)
        table.insert(vertices,low[1]+(digit(a)*91+digit(b))*scale)
        table.insert(vertices,low[2]+(digit(c)*91+digit(d))*scale)
        table.insert(vertices,low[3]+(digit(e)*91+digit(f))*scale)
        table.insert(vertices,digit(g)/.045-1000)
        table.insert(vertices,digit(h)/.045-1000)
        table.insert(vertices,digit(k)/.045-1000)
        table.insert(vertices,digit(l)*255/90)
        table.insert(vertices,digit(m)*255/90)
        table.insert(vertices,digit(n)*255/90)
    end
    text=info.i
    for i=1,#text,2 do
        if step and i%4096==1 then step() end
        local a,b=byte(text,i,i+1)
        table.insert(indices,digit(a)*91+digit(b)+1)
    end
    return {vertices,indices}
end

function Egg.decode(source,name,step)
    local head=assert(source:WaitForChild(name,5),name.." mesh missing")
    local tail=source:FindFirstChild(name.."Tail")
    local groups=game.HttpService:JSONDecode(head.Value..(tail and tail.Value or ""))
    assert(groups.Heart,name.." needs Heart")
    for label,info in groups do
        if info.v then groups[label]=unpack91(info,step) end
    end
    return groups
end

function Egg.build(source,name,tint,glint)
    local slice=os.clock()+.0015
    local groups=Egg.decode(source,name,function()
        if os.clock()>slice then task.wait() slice=os.clock()+.0015 end
    end)
    local bake=require(R.Content.ToolMesh).bake
    local model=Instance.new("Model")
    model.Name=name
    model.WorldPivot=CFrame.identity
    local asset=R.OreVisuals.PolarisGeode
    local jade=R.OreVisuals.JadeBloom
    local aura=Instance.new("Part")
    aura.Name="Aura"
    aura.Anchored=true
    aura.CanCollide=false
    aura.CanTouch=false
    aura.CanQuery=false
    aura.CastShadow=false
    aura.Size=V(.1,.1,.1)
    aura.Transparency=1
    aura.CFrame=CFrame.identity
    aura.Parent=model
    for label,info in groups do
        local group=Instance.new("Model")
        local g={name=label,v={},n={},t={},c={},material=(label=="Ice" or label=="Glow") and "Neon" or "SmoothPlastic"}
        local d=info[1]
        local deadline=os.clock()+.0015
        for i=1,#d,9 do
            if i%1152==1 and os.clock()>deadline then task.wait() deadline=os.clock()+.0015 end
            for j=0,2 do
                table.insert(g.v,d[i+j]/1000)
                table.insert(g.n,d[i+j+3]/1000)
                table.insert(g.c,d[i+j+6])
            end
        end
        for i,id in info[2] do
            if i%1024==0 and os.clock()>deadline then task.wait() deadline=os.clock()+.0015 end
            table.insert(g.t,id)
            table.insert(g.t,id)
        end
        task.wait()
        local ok,b=pcall(bake,g)
        -- Guardians and eggs can compete for temporary EditableMesh space.
        -- Keep finished groups and retry only the blocked allocation.
        for _,delay in {1,3,6} do
            if ok or not (tostring(b):find("Mesh memory budget exhausted",1,true) or tostring(b):find("Unable to compact drill mesh",1,true)) then break end
            task.wait(delay)
            ok,b=pcall(bake,g)
        end
        if not ok then
            model:Destroy()
            error(b)
        end
        b.part.CFrame=CF(b.center)
        b.part.Parent=group
        group.Name=(label=="West" or label=="East") and "Feather" or label
        local kind,order=label:match("^(%a+)(%d+)$")
        if kind=="Mossy" or kind=="Ivy" or kind=="Lotus" then
            group.Name=kind
        elseif kind=="SpinY" or kind=="SpinZ" then
            group.Name="Spin"
            group:SetAttribute("Axis",kind:sub(5))
            group:SetAttribute("Turn",tonumber(order)%2==0 and -1 or 1)
        end
        if label=="Cactus" then
            group.Name="Mossy"
            group:SetAttribute("Inset",true)
        end
        -- The first vertex of each closed tendril is its attachment point.
        local arm=tonumber(label:match("^Tendril(%d+)$"))
        if arm then
            -- Witchglass.py tubes have 19 seven-vertex rings between poles, then suckers.
            local tip=1+3*(1+19*7)
            group:SetAttribute("Root",V(g.v[1],g.v[2],g.v[3]))
            group:SetAttribute("Tip",V(g.v[tip],g.v[tip+1],g.v[tip+2]))
        end
        group:SetAttribute("Phase",arm and arm*2.4 or kind and tonumber(order)*1.7 or 0)
        group.Parent=model
    end
    -- Neon trim rides with the shell, including during the hatch.
    local trim=model:FindFirstChild("Glow")
    if trim then
        trim:FindFirstChildWhichIsA("MeshPart").Parent=model.Heart
        trim:Destroy()
        model.Heart.WorldPivot=CF(0,3.95,0)
    end
    -- Each chunk participates in the existing HP-driven OreVisuals crumble.
    local boulder=jade.Mossy:FindFirstChildWhichIsA("MeshPart")
    local function rock(x,y,z,w,h,d,yaw,shade)
        local chunk=Instance.new("Model")
        chunk.Name="Mossy"
        chunk:SetAttribute("Phase",yaw*2.7)
        local p=boulder:Clone()
        local surface=p:FindFirstChildOfClass("SurfaceAppearance")
        if surface then surface:Destroy() end
        p.TextureID=""
        p.Color=H(shade)
        p.Size=V(w,h,d)
        p.CFrame=CF(x,y,z)*A(.09*math.sin(yaw),yaw,.14*math.cos(yaw))
        p.Parent=chunk
        chunk.Parent=model
    end
    local function mask(id,a,b,width,shade,power,fade)
        local ref=asset.Aura["Still "..id]
        local beam=ref:Clone()
        local function anchor(point)
            local att=Instance.new("Attachment")
            att.Position=point
            att.Parent=aura
            return att
        end
        beam.Attachment0=anchor(a)
        beam.Attachment1=anchor(b)
        beam.Width0=width
        beam.Width1=width
        beam.Brightness=power
        beam.Color=ColorSequence.new(H(shade))
        beam.Transparency=NumberSequence.new(fade)
        beam.FaceCamera=true
        beam.Segments=1
        beam.LightInfluence=0
        beam.Enabled=true
        beam.Parent=aura
        return beam
    end
    if name=="Witchglass" or name=="Maw" then return model end
    -- Thin vertical veils, the same indexed masks as the Polaris study. No light instances.
    local touch=game:GetService("UserInputService").TouchEnabled
    for i,x in {-3.2,-2.62,-2.1,2.1,2.62,3.2} do
        if touch and (i==2 or i==5) then continue end
        local h=7.65-math.abs(x-2.1*math.sign(x))*2
        local ray=mask(11,V(x,.15,-.45),V(x*1.14,h,-.45),1.24,tint,1.45,.17)
        ray.Name="Mirage"
        ray.Width1=.52
    end
    local center=V(0,3,-2.5)
    if not touch then mask(11,center-V(5,0,0),center+V(5,0,0),10,tint,1.65,.17) end
    for i,coords in {{-3.64,3.8},{-2.34,6.1},{2.85,5.56},{3.74,2.1},{1.35,1.42},{-1.42,1.1}} do
        if touch then break end
        local c=V(coords[1],coords[2],i>4 and 3.25 or .52)
        mask(30,c-V(.27,0,0),c+V(.27,0,0),.54,glint,2.35,.04)
    end
    return model,rock,mask
end
return Egg
