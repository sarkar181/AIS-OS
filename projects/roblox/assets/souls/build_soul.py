# Night Shift - one of the seven souls. Run: blender -b -P build_soul.py
# Base: Blender Studio human base meshes (CC0). Made gaunt, smoothed, always wrapped in burial cloth.
# 1 unit = 1 stud, front = -Y, up = +Z, feet at 0. Two meshes (Body, Shroud) on one skeleton. Saves out/soul.blend
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"out")
PACK=os.path.join(H,"source/human_base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; col=S.collection
SCALE=3.35
with bpy.data.libraries.load(PACK) as (a,b): b.objects=["GEO-body_male_realistic"]
src=b.objects[0]; col.objects.link(src); src.location=(0,0,0)
for m in src.modifiers: m.levels=1; m.render_levels=1
bpy.context.view_layer.update()
me=bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(src)
body=bpy.data.objects.new("Body",me); col.objects.link(body); me.materials.clear()
P=np.array([v.co[:] for v in me.vertices]); P[:,0]-=P[:,0].mean()*0

# joints, metres, left = +X
J={"hip":(0,.0,.96),"sp1":(0,-.005,1.06),"sp2":(0,.0,1.2),"neck":(0,.035,1.42),"head":(0,.012,1.5),"top":(0,0,1.69),"jaw":(0,-.02,1.54),"chin":(0,-.1,1.475),
 "cl":(.03,-.01,1.39),"sh":(.185,.02,1.345),"el":(.305,.02,1.09),"wr":(.385,-.055,.875),"kn":(.415,-.1,.79),"tip":(.435,-.13,.705),
 "th":(.09,.005,.925),"kne":(.14,-.005,.475),"an":(.165,.05,.085),"toe":(.2,-.1,.02)}
J={k:np.array(v,float) for k,v in J.items()}
mir=lambda p:p*np.array([-1,1,1])
# ---- gaunt: pull every limb toward its bone
def seg(p,a,b):
    d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return a+t[:,None]*d,t
side=np.sign(P[:,0]); side[side==0]=1; Q=P*np.stack([side,np.ones_like(side),np.ones_like(side)],1)
def near(a,b): q,t=seg(Q,J[a],J[b]); return np.linalg.norm(Q-q,axis=1),q
limbs=[("sh","el",.66),("el","wr",.7),("wr","tip",.95),("th","kne",.64),("kne","an",.7),("an","toe",.85)]
D=np.stack([near(a,b)[0] for a,b,_ in limbs]+[seg(Q,J["hip"],J["neck"])[0][:,0]*0+np.linalg.norm((Q-seg(Q,J["hip"],J["neck"])[0])*np.array([.55,1,1]),axis=1),near("neck","top")[0]*.9],0)
W=np.exp(-((D/.045)**2)+((D.min(0)/.045)**2)); W/=W.sum(0)
new=np.zeros_like(Q)
for i,(a,b_,f) in enumerate(limbs):
    _,q=near(a,b_); new+=W[i][:,None]*(q+(Q-q)*f)
z=Q[:,2]; waist=np.exp(-((z-1.1)/.09)**2)
tor=Q.copy(); tor[:,0]*=.82-.12*waist; tor[:,1]=(tor[:,1]-.01)*(.78-.16*waist)+.01
rib=np.clip((z-1.06)/.04,0,1)*np.clip((1.33-z)/.05,0,1)*np.clip((np.abs(Q[:,0])-.03)/.05,0,1)
tor*=1; k=.011*rib*np.cos((z-.35*np.abs(Q[:,0]))*2*math.pi/.034); tor[:,0]+=k*.6; tor[:,1]+=k*np.sign(Q[:,1]-.01)*.8
new+=W[6][:,None]*tor; hd=Q.copy(); hd[:,0]*=.93; new+=W[7][:,None]*hd
P2=new*np.stack([side,np.ones_like(side),np.ones_like(side)],1)
# longer fingers
hand=W[2]>.5; w=np.clip((J["wr"][2]-.06-Q[:,2])/.1,0,1)*hand; P2[:,2]-=w*.035; P2[:,0]+=side*w*.008
# ---- smooth the chest front and the hips until nothing is left there
nb=[[] for _ in P2]
for e in me.edges: a,b_=e.vertices; nb[a].append(b_); nb[b_].append(a)
L=max(map(len,nb)); NB=np.array([n+[i]*(L-len(n)) for i,n in enumerate(nb)])
soft=np.clip((.2-np.abs(Q[:,0]))/.05,0,1)*np.maximum(np.clip((1.02-z)/.05,0,1)*np.clip((z-.74)/.06,0,1), .75*np.clip((z-1.12)/.04,0,1)*np.clip((1.34-z)/.04,0,1)*(Q[:,1]<-.02))
for _ in range(60): P2+=soft[:,None]*.7*(P2[NB].mean(1)-P2)
# ---- the face: sunken eyes, sunken cheeks, mouth that can open
face=(Q[:,2]>1.46)&(Q[:,1]<-.02)
yf=lambda x,zz:P2[face][np.argmin((P2[face][:,0]-x)**2+(P2[face][:,2]-zz)**2+.2*(P2[face][:,1]+.15)**2)]
col_=np.ones(len(P2))
def prof(x,za,zb,n=60):  # front surface y along a vertical line
    f=np.array([tuple(p.vertices) for p in me.polygons if len(p.vertices)==4 and face[p.vertices[0]]]); c=P2[f].mean(1); out=[]
    for zz in np.linspace(za,zb,n): out.append((zz,c[np.argmin(((c[:,0]-x)**2+(c[:,2]-zz)**2)*400+c[:,1]*.05)][1]))
    return out
nose=min(prof(0,1.49,1.62),key=lambda a:a[1])[0]
lip=prof(0,nose-.062,nose-.028); MOUTH=nose-.042
EYE=(.032,nose+.037); print("FACE nose",nose,"mouth",MOUTH,"eye",EYE)
for s in (1,-1):
    d=np.sqrt(((P2[:,0]-s*EYE[0])/.024)**2+((P2[:,2]-EYE[1])/.019)**2); f=np.exp(-d**2)*face
    P2[:,1]+=.03*f; col_*=1-.93*np.clip(np.exp(-(d/1.15)**4),0,1)*face
    d=np.sqrt(((P2[:,0]-s*.05)/.02)**2+((P2[:,2]-1.532)/.026)**2); f=np.exp(-d**2)*face; P2[:,1]+=.012*f; P2[:,0]-=s*.006*f; col_*=1-.35*f
d=np.sqrt((P2[:,0]/.03)**2+((P2[:,2]-MOUTH)/.012)**2); f=np.exp(-d**2)*face; P2[:,1]+=.022*f; col_*=1-.96*np.clip(np.exp(-(d/1.1)**4),0,1)*face
me.vertices.foreach_set("co",(P2*SCALE).ravel()); me.update()
ca=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); ca.data.foreach_set("color",np.concatenate([np.repeat(col_[:,None],3,1),np.ones((len(col_),1))],1).astype("f4").ravel())
for p in me.polygons: p.use_smooth=True
JS={k:v*SCALE for k,v in J.items()}
for k in ("sh","cl"): JS[k]=JS[k]*np.array([.86,1,1])
# gaunt torso brought the arms in a little: keep joints on the mesh
# ---- skeleton
arm=bpy.data.armatures.new("Rig"); rig=bpy.data.objects.new("Rig",arm); col.objects.link(rig)
bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode="EDIT")
def bone(n,a,b_,p=None,deform=True):
    e=arm.edit_bones.new(n); e.head=Vector(a); e.tail=Vector(b_); e.parent=arm.edit_bones.get(p) if p else None; e.use_deform=deform; return e
