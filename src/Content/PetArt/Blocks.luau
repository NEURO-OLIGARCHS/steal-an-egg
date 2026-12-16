-- Small flat-shaded solids, authored upright facing +Z. One mesh per moving section/material.
local V,CF,A=Vector3.new,CFrame.new,CFrame.Angles
local axes={Vector3.xAxis,Vector3.yAxis,Vector3.zAxis}
local signs={-1,1}
local shades={}
local function shade(c,k)
    if k==1 then return c end
    local id=c..k
    if not shades[id] then
        local v=Color3.fromHex(c)
        shades[id]=(k>1 and v:Lerp(Color3.new(1,1,1),k-1) or v:Lerp(Color3.fromRGB(28,14,47),1-k)):ToHex()
    end
    return shades[id]
end
local function index(map,list,value)
    if map[value] then return map[value] end
    local i=#list+1
    map[value]=i
    list[i]=value
    return i
end
local function flat(vectors,offset)
    local result=table.create(#vectors*3)
    for i,v in vectors do
        v-=offset
        result[i*3-2],result[i*3-1],result[i*3]=v.X,v.Y,v.Z
    end
    return result
end
local function bounds(group,p)
    group.min=group.min:Min(p)
    group.max=group.max:Max(p)
end
local limit=Vector3.one*1e4
return function()
    local kit={}
    local groups,pivots={},{}
    local section="Body"
    function kit.joint(kind,s,x,y,z)
        section=kind and kind..(s==1 and "_L" or "_R") or "Body"
        if x then pivots[section]=V(x,y,z) end
    end
    local function paint(color)
        local lit=color:sub(1,1)=="!"
        local id=section..(lit and "Light" or "")
        if not groups[id] then
            groups[id]={id=id,bone=section,flat=true,material=lit and "Neon" or "SmoothPlastic",
                v={},n={},c={},t={},vi={},ni={},ci={},min=limit,max=-limit}
        end
        return groups[id],lit and color:sub(2) or color
    end
    local function face(g,c,inside,...)
        local a,b,d=...
        local n=(b-a):Cross(d-a).Unit
        local reverse=n:Dot(a-inside)<0
        if reverse then n=-n end
        local ni=index(g.ni,g.n,n)
        local ci=index(g.ci,g.c,c)
        local first=index(g.vi,g.v,a)
        local last=index(g.vi,g.v,b)
        bounds(g,a)
        bounds(g,b)
        local t=g.t
        for i=3,select("#",...) do
            local p=select(i,...)
            bounds(g,p)
            local nextId=index(g.vi,g.v,p)
            local j=#t
            t[j+1],t[j+2],t[j+3]=first,reverse and nextId or last,reverse and last or nextId
            t[j+4],t[j+5]=ni,ci
            last=nextId
        end
    end
    -- Octagonal horizontal profile with optional sloping edge bands.
    local function solid(color,frame,w,h,d,cut,tip)
        local g,c=paint(color)
        local inside=frame.Position
        local x,y,z=w/2,h/2,d/2
        local b=math.min(cut or 0,x*.7,y*.7,z*.7)
        local prev
        local function layer(at,scale,inset,side)
            local u,v=x*scale-inset,z*scale-inset
            local r=math.max(0,b*scale-inset*.58)
            local function p(i,j) return frame*V(i,at,j) end
            local ring=b>0 and {p(u-r,v),p(-u+r,v),p(-u,v-r),p(-u,-v+r),p(-u+r,-v),p(u-r,-v),p(u,-v+r),p(u,v-r)}
                or {p(u,v),p(-u,v),p(-u,-v),p(u,-v)}
            if prev then
                for i,a in ring do
                    local j=i%#ring+1
                    face(g,side,inside,a,ring[j],prev[j],prev[i])
                end
            else
                face(g,shade(c,.82),inside,unpack(ring))
            end
            prev=ring
        end
        local bevel=b>.027 and math.min(w,h,d)>.154
        layer(-y,1,bevel and b*.78 or 0)
        if bevel then
            layer(-y+b*.78,1,0,shade(c,.86))
            layer(y-b*.78,1,0,c)
        end
        layer(y,tip or 1,bevel and b*.78 or 0,bevel and shade(c,1.15) or c)
        face(g,shade(c,1.055),inside,unpack(prev))
    end
    function kit.box(c,x,y,z,w,h,d,b,roll,pitch,yaw)
        solid(c,CF(x,y,z)*A(pitch or 0,yaw or 0,roll or 0),w,h,d,b)
    end
    -- A tapered rectangular section with its thickness axis as close to Z as possible.
    function kit.beam(c,x,y,z,X,Y,Z,w,d,tip)
        local a,b=V(x,y,z),V(X,Y,Z)
        local up=(b-a).Unit
        local right=up:Cross(math.abs(up.Z)>.95 and axes[2] or axes[3]).Unit
        solid(c,CFrame.fromMatrix((a+b)*.5,right,up),w,(b-a).Magnitude,d or w,0,tip or 1)
    end
    function kit.stud(c,x,y,z,w,side)
        local f=side=="top" and CF(x,y,z) or side and CF(x,y,z)*A(0,0,-side*math.pi/2) or CF(x,y,z)*A(math.pi/2,0,0)
        solid(shade(c,1.11),f,w,w*.28,w,0)
    end
    function kit.gem(c,x,y,z,w,h,d)
        local g,t=paint(c)
        local m=V(x,y,z)
        for _,s in signs do
            for _,u in signs do
                for _,v in signs do
                    face(g,shade(t,u==1 and (s==1 and 1.22 or 1) or (s==1 and .86 or .72)),m,
                        m+V(w*.5*s,0,0),m+V(0,h*.5*u,0),m+V(0,0,d*.5*v))
                end
            end
        end
    end
    function kit.finish(radius)
        local all={min=limit,max=-limit}
        for _,g in groups do
            bounds(all,g.min)
            bounds(all,g.max)
        end
        local origin=(all.min+all.max)*.5
        local height=all.max.Y-all.min.Y
        local reach=0
        for _,g in groups do
            for _,v in g.v do
                local p=v-origin
                reach=math.max(reach,Vector2.new(p.X,p.Z).Magnitude)
            end
        end
        local fit=math.min(1,radius*height/reach)
        local function fitPoint(v) return (v-origin)*V(fit,1,fit) end
        local parts={}
        for _,g in groups do
            local center=fitPoint((g.max+g.min)*.5)
            for i,v in g.v do g.v[i]=fitPoint(v) end
            for i,n in g.n do g.n[i]=(n*V(1,fit,1)).Unit end
            g.v,g.n=flat(g.v,center),flat(g.n,Vector3.zero)
            g.vi,g.ni,g.ci,g.min,g.max=nil,nil,nil,nil,nil
            g.center={center.X,center.Y,center.Z}
            table.insert(parts,g)
        end
        for id,p in pivots do
            p=fitPoint(p)
            pivots[id]={p.X,p.Y,p.Z}
        end
        return {height=height,parts=parts,pivots=pivots,footprint=reach*fit/height}
    end
    return kit
end
