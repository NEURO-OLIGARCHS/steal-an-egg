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
local function distance(pt,a,b)
    local line=b-a
    return (pt-a-line*math.clamp((pt-a):Dot(line)/math.max(.001,line:Dot(line)),0,1)).Magnitude
end
function Roaming.makeRoom(s,x,z,a,now)
    -- Homes, not the current walk, decide whether the new placement is legal.
    local spot=flat(s.pen.Lawn.Position)+V(x,0,z)
    for i,m in s.models do
        local p=Style.sample(m,now)
        if distance(spot,flat(p),flat(m:GetAttribute("To") or p))<Style.spacing(a)+Style.spacing(s.profile.data.Animals[i]) then
            leg(m,p,m:GetAttribute("Home"),now,.68,1.3)
        end
    end
end
local function plan(s,i,m,now)
    local home=m:GetAttribute("Home")
    local from=Style.sample(m,now)
    local list=s.profile.data.Animals
    local a=list[i]
    local r=Style.spacing(a)
    local profile=C.Animals[a[1]][5]
    local center=s.pen.Lawn.Position
    local function clear(to)
        if math.abs(to.X-center.X)+r>C.RanchBounds.X or math.abs(to.Z-center.Z)+r>C.RanchBounds.Y then return false end
        for j,other in s.models do
            if j==i then continue end
            local min=r+Style.spacing(list[j])
            local p=flat(Style.sample(other,now))
            local q=flat(other:GetAttribute("To") or p)
            local u,v=flat(from),flat(to)
            if distance(flat(other:GetAttribute("Home")),u,v)<min and (u-flat(other:GetAttribute("Home"))).Magnitude>=min then return false end
            if distance(p,u,v)<min or distance(q,u,v)<min or distance(v,p,q)<min then return false end
            for k=1,5 do
                local point=u:Lerp(v,k/6)
                if distance(point,p,q)<min then return false end
            end
        end
        return true
    end
    for j,b in s.models do
        if j==i or rng:NextNumber()>.26 then continue end
        local pos=Style.sample(b,now)
        if (pos-from).Magnitude<12 and now>(b:GetAttribute("Depart") or 0)+(b:GetAttribute("Span") or 0) and now>(b:GetAttribute("RestUntil") or 0)-1 then
            leg(m,from,from,now,.1,2.2,pos)
            leg(b,pos,pos,now,.1,2.2,from)
            b:SetAttribute("Greet",now)
            m:SetAttribute("Greet",now)
            return
        end
    end
    for n=1,9 do
        local angle=rng:NextNumber(0,math.pi*2)
        local range=rng:NextNumber(3,profile=="grump" and 6 or 11)
        local to=home+V(math.cos(angle),0,math.sin(angle))*range
        if n==1 and rng:NextNumber()<.27 then to=home end
        local d=(to-from).Magnitude
        if d>1.5 and clear(to) then
            leg(m,from,to,now,d/(pace[profile] or 3),rng:NextNumber(1.7,5.4))
            return
        end
    end
    leg(m,from,from,now,.1,2,home)
end
function Roaming.step(s,now)
    if now<(s.think or 0) then return end
    s.think=now+.25
    for i,m in s.models do
        if not m:GetAttribute("RestUntil") then
            local home=m:GetAttribute("Home")
            leg(m,home,home,now,.1,rng:NextNumber(1,3),home-V(0,0,1))
        elseif now>=m:GetAttribute("RestUntil") then
            plan(s,i,m,now)
        end
    end
end
return Roaming