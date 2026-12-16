# Night Shift - the seven become the Lamplighter. Run: blender -b out/soul.blend -P animate.py -- [stills t t t | video]
# Poses are authored as key poses per soul (hips, spine, head, hand and foot targets), solved with IK, then run through
# springs so heavy parts lead and hands, heads and cloth follow. Stage: well at 0, camera at -Y, he ends at (0,-4).
import bpy, math, os, sys, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"out"); A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["stills"]
S=bpy.context.scene; rig0=bpy.data.objects["Rig"]; FPS=30; END=24.4
def mp(t): return t  # key times are real seconds
R=math.radians; V=Vector
B={b.name:b for b in rig0.data.bones}; ORDER=[b.name for b in rig0.data.bones]
h0={n:b.head_local.copy() for n,b in B.items()}; t0={n:b.tail_local.copy() for n,b in B.items()}; M0={n:b.matrix_local.copy() for n,b in B.items()}
def rx(a):return Matrix.Rotation(R(a),3,"X")
def ry(a):return Matrix.Rotation(R(a),3,"Y")
def rz(a):return Matrix.Rotation(R(a),3,"Z")
def swing(Rp,n,d): # parent rotation, bone, new world direction
    return (Rp@(t0[n]-h0[n])).rotation_difference(d).to_matrix()@Rp
def ik(a,b,S_,T_,pole):
    d=T_-S_; L=max(d.length,.05); k=max(1.,L/((a+b)*.985)); a*=k;b*=k; u=d/L
    x=(a*a-b*b+L*L)/(2*L); y=math.sqrt(max(0,a*a-x*x)); p=pole-u*pole.dot(u); p=p.normalized() if p.length>1e-4 else V((0,0,1))
    return S_+u*x+p*y
ST={"a":(t0["ArmBL"]-h0["ArmL"]).length,"f":(t0["ForeBL"]-h0["ForeL"]).length,"t":(t0["LegBL"]-h0["LegL"]).length,"s":(t0["ShinBL"]-h0["ShinL"]).length}
# ---------- a pose -> every bone's world matrix
def solve(q,cl=None):
    out={}; hd={}
    def put(n,pos,Rm): out[n]=Matrix.Translation(pos)@Rm.to_4x4()@Matrix.Translation(-h0[n])@M0[n]; hd[n]=(pos,Rm)
    P=V(q["pel"]); Rp=rz(q["yaw"])@rx(q["pitch"])@ry(q["roll"]); put("Root",V((0,0,0)),Matrix.Identity(3)); put("Hips",P,Rp); st=q["st"]
    def on(parent,n,Rm,k=1.): p,r=hd[parent]; put(n,p+r@(h0[n]-h0[parent])*k,Rm)
    Rs=Rp@rz(q["tw"]*.4)@rx(q["sp"]*.45)@ry(q["sr"]*.5); on("Hips","Spine",Rs,st); Rc=Rs@rz(q["tw"]*.6)@rx(q["sp"]*.55)@ry(q["sr"]*.5); on("Spine","Chest",Rc,st)
    a=q["hd"]; Rn=Rc@rz(a[1]*.4)@rx(a[0]*.45)@ry(a[2]*.4); on("Chest","Neck",Rn,st); Rh=Rn@rz(a[1]*.6)@rx(a[0]*.55)@ry(a[2]*.6); on("Neck","Head",Rh,1+.6*(st-1)); on("Head","Jaw",Rh@rx(q["jaw"]))
    for s,n in ((1,"L"),(-1,"R")):
        T_=V(q["h"+n]); c=hd["Chest"][0]+Rc@(h0["Arm"+n]-h0["Chest"]); lift=max(-8,min(38,(Rc.transposed()@(T_-c)).z*16)); fwd=max(-15,min(25,-(Rc.transposed()@(T_-c)).y*10))
        Rk=Rc@rz(s*-fwd)@ry(-s*lift); on("Chest","Clav"+n,Rk); p,r=hd["Clav"+n]; Sh=p+r@(h0["Arm"+n]-h0["Clav"+n])
        pole=Rc@V((s*.75,.45,-.75 if (T_-Sh).z<.6 else -.1)); E=ik(ST["a"],ST["f"],Sh,T_,pole)
        u=(E-Sh); Ra=swing(Rk,"Arm"+n,u); put("Arm"+n,Sh,Ra); put("ArmB"+n,Sh+u*.5,Ra); w=T_-E; Rf=swing(Ra,"Fore"+n,w); put("Fore"+n,E,Rf); put("ForeB"+n,E+w*.5,Rf)
        hdv=(Rf@(t0["Hand"+n]-h0["Hand"+n])).normalized(); palm=(Rf@V((-s,0,0))); cu=q["cu"]; ax=hdv.cross(palm).normalized(); gr=q["gr"]
        Rhand=Matrix.Rotation(R(gr),3,ax)@Rf; put("Hand"+n,T_,Rhand); on("Hand"+n,"Fing"+n,Matrix.Rotation(R(cu),3,ax)@Rhand)
        F=V(q["f"+n]); Hp=P+Rp@(h0["Leg"+n]-h0["Hips"]); kn=Rp@V((s*(.12+q["kn"]),-1,.15)); K=ik(ST["t"],ST["s"],Hp,F,kn)
        u=K-Hp; Rt=swing(Rp,"Leg"+n,u); put("Leg"+n,Hp,Rt); put("LegB"+n,Hp+u*.5,Rt); w=F-K; Rsn=swing(Rt,"Shin"+n,w); put("Shin"+n,K,Rsn); put("ShinB"+n,K+w*.5,Rsn)
        flat=rz(q["yaw"]); d=(flat@(t0["Foot"+n]-h0["Foot"+n])).lerp(w.normalized()*.5+flat@V((0,-.16,0)),q["toe"]); put("Foot"+n,F,swing(Rsn,"Foot"+n,d))
    if cl is not None:
        for i in range(6):
            pr=Rp
            for k in range(3): n=f"Cl{i}{k}"; pr=swing(pr,n,cl[i][k+1]-cl[i][k]); put(n,cl[i][k],pr)
    return out,hd
