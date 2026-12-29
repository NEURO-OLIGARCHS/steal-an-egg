"""Rift palette and shaped volumes in the CreaturePipeline authoring frame."""
import bmesh
from math import sin, cos, pi, tau, radians
from mathutils import Vector
from generators.blocks import P, rot_matrix

PALETTE = dict(ink='120d25', shadow='211434', coal='32204f', violet='493071', edge='67459f',
               indigo='513092', amethyst='792ccc', iris='a23ef5', lilac='d491ff',
               ice='f6dfff', blush='eb527e', wine='630e43', black='0e0716',
               glowSeam='bd32ff', glowEdge='f478ff', glowStar='ffeaff', glowDeep='7013d4')
FAMILY='rift'
STYLE=dict(ambient=[],light=dict(color='cb56ff',anchor='Gem',range=5,levels=[0,0,0]))
SIDES=((1,'_L'),(-1,'_R'))

def spec(variant,body,head,**kw):
    pivots=dict(Root=(0,0,0),Body=body,Head=head,Jaw=head,Halo=body,
                Ear_L=head,Wing_L=body,Tail_L=body,Paw_L=body,Heel_L=body)
    pivots.update(kw)
    motion=dict(variant=variant,design_speed_run=11,design_speed_walk=5,stride_run=2.2,stride_walk=1.5)
    fx=[dict(name='Gem',bone='Body',pos=body,dir=(0,0,1))]
    return pivots,motion,fx

def power(v,k):
    return abs(v)**k * (1 if v>0 else -1)

