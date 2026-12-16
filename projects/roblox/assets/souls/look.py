import bpy,sys,os
from mathutils import Vector
P=os.path.abspath("source/human_base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(P) as (a,b): b.objects=["GEO-body_male_realistic","GEO-body_female_realistic","GEO-head_animation_realistic"]
S=bpy.context.scene
for i,o in enumerate(b.objects):
    S.collection.objects.link(o); 
    print("LOC",o.name,o.location[:],o.parent,[(m.type,m.levels,m.total_levels) for m in o.modifiers if m.type=="MULTIRES"],[g.name for g in o.vertex_groups][:30],len(o.data.polygons),[k.name for k in o.data.shape_keys.key_blocks][:80] if o.data.shape_keys else "")
    for m in o.modifiers:
        if m.type=="MULTIRES": m.levels=min(1,m.total_levels); m.render_levels=m.levels
    o.parent=None; o.location=(0,0,0); bpy.context.view_layer.update()
    c=[o.matrix_world@Vector(v) for v in o.bound_box]; print("BB",[round(min(p[k] for p in c),3) for k in range(3)],[round(max(p[k] for p in c),3) for k in range(3)])
S.render.engine="BLENDER_WORKBENCH"; S.display.shading.light="MATCAP"; S.render.resolution_x=900; S.render.resolution_y=900
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type="ORTHO"
for i,o in enumerate(b.objects):
    for q in b.objects: q.hide_render=q!=o
    h=i==2
    for n,r,l in (("f",(1.5708,0,0),(0,-5,.9)),("s",(1.5708,0,1.5708),(5,0,.9))):
        cam.data.ortho_scale=.45 if h else 1.9; cam.rotation_euler=r
        c=[Vector(v) for v in o.bound_box]; m=sum(c,Vector())/8; cam.location=(l[0] or m.x,l[1] or m.y,m.z)
        print("CAM",i,n,cam.location[:])
        S.render.filepath=os.path.abspath(f"out/look_{i}{n}.png"); bpy.ops.render.render(write_still=True)
