import bpy, math, json, sys
from mathutils import Vector, Matrix, Quaternion

OUT = r"C:\Users\Acer\AppData\Local\Temp\claude\af0403362c9c0668\2f19b1be-f335-425d-8255-343ea63571d8\scratchpad\coat"
RIG = r"C:\Users\Acer\Documents\milllion\AIS-OS\projects\roblox\assets\lamplighter\lamplighter_rig.json"
bpy.ops.wm.open_mainfile(filepath=OUT + r"\full_build.blend")
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 640
sc.render.resolution_y = 520
spec = json.load(open(OUT + r"\tendril_spec.json"))
rig = json.load(open(RIG))

# ---------- world, lights ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.014, 0.022, 1)
def light(name, loc, energy, color, size=0.3):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.location = loc; l.data.energy = energy; l.data.color = color; l.data.shadow_soft_size = size; return l
moon = light("moon", (-4, 8, 15), 3500, (0.55, 0.65, 1.0), 2)
fill = light("fill", (12, -6, 6), 1400, (0.5, 0.55, 0.75), 4)
rim = light("rim", (-6, -4, 9), 900, (0.6, 0.7, 1.0), 2)
lamp = light("lantern", (0, 0, 0), 0, (1.0, 0.62, 0.3), 0.1)
ground = bpy.data.objects.new("ground", bpy.data.meshes.new("g")); sc.collection.objects.link(ground)
import bmesh
gb = bmesh.new(); bmesh.ops.create_grid(gb, x_segments=1, y_segments=1, size=20); gb.to_mesh(ground.data); gb.free()
gm = bpy.data.materials.new("gm"); gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.03, 0.035, 1)
ground.data.materials.append(gm)
void_mat = bpy.data.materials["Void"]; nt = void_mat.node_tree; nt.nodes.clear()
em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0, 0, 0, 1)
nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])

# ---------- rigid body parts: parent by joint tree so FK works ----------
def obj(part):
    for n in (part, part + ".001"):
        if n in bpy.data.objects: return bpy.data.objects[n]
def to_b(p): return Vector((-p[0], p[2], p[1]))     # Roblox (x,y,z) -> Blender
pivot = {}
for jn, j in rig["joints"].items():
    c, p = obj(j["p1"]), obj(j["p0"]) if j["p0"] != "HumanoidRootPart" else None
    pivot[j["p1"]] = to_b(j["pos"])
    if c and p:
        mw = c.matrix_world.copy(); c.parent = p; c.matrix_world = mw
torso = bpy.data.objects["Torso"]
for n in ("CoatFront", "CoatVoid", "CoatRig", "TendrilRig"):
    o = bpy.data.objects[n]
    if o.parent is None:
        mw = o.matrix_world.copy(); o.parent = torso; o.matrix_world = mw
for n in ("UpperArmL", "UpperArmR", "Neck", "UpperLegL", "UpperLegR"):
    o = obj(n); mw = o.matrix_world.copy(); o.parent = torso; o.matrix_world = mw
rest = {o.name: o.matrix_world.copy() for o in bpy.data.objects}
base_local = {o.name: o.matrix_basis.copy() for o in bpy.data.objects}

def reset():
    for o in bpy.data.objects:
        if o.name in base_local: o.matrix_basis = base_local[o.name].copy()
    bpy.context.view_layer.update()

def rot_part(part, axis, deg):
    o = obj(part); P = o.matrix_world @ (o.matrix_world.inverted() @ pivot[part])
    R = Matrix.Rotation(math.radians(deg), 4, axis)
    o.matrix_world = Matrix.Translation(P) @ R @ Matrix.Translation(-P) @ o.matrix_world
    bpy.context.view_layer.update()

# ---------- coat ----------
crig = bpy.data.objects["CoatRig"]
def coat(open_deg):
    for pb in crig.pose.bones:
        pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0)
        if pb.name == "CoatRoot": continue
        side, row, seg = pb.name[4], int(pb.name[5]), int(pb.name[7])
        a = math.radians(open_deg) * {1: 1.0, 2: 0.85, 3: 0.55}[row] * {1: 1.0, 2: 0.25, 3: 0.15}[seg]
        pb.rotation_euler = (0, 0, a if side == 'R' else -a)
    bpy.context.view_layer.update()

