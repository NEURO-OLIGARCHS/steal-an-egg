-- Authoring coordinates use +Z toward the viewer. Each section is a painted continuous surface.
local AssetService=game:GetService("AssetService")
local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,pi=math.sin,math.cos,math.pi
local function sculpt(paint,recolor)
    local mesh=assert(AssetService:CreateEditableMesh(),"Mesh memory budget exhausted")
    -- Yield between complete rings when a streamed guardian takes several frames.
    local deadline=os.clock()+.002
    local palette={}
    local function colorId(c)
        if not palette[c] then palette[c]=mesh:AddColor(Color3.fromHex(recolor and recolor(c) or c),1) end
        return palette[c]
    end
    local function face(a,b,c)
        local id=mesh:AddTriangle(a[1],b[1],c[1])
        mesh:SetFaceColors(id,{a[2],b[2],c[2]})
    end
    local function surface(cols,rows,sample)
        if cols>=12 and cols%17~=0 and cols~=50 and cols~=72 then cols=math.floor(cols*.83+.5) end
        local previous
        for j=0,rows do
            local ring={}
            for i=1,cols do
                local v,c=sample(2*pi*(i-1)/cols,j/rows)
                ring[i]={mesh:AddVertex(v),colorId(c)}
            end
            if previous then
                for i=1,cols do
                    local k=i%cols+1
                    face(previous[i],ring[i],ring[k])
                    face(previous[i],ring[k],previous[k])
                end
            end
            previous=ring
            if os.clock()>deadline then
                task.wait()
                deadline=os.clock()+.002
            end
        end
    end
    local function loft(cf,profile,count)
        surface(count or 24,#profile-1,function(a,t)
            local p=profile[1+math.round(t*(#profile-1))]
            return cf*V(p[2]*cos(a)+(p[5] or 0),p[1],p[3]*sin(a)+(p[6] or 0)),p[4]
        end)
    end
    local function oval(cf,x,y,z,c,n)
        surface(n or 12,math.max(4,math.floor((n or 12)*.48)),function(a,t)
            local b=(t-.5)*pi
            return cf*V(cos(a)*cos(b)*x,sin(b)*y,sin(a)*cos(b)*z),c
        end)
    end
    local function ribbon(points,c,n)
        local vs={}
        for i,k in points do vs[i]=V(k[1],k[2],k[3]) end
        local frames={}
        local right
        for i,v in vs do
            local y=(vs[math.min(#vs,i+1)]-vs[math.max(1,i-1)]).Unit
            right=right or (math.abs(y.Z)<.92 and Vector3.zAxis or Vector3.xAxis)
            local z=right:Cross(y).Unit
            right=y:Cross(z).Unit
            frames[i]=CFrame.fromMatrix(v,right,y,z)
        end
        surface(n or 8,#points-1,function(a,t)
            local i=1+math.round(t*(#points-1))
            local p=points[i]
            return frames[i]*V(cos(a)*p[4],0,sin(a)*(p[6] or p[4])),p[5] or c
        end)
    end
    local function star(x,y,z,r,c)
        surface(10,2,function(a,t)
            local size=t==.5 and r*(math.cos(a*5)>0 and 1 or .42) or 0
            return V(x+sin(a)*size,y+cos(a)*size,z+(t-.5)*.11),c
        end)
    end
    local function eye(x,y,z,r,c)
        local f=CF(x,y,z)
        oval(f,r,r*1.14,r*.49,"1a102f",16)
        oval(f*CF(0,-r*.19,r*.18),r*.88,r*.83,r*.39,c,16)
        oval(f*CF(0,r*.13,r*.39),r*.71,r*.82,r*.26,"17132d",14)
        oval(f*CF(-r*.31,r*.48,r*.6),r*.255,r*.255,r*.11,"ffffff",10)
        oval(f*CF(r*.34,-r*.18,r*.65),r*.115,r*.115,r*.05,"ffffff",8)
    end
    paint(loft,oval,ribbon,star,eye,surface)
    local center=mesh:GetCenter()
    for _,id in mesh:GetVertices() do mesh:SetPosition(id,mesh:GetPosition(id)-center) end
    mesh:RemoveUnused()
    local baked=AssetService:CreateEditableMeshAsync(Content.fromObject(mesh),{FixedSize=true})
    mesh:Destroy()
    mesh=assert(baked,"Unable to compact sculpt")
    local part=AssetService:CreateMeshPartAsync(Content.fromObject(mesh),{CollisionFidelity=Enum.CollisionFidelity.Box})
    part.Anchored=true
    part.CanCollide=false
    part.CanTouch=false
    part.CanQuery=false
    part.Color=Color3.new(1,1,1)
    part.Material=Enum.Material.SmoothPlastic
    part.Name="Sculpt"
    return part,mesh
end
return sculpt
