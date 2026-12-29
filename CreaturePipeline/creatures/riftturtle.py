from generators.rift import Art, SIDES, FAMILY, STYLE, PALETTE as BASE, spec
from math import sin, cos, pi, tau

NAME='RiftTurtle'
PALETTE=dict(BASE,teal='267fa4',blue='194a74',aqua='65cfdb',shell='422169',toe='9bf6f7',pool='40108b')
PIVOTS,MOTION,FX=spec(2,(0,0,1.05),(0,1.18,1.18),Jaw=(0,1.53,1.16),Halo=(0,-.52,2.7),
                      Paw_L=(1.34,.9,.82),Heel_L=(1.32,-1.15,.84))

def build(b):
    a=Art(b)
    a.puff((0,0,.91),(1.72,1.87,.88),'blue')
    a.puff((0,.09,.69),(1.59,1.81,.59),'aqua')
    a.puff((0,-.34,1.46),(1.76,1.7,.926),'shadow',.72)
    for i in range(10):
        t=tau*i/10
        a.box((1.73*sin(t),1.73*cos(t)-.34,1.32),(1.06,.57,.67),'shell',.135,(0,0,t*360/tau))
        a.box((1.45*sin(t),1.45*cos(t)-.34,1.946),(.89,.68,.77),'violet',.14,(-32,0,t*360/tau))
    a.pin((0,-1.57,.79),(0,-2.61,.62),.44,'teal')
    for s,k in SIDES:
        for leg,f in [('Paw',.92),('Heel',-1.09)]:
            x=s*(1.46 if f>0 else 1.57)
            a.bone=leg+k
            a.loft([(x,f,.068,.59,.63),(x,f,.4,.62,.65),(x*.95,f,.96,.54,.56),(x*.87,f,1.15,.41,.42)],'blue',8,.55)
            for i in (-1,0,1):
                a.box((x+.355*i,f+.6-.14*i*i,.188),(.336,.52,.375),'toe' if i==0 else 'aqua',.07,(0,0,13*i))
    a.bone='Head'
    a.puff((0,1.59,1.397),(1.48,.88,.79),'teal',.61)
    a.plate([(-.976,1.67),(-.83,1.24),(-.57,1.03),(0,.96),(.57,1.03),(.83,1.24),(.976,1.67)],2.451,.16,'black',.069)
    a.puff((0,2.487,1.251),(.624,.081,.217),'blush',.82)
    for s,k in SIDES:
        a.puff((s*.827,1.965,2.135),(.59,.53,.64),'teal',.56)
        a.eye(s*.835,2.416,2.189,.818,'blue','glowEdge')
        a.pin((s*.245,2.409,1.867),(s*.275,2.40,1.963),.04,'ink',.026)
        for t,col in ((.296,'glowEdge'),(.134,'indigo')):
            a.box((1.239*s,2.225+(0 if t>.2 else .068),1.51),(t,.09,t),col,.018,(0,45,s*39))
    a.bone='Jaw'
    a.loft([(0,1.841,.678,.6,.33),(0,1.96,.81,1.03,.47),(0,1.994,1.08,1.18,.613)],'aqua',12,.63)
    for s,k in SIDES:
        a.pin((s*.922,2.293,.97),(s*1.019,2.375,1.48),.19,'aqua',.07)
    a.bone='Body'
    # Scalloped shell keystone and a recessed spinning double spiral.
    c=(0,-.52,2.7)
    a.torus(c,1.33,.312,'shadow',(90,0,0),32,8)
    a.torus(c,1.105,.093,'glowDeep',(90,0,0))
    a.pin((0,-.68,2.7),(0,-.42,2.7),1.154,'glowDeep',1.154,32)
    for i in range(12):
        t=tau*i/12
        a.box((1.46*sin(t),-.52,2.7+1.46*cos(t)),(.719,.705,.542),'violet' if i%2 else 'indigo',.09,(0,i*30,0))
        if i%2==0:
            for j in (-1,1):
                pts=[((1.46+y)*sin(t)+x*cos(t),-.52+.369*j,2.7+(1.46+y)*cos(t)-x*sin(t))
                     for x,y in [(.15,-.12),(-.15,-.12),(-.15,.12),(.15,.12),(.15,.01),(0,.01)]]
                a.stroke(pts,.04,'glowEdge',4)
    a.bone='Halo'
    for j in (-1,1):
        for i in range(2):
            last=None
            for n in range(31):
                r=.06+n*.032
                t=n*.205+pi*i
                pt=(r*sin(t),-.55+j*(.16+r*.106),2.7+r*cos(t))
                if last:
                    a.pin(last,pt,.035+n*.002,'glowSeam' if n<24 else 'iris',.038+n*.002,5)
                last=pt
        a.star((0,-.55+j*.22,2.7),.192,'glowStar')
