"""Paired arm, radius and hand chains with a pleated bat membrane under each palm."""
for s,k in sides:
    flip=lambda rows:[mirrored(p,s) for p in rows]
    root=(s*1.04,-.143,4.545)
    elbow=(s*2.849,-.226,6.289)
    wrist=(s*3.789,-.596,9.418)
    upper=joint('Shoulder'+k,root)
    fore=joint('Elbow'+k,elbow,upper)
    wing=joint('Wrist'+k,wrist,fore)
    sweep('Wing humerus',upper,[(*root,.489),(*mirrored((1.45,-.12,4.863),s),.462),
          (*mirrored((2.519,-.223,6.076),s),.305),(*elbow,.308)],'coat',7,(0,1,0))
    sweep('Radius',fore,[(*elbow,.364),(*mirrored((3.071,-.326,6.916),s),.277),
          (*mirrored((3.607,-.566,8.982),s),.207),(*wrist,.354)],'mane',7,(0,1,0))
    cage('Knuckle',wing,flip([(3.813,-.596,9.027,.401,.394),(3.836,-.586,9.226,.527,.473),
           (3.756,-.593,9.746,.427,.444),(3.611,-.611,9.854,.326,.36)]),'mane',8,.421,bevel=.049)
    # Adjacent finger rays share the same root. Their web curves inward between tips.
    tips=flip([(12.648,-.89,8.771),(11.671,-.814,4.037),(7.096,-1.136,2.553),
               (4.479,-1.188,3.813),(2.042,-.729,4.299)])
    w=V(wrist)
    def ray(i,t):
        p=w.lerp(V(tips[i]),t)
        p.z+=sin(t*pi)*[.867,.306,.16,.086,0][i]
        return p
    for i,end in enumerate(tips):
        sweep('Alar digit',wing,[(*ray(i,t),r) for t,r in [(0,.201),(.214,.202),(.49,.152),
              (.677,.127),(.876,.071),(1,.014)]],lambda i,j:'dusk' if j==2 else 'coat',6,(0,1,0))
    for i in range(4):
        # A continuous closed folded grid, with emissive broken edges in the outer 4%.
        verts=[];faces=[];slots=[]
        N=16
        for j in range(N+1):
            t=j/N
            u=sin(t*pi)**.74
            cut=1-u*[.352,.282,.294,.232][i]
            breaks=(sin(27*j+i)+sin(11*j)*.58)*u
            for r in (.041,.52,.744-.067*breaks,.871-.061*breaks,.948-.036*breaks,1-.015*breaks):
                v=ray(i,r*cut).lerp(ray(i+1,r*cut),t)
                v.y-=u*(.21+.227*r)
                verts.append(v)
        offset=len(verts)
        verts+=[v+V((0,-.071,0)) for v in verts]
        for j in range(N):
            for l,paint in enumerate(['ink','obsidian','purple','violet','glowPulse']):
                a=j*6+l
                for d in (0,offset):
                    faces.append((d+a,d+a+1,d+a+7,d+a+6))
                    slots.append(paint if l!=3 or j%3 else 'iris')
            for l in (0,5):
                a=j*6+l
                faces.append((a,a+6,a+6+offset,a+offset));slots.append('ink' if not l else 'glowRose')
        for d in (0,N*6):
            for l in range(5):
                a=d+l
                faces.append((a,a+1,a+1+offset,a+offset));slots.append('coat')
        polygon('Scallop '+k+str(i),wing,verts,faces,slots)
