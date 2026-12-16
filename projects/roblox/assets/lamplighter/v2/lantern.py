# his antique oil lantern: iron frame, glass, flame. Handle top at 0, base at -1.56 (studs). blender -b -P lantern.py
import bpy,bmesh,math,os,json
import numpy as np
from mathutils import Matrix,Vector
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"out"); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; col=S.collection
def obj(n,v,f,smooth=True):
    m=bpy.data.meshes.new(n); m.from_pydata(v,[],f); m.validate(); o=bpy.data.objects.new(n,m); col.objects.link(o)
    for p in m.polygons: p.use_smooth=smooth
    return o
def lathe(n,prof,seg,close=True): # prof: (r,y) top to bottom
    v=[];f=[]
    for r,y in prof:
        for k in range(seg): a=2*math.pi*k/seg; v.append((r*math.cos(a),r*math.sin(a),y))
    for i in range(len(prof)-1):
        for k in range(seg): a=i*seg+k;b=i*seg+(k+1)%seg; f.append((a,a+seg,b+seg,b))
    if close: f.append(tuple(range(seg))); f.append(tuple(reversed(range((len(prof)-1)*seg,len(prof)*seg))))
    return obj(n,v,f)
def wire(n,pts,r,seg=6,loop=False):
    P=[Vector(p) for p in pts]; N=len(P); v=[];f=[]; up=None
    for i,p in enumerate(P):
        t=(P[(i+1)%N]-P[i-1]) if loop else (P[min(i+1,N-1)]-P[max(i-1,0)]); t.normalize()
        if up is None: up=t.orthogonal().normalized()
        up=(up-t*up.dot(t)).normalized(); b=t.cross(up)
        rr=r(i/(N-1)) if callable(r) else r
        for k in range(seg): a=2*math.pi*k/seg; v.append(p+(up*math.cos(a)+b*math.sin(a))*rr)
    for i in range(N if loop else N-1):
        for k in range(seg): a=i*seg+k;b=i*seg+(k+1)%seg;c=((i+1)%N)*seg; f.append((a,b,c+(k+1)%seg,c+k))
    if not loop: f.append(tuple(reversed(range(seg)))); f.append(tuple(range((N-1)*seg,N*seg)))
    return obj(n,v,f)
ring=lambda R,y,r,n=20:wire("ring",[(R*math.cos(2*math.pi*k/n),R*math.sin(2*math.pi*k/n),y) for k in range(n)],r,5,True)
P=[]
# base: an oil tank with a rolled foot and a shoulder, then the burner
P.append(lathe("tank",[(.10,-1.17),(.17,-1.19),(.19,-1.215),(.285,-1.25),(.335,-1.30),(.345,-1.36),(.345,-1.44),(.33,-1.475),(.36,-1.495),(.375,-1.52),(.37,-1.55),(.34,-1.56)],20))
P.append(lathe("burner",[(.05,-1.06),(.085,-1.075),(.095,-1.11),(.15,-1.125),(.155,-1.17)],12))
P.append(lathe("plate",[(.23,-1.13),(.25,-1.14),(.25,-1.165),(.23,-1.175)],18))
P.append(lathe("filler",[(.055,-1.23),(.06,-1.24),(.06,-1.30)],8)); P[-1].location=(.22,.1,0)
# top: rim, flared hood, chimney with a lid
P.append(lathe("hood",[(.12,-.43),(.135,-.47),(.17,-.505),(.275,-.555),(.31,-.585),(.305,-.61),(.23,-.625)],20))
P.append(lathe("chimney",[(.135,-.335),(.135,-.43),(.12,-.445)],14))
P.append(lathe("lid",[(.02,-.265),(.05,-.27),(.10,-.29),(.185,-.325),(.19,-.345),(.13,-.35)],16))
for k in range(6): # vents: dark slots standing proud of the chimney
    a=math.pi*k/3; P.append(wire("slot",[(.136*math.cos(a),.136*math.sin(a),-.365),(.136*math.cos(a),.136*math.sin(a),-.41)],.018,5))
# the cage round the glass: four bowed bars, two hoops, crossed wires
for k in range(4):
    a=math.pi/4+math.pi*k/2; pr=[(.235,-.60),(.272,-.70),(.287,-.85),(.28,-1.0),(.245,-1.15)]
    P.append(wire("bar",[(r*math.cos(a),r*math.sin(a),y) for r,y in pr],.014,5))