# ---------- tendrils: make each chain follow a path (same method the Luau will use) ----------
trig = bpy.data.objects["TendrilRig"]
def follow(name, path):
    s = spec[name]; n = s["bones"]; seg = s["length"] / n
    inv = trig.matrix_world.inverted()
    for k in range(n):
        pb = trig.pose.bones[f"{name}_{k + 1}"]
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for k in range(n):
        pb = trig.pose.bones[f"{name}_{k + 1}"]
        head_w = trig.matrix_world @ pb.head if k else path(0.0)
        tgt = path((k + 1) * seg)
        d = (tgt - head_w).normalized()
        rest_w = trig.matrix_world @ pb.bone.matrix_local
        ry = rest_w.to_3x3().col[1].normalized()
        q = ry.rotation_difference(d)
        mw = Matrix.Translation(head_w) @ q.to_matrix().to_4x4() @ rest_w.to_3x3().to_4x4()
        pb.matrix = inv @ mw
        bpy.context.view_layer.update()

def root_w(name): return trig.matrix_world @ Vector(spec[name]["root"])

def curl_path(name, out=1.0, kup=0.0, kside=0.0, wob=0.0, phase=0.0):
    """Integrate a direction that bends more toward the tip: a slow curling tendril."""
    s0 = spec[name]; L = s0["length"]; d0 = (trig.matrix_world.to_3x3() @ Vector(s0["dir"])).normalized()
    side = d0.cross(Vector((0, 0, 1))).normalized(); up = side.cross(d0).normalized()
    pts = [root_w(name)]; d = d0.copy(); steps = 120; ds = L / steps
    for i in range(steps):
        t = i / steps
        k = (t ** 1.8) * 2.4 / max(out, 0.35)
        d = (Quaternion(side, (kup * k + wob * 0.35 * math.sin(4 * t + phase)) * ds) @ d)
        d = (Quaternion(up, (kside * k + wob * 0.35 * math.cos(3 * t + phase)) * ds) @ d).normalized()
        pts.append(pts[-1] + d * ds * out)
    def P(s):
        f = max(0, min(steps, s / ds)); i = min(steps - 1, int(f)); u = f - i
        return pts[i].lerp(pts[i + 1], u)
    return P

def bezier(p0, p1, p2, p3, t):
    a = p0.lerp(p1, t); b = p1.lerp(p2, t); c = p2.lerp(p3, t)
    return a.lerp(b, t).lerp(b.lerp(c, t), t)

def reach_wrap(name, target, center, radius, turns_dir=1, rise=0.0, pull=1.6):
    """Bezier from the root to a point on a circle round `center`, then wrap round it."""
    s0 = spec[name]; L = s0["length"]; r0 = root_w(name)
    d0 = (trig.matrix_world.to_3x3() @ Vector(s0["dir"])).normalized()
    a0 = math.atan2(target.y - center.y, target.x - center.x)
    tang = Vector((-math.sin(a0), math.cos(a0), 0)) * turns_dir
    p1 = r0 + d0 * pull; p2 = target - tang * pull
    samples = [bezier(r0, p1, p2, target, i / 60) for i in range(61)]
    arc = [0.0]
    for i in range(60): arc.append(arc[-1] + (samples[i + 1] - samples[i]).length)
    Lb = arc[-1]
    def P(s):
        if s <= Lb:
            for i in range(60):
                if arc[i + 1] >= s:
                    u = (s - arc[i]) / max(1e-6, arc[i + 1] - arc[i]); return samples[i].lerp(samples[i + 1], u)
        a = a0 + turns_dir * (s - Lb) / radius
        return center + Vector((math.cos(a) * radius, math.sin(a) * radius, rise * (s - Lb)))
    return P

def tendrils_hidden(h):
    trig_obj = bpy.data.objects["Tendrils"]; trig_obj.hide_render = h

# ---------- stand-in player (blocky, ~5.2 studs, red work cap) ----------
pm = bpy.data.materials.new("player"); pm.use_nodes = True
pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.36, 0.42, 1)
cm = bpy.data.materials.new("cap"); cm.use_nodes = True
cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.05, 0.04, 1)
sk = bpy.data.materials.new("skin"); sk.use_nodes = True
sk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.6, 0.5, 1)
player = bpy.data.objects.new("Player", None); sc.collection.objects.link(player)
def box(name, size, loc, mat):
    me = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0); b.to_mesh(me); b.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.scale = size; o.location = loc; o.parent = player; me.materials.append(mat); return o