# ---------- key poses
ANG=[180+360/7*k for k in (-3,-2,-1,0,1,2,3)]; ROLE=["legL","armL","back","head","front","armR","legR"]
BASE=dict(yaw=0,pitch=0,roll=0,st=1,sp=0,sr=0,tw=0,hd=(0,0,0),jaw=0,gr=8,cu=18,kn=0,toe=1)
def L(x,y,z): return ("L",(x,y,z))
def W(x,y,z): return ("W",(x,y,z))
def hands(x,y,z): return dict(hL=L(x,y,z),hR=L(-x,y,z))
def feet(x,y,z,d=.0): return dict(fL=L(x,y,z+d),fR=L(-x,y+d*.7,z-d))
def track(i):
    a=R(ANG[i]); out=V((math.sin(a),-math.cos(a),0)); yaw0=(ANG[i]+180); role=ROLE[i]; s=1 if i in(0,1,2) else -1   # which side of him
    K=[]; add=lambda t,**k:K.append((t,k)); P=lambda r,z,dx=0:tuple(out*r+V((dx,0,z)))
    far=(yaw0+180)%360-180
    d=[.0,.55,.2,.8,.35,.65,.1][i]; tilt=[9,-12,7,-6,11,-8,-10][i]
    add(0,pel=P(5.9,-3.2),yaw=far,pitch=50,sp=95,hd=(50,0,0),**hands(.35,-.75,.2),**feet(.25,-.1,-1.2),toe=1)
    add(d+.4,pel=P(5.9,-3.0),yaw=far,pitch=50,sp=95,hd=(50,0,0),**hands(.35,-.75,.2),**feet(.25,-.1,-1.2),toe=1)
    add(d+1.9,pel=P(5.9,1.4),yaw=far,pitch=26,sp=75,hd=(48,0,tilt),**hands(.45,-.55,-.3),**feet(.2,.25,-2.2,.15))
    add(d+3.3,pel=P(5.85,3.75),yaw=far,pitch=2,sp=34,hd=(52,tilt,tilt*1.6),sr=tilt*.5,**hands(.62,-.12,-.75),**feet(.14,.12,-2.95,.08))
    add(5.4,pel=P(5.8,3.85),yaw=far,pitch=2,sp=30,hd=(54,-tilt,-tilt*1.8),sr=-tilt*.5,**hands(.6,-.2,-.72),**feet(.14,.2,-2.9,-.08))
    add(6.6+d*.4,pel=P(5.7,3.9),yaw=far,pitch=3,sp=6,hd=(-14,0,tilt*1.5),jaw=10,**hands(.42,-1.65,1.05),cu=-6,gr=-14,**feet(.14,.25,-2.85,.1))
    y=7.5+d*.12
    add(y,pel=P(5.65,3.9),yaw=far,pitch=0,sp=2,hd=(-18,0,tilt),jaw=14,**hands(.36,-1.75,1.2),cu=-8,gr=-16,**feet(.14,.2,-2.9,.1))
    add(y+.16,pel=P(5.1,4.0),yaw=far,pitch=30,sp=22,hd=(-46,0,-tilt*2),jaw=30,**hands(.2,-2.3,1.0),cu=-12,gr=-22,**feet(.2,1.0,-2.75,.2))   # the pull
    add(y+.75,pel=P(5.35,3.75),yaw=far,pitch=10,sp=-16,hd=(-38,tilt,tilt*2),jaw=34,**hands(.2,-2.35,1.25),cu=-14,gr=-20,**feet(.35,-.55,-2.85,.15)) # they fight it
    add(y+1.25,pel=P(5.0,3.6),yaw=far,pitch=24,sp=-6,hd=(-30,-tilt,-tilt*2),jaw=34,**hands(.15,-2.45,1.05),cu=-14,gr=-20,**feet(.35,-.2,-2.95,-.2))
    g=y+1.3
    def fly(t,pos,z,yaw,hL,hR): add(t,pel=(pos[0],pos[1],z),yaw=yaw,pitch=58,sp=12,hd=(-52,tilt,tilt*2),jaw=36,hL=hL,hR=hR,cu=-5,gr=-10,**feet(.22,1.05,-2.45,.25))
    X=lambda x:s*x
    # after the pull everything is planted: a limb keeps its hold until it is moved, so weight reads. go() = only what changes
    now=dict(cu=20)
    def go(t,**k): now.update(k); add(t,**dict(now))
    def up(dz,dx=0,dy=0): p=now["pel"]; return (p[0]+dx,p[1]+dy,p[2]+dz)
    def rung(t,dz,hand,hold,foot,step,q=1.,lean=8):   # reach, grip, heave, foot. One limb at a time
        sg=1 if hand=="hL" else -1
        go(t); go(t+.26*q,pel=up(-.06),hd=(-34,-sg*12,sg*8),sr=-sg*lean,jaw=14,**{hand:W(*hold)}); go(t+.42*q,pel=up(-.07),cu=60)
        go(t+.80*q,pel=up(dz+.13),sr=sg*lean*.6,hd=(-14,sg*10,-sg*10),jaw=34); go(t+1.06*q,pel=up(-.10),jaw=20,**{foot:W(*step)}); return t+1.2*q
    def slip(t,hand,drop):   # a hand comes off, the weight drops onto the other arm, he hangs, then grabs again
        sg=1 if hand=="hL" else -1; h=now[hand][1]; z0=now["pel"]
        go(t); go(t+.2,pel=up(-drop,sg*.12),sr=sg*24,hd=(-40,sg*20,sg*26),jaw=40,cu=10,**{hand:W(h[0]+sg*.5,h[1]-.25,h[2]-2.1)}); go(t+.42,pel=up(.1)); go(t+.75,pel=up(-.08),sr=sg*14)
        go(t+1.0,cu=62,**{hand:W(*h)}); go(t+1.4,pel=z0,sr=-sg*4,hd=(-20,0,0),jaw=26); return t+1.55
    if role[:3]=="leg":
        e=.12 if s<0 else 0
        fly(g+.38,(out*4.9).lerp(V((X(1.4),-4.2,0)),.45),2.7,far,W(X(1.2),-4.6,1.2),W(X(.9),-4.6,1.3))
        go(g+.8,pel=(X(1.7),-4.4,1.15),yaw=X(75),pitch=62,sp=34,hd=(30,0,0),jaw=40,hL=W(X(1.0),-4.4-.45*s,.18),hR=W(X(1.0),-4.4+.45*s,.18),fL=W(X(2.5),-4.4-.3*s,.3),fR=W(X(2.8),-4.4+.3*s,.3),toe=.2,kn=.3,gr=-30,cu=0)   # thrown down on hands and knees
        go(g+1.15,pel=up(.12)); go(g+1.45,hL=W(X(.35),-4.2-.4*s,.18),hd=(-20,0,0)); go(g+1.75,pel=(X(1.1),-4.2,1.25),fR=W(X(1.5),-4.15+.25*s,.28)); go(g+2.05,hR=W(X(.2),-4.2+.4*s,.18),fL=W(X(.75),-4.1-.22*s,.28))
        go(g+2.4+e,pel=(X(.75),-4.1,1.5),pitch=50,sp=50,fR=W(X(.62),-4.1+.22*s,.28),hd=(10,0,0)); go(g+2.65+e,hL=W(X(.62),-4.0-.32*s,1.9),hR=W(X(.62),-4.0+.32*s,1.9),cu=40,gr=0)
        go(g+3.3+e,pel=(X(.66),-4.05,3.0),pitch=22,sp=44,hd=(-10,X(-15),0),jaw=34)                       # gets up
        go(g+3.6+e,pel=(X(.72),-4.05,2.55),pitch=32,sp=50); go(g+3.95+e,pel=up(.04))                       # a leg gives, he catches it
        go(g+4.6+e,pel=(X(.6),-4.0,3.75),pitch=8,sp=26,hL=W(X(.42),-4.0-.34*s,5.9),hR=W(X(.48),-4.0+.34*s,5.6),gr=10)
        for k,(tt,dz) in enumerate([(13.75,.34),(14.95,.26),(16.1,.36),(17.6,.3),(18.9,.28),(20.6,.25)]):   # every body that climbs on is weight
            z=3.82+.04*k; wide=.16 if 2<k<5 else 0; kf={} if k!=3 else dict(fL=W(X(.85),-4.1-.2*s,.28)); now.update(kf); go(tt-.2+e,pel=(X(.56-.03*k+wide),-4.0,z)); go(tt+.16+e,pel=(X(.6-.03*k+wide),-4.0,z-dz),sp=30,sr=X(6),hd=(14,X(-20),X(8)),jaw=36); go(tt+.7+e,pel=(X(.55-.03*k+wide),-3.98,z+.02),sp=14,sr=0,hd=(-6,X(-25),0),jaw=24)
        go(22.1,pel=(X(.31),-3.95,4.08),yaw=X(72),pitch=0,sp=5,hd=(0,X(-20),0),jaw=20,st=1.08,hL=W(X(.2)+.1,-4.1,6.9),hR=W(X(.2)-.1,-4.1,7.0),cu=65,gr=15,fL=W(X(.3)+.03,-4.05,.3),fR=W(X(.3)-.03,-3.95,.3),toe=.2); go(24.5)
    elif role=="front":
        fly(g+.4,(-2.6,-.6,0),4.6,200,W(-1.6,-3.4,3.6),W(-2.2,-3.4,3.9))
        go(g+.86,pel=(-1.1,-6.1,1.2),yaw=150,pitch=55,sp=46,hd=(34,0,10),jaw=40,hL=W(-.9,-5.4,.18),hR=W(-.35,-5.5,.18),fL=W(-1.6,-6.5,.3),fR=W(-1.1,-6.8,.3),kn=.4,toe=.2,gr=-30,cu=0)
        go(g+1.3,pel=up(.1)); go(g+1.9,hd=(-30,10,0)); go(g+2.3,pel=(-.7,-5.8,1.8),fR=W(-.5,-5.9,.28),hL=W(-.6,-5.2,1.0),hR=W(-.1,-5.2,1.0),pitch=44); go(g+2.6,pel=(-.35,-5.4,2.2),yaw=172,pitch=24,sp=26,fL=W(-.55,-5.1,.28),gr=0)
        t=g+3.0; t=rung(t,.75,"hR",(.42,-4.45,4.9),"fL",(-.55,-4.55,1.5)); t=rung(t,.95,"hL",(-.42,-4.45,5.9),"fR",(.5,-4.5,2.5))
        go(t,pel=up(0,.2,.6)); t=rung(t+.05,1.05,"hR",(.4,-4.35,7.1),"fL",(-.5,-4.5,3.3)); t=slip(t,"hL",.7); t=rung(t,1.0,"hL",(-.45,-4.25,8.3),"fR",(.42,-4.5,4.0),.9)
        go(t+.45,pel=(0,-4.5,6.3),yaw=90,pitch=0,sp=0,hR=W(.7,-4.2,8.9)); go(t+.95,pel=(0,-4.4,6.65),yaw=14,hL=W(.74,-4.15,9.5),hR=W(-.74,-4.15,9.5),hd=(-40,0,14),jaw=40,sp=-10,fL=W(.16,-4.4,3.7),fR=W(-.14,-4.4,3.6),toe=1,kn=.05)   # turns round: he is the chest
        go(t+1.6,pel=up(-.12),hd=(20,8,-14),sp=6); go(t+2.2,pel=(0,-4.3,6.75),yaw=0,hd=(-34,-8,-10),sp=-10,st=1.1); go(21.2,pel=(0,-4.1,6.75),pitch=0,sp=0,hd=(10,0,-4),jaw=34,st=1.22,hL=W(.6,-4.05,9.8),hR=W(-.6,-4.05,9.8),cu=72,fL=W(.2,-4.05,4.2),fR=W(-.2,-4.05,4.2)); go(24.5)
    elif role=="back":
        fly(g+.35,(1.9,.4,0),4.7,20,W(.9,-1.6,3.4),W(.3,-1.8,3.6))
        go(g+.78,pel=(.55,-1.9,3.2),yaw=0,pitch=52,sp=48,hd=(26,0,-10),jaw=38,hL=W(1.0,-2.75,2.4),hR=W(.1,-2.9,2.4),fL=W(1.2,-2.0,2.4),fR=W(.2,-2.1,2.4),kn=.6,toe=.2,gr=-30,cu=20)   # lands on the rim of the well
        go(g+1.3,pel=up(.1)); go(g+2.6,pel=up(.12),hd=(-24,0,8)); go(g+3.1,pel=(.35,-2.5,3.9),pitch=26,sp=28,hL=W(.5,-3.5,4.4),hR=W(-.1,-3.5,4.2),gr=0,fL=W(.75,-2.75,2.4),fR=W(.0,-2.8,2.4))
        t=g+3.9; t=rung(t,.85,"hR",(-.42,-3.6,6.1),"fL",(.5,-3.4,3.2)); t=rung(t,1.0,"hL",(.45,-3.65,7.1),"fR",(-.45,-3.4,4.0)); go(t+.1,pel=up(0,-.3,-.5)); t=rung(t+.15,.95,"hR",(-.42,-4.0,8.3),"fL",(.35,-3.5,4.3))
        go(t+.5,pel=(0,-3.45,6.8),pitch=8,sp=26,hL=W(.3,-4.75,7.9),cu=50,gr=20); go(t+1.0,hR=W(-.32,-4.75,8.4),hd=(20,0,18),fR=W(-.35,-3.5,4.3),toe=1); go(t+2.2,pel=up(-.14),hd=(6,0,-12)); go(21.2,pel=(0,-3.8,6.9),pitch=2,sp=12,hd=(20,0,6),jaw=20,st=1.18,hL=W(.1,-4.4,8.3),hR=W(-.12,-4.4,8.6),fL=W(.2,-3.9,4.4),fR=W(-.2,-3.9,4.4)); go(24.5)
    elif role[:3]=="arm":
        yw=X(-90); late=.2 if s<0 else 0; qk=.86 if s<0 else 1; A,Bh=("hL","hR") if s<0 else ("hR","hL"); fa,fb=("fL","fR") if s<0 else ("fR","fL")
        fly(g+.4,(X(3.9),-2.6,0),3.6,far,W(X(2.6),-3.7,2.6),W(X(2.6),-4.1,2.6))
        go(g+.82,pel=(X(3.3),-4.2,1.15),yaw=yw,pitch=60,sp=40,hd=(30,0,0),jaw=40,**{A:W(X(2.5),-3.8,.18),Bh:W(X(2.5),-4.6,.18),fa:W(X(4.1),-3.9,.3),fb:W(X(4.3),-4.5,.3)},kn=.3,toe=.2,gr=-30,cu=0)
        go(g+1.4,pel=up(.1)); go(g+2.9+late,hd=(-32,0,10),jaw=14); go(g+3.4+late,**{fa:W(X(2.9),-3.9,.28)},pel=(X(2.9),-4.15,1.6),pitch=48); go(g+3.8+late,**{fb:W(X(2.2),-4.35,.28),A:W(X(1.9),-3.9,1.2),Bh:W(X(1.9),-4.4,1.2)},pel=(X(2.2),-4.1,2.2),pitch=32)
        go(g+4.2+late,**{fa:W(X(1.4),-3.85,.28)},pel=(X(1.6),-4.05,2.6),pitch=20,sp=20,gr=0); t=g+4.35+late
        t=rung(t,.9,A,(X(.75),-3.8,5.2),fb,(X(.95),-4.25,1.5),.9*qk); t=rung(t,1.0,Bh,(X(.72),-4.25,6.4),fa,(X(.95),-3.85,2.4),.9*qk)
        if s<0: t=slip(t,Bh,.6)
        t=rung(t,1.15,A,(X(.75),-3.85,7.7),fb,(X(.95),-4.2,3.4),.85*qk); t=rung(t,1.2,Bh,(X(.78),-4.15,9.0),fa,(X(1.0),-3.85,4.3),.8*qk)
        go(t+.3,**{A:W(X(.78),-3.88,9.85)}); go(t+.5,**{Bh:W(X(.8),-4.12,9.9)},cu=72)
        t=max(t,18.1); print('ARM',s,t); go(t+.6)
        go(t+.95,pel=(X(2.5),-4.0,7.3),sp=-6,pitch=40,hd=(-52,0,12),jaw=40,**{fa:W(X(4.35),-3.85,4.5),fb:W(X(4.1),-4.15,4.3)},toe=1,kn=.05)   # the feet let go: he swings out, an arm thrown wide
        go(t+1.25,pel=up(-.25)); go(t+1.6,pel=up(.2),hd=(-30,0,20)); go(t+2.25,pel=up(-.15),hd=(-46,0,4)); go(t+2.8,pel=(X(.95),-4.0,6.75),pitch=4,hd=(34,0,-10),**{fa:W(X(.85),-3.9,3.9),fb:W(X(.95),-4.1,3.8)}); go(t+3.2,pel=(X(1.2),-4.0,6.8),pitch=-6,**{fa:W(X(1.4),-3.9,4.0),fb:W(X(1.4),-4.1,3.9)})
        go(22.3,pel=(X(.99),-3.92,6.8),pitch=0,sp=0,hd=(25,0,0),jaw=0,st=1.1,**{A:W(X(.82),-3.75,9.9),Bh:W(X(.82),-3.8,9.9),fa:W(X(1.12),-4.0,4.05),fb:W(X(1.1),-4.05,4.0)},cu=78); go(24.5)
    else:
        fly(g+.45,(0,2.4,0),5.0,0,W(.3,.2,4.0),W(-.3,.2,4.2))
        go(g+.95,pel=(-.75,-1.7,3.1),yaw=0,pitch=56,sp=50,hd=(40,0,0),jaw=40,hL=W(-.35,-2.75,2.4),hR=W(-1.2,-2.6,2.4),fL=W(-.3,-1.9,2.4),fR=W(-1.4,-1.8,2.4),kn=.6,toe=.2,gr=-30,cu=20)
        go(g+1.5,pel=up(.1)); go(g+3.2,hd=(20,20,0)); go(g+4.6,pel=up(.1),hd=(-36,-10,0),jaw=10); go(14.7,pel=up(.05)); go(15.2,pel=(-.45,-2.3,3.95),pitch=26,sp=26,hL=W(.1,-3.3,4.8),hR=W(-.5,-3.3,4.6),gr=0,fL=W(-.05,-2.75,2.4),fR=W(-.85,-2.7,2.4))   # he waited for the others
        t=15.3; t=rung(t,.95,"hL",(.42,-3.1,6.4),"fR",(-.45,-2.95,3.7),.78); go(t,pel=up(0,.2,-.35)); t=rung(t+.04,1.15,"hR",(-.45,-3.2,7.7),"fL",(.42,-3.0,4.6),.78); t=rung(t,1.2,"hL",(.48,-3.4,9.0),"fR",(-.42,-3.0,5.4),.78)
        t=slip(t,"hR",.5); t=rung(t,1.2,"hR",(-.5,-3.6,9.9),"fL",(.38,-3.1,6.1),.75)
        go(t+.4,pel=(0,-3.2,8.85),pitch=22,sp=36,hL=W(.45,-4.3,10.0),hR=W(-.45,-4.3,10.1),fR=W(-.35,-3.2,6.3),hd=(8,0,12),toe=1); go(t+.9,pel=(0,-3.5,9.1),pitch=14,sp=40,hd=(44,0,-6),jaw=6,gr=20)
        go(21.5,pel=up(.02)); go(21.85,pel=(0,-3.65,9.2),pitch=8,sp=22,hd=(-20,0,10),jaw=44,st=1.05,hL=W(.3,-4.2,10.4),hR=W(-.3,-4.2,10.5),cu=45,gr=30,fL=W(.15,-3.8,6.7),fR=W(-.15,-3.8,6.7)); go(24.5)
    out_=[]; last=dict(BASE)
    for t,k in K:
        p=dict(BASE); p.update(k); out_.append((mp(t),p))
    return out_
