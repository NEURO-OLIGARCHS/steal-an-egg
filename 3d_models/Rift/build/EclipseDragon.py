"""The eclipse guardian. Dimensions are measured against the wing and lunar diameters."""
body=joint('Body',(0,0,3.719),'Root')
neck=joint('Neck',(0,1.284,5.163))
skull=joint('Head',(0,1.948,7.618),'Neck')
jaw=joint('Jaw',(0,2.739,7.197),'Head')
moon=joint('Moon',(0,-.952,9.817),'Root')
tail=joint('Tail',(0,-2.14,3.472))
tip=joint('Whip',(-4.286,-3.546,2.307),'Tail')
# A changing elliptical section turns the spine through the brisket and throat.
rows=[(-2.885,3.324,.596,.628,1),(-2.209,3.552,.929,.937,6),(-1.438,3.656,1.129,1.068,9),
      (-.489,3.651,1.147,1.028,13),(.36,3.82,1.419,1.339,28),(.998,4.122,1.523,1.462,51),
      (1.318,4.597,1.371,1.205,68),(1.485,5.014,.953,1.004,83),(1.479,5.457,.776,.832,94)]
cage('Sternum and haunch',body,[(0,f,z,w,d,a) for f,z,w,d,a in rows],
     lambda i,j:'coat' if j in (0,5,6,11) else 'obsidian',12,.702,'f')
cage('Cervical arch',neck,[(0,1.481,4.827,.906,.949),(0,1.482,5.26,.864,.878),
    (0,1.252,5.841,.747,.778),(0,1.069,6.412,.674,.686),(0,1.183,7.034,.594,.677),
    (0,1.65,7.533,.693,.732),(0,2.348,7.833,.527,.489)],'obsidian',10,.673)
for i,(z,f,w) in enumerate([(3.153,1.821,.75),(3.673,2.242,1.052),(4.241,2.557,1.133),
                            (4.842,2.485,.914),(5.367,2.321,.698),(5.906,2.048,.616),
                            (6.421,1.792,.556),(6.916,1.836,.479)]):
    host=neck if i>=4 else body
    cage('Pectoral keel',host,[(0,f-.251,z-.312,.166,.196),(0,f-.289,z+.056,w,.425),
             (0,f-.454,z+.342,w*.961,.383)],'coat',8,.618,bevel=.033)
    sweep('Rift cleft',host,[(-w*.931,f-.154,z+.207,.029),(-w*.521,f+.092,z+.038,.068),
          (0,f+.117,z-.176,.089),(w*.521,f+.092,z+.038,.068),(w*.931,f-.154,z+.207,.012)],'glowPulse',5)
    if i>=3:
        sweep('Nuchal spine',host,[(0,f-1.071,z+.094,.264),(0,f-1.567,z+.171,.205),
              (0,f-2.067,z+.612,.018)],lambda i,j:'ridge' if j<3 else 'purple',5)
# Long, wedge-shaped predatory skull, inset angular eye line and separate mandible.
cage('Cranium and nasal bridge',skull,[(0,1.372,7.624,.476,.515),(0,1.974,7.771,.835,.806),
      (0,2.671,7.691,.962,.781),(0,3.099,7.525,.827,.667),(0,3.518,7.319,.58,.406),
      (0,4.124,7.152,.632,.418),(0,4.462,7.146,.619,.386),(0,4.539,7.15,.539,.295)],
     lambda i,j:'coat' if j in (1,2) else 'obsidian',10,.494,'f',bevel=.041)
cage('Mandible',jaw,[(0,2.254,7.172,.65,.341),(0,2.759,7.001,.823,.392),(0,3.437,6.729,.56,.211),
     (0,4.173,6.682,.552,.182),(0,4.474,6.731,.472,.118)],'coat',8,.56,'f',bevel=.04)
cage('Frontal scute',skull,[(0,1.878,8.282,.384,.214),(0,2.366,8.37,.7,.217),
      (0,3.209,7.951,.546,.194),(0,3.746,7.574,.197,.068)],'mane',8,.552,'f')
