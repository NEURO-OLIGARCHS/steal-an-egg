-- Edit-only builder of the plaza hub. Returns function(world) and replaces its previous output:
-- world.Hub.Permanent, world.Hub.Christmas, both shops and the Showcase stand of every pen.
-- Everything is deterministic, anchored and free of queries. Snow, lights and gifts live only in
-- Hub.Christmas, so hiding that folder leaves a complete plaza behind.
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local pi=math.pi
local B={}
local BULB={"ff4058","ffce2e","2fd468","2fb4ff"}
local WHITE,SNOW,SHADE="fbfdff","f3f9ff","e6f1fd"
local PLANT={114,151,226,264}
local LAMPS={59.3,86.7,176,201}
local AVENUE,SHOP,PAD=59,82,70
-- Flags: L neon, s studs, c solid, o ball, y cylinder along the up axis, w wedge, d shadow, g gloss.
local shapes={o=Enum.PartType.Ball,y=Enum.PartType.Cylinder,w=Enum.PartType.Wedge}
local function part(host,name,size,cf,color,flags)
    flags=flags or ""
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.CanCollide=flags:find("c")~=nil
    p.CanQuery=p.CanCollide
    p.CanTouch=false
    p.CastShadow=flags:find("d")~=nil
    p.Material=flags:find("L") and Enum.Material.Neon or flags:find("g") and Enum.Material.SmoothPlastic or Enum.Material.Plastic
    if flags:find("g") then p.Reflectance=.12 end
    p.TopSurface=flags:find("s") and Enum.SurfaceType.Studs or Enum.SurfaceType.Smooth
    p.BottomSurface=Enum.SurfaceType.Smooth
    for key,shape in shapes do if flags:find(key) then p.Shape=shape end end
    if flags:find("y") then size,cf=V(size.Y,size.X,size.Z),cf*A(0,0,pi/2) end
    p.Size=size
    p.CFrame=cf
    p.Color=hex(color)
    p.Parent=host
    return p
end
local function group(parent,name)
    local m=Instance.new("Model")
    m.Name=name
    m.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    m.Parent=parent
    return m
end
-- One anchored root carries the rest, so clients move the whole prop with a single CFrame write.
local function rig(m,root)
    m.PrimaryPart=root
    for _,p in m:GetDescendants() do
        if p:IsA("BasePart") and p~=root then
            local w=Instance.new("Weld")
            w.C0=root.CFrame:ToObjectSpace(p.CFrame)
            w.Part0=root
            w.Part1=p
            w.Parent=p
            p.Massless=true
            p.Anchored=false
        end
    end
end
local function light(host,color,range,brightness)
    local l=Instance.new("PointLight")
    l.Color=hex(color)
    l.Range=range
    l.Brightness=brightness
    l.Shadows=false
    l.Parent=host
end
local function bulb(host,cf,phase,d)
    part(host,"Bulb"..phase%4+1,V(d,d,d),cf,BULB[phase%4+1],"Lo")
end
-- One curved Beam is the cable. The bulbs hang on the same parabola.
local function swag(host,a,b,sag,n,phase,size,color)
    local mid=(a+b)/2-V(0,2*sag,0)
    local first
    for i=1,n do
        local t=(i-.5)/n
        local k=(i+phase)%4+1
        local q=a:Lerp(b,t)-V(0,4*sag*t*(1-t)+.55*size,0)
        local p=part(host,"Bulb"..k,V(.72,1.05,.72)*size,CF(q)*A(0,i*.7,.12),BULB[k],"L")
        first=first or p
    end
    local beam=Instance.new("Beam")
    for i,q in {a,b} do
        local d=(mid-q)*(i==1 and 1 or -1)
        local at=Instance.new("Attachment")
        at.CFrame=first.CFrame:ToObjectSpace(CFrame.fromMatrix(q,d.Unit,d:Cross(V(0,1,0)).Unit))
        at.Parent=first
        beam["Attachment"..i-1]=at
        beam["CurveSize"..i-1]=d.Magnitude*2/3
    end
    beam.Color=ColorSequence.new(hex(color or "2c4a38"))
    beam.Width0=.2*size^.5
    beam.Width1=beam.Width0
    beam.Segments=12
    beam.FaceCamera=true
    beam.LightInfluence=1
    beam.Transparency=NumberSequence.new(0)
    beam.Parent=first
end
-- Wrapped present. Its base sits on cf.
local function gift(host,cf,w,h,color,ribbon)
    local band=math.max(.3,w*.17)
    part(host,"Gift",V(w,h*.78,w),cf*CF(0,h*.39,0),color)
    part(host,"Lid",V(w+.36,h*.24,w+.36),cf*CF(0,h*.88,0),color,"s")
    part(host,"Ribbon",V(band,h*1.01,w+.46),cf*CF(0,h*.51,0),ribbon)
    part(host,"Ribbon",V(w+.46,h*1.018,band),cf*CF(0,h*.512,0),ribbon)
    if w<2.6 then
        part(host,"Bow",V(w*.6,w*.24,band*1.2),cf*CF(0,h+w*.1,0)*A(0,.6,.1),ribbon)
        return
    end
    for side=-1,1,2 do
        part(host,"Bow",V(w*.36,w*.2,band*1.15),cf*CF(side*w*.17,h+w*.09,0)*A(0,side*.35,side*.5),ribbon)
    end
end
local function cane(host,cf,h,t)
    local straight,r=h*.72,h*.2
    for i=1,5 do
        part(host,"Cane",V(t,straight/5,t),cf*CF(0,(i-.5)*straight/5,0),i%2==1 and "ee2f47" or "ffffff","y")
    end
    for i=1,4 do
        local a=(i-.5)*pi*1.06/4
        part(host,"Cane",V(t,r*pi*1.06/4+t*.24,t),cf*CF(r-r*math.cos(a),straight+r*math.sin(a),0)*A(0,0,-a),i%2==0 and "ee2f47" or "ffffff","y")
    end
end
local function wreath(host,cf,r)
    for i=0,7 do
        part(host,"Wreath",V(r*.9,r*.42,r*.36),cf*A(0,0,i*pi/4)*CF(0,r*.8,0)*A(0,0,i%2==0 and .16 or -.16),i%2==0 and "25934f" or "3fbf6c")
    end
    for i=0,2 do part(host,"Berry",V(1,1,1)*r*.26,cf*A(0,0,(i-1)*1.25)*CF(0,r*.8,-r*.2),i==1 and "ffce2e" or "ff3b55","o") end
    for side=-1,1,2 do part(host,"Bow",V(r*.62,r*.36,r*.26),cf*CF(side*r*.3,-r*.78,-r*.24)*A(0,0,side*.42),"ff3b55") end
