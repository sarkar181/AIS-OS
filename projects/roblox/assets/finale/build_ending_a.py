# Ending A, chair to hell (2026-12-23): the rope that really bends, burned Dan's skull, burnt arms, hell's rock.
# Everything is made here from shapes (signed distances -> surface nets), geometry only, no pictures.
#   blender -b --factory-startup --python build_ending_a.py -- [--render]
# 1 unit = 1 stud. Blender: Z up, front = -Y. Out: out_ending_a/Rope.fbx (skinned), HellProps.fbx, preview.png
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out_ending_a")
os.makedirs(OUT, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# ---------- distances ----------
def ell(P, c, r):
    q = (P - np.array(c)) / np.array(r)
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / np.array(r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)

def cap(P, a, b, ra, rb=None):
    rb = ra if rb is None else rb
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(P - (a + t[..., None] * ab), axis=-1) - (ra + (rb - ra) * t)

def box(P, c, h, r=0.02, yaw=0.0):
    q = P - np.array(c)
    cs, sn = math.cos(yaw), math.sin(yaw)
    q = np.stack([q[..., 0] * cs + q[..., 1] * sn, -q[..., 0] * sn + q[..., 1] * cs, q[..., 2]], -1)
    d = np.abs(q) - (np.array(h) - r)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - r

def su(a, b, k):  # smooth union
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)

def ss(a, b, k):  # smooth a minus b
    return -su(-a, b, k)

def noise3(P, freq, seed):
    rng = np.random.RandomState(seed)
    out = np.zeros(P.shape[:-1])
    for _ in range(7):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        out += np.sin((P @ d) * freq * rng.uniform(0.6, 1.6) + rng.uniform(0, 6.28))
    return out / 7

# ---------- surface nets ----------
def nets(fn, lo, hi, step):
    axes = [np.arange(l, h + step, step) for l, h in zip(lo, hi)]
    G = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    f = fn(G)
    s = f < 0
    n = np.array(f.shape) - 1
    corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    def at(a, c):
        return a[c[0]:c[0] + n[0], c[1]:c[1] + n[1], c[2]:c[2] + n[2]]
    count = sum(at(s, c).astype(np.int32) for c in corner)
    active = (count > 0) & (count < 8)
    acc, num = np.zeros(tuple(n) + (3,)), np.zeros(tuple(n))
    for c in corner:
        for ax in range(3):
            if c[ax] == 0:
                e = list(c); e[ax] = 1
                fa, fb = at(f, c), at(f, e)
                cross = (at(s, c) != at(s, e)) & active
                t = np.where(cross, fa / np.where(fa - fb == 0, 1, fa - fb), 0)
                p = np.zeros(tuple(n) + (3,))
                for d in range(3):
                    p[..., d] = c[d]
                p[..., ax] += t
                acc += p * cross[..., None]
                num += cross
    ids = -np.ones(tuple(n), np.int64)
    idx = np.argwhere(active)
    ids[active] = np.arange(len(idx))
    v = (idx + acc[active] / num[active][:, None]) * step + np.array(lo)
    faces = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        a = s[tuple(slice(0, -1) if d == ax else slice(None) for d in range(3))]
        b = s[tuple(slice(1, None) if d == ax else slice(None) for d in range(3))]
        for g in np.argwhere(a != b):
            if g[u] < 1 or g[w] < 1 or g[u] >= n[u] or g[w] >= n[w]:
                continue
            q = []
            for du, dw in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                c = g.copy(); c[u] += du; c[w] += dw
                q.append(ids[tuple(c)])
            if min(q) < 0:
                continue
            faces.append(q if a[tuple(g)] else q[::-1])
    return v, faces

def mesh(name, v, faces, tris=None, smooth=True):
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(p) for p in v], [], [tuple(int(i) for i in f) for f in faces])
    m.validate()
    m.update()
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    if tris:
        have = sum(len(p.vertices) - 2 for p in m.polygons)
        if have > tris:
            d = o.modifiers.new("d", "DECIMATE")
            d.ratio = tris / have
            for x in bpy.data.objects:
                x.select_set(x == o)
            bpy.ops.object.modifier_apply(modifier="d")
    for p in o.data.polygons:
        p.use_smooth = smooth
    print(name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), "size", [round(x, 2) for x in o.dimensions])
    return o

