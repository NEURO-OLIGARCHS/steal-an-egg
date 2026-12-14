-- Layered fossil and stepped spotted egg. All coordinates are relative to the deposit.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local E={}
local palettes={
    jungle={"fff1bb","d97629","78432a","ff9821","fff2c8"},
    valley={"ffe9ef","e43585","853391","fb6dba","fff3fe"},
    plush={"fff4de","ed7398","924d80","63dcff","ecffff"},
    cursed={"dbcdff","905ded","39216a","38e3e1","d1beff"},
    factory={"ffcd52","ef6045","413352","6dc8ea","fbe49e"},
    celestial={"fff5d5","ffc64e","ad6c2d","a6eaff","ffffff"},
    savanna={"fff0c9","ff9d3a","8a3b1f","4fd8c4","ffe6a8"},
    frost={"f4fbff","8fc8ff","3a4f9c","bfeaff","ffffff"},
    marble={"fffaf0","ffd25a","b88a2a","c6ecff","fff6dc"},
    neon={"e6f6ff","3df6ff","6a3dd8","ff4fd8","c9fbff"},
    vault={"fff1bf","ffc93c","1f9a5c","43ff9e","fff3c4"},
    event={"ffe3f5","ac52ce","5933ad","fb65ad","ffe5fd"}
}
local function colors(id)
    local zone=C.Rocks[id][7]
    return palettes[zone and C.Zones[zone].theme or "event"] or palettes.jungle
end
local function block(parent,name,cf,size,color)
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.CanCollide=false
    p.CanTouch=false
    p.CanQuery=false
    p.CastShadow=false
    p.Size=size
    p.Color=hex(color)
    p.Material=Enum.Material.SmoothPlastic
    p.CFrame=cf
    p.Parent=parent
    return p
end
function E.egg(id)
    local egg=Instance.new("Model")
    egg.Name="Egg"
    local palette=colors(id)
    local base=CF()
    local layers={.84,1.22,1.48,1.63,1.69,1.65,1.56,1.45,1.29,1.07,.72}
    for i,r in layers do
        local y=(i-6)*.36
        local tone=hex(palette[1]):Lerp(hex(palette[2]),math.max(0,(6-i)*.077)):ToHex()
        for j=0,3 do
            local cf=base*A(0,j*math.pi/4,0)*CF(0,y,0)
            local p=block(egg,"Scale",cf,V(r*2,.362,r*.838),tone)
            p.CanQuery=true
        end
    end
    for j=0,7 do
        local side=base*A(0,j*math.pi/4,0)
        local y=3+(j*3+id)%4
        for _,k in {y,y+4} do
            local large=k==y and (j+id)%3~=0
            local size=large and .64 or .34
            local color=large and palette[3] or palette[2]
            local cf=side*CF(layers[k]-.066,(k-6)*.36,0)*A(0,0,(k-5)*.084)
            block(egg,"Speckle",cf,V(.23,size,size),color)
            if large then
                block(egg,"Speckle",cf*CF(.012,0,0),V(.23,.36,.91),color)
                block(egg,"Glint",cf*CF(.13,.15,-.13),V(.03,.16,.17),palette[2])
            end
        end
    end
    local style=({[2]="leaf",[3]="spine",[4]="cap",[5]="spine",[6]="leaf",[7]="ear",[8]="ear",[9]="horn",[10]="gear",[11]="star",[12]="horn",[13]="star",
        [14]="ear",[15]="horn",[16]="spine",[17]="horn",[18]="star",[19]="crown",[20]="gear",[21]="spine",[22]="cap",[23]="crown"})[id]
    if style=="ear" or style=="horn" then
        for sign=-1,1,2 do
            local cf=CF(sign*.92,1.58,0)*A(0,0,-sign*.45)
            block(egg,"Ear",cf,V(.68,1.1,.59),palette[3])
            block(egg,"Inner",cf*CF(0,.1,.31),V(.4,.63,.1),palette[2])
            if style=="horn" then block(egg,"Tip",cf*CF(0,.72,0),V(.34,.44,.33),palette[1]) end
        end
    elseif style then
        for j=1,8 do
            local angle=j*math.pi/4
            local cf=A(0,angle,0)
            if style=="leaf" then
                block(egg,"Leaf",cf*CF(0,1.95,.58)*A(-.57,0,0),V(.45,.22,1.45),j%2==0 and "6dcb41" or "349951")
            elseif style=="spine" then
                for _,h in {-.57,.49,1.32} do
                    block(egg,"Spine",cf*CF(0,h,1.61-h*.26)*A(-h*.53,0,0),V(.24,.24,.63),palette[2])
                end
            elseif style=="gear" then
                block(egg,"Cog",cf*CF(0,0,1.74),V(.46,.51,.51),palette[3]).Material=Enum.Material.Metal
            elseif style=="cap" then
                block(egg,"Cap",cf*CF(0,1.44,.81),V(1.3,.52,1.64),palette[2])
            elseif style=="star" then
                block(egg,"Halo",cf*CF(0,2.1,1.15),V(.98,.11,.14),palette[2]).Material=Enum.Material.Neon
            elseif style=="crown" then
                block(egg,"Crown",cf*CF(0,1.62,.86)*A(-.35,0,0),V(.52,.3,.2),palette[2]).Material=Enum.Material.Metal
                block(egg,"Point",cf*CF(0,1.95,.74)*A(-.35,0,.785),V(.3,.3,.18),palette[2]).Material=Enum.Material.Metal
                if j%2==0 then block(egg,"Jewel",cf*CF(0,1.62,.97),V(.18,.18,.12),palette[4]).Material=Enum.Material.Neon end
            end
        end
    end
    egg.WorldPivot=base
    return egg
