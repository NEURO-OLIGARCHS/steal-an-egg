-- Static thumbnails for flat-shaded pets. Project the same painted triangles as Rig.bakeMesh
-- into small depth-buffered images, reserving EditableMesh memory for the world and selected pet.
local R=game.ReplicatedStorage
local art=require(R.Content.PetArt)
local mutation=require(R.Content.MutationFX)
local resolution=144
local size=Vector2.one*resolution
local view=CFrame.Angles(.19,-.4,0)
local light=Vector3.new(.45,.78,.6).Unit
local V=Vector3.new
local function triangle(pixels,depth,a,b,c,color)
    local ax,ay=a.X,a.Y
    local bx,by=b.X-ax,b.Y-ay
    local cx,cy=c.X-ax,c.Y-ay
    local det=bx*cy-cx*by
    if math.abs(det)<.001 then return end
    local left=math.max(0,math.ceil(math.min(ax,b.X,c.X)))
    local right=math.min(resolution-1,math.floor(math.max(ax,b.X,c.X)))
    local top=math.max(0,math.ceil(math.min(ay,b.Y,c.Y)))
    local bottom=math.min(resolution-1,math.floor(math.max(ay,b.Y,c.Y)))
    local z,bz,cz=a.Z,b.Z-a.Z,c.Z-a.Z
    bx,by,cx,cy=bx/det,by/det,cx/det,cy/det
    for y=top,bottom do
        local u=(left-ax)*cy-(y-ay)*cx
        local v=(y-ay)*bx-(left-ax)*by
        local pos=y*resolution+left
        for _=left,right do
            if u>=0 and v>=0 and u+v<=1 then
                local d=z+u*bz+v*cz
                if d>depth[pos+1] then
                    depth[pos+1]=d
                    buffer.writeu32(pixels,pos*4,color)
                end
            end
            u+=cy
            v-=by
            pos+=1
        end
    end
end

local function draw(data,variant)
    local groups={}
    local lo,hi=Vector3.one*1e6,-Vector3.one*1e6
    for _,g in data.parts do
        if not g.flat then return end
        local vertices={}
        groups[g]=vertices
        local origin=V(unpack(g.center))
        for i=1,#g.v,3 do
            local pt=view*(origin+V(g.v[i],g.v[i+1],g.v[i+2]))
            table.insert(vertices,pt)
            lo,hi=lo:Min(pt),hi:Max(pt)
        end
    end
    local mid=(lo+hi)*.5
    local scale=(resolution-3)/math.max(hi.X-lo.X,hi.Y-lo.Y)
    local pixels=buffer.create(resolution*resolution*4)
    local depth=table.create(resolution*resolution,-math.huge)
    local deadline=os.clock()+.003
    for g,vertices in groups do
        local t,n=g.t,g.n
        for i,pt in vertices do
            vertices[i]=(pt-mid)*V(scale,-scale,scale)+V(resolution/2,resolution/2,0)
        end
        local colors={}
        for i,code in g.c do
            colors[i]=Color3.fromHex(variant>1 and mutation.vertex(code,variant) or code)
        end
        for i=1,#t,5 do
            if i%256==1 and os.clock()>deadline then task.wait() deadline=os.clock()+.003 end
            local j=t[i+3]*3
            local normal=view*V(n[j-2],n[j-1],n[j])
            local k=g.material=="Neon" and 1.28 or .79+.36*normal:Dot(light)
            local c=colors[t[i+4]]
            local rgb=math.min(255,math.round(c.R*k*255))+math.min(255,math.round(c.G*k*255))*256
                +math.min(255,math.round(c.B*k*255))*65536
            triangle(pixels,depth,vertices[t[i]],vertices[t[i+1]],vertices[t[i+2]],rgb+0xff000000)
        end
    end
    local img=game.AssetService:CreateEditableImage({Size=size})
    if img then img:WritePixelsBuffer(Vector2.zero,size,pixels) end
    return img
end

local Portraits={}
Portraits.__index=Portraits
function Portraits.new()
    return setmetatable({images={},queue={}},Portraits)
end
function Portraits:destroy()
    self.closed=true
    table.clear(self.queue)
    for _,img in self.images do img:Destroy() end
    table.clear(self.images)
end
-- Read small pre-rendered cards without allocating eight textured 3D models.
local archive=require(R.Content.IndexPortraits)
local encoding=game:GetService("EncodingService")
function Portraits:static(parent,key,variant,sprites)
    local archive=sprites or archive
    if variant~=1 or not archive[key] or self.closed then return end
    local img=self.images[key]
    if not img then
        local dimensions=Vector2.new(archive.size,archive.height or archive.size)
        local count=dimensions.X*dimensions.Y
        img=game.AssetService:CreateEditableImage({Size=dimensions})
        if not img then return end
        local bytes=encoding:Base64Decode(buffer.fromstring(archive[key]))
        local data=encoding:DecompressBuffer(bytes,Enum.CompressionAlgorithm.Zstd)
        local pixels=buffer.create(count*4)
        for i=0,count-1 do
            local index=buffer.readu8(data,1024+i)
            buffer.writeu32(pixels,i*4,buffer.readu32(data,index*4))
        end
        img:WritePixelsBuffer(Vector2.zero,dimensions,pixels)
        self.images[key]=img
    end
    local label=Instance.new("ImageLabel")
    label.Name="Portrait"
    label.BackgroundTransparency=1
    label.Size=UDim2.fromScale(1,1)
    label.ScaleType=Enum.ScaleType.Fit
    label.ZIndex=4
    label.ImageContent=Content.fromObject(img)
    label.Parent=parent
    return label
end
function Portraits:attach(parent,key,variant,fallback)
    local baked=self:static(parent,key,variant)
    if baked then return baked end
    local mesh=R.Content.PetMeshes:FindFirstChild(key)
    -- Textured sculpts have no flat triangles to project. Their cards use the real model.
    if mesh and require(mesh).sculpt then return fallback() end
    if not mesh and (R.Library.RanchPets:FindFirstChild(key) or not art.has(key)) then
        return fallback()
    end
    local label=Instance.new("ImageLabel")
    label.Name="Portrait"
    label.BackgroundTransparency=1
    label.Size=UDim2.fromScale(1,.93)
    label.ScaleType=Enum.ScaleType.Fit
    label.ZIndex=4
    label.Parent=parent
    local id=key.."/"..variant
    local function fill()
        if not label.Parent then return end
        local img=self.images[id]
        if not img then
            local data=mesh and require(R.Content.MeshPack)(mesh) or art.build(key)
            img=draw(data,variant)
            if self.closed then
                if img then img:Destroy() end
                return
            end
            self.images[id]=img
        end
        if not label.Parent then return end
        if img then label.ImageContent=Content.fromObject(img) else fallback().Parent=label end
    end
    table.insert(self.queue,fill)
    if not self.busy then
        self.busy=true
        task.defer(function()
            while #self.queue>0 do
                local job=table.remove(self.queue,1)
                local ok,err=pcall(job)
                if not ok then warn("Ranch portrait",err) end
            end
            self.busy=false
        end)
    end
    return label
end
return Portraits
