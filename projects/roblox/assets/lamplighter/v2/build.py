# Night Shift - The Lamplighter v2 (faceless, made of twisted strands). Run: blender -b -P build.py
# Built on the joints of ReplicatedStorage.ConductorRig (rig.json), so every scripted animation still fits.
# Work space R = Roblox rig space (x, y up, faces -z, studs). Blender = (x, -z, y).
import bpy, math, os, json, random, sys
import numpy as np
from mathutils import Vector, Matrix, noise
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"out")
rig=json.load(open(os.path.join(H,"rig.json"))); J={n:np.array(b["cf"][:3]) for n,b in rig.items()}
rnd=random.Random(11); B=lambda p:(p[0],-p[2],p[1])
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; col=S.collection
# the free (left) hand is far too long: spread its finger joints
for f,(a,b,c) in {"Index":(4.86,3.98,3.36),"Middle":(4.84,3.86,3.16),"Ring":(4.86,3.94,3.28),"Pinky":(4.94,4.2,3.66)}.items():
    for i,y in enumerate((a,b,c)): J[f"Left{f}{i+1}"][1]=y
V=[];F=[];G=[]
def cat(P,n):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); k=len(P)-1; out=[]
    for t in np.linspace(0,k,n):
        i=min(int(t),k-1); u=t-i; a,b,c,d=Q[i:i+4]
        out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(out)
def tube(P,R,grp,n=None,seg=7,wob=0.0):
    n=n or max(5,int(sum(np.linalg.norm(np.diff(np.array(P,float),axis=0),axis=1))/.07)); C=cat(P,n)
    r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(R)),R)
    if wob:
        o=rnd.random()*99; r=r*(1+wob*np.array([noise.noise((i*.35,o,0)) for i in range(n)])*2)
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    u=np.cross(T[0],(0.3,.2,1)); u/=np.linalg.norm(u); b0=len(V)
    for i in range(n):
        u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u); w=np.cross(T[i],u)
        for k in range(seg):
            a=2*math.pi*k/seg; V.append(C[i]+r[i]*(math.cos(a)*u+math.sin(a)*w)); G.append(grp)
    for i in range(n-1):
        for k in range(seg): a=b0+i*seg; F.append((a+k,a+(k+1)%seg,a+seg+(k+1)%seg,a+seg+k))
    F.append(tuple(b0+k for k in range(seg))[::-1]); F.append(tuple(b0+(n-1)*seg+k for k in range(seg)))
def blob(c,r,grp,n=10):
    b0=len(V); r=np.array(r)*np.ones(3)
    for i in range(1,n):
        for k in range(2*n):
            a,t=math.pi*k/n,math.pi*i/n; V.append(np.array(c)+r*np.array((math.sin(t)*math.cos(a),math.cos(t),math.sin(t)*math.sin(a)))); G.append(grp)
    m=2*n
    for i in range(n-2):
        for k in range(m): a=b0+i*m; F.append((a+k,a+m+k,a+m+(k+1)%m,a+(k+1)%m))
    F.append(tuple(b0+k for k in range(m))); F.append(tuple(b0+(n-2)*m+k for k in range(m))[::-1])