# ---------- the skull (1 unit = the width of the head) ----------
def skull(P):
    d = ell(P, (0, 0.14, 0.27), (0.5, 0.60, 0.49))
    d = su(d, ell(P, (0, -0.16, 0.22), (0.41, 0.40, 0.40)), 0.12)
    d = su(d, ell(P, (0, -0.30, -0.20), (0.25, 0.24, 0.27)), 0.10)
    d = su(d, ell(P, (0, 0.10, -0.12), (0.30, 0.36, 0.14)), 0.12)
    for s in (-1, 1):
        d = su(d, cap(P, (s * 0.05, -0.55, 0.075), (s * 0.35, -0.44, 0.20), 0.075, 0.065), 0.05)  # the brow, angry
        d = su(d, cap(P, (s * 0.36, -0.42, 0.17), (s * 0.385, -0.34, -0.10), 0.055, 0.06), 0.05)
        d = su(d, cap(P, (s * 0.17, -0.46, -0.17), (s * 0.40, -0.31, -0.13), 0.075, 0.08), 0.06)  # cheekbone
        d = su(d, cap(P, (s * 0.41, -0.28, -0.12), (s * 0.47, 0.06, -0.08), 0.05, 0.045), 0.03)
        d = su(d, ell(P, (s * 0.40, 0.22, -0.16), (0.07, 0.10, 0.12)), 0.06)
        d = ss(d, ell(P, (s * 0.545, -0.17, 0.10), (0.11, 0.24, 0.22)), 0.06)  # the temple
        d = ss(d, ell(P, (s * 0.40, -0.12, -0.20), (0.07, 0.16, 0.09)), 0.04)
        # the socket: wide, tilted down to the middle
        q = P - np.array((s * 0.20, -0.50, 0.005))
        a = s * 0.30
        q = np.stack([q[..., 0] * math.cos(a) - q[..., 2] * math.sin(a), q[..., 1], q[..., 0] * math.sin(a) + q[..., 2] * math.cos(a)], -1)
        d = ss(d, ell(q, (0, 0, 0), (0.145, 0.26, 0.125)), 0.035)
        d = ss(d, ell(P, (s * 0.05, -0.56, -0.235), (0.055, 0.20, 0.085)), 0.02)  # the nose
        d = ss(d, ell(P, (s * 0.27, -0.44, -0.33), (0.08, 0.13, 0.12)), 0.06)  # hollow cheeks
    d = ss(d, ell(P, (0, -0.58, -0.15), (0.045, 0.20, 0.10)), 0.02)
    d = su(d, cap(P, (0, -0.545, 0.06), (0, -0.605, -0.07), 0.045, 0.03), 0.03)
    d = su(d, arch(P, -0.415, 0.065), 0.05)
    # cracks burnt into it
    d = d + 0.012 * np.maximum(0, 1 - np.abs(noise3(P, 9, 4)) * 9) + 0.006 * noise3(P, 16, 8)
    return d

def arch_point(t, wide=0.235, front=-0.555, deep=0.36):
    return (wide * math.sin(t), front + deep * (1 - math.cos(t)), 0)

def arch(P, z, r, **k):
    pts = [arch_point(t, **k) for t in np.linspace(-1.35, 1.35, 9)]
    d = None
    for a, b in zip(pts, pts[1:]):
        c = cap(P, (a[0], a[1], z), (b[0], b[1], z), r)
        d = c if d is None else np.minimum(d, c)
    return d

def teeth(z, up, wide=0.235, front=-0.585, deep=0.36):
    def f(P):
        d = np.full(P.shape[:-1], 9.0)
        rng = np.random.RandomState(3 if up else 5)
        for i, t in enumerate(np.linspace(-1.22, 1.22, 12)):
            x, y, _ = arch_point(t, wide, front, deep)
            h = 0.075 + rng.uniform(-0.012, 0.02) + (0.02 if up and i in (3, 8) else 0)
            w = 0.027 + 0.008 * abs(t)
            zz = z - (h if up else -h) * 0.5
            yaw = math.atan2(deep * math.sin(t), wide * math.cos(t))
            d = np.minimum(d, box(P, (x, y, zz), (w, 0.03, h), 0.016, yaw))
        return d
    return f

