-- Client-only voxel eggs baked into EditableMesh MeshParts. No upload or asset ID is needed.
-- Every exposed voxel face is a bevelled tile (raised centre, slanted rim) with baked shading.
-- Groups: Body (SmoothPlastic, vertex colours), Glow (Neon), Glass (translucent crystals).
-- Egg space matches EggArt.egg: centre at the origin, shell about 1.72 x 2.0 studs.
-- Part.Color multiplies the vertex colours, so white keeps the authored palette and tints shimmer.
local AssetService=game:GetService("AssetService")
local R=game.ReplicatedStorage
local C=require(R.Balance)
local V,hex=Vector3.new,Color3.fromHex
local M={}
local S=.38           -- voxel size in studs (coarse enough to keep mesh memory small)
local BEVEL=.2*S      -- rim width
local RAISE=.06*S     -- tile centre lift
local RX,HY=1.72,2.02 -- shell radius and half height
local cache={}
local backoff={}
local busy=false

local function hash(i,j,k,seed)
    local n=math.sin(i*127.1+j*311.7+k*74.7+(seed or 0)*19.3)*43758.5453
    return n-math.floor(n)
end
local function noise(x,y,z,scale,seed)
    -- Blocky value noise: constant per cell of `scale` voxels.
    return hash(math.floor(x/scale),math.floor(y/scale),math.floor(z/scale),seed)
end
local function shellRadius(y)
    local t=y/HY
    if math.abs(t)>=1 then return 0 end
    return RX*math.sqrt(1-t*t)*(1-.1*t)
end
-- Voxel set ----------------------------------------------------------------
local Grid={}
Grid.__index=Grid
local function newGrid()
    return setmetatable({cells={}},Grid)
end
local function key(i,j,k) return i..","..j..","..k end
function Grid:set(i,j,k,color,group)
    self.cells[key(i,j,k)]={i=i,j=j,k=k,color=color,group=group or "Body"}
end
function Grid:get(i,j,k) return self.cells[key(i,j,k)] end
function Grid:clear(i,j,k) self.cells[key(i,j,k)]=nil end
-- World point (egg space) to the voxel containing it.
local function cell(p) return math.floor(p.X/S),math.floor(p.Y/S),math.floor(p.Z/S) end
local function center(i,j,k) return V((i+.5)*S,(j+.5)*S,(k+.5)*S) end
function Grid:point(p,color,group)
    local i,j,k=cell(p)
    self:set(i,j,k,color,group)
end
-- Voxel chain from a to b with a radius that tapers from r0 to r1.
function Grid:chain(a,b,r0,r1,color,group,tipColor,tipGroup)
    local steps=math.max(1,math.ceil((b-a).Magnitude/(S*.5)))
    for s=0,steps do
        local t=s/steps
        local p=a:Lerp(b,t)
        local r=r0+(r1-r0)*t
        local n=math.ceil(r/S)
        for x=-n,n do for y=-n,n do for z=-n,n do
            local o=V(x,y,z)*S
            if o.Magnitude<=r+S*.25 then
                local tip=t>.82 and tipColor
                self:point(p+o,tip or color,tip and tipGroup or group)
            end
        end end end
    end
end
-- Curved chain through a quadratic Bezier.
function Grid:curve(a,c,b,r0,r1,color,group,tipColor,tipGroup)
    local last=a
    for s=1,8 do
        local t=s/8
        local p=a*(1-t)^2+c*2*t*(1-t)+b*t*t
        self:chain(last,p,r0+(r1-r0)*(t-.125),r0+(r1-r0)*t,color,group,t>.85 and tipColor or nil,tipGroup)
        last=p
    end
end
function Grid:ring(y,radius,thick,color,group,every)
    local n=math.ceil((radius+thick)/S)+1
    for i=-n,n do for k=-n,n do
        local c=center(i,0,k)
        local d=math.sqrt(c.X^2+c.Z^2)
        if math.abs(d-radius)<=thick then
            local a=math.atan2(c.Z,c.X)
            if not every or math.floor((a+math.pi)/(math.pi*2)*every*2)%2==0 then
                self:set(i,math.floor(y/S),k,color,group)
            end
        end
    end end
