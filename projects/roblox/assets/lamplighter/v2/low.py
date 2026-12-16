# game mesh from out/hi.blend: decimate, UV, bake, skin to the ConductorRig bones. blender -b out/hi.blend -P low.py
import bpy,json,os,math
import numpy as np
from mathutils import Matrix,Vector,noise
from mathutils.kdtree import KDTree
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"out"); S=bpy.context.scene; col=S.collection
rig=json.load(open(os.path.join(H,"rig.json"))); J={k:np.array(x) for k,x in json.load(open(os.path.join(OUT,"joints.json"))).items()}
D=np.load(os.path.join(OUT,"groups.npz"),allow_pickle=True); kd=KDTree(len(D["V"]))
for i,p in enumerate(D["V"]): kd.insert(p,i)
kd.balance(); Gs=D["G"]; B=lambda p:Vector((p[0],-p[2],p[1])); SIZE=2048
hi,hh=bpy.data.objects["Hi"],bpy.data.objects["HeadHi"]
def sel(*o):
    bpy.ops.object.select_all(action="DESELECT")
    for x in o: x.select_set(True)
    bpy.context.view_layer.objects.active=o[-1]
def low(src,name,tris):
    o=src.copy(); o.data=src.data.copy(); o.name=name; col.objects.link(o); sel(o)
    m=o.modifiers.new("d","DECIMATE"); n=sum(len(p.vertices)-2 for p in o.data.polygons); m.ratio=tris/n; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier="d")
    for a in list(o.data.attributes):
        if a.name=="crack": o.data.attributes.remove(a)
    # throw away crumbs
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
    ps=list(bpy.context.selected_objects); ps.sort(key=lambda q:-len(q.data.polygons))
    keep=[q for q in ps if len(q.data.polygons)>60]
    for q in ps:
        if q not in keep: bpy.data.objects.remove(q)
    sel(*keep[::-1]); o=keep[0]
    if len(keep)>1: bpy.ops.object.join()
    o.name=name; bpy.ops.object.shade_smooth()
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.002,area_weight=.6); bpy.ops.object.mode_set(mode="OBJECT"); return o
body=low(hi,"Body",13000); head=low(hh,"Head",2400)
sel(head,body)
# bake both into one sheet: head gets its own corner
def uvbox(o,x,y,w):
    u=o.data.uv_layers.active.data; a=np.zeros(len(u)*2); u.foreach_get("uv",a); a=a.reshape(-1,2); a=a*w+np.array((x,y)); u.foreach_set("uv",a.ravel())
uvbox(head,.0,.0,.25)
# body shares the sheet: repack it around the head
sel(head,body); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(margin=.002,rotate=True); bpy.ops.object.mode_set(mode="OBJECT")
S.render.engine="CYCLES"; S.cycles.samples=24; S.cycles.device="CPU"
def mat(o,img):
    m=bpy.data.materials.new("bk"); m.use_nodes=True; n=m.node_tree.nodes.new("ShaderNodeTexImage"); n.image=img; m.node_tree.nodes.active=n; o.data.materials.clear(); o.data.materials.append(m); return n
def bake(kind,src_attr=None):
    img=bpy.data.images.new(kind,SIZE,SIZE,float_buffer=True); img.colorspace_settings.name="Non-Color"
    for a,b in ((hi,body),(hh,head)):
        mat(b,img)
        m=bpy.data.materials.new("src"); m.use_nodes=True; nt=m.node_tree; a.data.materials.clear(); a.data.materials.append(m)
        if src_attr:
            at=nt.nodes.new("ShaderNodeAttribute"); at.attribute_name=src_attr; em=nt.nodes.new("ShaderNodeEmission"); nt.links.new(at.outputs["Color"],em.inputs[0]); nt.links.new(em.outputs[0],nt.nodes["Material Output"].inputs[0])
        for o in (hi,hh,body,head): o.hide_render=o not in (a,b) if kind!="AO" else o in (body,head) and o is not b
        sel(a,b); S.render.bake.use_selected_to_active=True; S.render.bake.cage_extrusion=.05; S.render.bake.max_ray_distance=.12; S.render.bake.margin=6
        bpy.ops.object.bake(type="EMIT" if src_attr else kind,use_clear=b is body)
    a=np.zeros(SIZE*SIZE*4,np.float32); img.pixels.foreach_get(a); return a.reshape(SIZE,SIZE,4)
