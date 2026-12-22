# Holy Light scene (2026-12-24): the bat, the crow, the ritual key. Made from shapes, geometry only, no pictures.
#   blender -b --factory-startup --python build_bats_crows.py -- [--render]
# 1 unit = 1 stud. Blender Z up, nose = +Y (becomes -Z, the look direction, in Roblox).
# Every part stands where it belongs on the animal, so Studio can read the joints from the import.
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC = open(os.path.join(HERE, "..", "finale", "build_ending_a.py"), encoding="utf-8").read()
A, B = SRC.index("# ---------- distances"), SRC.index("# ---------- the skull")
exec(SRC[A:B])  # ell, cap, box, su, ss, noise3, nets, mesh
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

def plate(name, polys, thick, smooth=False):  # flat pieces given a thickness
    vs, fs = [], []
    for pts, faces in polys:
        n = len(vs)
        vs += [tuple(p) for p in pts]
        fs += [tuple(i + n for i in f) for f in faces]
    o = mesh(name, vs, fs, None, smooth)
    m = o.modifiers.new("s", "SOLIDIFY"); m.thickness, m.offset = thick, 0
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="s")
    return o

def tube(pts, radii, sides=5):
    vs, fs = [], []
    pts = [np.array(p, float) for p in pts]
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)); u /= np.linalg.norm(u)
        w = np.cross(d, u)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            vs.append(p + (u * math.cos(a) + w * math.sin(a)) * radii[i])
    for i in range(len(pts) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            fs.append((a, b, b + sides, a + sides))
    fs.append(tuple(range(sides))[::-1])
    fs.append(tuple(range(len(vs) - sides, len(vs))))
    return vs, fs

def join(name, objs):
    for x in bpy.data.objects:
        x.select_set(x in objs)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = objs[0].data.name = name
    return objs[0]

def outward(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    return o

def mirrored(o, name):
    m = o.data.copy()
    c = bpy.data.objects.new(name, m); m.name = name
    bpy.context.scene.collection.objects.link(c)
    for v in m.vertices: v.co.x *= -1
    m.flip_normals()
    return c

# ================= THE BAT: span 2.6, body 0.75 =================
def bat_body(P):
    d = ell(P, (0, -0.02, 0), (0.15, 0.27, 0.14))
    d = su(d, ell(P, (0, 0.13, 0.03), (0.165, 0.15, 0.15)), 0.06)
    d = su(d, ell(P, (0, 0.32, 0.07), (0.125, 0.13, 0.12)), 0.05)
    d = su(d, ell(P, (0, 0.43, 0.035), (0.06, 0.07, 0.05)), 0.04)
    for s in (-1, 1):
        d = su(d, cap(P, (s * 0.07, 0.31, 0.14), (s * 0.135, 0.29, 0.36), 0.055, 0.008), 0.03)
        d = ss(d, cap(P, (s * 0.09, 0.40, 0.17), (s * 0.14, 0.355, 0.33), 0.03, 0.004), 0.015)
        d = su(d, cap(P, (s * 0.06, -0.24, -0.03), (s * 0.08, -0.42, -0.05), 0.03, 0.012), 0.03)
    return d + 0.007 * noise3(P, 28, 3)
v, f = nets(bat_body, (-0.3, -0.5, -0.25), (0.3, 0.58, 0.45), 0.021)
bat = [mesh("BatBody", v, f, 420)]
ev = []
for s in (-1, 1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.022, location=(s * 0.062, 0.435, 0.095))
    ev.append(bpy.context.object)
bpy.ops.object.select_all(action="DESELECT")
e = join("BatEyes", ev); bpy.ops.object.transform_apply(location=True); bat.append(e)

S, E, W = np.array((0.10, 0.16, 0.05)), np.array((0.40, 0.03, 0.09)), np.array((0.70, 0.33, 0.12))
TIPS = [np.array(t) for t in ((1.32, 0.10, 0.07), (1.17, -0.27, 0.02), (0.83, -0.47, 0.0), (0.44, -0.46, 0.0), (0.07, -0.30, 0.0))]
def arc(a, b, to, pull, n=6):
    return [a + (b - a) * t + (to - (a + b) / 2) * pull * 4 * t * (1 - t) for t in np.linspace(0, 1, n)]
polys = []
hub = [W, W, W, (E + W) / 2]
for i in range(4):
    c = hub[i] if i < 3 else E
    edge = arc(TIPS[i], TIPS[i + 1], c, 0.30)
    pts = [c + np.array((0, 0, 0.0))] + edge
    mid = [(c + p) / 2 + np.array((0, 0, 0.035 * math.sin(math.pi * k / 5))) for k, p in enumerate(edge)]
    pts = [c] + mid + edge
    n = len(edge)
    fs = [(0, 1 + k, 2 + k) for k in range(n - 1)] + [(1 + k, 1 + n + k, 2 + n + k, 2 + k) for k in range(n - 1)]
    polys.append((pts, fs))
polys.append(([S, E, TIPS[4]], [(0, 1, 2)]))
polys.append(([E, W, TIPS[3]], [(0, 1, 2)]))
web = plate("web", polys, 0.012)
bones = [tube([S, E, W], [0.034, 0.026, 0.026])]
for t in TIPS[:3]:
    bones.append(tube([W, (W + t) / 2 + np.array((0, 0, 0.045)), t], [0.018, 0.014, 0.005], 4))
bones.append(tube([E, (E + TIPS[3]) / 2 + np.array((0, 0, 0.02)), TIPS[3]], [0.018, 0.013, 0.005], 4))
bones.append(tube([W, W + np.array((0.03, 0.10, 0.03))], [0.016, 0.003], 4))
objs = [web] + [outward(mesh("b%d" % i, v, f)) for i, (v, f) in enumerate(bones)]
wing = join("BatWingR", objs)
bat += [wing, mirrored(wing, "BatWingL")]

# ================= THE CROW: beak to tail 2.6, open wings 4.6 =================
def crow_body(P):
    d = ell(P, (0, 0.05, 0), (0.33, 0.70, 0.34))
    d = su(d, ell(P, (0, 0.38, 0.03), (0.31, 0.38, 0.33)), 0.15)
    d = su(d, ell(P, (0, 0.72, 0.17), (0.20, 0.26, 0.22)), 0.16)  # neck
    d = su(d, ell(P, (0, -0.62, 0.04), (0.19, 0.38, 0.13)), 0.15)
    for s in (-1, 1):
        d = su(d, ell(P, (s * 0.15, -0.12, -0.27), (0.11, 0.17, 0.17)), 0.08)  # thighs
    ang = np.arctan2(P[..., 0], P[..., 2])
    return d + 0.018 * np.sin(P[..., 1] * 26 + 3 * np.abs(np.sin(ang * 5))) * np.clip((0.6 - P[..., 1]), 0, 1) + 0.01 * noise3(P, 14, 6)
v, f = nets(crow_body, (-0.55, -1.15, -0.6), (0.55, 1.12, 0.55), 0.045)
body = mesh("CrowBody", v, f, 760)

def feather(root, tip, wide, up, roll, n=5, notch=0.0):
    root, tip = np.array(root, float), np.array(tip, float)
    d = tip - root; L = np.linalg.norm(d); d /= L
    side = np.cross(d, (0, 0, 1)); side /= np.linalg.norm(side)
    side = side * math.cos(roll) + np.array((0, 0, 1)) * math.sin(roll)
    prof = [(0, 0.42), (0.35, 0.95), (0.7, 1.0), (0.9, 0.72), (1.0, 0.12)]
    pts = []
    for t, w in prof:
        c = root + d * L * t + np.array((0, 0, up * 4 * t * (1 - t)))
        pts += [c - side * w * wide * 0.5, c + side * w * wide * 0.5]
    return pts, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(prof) - 1)]
