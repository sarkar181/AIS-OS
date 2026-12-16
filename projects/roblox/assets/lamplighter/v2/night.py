# the game's own poses (CrawlGait, ConductorBones.hunch) on the new body. blender -b out/low.blend -P poses.py
import bpy,json,os,math,sys
import numpy as np
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"out"); S=bpy.context.scene
rig=json.load(open(os.path.join(H,"rig.json"))); J={k:np.array(x) for k,x in json.load(open(os.path.join(OUT,"joints.json"))).items()}
R=bpy.data.objects["Rig"]
def M(x=0,y=0,z=0,p=(0,0,0)): # fromEulerAnglesYXZ
    cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); m=np.eye(4); m[:3,:3]=Y@X@Z; m[:3,3]=p; return m
rest={};
for n,b in rig.items(): m=np.eye(4); m[:3,:3]=np.array(b["cf"][3:]).reshape(3,3); m[:3,3]=J[n]; rest[n]=m
MAP={"RootJoint":"LowerTorso","Neck":"UpperTorso","HeadJoint":"Neck","LanternGrip":"Lantern"}
for a,s in (("L","Left"),("R","Right")):
    for k,n in {"Clavicle":"Clavicle","Shoulder":"UpperArm","Elbow":"LowerArm","Wrist":"Hand","Hip":"UpperLeg","Knee":"LowerLeg","Ankle":"Foot","ThumbBase":"Thumb1"}.items(): MAP[k+a]=s+n
    for i,f in enumerate(("Index","Middle","Ring","Pinky")):
        for q,k in enumerate(("Knuckle","FingerJoint","FingerTip")): MAP[f"{k}{i+1}{a}"]=f"{s}{f}{q+1}"
class Rig:
    def __init__(s): s.T={}
    def get(s,j): return s.T.get(j,np.eye(4))
    def set(s,j,m): s.T[j]=m
    def world(s,bone,own=True):
        p=rig[bone]["parent"]; base=s.world(p)@np.linalg.inv(rest[p]) if p in rig else np.eye(4); m=base@rest[bone]
        if own:
            j=next((k for k,v in MAP.items() if v==bone),None)
            if j in s.T: q=np.eye(4); q[:3,:3]=rest[bone][:3,:3]; m=m@q.T@s.T[j]@q
        return m
    def frame(s,j): m=s.world(MAP[j],False).copy(); m[:3,:3]=m[:3,:3]@rest[MAP[j]][:3,:3].T; return m
def local(r,j,want): m=np.eye(4); m[:3,:3]=r.frame(j)[:3,:3].T@want[:3,:3]; return m
def ik(lu,lf,dx,dy):
    d=min(max(math.hypot(dx,dy),abs(lu-lf)+.01),lu+lf-.001); phi=math.atan2(dx,dy); c=lambda x:math.acos(max(-1,min(1,x)))
    return phi+c((lu*lu+d*d-lf*lf)/(2*lu*d)),phi-c((lf*lf+d*d-lu*lu)/(2*lf*d))
def cyc(p,d):
    if p<d: return 1-2*p/d,0
    q=(p-d)/(1-d); return -1+2*q*q*(3-2*q),math.sin(math.pi*q)