def limb(P,R,grp,strands,twist,core=.58,fat=.3,seed=0):
    strands=int(strands*1.7); R=[q*.93 for q in R] # a core with sinews wound round it, crossing
    P=np.array(P,float); L=sum(np.linalg.norm(np.diff(P,axis=0),axis=1)); n=max(8,int(L/.16)); C=cat(P,n)
    r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(R)),R); tube(C,r*core,grp,n)
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; u0=np.cross(T[0],(0,.1,1)); u0/=np.linalg.norm(u0)
    for s in range(strands):
        a0=2*math.pi*s/strands+rnd.uniform(-.3,.3); tw=twist*rnd.uniform(.5,1.4)*(1 if s%3 else -1); o=rnd.random()*50
        pts=[];rr=[];i0=0 if s%2==0 else rnd.randint(0,n//4); i1=n if s%3 else n-rnd.randint(0,n//5)
        for i in range(i0,i1):
            t=i/(n-1); u=u0-T[i]*(u0@T[i]); u/=np.linalg.norm(u); w=np.cross(T[i],u); a=a0+tw*t*2*math.pi+.5*noise.noise((t*4,o,0))
            lift=.8+.34*noise.noise((t*5,o,9)); pts.append(C[i]+r[i]*lift*(math.cos(a)*u+math.sin(a)*w)); rr.append(r[i]*fat*(1+.5*noise.noise((t*6,o,4))))
        if len(pts)>3: rr[0]*=.4; rr[-1]*=.4; tube(pts,rr,grp,len(pts)*2)
def v(*a): return np.array(a,float)
for s,S_ in ((-1,"Left"),(1,"Right")):
    X=lambda p:np.array(p)*v(s,1,1)
    sh,el,wr=J[S_+"UpperArm"],J[S_+"LowerArm"],J[S_+"Hand"]; g="arm"+S_
    big=1.22 if s<0 else 1
    limb([sh+v(-s*.22,.1,-.02),sh+v(s*.02,.06,0),sh*.75+el*.25+v(s*.05,0,.05),sh*.35+el*.65,el+v(0,.06,.03)],[.12,.2*big,.155*big,.115,.12],g,6,.45)
    limb([el+v(0,.12,.05),el+v(s*.01,-.08,.03),el*.7+wr*.3+v(s*.03,0,.04),el*.3+wr*.7,wr+v(0,-.02,0)],[.11,.135,.125,.085,.075],g,6,.6)
    blob(el+v(s*.02,.02,.1),(.1,.15,.1),g); blob(el+v(-s*.06,.1,.02),(.07,.1,.08),g)
    if s<0: blob(sh+v(-.05,.14,.06),(.2,.17,.2),g); blob(sh+v(.12,.22,.12),(.15,.12,.15),"trunk")
    # hand: a narrow palm of bones, then fingers
    for f in ("Index","Middle","Ring","Pinky"):
        a,b,c=(J[f"{S_}{f}{i}"] for i in (1,2,3)); gg=S_+f; o=rnd.uniform(-.03,.03)
        tube([wr+v(0,.05,(a[2]-wr[2])*.4),(wr+a)/2+v(s*.02,0,(a[2]-wr[2])*.1),a],[.055,.05,.062],g)
        if s<0: e=c+v(s*-.02+o,-.62 if f!="Pinky" else -.5,-.05); k=[.058,.05,.04,.054,.036,.028,.044,.026,.007]; P=[a,a*.5+b*.5+v(-.03,0,o),b*.96+a*.04+v(0,.04,.02),b,b*.5+c*.5+v(.03,0,-o),c+v(0,.05,.02),c,c*.5+e*.5+v(-.04,0,-.02),e]
        else: k=[.056,.046,.038,.052,.036,.042,.034,.026,.01]; P=[a,a*.5+b*.5+v(.02,0,0),b*.94+a*.06,b,b*.5+c*.5+v(.03,0,0),c+v(.02,.03,0),c+v(-.03,-.1,0),c+v(-.14,-.13,0),c+v(-.21,-.03,0)]
        tube(P,k,gg)
    a,b,c=(J[f"{S_}Thumb{i}"] for i in (1,2,3)); tube([wr+v(0,-.02,-.05),a,a*.5+b*.5,b,b*.5+c*.5,c,c+v(-s*.05,-.3 if s<0 else -.18,-.08)],[.055,.06,.044,.05,.034,.038,.008],S_+"Thumb")
    blob(wr*.5+(J[S_+"Middle1"]+J[S_+"Ring1"])*.25,(.06,.3,.14),g)
    # leg: hip knot, long thin thigh, knee like a root knuckle, shin, long foot
    hp,kn,an=J[S_+"UpperLeg"],J[S_+"LowerLeg"],J[S_+"Foot"]; g="leg"+S_
    limb([hp+v(-s*.06,.22,.02),hp+v(s*.05,-.05,0),hp*.72+kn*.28+v(s*.06,0,-.04),hp*.3+kn*.7+v(s*.02,0,0),kn+v(0,.04,0)],[.17,.215,.19,.135,.13],g,7,.4)
    limb([kn+v(0,.16,-.03),kn+v(0,-.1,-.02),kn*.72+an*.28+v(s*.02,0,.07),kn*.3+an*.7+v(0,0,.02),an+v(0,.02,0)],[.11,.15,.13,.085,.075],g,6,.5)
    blob(kn+v(0,.02,-.1),(.11,.16,.09),g); blob(kn+v(s*.08,-.1,.02),(.07,.12,.09),g); blob(hp+v(s*.12,.14,.06),(.12,.2,.15),g)
    gf="foot"+S_; tube([an+v(0,.05,0),an+v(0,-.16,.1),v(an[0],.1,.26)],[.085,.1,.07],gf)
    for k,(dx,dz,r) in enumerate(((-.2,-.92,.07),(-.05,-1.12,.075),(.1,-1.02,.07),(.25,-.74,.055))):
        x=an[0]+dx*s*-1 if False else an[0]+dx*s
        tube([an+v(0,.0,.02),v(an[0]+dx*s*.3,.24,-.2),v(an[0]+dx*s*.7,.14,-.48),v(x,.15,dz*.72),v(x+dx*s*.12,.035,dz)],[r*1.05,r*1.1,r*.9,r,.008],gf,wob=.2)
# trunk ----------------------------------------------------------------
cy=lambda y:np.interp(y,[6.3,6.9,7.6,8.4,9.2,9.75,10.05],[.06,.1,.1,-.03,-.2,-.4,-.52])
hw=lambda y:np.interp(y,[6.3,6.75,7.15,7.6,8.1,8.7,9.3,9.75],[.22,.36,.24,.17,.33,.49,.53,.4])
dp=lambda y:np.interp(y,[6.3,6.75,7.15,7.6,8.1,8.7,9.3,9.75],[.15,.22,.17,.13,.24,.34,.36,.27])
limb([v(0,y,cy(y)+.6*dp(y)) for y in (6.6,7.1,7.6,8.2,8.8,9.3,9.8,10.0)],[.13,.12,.1,.11,.12,.13,.13,.1],"trunk",4,.4)
for i in range(17): # the spine stands out of him
    y=6.75+i*.2; blob(v(.02*math.sin(i*2.1),y,cy(y)+.6*dp(y)+.13+.03*math.sin(i*1.7)),(.055,.1,.1+.025*(i%3)),"trunk",6)
limb([v(0,6.45,.06),v(0,6.8,.1),v(0,7.2,.08),v(0,7.65,.07),v(0,8.1,.02)],[.2,.27,.19,.13,.12],"trunk",9,.35) # waist: wrung like cloth
for s in (-1,1):
    limb([v(s*.1,6.5,0),v(s*.3,6.75,-.06),v(s*.36,6.98,.06),v(s*.2,7.0,.24),v(s*.05,6.8,.3)],[.08,.1,.11,.1,.07],"trunk",4,.5) # hips
    for k in range(4): # sinews from ribs to hips
        x=.1+.07*k; tube([v(s*x*1.5,8.3,cy(8.3)-.18+.1*k),v(s*x*.8,7.7,-.04+.06*k),v(s*x*1.05,7.2,-.06+.08*k),v(s*x*1.1,6.75,-.08+.05*k)],[.02,.045,.04,.03],"trunk",wob=.3)
    for k in range(8): # ribs: arms that hold him together. Each ends in a hand closed on the breastbone
        y=9.45-k*.2+(.04 if s>0 else 0)+rnd.uniform(-.03,.03); a,b=hw(y),dp(y); z=cy(y); drop=.34-.015*k; pts=[]
        end=.12 if k<6 else .3+.5*(k-6)
        for t in np.linspace(0,1,8):
            an_=math.pi*(.5-t*(1-end/math.pi*1.1)); pts.append(v(s*a*math.cos(an_)*(1+.04*rnd.uniform(-1,1)),y-drop*math.sin(math.pi*.55*t)*.9+.05*math.sin(math.pi*t),z+b*math.sin(an_)))
        tube(pts,[.045,.055,.046,.04,.036,.034,.036,.042],"trunk",wob=.35)
        if k<6:
            e=pts[-1]; d=v(-s*.9,-.25,-.12)
            for q in range(3): tube([e,e+d*.07+v(0,.045*(1-q),-.035),e+d*.17+v(0,.06*(1-q),-.02),e+d*.23+v(0,.06*(1-q)-.03,.03)],[.03,.022,.02,.008],"trunk",6,5)
    # skin stretched over them: sheets of sinew from the collar to the waist, torn open over the heart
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
    # collar and shoulders
    cl,sh=J[("Left" if s<0 else "Right")+"Clavicle"],J[("Left" if s<0 else "Right")+"UpperArm"]
    limb([v(0,9.72,-.7),cl+v(0,.02,-.2),sh*.6+cl*.4+v(0,.08,-.1),sh+v(0,.06,0)],[.05,.08,.09,.13],"trunk",3,.5)
    for k in range(5): # chest and back muscle, stretched thin, to the arm
        y=9.5-k*.16; tube([v(s*.07,y+.02,cy(y)-dp(y)*.96),v(s*.34,y+.16,cy(y)-dp(y)*.86),sh+v(-s*.12,-.02-.05*k,-.1)],[.02,.05,.07],"trunk",wob=.3)
        y=9.7-k*.24; tube([v(s*.04,y,cy(y)+dp(y)+.06),v(s*.36,y+.14,cy(y)+dp(y)*.84),sh+v(-s*.1,-.06*k+.04,.12)],[.03,.06,.08],"trunk",wob=.3)
    tube([v(0,10.35,-.72),v(s*.16,10.02,-.5),v(s*.42,10.03,-.42),sh+v(-s*.05,.12,0)],[.03,.06,.08,.1],"trunk",wob=.2)
tube([v(0,9.78,-.72),v(0,9.5,-.7),v(0,9.1,-.58),v(0,8.6,-.42),v(0,8.25,-.3)],[.05,.055,.045,.02],"trunk",wob=.3)
# neck and head
nk=J["Neck"]
limb([v(0,9.75,-.42),v(0,10.02,-.56),nk+v(0,-.02,0),nk+v(0,.22,-.16),nk+v(0,.42,-.3)],[.17,.115,.09,.085,.11],"neck",6,.55)
for i in range(5): # growths out of the back
    s=-1 if i%2 else 1; x=s*(.12+.09*i); p=v(x,9.95-.16*i,cy(9.8-.16*i)+dp(9.6-.16*i)+.02)
    tube([p-v(0,0,.12),p+v(s*.03,.14,.1),p+v(s*.1,.34,.1+.03*i),p+v(s*.07,.5+.05*(i%3),.2)],[.045,.032,.02,.005],"trunk",wob=.3)
me=bpy.data.meshes.new("raw"); me.from_pydata([B(p) for p in V],[],F); hi=bpy.data.objects.new("Hi",me); col.objects.link(hi)
bpy.context.view_layer.objects.active=hi
def mod(o,t,**k):
    m=o.modifiers.new("m",t)
    for a,b in k.items(): setattr(m,a,b)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="m")