KE=[track(i) for i in range(7)]
for K in KE:
    for (a,_),(b,_) in zip(K,K[1:]): assert b>a,(a,b)
def world(q,key):
    sp_,v=q[key]; 
    return np.array(v,float) if sp_=="W" else np.array((V(q["pel"])+rz(q["yaw"])@V(v))[:])
NUM=["yaw","pitch","roll","st","sp","sr","tw","jaw","gr","cu","kn","toe"]
def herm(p0,p1,m0,m1,u): return (2*u**3-3*u*u+1)*p0+(u**3-2*u*u+u)*m0+(-2*u**3+3*u*u)*p1+(u**3-u*u)*m1
def flat(p): return np.concatenate([np.array(p["pel"],float),np.array([p[n] for n in NUM],float),np.array(p["hd"],float),world(p,"hL"),world(p,"hR"),world(p,"fL"),world(p,"fR")])
TR=[]
for K in KE:
    t=np.array([k[0] for k in K]); X=np.array([flat(k[1]) for k in K])
    for c in range(1,len(X)):  # yaw the short way
        while X[c,3]-X[c-1,3]>180: X[c:,3]-=360
        while X[c,3]-X[c-1,3]<-180: X[c:,3]+=360
    m=np.zeros_like(X)
    for c in range(1,len(X)-1):
        d0=(X[c]-X[c-1])/(t[c]-t[c-1]); d1=(X[c+1]-X[c])/(t[c+1]-t[c]); m[c]=np.where(d0*d1>0,2*d0*d1/(d0+d1+1e-9*np.sign(d0+d1+1e-12)),0)
    TR.append((t,X,m))
