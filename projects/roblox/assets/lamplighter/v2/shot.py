import bpy,sys,math,os
from mathutils import Vector
out=os.path.abspath(sys.argv[sys.argv.index("--")+1])
S=bpy.context.scene
for o in S.objects:
    if o.type=="MESH" and not o.data.materials:
        m=bpy.data.materials.new("c"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs[0].default_value=(.09,.085,.08,1); b.inputs["Roughness"].default_value=.55; o.data.materials.append(m)
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.05,.055,.07,1)
def L(p,e,c,s=2):
    d=bpy.data.lights.new("l","AREA"); d.energy=e; d.color=c; d.size=s; o=bpy.data.objects.new("l",d); S.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector((0,0,7))-Vector(p)).to_track_quat("-Z","Y").to_euler()
L((-7,8,11),900,(1,.85,.7)); L((8,5,8),350,(.7,.8,1)); L((3,-9,11),900,(.8,.9,1))
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(c); S.camera=c; c.data.type="ORTHO"
S.render.engine="BLENDER_EEVEE"; S.view_settings.view_transform="AgX"; S.view_settings.exposure=.7
for n,(d,at,sc,r) in {"front":((0,30,0),(0,0,6),12.6,(420,1000)),"side":((30,0,0),(0,0,6),12.6,(420,1000)),"back":((0,-30,0),(0,0,6),12.6,(420,1000)),"q":((-18,24,4),(0,0,6),12.6,(420,1000)),"bust":((-8,24,1),(0,.5,9.8),4.4,(800,1000))}.items():
    c.location=Vector(at)+Vector(d); c.rotation_euler=(Vector(at)-c.location).to_track_quat("-Z","Y").to_euler(); c.data.ortho_scale=sc; S.render.resolution_x,S.render.resolution_y=r; S.render.filepath=f"{out}_{n}.png"; bpy.ops.render.render(write_still=True)
