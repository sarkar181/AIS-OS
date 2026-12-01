import bpy, math, sys
from mathutils import Vector
OUT=r"C:\Users\Acer\AppData\Local\Temp\claude\af0403362c9c0668\2f19b1be-f335-425d-8255-343ea63571d8\scratchpad\coat"
bpy.ops.wm.open_mainfile(filepath=OUT+r"\coat_build.blend")
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'
sc.render.resolution_x=480; sc.render.resolution_y=720
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[0].default_value=(0.03,0.035,0.05,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.0
def light(name,typ,loc,energy,color):
    l=bpy.data.objects.new(name,bpy.data.lights.new(name,typ)); sc.collection.objects.link(l)
    l.location=loc; l.data.energy=energy; l.data.color=color; return l
light("key","POINT",(2.5,-6,7),900,(1.0,0.85,0.65))
light("rim","POINT",(-3,4,9),500,(0.6,0.7,1.0))
light("fill","POINT",(-4,-5,3),150,(0.7,0.75,0.9))
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.lens=50
rig=bpy.data.objects["CoatRig"]
import os
DEBUG=os.environ.get('VOIDDBG')=='1'
vm=bpy.data.materials['Void']; nt=vm.node_tree; nt.nodes.clear()
em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,0,0,1) if DEBUG else (0,0,0,1)
out=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0],out.inputs[0])
def pose(open_deg):
    for pb in rig.pose.bones:
        pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0)
        if pb.name=="CoatRoot": continue
        side,row,seg=pb.name[4],int(pb.name[5]),int(pb.name[7])
        a=math.radians(open_deg)*{1:1.0,2:0.85,3:0.55}[row]*{1:1.0,2:0.25,3:0.15}[seg]
        pb.rotation_euler=(0,0,a if side=='R' else -a)
    bpy.context.view_layer.update()
PRE='dbg_' if DEBUG else ''
def shot(name,loc,tgt=(0,-0.3,5.4)):
    cam.location=loc; d=Vector(tgt)-Vector(loc)
    cam.rotation_euler=d.to_track_quat('-Z','Y' if False else 'Y').to_euler()
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=OUT+"\\"+name; bpy.ops.render.render(write_still=True)
for amt in (0,40,80):
    pose(amt)
    shot(PRE+f"lit_{amt}_front.png",(0,-17,5.6))
    shot(PRE+f"lit_{amt}_q.png",(9,-14,7.0))
print('OK')
