# Night Shift - hooded worshiper for the cassette scene. Run: blender -b -P build_cultist.py
# 1 unit = 1 stud. Front = -Y, up = +Z, feet at 0. Separate objects so the game can pose them:
#   Skirt, Torso (with cowl), Hood, Void (black face), SleeveL (raised), SleeveR (holds the lamp), HandL, HandR, Cord
import bpy, bmesh, math, os, json
import numpy as np
from mathutils import Vector, noise
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"out")
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; col=S.collection
def mat(n,c,r=.95):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r
    a=m.node_tree.nodes.new("ShaderNodeVertexColor"); a.layer_name="Col"
    x=m.node_tree.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1
    x.inputs[6].default_value=(*c,1); m.node_tree.links.new(a.outputs[0],x.inputs[7]); m.node_tree.links.new(x.outputs[2],b.inputs["Base Color"]); return m
ROBE=mat("Robe",(.085,.045,.035)); SKIN=mat("Skin",(.36,.24,.18),.6); ROPE=mat("Rope",(.36,.28,.17)); BLACK=mat("Void",(.002,.002,.002),1)
def nz(p,s=1.,k=0): return noise.noise(Vector((p[0]*s+k*13.7,p[1]*s+k*3.1,p[2]*s)))
def loft(name,rings,m,thick=0,cap=False,closed=True):
    me=bpy.data.meshes.new(name); n=len(rings[0]); v=[tuple(p) for r in rings for p in r]; f=[]
    for i in range(len(rings)-1):
        for j in range(n if closed else n-1): a=i*n+j; b=i*n+(j+1)%n; f.append((a,b,b+n,a+n))
    if cap:
        for i in ([0,len(rings)-1]):
            c=len(v); v.append(tuple(np.mean(rings[i],axis=0)));
            for j in range(n): f.append((c,i*n+j,i*n+(j+1)%n))
    me.from_pydata(v,[],f); me.materials.append(m); o=bpy.data.objects.new(name,me); col.objects.link(o)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    if thick:
        d=o.modifiers.new("t","SOLIDIFY"); d.thickness=thick; d.offset=-1
    return o
def apply(o):
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    for d in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=d.name)
    o.select_set(False)
