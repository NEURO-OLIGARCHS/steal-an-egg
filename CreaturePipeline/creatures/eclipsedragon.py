"""Broken crescent wings. Each web is bounded by the actual finger spars."""
from math import sin,cos,pi,tau
from generators.rift import Art, SIDES, FAMILY, STYLE, PALETTE as BASE, spec, P
from mathutils import Vector

NAME='EclipseDragon'
PALETTE=dict(BASE,night='180d30',web='2a1245',plume='52187e',flare='8d22c6',moon='0c0518')
PIVOTS,MOTION,FX=spec(5,(0,.24,4.59),(0,1.98,8.48),Jaw=(0,3.04,8.03),
                      Halo=(0,-.895,12.027),Wing_L=(1.03,.026,5.46),Tail_L=(0,-2.61,4.057))

def wing(a,s):
    wrist=Vector((s*4.296,-.825,10.384))
    ends=[(13.52,-1.452,9.54),(12.31,-.976,4.746),(7.993,-.982,3.344),
          (4.843,-1.293,4.712),(1.184,-.397,5.413)]
    ends=[Vector((x*s,f,z)) for x,f,z in ends]
    # Taper the membrane into torn, luminous scallops along the trailing edge.
    for i,(l,r) in enumerate(zip(ends,ends[1:])):
        # Closed web with shared vertices and continuous normals on each face.
        m=a.b._bmesh(a.bone)
        def panel(vs,slot):
            face=m.faces.new(vs)
            face.material_index=a.b.slots.index(slot)
            face[m.faces.layers.float["jit"]]=1
        last=None
        for j in range(17):
            t=j/16
            u=sin(t*pi)**.73
            pt=l.lerp(r,t)
            pt=pt.lerp(wrist,u*[.298,.252,.237,.229][i])
            pt.y-=u*.392
            distortion=.5+.5*cos(j*17+i)
            line=[wrist.lerp(pt,q) for q in [.048,.49,.76-.116*distortion,.88-.064*distortion,
                                                .94-.041*distortion,1-.018*distortion]]
            for v in line[1:]:
                v.y-=.162*u
            strip=[[m.verts.new(P(v.x,v.y+.036*sign,v.z)) for v in line] for sign in (-1,1)]
            shades=['night','web','plume','amethyst','glowSeam']
            if last:
                for k,slot in enumerate(shades):
                    for left,right in zip(last,strip):
                        panel([left[k],right[k],right[k+1],left[k+1]],slot)
                for k in (0,-1):
                    panel([last[0][k],strip[0][k],strip[1][k],last[1][k]],shades[k])
            if j in (0,16):
                for k,slot in enumerate(shades):
                    panel([strip[0][k],strip[1][k],strip[1][k+1],strip[0][k+1]],slot)
            last=strip
    a.pin((s*.96,.116,5.087),(s*3.195,-.363,7.166),.454,'coal',.322)
    a.pin((s*3.089,-.356,7.007),wrist,.334,'violet',.297)
    a.box(wrist,(.927,.886,.836),'violet',.109,(0,19*s,0))
    for j,end in enumerate(ends):
        knuckle=wrist.lerp(end,.592)
        knuckle.z+=[.683,.395,.237,.212,.12][j]
        a.pin(wrist,knuckle,.255,'violet',.176)
        a.pin(knuckle,end,.183,'violet',.034)
        if j==0:
            # Close the convex leading edge where the first finger arches.
            a.plate([(v.x,v.z,v.y) for v in (wrist,knuckle,end)],0,.111,'coal')
            a.pin(knuckle,end,.053,'edge',.014)
        elif j<4:
            a.pin(wrist,end,.151,'shadow',.033)
    a.gem((s*4.412,-.825,10.805),(.166,.175,.397),'amethyst',(8,s*29,0))

