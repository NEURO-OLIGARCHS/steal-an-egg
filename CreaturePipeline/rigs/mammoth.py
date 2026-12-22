"""Heavy quadruped with independent ears, trunk and articulated flail."""
bones=[('Root',None),('Hips','Root'),('Chest','Hips'),('Head','Chest')]
for side in ('L','R'):
    bones.append(('Ear_'+side,'Head'))
    for names,parent in [(('Shoulder','Elbow','Palm'),'Chest'),(('Thigh','Shin','Foot'),'Hips')]:
        for stem in names:
            bone=stem+'_'+side
            bones.append((bone,parent))
            parent=bone
for stem,parent,n in [('Trunk','Head',4),('Tail','Hips',6)]:
    for i in range(n):
        bone=stem+str(i+1)
        bones.append((bone,parent))
        parent=bone
FAMILY=dict(name='mammoth',bones=bones,roles={})