def jaw(P):
    d = cap(P, (-0.10, -0.50, -0.74), (0.10, -0.50, -0.74), 0.095)
    for s in (-1, 1):
        d = su(d, cap(P, (s * 0.10, -0.49, -0.72), (s * 0.355, -0.06, -0.60), 0.085, 0.075), 0.05)
        d = su(d, cap(P, (s * 0.355, -0.06, -0.60), (s * 0.41, 0.06, -0.20), 0.07, 0.05), 0.05)
        d = su(d, cap(P, (s * 0.385, -0.10, -0.42), (s * 0.40, -0.09, -0.24), 0.05, 0.03), 0.05)
    d = su(d, arch(P, -0.635, 0.055, wide=0.225, front=-0.53, deep=0.36), 0.05)
    return d + 0.010 * np.maximum(0, 1 - np.abs(noise3(P, 9, 14)) * 9) + 0.005 * noise3(P, 16, 9)

# ---------- a burnt arm, reaching up out of the ground ----------
def arm(curl, seed):
    rng = np.random.RandomState(seed)
    def rot(v, ax, a):
        v, ax = np.array(v, float), np.array(ax, float) / np.linalg.norm(ax)
        return v * math.cos(a) + np.cross(ax, v) * math.sin(a) + ax * (ax @ v) * (1 - math.cos(a))
    bones = [((0, 0.10, -0.4), (0.05, 0.0, 1.5), 0.24, 0.20), ((0.05, 0.0, 1.5), (0, -0.05, 2.75), 0.19, 0.115)]
    palm = np.array((0, -0.05, 2.75))
    for i, x in enumerate((-0.20, -0.07, 0.07, 0.19)):
        k = palm + np.array((x, -0.02, 0.48 - 0.05 * abs(i - 1.3)))
        bones.append((tuple(palm + np.array((x * 0.35, 0, 0.02))), tuple(k), 0.095, 0.085))
        d = rot((x * 0.9, 0, 1), (1, 0, 0), curl * 0.35 + rng.uniform(-.1, .1))
        L = (0.33, 0.24, 0.19)[0:3]
        p, r = k, 0.078
        for j, l in enumerate(L):
            q = p + d / np.linalg.norm(d) * l * (1.08 if i in (1, 2) else 0.95)
            bones.append((tuple(p), tuple(q), r, r * 0.84 if j < 2 else 0.018))
            p, r = q, r * 0.84
            d = rot(d, (1, 0, 0), curl * (0.75 if j == 0 else 0.6))
    p = palm + np.array((-0.10, -0.05, 0.10))
    d = rot((-0.75, -0.25, 0.6), (0, 0, 1), 0.2)
    for l, r0, r1 in ((0.30, 0.09, 0.08), (0.24, 0.078, 0.065), (0.18, 0.062, 0.018)):
        q = p + d / np.linalg.norm(d) * l
        bones.append((tuple(p), tuple(q), r0, r1))
        p, d = q, rot(d, (0, 1, 0), 0.35 + curl * 0.2)
    def f(P):
        out = None
        for a, b, ra, rb in bones:
            c = cap(P, a, b, ra, rb)
            out = c if out is None else su(out, c, 0.045)
        return out + 0.018 * np.maximum(0, 1 - np.abs(noise3(P, 7, seed)) * 7) + 0.012 * noise3(P, 12, seed + 1)
    return f

def scaled(o, k):
    for v in o.data.vertices:
        v.co *= k
    o.data.update()
    return o

