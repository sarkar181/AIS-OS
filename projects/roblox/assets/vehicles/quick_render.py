# Fast look at a finished car: blender -b <kind>/Car_X.blend --python quick_render.py -- out.png   (front and back view, side by side views saved as _f, _r)
import bpy, sys
from mathutils import Vector
out = sys.argv[-1]; sc = bpy.context.scene
PAINT = {"Car_Coupe": (.32, .03, .03, 1), "Car_Wagon": (.45, .42, .32, 1), "Car_Trail": (.10, .20, .13, 1), "Car_Van": (.62, .60, .54, 1), "Car_Sedan": (.12, .2, .32, 1), "Car_Pickup": (.45, .22, .1, 1), "Car_Hero": (.05, .14, .2, 1)}
name = next(o.name for o in bpy.data.objects if o.name in PAINT)
for m in bpy.data.materials:
    if m.name.startswith("Paint"): m.diffuse_color = PAINT[name]
    if m.name == "Chrome": m.diffuse_color = (.75, .77, .8, 1); m.metallic = .8; m.roughness = .3
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_shadows = True; sh.show_specular_highlight = True
w = bpy.data.worlds.new("q"); w.color = (.2, .22, .25); sc.world = w
bpy.ops.mesh.primitive_plane_add(size=60); f = bpy.data.materials.new("F"); f.diffuse_color = (.16, .17, .18, 1); bpy.context.object.data.materials.append(f)
cd = bpy.data.cameras.new("q"); cam = bpy.data.objects.new("q", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.lens = 50
sc.render.resolution_x, sc.render.resolution_y = 900, 560
for tag, loc, tgt in (("f", (-4.6, -6.4, 2.1), (0, -.1, .72)), ("r", (4.8, 6.2, 2.4), (0, .1, .75)), ("s", (9.6, 0, 1.3), (0, 0, .8))):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = out.replace(".png", f"_{tag}.png"); bpy.ops.render.render(write_still=True)
