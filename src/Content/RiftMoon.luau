-- Surface treatment for the existing eclipse mesh. No shell, particles or extra geometry.
local Moon={}
local AssetService=game:GetService("AssetService")
local V2=Vector2.new
local size=80
local dimensions=V2(size,size)
local tau=math.pi*2
local dark=Color3.fromRGB(9,4,18)

function Moon.map(mesh)
    -- The camera-facing sphere and its stone points share a part. Keep the points
    -- painted and project the sphere along its local Z axis, with no meridian seam.
    local radius=1.397
    local uv={}
    local white=mesh:AddColor(Color3.new(1,1,1),1)
    local plain=mesh:AddUV(V2(.018,.018))
    for _,id in mesh:GetVertices() do
        local p=mesh:GetPosition(id)
        if math.abs(p.Magnitude-radius)<.003 then
            uv[id]=mesh:AddUV(V2(.5+.473*p.X/radius,.5-.473*p.Y/radius))
        end
    end
    for _,face in mesh:GetFaces() do
        local ids=mesh:GetFaceVertices(face)
        local a,b,c=uv[ids[1]],uv[ids[2]],uv[ids[3]]
        if a and b and c then
            mesh:SetFaceUVs(face,{a,b,c})
            mesh:SetFaceColors(face,{white,white,white})
        else
            mesh:SetFaceUVs(face,{plain,plain,plain})
        end
    end
end

-- Cache the warped phase fields once. Each frame only shifts two waves through
-- those fields. All visible dragons share one image and one upload per tick.
local function create(image)
    local pixels=buffer.create(size*size*4)
    local field=buffer.create(size*size*4)
    local wave,palette={},{}
    for i=0,255 do
        wave[i]=math.sin(tau*i/256)
        local q=i/255
        palette[i]=0xff000000+math.floor(13+195*q)*65536+math.floor(3+39*q)*256+math.floor(5+114*q)
    end
    for i=0,size*size-1 do
        local x=((i%size+.5)/size-.5)/.473
        local y=((math.floor(i/size)+.5)/size-.5)/.473
        local z=math.sqrt(math.max(0,1-x*x-y*y))
        local fold=math.noise(x*2.7,y*2.7,z*2.7)+.33*math.noise(6*x,6*y,6*z)
        local stream=y*1.65-x*.84+fold*1.24+.4*z
        local ripple=x*1.4+y*.8+.87*fold-z*.78
        local at=i*4
        buffer.writeu8(field,at,math.floor(256*stream)%256)
        buffer.writeu8(field,at+1,math.floor(256*ripple)%256)
        buffer.writeu8(field,at+2,math.floor(255*(1-z)^2))
        buffer.writeu8(field,at+3,math.floor(255*math.clamp(.56+fold*.66,0,1)))
    end
    local last=-2
    return function(t,calm)
        local tickId=math.floor(t*16)
        if tickId-last<(calm and 2 or 1) then return end
        last=tickId
        local frame=tickId%256
        for at=0,buffer.len(field)-4,4 do
            local a=buffer.readu8(field,at)
            local b=buffer.readu8(field,at+1)
            local edge=buffer.readu8(field,at+2)
            local w=wave[(b+frame)%256]
            local crest=math.max(0,wave[(a-2*frame+math.floor(24*w))%256])
            local intensity=edge*.145+buffer.readu8(field,at+3)*(.078+.047*w+crest^4*(.399+.215*w))
            buffer.writeu32(pixels,at,palette[math.floor(intensity)])
        end
        -- Reserve a white texel patch outside the projection for the stone points.
        for row=0,4 do buffer.fill(pixels,row*size*4,255,20) end
        image:WritePixelsBuffer(Vector2.zero,dimensions,pixels)
    end
end

local image,paint,users
function Moon.bind(part)
    part.Material=Enum.Material.Fabric -- matte response across the existing spherical normals
    part.Color=dark
    if not image then
        local ok,result=pcall(AssetService.CreateEditableImage,AssetService,{Size=dimensions})
        if not ok or not result then return end
        image=result
        paint=create(image)
        users=0
    end
    paint(os.clock(),false)
    part.TextureContent=Content.fromObject(image)
    part.Color=Color3.new(1,1,1)
    users+=1
    part.Destroying:Once(function()
        users-=1
        if users==0 then
            image:Destroy()
            image,paint=nil,nil
        end
    end)
    return paint
end
return Moon
