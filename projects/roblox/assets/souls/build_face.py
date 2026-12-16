# Night Shift - the face that presses out of his chest. Run: blender -b -P build_face.py   (CC0 head, Blender Studio)
# Black skin stretched over a person's face: front half of a head, edges sink flat into his body. Bone "Jaw" opens the mouth.
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix, noise
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"out"); PACK=os.path.join(H,"source/human_base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
with bpy.data.libraries.load(PACK) as (a,b): b.objects=["GEO-body_male_realistic"]
o=b.objects[0]; S.collection.objects.link(o); o.location=(0,0,0)
for m in o.modifiers: m.levels=2
bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
from mathutils.bvhtree import BVHTree
T=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons])
# shrink-wrap a sheet over the front of the face: skin has no holes, so eyes, nostrils and lips become dents
NX,NZ=45,59; W_,ZA,ZB=.125,1.425,1.70; NOSE=1.5407; MOUTH=NOSE-.042; EYE=NOSE+.037; V=[];C=[];E_=[]
ZS=sorted([ZA+(ZB-ZA)*j/47 for j in range(48) if abs(ZA+(ZB-ZA)*j/47-MOUTH)>.0062]+[MOUTH+.005*(k/5-1) for k in range(11)]); NZ=len(ZS)
def sm(x,a,b): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
for j in range(NZ):
    for i in range(NX):
        x=(i/(NX-1)*2-1)*W_; z=ZS[j]; h=T.ray_cast(Vector((x,-1,z)),Vector((0,1,0))); y=h[0].y if h[0] else .05
        e=math.sqrt((x/.072)**2+((z-1.565)/.118)**2); k=sm(e,.72,1.32); y=max(-.2,min(y,.0)); y=y*(1-k)+(.0)*k; E_.append(e)
        c=1.
        for s in (1,-1):
            d=((x-s*.033)/.021)**2+((z-EYE)/.016)**2; y+=.026*math.exp(-d); c-=.75*math.exp(-d**2)
            d=((x-s*.05)/.018)**2+((z-1.528)/.026)**2; y+=.010*math.exp(-d)
        V.append([x,y,z]); C.append(c)
V=np.array(V); idx=lambda i,j:j*NX+i
G=V[:,1].reshape(NZ,NX)
for _ in range(2): G[1:-1,1:-1]=.5*G[1:-1,1:-1]+.125*(G[2:,1:-1]+G[:-2,1:-1]+G[1:-1,2:]+G[1:-1,:-2])
V[:,1]=G.ravel()
F=[(idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)) for j in range(NZ-1) for i in range(NX-1) if min(E_[idx(i,j)],E_[idx(i+1,j+1)])<1.22]
K=3.6/ .118*.118; P=V.copy(); P[:,2]-=1.565; P[:,1]+=.035; P*=K
m=bpy.data.meshes.new("Face"); m.from_pydata(P.tolist(),[],F); f=bpy.data.objects.new("Face",m); S.collection.objects.link(f)
for p in m.polygons: p.use_smooth=True
arm=bpy.data.armatures.new("R"); rig=bpy.data.objects.new("FaceRig",arm); S.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode="EDIT")
r=arm.edit_bones.new("Skin"); r.head=(0,0,0); r.tail=(0,0,.2); jb=arm.edit_bones.new("Jaw"); jb.head=((0,.06*K,(1.545-1.565)*K)); jb.tail=(0,-.06*K,(1.47-1.565)*K); jb.parent=r; mb=arm.edit_bones.new("Mouth"); mb.head=(0,-.1*K,(MOUTH-1.565)*K); mb.tail=(0,-.1*K,(MOUTH-1.565)*K+.2); mb.parent=r; bpy.ops.object.mode_set(mode="OBJECT")
g2=f.vertex_groups.new(name="Mouth"); g0,g1=f.vertex_groups.new(name="Skin"),f.vertex_groups.new(name="Jaw")
for i,(x,y,z) in enumerate(V):
    low=sm(MOUTH-z,.0028,.0052); fade=(1-sm(abs(x),.026,.062))*(1-sm(MOUTH-z,.045,.072)); w=low*fade
    o2=math.sqrt(max(0,1-min(1,abs(x)/.027)**2))*(1-sm(abs(z-MOUTH),.0022,.0042)); w*=1-o2
    g0.add([i],max(0,1-w-o2),"REPLACE"); g1.add([i],w,"REPLACE"); g2.add([i],o2,"REPLACE")
    C[i]*=1-.97*(1-sm(abs(z-MOUTH),.002,.0048))*(1-sm(abs(x),.022,.03))
ca=m.color_attributes.new("Col","FLOAT_COLOR","POINT")
for i,c in enumerate(C): ca.data[i].color=(c,c,c,1)
f.parent=rig; f.modifiers.new("A","ARMATURE").object=rig
mt=bpy.data.materials.new("Skin"); mt.use_nodes=True; t=mt.node_tree; b_=t.nodes["Principled BSDF"]; v=t.nodes.new("ShaderNodeVertexColor"); v.layer_name="Col"; x=t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; x.inputs[6].default_value=(.03,.026,.026,1); t.links.new(v.outputs[0],x.inputs[7]); t.links.new(x.outputs[2],b_.inputs["Base Color"]); b_.inputs["Roughness"].default_value=.42; m.materials.append(mt)
print("TRIS",len(F)*2); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"face.blend"))
# preview: in a black chest
S.render.engine="BLENDER_EEVEE"; S.render.resolution_x=420; S.render.resolution_y=560; w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.004,.005,.005,1)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(0,.335,0),segments=48,ring_count=24); c=bpy.context.object; c.scale=(.5,.33,1.5); c.data.materials.append(bpy.data.materials.new("chest")); cm=c.data.materials[0]; cm.use_nodes=True; cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.03,.026,.026,1); cm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.42
for p in c.data.polygons: p.use_smooth=True
def L(p,e,c_): l=bpy.data.lights.new("l","POINT"); l.energy=e; l.color=c_; l.shadow_soft_size=.15; q=bpy.data.objects.new("l",l); q.location=p; S.collection.objects.link(q); return l
L((-2.2,-2,2.4),130,(.75,.95,.95)); L((2,-1,1.5),40,(.75,.95,.95)); red=L((.1,-1.5,-1),0,(1,.05,.02))
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.location=(0,-4.2,-.5); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=70
for k,(push,jaw,rd) in enumerate([(.0,0,0),(.45,0,0),(1,4,10),(1,26,45),(.5,16,10)]):
    rig.location=(0,.17*(1-push)+.0,0); rig.scale=(1,max(.05,push),1); b=rig.pose.bones["Jaw"]; b.rotation_mode="XYZ"; b.matrix=Matrix.Translation(b.bone.head_local)@Matrix.Rotation(math.radians(jaw),4,"X")@Matrix.Translation(-b.bone.head_local)@b.bone.matrix_local; red.energy=rd
    b=rig.pose.bones["Mouth"]; b.matrix=Matrix.Translation(Vector((0,.05*K*min(1,jaw/20),-.012*K*min(1,jaw/20))))@b.bone.matrix_local
    S.render.filepath=os.path.join(OUT,f"face_{k}.png"); bpy.ops.render.render(write_still=True)
