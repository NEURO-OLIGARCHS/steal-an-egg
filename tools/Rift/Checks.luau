-- Run in Studio Play Server. Only synthetic profiles. No players or datastore writes.
local R=game.ReplicatedStorage
local S=game.ServerScriptService
local C=require(R.Balance)
local N=require(R.Amount)
local Service=require(S.RiftService)
local Roll=require(S.HatchRoll)
local Profiles=require(S.Profiles)
local Http=game:GetService("HttpService")
local function profile(n)
    local d=Profiles.migrate({Version=1,Cash=0,Speed=0,Tier=1,Found={},Animals={},Runes={0,0,0,0,0,0},
        Rescues=n,Choices=0,Tutorial=1,Guide=2})
    d.EventOrigins={}
    return d
end
local function reload(d)
    return Profiles.migrate(Http:JSONDecode(Http:JSONEncode(d)))
end
local function dice(n)
    return {NextInteger=function(_,lo,hi) assert(lo==1 and hi==5000) return n end,NextNumber=function() return .1 end}
end
local d=profile(0)
local r=d.Rift
assert(profile(20).Rift.initial==3 and profile(2).Rift.initial==2)
Service.deliver(d,{zone=1,testSpawn=true})
assert(r.initial==0 and not Service.open(d,0,1,100))
local function rescue(zone)
    local info={zone=zone}
    Service.deliver(d,info)
    Service.deliver(d,info)
end
for n=1,3 do
    rescue(1)
    assert(r.initial==n and not Service.unlock(d))
end
d.Tutorial=#C.Tutorial.steps+1
d.Speed=C.Zones[2].recommended
assert(Service.unlock(d) and not Service.unlock(d) and r.freeZone==2)
d.Speed=C.Zones[3].recommended
assert(not Service.open(d,0,3,100))
d.Bag=table.create(C.BagLimit,{82,1,2})
assert(not Service.open(d,0,2,100) and not r.used)
d.Bag={}
local result=assert(Service.open(d,0,2,100,dice(2750)))
assert(result.id==152 and result.new and d.Bag[1][9]==2 and d.EventOrigins["152"]==2)
assert(not Service.open(d,0,2,100) and not Service.open(d,1,2,100) and #d.Bag==1)
local reward=C.discovery(152,d.EventOrigins)
assert(C.eligible(reward,d.Found) and not reward.speed and reward.cash==C.base(d.Bag[1]))
d.Claims[reward.key]=true
for _=1,7 do rescue(3) end
d.Speed=C.Zones[4].recommended
rescue(3)
assert(reload(d).Rift.progress==7)
assert(r.progress==7 and not next(r.caps))
local legacy=reload(d)
legacy.Rift.progress=9
Service.init(legacy)
Service.init(legacy)
assert(legacy.Rift.progress==1 and legacy.Rift.caps["4"]==1)
for _=1,9 do rescue(4) end
d.Speed=C.Zones[5].recommended
for _=1,24 do rescue(5) end
assert(r.progress==0 and r.caps["4"]==2 and r.caps["5"]==3)
local copy=reload(d)
assert(copy.Rift.caps["4"]==2 and copy.Rift.caps["5"]==3)
assert(Service.open(copy,1,4,100,dice(5000)).id==11 and reload(copy).Rift.items["11"]==1)
assert(C.Mutations[11][4]==0)
assert(not Service.open(d,1,5,100))
assert(Service.open(d,1,4,100,dice(1)).id==148)
assert(not Service.open(d,1,4,100))
assert(Service.open(d,2,4,100,dice(3501)).id==12)
assert(Service.open(d,3,5,100,dice(2751)).kind=="boost")
assert(Service.open(d,4,5,101,dice(3500)).kind=="boost" and r.boostEnd==340)
assert(Service.open(d,5,5,101,dice(4950)).id==9)
local fox=d.Bag[2]
assert(fox[9]==4 and C.base(fox)==N.scale(C.Peak[4],80,100))
local function request(i,a,id)
    return {owned=false,index=i,mutation=id,species=a[1],before=a[2],size=a[3]}
end
for id=128,139 do
    d.Bag[3]={id,1,2}
    assert(not Service.apply(d,r.serial,request(3,d.Bag[3],12)))
end
d.Bag[3]={82,2,4}
local op=request(3,d.Bag[3],12)
local serial=r.serial
assert(not Service.apply(d,serial+1,op) and not Service.target(d,serial,{}) and not Service.target(d,serial,42))
assert(not Service.apply(d,serial,request(1,fox,12)) and r.items["12"]==1)
assert(Service.apply(d,serial,op) and not Service.apply(d,serial,op))
assert(d.Bag[3][2]==12 and d.Bag[3][3]==4 and not r.items["12"])
assert(Service.apply(d,r.serial,request(2,fox,9)) and fox[2]==9)
local first=table.remove(d.Bag,1)
d.Animals={first,table.clone(first),fox}
table.remove(d.Bag,1)
d.Animals[2][2]=12
Service.scale(d)
assert(first[9]==2 and not first[10] and d.Animals[2][10]==5 and fox[9]==4)
assert(Service.best(d,1)[d.Animals[2]])
local sum=Service.income(d,1,340)
assert(Service.income(d,1,339)==N.scale(sum,2) and Service.income(d,2,339)==N.scale(sum,2))
d.Bag[2]=table.remove(d.Animals,2)
Service.scale(d)
assert(first[10]==5 and not d.Bag[2][10] and Service.best(d,1)[d.Bag[2]])
r.items["2"]=3
rescue(5)
local saved=reload(d)
assert(saved.Rift.used and saved.Rift.progress==1 and saved.Rift.serial==8 and saved.Rift.last.id==9)
assert(saved.Rift.items["2"]==3 and saved.Rift.boostEnd==340 and saved.Claims[reward.key])
assert(saved.Animals[1][9]==2 and saved.Animals[1][10]==5 and saved.Bag[1][2]==12)
local counts,mutations={},0
for n=1,C.RiftTickets do
    local row=Service.ticket(n)
    counts[row]=(counts[row] or 0)+1
end
assert(C.RiftTickets==5000 and #C.RiftPool==16)
for i,row in C.RiftPool do
    assert(counts[row]==row.weight)
    if i<=7 then assert(row.weight==({1500,900,250,75,25,750,250})[i])
    else
        assert(row.weight==(row.id==11 and 50 or C.Mutations[row.id][4]) and row.kind=="item")
        mutations+=row.weight
    end
end
assert(mutations==1250 and not Roll.mutation(nil,1,0)[12] and not Roll.mutation(nil,500,0)[12])
local combinations=0
for zone,z in C.Zones do
    assert(C.highest(z.recommended)==zone)
    for size in C.Sizes do
        for variant in C.Mutations do
            local dragon=C.rate({152,variant,size,[9]=zone})
            local secret=C.rate({127+zone,variant,size})
            if zone==12 then assert(N.less(dragon,secret)) else assert(dragon==secret) end
            for id=148,151 do assert(N.less(C.rate({id,variant,size,[9]=zone}),dragon)) end
            combinations+=1
        end
    end
end
return {tickets=C.RiftTickets,dragon=counts[C.RiftPool[5]],traitChecks=combinations,profile="roundtrip OK"}