def join(os_,name):
    for o in os_: apply(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active=os_[0]; bpy.ops.object.join(); os_[0].name=name; bpy.ops.object.select_all(action="DESELECT"); return os_[0]
sm=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def lerpkeys(t,ks):
    for (a,va),(b,vb) in zip(ks,ks[1:]):
        if t<=b: return va+(vb-va)*sm((t-a)/(b-a))
    return ks[-1][1]
TH=lambda n:[2*math.pi*j/n for j in range(n)]

# --- skirt: heavy pleats that start at the belt and spread; the hem breaks on the floor
def pleat(th,seed):  # sharp ridges, soft valleys, uneven spacing
    u=th+.16*math.sin(3*th+seed)+.09*math.sin(5*th+seed*2)
    return .62*(abs(math.cos(5.5*u+seed))**.7*2-1)+.38*math.sin(17*u+seed*1.7)
rings=[]
for i in range(30):
    t=i/29; z=3.95*(1-t); row=[]
    for th in TH(88):
        rx=lerpkeys(t,[(0,.66),(.12,.74),(.5,.98),(1,1.28)]); ry=lerpkeys(t,[(0,.46),(.12,.55),(.5,.82),(1,1.14)])
        a=.015+.105*sm(t*1.5); d=a*pleat(th,1.3)+.07*t*nz((math.cos(th)*1.5,math.sin(th)*1.5,z*.5),1,2)
        flare=.22*sm((t-.9)/.1)*max(0,.4+nz((math.cos(th)*2,math.sin(th)*2,0),1,5))
        x=(rx+d+flare)*math.sin(th); y=(ry+d+flare)*math.cos(th)
        row.append((x,y,max(.015,z+.07*(1-t)*0+ (.10*nz((math.cos(th)*3,math.sin(th)*3,0),1,4) if t>.93 else 0))))
    rings.append(row)
skirt=loft("Skirt",rings,ROBE,.05)

# --- torso: cloth bloused over the belt, closing at the neck
rings=[]
for i in range(20):
    t=i/19; z=3.62+2.25*t; row=[]
    for th in TH(64):
        rx=lerpkeys(t,[(0,.62),(.1,.80),(.35,.82),(.72,.98),(.86,.82),(1,.36)]); ry=lerpkeys(t,[(0,.42),(.1,.61),(.35,.57),(.72,.52),(.86,.46),(1,.34)])
        d=.045*(1-t)*pleat(th,4.1)+.05*nz((math.sin(th)*1.4,math.cos(th)*1.4,z*1.6),1,7)
        row.append(((rx+d)*math.sin(th),(ry+d)*math.cos(th)+.03,z))
    rings.append(row)
torso=loft("TorsoB",rings,ROBE,0,True)
# cowl: short cape over the shoulders, dips to a point in front and back
rings=[]
for i in range(16):
    t=i/15; row=[]
    for th in TH(80):
        c=math.cos(th); s_=math.sin(th); dip=.62*abs(c)**3
        rx=lerpkeys(t,[(0,.44),(.18,.62),(.5,1.02),(1,1.24)]); ry=lerpkeys(t,[(0,.44),(.2,.56),(.55,.70),(1,.80)])
        z=lerpkeys(t,[(0,6.02),(.2,5.86),(.5,5.58),(1,4.86)])-dip*t*t
        d=.055*sm(t*1.4)*(.7*math.sin(9*th+1.2*math.sin(2*th))+.5*math.sin(15*th+2))+.05*nz((s_*2,c*2,z),1,9)+.03*math.sin(t*16+3*s_)*(1-t)
        row.append(((rx+d)*s_,(ry+d)*c+.02,z+.04*nz((s_*3,c*3,0),1,3)*t))
    rings.append(row)
cowl=loft("Cowl",rings,ROBE,.055)
torso=join([torso,cowl],"Torso")

# --- hood: deep, pointed, hanging forward over the face, with neck folds and a drooping tip behind
HZ=6.2
rings=[]
for i in range(26):
    s=i/25; row=[]
    a=lerpkeys(s,[(0,.43),(.05,.47),(.3,.56),(.6,.57),(.85,.40),(1,.06)])
    u=lerpkeys(s,[(0,.74),(.05,.79),(.35,.84),(.7,.66),(.9,.30),(1,.02)])
    dn=lerpkeys(s,[(0,.50),(.3,.58),(.7,.60),(.92,.40),(1,.03)])
    y0=-.74+1.42*s
    for th in TH(64):
        c=math.cos(th); q=math.sin(th)
        if c>0: zz=u*c; w=a*abs(q)**.92*(1-.34*c**2)   # gothic point on top
        else: zz=dn*c; w=a*abs(q)**.85*(1-.12*abs(c))
        x=math.copysign(w,q)
        low=sm((-zz+.1)/.6)
        wr=.060*low*math.sin(s*23+2.2*math.sin(th*2))+.028*math.sin(s*9+zz*5)*sm(s*4)+.05*nz((x*2,s*3,zz*2),1,11)*sm(s*5)
        k=1+wr/max(.15,a)*sm((1-s)*6)
        y=y0-(.30*sm(zz/.75)-.10*low)*(1-s)**2          # the peak overhangs the brow
        row.append((x*k,y,HZ+zz*k-(.12*s**3)))
    rings.append(row)
hood=loft("Hood",rings,ROBE,.06)
# black inside: a face you can never see
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=1,location=(0,-.06,HZ+.03)); void=bpy.context.object; void.name="Void"; void.scale=(.41,.42,.58); bpy.ops.object.transform_apply(scale=True,location=True); void.data.materials.append(BLACK)

# --- sleeves: wide, the cloth hangs from the arm
def sleeve(name,pts,r0,r1,droop,seed):
    P=[Vector(p) for p in pts]; rings=[]; n=22; A=[]
    for i in range(n):
        t=i/(n-1); q=(1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]; tg=(2*(1-t)*(P[1]-P[0])+2*t*(P[2]-P[1])).normalized()
        sd=tg.cross(Vector((0,0,1))).normalized(); up=sd.cross(tg).normalized(); r=r0+(r1-r0)*sm(t)**1.2; row=[]
        for th in TH(40):
            c,s_=math.cos(th),math.sin(th); p=q+sd*(c*r*.9)+up*(s_*r)
            b=max(0,-s_); h=droop*sm(t*1.05)**1.6*b**1.4
            p=p+Vector((0,0,-h))+(sd*c+up*s_)*(.035*math.sin(t*21+3*c+seed)+.05*t*math.sin(5*th+seed+t*3)+.05*nz(p,1.3,seed))
            row.append(tuple(p))
        rings.append(row)
    return loft(name,rings,ROBE,.05)
