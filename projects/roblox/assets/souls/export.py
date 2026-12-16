import bpy,sys,os
n=sys.argv[-1]; keep={"soul":["Rig","Body","Shroud"],"face":["FaceRig","Face"]}[n]
for o in list(bpy.data.objects):
    if o.name not in keep: bpy.data.objects.remove(o)
for m in bpy.data.materials: m.use_nodes=False; m.diffuse_color=(1,1,1,1)
for o in bpy.data.objects:
    if o.type=="MESH":
        o.data.materials.clear(); m=bpy.data.materials.new(o.name+"Mat"); o.data.materials.append(m); o.data.name=o.name
        print(o.name,"TRIS",sum(len(p.vertices)-2 for p in o.data.polygons),"DIM",[round(x,3) for x in o.dimensions],"MAXINF",max(len(v.groups) for v in o.data.vertices))
bpy.ops.object.select_all(action="SELECT")
out=os.path.abspath("out/"+{"soul":"VeiledFigure","face":"PressedFace"}[n])
bpy.ops.export_scene.gltf(filepath=out+".glb",use_selection=True,export_yup=True,export_animations=False,export_skins=True,export_vertex_color="ACTIVE",export_all_influences=False,export_rest_position_armature=True)
bpy.ops.export_scene.fbx(filepath=out+".fbx",use_selection=True,apply_scale_options="FBX_SCALE_ALL",colors_type="SRGB",add_leaf_bones=False,bake_anim=False,mesh_smooth_type="FACE")
