import bpy, bmesh, math, json
from mathutils import Vector

OUT = r"C:\Users\Acer\AppData\Local\Temp\claude\af0403362c9c0668\2f19b1be-f335-425d-8255-343ea63571d8\scratchpad\coat"
SRC = r"C:\Users\Acer\Documents\milllion\AIS-OS\projects\roblox\assets\lamplighter\lamplighter_rig_parts.glb"
CUT_TOP = 7.7          # top of the opening, hidden under the capelet hem
ROWS = [2.97, 4.57, 6.8]  # hinge rows: hem, hips, chest
TS = [0.0, 0.4, 0.75]   # bone joints along the panel, seam (0) -> front edge (1)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
torso = bpy.data.objects["Torso.001"]


def islands(bm):
    iid = {}
    n = 0
    for v in bm.verts:
        if v in iid:
            continue
        st = [v]
        iid[v] = n
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in iid:
                    iid[y] = n
                    st.append(y)
        n += 1
    return iid


def island_info(bm):
    iid = islands(bm)
    groups = {}
    for v, i in iid.items():
        groups.setdefault(i, []).append(v)
    info = {i: dict(n=len(vs), zmin=min(v.co.z for v in vs), zmax=max(v.co.z for v in vs),
                    ymax=max(v.co.y for v in vs)) for i, vs in groups.items()}
    return iid, groups, info


def geom_of(groups, ids):
    vs = [v for i in ids for v in groups[i]]
    es = list({e for v in vs for e in v.link_edges})
    fs = list({f for v in vs for f in v.link_faces})
    return vs + es + fs


bm = bmesh.new()
bm.from_mesh(torso.data)

# coat body islands = big islands reaching below the belt (upper coat, skirt, belt)
iid, groups, info = island_info(bm)
coat = [i for i in info if info[i]["n"] > 200 and info[i]["zmin"] < 6.0]
upper = [i for i in coat if info[i]["zmax"] > 8.0]
bmesh.ops.bisect_plane(bm, geom=geom_of(groups, coat), plane_co=(0, 0, 0), plane_no=(1, 0, 0))
iid, groups, info = island_info(bm)
upper = [i for i in info if info[i]["n"] > 200 and info[i]["zmin"] < 6.0 and info[i]["zmax"] > 8.0]
bmesh.ops.bisect_plane(bm, geom=geom_of(groups, upper), plane_co=(0, 0, CUT_TOP), plane_no=(0, 0, 1))

iid, groups, info = island_info(bm)
coat_ids = {i for i in info if info[i]["n"] > 200 and info[i]["zmin"] < 6.0}
button_ids = {i for i in info if info[i]["n"] < 60 and ((info[i]["ymax"] < -0.6 and 6.4 < info[i]["zmin"] < 8.0) or (info[i]["ymax"] < -0.45 and 5.5 < info[i]["zmin"] < 6.3))}  # buttons + buckle
print("coat islands", sorted(info[i]["n"] for i in coat_ids), "button islands", len(button_ids))

bm.faces.ensure_lookup_table()
for k, f in enumerate(bm.faces):
    f.index = k
sel = set()
for f in bm.faces:
    i = iid[f.verts[0]]
    c = f.calc_center_median()
    is_belt = i in coat_ids and info[i]["zmin"] > 5.7 and info[i]["zmax"] < 6.3
    if i in button_ids or (i in coat_ids and c.z < CUT_TOP and f.normal.y < -0.25) or (is_belt and c.y < 0.0):
        sel.add(f.index)
print("panel faces", len(sel), "of", len(bm.faces))


def make_obj(name, keep_idx, mat):
    b = bm.copy()
    b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[f for k, f in enumerate(b.faces) if k not in keep_idx], context='FACES')
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


palette = torso.data.materials[0]
all_idx = set(range(len(bm.faces)))
body = make_obj("Torso", all_idx - sel, palette)
panels = make_obj("CoatFront", sel, palette)

# ---------- void cup: copy of the opening pushed back, walls visible from both sides ----------
def depth(z):
    if z < 5.3:
        return 0.07          # legs sit right behind the skirt
    if z > 6.0:
        return 0.30
    return 0.07 + (z - 5.3) / 0.7 * 0.23

vb = bmesh.new()
vb.from_mesh(panels.data)
for v in vb.verts:
    v.co.y += 0.012
front_faces = list(vb.faces)
ret = bmesh.ops.extrude_face_region(vb, geom=front_faces)
newv = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
newf = set(g for g in ret["geom"] if isinstance(g, bmesh.types.BMFace))
for v in newv:
    v.co.y += depth(v.co.z)
bmesh.ops.delete(vb, geom=front_faces, context='FACES_ONLY')
walls = [f for f in vb.faces if f not in newf]
dup = bmesh.ops.duplicate(vb, geom=walls)
bmesh.ops.reverse_faces(vb, faces=[g for g in dup["geom"] if isinstance(g, bmesh.types.BMFace)])
vmat = bpy.data.materials.new("Void")
vmat.use_nodes = True
bsdf = vmat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
bsdf.inputs["Roughness"].default_value = 1.0
vme = bpy.data.meshes.new("CoatVoid")
vb.to_mesh(vme)
vb.free()
vme.materials.append(vmat)
void = bpy.data.objects.new("CoatVoid", vme)
bpy.context.scene.collection.objects.link(void)

