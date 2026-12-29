"""Native Blender sculpt cages. The local artwork is X lateral, F forward, Z up."""
import bpy, bmesh, sys, os, math, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, radians, atan2
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
folder=Path(__file__).resolve().parents[1]
repo=folder.parents[1]
tmp=Path(tempfile.gettempdir())/'rift_master'
asset=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.render.fps=30
scene.unit_settings.system='NONE'
swatches=dict(void='0c061d',ink='180f2d',obsidian='2b1944',coat='392355',mane='4b306d',
 dusk='5f4182',ridge='8964b9',purple='6527a9',violet='8632ce',iris='ac54ea',lilac='cc8bff',
 snow='f7e1ff',milk='e6befa',mouth='591639',pink='fc629a',glowGold='ffa330',glowRose='f281ff',
 glowPulse='c733f5',glowLilac='ba73ff',glowIce='fff1ff',glowRim='7622ce',glowCore='de4aff')
def rgb(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def point(p):return V((p[0],-p[1],p[2]))
def power(x,q):return math.copysign(abs(x)**q,x)
def mirrored(p,s):return (s*p[0],*p[1:])
def material(name):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb(swatches[name]),1)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    surface=nodes.get('Principled BSDF')
    tex=nodes.new('ShaderNodeVertexColor')
    tex.layer_name='Col'
    m.node_tree.links.new(tex.outputs['Color'],surface.inputs['Base Color'])
    surface.inputs['Roughness'].default_value=.57
    if name.startswith('glow'):
        m.node_tree.links.new(tex.outputs['Color'],surface.inputs['Emission Color'])
        surface.inputs['Emission Strength'].default_value=1.5
    return m

bones={'Root':(None,(0,0,0))}
pieces=[]
def joint(name,pivot,parent='Body'):
    bones[name]=(parent,pivot)
    return name

# Polygon cages retain their individual names and material regions in the master.
def polygon(name,bone,verts,faces,paint,bevel=0,sub=0):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([point(p) for p in verts],[],faces)
    mesh.update()
    assert bone in bones,bone
    ob=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(ob)
    pieces.append((ob,bone))
    colors=paint if isinstance(paint,list) else [paint]*len(faces)
    used=list(dict.fromkeys(colors))
    for k in used:mesh.materials.append(material(k))
    for poly,slot in zip(mesh.polygons,colors):poly.material_index=used.index(slot)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),name
    bm.to_mesh(mesh)
    bm.free()
    if bevel:
        m=ob.modifiers.new('Cut bevel','BEVEL')
        m.width=bevel
        m.segments=1
        m.angle_limit=radians(33)
        m.harden_normals=True
    if sub:
        m=ob.modifiers.new('Contour','SUBSURF')
        m.levels=m.render_levels=sub
    if bevel or sub:
        bpy.context.view_layer.objects.active=ob
        for mod in list(ob.modifiers):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    if bevel:
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0007)
        bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001)
        bm.to_mesh(mesh)
        bm.free()
    mesh.update()
    return ob

def bridge(name,bone,rings,paint,**kw):
    n=len(rings[0])
    faces=[]
    colors=[]
    for i in range(len(rings)-1):
        for j in range(n):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
            colors.append(paint(i,j) if callable(paint) else paint)
    faces+=[tuple(range(n)),tuple(range((len(rings)-1)*n,len(rings)*n))]
    return polygon(name,bone,[v for row in rings for v in row],faces,colors+[colors[0],colors[-1]],**kw)

def cage(name,bone,rows,paint,n=10,square=.71,axis='z',**kw):
    sections=[]
    for x,f,z,w,d,*bank in rows:
        t=radians(bank[0]) if bank else 0
        row=[]
        for j in range(n):
            a=tau*(j+.5)/n
            u=w*power(cos(a),square)
            v=d*power(sin(a),square)
            row.append({'z':(x+u,f+v*cos(t),z+v*sin(t)),
                        'f':(x+u,f-v*sin(t),z+v*cos(t)),
                        'x':(x-u*sin(t),f+u*cos(t),z+v)}[axis])
        sections.append(row)
    return bridge(name,bone,sections,paint,**kw)

