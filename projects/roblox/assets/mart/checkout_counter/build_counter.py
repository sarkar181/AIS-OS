# Night Shift - gas station checkout counter generator.
# Run: blender -b -P build_counter.py
# Blender is Z up. Exporters convert to Y up. 1 unit = 1 m.
# Customer side = -Y (Blender front view). Cashier side = +Y.
# Customer enters at +X (belt) and leaves toward -X (bagging).

import bpy, bmesh, json, math, os
from mathutils import Matrix, Vector

OUT = os.path.dirname(os.path.abspath(__file__))
RENDER = os.environ.get("COUNTER_RENDER", "1") == "1"

# ---------- scene reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

export_col = bpy.data.collections.new("Checkout_Counter")
scene.collection.children.link(export_col)
stage_col = bpy.data.collections.new("Render_Stage")
scene.collection.children.link(stage_col)

# ---------- materials (simple PBR colors) ----------
def hexrgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1.0]

MATS = {}
MATSPEC = {}
def mat(name, color, rough=0.6, metal=0.0, alpha=1.0, emit=None):
    MATSPEC[name] = {"n": name, "c": color, "r": rough, "mt": metal, "a": alpha, "e": emit}
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = hexrgb(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        for attr, val in (("surface_render_method", 'BLENDED'), ("blend_method", 'BLEND')):
            try: setattr(m, attr, val)
            except Exception: pass
    if emit:
        b.inputs["Emission Color"].default_value = hexrgb(emit)
        b.inputs["Emission Strength"].default_value = 1.5
    m.diffuse_color = hexrgb(color)[:3] + [alpha]
    MATS[name] = m
    return m

mat("Laminate_Speckle", "#7f796d", 0.55)
mat("Panel_OffWhite", "#d6cfbf", 0.7)
mat("Wood_Laminate", "#86643f", 0.65)
mat("Metal_Trim", "#a9abad", 0.35, 1.0)
mat("Kick_Scuffed", "#3b3733", 0.85)
mat("Plastic_Black", "#1c1c1d", 0.45)
mat("Plastic_Beige", "#c9c1ad", 0.5)
mat("Screen_Glass", "#0e1714", 0.15, emit="#0b2a1c")
mat("Display_VFD", "#0a1a14", 0.2, emit="#1f6b4a")
mat("Scanner_Glass", "#16221c", 0.08)
mat("Scanner_Red", "#2a0806", 0.1, emit="#7a120a")
mat("Rubber_Belt", "#202021", 0.9)
mat("Plexi_Clear", "#dfe9ec", 0.05, alpha=0.18)
mat("Bag_White", "#ebe8e1", 0.6)
mat("Cardboard", "#a57d50", 0.85)
mat("Paper_White", "#f1efe8", 0.8)
mat("Gum_Red", "#b3262a", 0.4)
mat("Gum_Green", "#2f8a4e", 0.4)
mat("Gum_Blue", "#2e5fa8", 0.4)
mat("Lighter_Yellow", "#e0b52a", 0.35)

# ---------- geometry helpers ----------
class Part:
    """Collects boxes/cylinders into one bmesh, one object."""
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _finish(self, geom_verts, faces, m, rot, pivot, drop):
        if rot:
            R = (Matrix.Rotation(math.radians(rot[0]), 4, 'X') @
                 Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @
                 Matrix.Rotation(math.radians(rot[2]), 4, 'Z'))
            bmesh.ops.rotate(self.bm, verts=geom_verts, cent=Vector(pivot), matrix=R)
        idx = self.mi(m)
        kill = []
        for f in faces:
            f.material_index = idx
            f.normal_update()
            n = f.normal
            if ('bottom' in drop and n.z < -0.99) or ('top' in drop and n.z > 0.99) \
               or ('-y' in drop and n.y < -0.99) or ('+y' in drop and n.y > 0.99):
                kill.append(f)
        if kill:
            bmesh.ops.delete(self.bm, geom=kill, context='FACES_ONLY')

    def box(self, size, center, m, rot=None, pivot=None, drop=(), taper_top=None):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = r['verts']
        for v in vs:
            v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
            if taper_top and v.co.z > 0:
                v.co.x *= taper_top[0]; v.co.y *= taper_top[1]
            v.co += Vector(center)
        faces = list({f for v in vs for f in v.link_faces})
        self._finish(vs, faces, m, rot, pivot or center, drop)

    def cyl(self, r, h, center, m, seg=8, axis='Z', drop=()):
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg,
                                    radius1=r, radius2=r, depth=h)
        vs = res['verts']
        rot = None
        if axis == 'X': rot = Matrix.Rotation(math.radians(90), 4, 'Y')
        if axis == 'Y': rot = Matrix.Rotation(math.radians(90), 4, 'X')
        for v in vs:
            if rot: v.co = rot @ v.co
            v.co += Vector(center)
        faces = list({f for v in vs for f in v.link_faces})
        self._finish(vs, faces, m, None, center, drop)

    def profile(self, pts_xz, y0, thick, m):
        """Flat outline in XZ plane, extruded along +Y. Used for the shield."""
        vs = [self.bm.verts.new((x, y0, z)) for x, z in pts_xz]
        f = self.bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(self.bm, geom=[f])
        nv = [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(self.bm, verts=nv, vec=(0, thick, 0))
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        bmesh.ops.triangulate(self.bm, faces=[x for x in self.bm.faces if len(x.verts) > 4],
                              quad_method='BEAUTY', ngon_method='EAR_CLIP')
        idx = self.mi(m)
        for x in self.bm.faces:
            x.material_index = idx

    def build(self, bevel=0.0):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(MATS[m])
        ob = bpy.data.objects.new(self.name, me)
        export_col.objects.link(ob)
        if bevel > 0:
            mod = ob.modifiers.new("bev", 'BEVEL')
            mod.width = bevel
            mod.segments = 1
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(60)
            mod.harden_normals = False
            bake_modifiers(ob)
            me = ob.data
        # origin at bottom-centre of this part (handy pivots in Studio)
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
        piv = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
        me.transform(Matrix.Translation(-piv))
        ob.location = piv
        for p in me.polygons:
            p.use_smooth = False
        return ob

def bake_modifiers(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    new = bpy.data.meshes.new_from_object(ev)
    old = ob.data
    ob.modifiers.clear()
    ob.data = new
    bpy.data.meshes.remove(old)
    new.name = ob.name

# ---------- dimensions ----------
L, D, H = 3.2, 0.75, 1.0
HX, HY = L / 2, D / 2
TOP_T = 0.04            # worktop slab thickness
UNDER = H - TOP_T       # 0.96, underside of worktop
SCAN_X, SCAN_Y = 0.25, 0.02
SCAN_W, SCAN_D = 0.36, 0.31

# ---------- Counter_Body ----------
p = Part("Counter_Body")
# customer front panel + scuffed kick plate
p.box((L, 0.02, UNDER - 0.10), (0, -HY + 0.01, 0.10 + (UNDER - 0.10) / 2), "Panel_OffWhite")
p.box((L - 0.04, 0.02, 0.10), (0, -HY + 0.02, 0.05), "Kick_Scuffed", drop=('bottom',))
p.box((L, 0.012, 0.016), (0, -HY - 0.004, 0.105), "Metal_Trim")
# panel seams on the customer face
for sx in (-0.8, 0.0, 0.8):
    p.box((0.006, 0.004, UNDER - 0.13), (sx, -HY - 0.001, 0.11 + (UNDER - 0.13) / 2), "Kick_Scuffed")
# end panels
for s in (-1, 1):
    p.box((0.025, D, UNDER), (s * (HX - 0.0125), 0, UNDER / 2), "Panel_OffWhite", drop=('bottom',))
    p.box((0.03, 0.03, UNDER), (s * (HX - 0.005), -HY + 0.005, UNDER / 2), "Metal_Trim", drop=('bottom',))
# cashier-side recessed toe kick, shelves, dividers
IN_L = L - 0.05
p.box((IN_L, 0.02, 0.08), (0, HY - 0.05, 0.04), "Kick_Scuffed", drop=('bottom',))
p.box((IN_L, D - 0.06, 0.02), (0, -0.005, 0.09), "Wood_Laminate")
p.box((IN_L, D - 0.06, 0.02), (0, -0.005, 0.48), "Wood_Laminate")
for dx in (-0.62, 0.55):
    p.box((0.02, D - 0.06, 0.37), (dx, -0.005, 0.285), "Wood_Laminate")
    p.box((0.02, D - 0.06, 0.37), (dx, -0.005, 0.675), "Wood_Laminate")
# cashier apron under the worktop, gap left for the cash drawer
p.box((-0.58 + HX - 0.025, 0.03, 0.06), ((-HX + 0.025 - 0.58) / 2, HY - 0.015, UNDER - 0.03), "Panel_OffWhite", drop=('top',))
p.box((HX - 0.025 + 0.12, 0.03, 0.06), ((HX - 0.025 - 0.12) / 2, HY - 0.015, UNDER - 0.03), "Panel_OffWhite", drop=('top',))
body = p.build(bevel=0.003)

# ---------- Worktop (with scanner cutout) ----------
p = Part("Worktop")
# slab with a clean rectangular hole: top frame of 4 quads, extruded down
bm = p.bm
o = [bm.verts.new(c) for c in ((-HX, -HY, H), (HX, -HY, H), (HX, HY, H), (-HX, HY, H))]
ix0, ix1 = SCAN_X - SCAN_W / 2, SCAN_X + SCAN_W / 2
iy0, iy1 = SCAN_Y - SCAN_D / 2, SCAN_Y + SCAN_D / 2
i = [bm.verts.new(c) for c in ((ix0, iy0, H), (ix1, iy0, H), (ix1, iy1, H), (ix0, iy1, H))]
top = [bm.faces.new((o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k])) for k in range(4)]
ext = bmesh.ops.extrude_face_region(bm, geom=top)
bmesh.ops.translate(bm, verts=[e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, -TOP_T))
for f in bm.faces:
    f.material_index = p.mi("Laminate_Speckle")
for s in (-1, 1):
    p.box((L + 0.024, 0.012, TOP_T + 0.006), (0, s * (HY + 0.006), H - TOP_T / 2 + 0.001), "Metal_Trim")
    p.box((0.012, D, TOP_T + 0.006), (s * (HX + 0.006), 0, H - TOP_T / 2 + 0.001), "Metal_Trim")
wt = p.build()

# ---------- Scanner_Flat (flush with worktop) ----------
p = Part("Scanner_Flat")
p.box((SCAN_W - 0.004, SCAN_D - 0.004, 0.13), (SCAN_X, SCAN_Y, H - 0.005 - 0.065), "Plastic_Black")
p.box((0.30, 0.22, 0.004), (SCAN_X, SCAN_Y, H - 0.002), "Scanner_Glass", drop=('bottom',))
p.build()

# ---------- Scanner_Tower (customer edge, window faces cashier) ----------
TY = -HY + 0.075
p = Part("Scanner_Tower")
p.box((0.30, 0.11, 0.02), (SCAN_X, TY, H + 0.01), "Plastic_Black", drop=('bottom',))
p.box((0.27, 0.08, 0.21), (SCAN_X, TY, H + 0.02 + 0.105), "Plastic_Black", drop=('bottom',))
p.box((0.20, 0.006, 0.12), (SCAN_X, TY + 0.043, H + 0.13), "Scanner_Red", drop=('-y',))
p.build(bevel=0.006)

# ---------- Belt_or_Mat (right end, 0.9 m) ----------
BX0, BX1 = 0.65, 1.55
BC = (BX0 + BX1) / 2
p = Part("Belt_or_Mat")
p.box((0.88, 0.42, 0.012), (BC, -0.10, H + 0.006), "Rubber_Belt", drop=('bottom',))
for yy in (-0.32, 0.12):
    p.box((0.90, 0.02, 0.03), (BC, yy, H + 0.015), "Metal_Trim", drop=('bottom',))
for xx in (BX0 + 0.012, BX1 - 0.012):
    p.cyl(0.012, 0.42, (xx, -0.10, H + 0.012), "Metal_Trim", seg=8, axis='Y')
# order divider bar resting on the belt
p.box((0.035, 0.30, 0.03), (BC + 0.15, -0.10, H + 0.027), "Plastic_Black", rot=(0, 0, 0))
p.build()

# ---------- POS_Monitor (screen faces cashier, +Y) ----------
MX, MY = -0.35, 0.10
p = Part("POS_Monitor")
p.box((0.22, 0.17, 0.016), (MX, MY, H + 0.008), "Plastic_Black", drop=('bottom',))
p.box((0.05, 0.035, 0.20), (MX, MY - 0.04, H + 0.11), "Plastic_Black")
tilt = 8
pv = (MX, MY - 0.02, H + 0.17)
p.box((0.40, 0.05, 0.31), (MX, MY - 0.02, H + 0.31), "Plastic_Black", rot=(tilt, 0, 0), pivot=pv)
p.box((0.26, 0.05, 0.19), (MX, MY - 0.07, H + 0.31), "Plastic_Black", rot=(tilt, 0, 0), pivot=pv, drop=('+y',))
p.box((0.35, 0.004, 0.26), (MX, MY + 0.006, H + 0.315), "Screen_Glass", rot=(tilt, 0, 0), pivot=pv, drop=('-y',))
p.build(bevel=0.004)

# ---------- Keyboard ----------
KX, KY = -0.35, 0.275
p = Part("Keyboard")
kt = -5   # back edge (toward -Y) higher
kp = (KX, KY, H)
p.box((0.44, 0.15, 0.022), (KX, KY, H + 0.011), "Plastic_Beige", rot=(kt, 0, 0), pivot=kp)
for r in range(4):
    for c in range(14):
        p.box((0.022, 0.022, 0.01), (KX - 0.195 + c * 0.03, KY - 0.045 + r * 0.03, H + 0.026),
              "Plastic_Beige", rot=(kt, 0, 0), pivot=kp, drop=('bottom',))
p.box((0.16, 0.022, 0.01), (KX - 0.03, KY + 0.075 - 0.0, H + 0.026), "Plastic_Beige", rot=(kt, 0, 0), pivot=kp, drop=('bottom',))
p.build()

# ---------- Receipt_Printer (near scanner, cashier side) ----------
PX, PY = 0.60, 0.26
p = Part("Receipt_Printer")
p.box((0.15, 0.20, 0.11), (PX, PY, H + 0.055), "Plastic_Black", drop=('bottom',))
p.box((0.14, 0.12, 0.025), (PX, PY - 0.03, H + 0.1225), "Plastic_Black", drop=('bottom',))
p.box((0.09, 0.012, 0.002), (PX, PY + 0.035, H + 0.111), "Kick_Scuffed")
p.box((0.08, 0.003, 0.05), (PX, PY + 0.035, H + 0.136), "Paper_White", rot=(-20, 0, 0), pivot=(PX, PY + 0.035, H + 0.111))
p.build(bevel=0.004)

# ---------- Cash_Drawer (under worktop, cashier side) ----------
CX = -0.35
p = Part("Cash_Drawer")
p.box((0.46, 0.44, 0.13), (CX, HY - 0.24, UNDER - 0.065), "Plastic_Black", drop=('top',))
p.box((0.44, 0.02, 0.11), (CX, HY - 0.01, UNDER - 0.068), "Plastic_Black")
p.box((0.18, 0.012, 0.012), (CX, HY + 0.005, UNDER - 0.10), "Metal_Trim")
p.cyl(0.008, 0.01, (CX + 0.17, HY + 0.004, UNDER - 0.04), "Metal_Trim", seg=8, axis='Y')
p.build(bevel=0.003)

# ---------- Plexi_Shield (customer side of POS, slot at the terminal) ----------
SX0, SX1, SY = -1.00, 0.00, -0.17
SLOT_C, SLOT_W, SLOT_H = -0.35, 0.35, 0.12
p = Part("Plexi_Shield")
p.profile([(SX0, H), (SLOT_C - SLOT_W / 2, H), (SLOT_C - SLOT_W / 2, H + SLOT_H),
           (SLOT_C + SLOT_W / 2, H + SLOT_H), (SLOT_C + SLOT_W / 2, H), (SX1, H),
           (SX1, H + 0.60), (SX0, H + 0.60)][::-1], SY - 0.004, 0.008, "Plexi_Clear")
for fx in (SX0 + 0.03, SX1 - 0.03, SLOT_C - SLOT_W / 2 - 0.03, SLOT_C + SLOT_W / 2 + 0.03):
    p.box((0.03, 0.10, 0.025), (fx, SY, H + 0.0125), "Metal_Trim", drop=('bottom',))
p.build()

# ---------- Card_Terminal (tilted toward customer, -Y) ----------
TX, TYc = SLOT_C, -0.29
p = Part("Card_Terminal")
p.cyl(0.05, 0.012, (TX, TYc, H + 0.006), "Plastic_Black", seg=10, drop=('bottom',))
p.cyl(0.012, 0.10, (TX, TYc, H + 0.06), "Metal_Trim", seg=8)
hp = (TX, TYc, H + 0.11)
ht = -28   # top leans back toward the cashier, face points up at the customer
p.box((0.09, 0.035, 0.17), (TX, TYc, H + 0.11 + 0.06), "Plastic_Black", rot=(ht, 0, 0), pivot=hp)
p.box((0.07, 0.004, 0.045), (TX, TYc - 0.0185, H + 0.11 + 0.11), "Display_VFD", rot=(ht, 0, 0), pivot=hp, drop=('+y',))
for r in range(4):
    for c in range(3):
        p.box((0.018, 0.006, 0.013), (TX - 0.022 + c * 0.022, TYc - 0.019, H + 0.11 + 0.065 - r * 0.018),
              "Plastic_Beige", rot=(ht, 0, 0), pivot=hp, drop=('+y',))
p.box((0.06, 0.012, 0.004), (TX, TYc, H + 0.11 + 0.146), "Kick_Scuffed", rot=(ht, 0, 0), pivot=hp)
p.build(bevel=0.003)

# ---------- Customer_Display (pole, faces customer) ----------
DX, DY = -0.08, -0.31
p = Part("Customer_Display")
p.box((0.10, 0.08, 0.01), (DX, DY, H + 0.005), "Plastic_Black", drop=('bottom',))
p.cyl(0.013, 0.30, (DX, DY, H + 0.16), "Metal_Trim", seg=8)
p.box((0.25, 0.05, 0.08), (DX, DY, H + 0.35), "Plastic_Black")
p.box((0.22, 0.004, 0.045), (DX, DY - 0.026, H + 0.35), "Display_VFD", drop=('+y',))
p.build(bevel=0.004)

# ---------- Impulse_Rack (gum + lighters, next to terminal) ----------
IX, IY = -0.78, -0.28
p = Part("Impulse_Rack")
tiers = [(-0.05, 0.03), (0.0, 0.09), (0.05, 0.15)]   # (y offset, shelf height)
p.box((0.30, 0.17, 0.008), (IX, IY, H + 0.004), "Metal_Trim", drop=('bottom',))
for s in (-1, 1):
    p.box((0.008, 0.17, 0.18), (IX + s * 0.146, IY, H + 0.09), "Metal_Trim", drop=('bottom',))
colors = [["Gum_Red", "Gum_Green", "Gum_Blue", "Gum_Red", "Gum_Green"],
          ["Gum_Blue", "Gum_Red", "Gum_Blue", "Gum_Green", "Gum_Red"],
          ["Lighter_Yellow", "Gum_Red", "Lighter_Yellow", "Gum_Blue", "Lighter_Yellow"]]
for t, (oy, hz) in enumerate(tiers):
    p.box((0.284, 0.05, 0.006), (IX, IY + oy, H + hz), "Metal_Trim")
    p.box((0.284, 0.004, 0.02), (IX, IY + oy - 0.025, H + hz + 0.01), "Metal_Trim")
    for k in range(5):
        tall = 0.07 if colors[t][k] == "Lighter_Yellow" else 0.05
        wide = 0.022 if colors[t][k] == "Lighter_Yellow" else 0.045
        p.box((wide, 0.03, tall), (IX - 0.112 + k * 0.056, IY + oy + 0.002, H + hz + 0.003 + tall / 2),
              colors[t][k], drop=('bottom',))
p.build()

# ---------- Bag_Rack (left end, bagging area) ----------
GX, GY = -1.30, -0.02
p = Part("Bag_Rack")
p.box((0.44, 0.24, 0.01), (GX, GY, H + 0.005), "Metal_Trim", drop=('bottom',))
for s in (-1, 1):
    p.cyl(0.008, 0.44, (GX + s * 0.2, GY + 0.08, H + 0.23), "Metal_Trim", seg=8)
    p.cyl(0.005, 0.16, (GX + s * 0.12, GY, H + 0.43), "Metal_Trim", seg=6, axis='Y')
p.cyl(0.008, 0.416, (GX, GY + 0.08, H + 0.45), "Metal_Trim", seg=8, axis='X')
# hanging stack of t-shirt bags, slightly flared at the bottom
p.box((0.30, 0.12, 0.30), (GX, GY - 0.01, H + 0.28), "Bag_White", taper_top=(0.85, 0.7))
p.box((0.30, 0.13, 0.025), (GX, GY - 0.01, H + 0.0225), "Bag_White", drop=('bottom',))
p.build(bevel=0.004)

# ---------- Shelf_Stock (bags and boxes under the cashier side) ----------
p = Part("Shelf_Stock")
SB = 0.10; SM = 0.49
for i, (x, n) in enumerate([(-1.30, 4), (-0.98, 3)]):
    for k in range(n):
        p.box((0.28, 0.22, 0.03), (x + (k % 2) * 0.01, 0.15, SB + 0.015 + k * 0.03), "Bag_White", drop=('bottom',) if k == 0 else ())
p.box((0.36, 0.28, 0.22), (1.05, 0.12, SB + 0.11), "Cardboard", drop=('bottom',))
p.box((0.30, 0.26, 0.16), (1.36, 0.14, SB + 0.08), "Cardboard", drop=('bottom',))
p.box((0.26, 0.22, 0.14), (1.10, 0.13, SM + 0.07), "Cardboard", drop=('bottom',))
p.box((0.18, 0.14, 0.10), (-1.25, 0.16, SM + 0.05), "Cardboard", drop=('bottom',))
for k in range(3):
    p.cyl(0.04, 0.08, (-0.95 + k * 0.09, 0.22, SM + 0.04), "Paper_White", seg=10, drop=('bottom',))
p.box((0.30, 0.24, 0.06), (0.0, 0.15, SB + 0.03), "Bag_White", drop=('bottom',))
p.build()

# ---------- report ----------
report = {"objects": {}, "total_tris": 0}
for ob in export_col.objects:
    me = ob.data
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    dims = [round(d, 3) for d in ob.dimensions]
    report["objects"][ob.name] = {"tris": tris, "dims_m": dims,
                                   "pivot_m": [round(c, 3) for c in ob.location]}
    report["total_tris"] += tris
xs, ys, zs = [], [], []
for ob in export_col.objects:
    for c in ob.bound_box:
        w = ob.matrix_world @ Vector(c)
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
report["overall_bounds_m"] = {"x": [round(min(xs), 3), round(max(xs), 3)],
                              "y": [round(min(ys), 3), round(max(ys), 3)],
                              "z": [round(min(zs), 3), round(max(zs), 3)]}
with open(os.path.join(OUT, "counter_report.json"), "w") as f:
    json.dump(report, f, indent=2)
print(json.dumps(report, indent=2))

# ---------- export (only the counter collection) ----------
bpy.ops.object.select_all(action='DESELECT')
for ob in export_col.objects:
    ob.select_set(True)
bpy.context.view_layer.objects.active = export_col.objects[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Checkout_Counter.fbx"),
                         use_selection=True, apply_unit_scale=True,
                         apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y',
                         object_types={'MESH'}, mesh_smooth_type='FACE', use_mesh_modifiers=True,
                         bake_space_transform=True, path_mode='AUTO')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Checkout_Counter.glb"),
                          export_format='GLB', use_selection=True, export_yup=True,
                          export_apply=True)