end
-- Surface voxel nearest to a direction from the centre (azimuth a, height y).
function Grid:surface(a,y,out)
    local r=shellRadius(y)+(out or 0)
    return V(math.cos(a)*r,y,math.sin(a)*r)
end

-- Mesh emission --------------------------------------------------------------
local DIRS={V(1,0,0),V(-1,0,0),V(0,1,0),V(0,-1,0),V(0,0,1),V(0,0,-1)}
local function tangents(n)
    if math.abs(n.Y)>.5 then return V(1,0,0),V(0,0,1) end
    if math.abs(n.X)>.5 then return V(0,1,0),V(0,0,1) end
    return V(1,0,0),V(0,1,0)
end
local Builder={}
Builder.__index=Builder
local function newBuilder()
    return setmetatable({faces={},count=0},Builder)
end
-- One bevelled tile: 8 shared vertices (4 outer, 4 inner) and 5 quads given as
-- vertex index lists with their outward hint and colour.
function Builder:tile(points,quads)
    table.insert(self.faces,{points=points,quads=quads})
    self.count+=#quads*2
end
local function shade(c,k)
    return Color3.new(math.clamp(c.R*k,0,1),math.clamp(c.G*k,0,1),math.clamp(c.B*k,0,1))
end
local function emitFace(b,cpos,n,color,jitter)
    local u,w=tangents(n)
    local h=S/2
    local fc=cpos+n*h
    local o={fc-u*h-w*h,fc+u*h-w*h,fc+u*h+w*h,fc-u*h+w*h}
    local hi=h-BEVEL
    local lift=n*RAISE
    local inner={fc-u*hi-w*hi+lift,fc+u*hi-w*hi+lift,fc+u*hi+w*hi+lift,fc-u*hi+w*hi+lift}
    -- Light from above-front: top faces brighter, bottoms darker.
    local light=.92+n.Y*.1+jitter
    local points={o[1],o[2],o[3],o[4],inner[1],inner[2],inner[3],inner[4]}
    local quads={{5,6,7,8,n,shade(color,light*1.06)}}
    for e=1,4 do
        local e2=e%4+1
        local mid=(o[e]+o[e2])/2-fc
        table.insert(quads,{e,e2,e2+4,e+4,(n+mid.Unit*.6).Unit,shade(color,light*.84)})
    end
    b:tile(points,quads)
end
-- Bevelled tile on an arbitrary planar quad o1..o4 with outward normal n.
local function emitTile(b,o,n,color,raise,light)
    local c=(o[1]+o[2]+o[3]+o[4])/4
    local lift=n*raise
    local inner={}
    for i=1,4 do
        local d=o[i]-c
        local inset=math.min(BEVEL,d.Magnitude*.45)
        inner[i]=o[i]-d.Unit*inset*1.41+lift
    end
    local points={o[1],o[2],o[3],o[4],inner[1],inner[2],inner[3],inner[4]}
    local quads={{5,6,7,8,n,shade(color,light*1.06)}}
    for e=1,4 do
        local e2=e%4+1
        local mid=((o[e]+o[e2])/2-c)
        table.insert(quads,{e,e2,e2+4,e+4,(n+mid.Unit*.6).Unit,shade(color,light*.84)})
    end
    b:tile(points,quads)
