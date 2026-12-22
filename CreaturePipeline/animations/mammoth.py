from animations.library import Pose
from math import sin,cos,pi,exp

def cycle(name,duration):
    run=name=='Run'
    walk=name in ('Run','Walk')
    def fn(t):
        u=t/duration
        a=2*pi*u
        wind=exp(-((u-.24)/.16)**2) if name=='Attack' else 0
        hit=exp(-((u-.51)/.135)**2) if name=='Attack' else 0
        roar=sin(pi*u)**2 if name=='Alert' else 0
        p=Pose()
        bob=(.22 if run else .1)*sin(2*a) if walk else .105*sin(a)
        drive=.76*hit-.34*wind
        p.add('Hips',loc=(0,drive,bob-.28*hit))
        p.add('Chest',loc=(0,0,.07*cos(a)))
        p.add('Head',pitch=2*sin(a+.5)+13*roar+8*wind-16*hit,yaw=2.7*sin(a),loc=(0,.32*hit,.12*cos(a)))
        for j,s in enumerate(('L','R')):
            p.add('Ear_'+s,yaw=(1-2*j)*(7*sin(a-.55)+21*roar-12*hit))
            for front in (True,False):
                top,mid,foot=[x+'_'+s for x in (('Shoulder','Elbow','Palm') if front else ('Thigh','Shin','Foot'))]
                phase=a+j*pi+(0 if front else (pi*.89 if run else pi*.58))
                stride=(1.68 if run else 1.08)*cos(phase) if walk else 0
                lift=(1.0 if run else .64)*max(0,-sin(phase))**2 if walk else 0
                if front and j==0: lift+=.85*wind+.52*roar
                down=-bob+.28*hit-(.07*cos(a) if front else 0)
                p.add(top,loc=(0,(stride-drive)*.24,(down+lift)*.25))
                p.add(mid,loc=(0,(stride-drive)*.43+lift*(.29 if front else -.29),(down+lift)*.4))
                p.add(foot,loc=(0,(stride-drive)*.33-lift*(.29 if front else -.29),(down+lift)*.35))
        for i in range(4):
            p.add('Trunk'+str(i+1),pitch=5*sin(a-.7*i)+24*roar+17*wind+10*hit,roll=3*cos(a-.48*i))
        for i in range(6):
            p.add('Tail'+str(i+1),yaw=4*sin(a-.68*i)+4*wind-5*hit,pitch=2*cos(a-.6*i))
        return p
    events={'Alert':[dict(t=.24,name='Roar')],'Attack':[dict(t=.26,name='Impact')]}
    return dict(name=name,duration=duration,key_step=1/30 if name!='Idle' else 2/30,loop=walk or name=='Idle',fn=fn,
                design_speed=18 if run else 5,events=events.get(name,[dict(t=0,name='StepL'),dict(t=duration/2,name='StepR')] if walk else []))
CLIPS=[lambda rest,n=n,d=d:cycle(n,d) for n,d in [('Idle',4),('Walk',1.6),('Run',.8),('Alert',.63),('Attack',.54)]]
