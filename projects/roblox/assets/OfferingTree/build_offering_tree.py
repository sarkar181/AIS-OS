# Night Shift - Offering Tree. Blender build script (geometry only; Roblox materials do the surfaces).
# Run:  blender -b --factory-startup --python build_offering_tree.py -- [--render] [--export]
# Units: studs. Z up, the tree's FRONT faces -Y (becomes +Z/-Z in Roblox; the Studio installer turns it).
# Outputs (next to this file, in out/): OfferingTree.fbx, OfferingTree_layout.json, preview_*.png
# Reference: the concept sheet the user sent (2026-12-10), ref.png next to this file.
import bpy
import bmesh
import json
import math
import os
import random
import sys
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
rng = random.Random(1987)

# ------------------------------------------------------------------ scene

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name, hexcol, rough=0.85):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = hexcol.lstrip("#")
    m.diffuse_color = (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, 1)
    m.roughness = rough
    return m

MAT = {}

def mats():
    MAT["bark"] = material("Bark", "#2b231e")
    MAT["cloth"] = material("Cloth", "#7a1414")
    MAT["rope"] = material("Rope", "#4a3b2a")
    MAT["carve"] = material("Carve", "#b9ad97")
    MAT["stone"] = material("Stone", "#3a3a3c")
    MAT["altar"] = material("Altar", "#46423d")
    MAT["clay"] = material("Clay", "#6b4a35")
    MAT["bone"] = material("Bone", "#cfc6b0")
    MAT["wax"] = material("Wax", "#e6dccb")
    MAT["wood"] = material("TalismanWood", "#8a7458")

def new_obj(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def apply_all(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects.selected:
        o.select_set(False)
    ob.select_set(True)
    for mod in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)

def decimate_to(ob, tris):
    now = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if now > tris:
        mod = ob.modifiers.new("dec", "DECIMATE")
        mod.ratio = tris / now
        apply_all(ob)
    print("DECIMATE", ob.name, now, "->", tri_count(ob))

def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

def shade_smooth(ob, angle=50):
    for p in ob.data.polygons:
        p.use_smooth = True
    try:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
    except Exception:
        pass

def uv_world(ob, studs_per_tile=4.0):
    """Smart-project UVs, then scale so 1 UV unit = studs_per_tile studs (even texel density for Roblox materials)."""
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects.selected:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # measure: world area vs uv area, rescale
    me = ob.data
    uv = me.uv_layers.active.data
    world_a = sum(p.area for p in me.polygons)
    uv_a = 0.0
    for p in me.polygons:
        pts = [uv[i].uv for i in p.loop_indices]
        a = 0.0
        for i in range(1, len(pts) - 1):
            a += abs((pts[i] - pts[0]).cross(pts[i + 1] - pts[0])) / 2
        uv_a += a
    if uv_a > 0:
        s = math.sqrt(world_a / uv_a) / studs_per_tile
        for l in uv:
            l.uv *= s

# ------------------------------------------------------------------ skeleton -> skin mesh

class Skel:
    def __init__(self):
        self.pts = []    # Vector
        self.rad = []    # float
        self.edges = []
        self.root = 0

    def add(self, p, r):
        self.pts.append(Vector(p))
        self.rad.append(r)
        return len(self.pts) - 1

    def chain(self, start, points, jitter=0.0):
        """points: [(x,y,z,r), ...] after node `start`. Returns node ids (start included)."""
        ids = [start]
        for (x, y, z, r) in points:
            p = Vector((x, y, z))
            if jitter:
                p += Vector((rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter) * 0.5))
            i = self.add(p, r)
            self.edges.append((ids[-1], i))
            ids.append(i)
        return ids

    def build(self, name, mat, subsurf=1):
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in self.pts]
        for a, b in self.edges:
            bm.edges.new((vs[a], vs[b]))
        ob = new_obj(name, bm, mat)
        sk = ob.modifiers.new("skin", "SKIN")
        sk.branch_smoothing = 0.6
        sk.use_smooth_shade = True
        data = ob.data.skin_vertices[0].data
        for i, r in enumerate(self.rad):
            data[i].radius = (r, r)
        data[self.root].use_root = True
        if subsurf:
            ss = ob.modifiers.new("ss", "SUBSURF")
            ss.levels = subsurf
            ss.render_levels = subsurf
        apply_all(ob)
        return ob