props = []
step = 0.017
v, f = nets(skull, (-0.62, -0.78, -0.62), (0.62, 0.86, 0.86), step)
props.append(scaled(mesh("Skull", v, f, 5200), 1.3))
v, f = nets(teeth(-0.45, True), (-0.36, -0.72, -0.66), (0.36, -0.2, -0.38), 0.0105)
props.append(scaled(mesh("SkullTeeth", v, f, 1000), 1.3))
v, f = nets(jaw, (-0.56, -0.68, -0.90), (0.56, 0.2, -0.10), step)
props.append(scaled(mesh("Jaw", v, f, 2200), 1.3))
v, f = nets(teeth(-0.60, False, 0.225, -0.56, 0.36), (-0.36, -0.70, -0.70), (0.36, -0.2, -0.40), 0.0105)
props.append(scaled(mesh("JawTeeth", v, f, 900), 1.3))
for name, curl, seed in (("ArmA", 0.35, 21), ("ArmB", 0.95, 33)):
    v, f = nets(arm(curl, seed), (-0.85, -0.95, -0.4), (0.7, 0.55, 4.5), 0.05)
    props.append(mesh(name, v, f, 1100))

# ---------- rock ----------
def spire(P):  # a broken tooth of rock, 24 tall
    z = P[..., 2]
    r = 5.2 * np.clip(1 - z / 24, 0.02, 1.4) ** 0.8
    ang = np.arctan2(P[..., 1], P[..., 0])
    lean = np.stack([P[..., 0] - 0.09 * z - 0.5 * np.sin(z * 0.35), P[..., 1] + 0.4 * np.sin(z * 0.27 + 1), z], -1)
    d = np.linalg.norm(lean[..., :2], axis=-1) - r * (1 + 0.16 * np.sin(ang * 5 + z * 0.12) + 0.10 * np.sin(ang * 9 - z * 0.2))
    return d * 0.7 + 0.55 * noise3(P, 0.9, 2) + 0.25 * np.abs(noise3(P, 2.2, 5))
v, f = nets(spire, (-8, -8, -1), (9, 8, 25), 0.55)
props.append(mesh("Spire", v, f, 1500, smooth=False))

def island(P):  # flat on top (z = 0), torn off underneath
    z = P[..., 2]
    R = np.linalg.norm(P[..., :2], axis=-1)
    ang = np.arctan2(P[..., 1], P[..., 0])
    edge = 17 * (1 + 0.07 * np.sin(ang * 3 + 1) + 0.05 * np.sin(ang * 7) + 0.03 * np.sin(ang * 13 + 2))
    under = edge * np.clip(1 + z / 15, 0, 1) ** 0.55
    d = np.maximum(R - under, z + 0.02)
    low = np.clip(-z / 1.5, 0, 1)
    return d + low * (0.9 * noise3(P, 0.6, 12) + 0.4 * np.abs(noise3(P, 1.6, 15)))
v, f = nets(island, (-20, -20, -16), (20, 20, 1.2), 0.75)
props.append(mesh("Island", v, f, 2600, smooth=False))

# the cave: seen from inside, teeth of rock hanging from the roof
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
o = bpy.context.object
o.name = o.data.name = "Cave"
P = np.array([v.co[:] for v in o.data.vertices])
n1 = noise3(P, 5, 41) * 0.10 + np.abs(noise3(P, 11, 43)) * 0.12
rng = np.random.RandomState(9)
hang = np.zeros(len(P))
for _ in range(46):
    c = rng.normal(size=3); c[2] = abs(c[2]) * 1.6 + 0.5; c /= np.linalg.norm(c)
    a = np.arccos(np.clip(P @ c, -1, 1))
    hang = np.maximum(hang, rng.uniform(0.18, 0.42) * np.clip(1 - a / rng.uniform(0.07, 0.13), 0, 1) ** 0.8)
r = 1 - n1 - hang * 0.8
for v_, k in zip(o.data.vertices, r):
    v_.co = Vector(v_.co) * float(k) * 100
o.data.flip_normals()
d = o.modifiers.new("d", "DECIMATE"); d.ratio = 0.42
bpy.ops.object.modifier_apply(modifier="d")
print("Cave tris", len(o.data.polygons), [round(x) for x in o.dimensions])
props.append(o)