def ev(i,t):
    T,X,m=TR[i]; c=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-2)); h=T[c+1]-T[c]; u=min(1,max(0,(t-T[c])/h)); return herm(X[c],X[c+1],m[c]*h,m[c+1]*h,u)
# ---------- simulate
OM=np.array([13]*3+[9,9,9,9,8,8,8,14,9,9,9,9]+[7.5]*3+[11]*6+[10]*6,float); ZE=np.array([.85]*3+[.8]*4+[.6]*3+[.7]+[.8]*4+[.42]*3+[.62]*6+[.75]*6,float)
def sm(x,a,b): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
TW=[]; rng=np.random.default_rng(5)
for i in range(7): TW.append([(t,rng.choice([-1,1]),rng.uniform(.6,1.2),rng.integers(0,3)) for t in np.sort(rng.uniform(3.0,7.2,4))]+[(t,rng.choice([-1,1]),rng.uniform(.4,.8),rng.integers(0,3)) for t in np.sort(rng.uniform(12,19,7))])
SUB=2; frames=int(END*FPS); FR=[]
def q_of(x,i,t):
    q={"pel":x[:3].copy()}; 
    for k,n in enumerate(NUM): q[n]=float(x[3+k])
    q["hd"]=list(x[15:18]); q["hL"],q["hR"],q["fL"],q["fR"]=x[18:21],x[21:24],x[24:27],x[27:30]
    # breath, float, shaking with strain
    strain=sm(t,7.4,8)*(1-sm(t,21,22.5)); n=lambda f,k:noise.noise(V((t*f,i*7.3+k*3.1,k)))
    q["pel"]=q["pel"]+np.array([.06*n(.5,1),.06*n(.5,2),.09*n(.6,3)])*(1 if t<7.5 else .4)+strain*.035*np.array([n(8,4),n(8,5),n(7,6)])
    q["hd"][0]+=7*n(.7,7)+strain*7*n(5,8); q["hd"][2]+=8*n(.6,9)+strain*9*n(4.3,10); q["sr"]+=5*n(.5,11)+strain*5*n(2.6,12); q["tw"]+=6*n(.45,13)+strain*8*n(2.1,14); q["sp"]+=4*n(1.1,15); q["jaw"]=max(0,q["jaw"]+strain*8*n(3,16))
    for h,k in (("hL",17),("hR",20)): q[h]=q[h]+np.array([n(.8,k),n(.8,k+1),n(.8,k+2)])*.09*(1 if t<7.5 else .3)+strain*.03*np.array([n(9,k),n(9,k+1),n(9,k+2)])
    return q
