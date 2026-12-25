-- Event stones and the personal Power Egg. Geometry comes from tools/Eggs/Special.py.
local R=game.ReplicatedStorage
local Egg=require(R.Content.EggVisuals)
local skins=require(R.Content.EggSkins)
local V=Vector3.new
return function(name)
    local hue,gleam="ffffff","ffffff"
    for _,skin in skins do if skin.name==name then hue,gleam=skin.hue,skin.gleam end end
    local model,_,mask=Egg.build(script,name,hue,gleam)
    -- A soft veil and one slow glint in front of the shell. EventFX adds the event's own aura.
    mask(11,V(-1.3,4.1,2.6),V(1.3,4.1,2.6),2.6,hue,.8,.4)
    mask(41,V(.13,4.6,2.7),V(.97,4.6,2.7),.84,gleam,1.9,0)
    return model
end
