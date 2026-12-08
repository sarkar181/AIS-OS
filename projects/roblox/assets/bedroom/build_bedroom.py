# Night Shift - opening cutscene: the protagonist's bedroom (Scenes 1-3).
# Run: blender -b --factory-startup --python build_bedroom.py      (BEDROOM_RENDER=0 skips the Cycles shots)
# Units: 1 Blender unit = 1 stud. Z up here; the GLB export turns it Y-up for Roblox.
# Style: realistic, dark. Every object is ONE surface (wood, metal, fabric...) and gets a built-in Roblox
# material + colour in Studio from bedroom_materials.json (cheap, real PBR, no texture uploads).
# Layout (top view): desk against the east wall (x = +9), monitor faces west; he sits at x ~ +5.5.
# Window on the north wall (y = +7) behind him, bed in the north-west corner, clothes rack north-east,
# door on the south wall. Camera for the reference shot: south-west of the desk, looking north-east.
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, noise

sys.path.append(r"C:\Vaults\fwjelaa\skills\fwjelaa-blender-modeling\scripts")
import fwjelaa_bpy as lf

OUT = os.path.dirname(os.path.abspath(__file__))
RENDER = os.environ.get("BEDROOM_RENDER", "1") == "1"
rng = random.Random(13)

bpy.ops.wm.read_factory_settings(use_empty=True)
lf.setup_scene()
scene = bpy.context.scene
SET = bpy.data.collections.new("BedroomSet")
scene.collection.children.link(SET)
STAGE = bpy.data.collections.new("Stage")
scene.collection.children.link(STAGE)

# ---------- dimensions (studs) ----------
RX, RY, RH = 9.0, 7.0, 11.0          # room half-width (x), half-depth (y), height
WALL_T = 0.4
DESK_H, DESK_W, DESK_D = 3.0, 6.4, 2.8
SEAT_H = 1.9

# ---------- materials: preview colour here, Roblox material + colour in Studio ----------
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1.0]