def crawl(ph,g,look):
    r=Rig(); L=lambda a,b:a+(b-a)*g; duty=L(.72,.36); wave=math.sin(2*math.pi*(ph-.15)); hump=.22*(1+.5*g*wave)
    r.set("RootJoint",M(-1.3+.16*g*wave,.07*g,0,(0,-2.4-.32*g*abs(math.sin(2*math.pi*ph)),0))); r.set("Neck",M(-.5-hump-.22*g*wave,.17*g*math.sin(2*math.pi*ph+.6),0,(0,.4,0)))
    for a,s in (("L",-1),("R",1)): r.set("Clavicle"+a,M(0,0,s*.35))
    SL={"HL":0,"FL":.25,"HR":.5,"FR":.75}; FA={"HL":0,"HR":.1,"FL":.5,"FR":.62}; ln=lambda a,b:np.linalg.norm(J[MAP[b]]-J[MAP[a]])
    for a,s in (("L",-1),("R",1)):
        kn=.4*(1+.3*s); x,up=cyc((ph+L(SL["H"+a],FA["H"+a]))%1,duty); fr=r.world(MAP["Hip"+a],False)[:3,3]; ah=-2.6+L(.8,1.4)*x
        t,h=ik(ln("Hip"+a,"Knee"+a)*math.cos(kn),ln("Knee"+a,"Ankle"+a),ah,fr[1]-(.15+up*L(.5,1.5)))
        r.set("Hip"+a,local(r,"Hip"+a,M(t,0,s*kn))); r.set("Knee"+a,M(h-t)); r.set("Ankle"+a,M(-h+up*.6-(.5*g*-x if up==0 and x<0 else 0)))
        x,up=cyc((ph+L(SL["F"+a],FA["F"+a]))%1,duty); fr=r.world(MAP["Shoulder"+a],False)[:3,3]; ah=3.2+L(.9,1.9)*x
        u,f=ik((ln("Shoulder"+a,"Elbow"+a)+.45)*math.cos(.7),ln("Elbow"+a,"Wrist"+a)+.27,ah,fr[1]-(.4+up*L(.5,1.5)*.8))
        r.set("Shoulder"+a,local(r,"Shoulder"+a,M(u,0,s*.7))); r.set("Elbow"+a,M(f-u,0,0,(0,-.45,0))); r.set("Wrist"+a,M(2.1-f-up*.9,0,0,(0,-.27,0)))
    r.set("LanternGrip",M(1.2))
    for i in range(1,5): r.set(f"Knuckle{i}L",M(0,0,-.2+(i-2.5)*.1)); r.set(f"FingerJoint{i}L",M(0,0,.05)); r.set(f"FingerTip{i}L",M(0,0,.12))
    r.set("HeadJoint",local(r,"HeadJoint",M(.1 if look else -1.95,0,.25))); return r
def hunch():
    r=Rig(); h=dict(t=math.radians(46),h=math.radians(38),l=math.radians(24),a=math.radians(38),e=math.radians(25))
    th,sh=J["LeftLowerLeg"]-J["LeftUpperLeg"],J["LeftFoot"]-J["LeftLowerLeg"]; drop=(M(h["l"])[:3,:3]@th+M(-h["l"])[:3,:3]@sh)[1]-(th+sh)[1]
    for a,s in (("L",1),("R",-1)): k=.3*s; r.set("Hip"+a,M(h["l"]+k)); r.set("Knee"+a,M(-2*h["l"]-.1)); r.set("Ankle"+a,M(h["l"]-k+.1)); r.set("Shoulder"+a,M(h["a"]))
    r.set("RootJoint",M(p=(0,-drop,0))); r.set("Neck",M(-h["t"])); r.set("HeadJoint",M(h["h"])); r.set("ElbowR",M(h["e"])); return r
def grab():
    r=Rig(); r.set("Neck",M(-.2)); r.set("ShoulderL",M(1.45,.15)); r.set("ElbowL",M(.35)); r.set("WristL",M(-.4)); r.set("HeadJoint",M(0,.3,.35)); r.set("HipL",M(.25)); r.set("KneeL",M(-.3)); r.set("ShoulderR",M(-.2,0,.15))
    for i in range(1,5): r.set(f"Knuckle{i}L",M(.5)); r.set(f"FingerJoint{i}L",M(.7)); r.set(f"FingerTip{i}L",M(.5))
    return r
# the lantern that is already in the game, on its own bone
before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(H,"..","lamplighter_rig_parts.glb"))
for o in set(bpy.data.objects)-before:
    if "Lantern" not in o.name and "lantern" not in o.name.lower(): bpy.data.objects.remove(o)
lan=[o for o in set(bpy.data.objects)-before if o.type=="MESH"]; print("LANTERN",[o.name for o in lan])
def V(p): return Vector((p[0],-p[2],p[1]))