for y,r in ((-.74,.281),(-1.0,.283)): P.append(ring(r,y,.012))
# side tubes of a hurricane lantern, carrying the handle
for s in (1,-1):
    P.append(wire("tube",[(s*.30,0,-1.33),(s*.40,0,-1.29),(s*.425,0,-1.18),(s*.425,0,-.75),(s*.41,0,-.62),(s*.33,0,-.56),(s*.22,0,-.53)],.034,7))
    P.append(lathe("ear",[(.035,-.0),(.045,.01),(.045,.04),(.035,.05)],8)); P[-1].rotation_euler=(0,math.pi/2,0); P[-1].location=(s*.425-.025+(.0 if s>0 else 0),0,-.64)
# the handle: a thin wire bail, a little bent, with a worn grip where he holds it
P.append(wire("bail",[(.44*math.cos(a)*(1 if abs(math.cos(a))<.9 else 1),.0+.012*math.sin(3*a),-.64+.64*math.sin(a)**.8 if math.sin(a)>0 else -.64) for a in np.linspace(0,math.pi,19)],.016,6))
for o in P: o.data.name=o.name
bpy.ops.object.select_all(action="DESELECT")
for o in P: o.select_set(True)
bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.join(); fr=P[0]; fr.name="LanternFrame"
# dents, so it is not a perfect lathe
from mathutils import noise
for v in fr.data.vertices:
    n=noise.noise_vector(v.co*4.5)*.012+noise.noise_vector(v.co*1.6+Vector((5,5,5)))*.014; v.co+=Vector((n.x,n.y,n.z*.5)) if v.co.z<-.3 else Vector()
gl=lathe("LanternGlass",[(.135,-.60),(.175,-.65),(.222,-.74),(.24,-.85),(.232,-.97),(.195,-1.07),(.155,-1.135)],18,False)
fl=lathe("LanternFlame",[(.002,-.80),(.018,-.85),(.042,-.92),(.056,-.985),(.046,-1.035),(.018,-1.06)],8)
for v in fl.data.vertices: t=(v.co.z+1.06)/.26; v.co.x+=.02*math.sin(t*5); v.co.y*=.75
# UV + bake iron
def sel(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
for o in (fr,gl,fl):
    sel(o); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.004); bpy.ops.object.mode_set(mode="OBJECT")
sel(fr); bpy.ops.object.shade_smooth_by_angle(angle=.7) if hasattr(bpy.ops.object,"shade_smooth_by_angle") else None
N=1024; S.render.engine="CYCLES"; S.cycles.device="CPU"; S.cycles.samples=32
m=bpy.data.materials.new("Iron"); m.use_nodes=True; nt=m.node_tree; A=nt.nodes.new; bs=nt.nodes["Principled BSDF"]; L=nt.links.new
co=A("ShaderNodeTexCoord"); n1=A("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value=7; n1.inputs["Detail"].default_value=8; n2=A("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=38; n2.inputs["Detail"].default_value=6
ge=A("ShaderNodeNewGeometry"); r1=A("ShaderNodeValToRGB"); r1.color_ramp.elements[0].position=.44; r1.color_ramp.elements[1].position=.68; r1.color_ramp.elements[0].color=(.016,.015,.014,1); r1.color_ramp.elements[1].color=(.075,.028,.012,1)
edge=A("ShaderNodeValToRGB"); edge.color_ramp.elements[0].position=.53; edge.color_ramp.elements[1].position=.62
mix=A("ShaderNodeMix"); mix.data_type="RGBA"; ao=A("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=.12; mul=A("ShaderNodeMix"); mul.data_type="RGBA"; mul.blend_type="MULTIPLY"; mul.inputs[0].default_value=.8
for x in (n1,n2): L(co.outputs["Object"],x.inputs["Vector"])
ma=A("ShaderNodeMath"); ma.operation="MULTIPLY_ADD"; L(n2.outputs[0],ma.inputs[0]); ma.inputs[1].default_value=.35; L(n1.outputs[0],ma.inputs[2]); sb=A("ShaderNodeMath"); sb.operation="SUBTRACT"; L(ma.outputs[0],sb.inputs[0]); sb.inputs[1].default_value=.17; L(sb.outputs[0],r1.inputs[0])
L(ge.outputs["Pointiness"],edge.inputs[0]); L(edge.outputs[0],mix.inputs[0]); L(r1.outputs[0],mix.inputs[6]); mix.inputs[7].default_value=(.17,.155,.14,1); L(mix.outputs[2],mul.inputs[6]); L(ao.outputs[0],mul.inputs[7])
rg=A("ShaderNodeMapRange"); L(sb.outputs[0],rg.inputs[0]); rg.inputs[1].default_value=.4; rg.inputs[2].default_value=.7; rg.inputs[3].default_value=.42; rg.inputs[4].default_value=.9
bp=A("ShaderNodeBump"); bp.inputs["Strength"].default_value=.35; bp.inputs["Distance"].default_value=.012; L(ma.outputs[0],bp.inputs["Height"])
em=A("ShaderNodeEmission"); out=nt.nodes["Material Output"]; tx=A("ShaderNodeTexImage"); fr.data.materials.clear(); fr.data.materials.append(m)
def bake(src,name,srgb,kind="EMIT"):
    i=bpy.data.images.new(name,N,N); i.colorspace_settings.name="sRGB" if srgb else "Non-Color"; tx.image=i; nt.nodes.active=tx; sel(fr)
    if kind=="EMIT": L(src,em.inputs[0]); L(em.outputs[0],out.inputs[0])
    else: L(bs.outputs[0],out.inputs[0]); L(bp.outputs[0],bs.inputs["Normal"])
    S.render.bake.margin=6; bpy.ops.object.bake(type=kind); i.filepath_raw=os.path.join(OUT,name+".png"); i.file_format="PNG"; i.save(); return i
ic=bake(mul.outputs[2],"Lantern_Color",True); ir=bake(rg.outputs[0],"Lantern_Rough",False); ino=bake(None,"Lantern_Normal",False,"NORMAL")
def plain(n,o,setup): m=bpy.data.materials.new(n); m.use_nodes=True; setup(m.node_tree,m.node_tree.nodes["Principled BSDF"]); o.data.materials.clear(); o.data.materials.append(m); return m
def iron(nt,b):
    t=[nt.nodes.new("ShaderNodeTexImage") for _ in range(3)]
    for x,i in zip(t,(ic,ir,ino)): x.image=i
    nm=nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t[0].outputs[0],b.inputs[0]); nt.links.new(t[1].outputs[0],b.inputs["Roughness"]); nt.links.new(t[2].outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],b.inputs["Normal"]); b.inputs["Metallic"].default_value=.6