end
local function drift(host,cf,w,d,h)
    part(host,"Drift",V(w,h*.55,d),cf*CF(0,h*.275,0),SHADE,"s")
    part(host,"Drift",V(w*.62,h,d*.6),cf*CF(w*.07,h*.5,d*.06)*A(0,.16,0),WHITE,"s")
end
local function star(parent,name,cf,r,thick,color,core)
    local m=group(parent,name)
    local center=part(m,"StarCore",V(r*.86,thick*1.12,r*.86),cf*A(pi/2,0,0),core,"Ly")
    local apothem,half=r*.34,r*.25
    for k=0,4 do
        for side=-1,1,2 do
            part(m,"StarRay",V(thick,r-apothem,half),cf*A(0,0,k*2*pi/5)*CF(side*half/2,apothem+(r-apothem)/2,0)*A(0,-side*pi/2,0),color,"Lw")
        end
    end
    return m,center
end
-- Evergreen of studded blocks. Snow and bulbs live in a separate seasonal model.
local PINE={{9.4,3.2,4.2},{7.6,3,7.3},{5.7,2.8,10.2},{3.7,2.8,12.9}}
local function pine(host,cf,k,full)
    part(host,"Trunk",V(1.7,4,1.7)*k,cf*CF(0,1.6*k,0),"7b4527","d")
    for i,t in PINE do
        part(host,"Pine",V(t[1],t[2],t[1])*k,cf*CF(0,t[3]*k,0)*A(0,i*.2,0),i%2==1 and "2f9c58" or "3ab067","sd")
        if full and i<4 then
            part(host,"Pine",V(t[1]*.8,t[2]*.8,t[1]*.8)*k,cf*CF(0,(t[3]-.35)*k,0)*A(0,i*.2+.785,0),"25854d","s")
        end
    end
end
local function frost(host,cf,k,lights)
    for i,t in PINE do
        part(host,"Snow",V(t[1]+.36,.75,t[1]+.36)*k,cf*CF(0,(t[3]+t[2]/2)*k,0)*A(0,i*.2,0),i%2==1 and SNOW or WHITE,"s")
        if lights and i<4 then
            for s=0,i==1 and 3 or 1 do
                local spin=cf*A(0,i*.2+(i==1 and s*pi/2 or s*pi+i*pi/2),0)
                bulb(host,spin*CF((i%2==0 and .22 or -.24)*t[1]*k,(t[3]-.35)*k,-t[1]*.5*k-.1),i+s,.85*k)
            end
        end
    end
end
local function snowman(parent,cf,k)
    local m=group(parent,"Snowman")
    local function p(name,size,at,color,flags) return part(m,name,size*k,cf*CF(at.Position*k)*at.Rotation,color,flags) end
    p("Body",V(5,5,5),CF(0,2.1,0),SNOW,"odc")
    p("Body",V(3.7,3.7,3.7),CF(0,5.2,0),WHITE,"od")
    p("Head",V(2.7,2.7,2.7),CF(0,7.7,0),"ffffff","od")
    p("Scarf",V(3,.7,3),CF(0,6.55,0),"e8324a","y")
    p("Scarf",V(.85,2.3,.35),CF(.75,5.6,-1.65)*A(-.12,0,.1),"c9253c")
    p("Brim",V(3.3,.3,3.3),CF(0,8.75,0)*A(.07,0,.06),"2b2438","y")
    p("Hat",V(2.1,1.9,2.1),CF(-.05,9.75,.05)*A(.07,0,.06),"2b2438","y")
    p("Ribbon",V(2.2,.45,2.2),CF(0,9.1,0)*A(.07,0,.06),"e8324a","y")
    p("Carrot",V(.45,1.5,.45),CF(0,7.65,-1.95)*A(pi/2,0,0),"ff8a2b","y")
    for side=-1,1,2 do
        p("Eye",V(.42,.42,.42),CF(side*.5,8.1,-1.18),"241d31","o")
        p("Arm",V(.28,3,.28),CF(side*2.75,5.9,0)*A(0,0,-side),"6b3f26")
    end
    for i=0,1 do p("Button",V(.5,.5,.5),CF(0,5.6-i*.95,-1.72-i*.1),"241d31","o") end