# ---------- compact mesh data for the web viewer (Z up, millimetres) ----------
viewer = {"mats": [], "parts": []}
mat_ids = {}
for ob in export_col.objects:
    me = ob.data
    me.calc_loop_triangles()
    groups = {}
    for t in me.loop_triangles:
        groups.setdefault(t.material_index, []).append(t.vertices)
    part = {"name": ob.name, "groups": []}
    for mi, tris in groups.items():
        mname = me.materials[mi].name
        if mname not in mat_ids:
            mat_ids[mname] = len(viewer["mats"])
            viewer["mats"].append(MATSPEC[mname])
        remap, pos, idx = {}, [], []
        for tri in tris:
            for vi in tri:
                if vi not in remap:
                    remap[vi] = len(remap)
                    co = ob.matrix_world @ me.vertices[vi].co
                    pos += [round(co.x * 1000), round(co.y * 1000), round(co.z * 1000)]
                idx.append(remap[vi])
        part["groups"].append({"m": mat_ids[mname], "p": pos, "i": idx})
    viewer["parts"].append(part)
with open(os.path.join(OUT, "Checkout_Counter.viewer.json"), "w") as f:
    json.dump(viewer, f, separators=(",", ":"))

# ---------- render stage (not exported) ----------
if RENDER:
    me = bpy.data.meshes.new("Floor")
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6); bm.to_mesh(me); bm.free()
    floor = bpy.data.objects.new("Floor", me); stage_col.objects.link(floor)
    fm = bpy.data.materials.new("FloorMat"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hexrgb("#5a5750")
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    me.materials.append(fm)

    world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]

    def light(name, kind, loc, energy, color="#ffffff", size=2.0, rot=(0, 0, 0)):
        ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = hexrgb(color)[:3]
        if kind == 'AREA': ld.size = size
        lo = bpy.data.objects.new(name, ld); lo.location = loc; lo.rotation_euler = [math.radians(r) for r in rot]
        stage_col.objects.link(lo); return lo

    cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 40
    cam = bpy.data.objects.new("Cam", cam_d); stage_col.objects.link(cam); scene.camera = cam
    def aim(loc, target=(0, 0, 0.85)):
        cam.location = loc
        d = Vector(target) - Vector(loc)
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: scene.render.engine = eng; break
        except Exception: pass
    scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
    scene.render.image_settings.file_format = 'PNG'
    try: scene.eevee.taa_render_samples = 48
    except Exception: pass
    try: scene.view_settings.view_transform = 'AgX'
    except Exception: pass

    studio = [light("Key", 'AREA', (2.5, -2.5, 3.2), 700, size=3, rot=(40, 0, 45)),
              light("Fill", 'AREA', (-3, 2.5, 2.5), 350, size=3, rot=(55, 0, -135)),
              light("Top", 'AREA', (0, 0, 3.0), 250, size=4)]
    bg.inputs[0].default_value = hexrgb("#8a8a8a"); bg.inputs[1].default_value = 0.6

    shots = [("render_customer.png", (2.7, -3.3, 2.0)),
             ("render_cashier.png", (-2.5, 3.1, 2.1)),
             ("render_top.png", (0.001, -0.6, 5.0))]
    for fn, loc in shots:
        aim(loc, (0, 0, 0.75) if fn != "render_top.png" else (0, 0, 0.9))
        cam_d.lens = 40 if fn != "render_top.png" else 45
        scene.render.filepath = os.path.join(OUT, fn)
        bpy.ops.render.render(write_still=True)

    # 3 AM mood: one cold fluorescent overhead, dark world
    for l in studio: l.hide_render = True
    light("Fluoro", 'AREA', (0.2, 0.9, 2.6), 160, color="#d8f0ff", size=1.4)
    light("Rim", 'AREA', (-2.5, -2.5, 1.6), 25, color="#5b7da8", size=2, rot=(70, 0, -45))
    bg.inputs[0].default_value = hexrgb("#0b0e14"); bg.inputs[1].default_value = 0.3
    aim((1.9, -2.4, 1.45), (-0.1, 0, 0.95)); cam_d.lens = 35
    scene.render.filepath = os.path.join(OUT, "render_3am.png")
    bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Checkout_Counter.blend"))
print("DONE")