end
-- Lathe shell: stacked rings of outward tiles give a clean egg silhouette with
-- reference-style bevelled bricks. Ledges between rings are tiled too.
local RINGS=11
local function lathe(groups,paint,checkpoint)
    local function builder(name)
        local b=groups[name]
        if not b then b=newBuilder() groups[name]=b end
        return b
    end
    local h=HY*2/RINGS
    local radii,segs={},{}
    for j=1,RINGS do
        local y=-HY+(j-.5)*h
        radii[j]=shellRadius(y)*1.02
        segs[j]=math.max(6,math.floor(math.pi*2*radii[j]/S/2+.5)*2)
    end
    for j=1,RINGS do
        checkpoint()
        local y0,y1=-HY+(j-1)*h,-HY+j*h
        local r,n=radii[j],segs[j]
        for s=0,n-1 do
            local a0,a1=s/n*math.pi*2,(s+1)/n*math.pi*2
            local am=(a0+a1)/2
            local p=V(math.cos(am)*r,(y0+y1)/2,math.sin(am)*r)
            local color,group=paint(s,j,0,p)
            local o={V(math.cos(a0)*r,y0,math.sin(a0)*r),V(math.cos(a1)*r,y0,math.sin(a1)*r),
                V(math.cos(a1)*r,y1,math.sin(a1)*r),V(math.cos(a0)*r,y1,math.sin(a0)*r)}
            local normal=V(math.cos(am),0,math.sin(am))
            local raise=RAISE+(hash(s,j,0,11)>.86 and S*.12 or 0)
            local jitter=(hash(s,j,0,3)-.5)*.06
            emitTile(builder(group or "Body"),o,normal,color,raise,1.04+jitter)
        end
        -- Ledge to the next ring (or the cap) uses this ring's segmentation.
        for _,edge in {{j,j+1,y1,1},{j,j-1,y0,-1}} do
            local other=radii[edge[2]] or 0
            if other<r-.02 then
                local up=edge[4]
                local inner=math.max(0,other-.02)
                for s=0,n-1 do
                    local a0,a1=s/n*math.pi*2,(s+1)/n*math.pi*2
                    local am=(a0+a1)/2
                    local yy=edge[3]
                    local p=V(math.cos(am)*(r+inner)/2,yy,math.sin(am)*(r+inner)/2)
                    local color,group=paint(s,j,up,p)
                    local o={V(math.cos(a0)*r,yy,math.sin(a0)*r),V(math.cos(a1)*r,yy,math.sin(a1)*r),
                        V(math.cos(a1)*inner,yy,math.sin(a1)*inner),V(math.cos(a0)*inner,yy,math.sin(a0)*inner)}
                    if inner<.01 then o[3]=V(0,yy,0) o[4]=V(math.cos(am)*.005,yy,math.sin(am)*.005) end
                    -- Ledges are flat quads to save mesh memory.
                    builder(group or "Body"):tile(o,{{1,2,3,4,V(0,up,0),shade(color,up>0 and 1.04 or .8)}})
                end
            end
        end
    end
end
-- Cells inside the egg volume are hollow; faces looking into them are never seen.
local function insideShell(i,j,k)
    local p=center(i,j,k)
    local r=shellRadius(p.Y)-.6*S
    return r>0 and p.X^2+p.Z^2<r*r
end
local function emitGrid(grid,checkpoint)
    local groups={}
    if grid.paint then lathe(groups,grid.paint,checkpoint) end
    for _,c in grid.cells do
        checkpoint()
        local b=groups[c.group]
        if not b then b=newBuilder() groups[c.group]=b end
        local p=center(c.i,c.j,c.k)
        local jitter=(hash(c.i,c.j,c.k,3)-.5)*.06
        for _,n in DIRS do
            local other=grid:get(c.i+n.X,c.j+n.Y,c.k+n.Z)
            -- Faces between different groups stay so glass and glow read as their own pieces.
            if (not other or other.group~=c.group) and not (not other and insideShell(c.i+n.X,c.j+n.Y,c.k+n.Z)) then
                emitFace(b,p,n,c.color,jitter)
            end
        end
    end
    return groups