V=lambda k,s=1:tuple(JS[k]*np.array([s,1,1]))
bone("Root",(0,0,0),(0,0,.5),deform=False)
bone("Hips",V("hip"),V("sp1"),"Root"); bone("Spine",V("sp1"),V("sp2"),"Hips"); bone("Chest",V("sp2"),V("neck"),"Spine")
bone("Neck",V("neck"),V("head"),"Chest"); bone("Head",V("head"),V("top"),"Neck"); bone("Jaw",V("jaw"),V("chin"),"Head",False)
for s,n in ((1,"L"),(-1,"R")):
    m=lambda a,b_,t:tuple((JS[a]*(1-t)+JS[b_]*t)*np.array([s,1,1]))
    bone("Clav"+n,V("cl",s),V("sh",s),"Chest")
    bone("Arm"+n,V("sh",s),m("sh","el",.5),"Clav"+n); bone("ArmB"+n,m("sh","el",.5),V("el",s),"Arm"+n)
    bone("Fore"+n,V("el",s),m("el","wr",.5),"ArmB"+n); bone("ForeB"+n,m("el","wr",.5),V("wr",s),"Fore"+n)
    bone("Hand"+n,V("wr",s),V("kn",s),"ForeB"+n); bone("Fing"+n,V("kn",s),V("tip",s),"Hand"+n)
    bone("Leg"+n,V("th",s),m("th","kne",.5),"Hips"); bone("LegB"+n,m("th","kne",.5),V("kne",s),"Leg"+n)
    bone("Shin"+n,V("kne",s),m("kne","an",.5),"LegB"+n); bone("ShinB"+n,m("kne","an",.5),V("an",s),"Shin"+n)
    bone("Foot"+n,V("an",s),V("toe",s),"ShinB"+n)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
