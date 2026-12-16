# low.blend + lantern.blend -> out/Lantern_v2.glb: the three lantern parts, skinned to the rig's Lantern bone
import bpy,os
from mathutils import Matrix
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"out")
N=("LanternFrame","LanternGlass","LanternFlame")
for n in ("Body","Head","Core"): bpy.data.objects.remove(bpy.data.objects[n])
with bpy.data.libraries.load(os.path.join(OUT,"lantern.blend")) as (a,b): b.objects=[n for n in a.objects if n in N]
rig=bpy.data.objects["Rig"]; at=(rig.matrix_world@rig.data.bones["Lantern"].matrix_local).translation
for o in b.objects:
    rig.users_collection[0].objects.link(o); o.data.transform(Matrix.Translation(at)); o.parent=rig
    o.vertex_groups.clear(); g=o.vertex_groups.new(name="Lantern"); g.add(range(len(o.data.vertices)),1,"REPLACE")
    o.modifiers.new("Armature","ARMATURE").object=rig
for o in bpy.data.objects: o.select_set(o is rig or o.name in N)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"Lantern_v2.glb"),use_selection=True,export_yup=True,export_animations=False,export_skins=True,export_rest_position_armature=True,export_image_format="AUTO")