for s,k in sides:
    flip=lambda rows:[mirrored(p,s) for p in rows]
    sweep('Brow',skull,flip([(.251,3.529,7.59,.094),(.712,3.181,7.944,.173),
        (1.013,2.59,8.237,.148),(1.234,1.975,8.578,.019)]),'mane',5)
    plate('Orbital fire',skull,flip([(.329,7.416,.339),(.983,7.806,-.265),(.884,7.463,-.117),
        (.433,7.337,.275)]),3.246,.112,'glowRose')
    sweep('Temple horn',skull,flip([(.473,2.178,8.106,.318),(1.013,1.93,8.454,.302),
          (1.347,1.466,8.58,.223),(1.886,1.168,8.767,.156),(2.195,.91,9.375,.017)]),
          lambda i,j:'ridge' if j==2 else 'mane' if i%2 else 'coat',6)
    sweep('Cheek blade',skull,flip([(.747,2.722,7.457,.258),(.963,1.906,7.501,.346),
        (1.172,1.076,7.794,.009)]),'mane',5)
    plate('Nostril',skull,flip([(.202,7.285),(.387,7.325),(.433,7.209),(.276,7.171)]),4.548,.051,'void')
    sweep('Fang',skull,flip([(.482,4.08,6.904,.092),(.493,4.109,6.662,.017)]),'snow',5,(1,0,0))
    hip=joint('Hip'+k,(s*.746,-1.647,3.685))
    hock=joint('Hock'+k,(s*1.319,-2.854,1.553),hip)
    arm_upper=joint('Fore'+k,(s*1.102,1.144,4.469))
    hand=joint('Hand'+k,(s*1.914,3.483,1.368),arm_upper)
    cage('Folded rear thigh',hip,flip([(.779,-1.927,4.423,.461,.577),(.934,-1.89,3.894,.893,.919),
         (1.016,-1.68,3.237,.93,.95),(1.158,-1.366,2.806,.672,.752),(1.279,-1.608,2.494,.506,.604),
         (1.295,-2.302,2.016,.512,.571),(1.315,-2.847,1.646,.431,.466),(1.318,-2.934,1.374,.352,.325)]),
         'obsidian',9,.614)
    cage('Flexed hock',hock,flip([(1.318,-2.919,1.834,.392,.423),(1.342,-3.057,1.45,.448,.509),
           (1.342,-3.241,.893,.357,.41),(1.352,-3.287,.599,.473,.492)]),'coat',8,.539)
    cage('Extended foreleg',arm_upper,flip([(.996,1.031,4.997,.527,.602),(1.136,1.177,4.604,.911,.893),
        (1.282,1.226,4.018,.781,.796),(1.484,1.127,3.459,.59,.647),(1.546,1.326,3.137,.511,.611),
        (1.634,2.062,2.542,.618,.709),(1.806,2.789,2.096,.631,.698),(1.907,3.459,1.45,.435,.521),
        (1.946,3.607,1.174,.46,.452)]),lambda i,j:'coat' if i in (0,4,5) else 'obsidian',9,.513)
    for rear,host in [(False,arm_upper),(True,hip)]:
        x,f,z=(1.143,-1.927,3.815) if rear else (1.383,1.237,4.48)
        cage('Scapular armour',host,flip([(x+.244,f,z-.474,.369,.552),(x+.219,f,z+.161,.596,.973),
              (x+.161,f-.128,z+.547,.587,.851),(x-.109,f-.183,z+.764,.414,.509)]),'mane',8,.458,bevel=.061)
        sweep('Blade',host,flip([(x+.165,f-.497,z+.217,.316),(x+.558,f-.945,z+.788,.228),
                      (x+.866,f-1.158,z+1.153,.014)]),'ridge',5)
    for host,x,f,z,w in [(hand,1.99,3.771,1.044,.794),(hock,1.345,-3.041,.541,.631)]:
        cage('Metacarpus',host,flip([(x,f-.324,z+.538,w*.652,.409),(x,f,z+.324,w,.691),
             (x,f+.117,z-.091,w,.619),(x,f+.19,z-.266,w*.836,.433)]),'obsidian',8,.514,bevel=.046)
        for j in (-1,0,1):
            u=x+w*.628*j
            sweep('Hooked talon',host,flip([(u,f+.398,z+.132,w*.342),(u+j*.046,f+.71,z-.045,w*.366),
                (u+j*.068,f+.763,z-.327,w*.285),(u+j*.072,f+.537,.014 if host==hock else .248,.021)]),
                lambda i,j:['purple','iris','lilac'][i],5,(1,0,0))
# Whiplike tail uses two contiguous sweeps and diminishing dorsal blades.
path=[(0,-2.265,3.419,.767),(-.34,-3.051,3.291,.693),(-1.103,-3.669,3.017,.571),
      (-2.174,-3.994,2.897,.508),(-3.331,-3.965,2.682,.46),(-4.286,-3.546,2.307,.406),
      (-5.172,-2.814,1.696,.374),(-6.055,-1.806,1.233,.327),(-6.426,-.663,.871,.27),
      (-6.182,.299,.523,.235),(-5.681,.866,.361,.188),(-4.935,1.179,.341,.029)]
for host,start,end in [(tail,0,7),(tip,5,len(path))]:
    sweep('Tail vertebrae',host,path[start:end],lambda i,j:'mane' if j==1 else ('coat' if i%2 else 'obsidian'),9)
for i,(x,f,z,r) in enumerate(path[1:-1]):
    sweep('Dorsal barb',tail if i<5 else tip,[(x,f,z+.43*r,.512*r),(x-.193,f-.127,z+1.23*r,.396*r),
          (x-.581*cos(i*.324),f-.275,z+2.047*r,.01)],'ridge' if i%2 else 'iris',5)
run('Wings.py')
# UV sphere and luminous corona form a single non-contact follower assembly.
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=1.397,location=point(bones[moon][1]))
sphere=bpy.context.object
sphere.name='Eclipsed satellite'
bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
sphere.data.materials.append(material('void'))
for poly in sphere.data.polygons:poly.use_smooth=True
pieces.append((sphere,moon))
c=bones[moon][1]
halo('Inner corona',moon,c,1.424,.069,'glowLilac',pi/2,48)
halo('Violet penumbra',moon,c,1.482,.032,'glowRim',pi/2,48)
for i in range(8):
    t=i*tau/8
    sweep('Orbiting shard',moon,[(r*cos(t),c[1],c[2]+r*sin(t),w) for r,w in [(1.601,.14),(1.943,.015)]],'purple',5,(0,1,0))
