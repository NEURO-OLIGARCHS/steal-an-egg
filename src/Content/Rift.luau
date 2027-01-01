-- Append-only IDs. Percentages, labels, and the server sampler use the same tickets.
local Rift={first=148,dragon=152,mutation=12,tier=19,seconds=120,range=17,deliveries=8}
Rift.pets={
    [148]={share=80,odds=30,height=6.8},
    [149]={share=120,odds=18,height=6.6},
    [150]={share=180,odds=5,height=15},
    [151]={share=250,odds=1.5,height=11.4},
    [152]={share=300,odds=.5,height=20.3},
}
-- The common wind-up precedes every branch. Times are seconds from the first rendered frame.
local standard={impact=.38,reveal=.38,duration=1.16}
local rare={impact=.46,reveal=.46,duration=1.34}
local eclipse={impact=.54,reveal=.7,duration=1.62}
function Rift.timing(row)
    if row.kind=="pet" then
        if row.id==Rift.dragon then return eclipse end
        if row.id>=150 then return rare end
    elseif row.kind=="item" and (row.id==Rift.mutation or row.id==5 or row.id==8 or row.id==9) then
        return rare
    end
    return standard
end
function Rift.catalog(mutations)
    -- Christmas has a Rift-only weight. Ordinary egg rolls keep their original table.
    local weights,total={},0
    for id,m in mutations do
        weights[id]=id==11 and 50 or m[4]
        total+=weights[id]
    end
    local rows,limit={},0
    local function add(kind,id,weight)
        assert(weight>0 and weight%1==0)
        limit+=weight
        table.insert(rows,{kind=kind,id=id,limit=limit,weight=weight,total=total*4,percent=weight*25/total})
    end
    for id=Rift.first,Rift.dragon do add("pet",id,Rift.pets[id].odds*total/25) end
    add("boost",1,total*15/25)
    add("item",Rift.mutation,total*5/25)
    for id,weight in weights do if weight>0 then add("item",id,weight) end end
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
    return (string.format("%.4f",row.percent):gsub("0+$",""):gsub("%.$","")).."%"
end
return Rift