def build_tubes(skel, name, mat, sides):
    """Each connected path in the skeleton becomes a tapered tube with a pointed tip (cheap, no skin modifier)."""
    adj = {}
    for a, b in skel.edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seen = set()
    bm = bmesh.new()
    for start in range(len(skel.pts)):
        if start in seen or start not in adj or len(adj[start]) != 1:
            continue
        # walk from an end; the end with the bigger radius is the base
        path = [start]
        seen.add(start)
        cur, prev = start, None
        while True:
            nxt = [n for n in adj[cur] if n != prev and n not in seen]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            path.append(cur)
            seen.add(cur)
        if skel.rad[path[0]] < skel.rad[path[-1]]:
            path.reverse()
        pts = [skel.pts[i] for i in path]
        rad = [skel.rad[i] for i in path]
        # parallel-transport frames so tubes don't twist
        d0 = (pts[1] - pts[0]).normalized()
        _, u, v = frame(d0)
        rings = []
        for i, p in enumerate(pts[:-1]):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = (u - d * u.dot(d)).normalized()
            v = d.cross(u).normalized()
            rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / sides) + v * math.sin(2 * math.pi * k / sides)) * rad[i]) for k in range(sides)])
        tip = bm.verts.new(pts[-1])
        for i in range(len(rings) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
        for k in range(sides):
            bm.faces.new((rings[-1][k], rings[-1][(k + 1) % sides], tip))
        bm.faces.new(list(reversed(rings[0])))
    return new_obj(name, bm, mat)

def lerp_chain(a, b, n, r0, r1, bend=Vector((0, 0, 0))):
    """n points from a (excluded) to b, radius r0 -> r1, with an arc `bend`."""
    out = []
    for i in range(1, n + 1):
        t = i / n
        p = a.lerp(b, t) + bend * math.sin(math.pi * t)
        out.append((p.x, p.y, p.z, r0 + (r1 - r0) * t))
    return out

def bark_displace(ob, strength=0.12, scale=0.9, stretch=4.0, seed=0):
    tex = bpy.data.textures.new(f"barktex{seed}", "CLOUDS")
    tex.noise_scale = scale
    tex.noise_depth = 2
    emp = bpy.data.objects.new(f"barkcoords{seed}", None)
    bpy.context.scene.collection.objects.link(emp)
    emp.scale = (1, 1, stretch)  # long vertical ridges
    emp.location = (seed * 3.1, seed * 1.7, 0)
    d = ob.modifiers.new("bark", "DISPLACE")
    d.texture = tex
    d.texture_coords = "OBJECT"
    d.texture_coords_object = emp
    d.strength = strength
    d.mid_level = 0.5
    apply_all(ob)
    bpy.data.objects.remove(emp)

# the art-directed main shape (front = -Y). Heights in studs; a player is ~5 studs tall.
def rot_about(v, axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis.normalized()) @ v

def kink(d, amount, up_bias=0.0):
    """Bend a direction by a random amount (crooked growth), with a little pull upward."""
    perp = d.cross(Vector((0, 0, 1)))
    if perp.length < 0.1:
        perp = d.cross(Vector((1, 0, 0)))
    d2 = rot_about(d, perp, rng.uniform(-amount, amount))
    d2 = rot_about(d2, d, rng.uniform(-180, 180)) if False else d2
    d2 = rot_about(d2, Vector((0, 0, 1)), rng.uniform(-amount, amount))
    d2 = (d2 + Vector((0, 0, up_bias))).normalized()
    return d2

class Tree:
    """Three skeletons: main (trunk + big limbs), mid (secondary), twig (fine tips)."""
    def __init__(self):
        self.main, self.mid, self.twig = Skel(), Skel(), Skel()
        self.hang = []      # (point, radius) under mid branches: cloth, talismans, charms
        self.limb_nodes = []  # (skel, node ids) of main limbs, for wraps

    def limb(self, sk, start, d, length, r0, r1, segs, bend, up_bias):
        ids = [start]
        p = sk.pts[start].copy()
        for i in range(1, segs + 1):
            d = kink(d, bend, up_bias)
            p = p + d * (length / segs)
            ids.append(sk.add(p, r0 + (r1 - r0) * i / segs))
            sk.edges.append((ids[-2], ids[-1]))
        return ids, d

    def twigs(self, at, d, n, length):
        for _ in range(n):
            td = kink(d, 55, 0.25)
            t0 = self.twig.add(at, 0.075)
            ids, dd = self.limb(self.twig, t0, td, length * rng.uniform(0.6, 1.2), 0.065, 0.02, 2, 22, 0.1)
            # a forked fingertip on some
            if rng.random() < 0.5:
                t1 = self.twig.add(self.twig.pts[ids[1]], 0.035)
                self.limb(self.twig, t1, kink(dd, 45, 0.2), length * 0.5, 0.035, 0.018, 1, 15, 0.0)

    def secondary(self, at, d, length, r0):
        start = self.mid.add(at, r0)
        ids, dd = self.limb(self.mid, start, d, length, r0 * 0.92, 0.07, 3, 20, 0.12)
        self.hang.append((self.mid.pts[ids[1]], self.mid.rad[ids[1]]))
        self.hang.append((self.mid.pts[ids[2]], self.mid.rad[ids[2]]))
        for k in (1, 2):
            self.twigs(self.mid.pts[ids[k]], dd, 2, 2.0)
        self.twigs(self.mid.pts[ids[-1]], dd, 4, 2.4)

def build_tree():
    t = Tree()
    s = t.main
    base = s.add((0, 0, -0.8), 3.1)
    s.root = base
    trunk = s.chain(base, [
        (0.1, 0.05, 0.6, 2.75),
        (0.3, 0.0, 2.4, 2.25),
        (0.15, -0.15, 4.6, 2.0),
        (-0.3, 0.0, 6.8, 1.88),
        (-0.2, 0.15, 8.8, 1.78),
        (0.05, 0.0, 10.6, 1.65),
    ])
    fork = trunk[-1]
    # roots: flare out and dive under the ground; none straight in front (-90 deg) so players can reach the altar
    for ang, ln in [(-140, 3.6), (-38, 3.3), (15, 4.4), (70, 3.8), (125, 4.6), (180, 3.9), (240, 4.2), (295, 3.0)]:
        a = math.radians(ang + rng.uniform(-6, 6))
        d = Vector((math.cos(a), math.sin(a), 0))
        s.chain(trunk[1], [(d.x * 2.6, d.y * 2.6, 0.35, 1.25), (d.x * (2.6 + ln * 0.5), d.y * (2.6 + ln * 0.5), -0.05, 0.75),
                           (d.x * (2.6 + ln), d.y * (2.6 + ln), -0.7, 0.35)])
    # main limbs: (start node, direction, length, r0, r1, segments, bend)
    limbs = [
        (trunk[4], Vector((-1, 0.05, 0.1)), 16.5, 1.05, 0.3, 5, 16),    # low left, near horizontal
        (fork, Vector((-0.9, -0.1, 0.62)), 15.5, 1.15, 0.32, 5, 15),     # left main
        (fork, Vector((-0.1, 0.15, 1)), 14.0, 1.15, 0.32, 5, 12),        # centre
        (fork, Vector((0.9, 0.05, 0.55)), 16.0, 1.1, 0.32, 5, 15),       # right main
        (trunk[5], Vector((1, -0.1, 0.12)), 15.5, 0.95, 0.28, 5, 16),    # low right
        (fork, Vector((0.15, 1, 0.55)), 12.0, 0.9, 0.3, 4, 15),          # back
        (trunk[5], Vector((0.4, -1, 0.45)), 10.5, 0.8, 0.28, 4, 15),     # front right, gives depth
        (trunk[4], Vector((-0.5, 0.9, 0.3)), 10.5, 0.75, 0.26, 4, 15),   # back left
    ]
    for (st, d, ln, r0, r1, segs, bend) in limbs:
        ids, dd = t.limb(s, st, d.normalized(), ln, r0, r1, segs, bend, 0.06)
        t.limb_nodes.append(ids)
        # secondary limbs off the outer nodes, and a fork at the tip
        for k in range(2, len(ids)):
            p = s.pts[ids[k]]
            pd = (s.pts[ids[k]] - s.pts[ids[k - 1]]).normalized()
            n = 2 if k == len(ids) - 1 else rng.choice((1, 1, 2))
            for _ in range(n):
                cd = kink(pd, 50, 0.35)
                t.secondary(p, cd, rng.uniform(4.0, 6.5) * (0.8 + 0.4 * s.rad[ids[k]]), max(0.18, s.rad[ids[k]] * 0.6))
    return t, trunk

# ------------------------------------------------------------------ surface helpers (cloth, symbols)

def bvh_of(*obs):
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for ob in obs:
        t = bmesh.new()
        t.from_object(ob, dg)
        t.transform(ob.matrix_world)
        me = bpy.data.meshes.new("tmp")
        t.to_mesh(me)
        t.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    return tree

def frame(axis):
    axis = axis.normalized()
    u = axis.cross(Vector((0, 1, 0)))
    if u.length < 0.2:
        u = axis.cross(Vector((1, 0, 0)))
    u.normalize()
    v = axis.cross(u).normalized()
    return axis, u, v

def surface_ring(tree, center, axis, n=28, off=0.07):
    axis, u, v = frame(axis)
    ring = []
    for k in range(n):
        a = 2 * math.pi * k / n
        d = u * math.cos(a) + v * math.sin(a)
        hit = tree.ray_cast(center, d, 20)
        if hit[0] is None:
            ring.append(center + d * 1.0)
        else:
            ring.append(hit[0] + d * off)
    return ring, axis

def wrap_band(bm, tree, center, axis, width=0.7, tilt=0.25, layers=3, off=0.07, wob=0.05):
    """A cloth band hugging the surface around `axis` at `center` (tilted, wrinkled)."""
    axis, u, v = frame(axis)
    rows = []
    for li in range(layers):
        h = (li / (layers - 1) - 0.5) * width
        ring = []
        n = 30
        for k in range(n):
            a = 2 * math.pi * k / n
            d = u * math.cos(a) + v * math.sin(a)
            c = center + axis * (h + math.sin(a) * tilt)
            hit = tree.ray_cast(c, d, 20)
            p = (hit[0] if hit[0] is not None else c + d) + d * (off + rng.uniform(0, wob))
            ring.append(bm.verts.new(p))
        rows.append(ring)
    for li in range(layers - 1):
        for k in range(len(rows[li])):
            k2 = (k + 1) % len(rows[li])
            bm.faces.new((rows[li][k], rows[li][k2], rows[li + 1][k2], rows[li + 1][k]))

def strip(bm, top, length, width=0.35, twist=0.4, sway=0.25, facing=None, torn=True):
    """A hanging torn cloth strip from `top` downward."""
    if facing is None:
        a = rng.uniform(0, math.pi * 2)
        facing = Vector((math.cos(a), math.sin(a), 0))
    side = facing.cross(Vector((0, 0, 1))).normalized()
    n = max(3, int(length / 0.45))
    prev = None
    for i in range(n + 1):
        t = i / n
        tw = twist * t
        sd = side * math.cos(tw) + facing * math.sin(tw)
        c = top + Vector((0, 0, -length * t)) + facing * (sway * math.sin(t * 2.4)) + side * (sway * 0.5 * math.sin(t * 3.7 + 1))
        w = width * (1 - 0.35 * t) if i < n else width * 0.6
        l = bm.verts.new(c - sd * w / 2)
        r = bm.verts.new(c + sd * w / 2)
        if i == n and torn:
            # ragged end: pull alternate corners down/up
            l.co.z -= rng.uniform(0.1, 0.35)
            r.co.z += rng.uniform(0.0, 0.2)
        if prev:
            bm.faces.new((prev[0], prev[1], r, l))
        prev = (l, r)

def solidify(ob, t=0.03):
    m = ob.modifiers.new("sol", "SOLIDIFY")
    m.thickness = t
    m.offset = 0
    apply_all(ob)

def tube(bm, pts, r, sides=6):
    """Simple tube through points (ropes, strings)."""
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        _, u, v = frame(d)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / sides) + v * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for i in range(len(rings) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))