end
local function bake(b,name,checkpoint)
    local mesh=assert(AssetService:CreateEditableMesh(),"Mesh memory budget exhausted")
    local colors={}
    local function colorId(c)
        local k=c:ToHex()
        local id=colors[k]
        if not id then id=mesh:AddColor(c,1) colors[k]=id end
        return id
    end
    local low,high=V(math.huge,math.huge,math.huge),V(-math.huge,-math.huge,-math.huge)
    for _,f in b.faces do
        for _,q in f.points do low,high=low:Min(q),high:Max(q) end
    end
    local mid=(low+high)/2
    local normals={}
    local function normalId(n)
        local k=string.format("%.2f,%.2f,%.2f",n.X,n.Y,n.Z)
        local id=normals[k]
        if not id then id=mesh:AddNormal(n) normals[k]=id end
        return id
    end
    for i,f in b.faces do
        if i%16==1 then checkpoint() end
        local ids={}
        for i,q in f.points do ids[i]=mesh:AddVertex(q-mid) end
        for _,q in f.quads do
            local a,bb,c,d=q[1],q[2],q[3],q[4]
            local pa,pb,pc=f.points[a],f.points[bb],f.points[c]
            local n=(pb-pa):Cross(pc-pa)
            if n.Magnitude>1e-9 then
                -- EditableMesh front faces wind counter-clockwise when seen from outside.
                if n:Dot(q[5])<0 then a,bb,c,d=d,c,bb,a n=-n end
                local nid=normalId(n.Unit)
                local col=colorId(q[6])
                for _,tri in {{a,bb,c},{a,c,d}} do
                    local face=mesh:AddTriangle(ids[tri[1]],ids[tri[2]],ids[tri[3]])
                    mesh:SetFaceNormals(face,{nid,nid,nid})
                    mesh:SetFaceColors(face,{col,col,col})
                end
            end
        end
    end
    local ok,baked=pcall(function() return AssetService:CreateEditableMeshAsync(Content.fromObject(mesh),{FixedSize=true}) end)
    if ok and baked then mesh:Destroy() mesh=baked end
    local part=AssetService:CreateMeshPartAsync(Content.fromObject(mesh),{CollisionFidelity=Enum.CollisionFidelity.Box})
    part.Name=name
    part.Anchored=true
    part.CanCollide=false
    part.CanTouch=false
    part.CanQuery=false
    part.CastShadow=false
    part.Color=Color3.new(1,1,1)
    return {part=part,center=mid,mesh=mesh}
end

-- Designs ----------------------------------------------------------------------
-- Each theme paints the shell and adds features. `pal` is EggArt's palette as Color3.
local designs={}
local function shell(grid,paint)
    grid.paint=paint
end
local function voxelShell(grid,paint)
    local ni,nj=math.ceil(RX*1.12/S)+1,math.ceil(HY/S)+1
    for j=-nj,nj do
        for i=-ni,ni do
            for k=-ni,ni do
                local p=center(i,j,k)
                local r=shellRadius(p.Y)
                if r>0 and p.X^2+p.Z^2<=r*r then
                    -- Hollow interior: only cells within two voxels of the surface.
                    if p.X^2+p.Z^2>=(r-2.2*S)^2 or math.abs(p.Y)>HY-2.2*S then
                        local color,group=paint(i,j,k,p)
                        grid:set(i,j,k,color,group)
                    end
                end
            end
        end
    end
end
local function band(p,y,width) return math.abs(p.Y-y)<width end
local function front(p,a,y,size)
    -- Is p near the surface point at azimuth a and height y?
    local target=V(math.cos(a)*shellRadius(y),y,math.sin(a)*shellRadius(y))
    return (p-target).Magnitude<size
end
designs.jungle=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if band(p,-.75,.17) then return hex("3b8f2b") end
        local n=noise(i,j,k,3,1)
        if n>.78 then return pal[3] end
        if n<.25 then return pal[1] end
        if hash(i,j,k,7)>.965 then return pal[4],"Glow" end
        return pal[2]
    end)
    for l=0,6 do
        local a=l*math.pi*2/7
        local base=V(math.cos(a)*.45,HY-.2,math.sin(a)*.45)
        local tip=V(math.cos(a)*1.75,HY+.95,math.sin(a)*1.75)
        grid:curve(base,V(math.cos(a)*.9,HY+1.15,math.sin(a)*.9),tip,.22,.08,l%2==0 and hex("6dcb41") or hex("349951"),"Body",hex("b6ff6a"),"Glow")
    end
    for l=0,9 do
        local a=l*math.pi/5
        grid:chain(grid:surface(a,-.75,.05),grid:surface(a+.2,-.45,.25),.13,.1,hex("2f8a25"))
    end
    grid:chain(V(0,HY-.1,0),V(0,HY+.55,0),.22,.2,pal[4],"Glow")
