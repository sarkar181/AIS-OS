import bpy,os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"out")
for o in bpy.data.objects: o.select_set(o.name in("Rig","Body","Head","Core"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"Lamplighter_v2.glb"),use_selection=True,export_yup=True,export_animations=False,export_skins=True,export_rest_position_armature=True,export_image_format="AUTO")
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,"Lamplighter_v2.fbx"),use_selection=True,apply_scale_options="FBX_SCALE_ALL",add_leaf_bones=False,bake_anim=False,mesh_smooth_type="FACE",path_mode="COPY",embed_textures=True)