plain("LanternIron",fr,iron)
def gs(nt,b): b.inputs[0].default_value=(.75,.62,.42,1); b.inputs["Alpha"].default_value=.22; b.inputs["Roughness"].default_value=.12
def fs(nt,b): b.inputs[0].default_value=(1,.45,.1,1); b.inputs["Emission Color"].default_value=(1,.36,.06,1); b.inputs["Emission Strength"].default_value=14
plain("LanternGlass",gl,gs); plain("LanternFlame",fl,fs)
for o in (fr,gl,fl): print("TRIS",o.name,sum(len(p.vertices)-2 for p in o.data.polygons))
# pictures
ob=[fr,gl,fl]; w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.03,.037,.05,1)
def Li(p,e,c,s=1,t="AREA"):
    d=bpy.data.lights.new("l",t); d.energy=e; d.color=c
    if t=="AREA": d.size=s
    o=bpy.data.objects.new("l",d); col.objects.link(o); o.location=p
    if t=="AREA": o.rotation_euler=(Vector((0,0,-.8))-Vector(p)).to_track_quat("-Z","Y").to_euler()
    return o
ls=[Li((-2.5,-2.5,1.5),70,(.75,.85,1),2),Li((2.5,2,1),60,(.7,.82,1),2),Li((0,0,-.95),7,(1,.55,.2),t="POINT")]
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-1.56)); g=bpy.context.object; gm=bpy.data.materials.new("g"); gm.use_nodes=True; gm.node_tree.nodes["Principled BSDF"].inputs[0].default_value=(.05,.05,.055,1); g.data.materials.append(gm); ls.append(g)
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); col.objects.link(c); S.camera=c; S.render.resolution_x=640; S.render.resolution_y=860; S.cycles.samples=48; S.cycles.use_denoising=True; S.view_settings.view_transform="AgX"; c.data.lens=70
for n,p in (("front",(0,-5,-.2)),("side",(5,0,-.2)),("q",(-3.2,-3.6,.9))):
    c.location=p; c.rotation_euler=(Vector((0,0,-.78))-Vector(p)).to_track_quat("-Z","Y").to_euler(); S.render.filepath=os.path.join(OUT,"lan_"+n+".png"); bpy.ops.render.render(write_still=True)
for o in ls+[c]: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"lantern.blend"))
