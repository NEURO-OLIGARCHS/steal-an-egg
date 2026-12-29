"""FK animation authored in Blender. Deform joint tails follow the action silhouette."""
rig=bpy.data.armatures.new(asset+' Skeleton')
arm=bpy.data.objects.new(asset,rig)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,pos) in bones.items():
    b=rig.edit_bones.new(name)
    b.head=point(pos)
    end=next((point(q) for par,q in bones.values() if par==name),b.head+V((0,0,.33)))
    b.tail=end if (end-b.head).length>.12 else b.head+V((0,0,.34))
    if parent:b.parent=rig.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
rig.display_type='STICK'
for ob,name in pieces:
    ob.parent=arm
    ob.modifiers.new('Skin','ARMATURE').object=arm
    ob.vertex_groups.new(name=name).add(list(range(len(ob.data.vertices))),1,'REPLACE')
arm.animation_data_create()
clips=[]
def action(name,frames,speed):
    act=bpy.data.actions.new(name)
    act.use_fake_user=True
    arm.animation_data.action=act
    prev={}
    step=2 if asset=='EclipseDragon' else 3
    for frame in range(0,frames+(name=='Breath'),step):
        phase=tau*frame/frames
        u=phase if speed else phase*2
        pose={}
        def rotate(key,pitch=0,roll=0,yaw=0,offset=(0,0,0)):
            R=Matrix.Rotation(radians(yaw),4,'Z') @ Matrix.Rotation(radians(roll),4,'Y') @ Matrix.Rotation(-radians(pitch),4,'X')
            pose[key]=Matrix.Translation(point(offset))@R
        if name=='Breath':
            # Additive over the existing flight. Draw back, strike, sweep and recover.
            def ease(start,end):
                x=min(1,max(0,(frame-start)/(end-start)))
                return x*x*(3-2*x)
            if frame==0:
                for key in bones:rotate(key)
            inhale=ease(0,13)-ease(13,20)
            sweep=ease(13,21)-ease(40,59)
            turn=(ease(0,16)-2*ease(18,42)+ease(42,60))
            rotate('Neck',10.3*inhale-8.7*sweep,yaw=-6.1*turn)
            rotate('Head',8.4*inhale-3.1*sweep+1.6*sin(frame*.44)*sweep,roll=3*turn,yaw=-4.9*turn)
            rotate('Jaw',-12*inhale-27*(ease(10,18)-ease(42,54)))
        elif asset=='EclipseDragon':
            # Long recovery and short, forceful downstroke. The wrist follows the elbow.
            beat=u+.19*sin(u)
            rotate('Body',2.55*sin(u-1.08),2.06*sin(phase),offset=(0,.13*cos(u),.92+.413*sin(u-.91)))
            rotate('Neck',-3.31*sin(u-1.49),yaw=3.48*sin(phase))
            rotate('Head',2.95*sin(u-2),-2.5*cos(phase),-4.9*sin(phase-.58))
            rotate('Jaw',-3.1-3.1*cos(phase+.73))
            rotate('Moon',yaw=-36,offset=(0,0,.92+.274*sin(phase-1.73)))
            rotate('Tail',2.98*sin(u-2.15),yaw=5.81*cos(phase-.17))
            rotate('Whip',-4.74*cos(u-2.15),yaw=8.9*cos(phase-1.06))
            for s,k in sides:
                rotate('Shoulder'+k,3.8*cos(beat),s*13.8*sin(beat),s*4.6*sin(beat-.58))
                rotate('Elbow'+k,3.9*sin(beat-.59),s*7.7*sin(beat-.614),-s*5.25*cos(beat))
                rotate('Wrist'+k,-4.7*cos(beat-.794),s*10.1*sin(beat-1.071),-s*6.02*cos(beat-.526))
                rotate('Fore'+k,5.1*sin(u-1.1+s*.23),-s*3*sin(u-1.416))
                rotate('Hand'+k,8.35*sin(u-1.9+s*.29))
                rotate('Hip'+k,-5*sin(u-1.59+s*.33),s*2.7*sin(phase))
                rotate('Hock'+k,6*sin(u-2.436+s*.16))
        elif asset=='RiftLeviathan':
            rotate('Body',2.97*sin(u-.75),3.49*sin(phase),offset=(0,.105*sin(phase),.437+.271*sin(u)))
            rotate('Tail',7.29*sin(u-.694),yaw=5.37*cos(phase))
            rotate('Fluke',11.27*sin(u-1.824),roll=4.18*sin(phase))
            for s,k in sides:
                rotate('Fin'+k,3.7*sin(u),s*9.18*sin(u+.527))
                rotate('Tip'+k,3*cos(u),s*7.74*sin(u-.612))
        else:
            fox=asset=='GlowFox'
            peek=max(0,cos(phase-2.3))**6
            rotate('Body',1.18*sin(u),offset=(0,0,.054*sin(u)))
            rotate('Head',2.16*sin(u-.46)+4*peek,(10 if fox else 3)*peek,(8.74 if fox else 5.2)*sin(phase))
            if not fox:rotate('Jaw',-2.6-2.2*sin(u-.75)-3.4*peek)
            for s,k in sides:
                if fox:
                    rotate('Ear'+k,roll=s*(3.52*sin(u)+16*max(0,cos(phase-4.52+s*.114))**54))
                    rotate('Brush'+k,6.12*cos(u+.51*s),s*4*sin(u),8.35*sin(phase-.32*s))
                else:rotate('Shoulder'+k,1.3*sin(u),1.81*s*sin(u))
                if speed:
                    for part,side in [('Fore',s),('Hip',-s)]:
                        lift=max(0,side*sin(phase))
                        rotate(part+k,side*7.46*lift*cos(phase),offset=(0,side*.26*cos(phase),.33*lift))
        for key,bone in arm.pose.bones.items():
            T=pose.get(key)
            if T is None:continue
            R=bone.bone.matrix_local.to_3x3().to_4x4()
            loc,q,_=(R.inverted()@T@R).decompose()
            if key in prev and q.dot(prev[key])<0:q.negate()
            prev[key]=q.copy()
            bone.rotation_mode='QUATERNION'
            bone.location=loc
            bone.rotation_quaternion=q
            for prop in ('location','rotation_quaternion'):bone.keyframe_insert(prop,frame=frame+1)
    info=dict(name=name,frames=frames,fps=30,step=step,duration=frames/30,design_speed=speed,loop=name!='Breath',events=[])
    act['cp_clip']=json.dumps(info)
    clips.append(info)
    arm.animation_data.action=None
    for bone in arm.pose.bones:bone.matrix_basis=Matrix.Identity(4)
action('Idle',120 if asset=='EclipseDragon' else 162,0)
action('Walk',54 if asset=='EclipseDragon' else 36,5)
action('Run',38 if asset=='EclipseDragon' else 24,11)
if asset=='EclipseDragon':action('Breath',60,0)
scene.frame_start=1
scene.frame_end=clips[0]['frames']
scene.frame_set(1)