def leg(a,s,front):
    # Scapula, elbow, carpus and knuckles. The hind leg folds back at the hock.
    if front:
        rows=[(.977,1.094,5.651,.436,.504),(1.144,1.184,5.302,.889,.872),
              (1.285,1.202,4.76,.963,.962),(1.475,1.048,4.13,.731,.821),
              (1.693,.936,3.575,.596,.576),(1.949,1.412,3.043,.559,.626),
              (2.183,2.104,2.667,.674,.686),(2.289,2.721,2.188,.578,.604),
              (2.341,3.216,1.849,.514,.541),(2.397,3.55,1.473,.76,.699),
              (2.392,3.778,1.107,.712,.648),(2.392,3.825,.981,.565,.455)]
    else:
        rows=[(.517,-1.85,4.986,.407,.54),(.791,-2.066,4.615,.837,.971),
              (1.02,-1.972,4.061,.958,1.023),(1.206,-1.534,3.379,.799,.898),
              (1.346,-1.324,2.952,.646,.691),(1.444,-1.921,2.442,.535,.615),
              (1.536,-2.64,1.97,.46,.54),(1.586,-2.813,1.562,.442,.442),
              (1.568,-2.665,.947,.399,.41),(1.553,-2.468,.626,.652,.632),
              (1.547,-2.255,.359,.553,.581),(1.53,-2.24,.281,.489,.491)]
    # Forefeet reach past the chin, hocks sweep behind the pelvis.
    rows=[(x,f+(1.042 if front else -1.383)*max(0,min(1,(i-2)/6)),z,w*1.167,d*1.139)
          for i,(x,f,z,w,d) in enumerate(rows)]
    a.sections([((s*x,f,z),(w,0,0),(0,d,0)) for x,f,z,w,d in rows],
               lambda i,j:'coal' if i in (0,1,5,6,9) else 'shadow',10,.57)
    x,f,z,w,d=rows[2]
    # Layered shield tapers down over the deltoid.
    a.loft([(s*(x+.47),f+.122,z-.54,.313,.501),(s*(x+.438),f,z+.14,.647,.956),
            (s*(x+.308),f-.093,z+.586,.631,.783),(s*(x+.193),f-.093,z+.813,.37,.449)],'violet',8,.55)
    a.pin((s*(x+.53),f-.401,z+.237),(s*(x+1.04),f-1.128,z+.964),.339,'indigo',.018,5)
    x,f,z,w,d=rows[6]
    a.taper([(s*x,f-.433,z+.052,.231),(s*(x+.134),f-1.019,z+.335,.168),
             (s*(x+.124),f-1.375,z+.594,.012)],'violet',5)
    x,f,z,w,d=rows[-2]
    for j in (-1,0,1):
        cx=x+w*.653*j
        length=.993 if front else .351
        a.taper([(s*cx,f+.268,z+.227,w*.347),(s*(cx+.047*j),f+.564,z+.106,w*.343),
                 (s*(cx+.063*j),f+.744,z-length*.353,w*.242),
                 (s*(cx+.039*j),f+.663,z-length,.016)],
                lambda i,q:['indigo','iris','lilac'][i],6,.59,(1,0,0))

