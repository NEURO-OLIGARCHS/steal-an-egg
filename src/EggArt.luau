-- Voxel biome eggs resting on themed nests. All coordinates are relative to the deposit.
-- E.egg is shared by the static deposit and the client hatch animation, so it keeps
-- the stepped ellipsoid (SHELL 1.69 x 1.98) and the Scale / Speckle part names.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local E={}
-- light shell, main shell, dark accent, glow accent, highlight
local palettes={
    jungle={"d9ff8a","5fcf3a","2f6e24","ffb02e","fff7c2"},
    valley={"ffd2ec","ff4fa3","7b2f8f","b8ff5c","fff0fb"},
    plush={"fff1fa","ff9ccc","b45e9a","7fe7ff","ffffff"},
    cursed={"cdb6ff","7a3de0","24123f","3dfff0","e6d9ff"},
    factory={"ffd86a","f2833c","3d3448","5fd0ff","fff0b8"},
    celestial={"fffbe6","ffd65c","b88426","8fe4ff","ffffff"},
    savanna={"ffe7a8","ff9a2e","8f3c16","ffd84a","fff6d8"},
    frost={"f3fbff","8ed2ff","2f5aa8","c8f3ff","ffffff"},
    marble={"fffaf0","f2e6d2","c9a33a","ffd75a","ffffff"},
    neon={"d9f7ff","2b2f6e","13122e","3dfbff","ff4fe0"},
    vault={"fff0b0","ffc531","1f8a50","45ff9e","fff8d8"},
    event={"ffe3f5","ac52ce","5933ad","fb65ad","ffe5fd"},
    jackpot={"fff6c8","ffcf3d","ff3dd5","ffffff","fff9e0"}
}
-- Nest material per theme: base color, alternate color, material, glow color for the rim.
local nests={
    jungle={"8a5a2b","6b4120",Enum.Material.Wood},
    valley={"9a5a7d","6d3c64",Enum.Material.Wood},
    plush={"ffc2dc","ff9cc8",Enum.Material.Fabric},
    cursed={"3b2a4d","25183a",Enum.Material.Wood,"9a5cff"},
    factory={"5a5f6e","3b3f4c",Enum.Material.DiamondPlate,"ff9a3c"},
    celestial={"ffffff","e3f1ff",Enum.Material.SmoothPlastic,"ffe27a"},
    savanna={"c98a46","a4692e",Enum.Material.Wood},
    frost={"cfeeff","a6dcff",Enum.Material.Ice,"bff3ff"},
    marble={"f4efe6","d8cfc0",Enum.Material.Marble,"ffd75a"},
    neon={"24264f","15163a",Enum.Material.SmoothPlastic,"3dfbff"},
    vault={"ffcf3d","e6a91c",Enum.Material.Metal,"45ff9e"},
    event={"8a5a2b","6b4120",Enum.Material.Wood,"fb65ad"},
    jackpot={"ffd24a","e6a91c",Enum.Material.Metal,"ff4fd8"}
}
local function themeOf(id)
    if C.Rocks[id].jackpot then return "jackpot" end
    local zone=C.Rocks[id][7]
    return zone and C.Zones[zone].theme or "event"
end
E.theme=themeOf
function E.palette(id)
    return palettes[themeOf(id)] or palettes.jungle
end
local function block(parent,name,cf,size,color,material)
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.CanCollide=false
    p.CanTouch=false
    p.CanQuery=false
    p.CastShadow=false
    p.Size=size
    p.Color=hex(color)
    p.Material=material or Enum.Material.SmoothPlastic
    p.CFrame=cf
    p.Parent=parent
    return p