end
-- Use the authored low-poly rock normals for a matte mineral crust.
-- Applies equally to saved deposits and runtime spawns, without rescaling them.
function E.mineral(m)
    local shell=m.Shell
    local palette=colors(m:GetAttribute("Kind"))
    local k=shell.Foot.Size.X/7.7
    local outer
    for _,v in shell:GetChildren() do
        if v.Name=="Resin" then
            local surface=v.Size.Y>7*k
            v.MaterialVariant=""
            v.Material=surface and Enum.Material.Slate or Enum.Material.Rock
            v.Reflectance=0
            v.Transparency=surface and .19 or .62
            v.Color=surface and hex(palette[4]) or hex(palette[4]):Lerp(hex(palette[3]),.23)
            if surface then outer=v end
        elseif v.Name=="Inclusion" then
            local seed=math.floor((v.Position-m:GetPivot().Position).Magnitude*17/k)
            v.Material=Enum.Material.Slate
            v.Color=hex(palette[seed%3==0 and 3 or 5])
            v.Transparency=.09
            v.Size=V(.11,.18+seed%4*.065,.075)*k
        end
    end
    return outer
end
function E.deposit(m,pos,id)
    local palette=colors(id)
    local shell=Instance.new("Model",m)
    shell.Name="Shell"
    local size=1+(C.Rocks[id][2]-1)*.056
    local center=CF(pos)
    local egg=E.egg(id)
    egg:ScaleTo(size)
    egg:PivotTo(center*CF(0,2.56*size,0)*A(0,.17*id,0))
    egg.Parent=m
    local rock=R.Library["Rock 1"]:FindFirstChildWhichIsA("MeshPart")
    for i=1,3 do
        local v=rock:Clone()
        v.Name=i==1 and "Foot" or "Resin"
        v.TextureID=""
        v.Color=hex(i==1 and palette[5] or palette[4])
        v.Size=({V(7.7,.32,7.3),V(6.78,7.44,6.86),V(6.45,6.4,6.25)})[i]*size
        v.CFrame=center*CF(0,({.08,2.84,2.8})[i]*size,0)*A(0,id*.84+i*.47,0)
        v.Material=Enum.Material.SmoothPlastic
        v.Transparency=.12
        v.CastShadow=false
        v.Anchored=true
        v.CanCollide=false
        v.CanTouch=false
        v.CanQuery=true
        v.Parent=shell
    end
    for i=1,18 do
        local cf=center*A(0,i*2.4,0)*CF(0,(.72+(i*7%13)*.32)*size,(2.21+i%4*.11)*size)*A(i*.8,.3,i)
        block(shell,"Inclusion",cf,V(.15,.16,.12),"fff8cd")
    end
    E.mineral(m)
    return 7.65*size
end
return E