box("p_torso", (1.9, 0.95, 1.9), (0, 0, 2.95), pm)
box("p_head", (1.1, 1.1, 1.1), (0, 0, 4.45), sk)
box("p_cap", (1.2, 1.25, 0.35), (0, -0.08, 5.1), cm)
box("p_armL", (0.9, 0.9, 1.95), (-1.42, 0, 2.95), pm)
box("p_armR", (0.9, 0.9, 1.95), (1.42, 0, 2.95), pm)
box("p_legL", (0.92, 0.92, 2.0), (-0.48, 0, 1.0), pm)
box("p_legR", (0.92, 0.92, 2.0), (0.48, 0, 1.0), pm)
def place_player(y, lean=0.0, z=0.0, hidden=False, alpha=1.0):
    player.location = (0.05, y, z); player.rotation_euler = (math.radians(lean), 0, 0)
    for c in player.children: c.hide_render = hidden
    bpy.context.view_layer.update()

# ---------- camera ----------
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 35
def aim(loc, tgt):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def lantern(on):
    g = obj("LanternGlass"); lamp.location = g.matrix_world.translation
    lamp.data.energy = 120 if on else 8
    m = g.active_material
    if on and m and m.use_nodes:
        pass

frames = []
def shot(tag):
    lantern(tag in ("7",))
    p = OUT + rf"\sb_{tag}.png"; sc.render.filepath = p; bpy.ops.render.render(write_still=True); frames.append(p)

CAM_A = ((14.5, -11.0, 9.5), (0, -1.5, 5.0))      # 3/4 wide: both characters
# 1 Approach: close in the dark, head tilts, arms hang low, lantern swings
reset(); coat(0); tendrils_hidden(True); place_player(-3.3)
rot_part("Head", Vector((0, 1, 0)), -28); rot_part("UpperArmL", Vector((1, 0, 0)), -6); rot_part("UpperArmR", Vector((1, 0, 0)), 12)
aim(*CAM_A); shot("1")
# 2 Coat opens: arms rise, coat parts
reset(); coat(40); tendrils_hidden(True); place_player(-3.3)
rot_part("Head", Vector((0, 1, 0)), -28)
rot_part("UpperArmL", Vector((0, 1, 0)), 30); rot_part("UpperArmR", Vector((0, 1, 0)), -30); rot_part("UpperArmL", Vector((1, 0, 0)), -25); rot_part("UpperArmR", Vector((1, 0, 0)), -25)
aim(*CAM_A); shot("2")
# 3 Tendrils emerge: curl and reach on their own
reset(); coat(80); tendrils_hidden(False); place_player(-3.3)
rot_part("Head", Vector((0, 1, 0)), -28)
rot_part("UpperArmL", Vector((0, 1, 0)), 45); rot_part("UpperArmR", Vector((0, 1, 0)), -45); rot_part("UpperArmL", Vector((1, 0, 0)), -35); rot_part("UpperArmR", Vector((1, 0, 0)), -35)
for i, (n, ku, ks, ph) in enumerate([("T1", 0.9, 0.3, 0), ("T2", -0.6, -0.8, 1), ("T3", -0.5, 0.9, 2), ("T4", 1.1, -0.4, 3), ("T5", 1.0, 0.5, 4), ("T6", -1.2, 0.2, 5)]):
    follow(n, curl_path(n, out=0.55, kup=ku, kside=ks, wob=0.6, phase=ph))
