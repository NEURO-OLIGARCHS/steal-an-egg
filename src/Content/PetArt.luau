-- Pet-only art. Guardians keep their original sculpts, including shared species.
local make=require(script.Blocks)
local details=require(script.Details)
local artists={}
for _,module in script:GetChildren() do
    if module.Name~="Blocks" and module.Name~="Details" then
        local recipes=require(module)
        for key,draw in recipes do
            assert(not artists[key],key)
            artists[key]=draw
        end
    end
end
local profiles={}
for _,animal in require(script.Parent.Creatures) do
    local h=3.2+animal[4]*.28
    profiles[animal[1]]={tier=animal[4],radius=math.max((1.87+animal[4]*.16)/h,animal[6] or 0)}
end
local art={}
function art.has(key)
    return artists[key]~=nil
end
function art.build(key)
    local k=make()
    details(k)
    k.tier=profiles[key].tier
    artists[key](k,key)
    return k.finish(profiles[key].radius)
end
return art