end
local function neon(p) p.Material=Enum.Material.Neon return p end
local LAYERS={.84,1.22,1.48,1.63,1.69,1.65,1.56,1.45,1.29,1.07,.72}
local function layerY(i) return (i-6)*.36 end
local function radiusAt(i) return LAYERS[math.clamp(i,1,#LAYERS)] end
-- Points on the shell surface for ornaments: azimuth and layer index.
local function surface(angle,i,out)
    return A(0,angle,0)*CF(0,layerY(i),radiusAt(i)+(out or 0))
end
local ornaments={}
function ornaments.jungle(egg,pal,id)
    for j=0,7 do
        local a=j*math.pi/4
        block(egg,"Leaf",A(0,a,0)*CF(0,2.15,.75)*A(-.7,0,0),V(.7,.22,2.1),j%2==0 and "6dcb41" or "349951")
    end
    for j=0,11 do
        local a=j*math.pi/6
        block(egg,"Vine",surface(a,5+(j%3)-1,.06)*A(0,0,j*.4),V(.5,.28,.22),j%2==0 and "3b8f2b" or "5ec23e")
    end
    neon(block(egg,"Bud",CF(0,2.35,0),V(.42,.42,.42),pal[4]))
end
function ornaments.valley(egg,pal)
    block(egg,"Cap",CF(0,1.95,0),V(3.1,.55,3.1),pal[2])
    block(egg,"Cap",CF(0,2.35,0),V(2.3,.4,2.3),pal[2])
    block(egg,"Cap",CF(0,2.62,0),V(1.3,.3,1.3),pal[2])
    for j=0,5 do
        local a=j*math.pi/3
        block(egg,"Dot",A(0,a,0)*CF(0,2.18,1.05),V(.42,.22,.42),"ffffff")
    end
    for j=0,2 do
        local base=surface(j*2.1+.4,3,.05)
        block(egg,"Stalk",base*CF(0,.15,.1),V(.22,.45,.22),"fff1d6")
        neon(block(egg,"Mini",base*CF(0,.45,.1),V(.6,.22,.6),pal[4]))
    end
end
function ornaments.plush(egg,pal)
    for j=0,15 do
        local a=j*math.pi/8
        block(egg,"Stitch",surface(a,6,.04)*A(0,0,.5),V(.22,.08,.1),"ffffff")
    end
    for _,dx in {-.42,.42} do
        local b=surface(0,7,.06)*CF(dx,0,0)
        block(egg,"Button",b,V(.42,.42,.1),pal[4])
        block(egg,"Hole",b*CF(0,0,.05),V(.1,.1,.04),"3d2a55")
    end
    for side=-1,1,2 do
        block(egg,"Bow",CF(side*.45,2.12,0)*A(0,0,side*.5),V(.8,.5,.35),"ff5fa8")
    end
    block(egg,"Knot",CF(0,2.12,0),V(.32,.32,.36),"ff3d8f")
end
function ornaments.cursed(egg,pal)
    for side=-1,1,2 do
        local cf=CF(side*1.35,1.05,0)*A(0,0,-side*.25)
        for k=1,4 do
            local w=.62-k*.1
            block(egg,"Horn",cf,V(w,.62,w),k<4 and pal[3] or "1a0d2e")
            cf=cf*CF(side*.12,.5,0)*A(0,0,side*.42)
        end
        neon(block(egg,"Tip",cf,V(.26,.5,.26),pal[4]))
    end
    neon(block(egg,"Eye",surface(0,7,.05),V(1.05,.62,.12),pal[4]))
    block(egg,"Pupil",surface(0,7,.11),V(.24,.5,.06),"14081f")
    for j=0,7 do
        block(egg,"Spike",surface(j*math.pi/4+.4,3+(j%2),.12)*A(-.7,0,0),V(.3,.3,.8),pal[3])
    end
end
function ornaments.factory(egg,pal)
    for j=0,9 do
        local a=j*math.pi/5
        local p=block(egg,"Cog",surface(a,6,.18),V(.6,.62,.46),"9aa3b5",Enum.Material.Metal)
        p.CFrame*=A(0,0,.3)
    end
    block(egg,"Band",CF(0,layerY(6),0)*A(0,0,math.pi/2),V(.3,3.5,3.5),"6b7385",Enum.Material.Metal).Shape=Enum.PartType.Cylinder
    block(egg,"Pipe",CF(.45,2.35,0),V(.55,1.4,.55),"6b7385",Enum.Material.Metal)
    block(egg,"Pipe",CF(.45,3.05,0),V(.75,.22,.75),"ffb347",Enum.Material.Metal)
    neon(block(egg,"Gauge",surface(0,8,.06),V(.5,.5,.1),pal[4]))
    for j=0,3 do
        block(egg,"Bolt",surface(j*math.pi/2+.78,4,.04),V(.2,.2,.12),"ffe08a",Enum.Material.Metal)
    end
end
function ornaments.celestial(egg,pal)
    for j=0,15 do
        local a=j*math.pi/8
        neon(block(egg,"Halo",A(0,a,0)*CF(0,2.7,1.25),V(.55,.13,.18),"ffe27a"))
    end
    for side=-1,1,2 do
        for k=0,4 do
            local len=1.9-k*.28
            block(egg,"Wing",CF(side*(1.55+len*.45),.15+k*.38,-.25)*A(0,0,side*(.25-k*.2)),V(len,.34,.22),k%2==0 and "ffffff" or "e3f2ff")
        end
        neon(block(egg,"Feather",CF(side*2.6,1.55,-.25)*A(0,0,side*-.6),V(.9,.16,.16),"fff2a0"))
    end
    neon(block(egg,"Star",CF(0,2.15,0)*A(0,0,.785),V(.62,.62,.22),"fff2a0"))
end
function ornaments.savanna(egg,pal)
    for j=0,11 do
        local a=j*math.pi/6
        block(egg,"Ray",A(0,a,0)*CF(0,1.62,1.25)*A(-.75,0,0),V(.42,.3,1.45),j%2==0 and pal[2] or pal[4])
    end
    for _,i in {3,8} do
        for j=0,7 do
            block(egg,"Stripe",surface(j*math.pi/4+i*.2,i,.03),V(.55,.16,.1),pal[3])
        end
    end
end
function ornaments.frost(egg,pal)
    for j=0,6 do
        local a=j*math.pi*2/7
        local h=j%2==0 and 1.9 or 1.25
        local p=block(egg,"Ice",A(0,a,0)*CF(0,1.65+h*.4,.55)*A(-.4,0,0),V(.48,h,.48),pal[4],Enum.Material.Glass)
        p.Transparency=.15
    end
    local core=block(egg,"Ice",CF(0,2.7,0),V(.6,2.2,.6),"e8fbff",Enum.Material.Glass)
    for j=0,3 do
        local shard=block(egg,"Ice",surface(j*math.pi/2+.4,4,.2)*A(-.9,0,0),V(.36,.36,1.1),pal[4],Enum.Material.Glass)
        shard.Transparency=.15
    end
    core.Transparency=.1
    for j=0,2 do
        neon(block(egg,"Flake",surface(0,7,.05)*A(0,0,j*math.pi/3),V(.8,.1,.06),"ffffff"))
    end
end
function ornaments.marble(egg,pal)
    for j=0,9 do
        local a=j*math.pi/5
        block(egg,"Crown",A(0,a,0)*CF(0,2.0,.85),V(.56,.62,.2),pal[3],Enum.Material.Metal)
        if j%2==0 then block(egg,"Point",A(0,a,0)*CF(0,2.45,.84)*A(0,0,.785),V(.4,.4,.18),pal[4],Enum.Material.Metal) end
    end
    for j=0,11 do
        block(egg,"Laurel",surface(j*math.pi/6,6,.04)*A(0,0,.6),V(.42,.18,.1),"9fcf6a")
    end
    neon(block(egg,"Jewel",surface(0,8,.08),V(.36,.36,.14),"5ad7ff"))
end
function ornaments.neon(egg,pal)
    for j=0,5 do
        local a=j*math.pi/3
        for i=2,10,2 do
            neon(block(egg,"Circuit",surface(a,i,.03),V(.12,.42,.08),j%2==0 and pal[4] or pal[5]))
        end
    end
    for _,i in {4,8} do
        local p=neon(block(egg,"Ring",CF(0,layerY(i),0)*A(0,0,math.pi/2),V(.14,radiusAt(i)*2+.12,radiusAt(i)*2+.12),i==4 and pal[5] or pal[4]))
        p.Shape=Enum.PartType.Cylinder
    end
    neon(block(egg,"Antenna",CF(0,2.25,0),V(.14,.7,.14),pal[4]))
end
function ornaments.vault(egg,pal)
    block(egg,"Band",CF(0,layerY(6),0)*A(0,0,math.pi/2),V(.32,3.48,3.48),"ffd24a",Enum.Material.Metal).Shape=Enum.PartType.Cylinder
    neon(block(egg,"Gem",surface(0,6,.15)*A(0,0,.785),V(.62,.62,.3),pal[4]))
    for j=1,7 do
        local p=block(egg,"Coin",surface(j*math.pi/4,6,.08)*A(math.pi/2,0,0),V(.12,.42,.42),"ffe066",Enum.Material.Metal)
        p.Shape=Enum.PartType.Cylinder
        p.CFrame=surface(j*math.pi/4,6,.08)*A(0,math.pi/2,0)
    end
    block(egg,"Lock",CF(0,2.1,0),V(.6,.5,.4),"ffd24a",Enum.Material.Metal)
end
function ornaments.jackpot(egg,pal)
    ornaments.marble(egg,pal)
    ornaments.event(egg,pal)
end
function ornaments.event(egg,pal)
    for j=0,7 do
        neon(block(egg,"Star",A(0,j*math.pi/4,0)*CF(0,2.15,1.0)*A(0,0,.785),V(.36,.36,.14),pal[4]))
    end
end
function E.egg(id)
    local egg=Instance.new("Model")
    egg.Name="Egg"
    local theme=themeOf(id)
    local palette=palettes[theme] or palettes.jungle
    local tier=C.Rocks[id][2]
    local base=CF()
    for i,r in LAYERS do
        local y=layerY(i)
        -- Bottom layers use the main shell tone, the crown fades to the highlight.
        local tone=hex(palette[2]):Lerp(hex(palette[1]),math.clamp((i-3)/8,0,1)):ToHex()
        for j=0,3 do
            local cf=base*A(0,j*math.pi/4,0)*CF(0,y,0)
            local p=block(egg,"Scale",cf,V(r*2,.362,r*.838),tone)
            p.CanQuery=true
        end
    end
    -- Speckles: big voxel spots with a glinting highlight like the reference eggs.
    for j=0,7 do
        local side=base*A(0,j*math.pi/4,0)
        local y=3+(j*3+id)%4
        for _,k in {y,y+4} do
            local large=k==y and (j+id)%3~=0
            local size=large and .64 or .34
            local color=large and palette[3] or palette[2]
            local cf=side*CF(LAYERS[k]-.066,(k-6)*.36,0)*A(0,0,(k-5)*.084)
            block(egg,"Speckle",cf,V(.23,size,size),color)
            if large then
                block(egg,"Speckle",cf*CF(.012,0,0),V(.23,.36,.91),color)
                block(egg,"Glint",cf*CF(.13,.15,-.13),V(.03,.16,.17),palette[5])
            end
        end
    end
    -- Rim glow band; higher-tier deposits get a brighter, wider band.
    if tier>=3 then
        for j=0,7 do
            local band=neon(block(egg,"Glow",base*A(0,j*math.pi/4,0)*CF(0,layerY(2),0),V(radiusAt(2)*2+.05,.12,radiusAt(2)*.86),palette[4]))
            band.Transparency=.15
        end
    end
    local build=ornaments[theme] or ornaments.event
    build(egg,palette,id)
    -- Rare crystals pierce the shell on Epic+ deposits.
    if tier>=4 then
        for j=0,tier-3 do
            local a=j*2.4+id
            local p=neon(block(egg,"Shard",surface(a,4+(j%4),.08)*A(-.5,0,.3),V(.28,.62,.28),palette[4]))
            p.Transparency=.1
        end
    end
    egg.WorldPivot=base
    return egg
end
-- Woven nest of crossing twigs. Returns the nest model and its foot part.
local function nest(parent,center,size,id)
    local theme=themeOf(id)
    local spec=nests[theme] or nests.jungle
    local m=Instance.new("Model")
    m.Name="Shell"
    m:SetAttribute("Scale",size)
    m.Parent=parent
    local foot=block(m,"Foot",center*CF(0,.12*size,0),V(7.7,.24,7.7)*size,spec[2],spec[3])
    foot.Shape=Enum.PartType.Cylinder
    foot.CFrame=center*CF(0,.12*size,0)*A(0,0,math.pi/2)
    foot.Size=V(.24*size,5.2*size,5.2*size)
    foot.CanQuery=true
    local rng=Random.new(id*31+7)
    for ring=0,2 do
        local count=14+ring*3
        local radius=(1.75+ring*.38)*size
        local y=(.3+ring*.28)*size
        for j=1,count do
            local a=(j+rng:NextNumber(-.3,.3))*math.pi*2/count
            local cf=center*A(0,a,0)*CF(0,y,radius)*A(rng:NextNumber(-.35,.35),rng:NextNumber(-.9,.9)+math.pi/2,rng:NextNumber(-.25,.25))
            local twig=block(m,"Twig",cf,V(.3,.26,rng:NextNumber(1.9,2.7))*size,j%3==0 and spec[2] or spec[1],spec[3])
            twig.CanQuery=true
        end
    end
    if spec[4] then
        for j=0,11 do
            local a=j*math.pi/6
            local glow=neon(block(m,"RimGlow",center*A(0,a,0)*CF(0,1.1*size,2.2*size),V(1.05,.14,.2)*size,spec[4]))
            glow.Transparency=.2
        end
    end
    return m,foot
end
function E.deposit(m,pos,id)
    local size=1+(C.Rocks[id][2]-1)*.056
    local center=CF(pos)
    local shell,foot=nest(m,center,size,id)
    local egg=E.egg(id)
    egg:ScaleTo(size*1.15)
    egg:PivotTo(center*CF(0,2.75*size,0)*A(0,.17*id,0))
    egg.Parent=m
    -- Static glow: a soft light under the egg and an anchor for sparkles.
    local core=block(shell,"Core",center*CF(0,2.75*size,0),V(.2,.2,.2),"ffffff")
    core.Transparency=1
    local light=Instance.new("PointLight",core)
    light.Color=hex(E.palette(id)[4])
    light.Range=11
    light.Brightness=1.2
    light.Shadows=false
    return 8*size,core
end
return E
