"""Blender background authoring for the two local Oasis approval studies.
Coordinates in the export are Roblox Y-up, +Z toward the viewer.
Run blender -b -t 4 -P tools/Oasis/Eggs.py. JSON intermediates live in TEMP.
"""
import bpy, bmesh, json, tempfile, sys
from pathlib import Path
from math import sin, cos, pi, sqrt, exp
from mathutils import Vector as V

out = Path(tempfile.gettempdir())
bpy.ops.wm.read_factory_settings(use_empty=True)
gold = 'af460c ffa819 fff39c ffc337 fff8ad'
lagoon = '033576 0374b0 05e8cb 91fff1'
blue = '180e53 233490 1069d4 27ccff'
pink = 'af125e f62575 ff829d fff7d5'
pearl = '1481a1 48eadc f3fff7 ffe694'
groups = {}

def shade(palette,t):
    cs=[V(tuple(bytes.fromhex(c))) for c in palette.split()]
    u=min(.99999,max(0,t))*(len(cs)-1)
    return cs[int(u)].lerp(cs[int(u)+1],u%1)

def surface(rows,n,pos,color,group='Heart',loop=False):
    vs,fs,cs=groups.setdefault(group,([],[],[]))
    rings=[]
    for j in range(rows if loop else rows+1):
        t=j/rows
        count=1 if not loop and j in (0,rows) else n
        ring=[]
        for i in range(count):
            a=2*pi*i/n
            ring.append(len(vs))
            vs.append(pos(t,a))
            cs.append(color(t,a))
        rings.append(ring)
    for r,s in zip(rings,rings[1:]+([rings[0]] if loop else [])):
        for i in range(n):
            ids=(r[i%len(r)],r[(i+1)%len(r)],s[(i+1)%len(s)],s[i%len(s)])
            fs.append(list(dict.fromkeys(ids)))

def bead(p,r,pal,group='Heart',tilt=0,taper=0,n=10,k=6):
    def point(t,a):
        y=-cos(pi*t)
        b=sin(pi*t)*(1-taper*y)
        x,y,z=r[0]*b*sin(a),r[1]*y,r[2]*b*cos(a)
        return (p[0]+x*cos(tilt)-y*sin(tilt),p[1]+y*cos(tilt)+x*sin(tilt),p[2]+z)
    def color(t,a):
        return shade(pal,t+.07*sin(3*a)*sin(pi*t))
    surface(k,n,point,color,group)

def ribbon(path,width,thick,pal,group='Heart',steps=8,n=6):
    def frame(t):
        tangent=(V(path(min(1,t+.001)))-V(path(max(0,t-.001)))).normalized()
        across=V((0,0,1)).cross(tangent).normalized()
        return across,tangent.cross(across)
    def pos(t,a):
        x,z=frame(t)
        return V(path(t))+x*width(t)*cos(a)+z*thick*sin(a)*sin(pi*t)**.4
    surface(steps,n,pos,lambda t,a:shade(pal,.12+.53*t+.27*sin(a)+.11*cos(a)),group)

def band(y,r,w,pal,group='Heart',wave=0,freq=6):
    def pos(t,a):
        rad=r+w*cos(a)
        return (rad*sin(2*pi*t),y+w*sin(a)+wave*cos(freq*2*pi*t),rad*cos(2*pi*t))
    surface(28,6,pos,lambda t,a:shade(pal,.43+.39*sin(a)+.13*cos(12*pi*t)),group,True)