def blobby(name, center, size, mat, seed, rough=0.25, subs=2):
    """Irregular rock / slab: subdivided cube, displaced. `size` = rough half extents."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.4)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    ob = new_obj(name, bm, mat)
    ob.location = center
    m = ob.modifiers.new("ss", "SUBSURF")
    m.levels = subs
    tex = bpy.data.textures.new(f"rock{seed}", "VORONOI")
    tex.noise_scale = 0.6
    d = ob.modifiers.new("d", "DISPLACE")
    d.texture = tex
    d.strength = rough
    apply_all(ob)
    # flatten the very top a little for slabs (things sit on it)
    return ob

def slab(name, base, half, mat, seed):
    """Flat-topped weathered stone block standing on z = base.z: bevelled box, chipped with noise."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 2 * half[0], v.co.y * 2 * half[1], (v.co.z + 0.5) * half[2]))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.12, segments=2, affect="EDGES", profile=0.6)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=2, use_grid_fill=True)
    ob = new_obj(name, bm, mat)
    ob.location = base
    tex = bpy.data.textures.new(f"slab{seed}", "VORONOI")
    tex.noise_scale = 0.5
    d = ob.modifiers.new("d", "DISPLACE")
    d.texture = tex
    d.strength = 0.07
    apply_all(ob)
    return ob