for i in range(7):
    x=ev(i,0); v=np.zeros_like(x); cl=None; pv=None; tr=[]
    for f in range(frames):
        for s_ in range(SUB):
            t=(f+s_/SUB)/FPS; dt=1/FPS/SUB; tgt=ev(i,t)
            a=OM**2*(tgt-x)-2*ZE*OM*v
            for (tt,sg,am,kd) in TW[i]:
                if tt<=t<tt+.07:
                    if kd==0: a[17]+=sg*am*9000; a[15]-=am*5000
                    elif kd==1: a[16]+=sg*am*9000; a[8]+=sg*am*3500
                    else: a[18:21]+=np.array([.3*sg,.2,1])*am*190; a[15]-=am*4000
            v=v+a*dt; x=x+v*dt
            q=q_of(x,i,t); M,hd=solve(q)
            P,Rm=hd["Hips"]; an=[P+Rm@(h0[f"Cl{c}0"]-h0["Hips"]) for c in range(6)]; LN=[[(t0[f"Cl{c}{k}"]-h0[f"Cl{c}{k}"]).length for k in range(3)] for c in range(6)]
            rest=[[P+Rm@((t0[f"Cl{c}{k}"])-h0["Hips"]) for k in range(3)] for c in range(6)]
            if cl is None: cl=[[an[c]]+[r.copy() for r in rest[c]] for c in range(6)]; pv=[[p.copy() for p in c] for c in cl]
            for c in range(6):
                cl[c][0]=an[c]
                for k in range(3):
                    p=cl[c][k+1]; vel=(p-pv[c][k+1])*.965; pv[c][k+1]=p.copy(); wind=V((noise.noise(V((t*.6,c,i))),noise.noise(V((t*.6,c+9,i))),.0))*1.6
                    p=p+vel+(V((0,0,-5.0))+wind+(rest[c][k]-p)*(34-9*k))*dt*dt; d=p-cl[c][k]; cl[c][k+1]=cl[c][k]+d.normalized()*LN[c][k]
                    if cl[c][k+1].z<.05 and t>3.4: cl[c][k+1].z=.05
        M,hd=solve(q,[[p.copy() for p in c] for c in cl]); tr.append(({n:m for n,m in M.items()},hd["Chest"][0].copy()))
    FR.append(tr); print("SIM",i,flush=True)