class Art:
    def __init__(self,b):
        self.b=b
        self.bone='Body'

    def box(self,c,size,col,bevel=.04,rot=(0,0,0)):
        self.b.box(self.bone,P(*c),size,rot,bevel,col)

    def pin(self,a,b,r,col,end=0,n=6):
        self.b.spike(self.bone,P(*a),P(*b),r*2,n,end*2,col,twist=180/n)

    def stroke(self,pts,r,col,n=6):
        for a,b in zip(pts,pts[1:]):
            self.pin(a,b,r,col,r,n)

    def mesh(self,points,faces,col,bevel=0):
        m=bmesh.new()
        vs=[m.verts.new(p) for p in points]
        for face in faces:
            m.faces.new([vs[j] for j in face])
        if bevel:
            bmesh.ops.recalc_face_normals(m,faces=m.faces[:])
            bmesh.ops.bevel(m,geom=list(m.edges),offset=bevel,segments=1,affect='EDGES')
        self.b._commit(m,self.bone,col,.025,False)

    def loft(self,rows,col,n=12,k=.78,axis='z',phase=.5):
        # Absolute ring centres and two independent section radii.
        vs=[]
        fs=[list(reversed(range(n)))]
        for i,(x,f,z,w,d) in enumerate(rows):
            for j in range(n):
                t=tau*(j+phase)/n
                u,v=w*power(cos(t),k),d*power(sin(t),k)
                delta={'z':(u,v,0),'f':(u,0,v),'x':(0,u,v)}[axis]
                vs.append(P(x,f,z)+P(*delta))
                if i:
                    a=i*n+j
                    b=i*n+(j+1)%n
                    fs.append((a-n,b-n,b,a))
        fs.append(list(range(len(vs)-n,len(vs))))
        self.mesh(vs,fs,col)

    def puff(self,c,r,col,k=.78,n=12,rot=(0,0,0)):
        x,f,z=c
        w,d,h=r
        vs=[]
        mat=rot_matrix(*rot)
        for t in (-78,-48,-20,20,48,78):
            q=power(cos(radians(t)),k)
            for j in range(n):
                a=tau*(j+.5)/n
                vs.append(P(x,f,z)+mat@P(q*w*power(cos(a),k),q*d*power(sin(a),k),h*power(sin(radians(t)),k)))
        fs=[list(range(n)),list(range(5*n,6*n))]
        for i in range(1,6):
            for j in range(n):
                a,b=i*n+j,i*n+(j+1)%n
                fs.append((a-n,b-n,b,a))
        self.mesh(vs,fs,col)

    def plate(self,outline,f,depth,col,bevel=0):
        # An extruded silhouette, optionally draped along its depth.
        n=len(outline)
        points=[P(x,f+t+(df[0] if df else 0),z) for t in (-depth/2,depth/2) for x,z,*df in outline]
        faces=[list(range(n)),list(range(n,n*2))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.mesh(points,faces,col,bevel)

    def gem(self,c,r,col='iris',rot=(0,0,0),n=5):
        # Sloped bevel, light-catching crown, pointed lower pavilion.
        mat=rot_matrix(*rot)
        point=lambda x,f,z: P(*c)+mat@P(x*r[0],f*r[1],z*r[2])
        vs=[point(0,0,-1),point(0,0,1)]
        for z,rad in ((-.23,.87),(.28,1)):
            for i in range(n):
                a=tau*i/n+pi/2
                vs.append(point(cos(a)*rad,sin(a)*rad,z))
        m=self.b._bmesh(self.bone)
        verts=[m.verts.new(p) for p in vs]
        for i in range(n):
            u,v=i+2,(i+1)%n+2
            for face,slot in [((0,u,v),col),((u,v,v+n,u+n),col if i%2 else 'iris'),
                              ((1,u+n,v+n),'lilac' if i%2 else 'glowSeam')]:
                f=m.faces.new([verts[j] for j in face])
                f.material_index=self.b.slots.index(slot)
                f[m.faces.layers.float["jit"]]=1

    def torus(self,c,r,t,col,rot=(0,0,0),n=32,m=6):
        vs=[]
        fs=[]
        mat=rot_matrix(*rot)
        for i in range(n):
            a=tau*i/n
            for j in range(m):
                b=tau*(j+.5)/m
                q=r+t*cos(b)
                vs.append(P(*c)+mat@P(q*cos(a),q*sin(a),t*sin(b)))
                x=i*m+j
                y=i*m+(j+1)%m
                fs.append((x,y,(y+m)%(m*n),(x+m)%(m*n)))
        self.mesh(vs,fs,col)

    def star(self,c,r,col='glowEdge',wide=.82):
        x,f,z=c
        self.plate([(x+wide*r*cos(i*pi/4)*q,z+r*sin(i*pi/4)*q) for i,q in enumerate([1,.32]*4)],f,.032,col)

    def eye(self,x,f,z,r,rim,hot):
        s=1 if x>0 else -1
        for off,scale,col in ((0,1.18,rim),(.09,1,'ink'),(.14,.86,hot)):
            self.box((x,f+off*r,z),(.88*r*scale,.19*r,1.02*r*scale),col,.075*r)
        self.box((x-.055*r*s,f+.21*r,z+.055*r),(.58*r,.11*r,.7*r),'black',.045*r)
        self.box((x-.13*r,f+.286*r,z+.22*r),(.22*r,.065*r,.22*r),'glowStar',.012*r)
        self.box((x+.17*r,f+.277*r,z-.16*r),(.095*r,.04*r,.095*r),'ice',.006*r)

    def sections(self,rows,colors,n=12,k=.76):
        """Loft in changing planes. Each frame has two section vectors in authoring space."""
        bm=self.b._bmesh(self.bone)
        def poly(vertices,slot):
            face=bm.faces.new(vertices)
            face.material_index=self.b.slots.index(slot)
            face[bm.faces.layers.float['jit']]=1
        prev=None
        for i,(center,width,depth) in enumerate(rows):
            ring=[]
            for j in range(n):
                t=tau*(j+.5)/n
                p=P(*center)+P(*width)*power(cos(t),k)+P(*depth)*power(sin(t),k)
                ring.append(bm.verts.new(p))
            if prev:
                for j in range(n):
                    poly([prev[j-1],prev[j],ring[j],ring[j-1]],colors(i-1,j) if callable(colors) else colors)
            else:
                poly(ring,colors(0,0) if callable(colors) else colors)
            prev=ring
        poly(prev,colors(len(rows)-2,0) if callable(colors) else colors)

    def taper(self,points,col,n=8,k=.83,up=(0,0,1)):
        """Transport a continuous section down a bent horn, tail, or talon."""
        centers=[Vector(p[:3]) for p in points]
        frames=[]
        for i,(p,c) in enumerate(zip(points,centers)):
            axis=(centers[min(i+1,len(points)-1)]-centers[max(0,i-1)]).normalized()
            u=axis.cross(Vector(up)).normalized()
            v=u.cross(axis).normalized()
            frames.append((c,u*p[3],v*p[-1]))
        self.sections(frames,col,n,k)

    def inset_eye(self,x,f,z,w,h,turn,iris):
        """Low relief with the iris and highlights masked by the orbital rim."""
        s=1 if x>0 else -1
        def layer(u,v,d,size,col,bevel):
            t=radians(turn*s)
            self.box((x+u*cos(t)+d*sin(t),f-u*sin(t)+d*cos(t),z+v),
                     size,col,bevel,(0,0,turn*s))
        layer(0,0,-.055,(w+.107,.175,h+.102),'ink',.065)
        layer(0,0,.03,(w,.057,h),iris,.022)
        layer(-s*w*.066,h*.096,.062,(w*.765,.035,h*.785),'black',.015)
        layer(-w*.208,h*.272,.084,(w*.249,.024,h*.225),'glowStar',.009)
        layer(w*.159,-h*.107,.085,(w*.103,.021,h*.096),'ice',.008)
