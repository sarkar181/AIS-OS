import bpy,math,os
from mathutils import Vector,Matrix
S=bpy.context.scene; rig=bpy.data.objects["Rig"]
S.render.engine="BLENDER_EEVEE"; S.render.resolution_x=560; S.render.resolution_y=900
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.012,.016,.016,1)
def L(p,e,c,s=1.5):
    l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new("l",l); o.location=p; o.rotation_euler=(Vector((0,0,3))-Vector(p)).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(o)
L((0,7,8),900,(.8,.95,1)); L((-6,-7,7),420,(.8,.95,1)); L((5,-5,2),80,(1,.9,.8))
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.lens=60
def look(p,t): cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler()
def rot(n,x=0,y=0,z=0):  # turn a bone round armature axes
    b=rig.pose.bones[n]; bpy.context.view_layer.update(); m=b.matrix.copy(); h=m.translation.copy()
    b.matrix=Matrix.Translation(h)@(Matrix.Rotation(math.radians(z),4,"Z")@Matrix.Rotation(math.radians(y),4,"Y")@Matrix.Rotation(math.radians(x),4,"X"))@Matrix.Translation(-h)@m; bpy.context.view_layer.update()
def r(n): S.render.filepath=os.path.abspath(f"out/s_{n}.png"); bpy.ops.render.render(write_still=True)
look((0,-13,3.3),(0,0,2.9)); r("a"); look((11,-7,3.6),(0,0,2.9)); r("b"); look((0,-3.4,5.4),(0,0,5.2)); r("c")
rot("Spine",14); rot("Chest",16); rot("Neck",20); rot("Head",28)
for s,n in ((1,"L"),(-1,"R")): rot("Arm"+n,x=-62,y=s*22); rot("Fore"+n,x=-22); rot("Hand"+n,x=25)
rot("Jaw",22); look((6,-12,3.6),(0,-.6,3)); r("d"); look((0,-13,3.3),(0,0,2.9)); r("e")
