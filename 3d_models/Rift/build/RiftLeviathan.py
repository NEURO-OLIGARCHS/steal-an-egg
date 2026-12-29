"""Broad ray fins, pleated whale chin and forked flukes."""
body=joint('Body',(0,.217,1.874),'Root')
tail=joint('Tail',(0,-2.053,1.987))
fork=joint('Fluke',(0,-4.615,3.951),tail)
# A single fitted hull with a midnight dorsal surface and lilac ventral pleats.
rings=[]
for z,f,w,d in [(.349,.687,.419,.733),(.423,.697,.947,1.329),(.741,.656,1.494,1.787),
                 (1.157,.525,1.763,2.139),(1.524,.413,1.903,2.413),(1.669,.379,1.952,2.461),
                 (1.726,.359,1.964,2.462),(2.243,.293,1.987,2.517),(2.768,.249,1.842,2.381),
                 (3.104,.263,1.473,2.036),(3.313,.376,1.037,1.274),(3.36,.389,.543,.72)]:
    sections=[]
    for j in range(24):
        t=tau*(j+.5)/24
        x=w*power(cos(t),.67)
        y=f+d*power(sin(t),.562)
        dz=.227*(abs(x)/1.961)**2 if z<1.799 else -.049*abs(x)
        sections.append((x,y,z+dz))
    rings.append(sections)
hull=bridge('Rostrum to peduncle',body,rings,lambda i,j:'milk' if i<5 else 'ink' if i==5 else 'coat')
eyes(hull,body,.838,2.161,.721,.744,'glowRose')
cast=face_depth(hull)
for s,k in sides:
    flip=lambda rows:[mirrored(p,s) for p in rows]
    for j in (3,5):
        edge=[row[j] for row in rings[:6]]
        sweep('Throat pleat',body,[(s*x,y+.008,z,.023) for x,y,z in edge],'ridge',4,(1,0,0))
    path=[(.019,2.727),(.457,2.842),(.894,2.811),(1.207,2.696),(1.513,2.412)]
    sweep('Celestial brow',body,[(s*x,cast(s*x,z)+.019,z,.041) for x,z in path],'glowPulse',5,(0,1,0))
    sweep('Ventral fin',body,flip([(.917,.186,1.068,.3,.202),(1.304,-.184,.761,.317,.231),
         (1.713,-.649,.268,.181,.113),(1.895,-.948,.022,.016,.028)]),
         lambda i,j:'iris' if j==1 else 'purple',6,(1,0,0))
    fin=joint('Fin'+k,(1.573*s,.537,1.994))
    tip=joint('Tip'+k,(3.111*s,.416,1.584),fin)
    shape=[(1.303,.762,1.957,1.022,.412),(1.921,.848,1.973,1.386,.431),
           (2.513,.729,1.789,1.532,.391),(3.174,.392,1.586,1.43,.347),
           (3.633,-.104,1.681,1.322,.326),(4.36,-.667,2.092,1.056,.279),
           (4.997,-1.147,2.607,.652,.206),(5.306,-1.539,2.833,.149,.046)]
    for host,start,end in [(fin,0,4),(tip,3,8)]:
        rows=shape[start:end]
        if host==tip:rows[0]=(3.01,.471,1.634,1.42,.321)
        cage('Manta leading edge',host,flip(rows),
             lambda i,j:'glowPulse' if j==7 else 'violet' if j in (6,5) else 'obsidian',8,.601,'x')
        sweep('Wing line',host,flip([(x,f+w*.944,z-.1,.027) for x,f,z,w,d in rows]),'glowRose',5)
        for j in range(1,len(rows)):
            x,f,z,w,d=rows[j]
            for i in range(2):
                stone('Stardust',host,(s*(x-.149*i),f+w*(-.217+i*.412),z+d*.954),.036,.049,.054)
    star('North star',fin,(2.591*s,2.133,1.91),.326)
    star('Beacon',tip,(4.192*s,.64,2.063),.179)
    sweep('Split fluke',fork,flip([(.053,-4.636,4.104,.246,.174),(.456,-4.779,4.526,.478,.264),
           (1.003,-4.977,4.862,.383,.172),(1.556,-5.337,5.093,.037,.021)]),
           lambda i,j:'iris' if j==1 else 'purple' if j in (0,7) else 'coat',8)
star('Corona',body,(0,2.681,2.921),.675)
stone('Starstone',body,(0,2.714,2.954),.284,.186,.558,('iris','glowRose','lilac','glowIce'))
sweep('Dorsal blade',body,[(0,-.091,2.873,.896,.344),(0,-.382,3.482,.831,.279),
      (0,-1.081,3.916,.479,.173),(0,-1.946,4.198,.011,.029)],'purple',7,(1,0,0))
sweep('Caudal arc',tail,[(0,-1.603,1.971,.903,.738),(0,-2.344,1.929,.664,.615),
     (0,-3.044,2.114,.478,.489),(0,-3.697,2.47,.378,.42),(0,-4.149,3.042,.319,.366),
     (0,-4.491,3.764,.287,.33),(0,-4.68,4.201,.24,.276)],
     lambda i,j:'purple' if j in (1,2) else 'coat',10,(1,0,0))
halo('Orbit',fork,(0,-4.493,3.819),1.149,.048,'glowRose',-.27)
stone('Orbit stone',fork,(1.069,-4.149,3.587),.107,.098,.218)