# ---------- bake for Roblox: see the header of TapeSouls (ModuleScript) for the layout
if A[0]=="bake":
    import struct,base64
    QB=["Hips","Spine","Chest","Neck","Head","ClavL","ArmL","ForeL","HandL","FingL","ClavR","ArmR","ForeR","HandR","FingR","LegL","ShinL","FootL","LegR","ShinR","FootR"]; CB=[f"Cl{i}{k}" for i in range(6) for k in range(3)]
    def q32(m):
        q=m.to_quaternion().normalized(); c=[q.x,q.z,-q.y,q.w]; k=max(range(4),key=lambda j:abs(c[j])); s_=-1 if c[k]<0 else 1; v=k; 
        for j in range(4):
            if j!=k: v=(v<<10)|int(round((c[j]*s_/math.sqrt(.5)+1)*511.5))
        return v
    N=360; raw=bytearray(); D0={n:M0[n].inverted() for n in ORDER}
    for i in range(7):
        for pas in (0,1):
            for k in range(N):
                if pas and k%2: continue
                M=FR[i][k*2][0]; D={n:M[n]@D0[n] for n in M}
                loc=lambda n:(D[PAR_[n]].inverted()@D[n]).to_3x3() if PAR_[n] else D[n].to_3x3()
                PAR_={n:(B[n].parent.name if B[n].parent else None) for n in ORDER}
                if pas==0:
                    for n in QB: raw+=struct.pack("<I",q32(loc(n)))
                    p=M["Hips"].translation; raw+=struct.pack("<hhh",*(int(round(v*1000)) for v in (p.x,p.z,-p.y)))
                    ln=lambda a,b:(M[b].translation-M[a].translation).length/(h0[b]-h0[a]).length
                    ks=[ln("Hips","Spine"),ln("Neck","Head")]+[ln(a+s_,b+s_) for s_ in "LR" for a,b in (("Arm","Fore"),("Fore","Hand"),("Leg","Shin"),("Shin","Foot"))]
                    jw=loc("Jaw").to_euler().x; raw+=bytes([min(255,max(0,int(round((v-.9)*100)))) for v in ks]+[min(255,max(0,int(round(abs(math.degrees(jw))*3)))),0])
                else:
                    for n in CB: raw+=struct.pack("<I",q32(loc(n)))
    print("BAKE frames",N,"bytes",len(raw),"per frame",len(QB)*4+6+12); open(os.path.join(OUT,"souls.b64"),"w").write(base64.b64encode(bytes(raw)).decode()); sys.exit(0)
# ---------- stage
for o in list(S.collection.objects):
    if o.type in("LIGHT","CAMERA"): bpy.data.objects.remove(o)