mod(hi,"REMESH",mode="VOXEL",voxel_size=.0115,use_smooth_shade=True)
mod(hi,"SMOOTH",factor=.5,iterations=2)
# the head is its own smooth form: a long skull that narrows to a chin, nothing on it
HS=.8; hc=nk+v(0,.72,-.46); n=96; hv=[];hf=[]
for i in range(n+1):
    for k in range(n):
        t,a=math.pi*i/n,2*math.pi*k/n; c=math.cos(t); wd=.365*(1+.28*c-.16*c*c) ; d_=.47*(1+.24*c-.1*c*c)
        x,y,z=math.sin(t)*math.cos(a)*wd,c*.79,math.sin(t)*math.sin(a)*d_
        z+=-.16*(1-c)*.5+.07*(1+c)*.5 # chin forward, skull back
        x*=1+.05*math.sin(y*3); f=max(0,-math.sin(a)) # the front: where a face should be
        z+=.05*f*math.exp(-((y-.12)/.16)**2)*math.sin(t); z-=.018*f*math.exp(-((abs(x)-.13)/.06)**2-((y-.22)/.1)**2)
        p=v(x*.95,y,z)*HS; hv.append(hc+np.array(p))
for i in range(n):
    for k in range(n): hf.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
hm=bpy.data.meshes.new("head"); hm.from_pydata([B(p) for p in hv],[],hf); head=bpy.data.objects.new("HeadHi",hm); col.objects.link(head)
mod(head,"REMESH",mode="VOXEL",voxel_size=.0115,use_smooth_shade=True); mod(head,"SMOOTH",factor=.5,iterations=2)
# skin: long grain, pits, cracks
def skin(o,amt,crack):
    m=o.data; m.calc_loop_triangles(); nrm=np.array([q.normal[:] for q in m.vertices]); co=np.array([q.co[:] for q in m.vertices]); out=np.zeros(len(co)); cr=np.zeros(len(co))
    for i,p in enumerate(co):
        q=Vector((p[0]*7,p[1]*7,p[2]*2.2)); a=noise.fractal(q,.9,2.1,4); b=noise.fractal(Vector(p*13),.8,2,3)
        d=noise.voronoi(Vector((p[0]*6,p[1]*6,p[2]*1.7))+Vector((1,1,1))*.9*noise.noise(Vector(p*4)))[0]; e=max(0,1-(d[1]-d[0])/.05)*max(0,min(1,.5+2.2*noise.noise(Vector(p*1.6))))
        out[i]=amt*(.75*a+.35*b)-crack*e**1.5; cr[i]=e
    co=co+nrm*out[:,None]; m.vertices.foreach_set("co",co.ravel()); m.update(); at=m.attributes.new("crack","FLOAT","POINT"); at.data.foreach_set("value",cr)
skin(hi,.015,.010); skin(head,.006,.008)
# remember which strand group each bit came from
np.savez(os.path.join(OUT,"groups.npz"),V=np.array([B(p) for p in V]),G=np.array(G)); json.dump({k:list(x) for k,x in J.items()},open(os.path.join(OUT,"joints.json"),"w"))
print("HI",len(hi.data.polygons),len(head.data.polygons)); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"hi.blend"))