def shell(scarab):
    def pos(t,a):
        u=-cos(pi*t)
        r=2.06*sin(pi*t)*(1-.19*u)
        return (r*sin(a),3.71+2.55*u,r*cos(a))
    def paint(t,a):
        u=t+.037*sin(5*a+11*t)*sin(pi*t)+.019*cos(12*a-32*t)
        c=shade('1a0755 203888 1347c1 291882 722aba 25c7ed' if scarab else
                '002852 0369c9 09ded2 0077bc 08bfc7 9cfbe7',u)
        shine=exp(-((t-.665)**2*150+(cos(a)-.86)**2*70))
        return c.lerp(V((255,255,255)),.32*shine)
    surface(17,30,pos,paint)
    band(2.1,1.81,.092,gold,wave=.095)
    band(2.39,1.96,.053,gold,wave=.13)
    for i in range(10):
        a=2*pi*i/10
        bead((1.91*sin(a),2.29,1.91*cos(a)),(.115,.18,.115),gold,n=6,k=4)
    for i in range(2):
        band(5.52+i*.23,1.28-i*.2,.075 if i else .115,gold)
    for j in (-1,1):
        for i in range(3):
            a=j*(.86+.44*i)
            bead((1.77*sin(a),4.8,1.77*cos(a)),(.12,.22,.13),gold,n=6,k=4)

def oasis():
    shell(False)
    # Gold filigree follows both edges of a luminous pear-cut water stone.
    for s in (-1,1):
        path=lambda t:(s*1.04*sin(pi*t)**.84*(1.34-.72*t),2.42+3.09*t,1.84+.37*sin(pi*t)-.49*t*t)
        ribbon(path,lambda t:.13*sin(pi*t)**.33,.115,gold,steps=16)
        for k in range(2):
            def curl(t):
                a=.12+(1.72+k*.66)*t
                return (s*2.15*sin(a),2.58+.34*k+1.67*t+.23*sin(2*pi*t),2.12*cos(a))
            ribbon(curl,lambda t:(.16 if not k else .085)*sin(pi*t)**.5,.09,gold if not k else pearl)
        for i in range(3):
            bead((s*(1.26+.26*i),3.95+.39*i,1.68-i*.36),(.12,.16,.12),pearl,n=7,k=4)
    bead((0,3.8,2.1),(.89,1.28,.59),'03388d 0675ee 17fffd b5fffa',taper=.42,n=20,k=14)
    bead((-.39,3.94,2.62),(.107,.3,.06),'6efffb ffffff','Ice',-.37)
    bead((-.17,4.29,2.56),(.09,.1,.07),'c2ffff ffffff','Ice',n=7,k=4)
    # Keep the original crown stone. Its mount echoes the sandstone terraces.
    band(5.93,.77,.13,gold)
    band(6.11,.58,.09,lagoon)
    bead((0,6.48,0),(.39,.66,.39),lagoon,'Heart',taper=.23)
    # Pair of small prickly pears rooted in the outcrops, baked as one static mesh.
    def cactus(x,y,z,k,side):
        def pad(a,b,w,h,angle,paint):
            bead((x+side*a*k,y+b*k,z), (w*k,h*k,w*k*.76),paint,
                 'Cactus',tilt=angle*side,n=10,k=7)
            for dx,dy in ((-.28,.26),(.31,.04),(0,-.36)):
                u,v=w*dx,h*dy
                bead((x+side*(a+u*cos(angle)-v*sin(angle))*k,
                      y+(b+v*cos(angle)+u*sin(angle))*k,z+w*k*.71),
                     (.031*k,.043*k,.03*k),'ffcd44 fff8b9','Cactus',n=5,k=3)
        pad(0,.63,.39,.83,.08,'004b55 039f68 55dc40 bbff6b')
        pad(.45,1.22,.3,.56,-.56,'075c54 00aa76 78ef45')
        pad(-.26,1.68,.334,.68,.26,'0a654d 3fc039 cffa42')
        if k>.9:
            bead((x-.42*side*k,y+2.34*k,z),(.125,.185,.115),
                 'f78516 ffdf35 fff4ae','Cactus',-.2*side,n=8,k=5)
    cactus(-3.27,1.06,1.31,1.02,-1)
    cactus(3.21,.87,1.83,.63,1)
    bead((0,.48,0),(3.1,.38,3.1),'004584 007bdc 04eefc','Pad',n=24,k=6)
    band(.51,2.65,.11,lagoon,'Pad')
    band(.34,3.1,.063,pearl,'Pad')

