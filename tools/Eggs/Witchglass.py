"""Run from the project root with Blender -b -P tools/Eggs/Witchglass.py."""
import sys, random
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tools/Oasis'))
from Eggs import surface, bead, shade, band, export, groups, V, pi, sin, cos, exp

rng=random.Random(904)
stone='170f16 43272b 78534a b38d76'
rim='260b10 7a201e be5534 ffc58a'
flesh='10050a 470710 9f0c1a e02a28 ff8665'
ink='19042c 410965 8016ad c15afb'
def shell(t,a,offset=0):
    y=-cos(pi*t)
    r=2.12*sin(pi*t)*(1-.18*y)+offset
    return (r*sin(a),3.83+2.94*y,r*cos(a))

def paint(t,a):
    x,y,z=shell(t,a)
    w=sin(4*x-2*y+sin(5*y))+cos(7*x+y*4)+.48*sin(10*y-7*x)
    cloud=exp(-.79*(x-.69*sin(1.7*y)+w*.18)**2-.22*(y-3.98)**2)
    light=(.23+.72*cloud+.1*w+rng.uniform(-.12,.12))*(.58+.42*max(0,cos(a)))
    return shade('100510 28091b 4a0b27 730d33 941038 b82349 d54058 f78a84',light)
surface(27,38,shell,paint)
def tube(points,r,pal,group='Pad',steps=22,n=7,cups=0):
    pts=list(map(V,points))
    def path(t):
        a=pts[:]
        while len(a)>1:a=[u.lerp(v,t) for u,v in zip(a,a[1:])]
        return a[0]
    def normal(t):
        d=(path(min(t+.001,1))-path(max(t-.001,0))).normalized()
        side=V((0,0,1)).cross(d).normalized()
        return side,d.cross(side)
    def radius(t):return r*(1-t**1.8)**.82*min(1,t*steps)
    def pos(t,a):
        x,z=normal(t)
        return path(t)+radius(t)*(x*cos(a)+z*sin(a))
    surface(steps,n,pos,lambda t,a:shade(pal,.4+.24*sin(a)+.11*sin(t*34+a*3)+.19*t),group)
    for i in range(cups):
        t=.19+i*.64/cups
        x,z=normal(t)
        p=path(t)+radius(t)*(z*.89+x*.24)
        q=radius(t)*.32
        bead(p,(q,q,.52*q),flesh,group,n=4,k=2)
        bead(p+V((0,0,.39*q)),(.6*q,.6*q,.29*q),'100305 650610',group,n=4,k=2)

# Stepped basalt dais, inlaid spiral frieze.
profile=[(0,.01),(3.36,.01),(3.6,.12),(3.6,.29),(3.38,.36),(3.32,.9),(3.53,.99),(3.53,1.18),(3.32,1.31),(0,1.31)]
def pedestal(t,a):
    r,y=profile[round(t*9)]
    return (r*sin(a),y,r*cos(a))
surface(9,40,pedestal,lambda t,a:shade(stone,.36+.22*cos(17*a)+.3*t),'Mossy')
for y,r in [(.33,3.43),(.91,3.41),(1.2,3.46)]:band(y,r,.064,rim,'Mossy')
for i in range(18):
    def scroll(t,a):
        turn=t*2.7*pi
        theta=i*pi/9+.087*t*cos(turn)
        r=3.36+.043*cos(a)
        return r*sin(theta),.625+.235*t*sin(turn)+.043*sin(a),r*cos(theta)
    surface(9,4,scroll,lambda t,a:shade(rim,.52+.31*sin(a)),'Mossy')
