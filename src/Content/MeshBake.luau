-- Turns a finished EditableMesh into a MeshPart template and releases the editable copy.
-- Clients have a strict budget for live EditableMesh objects. Opaque content does not count
-- against it, so guardians, eggs, pets and drills no longer compete for the same few slots.
local AssetService=game:GetService("AssetService")
local BOX={CollisionFidelity=Enum.CollisionFidelity.Box}
return function(mesh,message)
    local source
    local ok,result,content=pcall(AssetService.CreateDataModelContentAsync,AssetService,Content.fromObject(mesh))
    if not ok or result~=Enum.CreateContentResult.Success then
        -- Storage limit or an older engine: keep the compact editable copy instead.
        local copied,compact=pcall(AssetService.CreateEditableMeshAsync,AssetService,Content.fromObject(mesh),{FixedSize=true})
        source=copied and compact or nil
        content=source and Content.fromObject(source)
    end
    mesh:Destroy()
    assert(content,message)
    local made,part=pcall(AssetService.CreateMeshPartAsync,AssetService,content,BOX)
    if not made or not part then
        if source then source:Destroy() end
        error(part or "Unable to create mesh part")
    end
    return part,source
end
