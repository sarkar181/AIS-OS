import bpy, bmesh, math, random, json
from mathutils import Vector, Matrix

OUT = r"C:\Users\Acer\AppData\Local\Temp\claude\af0403362c9c0668\2f19b1be-f335-425d-8255-343ea63571d8\scratchpad\coat"
bpy.ops.wm.open_mainfile(filepath=OUT + r"\coat_build.blend")
random.seed(7)

BONES = 12
RINGS_PER_BONE = 6
SIDES = 8
BASE_R = 0.10
TIP_R = 0.006
# name, root (Blender coords, front = -Y), bind direction, length (studs)
SPEC = [
    ("T1", (0.04, -0.15, 6.20), (0.05, -1, -0.05), 10.0),   # waist wrap
    ("T2", (-0.16, -0.20, 6.90), (-0.15, -1, 0.05), 9.0),   # left arm
    ("T3", (0.18, -0.20, 6.80), (0.15, -1, 0.05), 9.0),     # right arm
    ("T4", (-0.10, -0.25, 7.30), (-0.1, -1, 0.15), 8.0),    # left shoulder
    ("T5", (0.10, -0.25, 7.25), (0.1, -1, 0.15), 8.0),      # right shoulder
    ("T6", (-0.04, -0.10, 5.60), (0.0, -1, -0.15), 7.0),    # free, low
]

mat = bpy.data.materials.new("Tendril")
mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.012, 0.009, 0.011, 1)
b.inputs["Roughness"].default_value = 0.32

arm = bpy.data.armatures.new("TendrilRig")
ao = bpy.data.objects.new("TendrilRig", arm)
bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode='EDIT')
root = arm.edit_bones.new("TendrilRoot")
root.head = (0, 0, 6.4)
root.tail = (0, 0, 6.8)
for name, r0, d, L in SPEC:
    d = Vector(d).normalized()
    seg = L / BONES
    parent = root
    for k in range(BONES):
        eb = arm.edit_bones.new(f"{name}_{k + 1}")
        eb.head = Vector(r0) + d * seg * k
        eb.tail = Vector(r0) + d * seg * (k + 1)
        eb.parent = parent
        eb.use_connect = k > 0
        eb.align_roll(Vector((0, 0, 1)))
        parent = eb
bpy.ops.object.mode_set(mode='OBJECT')

me = bpy.data.meshes.new("Tendrils")
bm = bmesh.new()
weights = []   # per vert: [(bone, w)]
for name, r0, d, L in SPEC:
    d = Vector(d).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    seg = L / BONES
    n_rings = BONES * RINGS_PER_BONE + 1
    # knuckle-like nodes at random spots, a slow twist and a flattened section: dead root, not octopus
    knots = [random.uniform(0.08, 0.92) for _ in range(5)]
    twist = random.uniform(1.5, 3.0) * math.pi
    rings = []
    for i in range(n_rings):
        t = i / (n_rings - 1)
        s = t * L
        r = BASE_R * (1 - t) ** 1.35 + TIP_R
        for kt in knots:
            r *= 1 + 0.22 * math.exp(-((t - kt) / 0.018) ** 2)
        c = Vector(r0) + d * s
        ring = []
        for j in range(SIDES):
            a = 2 * math.pi * j / SIDES + twist * t
            off = side * math.cos(a) * r + up * math.sin(a) * r * 0.78
            ring.append(bm.verts.new(c + off))
            u = s / seg - 0.5
            i0 = max(0, min(BONES - 1, math.floor(u)))
            w1 = max(0.0, min(1.0, u - i0))
            i1 = min(BONES - 1, i0 + 1)
            if u < 0:
                weights.append([(f"{name}_1", 1.0)])
            elif i1 == i0:
                weights.append([(f"{name}_{i0 + 1}", 1.0)])
            else:
                weights.append([(f"{name}_{i0 + 1}", 1 - w1), (f"{name}_{i1 + 1}", w1)])
        rings.append(ring)
    for i in range(n_rings - 1):
        for j in range(SIDES):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % SIDES], rings[i + 1][(j + 1) % SIDES], rings[i + 1][j]))
    tip = bm.verts.new(Vector(r0) + d * (L + 0.02))
    weights.append([(f"{name}_{BONES}", 1.0)])
    for j in range(SIDES):
        bm.faces.new((rings[-1][j], rings[-1][(j + 1) % SIDES], tip))
    # base cap
    bm.faces.new(list(reversed(rings[0])))
bm.normal_update()
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me)
bm.free()
me.materials.append(mat)
for p in me.polygons:
    p.use_smooth = True
tob = bpy.data.objects.new("Tendrils", me)
bpy.context.scene.collection.objects.link(tob)
for bone in arm.bones:
    if bone.name != "TendrilRoot":
        tob.vertex_groups.new(name=bone.name)
for vi, ws in enumerate(weights):
    for bn, w in ws:
        if w > 0.001:
            tob.vertex_groups[bn].add([vi], w, 'REPLACE')
tob.parent = ao
tob.modifiers.new("Armature", 'ARMATURE').object = ao
json.dump({n: {"root": r0, "dir": list(Vector(d).normalized()), "length": L, "bones": BONES} for n, r0, d, L in SPEC},
          open(OUT + r"\tendril_spec.json", "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\full_build.blend")
print("tendril verts", len(me.vertices), "tris", sum(len(p.vertices) - 2 for p in me.polygons))