# per-vertex data on the sculpt: crack, broad noise, glow (how deep in the torn chest)
for o in (hi,hh):
    m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",co); co=co.reshape(-1,3); cr=np.zeros(len(co)); m.attributes["crack"].data.foreach_get("value",cr)
    n1=np.array([noise.fractal(Vector((p[0]*2.2,p[1]*2.2,p[2]*.9)),.8,2,4) for p in co]); n2=np.array([noise.noise(Vector(p*1.3)+Vector((9,9,9))) for p in co])
    c=np.stack([cr,np.clip(.5+.5*n1,0,1),np.clip(.5+n2,0,1),np.ones(len(co))],1); at=m.attributes.new("dat","FLOAT_COLOR","POINT"); at.data.foreach_set("color",c.ravel().astype(np.float32))
    c=np.concatenate([np.clip((co-np.array((-2,-2,0)))/np.array((4,4,12.5)),0,1),np.ones((len(co),1))],1); at=m.attributes.new("pos","FLOAT_COLOR","POINT"); at.data.foreach_set("color",c.ravel().astype(np.float32))
nm=bake("NORMAL"); ao=bake("AO")[...,0]; dat=bake("DAT","dat"); pos=bake("POS","pos")[...,:3]*np.array((4,4,12.5))+np.array((-2,-2,0))
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
crack,n1,n2=dat[...,0],dat[...,1],dat[...,2]
char=np.array((.105,.096,.092)); ash=np.array((.27,.25,.235)); burnt=np.array((.10,.062,.047)); ember=np.array((.40,.045,.02))
k=smooth(n1,.42,.8)[...,None]; c=char*(1-k)+ash*k*.8+char*k*.2; k=smooth(n2,.45,.85)[...,None]*.5; c=c*(1-k)+burnt*k
c=c*(.22+.95*smooth(ao,.1,.95))[...,None]; c*=(1-.6*crack)[...,None]
hd=smooth(pos[...,2],10.35,10.6)[...,None]; c=c*(1+.35*hd) # the head: a shade paler, the only thing you can aim at
d=np.sqrt((pos[...,0]/.42)**2+((pos[...,1]-.2)/.5)**2+((pos[...,2]-8.8)/.75)**2); heart=np.clip(1-d,0,1)
e=(heart**.7*(1-smooth(ao,.15,.7))+.55*crack*smooth(np.clip(1.6-d,0,1),0,1))[...,None]; c=c*(1-.85*np.clip(e,0,1))+ember*np.clip(e,0,1)
gl=smooth(n2,.58,.75)*(1-crack); rough=np.clip(.86-.46*gl-.1*smooth(n1,.5,.9)+.1*(1-ao),.3,1)
def save(a,n,srgb=False):
    from_=np.ones((SIZE,SIZE,4),np.float32); from_[...,:3]=a if a.ndim==3 else a[...,None]
    i=bpy.data.images.new(n,SIZE,SIZE); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(from_.ravel()); i.filepath_raw=os.path.join(OUT,n+".png"); i.file_format="PNG"; i.save(); return i
I=[save(np.clip(c,0,1)**(1/2.2) if False else np.clip(c,0,1),"Lamp_Color"),save(nm[...,:3],"Lamp_Normal"),save(rough,"Lamp_Rough")]; I[0].colorspace_settings.name="sRGB"
# the core: what still burns in there
import random; r=random.Random(4); bm=[];bf=[]
for s in range(16):
    p=np.array((r.uniform(-.2,.2),8.3+r.uniform(-.15,.2),-.08+r.uniform(-.1,.08))); P=[p]
    for i in range(7): p=p+np.array((r.uniform(-.12,.12),.13,r.uniform(-.1,.06))); p[0]=np.clip(p[0],-.26,.26); P.append(p)
    b0=len(bm)
    for i,q in enumerate(P):
        w=.02*math.sin(math.pi*(i+.6)/8)+.005
        for k in range(4): a=math.pi*k/2+i*.5; bm.append(q+np.array((w*math.cos(a),0,w*math.sin(a))))
    for i in range(7):
        for k in range(4): a=b0+i*4; bf.append((a+k,a+(k+1)%4,a+4+(k+1)%4,a+4+k))