def scarab():
    shell(True)
    # Solar disc, raised beetle, split enamel elytra and swept antennae.
    bead((0,6.45,.42),(.92,.92,.44),gold,n=20,k=12)
    bead((0,6.45,.65),(.76,.76,.37),'fc3908 ff7621 ffdf36 fff78b','Ice',n=16,k=10)
    bead((0,4.53,1.94),(1.05,.74,.5),gold)
    bead((0,4.58,2.03),(.92,.56,.52),lagoon)
    bead((0,3.42,2.12),(1.18,1.18,.49),gold,n=16,k=10)
    for s in (-1,1):
        bead((s*.52,3.4,2.38),(.54,1.02,.32),lagoon,tilt=-s*.18,n=12,k=10)
        bead((s*.48,4.7,2.5),(.145,.116,.08),'ffa916 ffff94','Ice',n=7,k=4)
        ribbon(lambda t:(s*(.55+1.01*sin(pi*t*.84)),4.77+1.97*t,1.88-1.42*t),
               lambda t:.18*sin(pi*t)**.45,.16,gold)
        bead((s*.52,3.8,2.69),(.072,.24,.046),pearl,'Heart',tilt=-s*.18,n=7,k=4)
        for i in range(3):
            ribbon(lambda t:(s*(.75+1.19*t),3.89-.46*i+.36*sin(t*pi)-i*t*.26,2.21-1.2*t*t),
                   lambda t:.105*sin(pi*t)**.4,.11,gold,steps=7,n=6)
        # One rigid wing per side. Gold edges wrap nested enamel blades.
        g='East' if s==1 else 'West'
        for i in range(6):
            def blade(t):
                return (s*(1.29+(3.58-.31*i)*t),4.32-.21*i+(.56-.48*i)*t+1.31*t*t,1.07-.76*t-.09*i)
            ribbon(blade,lambda t:.44*sin(pi*t)**.59,.18,gold,g)
            def inlay(t):
                x,y,z=blade(.09+.82*t)
                return (x,y+.018,z+.143)
            ribbon(inlay,lambda t:.275*sin(pi*t)**.59,.126,(lagoon,blue,lagoon,blue,pink,blue)[i],g,6,6)
        bead((s*1.76,4.13,1.22),(.64,.64,.34),gold,g)
        bead((s*1.76,4.13,1.42),(.42,.42,.3),pink,g)
    # Gilded sandstone dais and inlaid turquoise collar.
    bead((0,.82,0),(2.65,.75,2.65),blue,'Pad',n=22,k=6)
    for y,r,w,pal in [(.5,2.87,.31,gold),(.93,2.53,.32,blue),(1.26,2.32,.19,gold),(1.51,2.04,.18,lagoon)]:
        band(y,r,w,pal,'Pad')
    for i in range(12):
        a=2*pi*i/12
        bead((2.72*sin(a),.94,2.72*cos(a)),(.19,.28,.19),lagoon,'Pad',n=6,k=4)

def export(name):
    result={}
    for group,(vertices,faces,colors) in groups.items():
        mesh=bpy.data.meshes.new(name+group)
        mesh.from_pydata(vertices,[],faces)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        assert min(f.calc_area() for f in bm.faces)>1e-8
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        data=[]
        for v,c in zip(mesh.vertices,colors):
            data += [round(x*1000) for x in v.co]+[round(x*1000) for x in v.normal]+[round(x) for x in c]
        result[group]=[data,[i+1 for f in mesh.polygons for i in f.vertices]]
    print(name,sum(len(x[1])//3 for x in result.values()),"triangles")
    (out/(name+'Study.json')).write_text(json.dumps(result,separators=(',',':')))

for key,make in (("Oasis",oasis),("Scarab",scarab)):
    if "--" not in sys.argv or key in sys.argv:
        groups.clear()
        make()
        export(key)