band(1.31,2.88,.17,ink,'Pad',.078)
for s in (-1,1):
    arms=iter(range(1,6) if s<0 else range(6,11))
    def arm(path,r,cups=0):
        tube([(s*x,y,z) for x,y,z in path],r,flesh,'Tendril'+str(next(arms)),steps=20,n=7,cups=cups)
    arm([(1.3,1.18,-1),(1.85,3.6,-1.7),(4.5,4.55,-1.9),(3.92,7.77,-1.1),(1.6,6.1,-.82),(2.24,7.27,-.55)] if s==1 else
        [(1.2,1.15,-1),(3.45,3.2,-1),(1.44,6,-1.67),(3.4,7.6,-1),(3,5.92,-.65)],.46,8)
    arm([(1.4,1.18,.19),(3.55,1.46,.86),(5.4,2.8,.17),(3.71,5.6,-.26),(2.09,3.43,.2)],.43,6)
    arm([(1,1.19,2.6),(1.86,2.5,3.55),(2.82,-.37,3.52),(.91,-.06,3.81),(1.47,.85,3.8)],.31,4)
    arm([(1.64,1.19,-1.27),(3.12,2.26,-3),(4.45,4.5,-1.84),(2.25,4.05,-2.62)],.39)
    arm([(1.27,1.21,-1.61),(2.24,1.92,-3.93),(2.45,.31,-3.44),(1.3,.22,-3.57)],.31)
tube([(.62,1.21,2.15),(2.82,1.58,2.29),(2.24,4.06,2.45),(.85,3.14,2.32)],.32,flesh,'Tendril11',20,7,8)
# One rotating globe and a hollow lid, instanced on both faces by CursedEggs.
angles=[0,.09,.19,.23,.33,.46,.54,.58,.63,.83,1.12,1.55,2.1,2.65,pi]
def globe(t,a):
    i=round(t*14)
    b=angles[i]
    if i in (1,2,3): b*=.48+.52*sin(a)**2
    return (.94*sin(b)*cos(a),.94*sin(b)*sin(a),.94*cos(b))
def pigment(t,a):
    i=round(t*14)
    if i in (3,4,5,6):
        return shade('120412 270712 651322 a42923',.43+.28*sin(17*a)+.17*cos(9*a+3*t)+(.2 if i==3 else 0))
    if i<3: return shade('ff6652 ff0616 d0000e',i/2)
    return shade('4a1520 fff6ed ffffff fffaf4 f6e5e2 c58384 7b373c 632325',(i-7)/7)
surface(14,32,globe,pigment,'Globe')
# Capillaries follow the cornea so the fine forks travel with the gaze.
def vein(a,b,end,drift,width):
    def point(t,phi):
        angle=a+drift*t+.035*sin(11*t+a*5)+.016*sin(19*t)
        p=b+(end-b)*t
        w=width*sin(pi*t)**.52
        angle+=w*cos(phi)
        r=.936+w*sin(phi)
        return (r*sin(p)*cos(angle),r*sin(p)*sin(angle),r*cos(p))
    surface(8,4,point,lambda t,a:shade('940922 dc263a f27578',t),'Globe')
for a in (-.38,.05,.47,pi-.39,pi+.08,pi+.5):
    vein(a,1.35,.69,.16,.017)
    vein(a+.07,1.03,.78,-.13,.011)
for x,y,z,r in [(-.175,.213,.901,.069),(-.068,.268,.903,.029)]:
    bead((x,y,z),(r,r*.83,r*.44),'ffb77d ffffff ffffff','Globe',n=8,k=4)
def lid(t,a):
    i=round(t*12)
    b=min(i,12-i)*pi/12
    r=1.008 if i<=6 else .968
    return (r*sin(b)*sin(a),r*cos(b),r*sin(b)*cos(a))
surface(12,24,lid,lambda t,a:shade('180408 6d0710 360409 120107 b6351d 150208',min(1,t*1.72+.038*cos(7*a))),'Lid')
export('Witchglass')

# Pale shell and recessed, curved mouth. The runtime shares Witchglass's eye and dais.
groups.clear()
from math import sqrt
def bone(t,a):
    return shade('5a444e b3a49c eee5d8 fff8ec',.24+.55*t+.09*cos(a)+rng.uniform(-.035,.035))
surface(30,40,shell,bone)
def front(x,y,lift=0):
    v=(y-3.83)/2.94
    return (x,y,sqrt(max(.01,4.4944*(1-v*v)*(1-.18*v)**2-x*x))+lift)