un=sum(1 for v in me.vertices if not v.groups); print("UNWEIGHTED",un,"of",len(me.vertices))
# jaw by hand: chin and lower lip
jg=body.vertex_groups.new(name="Jaw"); hg=body.vertex_groups["Head"]; ng=body.vertex_groups["Neck"]
for i,p in enumerate(P2):
    if p[2]>1.455 and p[1]<-.015 and abs(p[0])<.075:
        w=float(np.clip((MOUTH+.001-p[2])/.006,0,1)*np.clip((-.02-p[1])/.04,0,1)*np.clip((p[2]-1.45)/.02,0,1))
        if w>0:
            for g in body.vertex_groups: 
                if g.index!=jg.index: 
                    try: g.add([i],g.weight(i)*(1-w),"REPLACE")
                    except RuntimeError: pass
            jg.add([i],w,"REPLACE")
arm.bones["Jaw"].use_deform=True

# ---- burial cloth. Rings round the body (arms left out), then a short cloth simulation so it hangs and folds
random.seed(4)
vg={g.index:g.name for g in body.vertex_groups}
armish=np.zeros(len(me.vertices))
for v in me.vertices: armish[v.index]=sum(g.weight for g in v.groups if any(vg[g.group].startswith(x) for x in("Arm","Fore","Hand","Fing")))
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if armish[v.index]>.45],context="VERTS"); T=BVHTree.FromBMesh(bm)
X=np.array([v.co[:] for v in bm.verts]); bm.free()
def radius(zz,th,cy=0.0):
    d=Vector((math.sin(th),-math.cos(th),0)); h=T.ray_cast(Vector((0,cy,zz))+d*3,-d); return (3-h[3]) if h[0] else 0
nz=lambda x,y,q=0:noise.noise(Vector((x,y,q)))
def tube(name,zs,n,rad,cy):
    v=[];f=[]
    for i,zz in enumerate(zs):
        for j in range(n):
            th=2*math.pi*j/n; r=rad(zz,th,i/(len(zs)-1)); v.append((math.sin(th)*r,cy(zz)-math.cos(th)*r,zz))
    for i in range(len(zs)-1):
        for j in range(n): a=i*n+j;b_=i*n+(j+1)%n; f.append((a,b_,b_+n,a+n))
    m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); o=bpy.data.objects.new(name,m); col.objects.link(o); return o
N=50
def gr(zz,th,t):
    q=zz/SCALE
    if q>.9: r=max(radius(zz,th,.02),.3)+.05
    else:
        k=(.9-q)/.9; r=max(radius(.9*SCALE,th,.02),.3)+.05+k*(.34+.1*math.cos(2*th))
    fold=.05*max(0,(1.25-q))*(math.sin(th*9+2*nz(th*2,q*2))+.6*math.sin(th*17+q*3))
    return r+fold
