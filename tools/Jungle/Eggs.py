"""Jungle review meshes. Run Blender in background from the project root."""
import runpy
from pathlib import Path
import sys
sys.argv.append("--")
globals().update(runpy.run_path(str(Path("tools/Oasis/Eggs.py"))))
jade="02364e 00887a 06d498 bfff72"
lime="005947 00a448 99ed22 fff377"
wood="421534 843621 cb6827 ffbb51"
stone="102039 203254 376274 73a09b bdd497"
mint="00a354 33ff58 caff65"

def vine(points,w,pal,group="Heart"):
    pts=list(map(V,points))
    def path(t):
        x=t*(len(pts)-1)
        i=min(len(pts)-2,int(x))
        u=x-i
        a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))
    ribbon(path,lambda t:w*(1-.64*t)*sin(pi*t)**.28,w*.78,pal,group,len(pts)*3,7)

def leaf(p,angle,length,w,pal,group="Heart"):
    x,y,z=p
    def path(t):
        return (x+length*t*sin(angle),y+length*t*cos(angle)+.18*sin(pi*t),z+.21*sin(pi*t)+.18*t)
    ribbon(path,lambda t:w*sin(pi*t)**.75,.115,pal,group,7,6)

def ivy(x,y,z,s,h):
    def stem(t):
        return (x+s*(.28*sin(6*t)-.19*t),y-h*t,z+.2*sin(t*pi))
    ribbon(stem,lambda t:.085*sin(pi*t)**.4,.076,jade,"Ivy",13,6)
    for i in range(7):
        a,b,c=stem(i/7)
        leaf((a,b,c),s*(2.18 if i%2 else -2.35),.66-.04*i,.23-.014*i,lime if i%3 else jade,"Ivy")

def ancient():
    def rad(y):
        u=(y-3.86)/2.69
        return 2.19*sqrt(max(0,1-u*u))*(1-.18*u)
    def shell(t,a):
        y=3.86-2.69*cos(pi*t)
        r=rad(y)
        return (r*sin(a),y,r*cos(a))
    surface(20,32,shell,lambda t,a:shade(stone,t+.04*cos(8*a+6*t)))
    for y,h in [(2.25,.17),(2.5,.065),(5.38,.14),(5.6,.09),(6.13,.14)]:
        band(y,rad(y),h,wood if h>.1 else gold,wave=.045,freq=8)
    def mark(path,w,pal,extra):
        for (x,y),(xx,yy) in zip(path,path[1:]):
            def line(t):
                X,Y=x+(xx-x)*t,y+(yy-y)*t
                return X,Y,sqrt(rad(Y)**2-X**2)+extra
            ribbon(line,lambda t:w*min(1,sin(t*pi)*4)**.33,w*.55,pal,steps=6)
    for s in (-1,1):
        for path in [[(0,5.25),(1.06,4.14),(0,3.04)],[(1.55,4.88),(1.3,4.72),(1.58,4.27),(1.55,3.62),(1.24,3.28)],[(0,4.61),(.4,4.15),(0,3.7)],[(.65,3.26),(.31,2.88),(.31,2.56)]]:
            p=[(x*s,y) for x,y in path]
            mark(p,.18,"021229 112238",.037)
            mark(p,.095,mint,.145)
        vine([(s*.2,1.56,1),(s*1.6,2.32,1.6),(s*2.15,3.4,.93),(s*1.94,4.7,.67),(s*.8,5.76,1.26),(s*.1,6.43,.42)],.29,wood)
        vine([(s*1.33,5.7,1),(s*1.89,5,1.1),(s*2.21,4.4,.68),(s*2.08,3.68,1.06),(s*1.8,3.3,1.56)],.105,lime)
        ivy(s*3.79,4.52 if s==1 else 5.44,-.13,s,2.38)
        vine([(s*.52,.24,4.17),(s*.9,.84,3.8),(s*1.77,1.2,3.04),(s*2.15,1.1,2.63),(s*2.65,.5,2.9)],.18,lime,"Mossy")
        for i in range(3):
            leaf((s*1.25,.78,3.55),s*(.4+i*.52),.76,.23,jade if i==1 else lime,"Mossy")
        for i in range(3):
            leaf((s*(.44+i*.35),5.98-i*.22,1.15),s*(1.55+.33*i),.91,.27,lime if i%2 else jade)
        for i in range(4):
            leaf((s*2.65,.91,1.69),s*(i*.52-.52),1.75-i*.18,.36,lime if i%2 else jade,"Lotus")
        vine([(s*.16,.18,4.29),(s*1.32,.68,3.69),(s*2.25,1.29,2.84),(s*2.47,2,.95),(s*2.03,3,.54)],.4,wood,"Mossy")
        vine([(s*4.62,.08,1.89),(s*3.58,.81,2.03),(s*3,1.07,2.36),(s*2.19,1.47,2.13)],.28,wood,"Mossy")
    bead((0,.63,0),(2.93,.62,2.98),"0b463e 267d42 9cde29","Mossy",n=18)
    for a in [-1.25,-.55,.18,.89]:
        leaf((0,6.14,0),a,1.08,.32,lime if a>0 else jade)
    bead((0,4.15,2.25),(.18,.26,.13),mint,"Ice")

def fern():
    def shell(t,a):
        u=-cos(pi*t)
        r=1.89*sin(pi*t)*(1-.18*u)
        return (r*sin(a),3.7+2.42*u,.76+r*cos(a))
    surface(18,30,shell,lambda t,a:shade("083b54 006956 16c77e 6de54f fff993",t+.052*sin(6*a+10*t)))
    for i in range(9):
        a=i*pi*2/9
        def pos(t,b):
            y=2.28+sin(pi*t)*.35+t*(2.61+.28*cos(a*3))
            u=(y-3.7)/2.42
            r=1.89*sqrt(1-u*u)*(1-.18*u)+.08+.18*cos(b)*sin(pi*t)
            q=a+.355*sin(b)*sin(pi*t)**.7+.23*t
            return r*sin(q),y,.76+r*cos(q)
        surface(10,8,pos,lambda t,b:shade(jade if i%2 else lime,.13+.74*t+.115*cos(b)))
    for s in [-1,1]:
        ivy(-3.55 if s==-1 else 3.64,4.43 if s==-1 else 3.29,.7,s,2.21 if s==-1 else 1.77)
        vine([(0,3.11,2.91),(s*.91,4.23,2.61),(s*.72,4.85,2.52),(s*.37,4.93,2.58),(0,4.61,2.73)],.14,gold)
        bead((s*.28,4.12,2.86),(.43,.75,.25),pink,tilt=-s*.55,taper=-.24,n=14,k=9)
        leaf((0,5.84,.7),s*1.07,.92,.28,jade)
    leaf((0,5.78,.66),-.25,.96,.29,lime)
    bead((-.39,4.48,3.09),(.092,.15,.046),"ffcfab ffffff",tilt=-.45,n=8,k=4)

for name,fn in [("Fern",fern),("Ancient",ancient)]:
    groups.clear()
    fn()
    export(name)
