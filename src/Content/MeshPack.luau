-- Decodes geometry packed by tools/PackMeshes.py. Plain number tables pass through unchanged.
-- Only the short text stays loaded. The big tables live for one bake and are then collected.
local Encoding=game:GetService("EncodingService")
return function(module)
    local data=require(module)
    if not data.pack then return data end
    local text=data.pack
    for i=2,(data.more or 0)+1 do text..=require(module["Pack"..i]) end
    local b=Encoding:Base64Decode(buffer.fromstring(text))
    local out=table.clone(data)
    out.pack=nil
    out.parts={}
    local at=0
    local deadline=os.clock()+.002
    local function rest()
        if os.clock()>deadline then
            task.wait()
            deadline=os.clock()+.002
        end
    end
    for _,row in data.parts do
        local g=table.clone(row)
        local v,n,c,t=table.create(row.v),table.create(row.n),table.create(row.c),table.create(row.t)
        for i=1,row.v do v[i]=buffer.readi16(b,at)/1000 at+=2 end
        for i=1,row.n do n[i]=buffer.readi8(b,at)/100 at+=1 end
        for i=1,row.c do
            c[i]=string.format("%02x%02x%02x",buffer.readu8(b,at),buffer.readu8(b,at+1),buffer.readu8(b,at+2))
            at+=3
        end
        rest()
        for i=1,row.t do
            t[i]=buffer.readu16(b,at)
            at+=2
            if i%8192==0 then rest() end
        end
        g.v,g.n,g.c,g.t=v,n,c,t
        table.insert(out.parts,g)
        rest()
    end
    -- Guardian mesh modules are plain lists of parts.
    return data.height and out or out.parts
end