cm=bpy.data.meshes.new("Core"); cm.from_pydata([B(p) for p in bm],[],bf); core=bpy.data.objects.new("Core",cm); col.objects.link(core); cm.uv_layers.new()
m=bpy.data.materials.new("Core"); m.use_nodes=True; q=m.node_tree.nodes["Principled BSDF"]; q.inputs[0].default_value=(.5,.02,.01,1); q.inputs["Emission Color"].default_value=(.8,.02,.01,1); q.inputs["Emission Strength"].default_value=3; core.data.materials.append(m)
m=bpy.data.materials.new("Lamplighter"); m.use_nodes=True; nt=m.node_tree; q=nt.nodes["Principled BSDF"]
t=[nt.nodes.new("ShaderNodeTexImage") for _ in I]
for x,i in zip(t,I): x.image=i
nt.links.new(t[0].outputs[0],q.inputs[0]); nt.links.new(t[2].outputs[0],q.inputs["Roughness"]); n=nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t[1].outputs[0],n.inputs[1]); nt.links.new(n.outputs[0],q.inputs["Normal"])
for o in (body,head): o.data.materials.clear(); o.data.materials.append(m); o.hide_render=False
# skeleton: same names, same places
arm=bpy.data.armatures.new("Rig"); R=bpy.data.objects.new("Rig",arm); col.objects.link(R); sel(R); bpy.ops.object.mode_set(mode="EDIT")
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
for n_,b in rig.items():
    e=arm.edit_bones.new(n_); cf=b["cf"]; M=Matrix(((cf[3],cf[4],cf[5],J[n_][0]),(cf[6],cf[7],cf[8],J[n_][1]),(cf[9],cf[10],cf[11],J[n_][2]),(0,0,0,1))); e.head=(0,0,0); e.tail=(0,.15,0); e.matrix=C@M; e.length=.15
for n_,b in rig.items():
    if b["parent"] in arm.edit_bones: arm.edit_bones[n_].parent=arm.edit_bones[b["parent"]]
bpy.ops.object.mode_set(mode="OBJECT")
TIP={"Neck":J["Neck"]+(0,1.2,-.6)}
def segs(g):
    s=lambda a,b:(a,J[a],J[b] if isinstance(b,str) else np.array(b,float))
    if g=="trunk": return [s("LowerTorso",(0,7.45,.1)),("LowerTorso",np.array((0,6.4,.06)),J["LowerTorso"]),s("UpperTorso",(0,9.9,-.4)),("UpperTorso",np.array((-.45,9.6,-.3)),np.array((.45,9.6,-.3))),s("LeftClavicle","LeftUpperArm"),s("RightClavicle","RightUpperArm")]
    if g=="neck": return [("UpperTorso",np.array((0,9.6,-.38)),np.array((0,10.08,-.6))),("Neck",J["Neck"]+(0,.12,-.08),J["Neck"]+(0,.6,-.4))]
    for S_ in ("Left","Right"):
        if g=="arm"+S_: return [s(S_+"Clavicle",J[S_+"UpperArm"]+(0,.12,0)),s(S_+"UpperArm",S_+"LowerArm"),s(S_+"LowerArm",S_+"Hand"),s(S_+"Hand",S_+"Middle1")]
        if g=="leg"+S_: return [("LowerTorso",J[S_+"UpperLeg"]+(0,.3,0),J[S_+"UpperLeg"]+(0,.12,0)),s(S_+"UpperLeg",S_+"LowerLeg"),s(S_+"LowerLeg",S_+"Foot")]
        if g=="foot"+S_: return [s(S_+"Foot",J[S_+"Foot"]+(0,-.3,-.8))]
        if g.startswith(S_):
            f=g; return [s(S_+"Hand",f+"1"),s(f+"1",f+"2"),s(f+"2",f+"3"),(f+"3",J[f+"3"],J[f+"3"]+(0,-.6,0))]
def skinit(o,fixed=None):
    for n_ in rig: o.vertex_groups.new(name=n_)
    me=o.data
    for i,w in enumerate(me.vertices):
        if fixed: o.vertex_groups[fixed].add([i],1,"REPLACE"); continue
        p=w.co; q=np.array((p[0],p[2],-p[1])); ds={}
        near=kd.find_n(p,6); g=max(set(Gs[j] for _,j,_ in near),key=lambda g:sum(1/(d+.01) for _,j,d in near if Gs[j]==g))
        for n_,a,b in segs(g):
            t=np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1); d=np.linalg.norm(q-a-t*(b-a)); ds[n_]=min(ds.get(n_,9),d)
        m0=min(ds.values()); soft=.035 if g[0] in "LR" else .075
        ws={n_:math.exp(-((d-m0)/soft)**2) if d-m0<soft*3 else 0 for n_,d in ds.items()}; ws=dict(sorted(ws.items(),key=lambda z:-z[1])[:4]); T=sum(ws.values())
        for n_,x in ws.items():
            if x/T>.02: o.vertex_groups[n_].add([i],x/T,"REPLACE")
    md=o.modifiers.new("Rig","ARMATURE"); md.object=R; o.parent=R
skinit(body); skinit(head,"Neck"); skinit(core,"UpperTorso")
for o in (hi,hh): bpy.data.objects.remove(o)
for o in (body,head,core): print("TRIS",o.name,len(o.data.polygons),len(o.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"low.blend"))