def sweep(name,bone,rows,paint,n=7,up=(0,0,1),**kw):
    path=[V(p[:3]) for p in rows]
    sections=[]
    side=None
    for i,(p,key) in enumerate(zip(path,rows)):
        tangent=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
        if side is None:
            side=tangent.cross(V(up))
            if side.length<.05:side=tangent.cross(V((1,0,0)))
        side=(side-tangent*side.dot(tangent)).normalized()
        normal=side.cross(tangent)
        sections.append([p+key[3]*cos(tau*j/n)*side+key[-1]*sin(tau*j/n)*normal for j in range(n)])
    return bridge(name,bone,sections,paint,**kw)

def plate(name,bone,outline,f,depth,col,bevel=0):
    row=[(x,f+(df[0] if df else 0),z) for x,z,*df in outline]
    return bridge(name,bone,[[(x,y-depth,z) for x,y,z in row],row],col,bevel=bevel)

def stone(name,bone,c,w,d,h,colors=('purple','iris','glowPulse','lilac'),lean=0):
    x,f,z=c
    rings=[]
    for level,size in [(-1,.035),(-.17,.943),(.24,1),(1,.032)]:
        rings.append([(x+w*size*cos(pi/2+j*tau/5)+level*lean,f+size*d*sin(pi/2+j*tau/5),z+h*level) for j in range(5)])
    return bridge(name,bone,rings,lambda i,j:colors[(i+(j%2))%len(colors)])

def halo(name,bone,c,r,t,col,angle=0,n=32):
    # Torus in the horizontal plane with tilt around the lateral axis.
    v=[];faces=[]
    for i in range(n):
        for j in range(6):
            a=i*tau/n;b=j*tau/6
            w=r+t*cos(b); y=w*sin(a);z=t*sin(b)
            v.append((c[0]+w*cos(a),c[1]+y*cos(angle)-z*sin(angle),c[2]+y*sin(angle)+z*cos(angle)))
            k=i*6+j;l=i*6+(j+1)%6
            faces.append((k,l,(l+6)%(n*6),(k+6)%(n*6)))
    return polygon(name,bone,v,faces,col)

def star(name,bone,c,r):
    return plate(name,bone,[(c[0]+.84*r*k*cos(i*pi/4),c[2]+r*k*sin(i*pi/4))
                 for i,k in enumerate([1,.304]*4)],c[1],.052,'glowRose')

def face_depth(ob):
    tree=BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
    def cast(x,z):
        hit=tree.ray_cast(V((x,-50,z)),V((0,1,0)))[0]
        if hit is None:raise ValueError((ob.name,x,z))
        return -hit.y
    return cast

def eyes(ob,bone,x,z,w,h,col):
    # Each pupil and catchlight conforms to the orbital surface by raycasting.
    cast=face_depth(ob)
    for s,k in sides:
        for i,(dx,dz,sw,sh,paint) in enumerate([(0,0,1.19,1.15,'ink'),(0,0,1,1,col),
                (-s*.071,.099,.777,.794,'void'),(-.174,.244,.234,.228,'glowIce'),(.172,-.138,.118,.098,'snow')]):
            row=[]
            lift=.026+.008*i if asset=='RiftLeviathan' else 0
            for j in range(12):
                a=tau*(j+.5)/12
                u=x*s+w*(dx+sw*.514*power(cos(a),.31))
                v=z+h*(dz+sh*.514*power(sin(a),.31))
                row.append((u,cast(u,v)+lift+.021+i*.019,v))
            u=x*s+w*dx;v=z+h*dz
            verts=row+[(a,b-.053,c) for a,b,c in row]+[(u,cast(u,v)+lift+.031+i*.019,v),(u,cast(u,v)-.029+i*.019,v)]
            faces=[]
            for j in range(12):
                l=(j+1)%12
                faces.extend([(j,l,24),(12+j,12+l,25),(j,l,l+12,j+12)])
            polygon('Eye '+k+' '+paint,bone,verts,faces,paint)

sides=((1,'_L'),(-1,'_R'))
def run(name):
    path=folder/'build'/name
    exec(compile(path.read_text(encoding='utf-8'),str(path),'exec'),globals())

run(asset+'.py')
run('02_motion.py')
run('03_export.py')