aim(*CAM_A); shot("3")
# 4 Capture: one round the waist, others to arms and shoulders
reset(); coat(85); tendrils_hidden(False); place_player(-3.0)
rot_part("Head", Vector((0, 1, 0)), -28)
rot_part("UpperArmL", Vector((0, 1, 0)), 50); rot_part("UpperArmR", Vector((0, 1, 0)), -50); rot_part("UpperArmL", Vector((1, 0, 0)), -40); rot_part("UpperArmR", Vector((1, 0, 0)), -40)
P0 = player.location
follow("T1", reach_wrap("T1", Vector((P0.x + 1.15, P0.y + 0.2, 2.7)), Vector((P0.x, P0.y, 2.7)), 1.18, turns_dir=-1, rise=0.03))
follow("T2", reach_wrap("T2", Vector((P0.x - 1.95, P0.y + 0.1, 3.6)), Vector((P0.x - 1.42, P0.y, 3.6)), 0.6, turns_dir=1, rise=-0.06))
follow("T3", reach_wrap("T3", Vector((P0.x + 1.95, P0.y + 0.1, 3.4)), Vector((P0.x + 1.42, P0.y, 3.4)), 0.6, turns_dir=-1, rise=-0.06))
follow("T4", reach_wrap("T4", Vector((P0.x - 0.9, P0.y + 0.55, 4.05)), Vector((P0.x - 0.5, P0.y, 4.05)), 0.55, turns_dir=1, rise=-0.12))
follow("T5", reach_wrap("T5", Vector((P0.x + 0.9, P0.y + 0.55, 4.0)), Vector((P0.x + 0.5, P0.y, 4.0)), 0.55, turns_dir=-1, rise=-0.12))
follow("T6", curl_path("T6", out=0.5, kup=-1.0, kside=0.6, wob=0.8, phase=2))
aim(*CAM_A); shot("4")
# 5 Pulled in: coat opens widest, player drawn into the black
reset(); coat(100); tendrils_hidden(False); place_player(-1.25, lean=-12, z=1.2)
rot_part("Head", Vector((0, 1, 0)), -28)
rot_part("UpperArmL", Vector((0, 1, 0)), 60); rot_part("UpperArmR", Vector((0, 1, 0)), -60); rot_part("UpperArmL", Vector((1, 0, 0)), -30); rot_part("UpperArmR", Vector((1, 0, 0)), -30)
P0 = player.location
follow("T1", reach_wrap("T1", Vector((P0.x + 1.15, P0.y + 0.2, 3.9)), Vector((P0.x, P0.y, 3.9)), 1.18, turns_dir=-1, rise=0.03))
follow("T2", reach_wrap("T2", Vector((P0.x - 1.95, P0.y + 0.1, 4.8)), Vector((P0.x - 1.42, P0.y, 4.8)), 0.6, turns_dir=1, rise=-0.06))
follow("T3", reach_wrap("T3", Vector((P0.x + 1.95, P0.y + 0.1, 4.6)), Vector((P0.x + 1.42, P0.y, 4.6)), 0.6, turns_dir=-1, rise=-0.06))
follow("T4", reach_wrap("T4", Vector((P0.x - 0.9, P0.y + 0.55, 5.25)), Vector((P0.x - 0.5, P0.y, 5.25)), 0.55, turns_dir=1, rise=-0.12))
follow("T5", reach_wrap("T5", Vector((P0.x + 0.9, P0.y + 0.55, 5.2)), Vector((P0.x + 0.5, P0.y, 5.2)), 0.55, turns_dir=-1, rise=-0.12))
follow("T6", curl_path("T6", out=0.45, kup=-1.0, kside=0.6, wob=0.8, phase=2))
aim(*CAM_A); shot("5")
# 6 Swallowed: player gone, coat closing, tendrils sliding back in
reset(); coat(30); tendrils_hidden(False); place_player(0, hidden=True)
rot_part("Head", Vector((0, 1, 0)), -28)
rot_part("UpperArmL", Vector((0, 1, 0)), 40); rot_part("UpperArmR", Vector((0, 1, 0)), -40)
for n, ku, ks, ph in [("T1", 1.4, 0.3, 0), ("T2", 1.2, -0.6, 1), ("T3", 1.3, 0.6, 2), ("T6", -1.5, 0.2, 5)]:
    follow(n, curl_path(n, out=0.22, kup=ku, kside=ks, wob=0.4, phase=ph))
for n in ("T4", "T5"):
    follow(n, curl_path(n, out=0.08, kup=1.5, kside=0.0))
aim(*CAM_A); shot("6")
# 7 Still: coat settled, head turned to where you stood and tilted like your camera, lantern lights
reset(); coat(0); tendrils_hidden(True); place_player(0, hidden=True)
rot_part("Head", Vector((0, 0, 1)), 18); rot_part("Head", Vector((0, 1, 0)), 22)
aim(*CAM_A); shot("7")
print("frames", len(frames))
