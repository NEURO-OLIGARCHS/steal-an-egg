-- Append-only IDs. Percentages, labels, and the server sampler use the same tickets.
local Rift={first=148,dragon=152,mutation=12,tier=19,seconds=60,range=17}
Rift.pets={
    [148]={share=80,odds=30,height=6.8},
    [149]={share=120,odds=18,height=6.6},
    [150]={share=180,odds=5,height=15},
    [151]={share=250,odds=1.5,height=11.4},
    [152]={share=300,odds=.5,height=20.3},
}
function Rift.catalog(mutations)
    local total=0
    for _,m in mutations do total+=m[4] end
    local rows,limit={},0
    local function add(kind,id,weight)
        assert(weight>0 and weight%1==0)
        limit+=weight
        table.insert(rows,{kind=kind,id=id,limit=limit,weight=weight,total=total*4,percent=weight*25/total})
    end
    for id=Rift.first,Rift.dragon do add("pet",id,Rift.pets[id].odds*total/25) end
    add("boost",1,total*15/25)
    add("item",Rift.mutation,total*5/25)
    for id,m in mutations do if m[4]>0 then add("item",id,m[4]) end end
    assert(limit==total*4)
    return rows,limit
end
function Rift.canApply(spec)
    return spec and (spec[4]<16 or spec[4]==Rift.tier)
end
function Rift.nextZone(r)
    if not r.used then return r.freeZone end
    local first
    for key,count in r.caps do
        if count>0 and (not first or tonumber(key)<first) then first=tonumber(key) end
    end
    return first
end
function Rift.odds(row)
    if row.kind=="item" and row.id~=Rift.mutation then
        local n,d=row.weight*100,row.total
        local a,b=n,d
        while b~=0 do a,b=b,a%b end
        if (n/a*1000)%(d/a)~=0 then return string.format("%.0f/%.0f%%",n/a,d/a) end
    end
    return string.format("%g%%",row.percent)
end
return Rift
