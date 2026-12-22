"""Caldera warden. Coordinates: lateral, forward, height in studs."""
from generators.blocks import P
import bmesh
from mathutils import Vector
from math import sin,cos,pi
NAME='Pyrotusk'
FAMILY='mammoth'
PALETTE=dict(body='512e31',rock='683839',shade='2a1923',iron='8c5141',edge='d77942',hot='f04413',
             coal='3a1c24',bone='ffe1ae',glow_fire='ff7619',glow_gold='ffdb59',glow_eye='fff281')
MOTION=dict(design_speed_walk=5,design_speed_run=18,stride_walk=2.16,stride_run=3.36)
tail=[(0,-4.5,6.6),(1.6,-6.45,6.25),(4.38,-6.6,5.55),(6.67,-5.1,4.7),(7.7,-2.62,3.8),(7.5,.04,3.18),(6.98,2.1,2.82)]
trunk=[(0,6.35,7.35),(0,7,5.9),(0,7.26,4.35),(0,6.85,2.94),(0,5.54,2.31)]
PIVOTS=dict(Root=(0,0,0),Hips=(0,-2,6),Chest=(0,1.8,6.7),Head=(0,3.45,8.2),Ear_L=(1.68,4.78,8),
            Shoulder_L=(2.45,2.96,6.8),Elbow_L=(2.45,3,3.35),Palm_L=(2.45,3.25,1.35),
            Thigh_L=(2.36,-3.11,6.12),Shin_L=(2.36,-3.55,3.4),Foot_L=(2.36,-3.1,1.3))
for stem,path in [('Trunk',trunk),('Tail',tail)]:
    for i,p in enumerate(path[:-1]): PIVOTS[stem+str(i+1)]=p
FX=[dict(name=n,bone=b,pos=p,dir=(0,0,1)) for n,b,p in [
    ('Crown','Head',(0,4.7,10.7)),('Mouth','Trunk4',trunk[-1]),('FootL','Palm_L',(2.45,3.25,.1)),
    ('FootR','Palm_R',(-2.45,3.25,.1)),('Back','Chest',(0,0,11.8)),('Gem','Head',(0,7.05,8.3)),
    ('TailTip','Tail6',tail[-1]),('Impact','Root',(0,7,.2))]]