end
designs.valley=function(grid,pal)
    shell(grid,function(i,j,k,p)
        local swirl=math.sin(math.atan2(p.Z,p.X)*3+p.Y*2.2)
        if hash(i,j,k,5)>.97 then return pal[4],"Glow" end
        if swirl>.55 then return pal[1] end
        if swirl<-.7 then return pal[3] end
        return pal[2]
    end)
    -- Mushroom cap with white dots.
    for y=0,3 do
        local yy=HY-.35+y*S
        local radius=2.15-y*.42
        local n=math.ceil(radius/S)
        for i=-n,n do for k=-n,n do
            local c=center(i,0,k)
            local d=math.sqrt(c.X^2+c.Z^2)
            if d<=radius then
                local dot=noise(i,y,k,2,9)>.72 and d>radius-1.1
                grid:set(i,math.floor(yy/S),k,dot and hex("ffffff") or hex("ff3d6e"))
            end
        end end
    end
    for l=0,4 do
        local a=l*math.pi*2/5+.3
        local base=grid:surface(a,-.9,.05)
        grid:chain(base,base+V(math.cos(a),0,math.sin(a))*.35+V(0,.3,0),.12,.12,hex("fff1d6"))
        grid:chain(base+V(math.cos(a),0,math.sin(a))*.4+V(0,.45,0),base+V(math.cos(a),0,math.sin(a))*.45+V(0,.55,0),.28,.18,pal[4],"Glow")
    end
end
designs.plush=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if band(p,0,.17) then
            return (math.floor(math.atan2(p.Z,p.X)*5)%2==0) and hex("ffffff") or pal[3]
        end
        local n=noise(i,j,k,3,2)
        if n>.7 then return pal[1] end
        if front(p,math.pi/2,.9,.55) then return hex("ff5fa8"),"Glow" end
        return pal[2]
    end)
    for side=-1,1,2 do
        grid:curve(V(0,HY+.1,0),V(side*.6,HY+.75,0),V(side*1.05,HY+.25,0),.24,.2,hex("ff5fa8"))
    end
    grid:chain(V(0,HY,0),V(0,HY+.35,0),.25,.25,hex("ff3d8f"))
    for l=0,3 do
        local a=l*math.pi/2+math.pi/4
        grid:chain(grid:surface(a,-.6,.02),grid:surface(a,-.6,.18),.13,.13,pal[4],"Glow")
    end
end
designs.cursed=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if front(p,math.pi/2,.55,.62) then
            return front(p,math.pi/2,.55,.22) and hex("12061f") or pal[4],"Glow"
        end
        local crack=math.abs(math.sin(p.X*3.1+p.Y*2.3)+math.cos(p.Z*2.7-p.Y))<.12
        if crack then return pal[4],"Glow" end
        local n=noise(i,j,k,3,4)
        if n>.7 then return pal[3] end
        if n<.2 then return pal[1] end
        return pal[2]
    end)
    for side=-1,1,2 do
        local base=V(side*1.25,1.05,0)
        grid:curve(base,V(side*2.3,1.6,0),V(side*1.85,3.2,.1),.32,.1,pal[3],"Body",pal[4],"Glow")
    end
    for l=0,7 do
        local a=l*math.pi/4
        grid:chain(grid:surface(a,-1.05,0),grid:surface(a,-1.25,.55),.16,.06,hex("2a1745"))
    end
end
designs.factory=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if band(p,-.3,.2) then return hex("7a8396") end
        if band(p,.55,.09) or band(p,-1.1,.09) then return hex("3d3448") end
        if front(p,math.pi/2,.95,.42) then return pal[4],"Glow" end
        local plate=(i+math.floor(p.Y/ (S*3)))%4==0
        return plate and pal[1] or pal[2]
    end)
    for l=0,11 do
        local a=l*math.pi/6
        grid:chain(grid:surface(a,-.3,0),grid:surface(a,-.3,.32),.16,.16,hex("9aa3b5"))
    end
    for l=0,5 do
        local a=l*math.pi/3+.25
        grid:chain(grid:surface(a,.95,0),grid:surface(a,.95,.12),.1,.1,hex("ffe08a"))
    end
    grid:chain(V(.45,HY-.2,0),V(.45,HY+.95,0),.26,.26,hex("6b7385"))
    grid:ring(HY+1,.36,.14,pal[4],"Glow")