# ---------- the rope: three strands laid round each other, 20 long, 61 bones in a flat row ----------
LEN, BONES, RAD, PITCH = 20.0, 61, 0.085, 0.42
rings, around = 280, 9
vs, fs, weights = [], [], []
for i in range(rings + 1):
    y = LEN * i / rings
    tip = min(1, (LEN - y) / 0.10, y / 0.10 + 0.0)
    twist = 2 * math.pi * y / PITCH / 3 * 1.0
    for j in range(around):
        a = 2 * math.pi * j / around
        lobe = abs(math.cos(1.5 * a))  # three round strands with grooves between them
        rr = RAD * (0.66 + 0.40 * lobe ** 0.7) * (0.35 + 0.65 * tip)
        vs.append((rr * math.cos(a + twist), y - LEN / 2, rr * math.sin(a + twist)))
        b = (BONES - 1) * i / rings
        k = min(int(b), BONES - 2)
        weights.append((k, 1 - (b - k), b - k))
for i in range(rings):
    for j in range(around):
        a, b = i * around + j, i * around + (j + 1) % around
        fs.append((a, a + around, b + around, b))
vs += [(0, -LEN / 2 - 0.02, 0), (0, LEN / 2 + 0.02, 0)]
weights += [(0, 1, 0), (BONES - 2, 0, 1)]
for j in range(around):
    fs.append((len(vs) - 2, j, (j + 1) % around))
    fs.append((len(vs) - 1, rings * around + (j + 1) % around, rings * around + j))
rope = mesh("Rope", vs, fs)
arm_data = bpy.data.armatures.new("RopeRig")
rig = bpy.data.objects.new("RopeRig", arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
root = arm_data.edit_bones.new("RopeRoot")
root.head, root.tail = (0, 0, 0), (0, 0.3, 0)
for i in range(BONES):
    b = arm_data.edit_bones.new("R%02d" % i)
    y = LEN * i / (BONES - 1) - LEN / 2
    b.head, b.tail = (0, y, 0), (0, y + 0.3, 0)
    b.parent = root
bpy.ops.object.mode_set(mode="OBJECT")
groups = [rope.vertex_groups.new(name="R%02d" % i) for i in range(BONES)]
for i, (k, a, b) in enumerate(weights):
    if a > 0.001: groups[k].add([i], a, "REPLACE")
    if b > 0.001: groups[k + 1].add([i], b, "REPLACE")
rope.parent = rig
m = rope.modifiers.new("Armature", "ARMATURE")
m.object = rig

def export(path, objs):
    for x in bpy.data.objects:
        x.select_set(x in objs)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", object_types={"MESH", "ARMATURE"})
    print("saved", path, os.path.getsize(path))
# every prop at its own origin, side by side is not needed: they are placed by name in Studio
export(os.path.join(OUT, "HellProps.fbx"), props)
export(os.path.join(OUT, "Rope.fbx"), [rope, rig])

if "--render" in ARGS:
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.show_cavity = True
    sc.display.shading.show_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = 1500, 620
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    def look(at, frm, lens):
        cam.location = frm; cam.data.lens = lens
        cam.rotation_euler = (Vector(at) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()
    names = {o.name: o for o in props}
    show = lambda keep: [setattr(o, "hide_render", o.name not in keep) for o in bpy.data.objects if o.type == "MESH"]
    names["ArmA"].location = (2.4, 0, -2.2); names["ArmB"].location = (4.2, 0, -2.2)
    show({"Skull", "SkullTeeth", "Jaw", "JawTeeth", "ArmA", "ArmB"})
    look((2.2, 0, 0.5), (1.4, -13, 1.2), 50); sc.render.filepath = os.path.join(OUT, "preview_people.png"); bpy.ops.render.render(write_still=True)
    names["Spire"].location = (30, 0, 0)
    show({"Island", "Spire"})
    look((8, 0, -1), (6, -62, 16), 40); sc.render.filepath = os.path.join(OUT, "preview_rock.png"); bpy.ops.render.render(write_still=True)
    show({"Rope"})
    look((0, -9, 0), (0.6, -9.6, 1.2), 40); sc.render.filepath = os.path.join(OUT, "preview_rope.png"); bpy.ops.render.render(write_still=True)