tail = []
for i in range(7):
    a = (i - 3) / 3
    tail.append(feather((a * 0.07, -0.78, 0.05 - abs(a) * 0.02), (a * 0.36, -1.56 + 0.16 * abs(a) ** 1.5, -0.02 - abs(a) * 0.03), 0.19, 0.02, 0.10 * a))
crow = [join("CrowBody", [body, plate("tail", tail, 0.018)])]

HEAD = np.array((0, 0.86, 0.32))
def crow_head(P):
    Q = P - HEAD
    d = ell(Q, (0, 0.02, 0.02), (0.185, 0.24, 0.19))
    d = su(d, ell(Q, (0, -0.10, -0.08), (0.17, 0.20, 0.19)), 0.10)
    d = su(d, cap(Q, (0, 0.19, 0.02), (0, 0.47, -0.005), 0.088, 0.045), 0.05)
    d = su(d, cap(Q, (0, 0.45, 0.0), (0, 0.60, -0.075), 0.045, 0.008), 0.025)
    d = np.maximum(d, -np.maximum(0.17 - Q[..., 1], Q[..., 2] + 0.035))  # room for the lower beak
    for s in (-1, 1):
        d = ss(d, ell(Q, (s * 0.175, 0.13, 0.055), (0.03, 0.045, 0.04)), 0.015)
    return d + 0.010 * noise3(P, 17, 9) * np.clip(1.05 - P[..., 1], 0, 1) * 3