CLEARANCE=[('Foot_L','Foot_R'),('Palm_L','Palm_R')]
def build(b):
    def mesh(bone,verts,faces,slots,pair):
        bm=bmesh.new()
        vs=[bm.verts.new(P(*v)) for v in verts]
        for face,slot in zip(faces,slots):
            f=bm.faces.new([vs[i] for i in face])
            f.material_index=b.slots.index(slot)
        colors=[f.material_index for f in bm.faces]
        # Commit through the shared builder, then restore facet-specific slots.
        b._commit(bm,bone,slots[0],.055,pair)
        twin=bone[:-2]+'_R' if bone.endswith('_L') else bone
        for key in set([bone,twin] if pair else [bone]):
            count=2 if pair and twin==bone else 1
            for f,m in zip(b.bm[key].faces[:][-len(colors)*count:],colors*count): f.material_index=m
    def tube(bone,path,radii,colors,n=8,pair=False):
        vs=[];fs=[];cs=[]
        points=list(map(Vector,path))
        axis=Vector((1,0,0))
        for j,c in enumerate(points):
            d=(points[min(j+1,len(path)-1)]-points[max(0,j-1)]).normalized()
            if abs(axis.dot(d))>.97: axis=Vector((0,0,1))
            axis=(axis-d*d.dot(axis)).normalized()
            cross=d.cross(axis)
            for i in range(n):
                a=2*pi*i/n
                vs.append(c+radii[j]*(axis*cos(a)+cross*sin(a)))
                if j:
                    k=(j-1)*n+i;l=(j-1)*n+(i+1)%n
                    fs.append((k,l,l+n,k+n))
                    cs.append(colors[(j-1)%len(colors)])
        fs.extend([tuple(range(n)),tuple(range(len(vs)-n,len(vs)))])
        mesh(bone,vs,fs,cs+[colors[0],colors[-1]],pair)
    def ball(bone,c,r,slot,pair=False,n=10,k=6):
        vs=[(c[0],c[1],c[2]-r[2])]
        fs=[]
        for j in range(1,k):
            a=pi*j/k
            for i in range(n):
                t=2*pi*i/n
                vs.append((c[0]+r[0]*sin(a)*cos(t),c[1]+r[1]*sin(a)*sin(t),c[2]-r[2]*cos(a)))
                u=1+(j-1)*n+i;v=1+(j-1)*n+(i+1)%n
                fs.append((u,v,0) if j==1 else (u,v,v-n,u-n))
        vs.append((c[0],c[1],c[2]+r[2]))
        for i in range(n): fs.append((u-i,u-(i+1)%n,len(vs)-1))
        mesh(bone,vs,fs,[slot]*len(fs),pair)
    def plate(bone,c,width,down,out,pair=True,fire=False):
        c,w,h,o=map(Vector,(c,width,down,out))
        v=[c-w*.83-h*.48,c-h*.71,c+w*.83-h*.48,c+w,c+h*.94+o*.26,c-w]
        vs=v+[x*.86+c*.14+o*.28 for x in v]+[c+o,c-o*.14]
        f=[];cs=[]
        for i in range(6):
            j=(i+1)%6
            f.extend([(i,j,j+6,i+6),(6+i,6+j,12),(j,i,13)])
            cs.extend(['glow_gold' if fire else 'edge' if i in (3,4) else 'rock',
                       ('glow_fire' if i in (3,4) else 'hot') if fire else ['rock','iron','body','iron','rock','body'][i],'coal'])
        mesh(bone,vs,f,cs,pair)
    ball('Hips',(0,-1.7,6.5),(3.68,4.07,3.88),'body',n=16,k=10)
    ball('Chest',(0,1.61,6.97),(3.69,3.93,3.84),'rock',n=16,k=10)
    ball('Head',(0,4.87,8.04),(2.62,2.05,2.38),'rock',n=14,k=8)
    # Interlocking scutes follow the flanks and sweep backwards.
    for j in range(6):
        y=-4.25+j*1.63
        bone='Hips' if j<3 else 'Chest'
        drop=(abs(y)/4.3)**3
        for i,(x,z) in enumerate([(1.13,10.56),(2.54,9.87),(3.31,8.64),(3.48,7.32)]):
            plate(bone,(x-.39*drop,y-.25*(i%2),z-.94*drop),(.12,1.22,.04),(.52-i*.14,-.38,-1.26),(.51,0,.49-i*.13))
    for j in range(10):
        y=-4.65+j*1.07
        z=10.72-.052*(y-1)**2
        h=1.84-.087*abs(j-4)
        tube('Hips' if y<0 else 'Chest',[(0,y,z-.43),(0,y-.12,z+.47),(0,y-.58,z+h*.81),(0,y-1.11,z+h)],[.82,.64,.34,.025],['rock','hot','glow_fire'],7)
    for front in (False,True):
        x,y=(2.45,3.12) if front else (2.36,-3.12)
        top,shin,foot=('Shoulder_L','Elbow_L','Palm_L') if front else ('Thigh_L','Shin_L','Foot_L')
        ball(top,(x,y,5.2),(1.64,1.75,2.72),'body',True,12,8)
        tube(shin,[(x,y,4.45),(x,y-.24,3.36),(x,y,1.01)],[1.22,1.04,.93],['body','coal'],10,True)
        tube(foot,[(x,y+.16,0),(x,y+.16,.39),(x,y,1.58)],[1.23,1.31,.91],['coal','rock'],10,True)
        for i in (-1,0,1):
            ball(foot,(x+i*.68,y+1.12-.21*abs(i),.39),(.41,.54,.39),'edge',True,7,4)
        for j in range(3):
            plate(shin,(x,y+1.01,1.56+j*.73),(1.09,0,0),(0,.2,-.89),(0,.47,0))
            plate(shin,(x+1.02,y,1.65+j*.73),(0,.91,0),(.07,0,-.8),(.42,0,0))
        for j in range(3):
            plate(top,(x+1.39,y,4.42+j*.97),(0,1.31,0),(.1,0,-1.04),(.59,0,0))
        plate(top,(x,y+1.5,4.94),(1.33,0,0),(0,-.11,-1.49),(0,.53,0))
    # Ribbed fire fans, deep eye sockets, ivory tusks and paired hooked horns.
    for j in range(7):
        a=.33+j*.308
        x=1.97+1.58*sin(a)
        z=8.15+1.51*cos(a)-.61
        plate('Ear_L',(x,5.11,z),(.78*cos(a),0,-.78*sin(a)),(1.94*sin(a),-.25,1.94*cos(a)-.78),(0,.59,0),True,True)
    ball('Head',(1.02,6.59,7.72),(.61,.32,.49),'shade',True)
    ball('Head',(1.01,6.85,7.71),(.34,.17,.19),'glow_eye',True,8,4)
    for j in range(3):
        plate('Head',(0,6.99-.38*j,8.54+.71*j),(1.41-.19*j,0,0),(0,.19,-.98),(0,.49,.18),False)
        plate('Head',(1.49,6.39-.33*j,8.59+.69*j),(.83,0,.19),(-.28,.21,-.74),(.18,.42,.18))
    tube('Head',[(1.36,6.25,8.36),(2.18,7.04,8.38),(2.91,7.25,8.89),(2.98,7.25,9.7),(2.62,7.16,10.44),(2.04,7.12,11.15),(1.56,7.14,11.88),(1.38,7.2,12.58)],[.81,.76,.61,.48,.37,.24,.13,.021],['coal','hot','rock','iron','hot','edge','bone'],11,True)
    tube('Head',[(1.03,6.3,6.96),(1.25,7,6.23),(1.54,7.66,5.53),(1.52,8.39,5.07),(1.31,8.83,5.26)],[.39,.31,.23,.14,.018],['iron','bone','bone','bone'],9,True)
    for i in range(4):
        bone='Trunk'+str(i+1)
        p,q=map(Vector,trunk[i:i+2])
        r=.87-.122*i
        tube(bone,[p.lerp(q,t) for t in (-.11,.02,.2,.26,.56,.63,.94,1.1)],[r,r*1.05,r,r*.94,r,r*.88,r*.91,r*.83],['rock','body','hot','iron','hot','rock','edge'],10)
        if i<2: plate(bone,(0,p.y+.83,p.z-.6),(r*.9,0,0),(0,.15,-.88),(0,.34,0),False)
    for i in range(6):
        bone='Tail'+str(i+1)
        p,q=map(Vector,tail[i:i+2])
        r=.94-i*.092
        tube(bone,[p.lerp(q,t) for t in (-.08,.16,.24,.52,.62,.94,1.09)],[r,r*1.13,r*.9,r,r*.84,r,r*.86],['rock','hot','body','edge','rock','coal'],8)
        v=(q-p).normalized()
        for u in (.15,.62):
            plate(bone,p.lerp(q,u)+Vector((0,0,r*.78)),(-v.y*r,v.x*r,0),v*.98,(0,0,.54),False)
    ball('Tail6',tail[-1],(1.2,1.64,1.25),'glow_fire',n=12,k=8)
    for i in range(9):
        a=2*pi*i/9
        v=Vector((sin(a),0,cos(a)))
        for j in (-1,1):
            p=Vector(tail[-1])+v*.94+Vector((0,.63*j,0))
            plate('Tail6',p,(.69*cos(a),0,-.69*sin(a)),(0,1.24*j,0),v*.64,False)
            b.spike('Tail6',P(*p),P(*(p+v*.93+Vector((0,.51,0)))),.47,sides=5,slot='iron')

    # Rear-facing greaves and flared rump scales.
    for j in range(3):
        plate('Shin_L',(2.36,-4.18,1.56+j*.73),(.99,0,0),(0,-.17,-.87),(0,-.47,0))
        plate('Thigh_L',(2.36,-4.49,4.2+j*.96),(1.21,.2,0),(.09,-.22,-1.16),(.12,-.57,0))
        plate('Hips',(1.18,-5.27+j*.29,6.12+j*1.14),(1.27,.23,0),(.15,-.31,-1.14),(.11,-.54,.18))
    for j in range(2):
        plate('Hips',(0,-5.39+j*.4,7.53+j*1.26),(1.05,0,0),(0,-.32,-1.15),(0,-.55,.18),False)
    for x in (-1,1):
        for i in range(3):
            ang=pi*(i-1)/5
            v=Vector((sin(ang)*x,0,cos(ang)*x))
            b.spike('Tail6',P(*(Vector(tail[-1])+v*.54)),P(*(Vector(tail[-1])+v*.79+Vector((0,1.98,0)))),.59,sides=5,slot='rock')
    # Cooled rock split by narrow exposed magma seams.
    for pts in [
        [(1.74,7.38,8.5),(2.21,7.78,8.37),(2.5,7.71,8.73),(2.93,7.84,8.89),(2.87,7.78,9.34),(3,7.7,9.71),(2.67,7.51,10.43)],
        [(2.51,7.71,8.73),(2.46,7.65,8.26),(2.66,7.53,8.14)],
        [(2.87,7.78,9.34),(3.19,7.71,9.13),(3.39,7.55,9.29)],
        [(0,7.49,8.55),(.39,7.27,8.57),(.57,7.22,8.81),(.86,7.1,8.97)],
        [(2.46,5.15,4.96),(2.75,4.98,4.74),(2.48,4.84,4.36),(2.45,4.71,3.98)]]:
        b.line('Shoulder_L' if pts[0][1]<6 else 'Head',[P(*p) for p in pts],thick=.056,slot='glow_fire',mirror=True)
    for j in range(6):
        a=.48+j*.31
        b.line('Ear_L',[P(1.97+u*sin(a),5.68-.066*u,7.55+u*cos(a)-.25*u) for u in (1,1.9,2.77)],thick=.087,slot='coal',mirror=True)

