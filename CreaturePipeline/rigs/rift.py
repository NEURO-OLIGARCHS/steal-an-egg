"""Shared rigid pet skeleton. Root carries the planted supports."""
BONES = [('Root', None), ('Body', 'Root'), ('Head', 'Body'), ('Jaw', 'Head'), ('Halo', 'Body')]
for side in ('L', 'R'):
    BONES.extend([(name+'_'+side, parent) for name,parent in
                  [('Wing','Body'),('Tail','Body'),('Ear','Head'),('Paw','Root'),('Heel','Root')]])
FAMILY = dict(name='rift', bones=BONES, roles={'root':'Root','head':'Head'})