WL=Vector((1.12,-1.72,6.35)); EL=Vector((1.28,-.95,5.0)); WR=Vector((-.74,-1.55,4.62)); ER=Vector((-1.28,-.35,4.15))
sl=sleeve("SleeveL",[(.74,.0,5.42),EL,WL-Vector((0,0,.06))],.33,.40,.95,1); sr=sleeve("SleeveR",[(-.74,.0,5.42),ER,WR],.33,.40,.85,5)

# --- hands: capsules melted together
def hand(name,w,d,palm,open_):
    f=Vector(d).normalized(); n=(Vector(palm)-f*Vector(palm).dot(f)).normalized(); s=f.cross(n)
    mb=bpy.data.metaballs.new(name); mb.resolution=.035; mb.render_resolution=.035; mb.threshold=.1; o=bpy.data.objects.new(name,mb); col.objects.link(o)
    def ball(p,r): e=mb.elements.new(); e.co=p; e.radius=r*1.45
    def cap(a,b,r0,r1,k=7):
        for i in range(k): t=i/(k-1); ball(a.lerp(b,t),r0+(r1-r0)*t)
    cap(w-f*.45,w,.115,.10)
    for i in range(4): cap(w+f*.05+s*(.0+(i-1.5)*.03),w+f*.34+s*((i-1.5)*.085),.075,.068,5)
    L=[.30,.35,.33,.25]
    for i in range(4):
        b=w+f*.36+s*((i-1.5)*.092); spread=(i-1.5)*(.16 if open_ else 0)
        if open_:
            m1=b+(f+s*spread+n*.12).normalized()*L[i]*.5; m2=m1+(f+s*spread*1.2+n*.35).normalized()*L[i]*.5; cap(b,m1,.052,.046,5); cap(m1,m2,.046,.034,5)
        else:
            m1=b+(f*.5+n*.8)*L[i]*.5; m2=m1+(n*.5-f*.9)*L[i]*.5; m3=m2+(-f*.4-n*.6)*.08; cap(b,m1,.054,.05,5); cap(m1,m2,.05,.044,5); cap(m2,m3,.044,.04,3)
    tb=w+f*.10-s*.10; 
    if open_: cap(tb,tb+(f*.6-s*.9).normalized()*.18,.062,.052,5); cap(tb+(f*.6-s*.9).normalized()*.18,tb+(f*.75-s*.6).normalized()*.34,.052,.038,5)
    else: cap(tb,tb+(f*.8+n*.7)*.2,.062,.05,5); cap(tb+(f*.8+n*.7)*.2,tb+(f*.6+n*.9+s*.6)*.26,.05,.042,5)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.convert(target="MESH"); o=bpy.context.object; o.name=name
    o.data.materials.clear(); o.data.materials.append(SKIN)
    for p in o.data.polygons: p.use_smooth=True
    dm=o.modifiers.new("d","DECIMATE"); dm.ratio=min(1,1400/max(1,len(o.data.polygons)*2)); return o
hl=hand("HandL",WL,(-.10,-.45,.9),(-.2,-.9,-.3),True); hr=hand("HandR",WR,(.12,-1,.06),(0,0,-1),False)

# --- rope belt, knot and two hanging ends
def rope(name,pts,r,twist=9):
    rings=[]; P=[Vector(p) for p in pts]
    for i,p in enumerate(P):
        tg=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=tg.orthogonal().normalized(); 
        ref=Vector((0,0,1)) if abs(tg.z)<.9 else Vector((1,0,0)); a=tg.cross(ref).normalized(); b=tg.cross(a)
        rings.append([tuple(p+(a*math.cos(t)+b*math.sin(t))*r*(1+.22*math.cos(3*(t-i*twist*.07)))) for t in TH(10)])
    return loft(name,rings,ROPE,0,True)