end
designs.celestial=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if band(p,-.95,.12) or band(p,.75,.1) then return pal[2] end
        if front(p,math.pi/2,.0,.45) then return hex("fff2a0"),"Glow" end
        local t=(p.Y+HY)/(HY*2)
        if hash(i,j,k,8)>.95 then return hex("ffffff"),"Glow" end
        return pal[2]:Lerp(pal[1],math.clamp(t*1.4,0,1))
    end)
    grid:ring(HY+.55,1.05,.14,hex("ffe27a"),"Glow")
    for side=-1,1,2 do
        for f=0,4 do
            local root=V(side*1.45,.25+f*.3,-.15)
            local tip=V(side*(2.75-f*.25),.1+f*.62,-.35)
            grid:curve(root,(root+tip)/2+V(0,.35,0),tip,.2,.1,f%2==0 and hex("ffffff") or hex("e3f2ff"),"Body",hex("fff7c8"),"Glow")
        end
    end
end
designs.savanna=function(grid,pal)
    shell(grid,function(i,j,k,p)
        local zig=math.abs((p.Y*3+math.abs(math.sin(math.atan2(p.Z,p.X)*4))*1.2)%1.4-.7)<.13
        if zig and p.Y<.9 then return pal[3] end
        if front(p,math.pi/2,.25,.45) then return pal[4],"Glow" end
        return noise(i,j,k,3,6)>.75 and pal[1] or pal[2]
    end)
    for l=0,11 do
        local a=l*math.pi/6
        local base=grid:surface(a,1.25,-.05)
        grid:chain(base,base+V(math.cos(a)*.75,1.0,math.sin(a)*.75),.2,.07,l%2==0 and pal[2] or pal[4],"Body",hex("fff2a0"),"Glow")
    end
end
designs.frost=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if p.Y>1.1+noise(i,0,k,2,3)*.35 then return hex("ffffff") end
        if front(p,math.pi/2,.1,.4) then return hex("e8fbff"),"Glow" end
        local n=noise(i,j,k,3,5)
        if n>.75 then return pal[3] end
        if n<.3 then return pal[1] end
        return pal[2]
    end)
    for l=0,6 do
        local a=l*math.pi*2/7
        local base=V(math.cos(a)*.6,HY-.35,math.sin(a)*.6)
        local h=l%2==0 and 1.6 or 1.0
        grid:chain(base,base+V(math.cos(a)*.55,h,math.sin(a)*.55),.26,.07,pal[4],"Glass")
    end
    grid:chain(V(0,HY-.2,0),V(0,HY+2.0,0),.32,.08,hex("e8fbff"),"Glass")
    for l=0,3 do
        local a=l*math.pi/2+.5
        local base=grid:surface(a,-.4,0)
        grid:chain(base,base+V(math.cos(a)*.8,.45,math.sin(a)*.8),.2,.06,pal[4],"Glass")
    end
end
designs.marble=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if band(p,-.85,.13) or band(p,.55,.1) then return pal[4] end
        local vein=math.abs(math.sin(p.X*2.2+p.Y*3.4+math.sin(p.Z*2)))<.09
        if vein then return hex("b8b0a3") end
        if front(p,math.pi/2,-.15,.35) then return hex("5ad7ff"),"Glow" end
        return noise(i,j,k,3,2)>.6 and pal[1] or pal[2]
    end)
    grid:ring(HY-.2,1.05,.2,pal[4])
    for l=0,7 do
        local a=l*math.pi/4
        local base=V(math.cos(a)*1.05,HY-.1,math.sin(a)*1.05)
        grid:chain(base,base+V(0,l%2==0 and .9 or .55,0),.16,.08,pal[4],"Body",l%2==0 and hex("ff4f6d") or nil,"Glow")
    end
