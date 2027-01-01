-- Server chooses short legs. Clients interpolate against the same clock used for pet range.
local R=game.ReplicatedStorage
local Style=require(R.RanchStyle)
local C=require(R.Balance)
local V=Vector3.new
local rng=Random.new()
local Roaming={}
local pace={grump=1.6,stomp=2.1,clock=2.6,hop=4,spring=4.4,float=2.3,flutter=3.7,flap=3.6}
local function leg(m,from,to,now,span,waitTime,face)
    m:SetAttribute("From",from)
    m:SetAttribute("Depart",now)
    m:SetAttribute("Span",span)
    m:SetAttribute("To",to)
    m:SetAttribute("Look",face or to+(to-from))
    m:SetAttribute("RestUntil",now+span+waitTime)
end
function Roaming.pause(m,face,now)
    local pos=Style.sample(m,now)
    leg(m,pos,pos,now,.1,1.6,face)
end
local function flat(p) return V(p.X,0,p.Z) end
-- Manual homes may coincide. Keep them intact and reserve only live destinations.
local function radius(a)
    return math.clamp(Style.radius(a),Style.spacing(a),6.6)
end
local function plan(s,i,m,now)
    local from=Style.sample(m,now)
    local list=s.profile.data.Animals
    local a=list[i]
    local r=radius(a)
    local profile=C.Animals[a[1]][5]
    local center=s.pen.Lawn.Position
    local pad=m:GetAttribute("RiftPad") or 0
    local bx=math.min(C.RanchBounds.X-r,33-pad)
    local bz=math.min(C.RanchBounds.Y-r,28-pad)
    local u=flat(from)
    local nearby={}
    local crowded=false
    local initialRoom=0
    -- Read each neighbour once per decision, independent of the number of candidates.
    for j,b in s.models do
        if j==i then continue end
        local pos=Style.sample(b,now)
        local p=flat(pos)
        local q=flat(b:GetAttribute("To") or pos)
        local gap=r+radius(list[j])+.5
        local d=(p-u).Magnitude
        if d<gap then crowded=true initialRoom=math.min(initialRoom,d-gap) end
        table.insert(nearby,{model=b,pos=pos,q=q,gap=gap,d=d})
    end
    if not crowded then
        for _,n in nearby do
            local b=n.model
            if n.d<12 and rng:NextNumber()<.26 and now>(b:GetAttribute("Depart") or 0)+(b:GetAttribute("Span") or 0)
                and now>(b:GetAttribute("RestUntil") or 0)-1 then
                leg(m,from,from,now,.1,2.2,n.pos)
                leg(b,n.pos,n.pos,now,.1,2.2,from)
                b:SetAttribute("Greet",now)
                m:SetAttribute("Greet",now)
                return
            end
        end
    end
    -- Routes may cross. Only the resting spots need separation.
    local function score(v)
        local room=10
        for _,n in nearby do
            room=math.min(room,(v-n.q).Magnitude-n.gap)
        end
        if room<0 and (not crowded or room<initialRoom+.75) then return end
        return room
    end
    local best,value=nil,-math.huge
    local phase=rng:NextNumber(0,2*math.pi)
    for k=1,12 do
        local angle=phase+k*2.399963
        local range=crowded and rng:NextNumber(9,17) or rng:NextNumber(3,8)
        local x=math.clamp(from.X-center.X+math.cos(angle)*range,-bx,bx)
        local z=math.clamp(from.Z-center.Z+math.sin(angle)*range,-bz,bz)
        local to=V(center.X+x,from.Y,center.Z+z)
        if (to-from).Magnitude<1.6 then continue end
        local room=score(flat(to))
        if room and room>value then
            best,value=to,room
            if room>=5 then break end
        end
    end
    if best then
        local speed=math.clamp(pace[profile] or 2.6,1.9,3.2)
        leg(m,from,best,now,(best-from).Magnitude/speed,rng:NextNumber(1.7,4.2))
    else
        leg(m,from,from,now,.1,1.3,center)
    end
end
function Roaming.step(s,now)
    if now<(s.think or 0) then return end
    s.think=now+.25
    for i,m in s.models do
        if not m:GetAttribute("RestUntil") then
            local home=m:GetAttribute("Home")
            leg(m,home,home,now,.1,rng:NextNumber(.1,.55),home-V(0,0,1))
        elseif now>=m:GetAttribute("RestUntil") then
            plan(s,i,m,now)
        end
    end
end
return Roaming