s=open('build.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("def limb(P,R,grp,strands,twist,core=.62,fat=.42,seed=0):\n    \"\"\"a core with sinews wound round it, each on its own path, crossing\"\"\"","def limb(P,R,grp,strands,twist,core=.58,fat=.3,seed=0):\n    strands=int(strands*1.7); R=[q*.93 for q in R] # a core with sinews wound round it, crossing")
r("lift=.74+.28*","lift=.8+.34*")
r("voxel_size=.014","voxel_size=.0115",2)
r("factor=.5,iterations=3","factor=.5,iterations=2")
r("[.05,.06,.052,.048,.045,.042,.045,.05]","[.045,.055,.046,.04,.036,.034,.036,.042]")
r("    # collar and shoulders","""    # skin stretched over them: sheets of sinew from the collar to the waist, torn open over the heart
    for k in range(17):
        al=math.pi*(-.5+(k+.5)/17)+rnd.uniform(-.06,.06); ph=rnd.random()*40; lean=rnd.uniform(-.25,.25); pts=[];rr=[]
        def flush():
            if len(pts)>3: tube(list(pts),[rr[0]*.35]+rr[1:-1]+[rr[-1]*.35],"trunk",len(pts)*2)
            pts.clear(); rr.clear()
        for i in range(22):
            y=9.78-i*.112; t=i/21; a_=al+lean*t+.12*noise.noise((t*4,ph,0)); front=math.exp(-((a_+math.pi/2)/.95)**2)
            hole=front*math.exp(-((y-(8.95 if s>0 else 8.75))/.38)**2)+.35*noise.noise((y*2.3,ph,3))
            if hole>.33: flush(); continue
            rad=.93+.05*noise.noise((t*5,ph,7)); pts.append(v(s*hw(y)*math.cos(a_)*rad,y,cy(y)+dp(y)*math.sin(a_)*rad)); rr.append(.052*(1+.6*noise.noise((t*6,ph,2)))*(.75+.25*hw(y)/.5))
        flush()
    # collar and shoulders""")
r("tube([v(0,9.6,-.74),v(0,9.1,-.58)","tube([v(0,9.78,-.72),v(0,9.5,-.7),v(0,9.1,-.58)")
r("hc=nk+v(0,.80,-.50)","HS=.8; hc=nk+v(0,.72,-.46)")
r("p=v(x,y,z); hv.append","p=v(x*.95,y,z)*HS; hv.append")
r("d=noise.voronoi(Vector((p[0]*4.5,p[1]*4.5,p[2]*2.4))+Vector((1,1,1))*.35*noise.noise(Vector(p*3)))[0]; e=max(0,1-(d[1]-d[0])/.09)",
"d=noise.voronoi(Vector((p[0]*6,p[1]*6,p[2]*1.7))+Vector((1,1,1))*.9*noise.noise(Vector(p*4)))[0]; e=max(0,1-(d[1]-d[0])/.05)*max(0,min(1,.5+2.2*noise.noise(Vector(p*1.6))))")
r("skin(hi,.017,.012); skin(head,.007,.016)","skin(hi,.015,.010); skin(head,.009,.010)")
open('build.py','w').write(s)