end
designs.neon=function(grid,pal)
    shell(grid,function(i,j,k,p)
        local a=math.atan2(p.Z,p.X)
        local trace=(math.floor(a*8/math.pi)%3==0 and noise(i,j,k,3,7)>.35) or (j%4==0 and noise(i,j,k,3,8)>.5)
        if trace then return noise(i,j,k,4,9)>.5 and pal[4] or pal[5],"Glow" end
        return noise(i,j,k,3,1)>.7 and pal[3] or pal[2]
    end)
    grid:chain(V(0,HY-.1,0),V(0,HY+.9,0),.12,.12,hex("6a6fa8"))
    grid:chain(V(0,HY+.85,0),V(0,HY+1.1,0),.24,.2,pal[4],"Glow")
    for side=-1,1,2 do
        grid:chain(V(side*1.3,.9,0),V(side*1.95,1.55,0),.13,.13,hex("6a6fa8"))
        grid:chain(V(side*1.95,1.55,0),V(side*2.05,1.65,0),.2,.2,pal[5],"Glow")
    end
end
designs.vault=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if band(p,-.25,.2) then return hex("ffd24a") end
        local diamond=(math.abs(i)+math.abs(j))%4==0
        if diamond and p.Y>.2 then return hex("ffe48a") end
        if front(p,math.pi/2,-.25,.42) then return pal[4],"Glow" end
        return noise(i,j,k,3,3)>.72 and pal[3]:Lerp(pal[4],.3) or pal[3]
    end)
    grid:chain(V(0,HY-.1,0),V(0,HY+.45,0),.42,.38,hex("ffd24a"))
    grid:ring(HY+.75,.3,.12,hex("ffe066"))
    for l=0,5 do
        local a=l*math.pi/3
        grid:chain(grid:surface(a,-1.05,0),grid:surface(a,-1.05,.35),.18,.18,hex("ffe066"))
    end
end
designs.event=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if hash(i,j,k,2)>.94 then return hex("ffffff"),"Glow" end
        return noise(i,j,k,3,4)>.6 and pal[4] or pal[2]
    end)
    for l=0,7 do
        local a=l*math.pi/4
        local base=V(math.cos(a)*.9,HY-.2,math.sin(a)*.9)
        grid:chain(base,base+V(math.cos(a)*.4,.8,math.sin(a)*.4),.16,.06,pal[4],"Body",hex("ffffff"),"Glow")
    end
end
-- The Jackpot egg: rainbow bricks, gold bands, starry glow and a jewelled crown.
designs.jackpot=function(grid,pal)
    shell(grid,function(i,j,k,p)
        if band(p,-.8,.13) or band(p,.7,.11) then return hex("ffd24a") end
        if hash(i,j,k,4)>.9 then return hex("ffffff"),"Glow" end
        local hue=((p.Y+HY)/(HY*2)*.85+math.atan2(p.Z,p.X)/(math.pi*2)*.15)%1
        return Color3.fromHSV(hue,.62,1),hash(i,j,k,6)>.75 and "Glow" or nil
    end)
    grid:ring(HY-.15,1.0,.2,hex("ffd24a"))
    for l=0,9 do
        local a=l*math.pi/5
        local base=V(math.cos(a)*1.0,HY-.05,math.sin(a)*1.0)
        grid:chain(base,base+V(math.cos(a)*.25,l%2==0 and 1.1 or .7,math.sin(a)*.25),.17,.07,hex("ffd24a"),"Body",
            Color3.fromHSV(l/10,.7,1),"Glow")
    end
    grid:ring(HY+1.15,.85,.12,hex("fff2a0"),"Glow",8)
    for side=-1,1,2 do
        for f=0,3 do
            local root=V(side*1.45,.35+f*.3,-.15)
            local tip=V(side*(2.6-f*.25),.2+f*.6,-.35)
            grid:curve(root,(root+tip)/2+V(0,.35,0),tip,.2,.1,hex("ffe48a"),"Body",hex("ffffff"),"Glow")
        end
    end
end
-- Rare deposits get glowing crystals bursting from the shell.
local function crystals(grid,pal,count,seed)
    for l=1,count do
        local a=l*2.39+seed
        local y=-.6+((l*.37+seed)%1)*1.6
        local base=grid:surface(a,y,-.1)
        local out=V(math.cos(a),.9,math.sin(a)).Unit
        grid:chain(base,base+out*(.85+(l%2)*.4),.2,.05,pal[4]:Lerp(Color3.new(1,1,1),.35),"Glass")
    end
end