v, f = nets(crow_head, (-0.3, 0.5, 0.0), (0.3, 1.62, 0.62), 0.024)
crow.append(mesh("CrowHead", v, f, 520))
def beak(P):
    Q = P - HEAD
    d = cap(Q, (0, 0.13, -0.06), (0, 0.50, -0.055), 0.062, 0.02)
    return np.maximum(d, Q[..., 2] + 0.035)
v, f = nets(beak, (-0.12, 0.88, 0.16), (0.12, 1.45, 0.36), 0.016)
crow.append(mesh("CrowJaw", v, f, 130))
ev = []
for s in (-1, 1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.03, location=(s * 0.158, 0.99, 0.375))
    ev.append(bpy.context.object)
e = join("CrowEyes", ev); bpy.ops.object.transform_apply(location=True); crow.append(e)

legs = []
for s in (-1, 1):
    hip, knee, foot = (s * 0.15, -0.14, -0.38), (s * 0.15, -0.20, -0.60), (s * 0.15, -0.02, -0.84)
    parts = [tube([hip, knee, foot], [0.05, 0.032, 0.032])]
    for dx, dy in ((0, 0.26), (0.10, 0.20), (-0.10, 0.20), (0, -0.19)):
        parts.append(tube([foot, (foot[0] + dx * 0.6, foot[1] + dy * 0.6, foot[2] + 0.02), (foot[0] + dx, foot[1] + dy, foot[2] - 0.09)], [0.030, 0.026, 0.006], 4))
    legs += [outward(mesh("l", v, f)) for v, f in parts]
crow.append(join("CrowLegs", legs))

# open wing (right): long fingers of feather at the end, shorter ones to the body, a skin of small ones on top
SH, EL, WR = np.array((0.22, 0.42, 0.14)), np.array((0.85, 0.30, 0.20)), np.array((1.25, 0.62, 0.20))
f1 = []
for i in range(8):  # primaries
    t = i / 7
    a = math.radians(4 + 78 * t)
    L = 1.28 - 0.50 * t ** 1.6 - (0.14 if i == 0 else 0)
    r = WR + (EL - WR) * 0.25 * t
    f1.append(feather(r + np.array((0, 0, 0.012 * i)), r + np.array((math.cos(a) * L, -math.sin(a) * L + 0.12, 0.05 - 0.04 * t)), 0.21, 0.05, 0.16))
for i in range(9):  # secondaries
    t = i / 8
    r = EL * (1 - t) + SH * t + (WR - EL) * max(0, 0.6 - t * 2)
    f1.append(feather(r + np.array((0, 0, 0.012 * i)), r + np.array((0.10 - 0.10 * t, -0.88 + 0.10 * t, -0.02)), 0.22, 0.04, 0.16))
for i in range(13):  # coverts
    t = i / 12
    r = (WR + (EL - WR) * min(1, t * 2.4)) if t < 0.42 else (EL + (SH - EL) * (t - 0.42) / 0.58)
    a = math.radians(35 + 50 * min(1, t * 1.8))
    f1.append(feather(r + np.array((0, 0.05, 0.05)), r + np.array((math.cos(a) * 0.45, -math.sin(a) * 0.45, 0.035)), 0.22, 0.03, 0.10))
objs = [plate("w", f1, 0.016), outward(mesh("arm", *tube([SH, EL, WR, WR + np.array((0.25, 0.02, 0))], [0.10, 0.075, 0.06, 0.02], 6)))]
wing = join("CrowWingR", objs)
crow += [wing, mirrored(wing, "CrowWingL")]
# folded wings, both in one piece, lying along the back
fold = []
for s in (1, -1):
    for i in range(6):
        t = i / 5
        fold.append(feather((s * (0.33 - 0.03 * t), 0.34 - 0.20 * t, 0.10 + 0.05 * t), (s * (0.15 + 0.03 * t), -1.22 + 0.62 * t, 0.10 + 0.05 * t), 0.24, 0.05, s * (1.05 - 0.5 * t)))