body,shr=bpy.data.objects["Body"],bpy.data.objects["Shroud"]
def tint(o):  # object colour drives pale -> black, alpha fades it
    m=o.data.materials[0]; t=m.node_tree; b=t.nodes["Principled BSDF"]; lk=[l for l in t.links if l.to_socket==b.inputs["Base Color"]][0]; src=lk.from_socket
    oi=t.nodes.new("ShaderNodeObjectInfo"); x=t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; t.links.new(src,x.inputs[6]); t.links.new(oi.outputs["Color"],x.inputs[7]); t.links.new(x.outputs[2],b.inputs["Base Color"])
    mu=t.nodes.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=b.inputs["Alpha"].default_value; t.links.new(oi.outputs["Alpha"],mu.inputs[0]); t.links.new(mu.outputs[0],b.inputs["Alpha"])
tint(body); tint(shr)
SO=[]
for i in range(7):
    r=rig0.copy(); S.collection.objects.link(r); os_=[]
    for o in (body,shr): n=o.copy(); S.collection.objects.link(n); n.parent=r; n.modifiers["Armature"].object=r; os_.append(n)
    SO.append((r,os_))
for o in (rig0,body,shr): o.hide_render=True; o.hide_viewport=True
RL={n:((M0[b.parent.name].inverted()@M0[n]) if b.parent else M0[n]).inverted() for n,b in B.items()}
PAR={n:(b.parent.name if b.parent else None) for n,b in B.items()}
def basis(M): return {n:RL[n]@((M[PAR[n]].inverted()@M[n]) if PAR[n] else M[n]) for n in ORDER}
def matte(n,c,r=.95,a=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Alpha"].default_value=a; return m
def cube(c,s,m): bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; o.data.materials.append(m); return o
ST_=matte("stone",(.12,.125,.12)); cube((0,0,-.5),(28,28,1),ST_); cube((0,14,7.5),(28,.6,15),ST_); cube((-14,0,7.5),(.6,28,15),ST_); cube((14,0,7.5),(.6,28,15),ST_); cube((0,0,15.5),(28,28,1),matte("roof",(.04,.04,.04)))
bpy.ops.mesh.primitive_cylinder_add(radius=3.2,depth=2.3,location=(0,0,1.15),vertices=24); bpy.context.object.data.materials.append(ST_)
bpy.ops.mesh.primitive_cylinder_add(radius=2.4,depth=.1,location=(0,0,2.31),vertices=24); bpy.context.object.data.materials.append(matte("hole",(.002,.002,.002)))
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.006,.008,.008,1)
def PL(p,e,c,r=.4): l=bpy.data.lights.new("l","POINT"); l.energy=e; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new("l",l); o.location=p; S.collection.objects.link(o); return l
back=PL((0,10,6),2600,(.75,.95,.95),1); key=PL((-6,-11,8),800,(.75,.92,.95),1); PL((6,-9,3),160,(1,.85,.7),1)
# his outline (stand-in for the game's own model)
HIM={"r":(0,-4,6.68),"c":(0,-4,9.9),"n":(0,-4.2,10.4),"h":(0,-4.4,11.1),"t":(0,-4.35,11.7)}; pts=[];rad=[];ed=[]
def chain(ps,rs,at=None):
    a=at
    for p,r in zip(ps,rs): pts.append(p); rad.append(r); k=len(pts)-1; (ed.append((a,k)) if a is not None else None); a=k
    return a
r0=chain([(0,-4,6.68),(0,-4,8.2),(0,-4,9.8)],[.42,.36,.44]); chain([(0,-4.2,10.4),(0,-4.4,10.8),(0,-4.45,11.2),(0,-4.4,11.6),(0,-4.4,11.9)],[.17,.3,.34,.36,.4],2)
for s in (1,-1):
    chain([(s*.8,-4,9.9),(s*.98,-3.8,7.7),(s*1.13,-3.9,5.55),(s*1.16,-4,4.9),(s*1.1,-4,4.1)],[.2,.15,.12,.13,.04],2); chain([(s*.27,-4,6.5),(s*.29,-3.95,3.7),(s*.3,-4.05,.4),(s*.32,-4.5,.12)],[.32,.22,.14,.14],0)
hm=bpy.data.meshes.new("him"); hm.from_pydata(pts,ed,[]); him=bpy.data.objects.new("him",hm); S.collection.objects.link(him); sk=him.modifiers.new("s","SKIN"); him.modifiers.new("u","SUBSURF").render_levels=2
for v_,r in zip(hm.skin_vertices[0].data,rad): v_.radius=(r,r)
hm.materials.append(matte("black",(.004,.004,.005),.8))
# soft smoke cards
def smat(n,c,st):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new("ShaderNodeOutputMaterial"); mx=t.nodes.new("ShaderNodeMixShader"); tr=t.nodes.new("ShaderNodeBsdfTransparent"); em=t.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(*c,1)
    tc=t.nodes.new("ShaderNodeTexCoord"); g=t.nodes.new("ShaderNodeTexGradient"); g.gradient_type="QUADRATIC_SPHERE"; mp=t.nodes.new("ShaderNodeVectorMath"); mp.operation="SCALE"; mp.inputs[3].default_value=2; t.links.new(tc.outputs["Object"],mp.inputs[0]); t.links.new(mp.outputs[0],g.inputs[0])
    nt=t.nodes.new("ShaderNodeTexNoise"); nt.inputs["Scale"].default_value=3.2; nt.inputs["Detail"].default_value=5; oi=t.nodes.new("ShaderNodeObjectInfo"); ad=t.nodes.new("ShaderNodeVectorMath"); ad.operation="ADD"; t.links.new(tc.outputs["Object"],ad.inputs[0]); t.links.new(oi.outputs["Random"],ad.inputs[1]); t.links.new(ad.outputs[0],nt.inputs["Vector"])
    rp=t.nodes.new("ShaderNodeMapRange"); rp.inputs[1].default_value=.34; rp.inputs[2].default_value=.66; t.links.new(nt.outputs[0],rp.inputs[0])
    a=t.nodes.new("ShaderNodeMath"); a.operation="MULTIPLY"; t.links.new(g.outputs[1],a.inputs[0]); t.links.new(rp.outputs[0],a.inputs[1]); b=t.nodes.new("ShaderNodeMath"); b.operation="MULTIPLY"; t.links.new(a.outputs[0],b.inputs[0]); t.links.new(oi.outputs["Alpha"],b.inputs[1]); c2=t.nodes.new("ShaderNodeMath"); c2.operation="MULTIPLY"; c2.inputs[1].default_value=st; c2.use_clamp=True; t.links.new(b.outputs[0],c2.inputs[0])
    t.links.new(c2.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); m.surface_render_method="BLENDED"; return m
