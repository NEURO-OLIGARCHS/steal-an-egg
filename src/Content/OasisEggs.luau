-- Client-only. One bake per design, shared by every size and hatch.
-- The four StringValues are the split Blender exports from tools/Oasis/Eggs.py.
local R=game.ReplicatedStorage
local F=script
local V,CF,A,H=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local bake=require(R.Content.ToolMesh).bake
local function loadShape(name)
    local groups=game.HttpService:JSONDecode(F:WaitForChild(name).Value..F:WaitForChild(name.."Tail").Value)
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
    local sun=name=="Scarab"
    for label,info in groups do
        local group=Instance.new("Model")
        local g={name=label,v={},n={},t={},c={},material=label=="Ice" and "Neon" or "SmoothPlastic"}
        local d=info[1]
        for i=1,#d,9 do
            for j=0,2 do
                table.insert(g.v,d[i+j]/1000)
                table.insert(g.n,d[i+j+3]/1000)
                table.insert(g.c,d[i+j+6])
            end
        end
        for _,id in info[2] do table.insert(g.t,id) table.insert(g.t,id) end
        task.wait()
        local b=bake(g)
        b.part.CFrame=CF(b.center)
        b.part.Parent=group
        group.Name=(label=="West" or label=="East") and "Feather" or label
        if label=="Cactus" then
            group.Name="Mossy"
            group:SetAttribute("Inset",true)
        end
        group:SetAttribute("Phase",0)
        group.Parent=model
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
    local tint=sun and "ffae27" or "1effe8"
    local glint=sun and "ffefa4" or "ceffff"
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
return loadShape
