"""Fitted three-quarter views and animation checks kept outside the workspace."""
scene.render.engine='BLENDER_EEVEE'
scene.view_settings.view_transform='Standard'
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
world=bpy.data.worlds.new('Dusk')
scene.world=world
world.color=(.03,.024,.083)
def lamp(key,angle,color,energy):
    data=bpy.data.lights.new(key,'SUN')
    data.energy=energy
    data.angle=.36
    data.color=color
    obj=bpy.data.objects.new(key,data)
    scene.collection.objects.link(obj)
    obj.rotation_euler=tuple(map(radians,angle))
lamp('Moonlight',(56,6,-23),(.86,.79,1),3.7)
lamp('Ultraviolet',(77,0,148),(.652,.24,1),5.2)
lamp('Sky',(44,0,63),(.82,.56,1),1.85)
cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
scene.collection.objects.link(cam);scene.camera=cam
cam.data.type='ORTHO'
az={'EclipseDragon':-.772,'GlowFox':.851,'RiftLeviathan':.653,'RiftGorilla':-.484}[asset]
def render(name,eye,frame,width,stable=False):
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    pts=[o.matrix_world@v.co for ob,key in pieces for o in [ob.evaluated_get(dg)] for v in o.data.vertices]
    q=(-eye).to_track_quat('-Z','Y')
    cam.rotation_euler=q.to_euler()
    proj=[q.inverted()@v for v in pts]
    lo,hi=[V([op(p[i] for p in proj) for i in range(3)]) for op in (min,max)]
    if not stable:
        cam.location=q@((lo+hi)*.5)+eye.normalized()*height*4
        cam.data.ortho_scale=max((hi-lo)[:2])*1.107
    scene.render.resolution_x=scene.render.resolution_y=width
    scene.render.filepath=str(tmp/'review'/(asset+name+'.png'))
    print(name,round((hi.x-lo.x)/(hi.y-lo.y),3))
    bpy.ops.render.render(write_still=True)
arm.animation_data.action=None
for bone in arm.pose.bones:bone.matrix_basis=Matrix.Identity(4)
for s,name in [(1,'Front'),(-1,'Back')]:render(name,V((s*az,-s,.142)),1,760)
arm.animation_data.action=bpy.data.actions['Idle']
arm.animation_data.action_slot=arm.animation_data.action.slots[0]
for j in range(4):
    render('Motion'+str(j),V((az,-1,.106)),1+round(clips[0]['frames']*j/8),360)
render('Side',V((1,0,0)),1,360)
