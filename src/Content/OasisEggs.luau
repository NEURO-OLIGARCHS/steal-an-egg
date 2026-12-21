local R=game.ReplicatedStorage
local Egg=require(R.Content.EggVisuals)
local V,CF,A,H=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex

return function(name)
    local asset=R.OreVisuals.PolarisGeode
    local sun=name=="Scarab"
    local tint=sun and "ffae27" or "1effe8"
    local glint=sun and "ffefa4" or "ceffff"
    local model,rock,mask=Egg.build(script,name,tint,glint)
    rock(0,.1,0,9.25,1.52,7.8,.18,sun and "873d38" or "ab5632")
    if sun then
        rock(-2.87,.95,-.62,3.8,4.27,3.4,.74,"a55138")
        rock(2.84,.85,-.91,3.86,3.84,3.88,-.35,"bf6335")
        rock(.5,1.26,-2.14,4.75,4.38,3.34,.9,"964136")
        rock(-2.89,.63,1.12,2.88,2.87,2.73,1.6,"e48140")
        rock(3.21,.43,1.45,2.59,2.98,2.83,-.31,"d57039")
        rock(-1.75,.41,2.85,2.81,2.05,2.18,-.71,"cd643f")
        rock(1.43,.43,2.88,2.56,2.38,2.1,1.14,"ed9353")
        rock(-.38,.26,3.51,2.34,1.45,1.58,.27,"a84e33")
    else
        rock(-2.64,.52,-1,3.69,3.71,3.34,.72,"e88243")
        rock(2.85,.72,-1.45,3.3,4.81,3.46,-.49,"c55a34")
        rock(.44,.8,-2,4.88,3.7,3.24,.88,"ad5336")
        rock(-3.17,.43,1.32,2.96,2.04,2.3,.21,"ffb65c")
        rock(3.13,.53,1.51,2.75,1.73,2.56,.84,"ffab53")
        rock(-2.28,.26,2.67,1.88,1.31,1.69,-.88,"d87837")
        rock(1.95,.3,2.87,2.11,1.45,1.7,-.16,"f69e4c")
        rock(.16,.18,3.33,2.22,1.05,1.58,.66,"e28a43")
        rock(-1.32,.16,3.29,1.32,.72,1.13,.25,"ffb65c")
        rock(1.34,.14,3.23,1,.76,1.1,-.35,"f8ad56")
        -- Reuse the faceted cluster silhouette, tint in the Oasis mineral palette.
        local function mineral(x,y,z,height,tilt,shade)
            local stone=asset.Ice:Clone()
            stone.Name="Mossy"
            stone:SetAttribute("Inset",true)
            stone:SetAttribute("Phase",x)
            local p=stone:FindFirstChildWhichIsA("MeshPart")
            p.TextureID=""
            p.Size*=height/p.Size.Y
            p.CFrame=CF(x,y,z)*A(.04,x,tilt)
            p.Color=H(shade)
            stone.Parent=model
        end
        mineral(2.73,2.32,.39,3.68,-.28,"16ddd5")
        mineral(3.46,1.82,.52,2.45,-.58,"50ffdc")
        mineral(2.16,1.82,.84,2.55,.14,"0b9fdc")
        mineral(-2.16,1.29,2.34,2.19,.18,"00cdda")
        mineral(-2.66,1.12,2.49,1.65,.57,"6bfff1")
        mineral(1.77,.94,2.66,1.26,-.37,"11eac3")
    end
    if sun then
        -- Small nuggets inset into the breakable matrix, never left floating on a hit.
        for _,q in {{-2.85,1.52,2.35,.8,.42},{-2.46,1.37,2.5,1.02,-.16},
                {2.35,1.17,2.64,.67,.15},{2.75,.95,2.75,.49,-.43}} do
            local ore=asset.Ice:Clone()
            ore.Name="Mossy"
            ore:SetAttribute("Inset",true)
            ore:SetAttribute("Phase",0)
            local p=ore:FindFirstChildWhichIsA("MeshPart")
            p.TextureID=""
            p.Color=H("ffb01c")
            p.Size*=q[4]/p.Size.Y
            p.CFrame=CF(q[1],q[2],q[3])*A(.4,0,q[5])
            ore.Parent=model
        end
    end
    if sun then
        local gem=V(-2.51,1.71,2.77)
        mask(30,gem-V(.45,0,0),gem+V(.45,0,0),.9,glint,2.1,0).Name="Nugget"
    end
    local y=sun and 6.46 or 3.48
    local z=sun and 1.24 or 2.96
    mask(11,V(-1.6,y,z),V(1.6,y,z),3.2,tint,1.32,.1)
    mask(41,V(-.53,y,z+.03),V(.53,y,z+.03),1.06,glint,2,0)
    for _,pt in (sun and {{-3.1,4.82,1.45},{3.74,4.83,1.5},{-.52,3.63,2.78},{2.1,1.1,2.1}} or
        {{-2.2,2.46,2},{2.3,1.45,2.6},{-.18,6.65,.66},{1.35,4.44,1.78}}) do
        local v=V(unpack(pt))
        mask(30,v-V(.51,0,0),v+V(.51,0,0),1.02,glint,2,0)
    end
    if not sun then mask(32,V(-2.87,2.72,2.85),V(2.87,4,2.85),1.31,tint,1,.25) end
    return model
end