# ---------- split the centre cut so left and right panels are separate pieces ----------
pb_ = bmesh.new()
pb_.from_mesh(panels.data)
bmesh.ops.split_edges(pb_, edges=[e for e in pb_.edges if all(abs(v.co.x) < 1e-4 for v in e.verts)])
pb_.to_mesh(panels.data)
pb_.free()

# ---------- panel thickness so the inside shows when it swings open ----------
bpy.context.view_layer.objects.active = panels
m = panels.modifiers.new("solid", 'SOLIDIFY')
m.thickness = 0.03
m.offset = -1.0
bpy.ops.object.modifier_apply(modifier="solid")

# ---------- bones: per side, 3 rows (hem/hips/chest), 3 bones seam -> front edge ----------
pv = [panels.matrix_world @ v.co for v in panels.data.vertices]


def side_of(p):
    return 'L' if p.x < 0 else 'R'   # Blender -X = the character's left


# side per vertex from its connected piece (centre-line verts would otherwise flip sides)
_bm = bmesh.new()
_bm.from_mesh(panels.data)
_bm.verts.ensure_lookup_table()
_iid = islands(_bm)
_sum = {}
for v in _bm.verts:
    a = _sum.setdefault(_iid[v], [0.0, 0])
    a[0] += v.co.x
    a[1] += 1
vert_side = {v.index: ('L' if _sum[_iid[v]][0] / _sum[_iid[v]][1] < 0 else 'R') for v in _bm.verts}
_bm.free()


chains = {}
for s in 'LR':
    for r, z0 in enumerate(ROWS):
        band = [p for p in pv if side_of(p) == s and abs(p.z - z0) < 0.3]
        seam_ax = max(abs(p.x) for p in band)
        edge_ax = min(abs(p.x) for p in band)
        sign = -1 if s == 'L' else 1

        def at(t):
            ax = seam_ax + (edge_ax - seam_ax) * t
            near = [p for p in band if abs(abs(p.x) - ax) < 0.08] or band
            y = min(p.y for p in near)      # outer (front) surface
            return Vector((sign * ax, y + 0.04, z0))
        chains[(s, r)] = [at(t) for t in TS] + [at(1.0)]
        print('chain', s, r, 'n', len(band), 'seam', round(seam_ax, 3), 'edge', round(edge_ax, 3))

arm = bpy.data.armatures.new("CoatRig")
ao = bpy.data.objects.new("CoatRig", arm)
bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode='EDIT')
root = arm.edit_bones.new("CoatRoot")
root.head = (0, 0, 5.2)
root.tail = (0, 0, 5.6)
names = {}
for (s, r), js in chains.items():
    parent = root
    for k in range(3):
        nm = f"Coat{s}{r + 1}_{k + 1}"
        b = arm.edit_bones.new(nm)
        b.head = js[k]
        b.tail = js[k + 1]
        b.parent = parent
        b.use_connect = k > 0
        b.align_roll(Vector((0, 0, 1)))
        parent = b
        names[(s, r, k)] = nm
bpy.ops.object.mode_set(mode='OBJECT')

for nm in names.values():
    panels.vertex_groups.new(name=nm)


def rowmix(z):
    if z <= ROWS[0]:
        return [(0, 1.0)]
    if z >= ROWS[-1]:
        return [(2, 1.0)]
    for r in range(2):
        if ROWS[r] <= z <= ROWS[r + 1]:
            u = (z - ROWS[r]) / (ROWS[r + 1] - ROWS[r])
            return [(r, 1 - u), (r + 1, u)]


for v in panels.data.vertices:
    p = panels.matrix_world @ v.co
    s = vert_side[v.index]
    for r, wr in rowmix(p.z):
        sx, ex = chains[(s, r)][0].x, chains[(s, r)][3].x
        t = max(0.0, min(1.0, (p.x - sx) / (ex - sx)))
        if t >= TS[-1]:
            parts = [(2, 1.0)]
        else:
            for k in range(2):
                if TS[k] <= t <= TS[k + 1]:
                    u = (t - TS[k]) / (TS[k + 1] - TS[k])
                    parts = [(k, 1 - u), (k + 1, u)]
                    break
        for k, wk in parts:
            if wr * wk > 0.001:
                panels.vertex_groups[names[(s, r, k)]].add([v.index], wr * wk, 'ADD')

panels.parent = ao
panels.modifiers.new("Armature", 'ARMATURE').object = ao
bpy.data.objects.remove(torso)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\coat_build.blend")
json.dump({"rows": ROWS, "chains": {f"{s}{r + 1}": [[round(c, 3) for c in j] for j in js] for (s, r), js in chains.items()}},
          open(OUT + r"\coat_chains.json", "w"), indent=1)
print("panel verts", len(panels.data.vertices), "body verts", len(body.data.vertices), "void verts", len(void.data.vertices))
