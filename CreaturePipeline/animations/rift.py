"""FK loops, sampled at 10 Hz and interpolated by Content.Rig."""
from math import tau, sin, cos
from animations.library import Pose, pulse

def loop(name, duration, speed):
    def make(rest):
        kind = int(rest.motion['variant'])
        flying = kind >= 4
        def pose(t):
            p = Pose()
            a = tau*t/duration
            b = a if speed else a*2
            lift = sin(b)
            if flying:
                p.add('Body', pitch=2.8*sin(b-.5), roll=2*sin(a), loc=(0,0,(.74 if kind==5 else .36)+.23*lift))
                p.add('Head', pitch=-2*sin(b-.6), yaw=5*sin(a-.8))
                if kind==5:
                    p.add('Halo', roll=360*t/duration, yaw=27+6*sin(a),
                          loc=(.105*sin(a),.067*cos(a),.19*sin(b-1.6)))
                    p.add('Jaw',pitch=-2.2-2.2*sin(b-.86))
                else:
                    p.add('Halo', roll=8*sin(a), loc=(0,0,.1*sin(b-1.6)))
            else:
                p.add('Body', pitch=1.6*sin(b), loc=(0,0,.045*lift))
                peek = pulse(t/duration,.38,.09)
                p.add('Head', pitch=2*sin(b-.35)+5*peek, yaw=7*sin(a), roll=(10 if kind==1 else 4)*peek)
                p.add('Jaw',pitch=-3-3*sin(b-.7)-4*peek)
                if kind==2:
                    p.add('Halo',roll=360*t/duration)
            for s,k in ((1,'_L'),(-1,'_R')):
                if kind==1:
                    p.add('Tail'+k, pitch=8*sin(b+.7*s),yaw=9*cos(a-.3*s),roll=4*s*lift)
                    p.add('Ear'+k,roll=s*(3*lift+13*pulse(t/duration,.68+.034*s,.033)))
                if flying:
                    p.add('Wing'+k,roll=s*(9 if kind==5 else 16)*sin(b+.7),pitch=5*cos(b))
                    p.add('Tail'+k,pitch=(3 if kind==5 else 8)*sin(b-1.3),yaw=6*cos(a))
                elif kind==3:
                    p.add('Wing'+k,roll=s*1.6*lift,loc=(0,0,.035*lift))
                if speed and not flying:
                    for part,side in (('Heel',-s),('Paw',s)):
                        swing=max(0,side*sin(a))
                        p.add(part+k, pitch=side*6*cos(a)*swing,loc=(0,side*.23*cos(a),.25*swing))
            return p
        return dict(name=name,duration=duration,key_step=.1,loop=True,fn=pose,events=[],design_speed=speed)
    return make

CLIPS = [loop('Idle',5.4,0),loop('Walk',1.2,5),loop('Run',.8,11)]