gown=tube("Gown",list(np.linspace(1.365*SCALE,-.04*SCALE,31)),N,gr,lambda zz:.02)
def make_veil():  # over the crown, open at the face, down the back like wet hair
    v=[];f=[];R=26;C=30; hc=Vector((0,-.03*SCALE,1.59*SCALE))
    for i in range(R):
        t=i/(R-1)
        for j in range(C):
            u=j/(C-1)*2-1; a=math.pi+u*math.radians(142-34*min(1,t*2.2)+12*max(0,t-.5))  # angle from the front
            if t<.36:
                p=t/.36*math.pi/2; d=Vector((math.sin(a)*math.sin(p),-math.cos(a)*math.sin(p),math.cos(p))); h=T.ray_cast(hc+d*2,-d); r=(2-h[3]) if h[0] else .3
                q=hc+d*(max(.3,min(r,.42))+.045+.015*math.sin(u*19)*t)
            else:
                k=(t-.36)/.64; zz=hc.z-k*(.62+.1*nz(u*5,1.7)+.12*nz(u*13,4.1)-.22*abs(u)**2)*SCALE; d=Vector((math.sin(a),-math.cos(a),0)); o_=Vector((0,-.03*SCALE*(1-k)+.02*k,zz)); h=T.ray_cast(o_+d*3,-d); r=(3-h[3]) if h[0] else .3
                prev=(Vector(v[(i-1)*C+j])-Vector((0,hc.y,0))); pr=math.hypot(prev.x,prev.y)
                r=max(min(r,.5)+.05, pr-.07); r=min(r,pr+.04)
                q=o_+d*(r+(.02+.07*k)*math.sin(u*23+2*nz(u*3,k*2)+k))
            v.append(tuple(q))
    for i in range(R-1):
        for j in range(C-1): a=i*C+j; f.append((a,a+1,a+1+C,a+C))
    m=bpy.data.meshes.new("Veil"); m.from_pydata(v,[],f); o=bpy.data.objects.new("Veil",m); col.objects.link(o); return o
veil=make_veil()
bpy.context.view_layer.objects.active=body
body.modifiers.new("C","COLLISION"); body.collision.thickness_outer=.03; body.collision.cloth_friction=12
def cloth(o,pin,steps=45,shrink=0.0):
    g=o.vertex_groups.new(name="pin"); 
    for v in o.data.vertices:
        w=pin(v.co)
        if w>0: g.add([v.index],w,"REPLACE")
    c=o.modifiers.new("cloth","CLOTH"); s=c.settings; s.quality=8; s.mass=.25; s.tension_stiffness=12; s.compression_stiffness=12; s.shear_stiffness=4; s.bending_stiffness=.25; s.air_damping=2
    s.vertex_group_mass="pin"; s.pin_stiffness=1; s.shrink_min=shrink; c.collision_settings.distance_min=.02; c.collision_settings.collision_quality=3; c.collision_settings.use_self_collision=False
    s.effector_weights.gravity=1; c.point_cache.frame_start=1; c.point_cache.frame_end=steps
S.gravity=(0,0,-9.8); S.frame_start=1; S.frame_end=50
cloth(gown,lambda p:1 if p.z>1.3*SCALE else .0)
for fr in range(1,46): S.frame_set(fr)
dg=bpy.context.evaluated_depsgraph_get(); parts=[]
for o in (gown,veil):
    m=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=bpy.data.objects.new(o.name+"_d",m); col.objects.link(n); parts.append(n); bpy.data.objects.remove(o)
body.modifiers.remove(body.modifiers["C"]); S.frame_set(1)
# torn hem: long uneven points
g=parts[0].data; zmin=min(v.co.z for v in g.vertices)
for v in g.vertices:
    th=math.atan2(v.co.x,-v.co.y); up=.55+.5*nz(math.cos(th)*3,math.sin(th)*3,3)+.75*nz(math.cos(th)*9,math.sin(th)*9,7)
    k=max(0,1-(v.co.z-zmin)/(1.5*SCALE*.5)); v.co.z+=max(-.25,up)*k**1.5
    q=v.co.z/SCALE; t=float(np.clip((q-1.2)/.16,0,1))
    if t>0: v.co.z+=t*SCALE*(.075*abs(math.sin(th))**4-.05*max(0,math.cos(th))**3+.05*nz(th*1.7,2.2)); v.co.x*=1-.12*t*abs(math.sin(th))
