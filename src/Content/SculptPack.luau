-- Smooth pets from CreaturePipeline/tools/build_sculpt.py: one packed mesh per moving section and one
-- shared indexed texture. Everything is created locally, so there is no asset to upload or to stream.
local AssetService=game:GetService("AssetService")
local Encoding=game:GetService("EncodingService")
local finish=require(script.Parent.MeshBake)
local V,V2=Vector3.new,Vector2.new
-- recolor(code) maps one "rrggbb" palette entry. Mutations repaint 256 colours instead of a whole image.
return function(module,recolor)
    local data=require(module)
    local deadline=os.clock()+.002
    local function rest()
        if os.clock()>deadline then
            task.wait()
            deadline=os.clock()+.002
        end
    end
    local text=data.pack
    for i=2,(data.more or 0)+1 do text..=require(module["Pack"..i]) end
    local b=Encoding:DecompressBuffer(Encoding:Base64Decode(buffer.fromstring(text)),Enum.CompressionAlgorithm.Zstd)
    assert(buffer.len(b)==data.raw,"Damaged sculpt "..module.Name)
    rest()
    local n=data.sculpt
    local palette=table.create(256)
    for i=0,255 do
        local r,g,l=buffer.readu8(b,i*3),buffer.readu8(b,i*3+1),buffer.readu8(b,i*3+2)
        if recolor then
            local c=Color3.fromHex(recolor(string.format("%02x%02x%02x",r,g,l)))
            r,g,l=math.round(c.R*255),math.round(c.G*255),math.round(c.B*255)
        end
        palette[i]=0xff000000+l*65536+g*256+r
    end
    local pixels=buffer.create(n*n*4)
    for y=0,n-1 do
        local from,to=768+y*n,y*n*4
        for x=0,n-1 do buffer.writeu32(pixels,to+x*4,palette[buffer.readu8(b,from+x)]) end
        rest()
    end
    local image=assert(AssetService:CreateEditableImage({Size=V2(n,n)}),"Image memory budget exhausted")
    image:WritePixelsBuffer(Vector2.zero,V2(n,n),pixels)
    local ok,result,texture=pcall(AssetService.CreateDataModelContentAsync,AssetService,Content.fromObject(image))
    if ok and result==Enum.CreateContentResult.Success then image:Destroy()
    else texture=Content.fromObject(image) end
    local out={height=data.height,pivots=data.pivots,parts={},texture=texture}
    local at=768+n*n
    for _,row in data.parts do
        local mesh=assert(AssetService:CreateEditableMesh(),"Mesh memory budget exhausted")
        local count=row.v
        local points,normals,uvs=table.create(count),table.create(count),table.create(count)
        local a,c,d=at,at+count*6,at+count*9
        for i=1,count do
            points[i]=mesh:AddVertex(V(buffer.readi16(b,a),buffer.readi16(b,a+2),buffer.readi16(b,a+4))/16000)
            normals[i]=mesh:AddNormal(V(buffer.readi8(b,c),buffer.readi8(b,c+1),buffer.readi8(b,c+2)).Unit)
            uvs[i]=mesh:AddUV(V2(buffer.readu16(b,d),buffer.readu16(b,d+2))/65535)
            a+=6 c+=3 d+=4
            if i%64==0 then rest() end
        end
        at=d
        for i=1,row.t do
            local x,y,z=buffer.readu16(b,at)+1,buffer.readu16(b,at+2)+1,buffer.readu16(b,at+4)+1
            at+=6
            local face=mesh:AddTriangle(points[x],points[y],points[z])
            mesh:SetFaceNormals(face,{normals[x],normals[y],normals[z]})
            mesh:SetFaceUVs(face,{uvs[x],uvs[y],uvs[z]})
            if i%32==0 then rest() end
        end
        local part,source=finish(mesh,"Unable to compact sculpt")
        part.Name=row.id
        part.Anchored=true
        part.Massless=true
        part.CanCollide=false
        part.CanTouch=false
        part.CanQuery=false
        part.Color=Color3.new(1,1,1)
        part.Material=Enum.Material.SmoothPlastic
        part.TextureContent=texture
        part:SetAttribute("Painted",true)
        table.insert(out.parts,{part=part,mesh=source,center=V(unpack(row.center)),section=row.bone})
        rest()
    end
    return out
end