def lip(a,r=1,h=0):
    x=1.44*r*cos(a)
    y=3.24+r*(1.07*sin(a)+.082*cos(2*a)+.028*sin(5*a))
    return front(x,y,h)
# The outer scar and inner vermilion rim follow the egg, including at the corners.
def mouth(t,a):
    r=[0,.24,.53,.76,.89,.95,1,1.05,1.13,1.17,0][round(t*10)]
    h=[.036,.04,.05,.077,.105,.18,.2,.128,.045,-.06,-.55][round(t*10)]
    return lip(a,r,h)
tones='08050c 100710 190a13 220c17 380912 87071a b52224 540410 190810 230e14 100608'
surface(10,48,mouth,lambda t,a:shade(tones,t),'Mouth')
for sign in (-1,1):
    for i in range(19):
        a=sign*(.26+2.62*i/18)
        if sign<0 and 5<i<13: continue
        x,y,z=lip(a,.89,.14)
        length=rng.uniform(.19,.34)+(.22 if i in (3,8,11,15) else 0)
        tube([(x,y,z),(x*.94,y-sign*length*.55,z+.12),(x*.91,y-sign*length,z+.15)],.088,'8c6055 d8c3a5 ffffee ffffff','UpperFangs' if sign>0 else 'LowerFangs',6,6)
# Overlapping rounded sections turn around the previous joint, with a central groove.
for j in range(3):
    def tongue(t,a):
        u=(j+t)/3
        cap=min(1,(min(t,1-t)*5)**.5)
        w=(.42-.21*u)*cap
        h=(.175-.074*u)*cap
        return (w*sin(a),2.72+h*(cos(a)-.22*max(0,cos(a))**18),2.19+j*.83+1.08*t)
    surface(12,16,tongue,lambda t,a:shade('50061a 990923 d92842 ff7381',.46+.33*cos(a)-.39*max(0,cos(a))**24+.07*sin(8*t)),'Tongue'+str(j+1))

# Bloodshot socket with broken porcelain branching away from both wounds.
def socket(t,a):
    r=[0,.54,.67,.73,.81,.87,0][round(t*6)]
    return front(r*cos(a),5.24+r*sin(a)*.93,[.02,.09,.16,.09,.037,-.07,-.6][round(t*6)])
surface(6,32,socket,lambda t,a:shade('16060b 400214 b21a1b 450814 230c14 502320 0e0406',t))
for eye in (False,True):
    for i in range(20):
        a=i*pi/10+.08
        x,y,_=front(.78*cos(a),5.24+.7*sin(a)) if eye else lip(a,1.09)
        dx,dy=cos(a),sin(a)
        def fissure(t,b):
            u=t*length
            w=.026*sin(pi*t)**.6
            d=.036*sin(13*t+i)+w*sin(b)
            return front(x+dx*u-dy*d,y+dy*u+dx*d,.014+w*cos(b))
        length=rng.uniform(.19,.64)
        if abs(x+dx*length)>1.86 or y+dy*length>6.36: continue
        surface(9,4,fissure,lambda t,a:shade('200914 590919 a83c3b',t))
# Obsidian shards, with angular garnet facets and narrow glowing seams.
for i in range(25):
    a=2*pi*i/25
    r=rng.uniform(2.42,3.18)
    h=(.46+2.85*abs(sin(a))**2+1.6*max(0,-cos(a)))*rng.uniform(.62,1.26)
    width=rng.uniform(.31,.59)
    def shard(t,b):
        w=width*[0,.83,1,.76,0][round(t*4)]
        u=r+.29*h*t
        return (u*sin(a)+w*sin(b),1.04+h*[0,.08,.32,.72,1][round(t*4)],u*cos(a)+w*cos(b))
    surface(4,5,shard,lambda t,b:shade('10081b 210b26 480a2c 990a35 ff3251 ffaa91',t*.81+.18*cos(b*2+i)),'Shard')
    bead(shard(.75,0),(.055,.16,.055),'81051d ff163a ff8786','Ice',n=4,k=2)
export('Maw')