def build(b):
    a=Art(b)
    # Continuous dorsal contour from the rump through the deep sternum up to the poll.
    rows=[(-3.365,4.011,.621,.71,0),(-2.569,4.072,1.099,1.103,0),
          (-1.64,4.239,1.244,1.174,-.108),(-.72,4.369,1.146,1.213,-.327),
          (.036,4.483,1.523,1.552,-.527),(.753,4.86,1.694,1.536,-1.086),
          (1.28,5.385,1.384,1.202,-1.253),(1.592,5.98,1.015,.975,-1.441),
          (1.539,6.52,.849,.859,-1.736),(1.152,7.187,.743,.794,-1.756),
          (1.284,7.794,.675,.679,-1.32),(1.81,8.382,.686,.655,-.842),
          (2.416,8.592,.697,.664,-.371)]
    a.sections([((0,f,z),(w,0,0),(0,-r*sin(t),-r*cos(t))) for f,z,w,r,t in rows],
               lambda i,j:'coal' if j in (1,2,4,5) else 'shadow',12,.765)
    # Chevron seams trace the breast scales and the inside bend of the neck.
    breast=[(3.564,1.96,.965),(4.213,2.569,1.23),(4.974,2.898,1.19),
            (5.722,2.719,1.035),(6.416,2.479,.781),(7.075,2.063,.678),(7.673,2.026,.566)]
    for i,(z,f,r) in enumerate(breast):
        a.loft([(0,f-.258,z-.303,.32*r,.226),(0,f-.364,z+.194,r,.378),
                (0,f-.497,z+.475,r*.918,.317)],'shadow',8,.631)
        a.stroke([(r*x,f+y,z+h) for x,y,h in [(-.878,-.199,.204),(-.436,-.001,.022),
                  (0,.021,-.207),(.436,-.001,.022),(.878,-.199,.204)]],.055,'glowSeam')
    for f,z,w,r,t in rows[5:-1]:
        a.taper([(0,f-r*.61,z+.096,.285),(0,f-r-.237,z+.349,.217),
                 (0,f-r-.821,z+.669,.019)],'edge',5)
    for s,k in SIDES:
        a.bone='Wing'+k
        wing(a,s)
        for vertex in b.bm[a.bone].verts:
            vertex.co.x=s*1.03+(vertex.co.x-s*1.03)*1.224
        a.bone='Body'
        leg(a,s,True)
        leg(a,s,False)
    a.bone='Tail_L'
    tail=[(0,-2.337,4.139,.881),(.304,-3.39,3.863,.83),(.874,-4.169,3.663,.717),
          (2.164,-4.652,3.578,.621),(3.664,-4.792,3.353,.584),(5.093,-4.532,3.021,.54),
          (6.321,-3.917,2.443,.496),(7.109,-2.872,1.793,.442),(7.365,-1.703,1.125,.403),
          (7.363,-.528,.779,.37),(7.034,.497,.496,.317),(6.479,1.118,.414,.264),
          (5.839,1.449,.412,.171)]
    a.taper(tail,lambda i,j:'violet' if j in (7,8) else ('coal' if i%2 else 'shadow'),10,.669)
    for i,(x,f,z,r) in enumerate(tail[1:-1]):
        t=pi*i/10
        a.taper([(x,f,z+.63*r,.53*r),(x+.36*r*cos(t),f-.173,z+1.26*r,.51*r),
                 (x+1.41*r*cos(t),f-.241,z+1.971*r,.017)],'iris' if i%2 else 'edge',5)
    a.taper([(6.11,1.319,.414,.21),(5.774,1.468,.431,.411),(4.968,1.491,.557,.014)],'indigo',5)
    a.bone='Head'
    a.loft([(0,1.486,8.492,.562,.616),(0,2.128,8.601,1.013,.968),
            (0,2.863,8.503,1.116,.942),(0,3.499,8.349,.923,.727),
            (0,3.892,8.188,.669,.438),(0,4.889,8.017,.798,.473),
            (0,5.172,8.013,.691,.344)],'shadow',10,.544,'f')
    a.loft([(0,1.997,9.197,.534,.246),(0,2.739,9.344,.857,.288),
            (0,3.558,9.007,.642,.208),(0,4.127,8.503,.241,.077)],'coal',8,.613,'f')
    for s,k in SIDES:
        a.taper([(s*.557,2.456,9.124,.385),(s*1.193,1.976,9.62,.341),
                 (s*1.693,1.699,9.786,.227),(s*2.013,1.45,10.204,.168),
                 (s*2.226,1.316,10.632,.016)],lambda i,j:['coal','violet','indigo','edge'][i],6,.53)
        a.taper([(s*.861,2.678,8.611,.394),(s*1.22,1.978,8.824,.275),
                 (s*1.34,1.074,8.858,.028)],'violet',5)
        a.plate([(s*.392,8.479,.41),(s*1.148,8.982,-.315),(s*1.071,8.484,-.124),
                 (s*.496,8.351,.358)],3.506,.126,'glowEdge')
        a.taper([(s*.203,3.938,8.598,.118),(s*.861,3.431,8.997,.236),
                 (s*1.324,2.526,9.278,.094)],'coal',5)
        a.box((s*.368,5.174,8.129),(.229,.033,.116),'ink',.014,(0,11*s,0))
        a.pin((s*.541,4.658,7.741),(s*.543,4.658,7.429),.104,'ice')
    a.bone='Jaw'
    a.loft([(0,2.508,7.982,.802,.378),(0,3.179,7.783,.937,.43),
            (0,3.751,7.473,.694,.227),(0,4.784,7.41,.701,.207),
            (0,5.084,7.47,.649,.113)],'coal',8,.59,'f')
    a.bone='Halo'
    c=PIVOTS['Halo']
    # The moon and corona share one freely rotating follower joint.
    import bmesh
    from mathutils import Matrix
    moon=bmesh.new()
    bmesh.ops.create_uvsphere(moon,u_segments=24,v_segments=12,radius=1.433,matrix=Matrix.Translation(P(*c)))
    b._commit(moon,'Halo','moon',0,False)
    a.torus(c,1.467,.102,'glowEdge',(90,0,0),40)
    a.torus(c,1.596,.034,'glowDeep',(90,0,0),40,4)
    for i in range(7):
        t=tau*i/7
        a.pin((1.677*cos(t),c[1],c[2]+1.677*sin(t)),(2.011*cos(t),c[1],c[2]+2.011*sin(t)),.177,'indigo',.018,4)