S.frame_set(0); bpy.context.view_layer.update()
for o in lan:
    m=o.matrix_world.copy(); m.translation.z+=.5; o.parent=None; o.matrix_world=m
    for q in range(len(o.data.materials)): pass
    o.parent=R; o.parent_type="BONE"; o.parent_bone="Lantern"; bpy.context.view_layer.update(); o.matrix_world=m
    if "Glass" in o.name:
        k=bpy.data.materials.new("gl"); k.use_nodes=True; p=k.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value=(1,.42,.1,1); p.inputs["Emission Strength"].default_value=7; o.data.materials.clear(); o.data.materials.append(k); o.visible_shadow=False
    else: 
        k=bpy.data.materials.new("fr"); k.use_nodes=True; p=k.node_tree.nodes["Principled BSDF"]; p.inputs[0].default_value=(.05,.035,.02,1); p.inputs["Roughness"].default_value=.5; p.inputs["Metallic"].default_value=.6; o.data.materials.clear(); o.data.materials.append(k); o.visible_shadow=False
for q in bpy.data.materials["Core"].node_tree.nodes:
    if q.type=="BSDF_PRINCIPLED": q.inputs["Emission Strength"].default_value=.45
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.010,.013,.02,1)
def Li(p,e,c,s=2,t="AREA"):
    d=bpy.data.lights.new("l",t); d.energy=e; d.color=c
    if t=="AREA": d.size=s
    else: d.shadow_soft_size=.15
    o=bpy.data.objects.new("l",d); S.collection.objects.link(o); o.location=p
    if t=="AREA": o.rotation_euler=(Vector((0,0,6))-Vector(p)).to_track_quat("-Z","Y").to_euler()
    return o
Li((6,-10,12),500,(.55,.68,1),3); Li((-8,-8,9),260,(.55,.68,1),3); Li((-3,14,9),70,(.6,.7,1),5)
gl=next(o for o in lan if "Glass" in o.name); fl=Li((0,0,0),95,(1,.45,.14),t="POINT"); ht=Li((0,0,0),9,(1,.05,.02),t="POINT")
bpy.ops.mesh.primitive_plane_add(size=80); g=bpy.context.object; m=bpy.data.materials.new("g"); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]; p.inputs[0].default_value=(.035,.035,.04,1); p.inputs["Roughness"].default_value=.45; g.data.materials.append(m)
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(c); S.camera=c; S.render.engine="CYCLES"; S.cycles.device="CPU"; S.cycles.samples=40; S.cycles.use_denoising=True; S.view_settings.view_transform="AgX"; S.view_settings.exposure=1.0
from mathutils import Matrix
def show(n,r,frm,at,lens,res):
    for b,p in R.pose.bones.items():
        j=next((k for k,v in MAP.items() if v==b),None); q=np.eye(4); q[:3,:3]=rest[b][:3,:3]; p.matrix_basis=Matrix((q.T@r.get(j)@q).tolist()) if j else Matrix()
    bpy.context.view_layer.update(); cs=[gl.matrix_world@Vector(x) for x in gl.bound_box]; fl.location=sum(cs,Vector())/8; ut=R.pose.bones["UpperTorso"].matrix@R.data.bones["UpperTorso"].matrix_local.inverted(); ht.location=ut@V((0,8.75,-.1))
    c.location=frm; c.rotation_euler=(Vector(at)-Vector(frm)).to_track_quat("-Z","Y").to_euler(); c.data.lens=lens; S.render.resolution_x,S.render.resolution_y=res; S.render.filepath=os.path.join(OUT,f"n_{n}.png"); bpy.ops.render.render(write_still=True)
st=Rig(); st.set("ShoulderR",M(.22,0,.1)); st.set("ElbowR",M(.12)); st.set("LanternGrip",M(-.3)); st.set("HipL",M(.2)); st.set("KneeL",M(-.22)); st.set("HipR",M(-.12)); st.set("KneeR",M(-.1)); st.set("HeadJoint",M(.2,.35,.22)); st.set("Neck",M(0,.05,.02)); st.set("ShoulderL",M(.05,0,-.05))
show("hero",st,(9,15,2.2),(0,0,5.9),44,(760,1200)); show("front",Rig(),(0,24,5),(0,0,6),62,(420,600)); show("back",Rig(),(0,-24,5),(0,0,6),62,(420,600))
cr=crawl(.4,0,True); cr.set("LanternGrip",local(cr,"LanternGrip",M(0))); show("crawl",cr,(-19,10,3.6),(0,2,2.6),50,(840,600)); show("bust",st,(3,10,8.8),(.05,.6,9.95),62,(840,600))