bpy.ops.mesh.primitive_plane_add(size=1); card=bpy.context.object.data; bpy.data.objects.remove(bpy.context.object)
cb=card.copy(); cb.materials.append(smat("smk",(.002,.002,.0025),2.2)); cf=card.copy(); cf.materials.append(smat("fog",(.10,.125,.12),.55))
SMK=[bpy.data.objects.new(f"k{i}",cb) for i in range(170)]; FOG=[bpy.data.objects.new(f"f{i}",cf) for i in range(46)]
for o in SMK+FOG: S.collection.objects.link(o)
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera=cam; cam.data.sensor_fit="VERTICAL"
def lerpk(t,ks):
    for (a,va),(b,vb) in zip(ks,ks[1:]):
        if t<=b: k=sm(t,a,b); return tuple(x+(y-x)*k for x,y in zip(va,vb))
    return ks[-1][1]
CAM=[(0,(.9,-13.2,5.0, 0,0,2.6,58)),(6.5,(.3,-12.2,4.2, 0,0,3.8,56)),(9.0,(.2,-13.0,3.2, 0,-2,3.2,58)),(12.4,(-2.6,-13.2,2.4, 0,-4,3.9,57)),(17.2,(2.2,-13.4,2.4, 0,-4,5.7,64)),(21,(.7,-13.8,3.2, 0,-4,6.3,70)),(29,(.5,-13.7,3.4, 0,-4,6.2,70))]
DARK={"legL":20.6,"legR":20.8,"front":21.4,"back":21.0,"armL":21.5,"armR":21.6,"head":22.0}
import random
def smoke(t):
    n=0; 
    for k,o in enumerate(SMK):
        rd=random.Random(k*31+7); life=rd.uniform(1.6,2.6); ph=(t/life+rd.random()); cyc=int(ph); u=ph-cyc; rd2=random.Random(k*977+cyc*13); tb=t-u*life; alive=(.12*sm(tb,9,12)+.2*sm(tb,16,19)+.68*sm(tb,20.2,22))*(1-sm(t,23.6,24.2)); 
        if rd2.random()>alive or t<8.6: o.hide_render=True; continue
        top=4.5+7.5*sm(tb,11,18.5); z=rd2.uniform(.2,top); a=rd2.uniform(0,6.28)+u*(1.6+rd2.random())*(1 if k%3 else -1); rr=(.5+.9*rd2.random())*(1.1-.35*u)*(1-sm(t,20.9,21.8)*.9)
        o.hide_render=False; o.location=(math.sin(a)*rr,-4-math.cos(a)*rr*.8,z+u*1.2); sz=(1.0+1.5*u)*(1+.5*rd2.random()); o.scale=(sz,sz*1.35,1); o.color=(1,1,1,math.sin(math.pi*u)**.7*(.55+.45*sm(t,16,19.5))); o.rotation_euler=cam.rotation_euler; o.rotation_euler.rotate_axis("Z",a+k)
    for k,o in enumerate(FOG):
        rd=random.Random(k*17+3); life=rd.uniform(7,11); ph=t/life+rd.random(); cyc=int(ph); u=ph-cyc; rd2=random.Random(k*53+cyc); x=rd2.uniform(-11,11); y=rd2.uniform(-8,11); o.location=(x+u*2*(rd2.random()-.5),y,rd2.uniform(.4,1.7)); s_=rd2.uniform(5,9); o.scale=(s_,s_*.5,1); o.color=(1,1,1,math.sin(math.pi*u)); o.rotation_euler=cam.rotation_euler
def frame(f):
    t=f/FPS; c=lerpk(t,CAM); sh_=.05*sm(t,7.5,7.7)*(1-sm(t,9,17)*.7); cam.location=V(c[:3])+V((noise.noise(V((t*3,0,0))),noise.noise(V((t*3,5,0))),noise.noise(V((t*3,9,0)))))*(.05+sh_*3); cam.rotation_euler=(V(c[3:6])-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.angle=R(c[6])
    for i,(r,os_) in enumerate(SO):
        bs=basis(FR[i][f][0])
        for n,m in bs.items(): r.pose.bones[n].matrix_basis=m
        k=1-.985*sm(t,DARK[ROLE[i]]-1.4,DARK[ROLE[i]]+1.8); al=sm(t,.3,1.5)*(1-sm(t,23.1,23.8))
        for j,o in enumerate(os_): o.color=(k,k,k,al*(1 if j==0 else 1-.55*(1-k))); o.hide_render=al<.01
    him.hide_render=t<22.8; key.energy=800+900*sm(t,9.5,11)-1400*sm(t,20.5,22.4)+700*sm(t,23.4,24.3)
    smoke(t)
S.render.engine="BLENDER_EEVEE"; S.eevee.taa_render_samples=12; S.render.resolution_x=640; S.render.resolution_y=480; S.view_settings.exposure=.6
bpy.context.preferences.edit.use_global_undo=False
if A[0]=="stills":
    for s_ in A[1:]: frame(int(float(s_)*FPS)); S.render.image_settings.file_format="PNG"; S.render.filepath=os.path.join(OUT,f"t_{float(s_):05.2f}.png"); bpy.ops.render.render(write_still=True); print("SHOT",s_,flush=True)
else:
    os.makedirs(os.path.join(OUT,"fr"),exist_ok=True); st=int(A[1]) if len(A)>1 else 2
    for k,f in enumerate(range(0,int(23.6*FPS),st)): frame(f); S.render.filepath=os.path.join(OUT,"fr",f"{k:04d}.png"); bpy.ops.render.render(write_still=True)
