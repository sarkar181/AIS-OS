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
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.035,.04,.055,1)
def Li(p,e,c,s=2):
    d=bpy.data.lights.new("l","AREA"); d.energy=e; d.color=c; d.size=s; o=bpy.data.objects.new("l",d); S.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector((0,0,5))-Vector(p)).to_track_quat("-Z","Y").to_euler()
Li((-7,9,10),800,(1,.85,.7)); Li((8,5,7),300,(.7,.8,1)); Li((3,-9,10),900,(.8,.9,1))
bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.context.object; m=bpy.data.materials.new("g"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value=(.07,.07,.075,1); g.data.materials.append(m)
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(c); S.camera=c; c.data.type="ORTHO"; S.render.engine="BLENDER_EEVEE"; S.view_settings.view_transform="AgX"; S.view_settings.exposure=.8; S.render.resolution_x=S.render.resolution_y=760
def show(n,r,d,at,sc):
    for b,p in R.pose.bones.items():
        j=next((k for k,v in MAP.items() if v==b),None); q=np.eye(4); q[:3,:3]=rest[b][:3,:3]; from mathutils import Matrix
        p.matrix_basis=Matrix((q.T@r.get(j)@q).tolist()) if j else Matrix()
    bpy.context.view_layer.update(); c.location=Vector(at)+Vector(d); c.rotation_euler=(Vector(at)-c.location).to_track_quat("-Z","Y").to_euler(); c.data.ortho_scale=sc; S.render.filepath=os.path.join(OUT,f"pose_{n}.png"); bpy.ops.render.render(write_still=True)
show("crawl_side",crawl(.2,1,False),(25,4,5),(0,1,3),11); show("crawl_look",crawl(.75,1,True),(14,25,5),(0,1,3),11); show("crawl_slow",crawl(.4,0,True),(-25,8,4),(0,1,3),11)
show("hunch",hunch(),(22,14,3),(0,1,5),11); show("grab",grab(),(20,18,2),(0,1,6),13); show("crawl_front",crawl(.1,1,True),(0,25,4),(0,1,2.6),9)