flat = plate("ff", fold, 0.018)
def shoulder(P):  # the closed wing: a long drop on the side, rows of feather edges pressed into it
    d = None
    y, z = P[..., 1], P[..., 2]
    for s in (-1, 1):
        q = ell(np.stack([P[..., 0] - s * 0.05 * np.clip(-y, 0, 1) * -1, y, z - 0.10 * -y], -1), (s * 0.285, -0.10, 0.06), (0.105, 0.70, 0.25))
        d = q if d is None else np.minimum(d, q)
    row = (y + 0.35 * np.abs(((z * 5.5) % 1) - 0.5)) * 6.5
    return d + 0.011 * np.sin(row * 6.283)
v, f = nets(shoulder, (-0.5, -0.95, -0.35), (0.5, 0.75, 0.5), 0.032)
crow.append(join("CrowFolded", [flat, mesh("sh", v, f, 900)]))

# ================= THE RITUAL KEY: 1.25 long, a seven-point star in the ring =================
def star(P, c, R, r, w):  # lines of a {7/3} star in the XY plane
    d = None
    p = [np.array((c[0] + R * math.sin(2 * math.pi * i / 7), c[1] + R * math.cos(2 * math.pi * i / 7), c[2])) for i in range(7)]
    for i in range(7):
        k = cap(P, p[i], p[(i + 3) % 7], w)
        d = k if d is None else np.minimum(d, k)
    return d
def key(P):
    c = np.array((0, 0.42, 0))
    q = P - c
    ring = np.sqrt((np.linalg.norm(q[..., :2], axis=-1) - 0.215) ** 2 + q[..., 2] ** 2) - 0.034
    d = np.minimum(ring, star(P, c, 0.205, 0, 0.0135))
    d = su(d, cap(P, (0, 0.20, 0), (0, -0.60, 0), 0.036), 0.02)
    for y, r in ((0.165, 0.062), (0.115, 0.052), (-0.33, 0.05), (-0.60, 0.044)):
        d = su(d, ell(P, (0, y, 0), (r, 0.026, r)), 0.012)
    for y, L in ((-0.545, 0.205), (-0.475, 0.13), (-0.405, 0.185)):
        d = np.minimum(d, box(P, (L / 2, y, 0), (L / 2, 0.024, 0.022), 0.006))
    d = np.minimum(d, box(P, (0.195, -0.52, 0), (0.016, 0.05, 0.022), 0.006))
    return d + 0.003 * noise3(P, 22, 4)
v, f = nets(key, (-0.3, -0.7, -0.09), (0.3, 0.72, 0.09), 0.0125)
keyo = mesh("RitualKey", v, f, 2600)

def export(path, objs):
    for x in bpy.data.objects:
        x.select_set(x in objs)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", object_types={"MESH"})
    print("saved", path, os.path.getsize(path))
for o in bpy.data.objects:
    print("PART", o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in o.dimensions])
export(os.path.join(OUT, "BatsCrowsKey.fbx"), bat + crow + [keyo])

if "--render" in ARGS:
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"; sc.display.shading.show_cavity = True; sc.display.shading.color_type = "OBJECT"
    sc.render.resolution_x, sc.render.resolution_y = 1500, 900
    for o in bpy.data.objects: o.color = (0.16, 0.15, 0.17, 1)
    for n in ("BatEyes", "CrowEyes"): bpy.data.objects[n].color = (1, 0.2, 0.05, 1)
    keyo.color = (0.55, 0.42, 0.2, 1)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    def look(at, frm, lens, keep, name):
        for o in bpy.data.objects:
            if o.type == "MESH": o.hide_render = o.name not in keep
        cam.location = frm; cam.data.lens = lens
        cam.rotation_euler = (Vector(at) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)
    look((0, 0, 0), (1.6, 3.2, 2.2), 45, {"BatBody", "BatEyes", "BatWingR", "BatWingL"}, "preview_bat.png")
    look((0, 0, 0), (3.6, 2.0, 1.0), 45, {"CrowBody", "CrowHead", "CrowJaw", "CrowEyes", "CrowLegs", "CrowFolded"}, "preview_crow_sit.png")
    look((0, -0.2, 0), (2.6, 4.2, 4.2), 40, {"CrowBody", "CrowHead", "CrowJaw", "CrowEyes", "CrowWingR", "CrowWingL"}, "preview_crow_fly.png")
    look((0, 0, 0), (0.5, -0.6, 2.2), 50, {"RitualKey"}, "preview_key.png")