def lathe(bm, profile, center, sides=16):
    """Revolve [(radius, z), ...] around Z at center (bowls, pots, candles)."""
    rings = []
    for (r, z) in profile:
        rings.append([bm.verts.new(center + Vector((math.cos(2 * math.pi * k / sides) * r, math.sin(2 * math.pi * k / sides) * r, z))) for k in range(sides)])
    for i in range(len(rings) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    return rings

# ------------------------------------------------------------------ build

def build():
    clear()
    mats()
    layout = {"objects": {}, "talismans": [], "charms": [], "flames": [], "spot": None, "colliders": []}

    # ---- TreeStructure: Trunk (trunk + big limbs + roots), Limbs (secondary), Twigs (fine tips)
    T, trunk_ids = build_tree()
    trunk = T.main.build("Trunk", MAT["bark"], subsurf=2)
    bark_displace(trunk, strength=0.38, scale=0.32, stretch=5.0, seed=1)   # long bark ridges
    bark_displace(trunk, strength=0.55, scale=1.4, stretch=1.2, seed=5)    # gnarled lumps and burls
    decimate_to(trunk, 9000)
    limbs_ob = build_tubes(T.mid, "Limbs", MAT["bark"], 7)
    twigs_ob = build_tubes(T.twig, "Twigs", MAT["bark"], 3)
    print("TUBES", tri_count(limbs_ob), tri_count(twigs_ob))
    tree = bvh_of(trunk, limbs_ob)
    P = T.main.pts
    R = T.main.rad

    def under(p, r):
        h = tree.ray_cast(p + Vector((0, 0, 0.02)), Vector((0, 0, -1)), r + 1.5)
        return (h[0] if h[0] is not None else p - Vector((0, 0, r))) + Vector((0, 0, 0.04))

    def clump(bmx, top, n, lmin, lmax):
        """A bunch of narrow torn shreds hanging from one point (how the concept's cloth reads)."""
        for _ in range(n):
            strip(bmx, top + Vector((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), rng.uniform(-0.05, 0.05))),
                  rng.uniform(lmin, lmax), width=rng.uniform(0.12, 0.26), twist=rng.uniform(-0.9, 0.9),
                  sway=rng.uniform(0.03, 0.18))

    # ---- RitualCloth (3 stages)
    c1 = bmesh.new()  # stage 1: the two trunk sashes, their knots and a few clumps
    c2 = bmesh.new()  # stage 2: limb wraps + more clumps
    c3 = bmesh.new()  # stage 3: heavy hanging
    wrap_band(c1, tree, Vector((0.15, 0, 3.6)), Vector((0, 0.05, 1)), width=1.0, tilt=0.35)
    wrap_band(c1, tree, Vector((-0.1, 0, 9.8)), Vector((0.15, 0, 1)), width=1.2, tilt=0.55)
    for (z, dirx, n) in ((3.7, -0.5, 4), (9.9, 0.6, 5)):
        dvec = Vector((dirx, -1, 0)).normalized()
        hit = tree.ray_cast(Vector((0, 0, z)), dvec, 10)
        knot = hit[0] + dvec * 0.22
        bmesh.ops.create_icosphere(c1, subdivisions=2, radius=0.34, matrix=Matrix.Translation(knot) @ Matrix.Diagonal((1.3, 0.8, 1.0, 1)))
        clump(c1, knot + Vector((0, -0.08, -0.15)), n, 1.2, 3.0)

    # limb wraps (stage 2): a band on each main limb's second segment
    for ids in T.limb_nodes[:6]:
        a_, b_ = P[ids[1]], P[ids[2]]
        wrap_band(c2, tree, a_.lerp(b_, 0.5), (b_ - a_), width=0.7, tilt=0.18, off=0.05)
    # clumps under main limbs and secondaries
    hang_main = []
    for ids in T.limb_nodes:
        for k in range(1, len(ids) - 1):
            p = P[ids[k]].lerp(P[ids[k + 1]], 0.5)
            hang_main.append((p, (R[ids[k]] + R[ids[k + 1]]) / 2))
    hang_main += [h for h in T.hang if h[0].z > 9]
    rng.shuffle(hang_main)
    for i, (p, r) in enumerate(hang_main[:34]):
        if p.z < 8.5:
            continue
        tgt = c1 if i < 5 else (c2 if i < 18 else c3)
        clump(tgt, under(p, r), rng.choice((2, 3, 4, 5)), 1.0, 3.6)
    hang = T.hang
    cloth = []
    for bmx, name in ((c1, "Cloth_Stage1"), (c2, "Cloth_Stage2"), (c3, "Cloth_Stage3")):
        ob = new_obj(name, bmx, MAT["cloth"])
        solidify(ob, 0.04)
        cloth.append(ob)

    # rope wraps: thin coils on secondary branches (stage 2 look, kept as one object)
    rb = bmesh.new()
    rng2 = random.Random(7)
    for (p, r) in rng2.sample(hang, min(10, len(hang))):
        for turn in range(3):
            ring = []
            n = 10
            for k in range(n + 1):
                a = 2 * math.pi * k / n
                ring.append(p + Vector((math.cos(a) * (r + 0.06), math.sin(a) * (r + 0.06), turn * 0.09 + k * 0.009 - 0.1)))
            tube(rb, ring, 0.035, sides=5)
    ropes = new_obj("RopeWraps", rb, MAT["rope"])

    # ---- RitualSymbols: a broken circle and a star of five cut lines (the failed ritual), carved pale into the front
    def carve_lines(bmx, lines, depth_off=0.03, w=0.11, yaw=-90):
        """lines in (u, 0, z) on the trunk face that looks toward `yaw` degrees (-90 = front, -Y)."""
        nvec = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
        tvec = Vector((-nvec.y, nvec.x, 0))
        for (a, b) in lines:
            n = 10
            prev = None
            for i in range(n + 1):
                q = a.lerp(b, i / n)
                h = tree.ray_cast(nvec * 8 + tvec * q.x + Vector((0, 0, q.z)), -nvec, 12)
                if h[0] is None:
                    continue
                nrm = h[1]
                pt = h[0] + nrm * depth_off
                dirv = (b - a).normalized()
                side = nrm.cross(dirv).normalized() * (w / 2)
                l = bmx.verts.new(pt - side)
                r = bmx.verts.new(pt + side)
                if prev:
                    bmx.faces.new((prev[0], prev[1], r, l))
                prev = (l, r)

    def star(cx, cz, rad, rot=0.0):
        pts = []
        for k in range(5):
            a = math.radians(90 + rot) + k * 2 * math.pi / 5
            pts.append(Vector((cx + math.cos(a) * rad, 0, cz + math.sin(a) * rad)))
        return [(pts[k], pts[(k + 2) % 5]) for k in range(5)]

    def broken_circle(cx, cz, rad, gap_from=50, gap_to=95, n=24):
        segs = []
        for k in range(n):
            a0 = 360 * k / n
            a1 = 360 * (k + 1) / n
            if gap_from <= a0 <= gap_to:
                continue
            p0 = Vector((cx + math.cos(math.radians(a0)) * rad, 0, cz + math.sin(math.radians(a0)) * rad))
            p1 = Vector((cx + math.cos(math.radians(a1)) * rad, 0, cz + math.sin(math.radians(a1)) * rad))
            segs.append((p0, p1))
        return segs

    sb = bmesh.new()
    carve_lines(sb, star(0.05, 7.6, 1.15, rot=4) + broken_circle(0.05, 7.6, 1.38))
    symbols = new_obj("Symbol_Main", sb, MAT["carve"])
    # stage 3 extra marks: small glyph scratches around the trunk front-left and right
    sb2 = bmesh.new()
    # small "eye" glyphs (circle, slit and a cross bar) spreading round the trunk: stage 3
    def glyph(cz, r):
        g = broken_circle(0, cz, r, gap_from=400, gap_to=400, n=12)
        g.append((Vector((0, 0, cz - r * 1.6)), Vector((0, 0, cz + r * 1.6))))
        g.append((Vector((-r * 0.5, 0, cz - r * 1.1)), Vector((r * 0.5, 0, cz - r * 1.1))))
        return g
    for (yaw, cz, r) in ((-45, 5.6, 0.36), (-135, 6.4, 0.32), (0, 7.8, 0.4), (180, 5.0, 0.36), (-60, 1.8, 0.28), (-118, 2.2, 0.3)):
        carve_lines(sb2, glyph(cz, r), w=0.07, yaw=yaw)
    symbols2 = new_obj("Symbol_Extra", sb2, MAT["carve"])

    # ---- OfferingArea (front, -Y)
    front_y = -3.7
    altar = slab("Altar", (0.0, front_y - 0.3, 0.0), (1.5, 0.8, 1.0), MAT["altar"], 3)
    side_l = blobby("AltarStoneLeft", (-2.3, front_y - 0.1, 0.32), (0.6, 0.55, 0.4), MAT["altar"], 4, rough=0.1)
    side_r = blobby("AltarStoneRight", (2.4, front_y - 0.2, 0.28), (0.65, 0.5, 0.34), MAT["altar"], 5, rough=0.1)
    stones = bmesh.new()
    rocks = []
    for k in range(12):
        a = math.radians(rng.uniform(-48, 228))  # never in the front approach (-90 deg +- 40)
        rad = rng.uniform(4.6, 7.5)
        rocks.append(blobby(f"rock{k}", (math.cos(a) * rad, math.sin(a) * rad, 0.05), (rng.uniform(0.25, 0.6), rng.uniform(0.25, 0.55), rng.uniform(0.15, 0.32)), MAT["stone"], 10 + k, rough=0.08, subs=1))
    # join loose rocks into one object
    bpy.ops.object.select_all(action="DESELECT")
    for r_ in rocks:
        r_.select_set(True)
    bpy.context.view_layer.objects.active = rocks[0]
    bpy.ops.object.join()
    loose = rocks[0]
    loose.name = "LooseStones"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for ob in (altar, side_l, side_r):
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    altar_top = altar.location.z + 0.0
    # top heights from the meshes
    def top_z(ob, x, y):
        bvh = bvh_of(ob)
        h = bvh.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1)), 10)
        return h[0].z if h[0] is not None else 0.5

    vb = bmesh.new()   # vessels: bowls + pots
    def bowl(c):
        lathe(vb, [(0.05, 0.0), (0.26, 0.03), (0.36, 0.12), (0.4, 0.24), (0.36, 0.25), (0.3, 0.14), (0.1, 0.08)], c, sides=14)
    def pot(c, h=0.7):
        lathe(vb, [(0.05, 0), (0.22, 0.02), (0.3, h * 0.35), (0.27, h * 0.7), (0.17, h * 0.85), (0.2, h), (0.16, h * 0.98), (0.12, h * 0.8)], c, sides=14)
    zL = top_z(side_l, -2.3, front_y - 0.1)
    zR = top_z(side_r, 2.4, front_y - 0.2)
    zA = top_z(altar, 0, front_y - 0.3)
    bowl(Vector((-0.6, front_y - 0.55, zA)))
    bowl(Vector((1.6, front_y - 1.25, 0.0)))
    pot(Vector((0.95, front_y - 0.15, zA)), 0.7)
    pot(Vector((-1.45, front_y - 1.1, 0.0)), 0.55)
    vessels = new_obj("Vessels", vb, MAT["clay"])

    # candles: wax as one object, flames placed in Studio from the layout
    cb = bmesh.new()
    def candle(c, h, r):
        prof = [(r, 0), (r * 1.02, h * 0.3), (r * 0.98, h * 0.75), (r, h), (r * 0.6, h + 0.02), (0.02, h + 0.03)]
        lathe(cb, prof, c, sides=12)
        # a couple of drips
        for _ in range(2):
            a = rng.uniform(0, 2 * math.pi)
            dp = c + Vector((math.cos(a) * r, math.sin(a) * r, h * rng.uniform(0.4, 0.85)))
            bmesh.ops.create_icosphere(cb, subdivisions=1, radius=r * 0.18, matrix=Matrix.Translation(dp) @ Matrix.Diagonal((1, 1, 2.2, 1)))
        layout["flames"].append([c.x, c.y, c.z + h + 0.03, r])
    candle(Vector((-0.35, front_y - 0.2, zA)), 0.62, 0.11)
    candle(Vector((0.05, front_y - 0.45, zA)), 0.42, 0.1)
    candle(Vector((0.45, front_y - 0.25, zA)), 0.85, 0.12)
    candle(Vector((-2.35, front_y - 0.05, zL)), 0.5, 0.1)
    candle(Vector((-2.05, front_y - 0.25, zL)), 0.3, 0.09)
    candle(Vector((2.3, front_y - 0.25, zR)), 0.55, 0.1)
    candle(Vector((2.65, front_y - 0.05, zR)), 0.35, 0.09)
    wax = new_obj("CandleWax", cb, MAT["wax"])

    # skull + bones
    bb = bmesh.new()
    sk = Vector((2.05, front_y - 1.35, 0.0))
    bmesh.ops.create_uvsphere(bb, u_segments=14, v_segments=10, radius=0.32, matrix=Matrix.Translation(sk + Vector((0, 0, 0.3))) @ Matrix.Diagonal((0.85, 1.05, 0.9, 1)))
    bmesh.ops.create_uvsphere(bb, u_segments=10, v_segments=6, radius=0.2, matrix=Matrix.Translation(sk + Vector((0, -0.2, 0.12))) @ Matrix.Diagonal((1.0, 0.9, 0.65, 1)))
    def bone(a, b, r=0.05):
        tube(bb, [a, a.lerp(b, 0.5), b], r, sides=6)
        for e in (a, b):
            bmesh.ops.create_icosphere(bb, subdivisions=1, radius=r * 1.8, matrix=Matrix.Translation(e))
    bone(Vector((-1.9, front_y - 1.6, 0.06)), Vector((-1.2, front_y - 1.9, 0.06)))
    bone(Vector((1.0, front_y - 1.7, 0.05)), Vector((0.55, front_y - 2.2, 0.05)), 0.04)
    bone(Vector((-3.1, front_y + 0.4, 0.06)), Vector((-2.6, front_y - 0.3, 0.06)))
    bones = new_obj("SkullAndBones", bb, MAT["bone"])
    eb = bmesh.new()
    for ex in (-0.11, 0.11):
        bmesh.ops.create_icosphere(eb, subdivisions=1, radius=0.075, matrix=Matrix.Translation(sk + Vector((ex, -0.25, 0.32))))
    bmesh.ops.create_icosphere(eb, subdivisions=1, radius=0.04, matrix=Matrix.Translation(sk + Vector((0, -0.29, 0.2))))
    sockets = new_obj("SkullSockets", eb, MAT["rope"])
    # eye sockets: dark dents are too small to bake; Studio adds two tiny dark parts at these points
    layout["skull_eyes"] = [[sk.x - 0.11, sk.y - 0.29, sk.z + 0.33], [sk.x + 0.11, sk.y - 0.29, sk.z + 0.33]]

    # altar cloth: a sheet on the altar's right half, draping down its right side and front
    ab = bmesh.new()
    abvh = bvh_of(altar)
    xs = [0.3 + i * 0.16 for i in range(7)]
    ys = [front_y - 0.95 + j * 0.2 for j in range(7)]
    grid = []
    for x in xs:
        row = []
        for y in ys:
            h = abvh.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)), 8)
            if h[0] is not None:
                z = h[0].z + 0.035 + math.sin(x * 5 + y * 3) * 0.02
            else:
                z = zA - 0.45  # lip hanging over the front edge
            row.append(ab.verts.new(Vector((x, y, z))))
        grid.append(row)
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            ab.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    altar_cloth = new_obj("AltarCloth", ab, MAT["cloth"])
    solidify(altar_cloth, 0.03)

    layout["spot"] = [0.0, front_y - 1.6, zA + 0.7]  # in front of the altar top, chest height of the prompt

    # ---- reusable pieces: talisman + bone charm (pivot at the top of the string, at the origin)
    tb = bmesh.new()
    bmesh.ops.create_cube(tb, size=1.0, matrix=Matrix.Translation((0, 0, -1.5)) @ Matrix.Diagonal((0.62, 0.07, 1.05, 1)))
    tube(tb, [Vector((0, 0, 0)), Vector((0.02, 0, -0.5)), Vector((0, 0, -0.95))], 0.02, sides=4)
    talisman = new_obj("Talisman", tb, MAT["wood"])
    gb = bmesh.new()  # its glyph: a few dark scratches on the front face, own object so Studio can colour it
    for (a, b) in ((Vector((0, -0.04, -1.05)), Vector((0, -0.04, -1.65))), (Vector((-0.15, -0.04, -1.2)), Vector((0.15, -0.04, -1.5))),
                   (Vector((0.15, -0.04, -1.2)), Vector((-0.15, -0.04, -1.5))), (Vector((-0.12, -0.04, -1.3)), Vector((0.12, -0.04, -1.3)))):
        d = (b - a).normalized()
        sd = Vector((0, -1, 0)).cross(d).normalized() * 0.025
        v = [gb.verts.new(a - sd), gb.verts.new(a + sd), gb.verts.new(b + sd), gb.verts.new(b - sd)]
        gb.faces.new(v)
    glyph = new_obj("TalismanGlyph", gb, MAT["rope"])
    solidify(glyph, 0.01)
    cb2 = bmesh.new()
    tube(cb2, [Vector((0, 0, 0)), Vector((0.01, 0, -0.45)), Vector((0, 0, -0.8))], 0.018, sides=4)
    tube(cb2, [Vector((-0.08, 0, -0.95)), Vector((0.0, 0, -1.0)), Vector((0.08, 0, -1.25))], 0.035, sides=6)
    for e in (Vector((-0.08, 0, -0.95)), Vector((0.08, 0, -1.25))):
        bmesh.ops.create_icosphere(cb2, subdivisions=1, radius=0.06, matrix=Matrix.Translation(e))
    charm = new_obj("BoneCharm", cb2, MAT["bone"])

    # hang points for talismans and charms (Studio clones the reusable pieces here), in 3 stages
    pts = [(under(p, r), r) for (p, r) in hang if p.z > 9]
    rng.shuffle(pts)
    for i, (p, r) in enumerate(pts[:14]):
        stage = 1 if i < 3 else (2 if i < 8 else 3)
        layout["talismans"].append([p.x, p.y, p.z, stage, rng.uniform(0, 360)])
    for i, (p, r) in enumerate(pts[14:22]):
        stage = 2 if i < 3 else 3
        layout["charms"].append([p.x, p.y, p.z, stage, rng.uniform(0, 360)])

    # colliders: the trunk as a few stacked cylinders, the altar as a box (Studio builds invisible parts)
    for z0, z1 in ((0, 4), (4, 9), (9, 13)):
        zs = [i for i in trunk_ids if z0 <= P[i].z <= z1]
        rr = max(R[i] for i in zs) if zs else 1.5
        layout["colliders"].append({"kind": "cyl", "z0": z0, "z1": z1, "r": rr * 0.95})

    # ---- finish: smooth, UVs, stats
    every = [trunk, limbs_ob, twigs_ob] + cloth + [ropes, symbols, symbols2, altar, side_l, side_r, loose, vessels, wax, bones,
                                        altar_cloth, sockets, talisman, glyph, charm]
    for ob in every:
        shade_smooth(ob, 40 if ob.name not in ("Talisman",) else 20)
        uv_world(ob, 6.0 if ob.name in ("Trunk", "Limbs", "Twigs") else 3.0)
    total = 0
    for ob in every:
        t = tri_count(ob)
        total += t
        bb_ = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        lo = Vector((min(v.x for v in bb_), min(v.y for v in bb_), min(v.z for v in bb_)))
        hi = Vector((max(v.x for v in bb_), max(v.y for v in bb_), max(v.z for v in bb_)))
        layout["objects"][ob.name] = {"tris": t, "min": list(lo), "max": list(hi)}
    layout["total_tris"] = total
    with open(os.path.join(OUT, "OfferingTree_layout.json"), "w", encoding="utf-8") as f:
        json.dump(layout, f, indent=1)
    print("TRIS", total, {k: v["tris"] for k, v in layout["objects"].items()})
    return every, layout