SURF = {  # key: (roblox Material, hex colour, preview roughness)
    "Plaster":    ("SmoothPlastic", "#6f7469", 0.9),   # tired grey-green wall paint
    "Ceiling":    ("SmoothPlastic", "#7a7c74", 0.95),
    "FloorWood":  ("WoodPlanks",    "#4a3626", 0.6),
    "Skirting":   ("Wood",          "#3d3a34", 0.6),
    "WindowFrame":("Plastic",       "#c9c6bc", 0.5),
    "Glass":      ("Glass",         "#25303a", 0.05),
    "Blind":      ("Plastic",       "#b9b4a6", 0.6),
    "DoorWood":   ("Wood",          "#5a4a3a", 0.55),
    "MetalDark":  ("Metal",         "#2b2d30", 0.4),
    "MetalChrome":("Metal",         "#9a9ea3", 0.25),
    "DeskTop":    ("Wood",          "#6b5a48", 0.5),   # cheap laminate
    "CRTBody":    ("Plastic",       "#a39a84", 0.55),  # yellowed beige plastic
    "ScreenGlass":("Glass",         "#0d1418", 0.05),  # SurfaceGui goes on this one ("Screen")
    "KeyPlastic": ("Plastic",       "#d2ccbc", 0.55),
    "BlackPlastic":("Plastic",      "#1c1d1f", 0.5),
    "MousePad":   ("Fabric",        "#22262b", 0.95),
    "ChairFabric":("Fabric",        "#2a2d33", 0.95),
    "Mattress":   ("Fabric",        "#c6c1b3", 0.95),
    "Duvet":      ("Fabric",        "#4b5560", 0.95),  # slate blue, unwashed
    "Pillow":     ("Fabric",        "#b7b3a6", 0.95),
    "BedWood":    ("Wood",          "#3f3027", 0.6),
    "Paper":      ("SmoothPlastic", "#e6e2d6", 0.8),   # bills / letters (decals in Studio)
    "Cardboard":  ("Cardboard",     "#8e6f4e", 0.9),
    "CupFoam":    ("SmoothPlastic", "#e9e4d6", 0.7),
    "CanRed":     ("Metal",         "#7c1a1c", 0.35),
    "CanBlue":    ("Metal",         "#1d3a6e", 0.35),
    "Mug":        ("SmoothPlastic", "#2f4f4a", 0.4),
    "ShirtRed":   ("Fabric",        "#6a2a26", 0.95),
    "ShirtGrey":  ("Fabric",        "#55575b", 0.95),
    "ShirtBlack": ("Fabric",        "#1f2022", 0.95),
    "ShirtCream": ("Fabric",        "#bdb5a2", 0.95),
    "Jeans":      ("Fabric",        "#2c3a52", 0.95),
    "LampShade":  ("Metal",         "#3a3c40", 0.45),
    "Bulb":       ("Neon",          "#ffd9a0", 0.3),
}
MATS = {}
def mat(key):
    if key in MATS:
        return MATS[key]
    _, hexc, rough = SURF[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = srgb(hexc)
    bs.inputs["Roughness"].default_value = rough
    if key.startswith("Metal") or key.startswith("Can"):
        bs.inputs["Metallic"].default_value = 0.8
    if key == "Glass":
        bs.inputs["Transmission Weight"].default_value = 0.9
    MATS[key] = m
    return m

# ---------- geometry helpers ----------
def _new(name, verts_faces_fn):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts_faces_fn(bm)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    SET.objects.link(ob)
    return ob

def box(size, loc, rot=(0, 0, 0)):
    def fn(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        R = (Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X"))
        bmesh.ops.transform(bm, matrix=R, verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return _new("tmp", fn)

def cyl(r, depth, loc, seg=16, rot=(0, 0, 0), r2=None):
    def fn(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
        R = (Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X"))
        bmesh.ops.transform(bm, matrix=R, verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return _new("tmp", fn)

def tube(path, r, seg=8):
    """A round pipe along a polyline (clothes rack, chair frame). Closed ends, joints mitred by overlap."""
    parts = []
    for a, b in zip(path, path[1:]):
        a, b = Vector(a), Vector(b)
        d = b - a
        mid = (a + b) / 2
        q = d.to_track_quat("Z", "Y")
        def fn(bm, length=d.length + r * 1.2):
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=seg, radius1=r, radius2=r, depth=length)
            bmesh.ops.transform(bm, matrix=q.to_matrix().to_4x4(), verts=bm.verts)
            bmesh.ops.translate(bm, vec=mid, verts=bm.verts)
        parts.append(_new("tmp", fn))
    return parts

def union(objs):
    """Merge touching / overlapping solids into ONE watertight shell (exact boolean), so the gate's
    watertight check passes and Roblox gets a clean mesh. Plain joins of touching boxes are non-manifold."""
    base = objs[0]
    for o in objs[1:]:
        m = base.modifiers.new("U", "BOOLEAN"); m.operation = "UNION"; m.object = o; m.solver = "EXACT"
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = base; base.select_set(True)
        bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(o, do_unlink=True)
    return [base]

PIECES = {}   # final object name -> surface key
CLASS = {}    # gate budget class overrides
def piece(name, key, objs, style="soft", bevel=0.03, smooth=30, merge=False, cls=None):
    """Join objs into one object of one surface (merge=True: boolean union into one watertight shell),
    apply the house edge treatment, triangulate n-gons."""
    objs = [o for o in (objs if isinstance(objs, list) else [objs])]
    if merge and len(objs) > 1:
        objs = union(objs)
    if cls:
        CLASS[name] = cls
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name; ob.data.name = name
    ob.data.materials.clear(); ob.data.materials.append(mat(key))
    if style:
        lf.finish(ob, style=style, bevel_width=bevel, smooth_angle=smooth)
    tri = ob.modifiers.new("Tri", "TRIANGULATE"); tri.min_vertices = 5
    PIECES[name] = key
    return ob

# ===================== ROOM SHELL =====================
WX0, WX1, WZ0, WZ1 = -0.2, 4.8, 3.2, 8.6   # window opening in the north wall (x range, z range)
DX0, DX1, DZ1 = -6.6, -2.6, 7.6            # door opening in the south wall

def wall_with_hole(axis_y, x0, x1, z0, z1, t, y, hole):
    """A wall slab in the XZ plane at y, with a rectangular hole (hx0, hx1, hz0, hz1) cut as four boxes."""
    hx0, hx1, hz0, hz1 = hole
    p = []
    p.append(box((hx0 - x0, t, z1 - z0), ((x0 + hx0) / 2, y, (z0 + z1) / 2)))
    p.append(box((x1 - hx1, t, z1 - z0), ((hx1 + x1) / 2, y, (z0 + z1) / 2)))
    if hz0 > z0:
        p.append(box((hx1 - hx0, t, hz0 - z0), ((hx0 + hx1) / 2, y, (z0 + hz0) / 2)))
    p.append(box((hx1 - hx0, t, z1 - hz1), ((hx0 + hx1) / 2, y, (hz1 + z1) / 2)))
    return p

def cut(slab, hole_size, hole_loc):
    """slab minus a box (exact boolean): one clean closed shell with a real opening."""
    h = box(hole_size, hole_loc)
    m = slab.modifiers.new("Cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = h; m.solver = "EXACT"
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = slab; slab.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(h, do_unlink=True)
    return slab
G = 0.004   # gap between wall slabs so they stay separate closed shells
north = cut(box((RX * 2 + WALL_T * 2, WALL_T, RH), (0, RY + WALL_T / 2, RH / 2)),
            (WX1 - WX0, WALL_T + 0.2, WZ1 - WZ0), ((WX0 + WX1) / 2, RY + WALL_T / 2, (WZ0 + WZ1) / 2))
south = cut(box((RX * 2 + WALL_T * 2, WALL_T, RH), (0, -RY - WALL_T / 2, RH / 2)),
            (DX1 - DX0, WALL_T + 0.2, DZ1 + 0.2), ((DX0 + DX1) / 2, -RY - WALL_T / 2, (DZ1 - 0.2) / 2))
walls = [north, south, box((WALL_T, RY * 2 - G * 2, RH), (RX + WALL_T / 2, 0, RH / 2)),
         box((WALL_T, RY * 2 - G * 2, RH), (-RX - WALL_T / 2, 0, RH / 2))]
piece("Room_Walls", "Plaster", walls, bevel=0.01, cls="building")
piece("Room_Floor", "FloorWood", [box((RX * 2, RY * 2, 0.3), (0, 0, -0.15))], bevel=0.0, style=None)
piece("Room_Ceiling", "Ceiling", [box((RX * 2, RY * 2, 0.3), (0, 0, RH + 0.15))], style=None)
# skirting boards (gap at the door)
sk = [box((RX * 2 - 0.2, 0.08, 0.45), (0, RY - 0.04, 0.225)), box((0.08, RY * 2 - 0.2, 0.45), (RX - 0.04, 0, 0.225)),
      box((0.08, RY * 2 - 0.2, 0.45), (-RX + 0.04, 0, 0.225)),
      box((DX0 + RX - 0.2, 0.08, 0.45), ((-RX + DX0) / 2 + 0.1, -RY + 0.04, 0.225)),
      box((RX - DX1 - 0.2, 0.08, 0.45), ((DX1 + RX) / 2 - 0.1, -RY + 0.04, 0.225))]
piece("Room_Skirting", "Skirting", sk, style=None)

# window: frame, cross bar, sill, glass, half-down blinds with a few bent slats
WY = RY
fr = [box((WX1 - WX0 + 0.3, 0.5, 0.15), ((WX0 + WX1) / 2, WY, WZ1 + 0.075)),
      box((WX1 - WX0 + 0.3, 0.5, 0.15), ((WX0 + WX1) / 2, WY, WZ0 - 0.075)),
      box((0.15, 0.5, WZ1 - WZ0), (WX0 - 0.075, WY, (WZ0 + WZ1) / 2)),
      box((0.15, 0.5, WZ1 - WZ0), (WX1 + 0.075, WY, (WZ0 + WZ1) / 2)),
      box((0.1, 0.3, WZ1 - WZ0), ((WX0 + WX1) / 2, WY, (WZ0 + WZ1) / 2))]
piece("Window_Frame", "WindowFrame", fr, bevel=0.02, merge=True)
piece("Window_Sill", "WindowFrame", [box((WX1 - WX0 + 0.9, 0.7, 0.12), ((WX0 + WX1) / 2, WY - 0.35, WZ0 - 0.2))], bevel=0.02)
piece("Window_Glass", "Glass", [box((WX1 - WX0, 0.05, WZ1 - WZ0), ((WX0 + WX1) / 2, WY + 0.05, (WZ0 + WZ1) / 2))], style=None)
slats = []
z = WZ1 - 0.15
i = 0
while z > WZ0 + 2.3:      # blinds pulled half way down
    tilt = 0.5 + (0.35 if i in (3, 4) else 0) + rng.uniform(-0.05, 0.05)   # two bent slats (someone peeked)
    slats.append(box((WX1 - WX0 - 0.1, 0.26, 0.012), ((WX0 + WX1) / 2, WY - 0.32, z), rot=(tilt, 0, rng.uniform(-0.01, 0.01))))
    z -= 0.22; i += 1
slats.append(box((WX1 - WX0, 0.18, 0.12), ((WX0 + WX1) / 2, WY - 0.32, WZ1 + 0.05)))   # head rail
piece("Window_Blinds", "Blind", slats, bevel=0.0, style="faceted")

# door (closed) with a handle
piece("Door_Leaf", "DoorWood", [box((DX1 - DX0 - 0.1, 0.15, DZ1 - 0.05), ((DX0 + DX1) / 2, -RY + 0.1, DZ1 / 2))], bevel=0.02)
piece("Door_Handle", "MetalChrome", [cyl(0.07, 0.5, (DX1 - 0.6, -RY + 0.35, 3.6), seg=12, rot=(0, math.pi / 2, 0)),
                                     cyl(0.12, 0.12, (DX1 - 0.6, -RY + 0.22, 3.6), seg=12, rot=(math.pi / 2, 0, 0))], bevel=0.01)

# ===================== DESK =====================
DX = RX - DESK_D / 2 - 0.15        # desk centre x (against the east wall)
piece("Desk_Top", "DeskTop", [box((DESK_D, DESK_W, 0.18), (DX, 0, DESK_H - 0.09))], bevel=0.03)
legs = []
for sx in (-1, 1):
    for sy in (-1, 1):
        legs.append(box((0.14, 0.14, DESK_H - 0.18), (DX + sx * (DESK_D / 2 - 0.15), sy * (DESK_W / 2 - 0.15), (DESK_H - 0.18) / 2)))
legs.append(box((0.08, DESK_W - 0.3, 0.12), (DX + DESK_D / 2 - 0.15, 0, 0.6)))   # back stretcher
piece("Desk_Legs", "MetalDark", legs, bevel=0.015)
# drawer unit (left side), one drawer pulled open a little
dr = [box((DESK_D - 0.3, 1.5, DESK_H - 0.4), (DX + 0.1, -DESK_W / 2 + 1.0, (DESK_H - 0.4) / 2 + 0.05))]
piece("Desk_Drawers", "DeskTop", dr, bevel=0.02)
fronts = [box((0.05, 1.4, 0.75), (DX - DESK_D / 2 + 0.22 - (0.35 if k == 1 else 0), -DESK_W / 2 + 1.0, 0.55 + k * 0.85)) for k in range(3)]
piece("Desk_DrawerFronts", "DeskTop", fronts, bevel=0.012)
piece("Desk_DrawerPulls", "MetalChrome", [box((0.06, 0.5, 0.06), (DX - DESK_D / 2 + 0.17 - (0.35 if k == 1 else 0), -DESK_W / 2 + 1.0, 0.75 + k * 0.85)) for k in range(3)], bevel=0.01)

# ===================== CRT MONITOR (faces -X) =====================
MX, MY, MZ = DX + 0.2, 0.4, DESK_H           # base centre on the desk
CRT_W, CRT_H = 2.5, 2.15
def crt_shell(bm):
    # front face is a rounded box, the back tapers into the tube housing (classic CRT)
    front = DX - 0.85
    pts_f = [(-CRT_W / 2, -CRT_H / 2), (CRT_W / 2, -CRT_H / 2), (CRT_W / 2, CRT_H / 2), (-CRT_W / 2, CRT_H / 2)]
    rings = [(front, 1.0), (front + 0.55, 1.0), (front + 1.6, 0.62), (front + 2.05, 0.52)]
    vs = []
    for x, s in rings:
        ring = [bm.verts.new((x, MY + py * s, MZ + 0.55 + CRT_H / 2 + pz * s - (1 - s) * 0.25)) for py, pz in pts_f]
        vs.append(ring)
    for a, b in zip(vs, vs[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(list(reversed(vs[0]))); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
crt = _new("tmp", crt_shell)
# a bezel lip around the screen (a frame proud of the front face)
bez = [box((0.12, CRT_W - 0.05, 0.22), (DX - 0.9, MY, MZ + 0.55 + CRT_H - 0.16)),
       box((0.12, CRT_W - 0.05, 0.36), (DX - 0.9, MY, MZ + 0.55 + 0.2)),
       box((0.12, 0.2, CRT_H - 0.3), (DX - 0.9, MY - CRT_W / 2 + 0.12, MZ + 0.55 + CRT_H / 2)),
       box((0.12, 0.2, CRT_H - 0.3), (DX - 0.9, MY + CRT_W / 2 - 0.12, MZ + 0.55 + CRT_H / 2))]
piece("Monitor_Body", "CRTBody", [crt] + bez, bevel=0.03, smooth=35)
# the glass (slightly curved: a shallow dome), named Screen so the SurfaceGui can go on it in Studio
def screen_glass(bm):
    nx, ny = 10, 8
    w, h = CRT_W - 0.42, CRT_H - 0.58
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx * 2 - 1, j / ny * 2 - 1
            bulge = 0.05 * (1 - u * u) * (1 - v * v)
            row.append(bm.verts.new((DX - 0.93 - bulge, MY + u * w / 2, MZ + 0.55 + 0.42 + (v + 1) / 2 * h)))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    # close it into a thin slab so it is watertight
    back = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    bmesh.ops.translate(bm, vec=Vector((0.04, 0, 0)), verts=[e for e in back["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
piece("Monitor_Screen", "ScreenGlass", [_new("tmp", screen_glass)], style="smooth")
stand = [cyl(0.75, 0.1, (DX - 0.05, MY, MZ + 0.05), seg=24), cyl(0.35, 0.5, (DX - 0.05, MY, MZ + 0.3), seg=16, r2=0.5)]
piece("Monitor_Stand", "CRTBody", stand, bevel=0.02)
piece("Monitor_Buttons", "BlackPlastic", [cyl(0.06, 0.05, (DX - 0.97, MY + CRT_W / 2 - 0.4 - k * 0.2, MZ + 0.75), seg=10, rot=(0, math.pi / 2, 0)) for k in range(4)], style=None)
piece("Monitor_PowerLED", "Bulb", [box((0.03, 0.06, 0.03), (DX - 0.97, MY + CRT_W / 2 - 0.25, MZ + 0.62))], style=None)

# ===================== PC TOWER (under the desk, right) =====================
TX, TY = DX + 0.1, DESK_W / 2 - 0.9
piece("PC_Tower", "CRTBody", [box((1.6, 0.8, 1.9), (TX, TY, 0.95 + 0.05))], bevel=0.04)
piece("PC_Front", "BlackPlastic", [box((0.04, 0.6, 0.35), (TX - 0.81, TY, 1.65)), box((0.04, 0.6, 0.15), (TX - 0.81, TY, 1.25))], style=None)
piece("PC_LED", "Bulb", [box((0.03, 0.05, 0.05), (TX - 0.82, TY + 0.2, 0.6))], style=None)

# ===================== KEYBOARD + MOUSE =====================
KX, KY, KZ = DX - 0.95, 0.4, DESK_H
piece("Keyboard_Body", "KeyPlastic", [box((0.7, 2.3, 0.12), (KX, KY, KZ + 0.06), rot=(0, -0.06, 0))], bevel=0.02)
keys = []
for row in range(5):
    for col in range(15):
        if row == 4 and 4 <= col <= 10:
            if col == 4:
                keys.append(box((0.1, 0.95, 0.06), (KX - 0.25 + row * 0.12, KY - 1.05 + 7 * 0.15, KZ + 0.15)))   # space bar
            continue
        keys.append(box((0.1, 0.12, 0.06), (KX - 0.25 + row * 0.12, KY - 1.05 + col * 0.15, KZ + 0.15 + row * 0.007)))
piece("Keyboard_Keys", "KeyPlastic", keys, bevel=0.012, cls="medium")   # hero close-up prop
piece("MousePad", "MousePad", [box((0.9, 1.0, 0.02), (KX + 0.05, KY - 1.9, KZ + 0.01))], bevel=0.008)
def mouse(bm):
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.5)
    bmesh.ops.scale(bm, vec=Vector((0.36, 0.22, 0.12)), verts=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context="VERTS")
    bmesh.ops.holes_fill(bm, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.translate(bm, vec=Vector((KX + 0.05, KY - 1.9, KZ + 0.02)), verts=bm.verts)
piece("Mouse", "KeyPlastic", [_new("tmp", mouse)], style="smooth")
piece("Mouse_Cable", "KeyPlastic", tube([(KX + 0.22, KY - 1.9, KZ + 0.04), (KX + 0.6, KY - 1.6, KZ + 0.03), (DX + 0.6, KY - 1.2, KZ + 0.03)], 0.015, seg=6), style=None)

# ===================== OFFICE CHAIR (pulled out, turned a little) =====================
CX, CY = DX - DESK_D / 2 - 1.3, 0.3
CR = 0.35   # chair yaw (radians), turned toward the camera
def rot_about(o, ang, c):
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation(-Vector(c))
    o.data.transform(M)
    return o
base = []
for k in range(5):
    a = k / 5 * math.tau
    tip = (CX + math.cos(a) * 1.15, CY + math.sin(a) * 1.15)
    base += tube([(CX, CY, 0.38), (tip[0], tip[1], 0.3)], 0.07, seg=8)
    base.append(cyl(0.11, 0.14, (tip[0], tip[1], 0.12), seg=10, rot=(math.pi / 2, 0, a)))   # caster wheel
base.append(cyl(0.12, 1.2, (CX, CY, 0.95), seg=12))   # gas lift
piece("Chair_Base", "MetalDark", base, bevel=0.0, style="smooth")
seat = box((1.7, 1.7, 0.32), (CX, CY, SEAT_H - 0.16))
back = box((0.26, 1.6, 2.2), (CX - 0.85, CY, SEAT_H + 1.25), rot=(0, -0.12, 0))
for o in (seat, back):
    rot_about(o, CR, (CX, CY, 0))
piece("Chair_Cushions", "ChairFabric", [seat, back], bevel=0.12, smooth=40)
arms = []
for s in (-1, 1):
    arms += tube([(CX - 0.4, CY + s * 0.82, SEAT_H - 0.1), (CX - 0.4, CY + s * 0.85, SEAT_H + 0.65), (CX + 0.35, CY + s * 0.85, SEAT_H + 0.65)], 0.06, seg=8)
arms.append(box((0.2, 0.2, 0.5), (CX - 0.55, CY, SEAT_H + 0.05)))   # back support post
for o in arms:
    rot_about(o, CR, (CX, CY, 0))
piece("Chair_Frame", "MetalDark", arms, bevel=0.0, style="smooth")

# ===================== BED (north-west corner, unmade) =====================
BX0, BX1, BY0, BY1 = -RX + 0.1, -RX + 4.6, RY - 8.0, RY - 0.1
bedframe = [box((BX1 - BX0, BY1 - BY0, 0.55), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 0.45)),
            box((BX1 - BX0, 0.3, 2.6), ((BX0 + BX1) / 2, BY1 - 0.15, 1.3))]   # headboard
for sx in (BX0 + 0.2, BX1 - 0.2):
    for sy in (BY0 + 0.2, BY1 - 0.2):
        bedframe.append(box((0.3, 0.3, 0.4), (sx, sy, 0.2)))
piece("Bed_Frame", "BedWood", bedframe, bevel=0.03)
piece("Bed_Mattress", "Mattress", [box((BX1 - BX0 - 0.2, BY1 - BY0 - 0.5, 0.75), ((BX0 + BX1) / 2, (BY0 + BY1) / 2 - 0.1, 1.1))], bevel=0.15, smooth=40)
def duvet(bm):
    # a thick sheet over the mattress, kicked back and bunched: lumpy noise + a fold toward the foot of the bed
    nx, ny = 22, 30
    w, d = BX1 - BX0 + 0.3, (BY1 - BY0) * 0.78
    top = 1.5
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x = BX0 - 0.15 + u * w
            y = BY0 - 0.1 + v * d
            edge = min(u, 1 - u)
            drape = max(0, 0.12 - edge) / 0.12        # hangs over the sides
            z = top - drape * 1.0
            # bunching: big soft lumps, strongest at the foot (v small) where it was kicked down
            n = noise.noise(Vector((x * 0.55, y * 0.55, 3.0)))
            z += 0.35 * n * (1.3 - v) + 0.5 * math.exp(-((v - 0.18) / 0.12) ** 2) * (1 - drape)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    sol = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    bmesh.ops.translate(bm, vec=Vector((0, 0, -0.18)), verts=[e for e in sol["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
piece("Bed_Duvet", "Duvet", [_new("tmp", duvet)], style="smooth", smooth=50)
def pillow(cx, cy, cz, sx, sy, sz, tilt):
    def fn(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=4, use_grid_fill=True)
        for v in bm.verts:   # round it into a pillow: squash the corners, puff the middle
            p = v.co
            p.z *= (1 - 0.55 * (abs(p.x) * 2) ** 2) * (1 - 0.35 * (abs(p.y) * 2) ** 2)
        bmesh.ops.scale(bm, vec=Vector((sx, sy, sz)), verts=bm.verts)
        bmesh.ops.rotate(bm, cent=Vector(), matrix=Matrix.Rotation(tilt, 3, "Z") @ Matrix.Rotation(0.25, 3, "X"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector((cx, cy, cz)), verts=bm.verts)
    return _new("tmp", fn)
piece("Bed_Pillows", "Pillow", [pillow((BX0 + BX1) / 2 - 0.7, BY1 - 1.0, 1.75, 1.9, 1.0, 0.5, 0.15),
                                pillow((BX0 + BX1) / 2 + 1.0, BY1 - 1.2, 1.7, 1.7, 0.9, 0.45, -0.3)], style="smooth", smooth=60)

# ===================== CLOTHES RACK (north-east, by the window) =====================
RKX0, RKX1, RKY = 5.8, 8.6, RY - 0.8
rack = tube([(RKX0, RKY, 0.0), (RKX0, RKY, 6.2), (RKX1, RKY, 6.2), (RKX1, RKY, 0.0)], 0.06, seg=8)
rack += tube([(RKX0, RKY - 0.6, 0.05), (RKX0, RKY + 0.6, 0.05)], 0.06, seg=8) + tube([(RKX1, RKY - 0.6, 0.05), (RKX1, RKY + 0.6, 0.05)], 0.06, seg=8)
piece("Rack_Frame", "MetalChrome", rack, style="smooth")
def garment(cx, length, width, kind):
    """A hanging shirt / hoodie / jeans as a thick cloth outline (front view in XZ), slight random sway."""
    def fn(bm):
        top = 6.0
        if kind == "jeans":
            outline = [(-width / 2, 0), (width / 2, 0), (width / 2, -length), (0.08, -length), (0, -0.9), (-0.08, -length), (-width / 2, -length)]
        else:
            sh = width / 2
            outline = [(-0.25, 0.05), (0.25, 0.05), (sh, -0.25), (sh + 0.45, -1.1), (sh + 0.2, -1.2), (sh - 0.05, -0.7),
                       (sh - 0.05, -length), (-sh + 0.05, -length), (-sh + 0.05, -0.7), (-sh - 0.2, -1.2), (-sh - 0.45, -1.1), (-sh, -0.25)]
        vs = [bm.verts.new((px, 0, top + pz)) for px, pz in outline]
        f = bm.faces.new(vs)
        ex = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=Vector((0, 0.18, 0)), verts=[e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)])
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # garments face along the rack: turn 90 degrees, sway a little
        bmesh.ops.rotate(bm, cent=Vector((0, 0, top)), matrix=Matrix.Rotation(math.pi / 2 + rng.uniform(-0.25, 0.25), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.04, 0.04), 3, "X"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector((cx, RKY, 0)), verts=bm.verts)
    return _new("tmp", fn)
hangers = []
for k, (kind, key, length, width) in enumerate([("shirt", "ShirtRed", 2.6, 1.5), ("shirt", "ShirtGrey", 2.8, 1.6),
                                               ("shirt", "ShirtBlack", 3.0, 1.7), ("jeans", "Jeans", 3.2, 1.0),
                                               ("shirt", "ShirtCream", 2.5, 1.4), ("shirt", "ShirtBlack", 2.7, 1.5)]):
    gx = RKX0 + 0.35 + k * 0.42
    piece(f"Rack_Garment{k + 1}", key, [garment(gx, length, width, kind)], style="smooth", smooth=50)
    hangers += tube([(gx, RKY, 6.2), (gx, RKY, 6.05), (gx - 0.0, RKY - 0.6, 5.95), (gx, RKY + 0.6, 5.95), (gx, RKY, 6.05)], 0.02, seg=6)
piece("Rack_Hangers", "MetalChrome", hangers, style=None)

# ===================== DESK CLUTTER =====================
DZ = DESK_H
clutter_paper = []
# a pile of bills and rejection letters by the keyboard, a few fanned out
for k in range(7):
    a = rng.uniform(-0.5, 0.5)
    clutter_paper.append(box((0.85, 1.1, 0.008), (DX - 0.6 + rng.uniform(-0.15, 0.15), -2.0 + rng.uniform(-0.25, 0.3), DZ + 0.004 + k * 0.009), rot=(0, 0, a)))
# two loose letters near the monitor and one on the floor
clutter_paper.append(box((0.85, 1.1, 0.008), (DX + 0.4, 1.9, DZ + 0.004), rot=(0, 0, 0.3)))
clutter_paper.append(box((0.85, 1.1, 0.008), (DX - 2.6, -1.6, 0.004), rot=(0, 0, 1.1)))
clutter_paper.append(box((0.85, 1.1, 0.008), (DX - 3.4, -0.6, 0.004), rot=(0, 0, -0.4)))
piece("Clutter_Papers", "Paper", clutter_paper, style=None)
# instant-noodle cup (foam), lid half peeled, a fork stuck in it
piece("Clutter_NoodleCup", "CupFoam", [cyl(0.2, 0.42, (DX - 0.4, 2.3, DZ + 0.21), seg=20, r2=0.27)], style="smooth")
piece("Clutter_NoodleLid", "Paper", [cyl(0.28, 0.01, (DX - 0.4, 2.52, DZ + 0.52), seg=20, rot=(1.2, 0, 0))], style=None)   # peeled back
# mugs and energy-drink cans
def mug(x, y, turn):
    body = cyl(0.2, 0.45, (x, y, DZ + 0.225), seg=18)
    pts = [(x + math.cos(turn) * (0.18 + 0.14 * math.sin(t)), y + math.sin(turn) * (0.18 + 0.14 * math.sin(t)), DZ + 0.225 + 0.15 * math.cos(t))
           for t in [k / 6 * math.pi for k in range(7)]]
    return [body] + tube(pts, 0.03, seg=6)
piece("Clutter_Mug1", "Mug", mug(DX + 0.55, -1.2, 2.4), style="smooth")
piece("Clutter_Mug2", "Mug", mug(DX - 0.2, 2.9, 3.6), style="smooth")
piece("Clutter_CansRed", "CanRed", [cyl(0.14, 0.62, (DX + 0.7, 2.75, DZ + 0.31), seg=16),
                                    cyl(0.14, 0.62, (DX - 3.1, 1.4, 0.14), seg=16, rot=(math.pi / 2, 0, 0.7))], style="smooth")   # one on the floor
piece("Clutter_CansBlue", "CanBlue", [cyl(0.14, 0.62, (DX + 0.6, -2.7, DZ + 0.31), seg=16)], style="smooth")
# pen cup with pens
piece("Clutter_PenCup", "BlackPlastic", [cyl(0.2, 0.55, (DX + 0.75, -0.8, DZ + 0.275), seg=16)], style="smooth")
piece("Clutter_Pens", "KeyPlastic", [cyl(0.025, 0.75, (DX + 0.75 + rng.uniform(-0.06, 0.06), -0.8 + rng.uniform(-0.06, 0.06), DZ + 0.65), seg=6, rot=(rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0)) for _ in range(4)], style=None)
# desk lamp (switched off: the monitor is the only light)
lamp = [cyl(0.35, 0.08, (DX + 0.7, 1.4, DZ + 0.04), seg=20)] + tube([(DX + 0.7, 1.4, DZ + 0.08), (DX + 0.6, 1.3, DZ + 1.5), (DX - 0.1, 1.1, DZ + 2.0)], 0.035, seg=8)
lamp.append(cyl(0.3, 0.45, (DX - 0.2, 1.05, DZ + 1.85), seg=16, r2=0.1, rot=(0, 2.2, 0)))
piece("Clutter_DeskLamp", "LampShade", lamp, style="smooth")
# cardboard box of stuff on the floor by the bed
piece("Clutter_Box", "Cardboard", [box((1.6, 1.2, 1.0), (-3.6, 3.8, 0.5), rot=(0, 0, 0.2))], bevel=0.02)

# ===================== desk group re-layout =====================
# Built facing -X against the east wall; turned -90 degrees so the monitor faces NORTH and the desk's back is
# 2.6 studs off the south wall. That gap is where the reference camera stands: behind the monitor, facing him,
# with the window and clothes rack behind him and the bed on the left (like the reference picture).
DESK_TARGET = Vector((1.5, -RY + DESK_D / 2 + 2.6, 0))
M_DESK = Matrix.Translation(DESK_TARGET) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Translation(-Vector((DX, 0, 0)))
GROUP = ("Desk_", "Monitor_", "PC_", "Keyboard_", "Mouse", "Chair_", "Clutter_")
for name in PIECES:
    if name.startswith(GROUP) and name != "Clutter_Box":
        bpy.data.objects[name].data.transform(M_DESK)
def desk_pt(p):
    return M_DESK @ Vector(p)
bpy.context.view_layer.update()

# ===================== gate + report =====================
report = {}
fails_total = 0
for name, key in PIECES.items():
    ob = bpy.data.objects[name]
    ok, fails, r = lf.gate(ob, CLASS.get(name, "medium" if name.startswith(("Room", "Bed_Duvet")) else "small"), surface_checks=False)
    report[name] = {"tris": r["tris"], "ok": ok, "fails": fails, "surface": key}
    fails_total += 0 if ok else 1
tris = sum(v["tris"] for v in report.values())
print(f"PIECES {len(PIECES)}  TRIS {tris}  GATE FAILS {fails_total}")
for n, v in report.items():
    if not v["ok"]:
        print("  FAIL", n, v["fails"])
json.dump(report, open(os.path.join(OUT, "bedroom_report.json"), "w"), indent=1)
json.dump({n: {"Material": SURF[k][0], "Color": SURF[k][1]} for n, k in PIECES.items()},
          open(os.path.join(OUT, "bedroom_materials.json"), "w"), indent=1)

# ===================== export (one GLB, one mesh per piece) =====================
bpy.ops.object.select_all(action="DESELECT")
for name in PIECES:
    bpy.data.objects[name].select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["Room_Floor"]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Bedroom.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_normals=True, export_draco_mesh_compression_enable=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Bedroom.blend"))

# ===================== preview renders: lit like the reference =====================
if RENDER:
    world = bpy.data.worlds.new("Night"); scene.world = world
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.002, 0.003, 0.005, 1)
    # monitor glow: an emissive plane just in front of the screen + a soft area light
    glow = bpy.data.materials.new("ScreenGlow")
    glow.use_nodes = True
    em = glow.node_tree.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.55, 0.7, 1.0, 1); em.inputs[1].default_value = 1.6
    glow.node_tree.links.new(em.outputs[0], glow.node_tree.nodes["Material Output"].inputs[0])
    sb = box((0.005, CRT_W - 0.45, CRT_H - 0.62), (DX - 0.99, MY, MZ + 0.55 + 0.42 + (CRT_H - 0.58) / 2))
    SET.objects.unlink(sb); STAGE.objects.link(sb); sb.data.materials.append(glow)
    sb.data.transform(M_DESK)
    def area(name, loc, rot, size, energy, color):
        ld = bpy.data.lights.new(name, "AREA"); ld.size = size; ld.energy = energy; ld.color = color
        lo = bpy.data.objects.new(name, ld); lo.location = loc; lo.rotation_euler = rot; STAGE.objects.link(lo)
    ml = desk_pt((DX - 1.2, MY, MZ + 1.6))
    area("MonitorLight", tuple(ml), (math.radians(-90), 0, 0), 1.8, 70, (0.6, 0.75, 1.0))   # faces north (+Y)
    # neon outside the window: pink and cyan, through the blinds
    area("NeonPink", ((WX0 + WX1) / 2 - 1, RY + 3, 6.5), (math.radians(80), 0, math.pi), 2.5, 700, (1.0, 0.25, 0.45))
    area("NeonCyan", ((WX0 + WX1) / 2 + 1.5, RY + 3, 7.5), (math.radians(80), 0, math.pi), 2.0, 350, (0.3, 0.8, 1.0))
    area("CityFill", (0, RY + 6, 9), (math.radians(70), 0, math.pi), 8, 120, (0.4, 0.5, 0.8))
    cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d); STAGE.objects.link(cam); scene.camera = cam
    scene.render.engine = "CYCLES"; scene.cycles.samples = 96; scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.view_settings.view_transform = "AgX"; scene.view_settings.exposure = 1.0
    def shot(fn, loc, target, lens):
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = lens
        scene.render.filepath = os.path.join(OUT, fn)
        bpy.ops.render.render(write_still=True)
        print("rendered", fn)
    scr = desk_pt((DX - 0.95, MY, MZ + 1.6))           # screen centre after the re-layout
    shot("render_reference.png", (4.6, -RY + 0.8, 6.3), (0.6, 4.0, 3.2), 24)   # behind-right of the monitor, facing his chair
    shot("render_room.png", (-7.8, -6.3, 7.0), (2.0, 2.5, 2.5), 18)            # set review: the whole room
    shot("render_desk.png", tuple(scr + Vector((1.8, 4.2, 0.9))), tuple(scr - Vector((0, 0, 0.6))), 32)   # over the chair
    shot("render_screen.png", tuple(scr + Vector((0.9, 3.6, 0.3))), tuple(scr), 30)   # monitor close-up with the bezel
