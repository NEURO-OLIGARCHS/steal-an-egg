local R=game.ReplicatedStorage
local Egg=require(R.Content.EggVisuals)
local V,CF,A,H=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex

return function(name)
    local jade=R.OreVisuals.JadeBloom
    local fern=name=="Fern"
    local tint=fern and "1effbf" or "5dff2c"
    local glint=fern and "fff1ab" or "daff91"
    local model,rock,mask=Egg.build(script,name,tint,glint)

    if fern then
        for _,original in jade:GetChildren() do
            local name=original.Name
            if name=="Heart" or name=="Aura" or name=="Ivy" then continue end
            local g=original:Clone()
            local p=g:FindFirstChildWhichIsA("MeshPart")
            if name=="Mossy" or name=="Pad" then
                local sa=p:FindFirstChildOfClass("SurfaceAppearance")
                if sa then sa:Destroy() end
                p.TextureID=""
                p.Material=Enum.Material.SmoothPlastic
                p.Color=H(name=="Pad" and "53d246" or
                    p.Position.Y>1 and "177764" or p.Position.X>0 and "38aa60" or "209667")
            elseif name=="Lotus" then
                p.Material=Enum.Material.SmoothPlastic
                p.Color=H("ffabcd")
            end
            g.Parent=model
        end
    else
        rock(0,.1,0,9.25,1.52,7.8,.18,"403339")
        for _,s in {-1,1} do
            rock(s*2.83,.81,-1.42,3.54,3.35,3.7,s*.8,"485461")
            rock(s*3.48,.46,1.12,2.38,2.19,2.8,s*.37,"79543f")
            rock(s*1.72,.23,2.67,2.2,1.74,2.11,-s*.85,"887050")
            rock(s*3.45,1.35,1.12,2.38,.67,2.66,s*.37,"6cbd20")
            local ruin=Instance.new("Model")
            ruin.Name="Mossy"
            ruin:SetAttribute("Phase",s)
            ruin.Parent=model
            local frame=CF(3.14*s,0,-1.05)*A(0,-s*.32,-s*.13)
            local function brick(x,y,z,w,h,d,color,lit)
                local p=Instance.new("Part")
                p.Anchored=true
                p.CanCollide=false
                p.CanQuery=false
                p.CanTouch=false
                p.Size=V(w,h,d)
                p.CFrame=frame*CF(x,y,z)
                p.Material=lit and Enum.Material.Neon or Enum.Material.SmoothPlastic
                p.Color=H(color)
                p.Parent=ruin
            end
            local top=s==1 and 4.2 or 5.12
            brick(0,top/2,0,1.35,top,1.4,"334855")
            brick(0,top,0,1.69,.42,1.72,"608582")
            brick(0,top+.25,0,1.56,.19,1.62,"8bc732")
            brick(0,top-.4,0,1.43,.14,1.49,"dfa048")
            for _,r in {{0,-.8,.78,.12},{.32,-1.24,.14,.85},{-.3,-1.09,.14,.54},{0,-1.34,.66,.12},{0,-1.75,.15,.68}} do
                brick(s*r[1],top+r[2],.72,r[3],r[4],.08,"49ff59",true)
            end
        end
        rock(0,.32,3.33,2.1,1.42,1.72,.18,"495565")
    end
    local center=fern and V(.32,4.32,3.15) or V(0,4.15,2.48)
    mask(11,center-V(1,0,0),center+V(1,0,0),2,tint,1.15,.22)
    mask(41,center-V(.39,0,0),center+V(.39,0,0),.78,glint,2,0)
    for _,v in {V(-2.44,2.13,2.5),V(2.48,1.49,2.7),V(-.52,5.84,1.73),V(1.7,3.46,2)} do
        mask(30,v-V(.42,0,0),v+V(.42,0,0),.84,glint,2,0)
    end
    return model
end