# ------------------------------------------------------------------ preview (workbench, quick)

def render(every, layout):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_shadows = True
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sc.display.shading.background_type = "VIEWPORT" if hasattr(sc.display.shading, "background_type") else sh.background_type
    world = bpy.data.worlds.new("w")
    world.color = (0.05, 0.055, 0.08)
    sc.world = world
    sc.render.resolution_x = 900
    sc.render.resolution_y = 900
    sc.render.film_transparent = False
    # stand-in talismans for the preview
    for (x, y, z, st, rot) in layout["talismans"]:
        c = bpy.data.objects["Talisman"].copy()
        c.location = (x, y, z)
        c.rotation_euler = (0, 0, math.radians(rot))
        sc.collection.objects.link(c)
    for (x, y, z, st, rot) in layout["charms"]:
        c = bpy.data.objects["BoneCharm"].copy()
        c.location = (x, y, z)
        sc.collection.objects.link(c)
    bpy.data.objects["Talisman"].hide_render = True
    bpy.data.objects["TalismanGlyph"].hide_render = True
    bpy.data.objects["BoneCharm"].hide_render = True
    # ground
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30)
    g = new_obj("Ground", bm, material("Ground", "#1d221c"))
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 35
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    views = {
        "front": (Vector((0, -52, 14)), Vector((0, 0, 14))),
        "threequarter": (Vector((26, -44, 12)), Vector((0, 0, 14))),
        "side": (Vector((52, 0, 14)), Vector((0, 0, 14))),
        "base": (Vector((3, -14, 4.5)), Vector((0, -1.5, 2.2))),
    }
    for name, (loc, tgt) in views.items():
        cam.location = loc
        d = (tgt - loc).normalized()
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, f"preview_{name}.png")
        bpy.ops.render.render(write_still=True)
    print("PREVIEW_OK")

def export(every):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for ob in every:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = every[0]
    fbx = os.path.join(OUT, "OfferingTree.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE",
                             bake_space_transform=True)
    print("EXPORT_OK", fbx)

if __name__ == "__main__":
    every, layout = build()
    if "--export" in ARGS:
        export(every)
    if "--render" in ARGS:
        render(every, layout)