local function themeKey(id)
    local theme=require(R.EggArt).theme(id)
    local tier=C.Rocks[id][2]
    return theme,tier>=4 and math.min(3,tier-3) or 0
end
function M.key(id)
    return (themeKey(id))
end
function M.warm(id)
    local k=M.key(id)
    local entry=cache[k]
    if entry then
        while entry.loading do task.wait() end
        return entry.ready
    end
    -- Let the current nearby deposits retry. Never queue a whole route of
    -- obsolete bakes behind a slow theme while the player is moving.
    if busy or (backoff[k] or 0)>os.clock() then return false end
    entry={loading=true,ready=false,parts={}}
    cache[k]=entry
    busy=true
    local ok,err=pcall(function()
        local theme,rare=themeKey(id)
        local pal={}
        for i,c in require(R.EggArt).palette(id) do pal[i]=hex(c) end
        local grid=newGrid()
        local design=designs[theme] or designs.event
        design(grid,pal)
        crystals(grid,pal,3,#theme)
        -- Bound synchronous mesh work while crossing themes at full speed.
        local deadline=os.clock()+.002
        local function checkpoint()
            if os.clock()>deadline then
                task.wait()
                deadline=os.clock()+.002
            end
        end
        local groups=emitGrid(grid,checkpoint)
        for name,b in groups do
            task.wait()
            deadline=os.clock()+.002
            local item=bake(b,name,checkpoint)
            local p=item.part
            if name=="Glow" then
                p.Material=Enum.Material.Neon
            elseif name=="Glass" then
                p.Material=Enum.Material.Glass
                p.Transparency=.25
                p.Reflectance=.1
            else
                p.Material=Enum.Material.SmoothPlastic
            end
            table.insert(entry.parts,item)
        end
        entry.palette=pal
    end)
    busy=false
    entry.ready=ok
    entry.loading=false
    if not ok then
        -- Free the slot and back off so creature sculpts get the memory first.
        cache[k]=nil
        backoff[k]=os.clock()+3
        for _,item in entry.parts do item.part:Destroy() item.mesh:Destroy() end
        warn("EggMesh: unable to bake "..k..", using part eggs for now.",err)
    end
    return ok
end
-- Residency: eggs bake only while a nearby deposit uses them, so EditableMesh memory
-- stays free for creature sculpts. Unused themes are destroyed after a short grace.
function M.acquire(id)
    local k=M.key(id)
    if not M.warm(id) then return false end
    local entry=cache[k]
    entry.users=(entry.users or 0)+1
    return true
end
function M.release(id)
    local k=M.key(id)
    local entry=cache[k]
    if not entry or not entry.ready then return end
    entry.users=math.max(0,(entry.users or 0)-1)
    if entry.users>0 then return end
    task.delay(.3,function()
        if cache[k]~=entry or (entry.users or 0)>0 then return end
        cache[k]=nil
        for _,item in entry.parts do
            item.part:Destroy()
            item.mesh:Destroy()
        end
    end)
end
function M.ready(id)
    local entry=cache[M.key(id)]
    return entry~=nil and entry.ready
end
-- Never yields. Model in egg space (pivot at the egg centre), or nil until warm finishes.
-- Invisible "Scale" tone parts let the hatch shatter colour its shards from the palette.
function M.build(id)
    local entry=cache[M.key(id)]
    if not entry or not entry.ready then return nil end
    local model=Instance.new("Model")
    model.Name="EggMesh"
    for _,item in entry.parts do
        local p=item.part:Clone()
        p.CFrame=CFrame.new(item.center)
        p.Parent=model
    end
    local pal=entry.palette
    for i,y in {-1.4,-.5,.4,1.3} do
        local t=Instance.new("Part")
        t.Name="Scale"
        t.Size=V(.2,.2,.2)
        t.Transparency=1
        t.Anchored=true
        t.CanCollide=false
        t.CanQuery=false
        t.CanTouch=false
        t.CastShadow=false
        t.Color=i<3 and pal[2] or pal[1]
        t.CFrame=CFrame.new(0,y,0)
        t.Parent=model
    end
    model.WorldPivot=CFrame.new()
    return model
end
return M