belt=rope("Belt",[(.80*math.sin(a),.60*math.cos(a)+.02,3.78+.05*math.cos(a)) for a in np.linspace(0,2*math.pi,60)],.065)
e1=rope("e1",[(.10+.05*math.sin(t*3),-.66-.28*t,3.75-1.75*t) for t in np.linspace(0,1,34)],.05); e2=rope("e2",[(-.08-.10*t,-.66-.22*t,3.75-1.35*t) for t in np.linspace(0,1,28)],.05)
ks=[]
for c,r in [((.01,-.68,3.76),.14),((.10+.05*math.sin(3),-.94,2.0),.10),((-.18,-.88,2.4),.10),((.10+.05*math.sin(1.8),-.83,2.72),.085)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=r,location=c); k=bpy.context.object; k.data.materials.append(ROPE); bpy.ops.object.shade_smooth(); bpy.ops.object.transform_apply(location=True); ks.append(k)
cord=join([belt,e1,e2]+ks,"Cord")
objs=[skirt,torso,hood,void,sl,sr,hl,hr,cord]
for o in objs: apply(o)
for o,r in [(skirt,.30),(torso,.36),(hood,.42),(sl,.40),(sr,.40),(hl,.7),(hr,.7),(cord,.35)]:  # phone budget
    o.modifiers.new("dec","DECIMATE").ratio=r; apply(o)
# cloth creases: darken valleys into vertex colour (Roblox multiplies it with the part colour)
for o in objs:
    me=o.data; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces); cl=bm.loops.layers.color.new("Col"); val={}
    for v in bm.verts:
        L=[e.other_vert(v).co for e in v.link_edges]; m=sum(L,Vector())/max(1,len(L)); l=sum((x-v.co).length for x in L)/max(1,len(L)); val[v]=(m-v.co).dot(v.normal)/max(l,1e-5)
    for _ in range(2): val={v:(val[v]+sum(val[e.other_vert(v)] for e in v.link_edges))/(1+len(v.link_edges)) for v in bm.verts}
    for f in bm.faces:
        for lp in f.loops:
            c=1-min(.62,max(-.0,val[lp.vert]*2.6+.14)) if o.name!="Void" else 1
            if o.name=="Skirt": c*=.62+.38*sm(lp.vert.co.z/1.3)     # dirty hem
            lp[cl]=(c,c,c,1)
    bm.to_mesh(me); bm.free()
info={}
for o in objs:
    c=[Vector(v.co) for v in o.data.vertices]; lo=[min(p[i] for p in c) for i in range(3)]; hi=[max(p[i] for p in c) for i in range(3)]
    info[o.name]=dict(center=[(a+b)/2 for a,b in zip(lo,hi)],size=[b-a for a,b in zip(lo,hi)],tris=len(o.data.polygons))
json.dump(info,open(os.path.join(OUT,"cultist.json"),"w"),indent=1); print(json.dumps({k:(v["tris"],[round(x,2) for x in v["size"]]) for k,v in info.items()}), sum(v["tris"] for v in info.values()))
bpy.ops.object.select_all(action="DESELECT")
for o in objs: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"Cultist.glb"),use_selection=True,export_yup=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,"Cultist.fbx"),use_selection=True,apply_scale_options="FBX_SCALE_ALL",colors_type="SRGB",mesh_smooth_type="FACE")
# --- previews
S.render.engine="CYCLES"; S.cycles.samples=40; S.cycles.use_denoising=False; S.render.resolution_x=560; S.render.resolution_y=760
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.25,.27,.3,1); w.node_tree.nodes["Background"].inputs[1].default_value=.5
def light(p,e,c,s=1.5):
    l=bpy.data.lights.new("l","AREA"); l.energy=e; l.color=c; l.size=s; o=bpy.data.objects.new("l",l); o.location=p; o.rotation_euler=(Vector((0,0,4))-Vector(p)).to_track_quat("-Z","Y").to_euler(); col.objects.link(o)
light((4,-6,8),900,(1,.9,.75)); light((-5,3,7),700,(.6,.75,1))
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); col.objects.link(cam); S.camera=cam
for n,p,t,l in [("front",(0,-15,5),(0,-.4,3.7),62),("three",(9,-11,6.5),(0,-.3,3.7),62),("back",(-6,13,6),(0,0,3.7),62),("hood",(1.6,-5.5,6.6),(0,-.3,5.9),62)]:
    cam.location=p; cam.data.lens=l; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler(); S.render.filepath=os.path.join(OUT,"prev_"+n+".png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"cultist.blend"))