bpy.ops.object.select_all(action="DESELECT")
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); sh=parts[0]; sh.name="Shroud"
for p in sh.data.polygons: p.use_smooth=True
# cloth bones: 6 chains of 3 under the hips, 2 veil tails
bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode="EDIT"); CH=[]
for i in range(6):
    a=math.radians(60*i); p="Hips"; pts=[]
    for k,(q,r) in enumerate(((.9,.36),(.62,.6),(.34,.85),(.04,1.05))): pts.append((math.sin(a)*r,-math.cos(a)*r+.02,q*SCALE))
    for k in range(3): n=f"Cl{i}{k}"; bone(n,pts[k],pts[k+1],p); p=n
    CH.append((a,pts))
bpy.ops.object.mode_set(mode="OBJECT")
# weights
kd=__import__("mathutils").kdtree.KDTree(len(me.vertices))
for v in me.vertices: kd.insert(v.co if armish[v.index]<.3 else Vector((99,99,99)),v.index)
kd.balance(); G={}
def put(i,n,w):
    if w>.002:
        if n not in G: G[n]=sh.vertex_groups.new(name=n)
        G[n].add([i],w,"ADD")
for v in sh.data.vertices:
    q=v.co.z/SCALE; low=float(np.clip((.94-q)/.14,0,1))
    if low<1:
        acc={}
        for (_,i,d) in kd.find_n(v.co,6):
            for g in me.vertices[i].groups:
                n=vg[g.group]
                if n.startswith(("Leg","Shin","Foot")): n="Hips"
                if n.startswith(("Arm","Fore","Hand","Fing")): n="Clav"+n[-1]
                acc[n]=acc.get(n,0)+g.weight/(d+.02)
        t=sum(acc.values())
        for n,w in acc.items(): put(v.index,n,w/t*(1-low))
    if low>0:
        th=math.atan2(v.co.x,-(v.co.y-.02))%(2*math.pi); u=th/(math.pi/3); i=int(u)%6; fr=u-int(u)
        kk=np.clip((.9-q)/.28,0,2.999); k=int(kk); kf=kk-k
        for c,wc in ((i,1-fr),((i+1)%6,fr)):
            lead=max(0,kf-.6)/.4*.5 if k<2 else 0; back=max(0,.4-kf)/.4*.5
            put(v.index,f"Cl{c}{k}",low*wc*(1-lead-(back)))
            if lead: put(v.index,f"Cl{c}{k+1}",low*wc*lead)
            if back: put(v.index,f"Cl{c}{k-1}" if k else "Hips",low*wc*back)
sh.parent=rig; md=sh.modifiers.new("Armature","ARMATURE"); md.object=rig
sc=sh.data.color_attributes.new("Col","FLOAT_COLOR","POINT")
for v in sh.data.vertices: c=.8+.35*nz(v.co.x*1.5,v.co.y*1.5,v.co.z*.6); c*=.55+.45*min(1,max(0,v.co.z/1.4)); sc.data[v.index].color=(c,c,c,1)
# ---- budget and limits: 4 influences
for o,target in ((body,5200),(sh,9999)):
    tris=sum(len(p.vertices)-2 for p in o.data.polygons); bpy.context.view_layer.objects.active=o; o.select_set(True)
    d=o.modifiers.new("d","DECIMATE"); d.ratio=min(1,target/tris); d.use_symmetry=False
    bpy.ops.object.modifier_move_to_index(modifier="d",index=0); bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL",limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL",lock_active=False); o.select_set(False)
    print("TRIS",o.name,sum(len(p.vertices)-2 for p in o.data.polygons),"none",sum(1 for v in o.data.vertices if not v.groups))
def mat(n,c,a):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value=.9; b.inputs["Alpha"].default_value=a
    v=t.nodes.new("ShaderNodeVertexColor"); v.layer_name="Col"; x=t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; x.inputs[6].default_value=(*c,1)
    t.links.new(v.outputs[0],x.inputs[7]); t.links.new(x.outputs[2],b.inputs["Base Color"]); m.surface_render_method="BLENDED" if a<1 else "DITHERED"; return m
body.data.materials.append(mat("Flesh",(.13,.145,.15),1)); sh.data.materials.clear(); sh.data.materials.append(mat("Shroud",(.8,.87,.87),.4))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"soul.blend"))