end
function B.tree(parent,at)
    local rng=Random.new(12)
    local base=group(parent,"TreeBase")
    -- Snowy round terrace with a flush toy railway.
    part(base,"Terrace",V(33,.5,33),at*CF(0,.25,0),"d5e6fa","y")
    part(base,"Snow",V(32,.24,32),at*CF(0,.56,0),WHITE,"y")
    part(base,"Rail",V(26.6,.1,26.6),at*CF(0,.7,0),"c98b34","y")
    part(base,"Bed",V(26,.1,26),at*CF(0,.76,0),"f0f6ff","y")
    part(base,"Rail",V(22.6,.1,22.6),at*CF(0,.82,0),"c98b34","y")
    part(base,"Bed",V(22,.1,22),at*CF(0,.88,0),WHITE,"y")
    for i=1,20 do part(base,"Sleeper",V(3.1,.12,.9),at*A(0,i*pi/10,0)*CF(12.15,.8,0),"7a4427") end
    part(base,"Pot",V(10.5,4.4,10.5),at*CF(0,2.9,0),"d62f45","yc")
    for _,y in {1.2,4.9} do part(base,"Band",V(11.2,.8,11.2),at*CF(0,y,0),"ffc63a","y") end
    light(part(base,"Trunk",V(4.6,8,4.6),at*CF(0,8,0),"7b4527","yd"),"ffd9a0",22,.9)
    local tree=group(parent,"GrandTree")
    for i,n in {12,11,10,9,8,7,6} do
        local t=(i-1)/6
        local r=15-11.2*t
        local y=13+(i-1)*5-t*1.4
        local h=2-.6*t
        part(tree,"Core",V(r*(1.2-.4*t),5.4,r*(1.2-.4*t)),at*CF(0,y+1.7,0),"15603d","y")
        for k=1,n do
            local w=2*pi*r/n
            local arm=at*CF(0,y,0)*A(0,(k+i%2*.5)*2*pi/n,0)*A(-(.36+.2*t+.07*(k%2)),0,0)
            part(tree,"Bough",V(w*.94,h,r*.74),arm*CF(0,1.7,-r*.43),k%2==0 and "1d7f4d" or "228b55","sd")
            part(tree,"Tip",V(w*.64,h*.84,r*.44),arm*CF(0,1.2,-r*.86),"33a866","sd")
            part(tree,"Snow",V(w*.7,.6,r*.33),arm*CF(0,1.2+h*.42+.22,-r*.94),WHITE,"s")
            if k%2==0 and i<4 then part(tree,"Snow",V(w*.6,.5,r*.2),arm*CF(w*.08,1.7+h*.5+.16,-r*.5),"eaf4ff","s") end
            if (k+i)%2==0 then
                local tip=(arm*CF(0,.2,-r*1.04)).Position
                part(tree,"Bauble",V(1,1,1)*(2-.6*t),CF(tip-V(0,.7,0)),({"ff3b55","ffc93a","3aa8ff","f25cc4"})[(k//2+i)%4+1],"og")
            end
            local turn=at*CF(0,y,0)*A(0,(k+.5+i%2*.5)*2*pi/n,0)
            if i<7 then bulb(tree,turn*CF(0,.3+.5*t,-r*.93),k+i,1.1-.25*t) end
            if i%2==0 then part(tree,"Tinsel",V(w*.98,.5,.5),turn*CF(0,2.5,-r*.72)*A(0,0,k%2==0 and .14 or -.14),"ffc93a","g") end
        end
    end
    part(tree,"Crown",V(2,4.4,2),at*CF(0,44.4,0),"228b55","y")
    local top,core=star(parent,"TreeStar",at*CF(0,49.6,0),5.2,1.5,"ffd83d","fff3a0")
    light(core,"ffe08a",34,1.6)
    rig(top,core)
    local pairs_={{"ff4d61","ffffff"},{"2fb4ff","ffe04a"},{"ffc93a","e23352"},{"9b5cff","ffe9a8"},{"2fc46b","ff4d61"},{"ff7ac0","ffffff"}}
    local heap=group(parent,"TreeGifts")
    for i=1,9 do
        local look=pairs_[i%#pairs_+1]
        gift(heap,at*A(0,i*2*pi/9,0)*CF(0,.93,-8.2)*A(0,rng:NextNumber(-.5,.5),0),rng:NextNumber(2.4,3.7),rng:NextNumber(2,3.6),look[1],look[2])
    end
end
-- Toy train: four cars on the railway ring. Clients drive them by angle.
function B.train(parent,at)
    local set=Instance.new("Folder")
    set.Name="Train"
    set:SetAttribute("Center",(at*CF(0,.86,0)).Position)
    set:SetAttribute("Radius",12.15)
    local function car(i,angle,build)
        local m=group(set,"Car"..i)
        m:SetAttribute("Angle",angle)
        -- Cars face -Z of their frame, which is the travel direction for a growing angle.
        local cf=at*CF(0,.86,0)*A(0,angle,0)*CF(12.15,0,0)
        local root=part(m,"Chassis",V(2.3,.5,4.1),cf*CF(0,.95,0),"3a2b4d")
        for _,z in {-1.25,1.25} do part(m,"Wheel",V(1.15,2.8,1.15),cf*CF(0,.58,z)*A(0,0,pi/2),"ffc63a","y") end
        part(m,"Coupler",V(.4,.25,1.2),cf*CF(0,.9,2.4),"2a2036")
        build(m,cf)
        rig(m,root)
    end
    car(1,0,function(m,cf)
        part(m,"Boiler",V(1.9,2.6,1.9),cf*CF(0,2.1,-.75)*A(pi/2,0,0),"e8324a","yd")
        part(m,"Nose",V(1.5,.3,1.5),cf*CF(0,2.1,-2.15)*A(pi/2,0,0),"ffc63a","y")
        part(m,"Cabin",V(2.5,2.5,1.6),cf*CF(0,2.45,1.2),"2f8f5a")
        part(m,"Window",V(2.56,.9,.9),cf*CF(0,2.95,1.2),"ffe9a8","L")
        part(m,"Roof",V(3,.4,2.2),cf*CF(0,3.9,1.2),"e8324a")
        part(m,"Snow",V(2.8,.3,2),cf*CF(0,4.2,1.2),WHITE,"s")
        part(m,"Chimney",V(.7,1.3,.7),cf*CF(0,3.5,-1.3),"3a2b4d","y")
        part(m,"Funnel",V(1.2,.45,1.2),cf*CF(0,4.25,-1.3),"ffc63a","y")
        part(m,"Plow",V(2.3,.8,.9),cf*CF(0,.75,-2.45),"ffc63a","w")
    end)
    for i,look in {{"2f8fe0","ff4d61","ffffff"},{"ffc63a","9b5cff","ffe9a8"},{"2f9f5f","ff7ac0","ffffff"}} do
        car(i+1,-.37*i,function(m,cf)
            part(m,"Wagon",V(2.6,1.3,3.7),cf*CF(0,1.85,0),look[1])
            part(m,"Rim",V(2.9,.35,4),cf*CF(0,2.6,0),"fff2d8","s")
            gift(m,cf*CF(0,2.6,-.75),1.7,1.5,look[2],look[3])
            part(m,"Ball",V(1.5,1.5,1.5),cf*CF(.2,3.3,1.1),i==2 and "ff4d61" or "ffc93a","og")
        end)
    end
    set.Parent=parent
end
local function title(host,name,pos,words,color,width,dist)
    local p=part(host,name,V(.2,.2,.2),CF(pos),"ffffff")
    p.Transparency=1
    local b=Instance.new("BillboardGui")
    b.Name="Sign"
    b.Size=UDim2.fromOffset(math.min(280,width*11),math.min(46,width*1.95))
    b.MaxDistance=dist
    b.LightInfluence=0
    b.Parent=p
    local t=Instance.new("TextLabel")
    t.Name="Title"
    t.Size=UDim2.fromScale(1,1)
    t.Text=words
    t.BackgroundTransparency=1
    t.TextColor3=hex(color)
    t.TextScaled=true
    t.Font=Enum.Font.FredokaOne
    t.Parent=b
    local stroke=Instance.new("UIStroke")
    stroke.Color=hex("261637")
    stroke.Thickness=2.6
    stroke.Parent=t
end
local function drillBit(m,cf,k)
    for i,d in {1.7,1.15,.55} do
        part(m,"Bit",V(d,1.2,d)*k,cf*CF(0,(i-.5)*1.12*k,0),i%2==1 and "c9d4e6" or "93a3bd","y")
    end
end
-- Drill Shop on the left, Trail Shop on the right, both facing the open middle.
function B.shops(world,ch)
    for _,side in {-1,1} do
        local drill=side==-1
        local tint,bright,deep=drill and "ff691f" or "198aff",drill and "ffcf2a" or "39eaff",drill and "c9431a" or "1463c4"
        local cf=CF(side*SHOP,0,17)*A(0,side*pi/2,0)
        local m=group(world,"Stall")
        local function p(name,size,at,color,flags) return part(m,name,size,cf*at,color,flags) end
        p("Deck",V(17,.5,14),CF(0,.25,.2),"8f5531","s")
        p("Step",V(15,.3,1.6),CF(0,.15,-7.2),"a8683c","s")
        p("Back",V(15,8.6,.8),CF(0,4.7,5.6),"6d3a24")
        for i=-1,1 do p("Plank",V(3.9,8.2,.3),CF(i*4.6,4.6,5.1),i==0 and "874b2b" or "9a5b36") end
        for s=-1,1,2 do
            p("Side",V(.7,3.7,9),CF(s*7.2,2.2,.8),"874b2b")
            p("Rail",V(1.1,.45,9.4),CF(s*7.2,4.2,.8),"c98346","s")
            p("Post",V(.95,9.8,.95),CF(s*7.3,5,-4.7),"713a22","d")
            p("Post",V(.95,11.6,.95),CF(s*7.3,5.9,5.4),"713a22","d")
            p("Lantern",V(.8,1.1,.8),CF(s*5.4,7.4,-4.9),"ffe48f","L")
            p("Hook",V(1.1,.3,1.1),CF(s*5.4,8.1,-4.9),"3a2236")
        end
        p("Counter",V(14,3.4,2.4),CF(0,2.1,-4.3),"9a5b36")
        p("Trim",V(14.3,.5,2.7),CF(0,.75,-4.3),deep)
        p("Top",V(15,.55,3.4),CF(0,4,-4.4),"d08c4c","s")
        for i=-1,1 do
            p("Panel",V(3.7,2,.2),CF(i*4.4,2.4,-5.55),i==0 and bright or tint)
            p("Panel",V(2.9,1.25,.2),CF(i*4.4,2.4,-5.66),i==0 and tint or "fff2d8")
        end
        -- Striped awning with a scalloped front.
        for i=-4,4 do
            local color=i%2==0 and tint or "fff5da"
            p("Canvas",V(1.9,.42,13.2),CF(i*1.9,10.5,-.6)*A(-.2,0,0),color,"sd")
            p("Fringe",V(1.9,i%2==0 and 1.5 or 1.15,.4),CF(i*1.9,i%2==0 and 8.55 or 8.72,-7.1),color)
        end
        p("Ridge",V(17.6,.7,1),CF(0,11.95,5.8),deep,"s")
        p("Shelf",V(12.4,.35,1.5),CF(0,5.9,4.4),"c98346","s")
        if drill then
            for i=-1,1 do drillBit(m,cf*CF(i*3.6,6.05,4.3),.68) end
            drillBit(m,cf*CF(-4.6,4.3,-4.4),.8)
            local e=cf*CF(0,14.6,-1)*A(0,-.5,0)*A(.24,0,0)
            part(m,"Drill",V(2.9,2.9,4.4),e*CF(0,0,1.4),"ffc42e","sd")
            part(m,"Drill",V(3.1,.8,3),e*CF(0,0,1.4),"ff691f")
            part(m,"Drill",V(1.2,2.6,1.4),e*CF(0,-1.7,2.4)*A(-.25,0,0),"3a2b4d")
            part(m,"Drill",V(2.5,1,2.5),e*CF(0,0,-1.3)*A(pi/2,0,0),"4a3a63","y")
            drillBit(m,e*CF(0,0,-1.7)*A(-pi/2,0,0),1.35)
        else
            for i,c in {"ff4d61","ffc93a","2fd468","2fb4ff"} do
                p("Spool",V(1.5,1.3,1.5),CF((i-2.5)*2.8,6.7,4.3)*A(pi/2,0,0),c,"y")
                p("Hub",V(.6,1.4,.6),CF((i-2.5)*2.8,6.7,4.3)*A(pi/2,0,0),"fff2d8","y")
            end
            for i,c in {"39eaff","ffce35","ff79c6"} do p("Orb",V(1.1,1.1,1.1),CF(-5.6+(i-1)*1.4,4.8,-4.4),c,"Lo") end
            local e=cf*CF(1.6,15.4,-1)*A(0,-.35,0)*A(0,0,.3)
            star(m,"Comet",e,2.7,1.1,"ffd83d","fff3a0")
            for i,c in {"ff5b6e","ffc93a","39d98a","39b8ff"} do
                part(m,"Streak",V(5.6-i*.5,.75,.6),e*CF(-4.2,1.5-(i-1)*.78,.1),c)
            end
        end
        for i,s in {{-10.2,-2.4,2.6},{-10.1,1.2,2.3},{-10.2,-.9,1.8}} do
            p("Crate",V(s[3],s[3],s[3]),CF(s[1],i==3 and 3.4 or s[3]/2,s[2])*A(0,i*.25,0),i==2 and "b9743f" or "a3632f","s")
        end
        p("Wall",V(15,7,11),CF(0,3.5,.4),"542a28","c").Transparency=1
        light(m.Lantern,"ffd98a",16,.8)
        local pad=part(world,drill and "ShopPad" or "TrailPad",V(11.6,.1,11.6),CF(side*PAD,.11,17),bright,"Ly")
        pad.Transparency=.28
        title(world,drill and "ShopTitle" or "TrailTitle",V(side*(SHOP-3),19.6,17),drill and "Drill Shop" or "Trail Shop",bright,22,150)
        local w=group(ch,"ShopSnow")
        part(w,"Snow",V(17.5,.7,6.4),cf*CF(0,11.62,2.9)*A(-.2,0,0),WHITE,"s")
        for i,d in {2.2,3.6,1.5,3.8,1.9} do
            part(w,"Snow",V(3.52,.66,d),cf*CF((i-3)*3.5,10.95-d*.1,-.3-d/2)*A(-.2,0,0),i%2==0 and SNOW or WHITE,"s")
        end
        for k=0,1 do swag(w,(cf*CF(-8.4+k*8.4,9,-7.5)).Position,(cf*CF(k*8.4,9,-7.5)).Position,1.5,5,k,.66) end
        for s=-1,1,2 do cane(w,cf*CF(s*8.9,0,-5.6)*A(0,s==1 and 0 or pi,0),8.4,.95) end
        gift(w,cf*CF(10.8,0,-1.6)*A(0,.3,0),3.6,3.2,drill and "e8324a" or "9b5cff",drill and "ffffff" or "ffe9a8")
        gift(w,cf*CF(10.6,0,2.4)*A(0,-.2,0),2.9,4,drill and "2fc46b" or "ff7ac0","fff2d8")
        gift(w,cf*CF(10.9,3.2,-1.5)*A(0,.8,0),2.2,1.8,drill and "ffc93a" or "2fb4ff",drill and "e8324a" or "ffffff")
        drift(w,cf*CF(0,0,9.2),20,5,1.9)
    end
end
local function lamp(host,cf)
    part(host,"Base",V(2.3,1.1,2.3),cf*CF(0,.55,0),"31473f","s")
    part(host,"Base",V(1.5,.9,1.5),cf*CF(0,1.5,0),"3d5a4f","s")
    part(host,"Pole",V(.62,9.4,.62),cf*CF(0,6,0),"2b3f38","yd")
    part(host,"Collar",V(1.7,.4,1.7),cf*CF(0,10.8,0),"ffc63a")
    part(host,"Glow",V(1.35,1.9,1.35),cf*CF(0,11.9,0),"ffe48f","L")
    part(host,"Hood",V(2.3,.5,2.3),cf*CF(0,13.05,0),"31473f","s")
end
-- Trees and lamps share the median between the ranch rows, so both lanes beside it stay clear.
function B.avenues(pm,ch)
    for _,side in {-1,1} do
        local x=side*AVENUE
        for half,list in {{59.3,86.7,114},{151,176,201,226,264}} do
            local host=group(pm,"Avenue")
            local cold=group(ch,"AvenueFrost")
            for i,z in list do
                local tree=table.find(PLANT,z)
                if tree then
                    local cf=CF(x,1.2,z)*A(0,(tree+1)*.35,0)
                    pine(host,cf,1.04,true)
                    frost(cold,cf,1.04,true)
                    part(cold,"Snow",V(10.6,.35,8.6),CF(x,1.6,z),SNOW,"s")
                else
                    lamp(host,CF(x,0,z))
                    part(cold,"Snow",V(2.1,.55,2.1),CF(x,13.5,z),WHITE,"s")
                    for k,y in {3.6,6} do part(cold,"Stripe",V(.86,.95,.86),CF(x,y,z)*A(.3,k*.5,0),"ee2f47","y") end
                    for s=-1,1,2 do part(cold,"Bow",V(1.1,.7,.5),CF(x+s*.55,10,z-.5)*A(0,0,s*.4),"ee2f47") end
                end
                local before=list[i-1] or half==2 and 114
                if before then
                    local a=table.find(PLANT,before) and 2.4 or .3
                    local long=z-before>30
                    swag(cold,V(x,11,before+a),V(x,11,z-(tree and 2.4 or .3)),long and 2.2 or 1.7,long and 6 or 4,i,.95)
                end
            end
        end
    end
end
-- Snow over the wall tops, drips on the inner edge, bulb swags and wreaths on the faces.
function B.walls(ch)
    local rng=Random.new(5)
    -- origin looks out of the wall into the plaza, X runs along the wall.
    local function face(name,origin,length,inset,count,sag,wreaths)
        local host=group(ch,name)
        local x=-length/2+3
        while x<length/2-3 do
            local w,h=rng:NextNumber(6,11),rng:NextNumber(1.4,3.8)
            part(host,"Drip",V(w,h,1),origin*CF(x,-h/2+.6,-inset),rng:NextNumber()<.5 and SNOW or WHITE)
            x+=w*.5+rng:NextNumber(9,15)
        end
        local span=length/count
        for i=1,count do
            local a=-length/2+(i-1)*span
            swag(host,(origin*CF(a,-3.6,-.5)).Position,(origin*CF(a+span,-3.6,-.5)).Position,sag,6,i,1.7,"243a2f")
            if wreaths and i%2==0 then wreath(host,origin*CF(a+span,-7.4,-.75),3.1) end
        end
        return host
    end
    for _,side in {-1,1} do
        local host=face("WallSnow",CF(side*195.9,38.6,140)*A(0,side*pi/2,0),276,0,7,5.2,true)
        part(host,"Snow",V(12.6,.9,281),CF(side*201,39.45,140),WHITE,"s")
        part(host,"Snow",V(9.4,.34,279.6),CF(side*191,.68,140),SNOW,"s")
        local front=face("FrontSnow",CF(side*153,38.4,.05)*A(0,pi,0),84,.9,2,3.4)
        part(front,"Snow",V(86.4,.9,8.5),CF(side*153,39.5,-3.1),WHITE,"s")
        for j=1,5 do part(front,"Snow",V(13,.7,4.9),CF(side*(94+j*17),12.5+j%3*3.2,2),WHITE,"s") end
    end
    local rear=group(ch,"RearSnow")
    part(rear,"Snow",V(405,.9,9.6),CF(0,40.4,284),WHITE,"s")
    local x=-190
    while x<192 do
        local w,h=rng:NextNumber(8,14),rng:NextNumber(1.4,3.4)
        part(rear,"Drip",V(w,h,1),CF(x,40.1-h/2,279.3),SNOW)
        x+=w*.5+rng:NextNumber(18,26)
    end
    for i=-1,1 do
        part(rear,"Snow",V(38.4,1.1,3.2),CF(i*39,34.5,273.9),WHITE,"s")
        for k=1,2 do part(rear,"Drip",V(4+k*3,1+k*.6,.6),CF(i*39+(k-1.5)*19,33.4,272.3),SNOW) end
    end
end
function B.pond(ch)
    local host=group(ch,"IcePond")
    for i,s in {{-164,24,12},{-152,31,10.5}} do
        part(host,"Bank",V(s[3]*2+5,.36+i*.04,s[3]*2+5),CF(s[1],.18+i*.02,s[2]),SHADE,"y")
        part(host,"Edge",V(s[3]*2+1.2,.12,s[3]*2+1.2),CF(s[1],.46+i*.01,s[2]),"ffffff","y")
        part(host,"Ice",V(s[3]*2,.12,s[3]*2),CF(s[1],.52+i*.012,s[2]),"8fdcff","yg")
    end
    for _,c in {{-166,22,7,.5},{-161,26,5,-.6},{-151,31,6.5,.25},{-153,35,4,1.2},{-168,28,4,-.2}} do
        part(host,"Glint",V(c[3],.05,.28),CF(c[1],.63,c[2])*A(0,c[4],0),"e9faff")
    end
    for _,d in {{-178,20,7,5,2.2,.4},{-171,38.5,8,4.6,1.7,-.3},{-139,37,5,8,1.9,.2},{-150,17,8,4,1.6,.1}} do
        drift(host,CF(d[1],0,d[2])*A(0,d[6],0),d[3],d[4],d[5])
    end
    -- Benches look over the ice.
    for _,b in {{-139,24.5,pi/2},{-157,45,0}} do
        local cf=CF(b[1],0,b[2])*A(0,b[3],0)
        for i=0,1 do part(host,"Bench",V(6.4,.35,.95),cf*CF(0,1.75,-.55+i*1.05),i==0 and "c4763d" or "b1642f") end
        part(host,"Bench",V(6.4,1.1,.35),cf*CF(0,3.1,.95)*A(.16,0,0),"c4763d")
        for s=-1,1,2 do part(host,"Foot",V(.45,1.7,2),cf*CF(s*2.6,.85,0),"31473f") end
        part(host,"Snow",V(5.2,.3,1.3),cf*CF(.4,2.05,.2),WHITE,"s")
    end
    snowman(ch,CF(-166,.5,20)*A(0,-2.2,0),.92)
end
function B.cottage(ch,cf)
    local host=group(ch,"Gingerbread")
    local function p(name,size,at,color,flags) return part(host,name,size,cf*at,color,flags) end
    p("Snow",V(24,.5,20),CF(0,.25,0),"eaf4ff","s")
    p("Snow",V(20,.5,16.5),CF(.5,.62,.4),WHITE,"s")
    p("House",V(13,8,10.5),CF(0,4.8,0),"c67a3a","cd")
    for _,y in {1.3,8.6} do p("Icing",V(13.5,.7,11),CF(0,y,0),"fff8ec") end
    local slope=math.atan2(6.2,6.5)
    for s=-1,1,2 do
        p("Gable",V(10.4,6.2,6.5),CF(s*3.25,11.9,0)*A(0,-s*pi/2,0),"c67a3a","wd")
        for z=-1,1,2 do p("Corner",V(1.1,7.4,1.1),CF(s*6.4,4.9,z*5.1),"fff8ec","y") end
        local roof=CF(s*3.7,12.35,0)*A(0,0,-s*slope)
        p("Roof",V(10.4,1,13),roof,"8a4526","sd")
        p("Snow",V(9.4,.8,13.5),roof*CF(-s*.75,.8,0),WHITE,"s")
        for i=0,2 do p("Candy",V(1.3,.6,1.3),roof*CF(s*(4.4-i*3.3),-.1,-6.65)*A(pi/2,0,0),BULB[i%2*3+1],"y") end
        p("Frame",V(3,3.2,.4),CF(s*4.2,5.3,-5.35),"fff8ec")
        p("Pane",V(2.3,2.5,.4),CF(s*4.2,5.3,-5.45),"ffdf7a","L")
        p("Sill",V(3.4,.5,1),CF(s*4.2,3.6,-5.6),"ff4d61","s")
        p("Stick",V(.45,6,.45),CF(s*8.9,3.4,-6.6),"ffffff","y")
        p("Lolly",V(3.4,.8,3.4),CF(s*8.9,7.4,-6.6)*A(pi/2,0,0),s==1 and "ff5fa8" or "2fd468","y")
        p("Lolly",V(1.9,.95,1.9),CF(s*8.9,7.4,-6.6)*A(pi/2,0,0),"ffffff","y")
    end
    for i=-2,2 do p("Gumdrop",V(1.7,1.7,1.7),CF(0,16.4,i*2.9),({"ff4d61","ffce2e","2fd468","2fb4ff","ff7ac0"})[i+3],"o") end
    p("Frame",V(4,5.7,.5),CF(0,3.7,-5.35),"fff8ec")
    light(p("Door",V(3.1,5,.5),CF(0,3.5,-5.5),"7a3a20"),"ffc46b",18,1)
    p("Knob",V(.55,.55,.55),CF(.95,3.4,-5.8),"ffce2e","o")
    p("Mint",V(3,.5,3),CF(0,11.3,-5.4)*A(pi/2,0,0),"ffffff","y")
    p("Mint",V(1.7,.62,1.7),CF(0,11.3,-5.4)*A(pi/2,0,0),"ff4d61","y")
    p("Chimney",V(2.2,5,2.2),CF(4.2,15,2.6),"d94a4a")
    p("Snow",V(2.8,.8,2.8),CF(4.2,17.8,2.6),WHITE,"s")
    for i=1,3 do p("Cookie",V(2.4,.2,2.4),CF((i%2-.5)*.9,i==3 and .6 or .9,-6.6-i*2.3),"d99650","y") end
end
function B.sleigh(ch,cf)
    local host=group(ch,"Sleigh")
    local function p(name,size,at,color,flags) return part(host,name,size,cf*at,color,flags) end
    for s=-1,1,2 do
        p("Runner",V(.4,.4,11),CF(s*2,.45,0),"ffc63a")
        p("Runner",V(.4,2,.4),CF(s*2,1.2,-5.9)*A(.5,0,0),"ffc63a")
        for _,z in {-2.6,2.6} do p("Strut",V(.35,1.4,.35),CF(s*2,1.2,z),"ffc63a") end
        p("Side",V(.5,1.8,7.6),CF(s*2.35,3.1,.2),"d62f45","sd")
        p("Side",V(.5,1.6,3),CF(s*2.35,4.5,2.4),"d62f45","s")
        p("Trim",V(.62,.35,7.8),CF(s*2.35,2.3,.2),"ffc63a")
    end
    p("Floor",V(4.6,.6,8.6),CF(0,2,.2),"a3243a")
    p("Front",V(4.9,2.6,.7),CF(0,3.4,-4.1)*A(.45,0,0),"d62f45","s")
    p("Back",V(4.9,4.8,.7),CF(0,4.6,4.3)*A(-.16,0,0),"d62f45","s")
    p("Roll",V(1,5.2,1),CF(0,7,4.7)*A(0,0,pi/2),WHITE,"y")
    p("Seat",V(4,1.2,1.8),CF(0,2.9,1),"fff2d8")
    p("Sack",V(4.2,4.2,4.2),CF(0,4.4,2.6),"9c5f34","o")
    p("Tie",V(1.7,.9,1.7),CF(0,6.7,2.6),"ffc63a","y")
    gift(host,cf*CF(-.8,2.3,-1.4)*A(0,.3,0),2.1,2.2,"2f9f5f","ffffff")
    gift(host,cf*CF(1,2.3,-2.6)*A(0,-.3,0),1.7,1.5,"2fb4ff","ffe04a")
    drift(host,cf*CF(0,0,-.5),9,14,.7)
end
function B.grove(ch,cf,flip)
    local host=group(ch,"Grove")
    for i,s in {{0,0,1.35},{-11*flip,-7,1},{10*flip,-6.5,.85}} do
        local at=cf*CF(s[1],0,s[2])*A(0,i,0)
        pine(host,at,s[3])
        frost(host,at,s[3])
    end
    drift(host,cf*CF(-2*flip,0,-8),13,6,1.5)
    gift(host,cf*CF(4.5*flip,0,-11)*A(0,.3,0),3.4,3,"e8324a","ffffff")
end
-- Candy poles and one long light string frame the way to the biomes.
function B.gate(ch)
    local host=group(ch,"GateLights")
    for s=-1,1,2 do
        local x=s*90.5
        for i=1,5 do part(host,"Pole",V(2,6,2),CF(x,(i-.5)*6,3.4),i%2==1 and "ee2f47" or "ffffff","y") end
        part(host,"Foot",V(4,1.6,4),CF(x,.8,3.4),SNOW,"s")
        part(host,"Ball",V(3.6,3.6,3.6),CF(x,31.4,3.4),"ffc93a","og")
    end
    swag(host,V(-90.5,30,3.4),V(90.5,30,3.4),6.6,20,0,1.7)
end
local function surface(face,ppu)
    local g=Instance.new("SurfaceGui")
    g.Face=Enum.NormalId.Front
    g.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud
    g.PixelsPerStud=ppu
    g.LightInfluence=0
    g.Parent=face
    return g
end
local function label(gui,name,text,x,y,w,h,color,stroke)
    local t=Instance.new("TextLabel")
    t.Name=name
    t.BackgroundTransparency=1
    t.Position=UDim2.fromScale(x,y)
    t.Size=UDim2.fromScale(w,h)
    t.Font=Enum.Font.FredokaOne
    t.TextScaled=true
    t.Text=text
    t.TextColor3=hex(color)
    t.Parent=gui
    local s=Instance.new("UIStroke")
    s.Thickness=stroke
    s.Color=hex("1d1230")
    s.Parent=t
    return t
end
-- Billboard on two posts. The lower edge clears a player who carries an animal.
function B.schedule(pm,ch,cf)
    local m=group(pm,"ScheduleBoard")
    m.ModelStreamingMode=Enum.ModelStreamingMode.Persistent
    local function p(name,size,at,color,flags) return part(m,name,size,cf*at,color,flags) end
    for s=-1,1,2 do
        p("Post",V(1.4,23,1.4),CF(s*9.4,11.5,1.1),"5f3322","d")
        p("Foot",V(3,1.3,3),CF(s*9.4,.65,1.1),"31473f","s")
        p("Brace",V(.8,5,.8),CF(s*7.4,7.8,1.1)*A(0,0,s*.85),"8a4a2b")
        p("Lamp",V(1.5,1.5,1.5),CF(s*9.4,26.4,.4),"ffe48f","Lo")
    end
    p("Frame",V(25.8,16.8,.8),CF(0,17,.35),"8a4a2b","d")
    p("Rail",V(26.4,1,1.6),CF(0,25.4,.2),"ffc63a","s")
    p("Rail",V(26.4,.8,1.4),CF(0,8.8,.2),"ffc63a","s")
    local face=p("Face",V(24,15,.4),CF(0,17,-.2),"1a1433")
    p("Crest",V(6,1,6),CF(0,26.8,.2)*A(pi/2,0,0),"ffc63a","y")
    p("Dial",V(4.9,1.2,4.9),CF(0,26.8,.2)*A(pi/2,0,0),"fff7e6","y")
    p("Hand",V(.45,2.1,.3),CF(0,27.6,-.5),"3a2844")
    p("Hand",V(.45,1.6,.3),CF(.6,26.5,-.5)*A(0,0,1.95),"e8324a")
    local gui=surface(face,40)
    local back=Instance.new("Frame")
    back.Name="Back"
    back.Size=UDim2.fromScale(1,1)
    back.BackgroundColor3=hex("ffffff")
    back.BorderSizePixel=0
    back.ZIndex=0
    back.Parent=gui
    local fade=Instance.new("UIGradient")
    fade.Rotation=90
    fade.Color=ColorSequence.new(hex("38276b"),hex("171029"))
    fade.Parent=back
    label(gui,"Title","EVENT SCHEDULE",.05,.02,.9,.115,"ffd84a",4)
    local list=Instance.new("Frame")
    list.Name="List"
    list.BackgroundTransparency=1
    list.Position=UDim2.fromScale(.025,.15)
    list.Size=UDim2.fromScale(.95,.83)
    list.Parent=gui
    local w=group(ch,"BoardSnow")
    part(w,"Snow",V(26.8,.8,2.2),cf*CF(0,26.2,.3),WHITE,"s")
    for _,d in {{-10,4,1.7},{-5.4,3,1.1},{6,4,1.5},{10.6,3,2}} do part(w,"Drip",V(d[2],d[3],.5),cf*CF(d[1],25.9-d[3]/2,-.85),SNOW) end
    for i=0,1 do swag(w,(cf*CF(-12.6+i*12.6,8.7,-.7)).Position,(cf*CF(i*12.6,8.7,-.7)).Position,1.4,4,i,.8) end
    for s=-1,1,2 do
        for k=0,1 do part(w,"Stripe",V(1.6,1.1,1.6),cf*CF(s*9.4,2.8+k*2.4,1.1)*A(0,0,.3),"ee2f47") end
    end
end
-- Flush spawn emblem. The seasonal layer turns the sun into a snowflake.
function B.emblem(pm,ch,cf)
    local m=group(pm,"SpawnEmblem")
    for i,r in {{20,"ffc94d"},{19,"fff9ee"},{15.4,"ff8f5e"},{14.6,"fff3d6"}} do part(m,"Disc",V(r[1],.06,r[1]),cf*CF(0,i*.03,0),r[2],"y") end
    for i=0,3 do part(m,"Ray",V(13,.05,1.1),cf*CF(0,.16,0)*A(0,i*pi/4,0),"ffb938") end
    part(m,"Disc",V(6,.05,6),cf*CF(0,.18,0),"ffd76a","y")
    local w=group(ch,"SnowflakeInlay")
    part(w,"Disc",V(19,.05,19),cf*CF(0,.2,0),"bfe6ff","y")
    part(w,"Disc",V(18,.05,18),cf*CF(0,.23,0),"5fb8f5","y")
    for i=0,2 do part(w,"Arm",V(16,.05,.95),cf*CF(0,.26,0)*A(0,i*pi/3,0),"ffffff") end
    for i=0,5 do
        for s=-1,1,2 do part(w,"Barb",V(3.1,.05,.75),cf*CF(0,.265,0)*A(0,i*pi/3,0)*CF(5.6,0,s)*A(0,-s*.8,0),"ffffff") end
    end
    part(w,"Disc",V(3,.05,3),cf*CF(0,.28,0),"ffffff","y")
end
-- Gate-side trophy. Its wider decorative tiers have no collision or query surface.
function B.stand(pen)
    if pen:FindFirstChild("Showcase") then pen.Showcase:Destroy() end
    local gate=pen.Gate.Position
    local cf=CF(gate.X-26,0,gate.Z-8)
    local m=group(pen,"Showcase")
    local function p(name,size,at,color,flags) return part(m,name,size,cf*at,color,flags) end
    local function disc(name,d,y,h,color,flags)
        return p(name,V(d,h,d),CF(0,y,0),color,"y"..(flags or ""))
    end
    disc("Base",9.6,.24,.48,"261944","d")
    disc("Gold",9.35,.54,.17,"ffb43d","g")
    disc("Step",9,.78,.34,"503675")
    disc("Core",7.95,1.66,1.5,"241635","g")
    disc("Inlay",8.12,1.74,.19,"ffce56","L")
    disc("Lip",8.91,2.52,.38,"ffab31","g")
    disc("Ring",9.18,2.8,.18,"ffec86","L")
    disc("Floor",8.83,2.97,.18,"392555")
    disc("Halo",7.44,3.09,.07,"ffcd4a","L")
    disc("Mirror",7.06,3.15,.09,"201735","g")
    for j=0,11 do
        local pivot=A(0,j*pi/6,0)
        p("Flute",V(.55,1.52,.46),pivot*CF(0,1.65,4),"ffc662","g")
        p("Facet",V(.44,.16,.44),pivot*CF(0,3.12,4.04)*A(0,pi/4,0),"fff19a","L")
    end
    for _,side in {-1,1} do
        local at=CF(3.43*side,3.23,1.94)*A(0,.35*side,-.16*side)
        p("Socket",V(1.25,1.6,1.25),at,"ffb532","g")
        p("Jewel",V(.94,.94,.94),at*CF(0,1.1,0)*A(.785,0,.785),"ffe77d","L")
    end
    local face=CF(0,1.68,-4.97)*A(.2,0,0)
    p("Bezel",V(8.15,3.02,.37),face,"ffc550","g")
    local plate=p("Plate",V(7.85,2.73,.24),face*CF(0,0,-.2),"26183f")
    m:SetAttribute("Stage",cf*CF(0,3.69,0))
    local gui=surface(plate,70)
    gui.MaxDistance=105
    label(gui,"Caption","RAREST ANIMAL",.05,.03,.9,.22,"ffd84a",2.5)
    label(gui,"Title","",.03,.25,.94,.39,"ffffff",3.5)
    label(gui,"Tier","",.03,.67,.54,.27,"ffffff",3)
    label(gui,"Odds","",.59,.67,.38,.27,"ffffff",3)
end
-- Remove what the hub replaces, from any earlier layout.
function B.clean(world)
    for _,v in world:GetChildren() do
        if table.find({"Stall","ShopPad","TrailPad","ShopTitle","TrailTitle","Hub"},v.Name) then v:Destroy() end
    end
    for _,v in world.Foliage:GetChildren() do
        local pos=v:GetPivot().Position
        if pos.Z>0 and (v.Name=="Dogwood Tree" or pos.Z<14 and math.abs(math.abs(pos.X)-94)<4) then v:Destroy() end
    end
    local studs=Enum.SurfaceType.Studs
    for _,v in world.Terrain:GetChildren() do
        if v.Name=="Paver" then v:Destroy()
        elseif v.Name=="Plaza wall" then v.LeftSurface,v.RightSurface=studs,studs
        elseif v.Name=="Front" or v.Name=="Rear" then v.FrontSurface,v.BackSurface=studs,studs end
    end
end
function B.build(world)
    B.clean(world)
    local hub=Instance.new("Folder")
    hub.Name="Hub"
    local pm=Instance.new("Folder")
    pm.Name="Permanent"
    pm.Parent=hub
    local ch=Instance.new("Folder")
    ch.Name="Christmas"
    ch.Parent=hub
    local center=CF(0,0,136)
    B.tree(ch,center)
    B.train(ch,center)
    B.shops(world,ch)
    B.avenues(pm,ch)
    B.walls(ch)
    B.gate(ch)
    B.pond(ch)
    B.cottage(ch,CF(160,0,25)*A(0,2,0))
    B.sleigh(ch,CF(118,0,137)*A(0,2.1,0))
    snowman(ch,CF(-116,0,138)*A(0,-2.6,0),1.15)
    snowman(ch,CF(-108.5,0,135)*A(0,2.7,0),.8)
    snowman(ch,CF(134,0,10)*A(0,2.7,0),1)
    B.grove(ch,CF(-160,0,262)*A(0,-.47,0),1)
    B.grove(ch,CF(160,0,262)*A(0,.47,0),-1)
    -- Clear of the view into the biomes. Runners from ranch 3 pass below it.
    B.schedule(pm,ch,CF(112,0,34)*A(0,pi/2,0))
    B.emblem(pm,ch,CF(0,0,26))
    require(game.ReplicatedStorage.RiftIncubator).build(pm)
    for _,pen in world.Pens:GetChildren() do B.stand(pen) end
    hub.Parent=world
    return hub
end
return B.build
