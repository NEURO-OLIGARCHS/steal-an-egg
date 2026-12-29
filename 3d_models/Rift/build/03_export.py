"""Finish the editable Blender asset first, then serialize via the game's export adapter."""
from collections import Counter
import mathutils
slots=list(swatches)
bounds=[v.co.z for ob,key in pieces for v in ob.data.vertices]
height=max(bounds)-min(bounds)
count=Counter()
for ob,key in pieces:
    me=ob.data
    me.calc_loop_triangles()
    ob['cp_slot_map']=[slots.index(m.name) for m in me.materials]
    ob['cp_bone']=key
    col=me.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='CORNER')
    for poly in me.polygons:
        assert poly.area>1e-8,(ob.name,poly.area)
        slot=me.materials[poly.material_index].name
        emissive=slot.startswith('glow')
        count[key,emissive]+=len(poly.vertices)-2
        for li in poly.loop_indices:
            v=me.vertices[me.loops[li].vertex_index]
            h=(v.co.z-min(bounds))/height
            diff=.667+.365*h+.163*poly.normal.z+.075*poly.normal.x
            color=rgb(swatches[slot])
            if not emissive:
                rim=max(0,poly.normal.y*.63+abs(poly.normal.x)*.47+poly.normal.z*.49)**3
                color=[min(1,x*diff+rim*t) for x,t in zip(color,(.035,.013,.081))]
            col.data[li].color=(*color,1)
    me.update()
assert sum(count.values())<=16000 and max(count.values())<=6000 and len(count)<=64,count
meta=dict(name=asset,bones=[(k,v[0]) for k,v in bones.items()],pivots={k:list(point(v[1])) for k,v in bones.items()},
          slots=slots,palette=swatches,family='Rift',height=height,clips=clips,
          motion=dict(stride_walk=1.5,stride_run=2.2,design_speed_walk=5,design_speed_run=11),
          style=dict(ambient=[],light=dict(color='bd43ff',range=4,anchor='Gem',levels=[0,0,0])),
          fx=[dict(name='Gem',bone='Body',pos=list(point(bones['Body'][1])),dir=[0,0,1])])
if asset=='EclipseDragon':
    meta['fx'].append(dict(name='Breath',bone='Head',pos=list(point((0,4.305,6.586))),dir=list(point((0,1,-.18)))))
arm['cp_meta']=json.dumps(meta)
arm.animation_data.action=bpy.data.actions['Idle']
arm.animation_data.action_slot=arm.animation_data.action.slots[0]
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(folder/(asset+'.blend')))
# Export is intentionally the only link to CreaturePipeline.
sys.path.insert(0,str(repo/'CreaturePipeline'))
import tools.export_all as export
out=tmp/asset
export.run(str(out))
stats=dict(triangles=sum(count.values()),pieces=len(count),joints=len(bones),spanZ=round(height,3),frames=scene.frame_end)
print('STATS',asset,stats)
(folder/(asset+'.json')).write_text(json.dumps(stats,indent=2))
run('04_review.py')
