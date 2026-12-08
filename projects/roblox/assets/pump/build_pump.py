# Night Shift - vintage fuel pump (replaces the Toolbox GasPumpPBR under the canopy).
# Run: blender -b -P build_pump.py            (PUMP_RENDER=0 to skip the preview renders)
# Units: 1 Blender unit = 1 stud. Z up, base on z = 0, centred on x/y. Front face = -Y, back face = +Y (double-sided pump).
# Must line up with the gameplay pieces already in Roblox (measured 2026-12-02, pump frame, studs):
#   - PumpDisplay SurfaceGuis on both wide faces at depth +-0.982, window 2.71 wide, 3.38..5.505 above the base
#   - NozzleRoot hangs at x +1.15, 2.9 above the base, just in front of a face
# Outputs: Pump.fbx / Pump.glb (2 meshes: PumpBody, PumpDecals), PumpBody_Color/Roughness/Normal.png, renders.
import bpy, bmesh, math, os, json
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
RENDER = os.environ.get("PUMP_RENDER", "1") == "1"
TEX = 1024

# ---------- dimensions (studs) ----------
W, D = 3.5, 1.84          # body width, depth (faces at +-0.92, the gui plane sits at +-0.982)
BASE_Z = 0.33             # top of the plinth
TOP_Z = 6.375             # top of the body (matches the old cabinet top)
CORNER_R = 0.55           # rounded shoulders
PANEL_T = 0.03            # blue panel thickness -> panel face at +-0.95
WIN_W, WIN_Z0, WIN_Z1 = 2.71, 3.38, 5.505
NOZ_X, NOZ_Z = 1.15, 2.9

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
export_col = bpy.data.collections.new("Pump")
scene.collection.children.link(export_col)
stage_col = bpy.data.collections.new("Stage")
scene.collection.children.link(stage_col)


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1.0]


# ---------- procedural worn-paint material (baked later) ----------
def worn_material(name, paint, under=None, rust=0.45, peel=0.0, rough=0.55, scale=1.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    L.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Metallic"].default_value = metal

    tc = N.new("ShaderNodeTexCoord")
    def noise(s, detail, rough_, stretch=(1, 1, 1)):
        mp = N.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (stretch[0] * scale, stretch[1] * scale, stretch[2] * scale)
        L.new(tc.outputs["Object"], mp.inputs[0])
        nz = N.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = s
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rough_
        L.new(mp.outputs[0], nz.inputs["Vector"])
        return nz
    def ramp(src, a, b):
        r = N.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position = a
        r.color_ramp.elements[1].position = b
        L.new(src, r.inputs[0])
        return r
    def mix(fac, a, b, blend='MIX'):
        mx = N.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = blend
        if isinstance(fac, float):
            mx.inputs[0].default_value = fac
        else:
            L.new(fac, mx.inputs[0])
        for idx, v in ((6, a), (7, b)):
            if isinstance(v, (list, tuple)):
                mx.inputs[idx].default_value = v
            else:
                L.new(v, mx.inputs[idx])
        return mx.outputs[2]

    # crevices: ambient occlusion -> grime
    ao = N.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.35
    grime = ramp(ao.outputs["AO"], 0.35, 0.95)  # dark where occluded

    rust_n = noise(2.2, 12, 0.62)
    rust_mask = ramp(rust_n.outputs["Fac"], 0.62 - rust * 0.25, 0.72 - rust * 0.25)  # wider = softer rust edges
    rust_tone = noise(9.0, 6, 0.5)
    rust_col = mix(rust_tone.outputs["Fac"], srgb("#5a2c14"), srgb("#a2582a"))
    streak = noise(3.0, 4, 0.5, stretch=(9, 9, 0.5))   # vertical drips
    streak_m = ramp(streak.outputs["Fac"], 0.55, 0.75)

    col = paint
    paint_var = noise(5.0, 4, 0.5)
    col = mix(paint_var.outputs["Fac"], [c * 0.82 for c in paint[:3]] + [1], [min(1, c * 1.08) for c in paint[:3]] + [1])
    if under is not None and peel > 0:
        peel_n = noise(1.6, 10, 0.6)
        peel_mask = ramp(peel_n.outputs["Fac"], 0.62 - peel * 0.25, 0.64 - peel * 0.25)
        col = mix(peel_mask.outputs["Color"], col, under)
    col = mix(rust_mask.outputs["Color"], col, rust_col)
    col = mix(streak_m.outputs["Color"], col, mix(0.5, col, srgb("#3a2416"), 'MULTIPLY'))
    col = mix(grime.outputs["Color"], mix(0.75, col, srgb("#1c140e"), 'MULTIPLY'), col)
    L.new(col, bsdf.inputs["Base Color"])

    rgh = N.new("ShaderNodeMapRange")
    rgh.inputs[3].default_value = rough
    rgh.inputs[4].default_value = 0.93
    L.new(rust_mask.outputs["Color"], rgh.inputs[0])
    L.new(rgh.outputs[0], bsdf.inputs["Roughness"])

    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.02
    L.new(rust_n.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m


MAT = {
    "frame": worn_material("M_Frame", srgb("#c4612a"), rust=0.38, rough=0.6, scale=1.0),
    "panel": worn_material("M_Panel", srgb("#2f5f93"), under=srgb("#c4612a"), rust=0.18, peel=0.2, rough=0.5, scale=1.0),
    "metal": worn_material("M_Metal", srgb("#3b3a38"), rust=0.5, rough=0.45, scale=1.4),  # metallic 0: the colour bake would darken metal
    "plinth": worn_material("M_Plinth", srgb("#77756e"), rust=0.15, rough=0.9, scale=0.8),
    "black": worn_material("M_Window", srgb("#08090a"), rust=0.0, rough=0.8),
}


# ---------- geometry helpers ----------
def new_obj(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    export_col.objects.link(ob)
    me.materials.append(mat)
    return ob


def box(name, size, loc, mat, bevel=0.02):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=0.5)
    return new_obj(name, bm, mat)


def rounded_slab(name, width, z0, z1, radius, y0, y1, mat, seg=8):
    """A front-facing outline (flat bottom, rounded top corners) extruded from y0 to y1."""
    pts = [(-width / 2, z0), (width / 2, z0)]
    for i in range(seg + 1):  # right shoulder
        a = i / seg * math.pi / 2
        pts.append((width / 2 - radius + radius * math.cos(a), z1 - radius + radius * math.sin(a)))
    for i in range(seg + 1):  # left shoulder
        a = math.pi / 2 + i / seg * math.pi / 2
        pts.append((-width / 2 + radius + radius * math.cos(a), z1 - radius + radius * math.sin(a)))
    bm = bmesh.new()
    vs = [bm.verts.new((x, y0, z)) for x, z in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    moved = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0, y1 - y0, 0)), verts=moved)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return new_obj(name, bm, mat)


def frame_ring(name, inner_w, inner_h, border, z0, x0, y_face, depth, mat):
    """A rectangular bezel around a window, sitting on a face (y_face), sticking out by depth."""
    parts = []
    ow, oh = inner_w + 2 * border, inner_h + 2 * border
    cz = z0 + inner_h / 2
    sgn = 1 if y_face > 0 else -1
    yc = y_face + sgn * depth / 2
    parts.append(box(name + "_T", (ow, depth, border), (x0, yc, z0 + inner_h + border / 2), mat, 0.012))
    parts.append(box(name + "_B", (ow, depth, border), (x0, yc, z0 - border / 2), mat, 0.012))
    parts.append(box(name + "_L", (border, depth, inner_h), (x0 - inner_w / 2 - border / 2, yc, cz), mat, 0.012))
    parts.append(box(name + "_R", (border, depth, inner_h), (x0 + inner_w / 2 + border / 2, yc, cz), mat, 0.012))
    return parts


def cylinder(name, r, depth, loc, mat, axis='Z', seg=32):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    if axis == 'Y':
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(math.pi / 2, 3, 'X'))
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return new_obj(name, bm, mat)


# ---------- build the body ----------
body_parts = []
# two-step plinth
body_parts.append(box("Plinth1", (4.0, 2.5, 0.17), (0, 0, 0.085), MAT["plinth"], 0.03))
body_parts.append(box("Plinth2", (3.7, 2.2, 0.16), (0, 0, 0.17 + 0.08), MAT["plinth"], 0.03))
# cabinet (orange frame)
body_parts.append(rounded_slab("Cabinet", W, BASE_Z, TOP_Z, CORNER_R, -D / 2, D / 2, MAT["frame"]))
# blue panels on both faces, inset from the frame
PW, PZ0, PZ1, PR = W - 0.36, 0.62, TOP_Z - 0.18, CORNER_R - 0.18
for sgn, tag in ((-1, "Front"), (1, "Back")):
    yf = sgn * D / 2
    body_parts.append(rounded_slab("Panel" + tag, PW, PZ0, PZ1, PR, yf, yf + sgn * PANEL_T, MAT["panel"]))
    # dark window backing (the PumpDisplay gui draws just in front of it)
    yw = sgn * (D / 2 + PANEL_T + 0.002)
    body_parts.append(box("Window" + tag, (WIN_W, 0.004, WIN_Z1 - WIN_Z0), (0, yw, (WIN_Z0 + WIN_Z1) / 2), MAT["black"], 0))
    # chrome-ish bezel sticking out past the gui plane (0.982)
    body_parts += frame_ring("Bezel" + tag, WIN_W, WIN_Z1 - WIN_Z0, 0.11, WIN_Z0, 0, sgn * (D / 2 + PANEL_T), 0.1, MAT["metal"])
    # nozzle holster under where the NozzleRoot hangs
    yh = sgn * (D / 2 + PANEL_T)
    body_parts.append(box("HolsterBack" + tag, (0.44, 0.04, 0.72), (NOZ_X, yh + sgn * 0.02, NOZ_Z - 0.05), MAT["metal"], 0.01))
    body_parts.append(box("HolsterL" + tag, (0.04, 0.3, 0.5), (NOZ_X - 0.2, yh + sgn * 0.15, NOZ_Z - 0.15), MAT["metal"], 0.008))
    body_parts.append(box("HolsterR" + tag, (0.04, 0.3, 0.5), (NOZ_X + 0.2, yh + sgn * 0.15, NOZ_Z - 0.15), MAT["metal"], 0.008))
    body_parts.append(box("HolsterLip" + tag, (0.44, 0.3, 0.05), (NOZ_X, yh + sgn * 0.15, NOZ_Z - 0.42), MAT["metal"], 0.008))
    # little grade-button strip left of the plate
    for i in range(3):
        body_parts.append(box(f"Button{tag}{i}", (0.16, 0.06, 0.16), (-1.15, yh + sgn * 0.03, 2.75 - i * 0.32), MAT["metal"], 0.02))
# globe on top: neck, rim (frame colour) and the faces as decals
body_parts.append(cylinder("GlobeNeck", 0.2, 0.3, (0, 0, TOP_Z + 0.15), MAT["metal"]))
GLOBE_Z, GLOBE_R, GLOBE_D = TOP_Z + 0.3 + 0.78, 0.78, 0.38
body_parts.append(cylinder("GlobeRim", GLOBE_R, GLOBE_D, (0, 0, GLOBE_Z), MAT["frame"], axis='Y', seg=40))

# join everything into one mesh with several materials, then one UV atlas for baking
bpy.ops.object.select_all(action='DESELECT')
for ob in body_parts:
    ob.select_set(True)
bpy.context.view_layer.objects.active = body_parts[2]
bpy.ops.object.join()
body = bpy.context.view_layer.objects.active
body.name = "PumpBody"
body.data.name = "PumpBody"
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.0005)
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.006, scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')
try:
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
except Exception as e:
    print('smooth by angle skipped:', e)

# ---------- decals: sign, plate, globe faces (one mesh, one painted texture) ----------
def quad(bm, x0, x1, z0, z1, y, sgn, uv):
    """A flat quad facing outward from a face; uv = (u0, v0, u1, v1) in 0..1 with v up."""
    u0, v0, u1, v1 = uv
    if sgn < 0:   # front face looks toward -Y: left edge is -X
        vs = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    else:         # back face looks toward +Y: the viewer's left is +X
        vs = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    f = bm.faces.new([bm.verts.new(v) for v in vs])
    lay = bm.loops.layers.uv.verify()
    for loop, uvc in zip(f.loops, uvs):
        loop[lay].uv = uvc
    return f


def disc(bm, cx, cz, r, y, sgn, uc, vc, ur, seg=40):
    lay = bm.loops.layers.uv.verify()
    centre = bm.verts.new((cx, y, cz))
    ring = []
    for i in range(seg):
        a = i / seg * math.tau
        ring.append(bm.verts.new((cx + r * math.cos(a), y, cz + r * math.sin(a))))
    for i in range(seg):
        a, b = ring[i], ring[(i + 1) % seg]
        tri = [centre, b, a] if sgn > 0 else [centre, a, b]  # outward-facing
        f = bm.faces.new(tri)
        for loop in f.loops:
            v = loop.vert.co
            s = 1 if sgn < 0 else -1  # mirror on the back so the text reads correctly
            loop[lay].uv = (uc + s * (v.x - cx) / r * ur, vc + (v.z - cz) / r * ur)


def px(u, v):  # atlas pixels (top-left origin) -> uv
    return u / 1024, 1 - v / 1024


bm = bmesh.new()
for sgn in (-1, 1):
    yf = sgn * (D / 2 + PANEL_T + 0.006)
    # GASOLINE sign above the window
    (u0, v1), (u1, v0) = px(0, 0), px(1024, 180)
    quad(bm, -1.1, 1.1, 5.66, 6.06, yf, sgn, (u0, v0, u1, v1))
    # 87 octane plate below the window, clear of the nozzle (x 0.9..1.4)
    (u0, v1), (u1, v0) = px(0, 240), px(512, 900)
    quad(bm, -0.7, 0.7, 1.2, 3.0, yf, sgn, (u0, v0, u1, v1))
    # globe faces
    uc, vc = px(768, 556)
    disc(bm, 0, GLOBE_Z, GLOBE_R - 0.1, sgn * (GLOBE_D / 2 + 0.004), sgn, uc, vc, 0.25 * (GLOBE_R - 0.1) / (GLOBE_R - 0.1))
decal_mat = bpy.data.materials.new("M_Decals")
decal_mat.use_nodes = True
img = bpy.data.images.load(os.path.join(OUT, "PumpDecals_Color.png"))
tn = decal_mat.node_tree.nodes.new("ShaderNodeTexImage")
tn.image = img
bs = decal_mat.node_tree.nodes["Principled BSDF"]
decal_mat.node_tree.links.new(tn.outputs[0], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.7
decals = new_obj("PumpDecals", bm, decal_mat)

# ---------- bake the body: colour, roughness, normal ----------
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.render.bake.margin = 8
maps = {}
for kind, cs in (("Color", 'sRGB'), ("Roughness", 'Non-Color'), ("Normal", 'Non-Color')):
    im = bpy.data.images.new(f"PumpBody_{kind}", TEX, TEX, alpha=False)
    im.colorspace_settings.name = cs
    maps[kind] = im

def set_bake_target(image):
    for m in body.data.materials:
        nt = m.node_tree
        node = nt.nodes.get("BakeTarget") or nt.nodes.new("ShaderNodeTexImage")
        node.name = "BakeTarget"
        node.image = image
        nt.nodes.active = node

bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.context.view_layer.objects.active = body
for kind, btype, kw in (("Color", 'DIFFUSE', {"pass_filter": {'COLOR'}}), ("Roughness", 'ROUGHNESS', {}), ("Normal", 'NORMAL', {"normal_space": 'TANGENT'})):
    set_bake_target(maps[kind])
    bpy.ops.object.bake(type=btype, **kw)
    maps[kind].filepath_raw = os.path.join(OUT, f"PumpBody_{kind}.png")
    maps[kind].file_format = 'PNG'
    maps[kind].save()
    print("baked", kind)

# swap the body to one simple material that uses the baked maps (what Roblox will see)
baked = bpy.data.materials.new("M_PumpBody")
baked.use_nodes = True
nt = baked.node_tree
bs = nt.nodes["Principled BSDF"]
def tex(kind):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = maps[kind]
    return n
nt.links.new(tex("Color").outputs[0], bs.inputs["Base Color"])
nt.links.new(tex("Roughness").outputs[0], bs.inputs["Roughness"])
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(tex("Normal").outputs[0], nm.inputs["Color"])
nt.links.new(nm.outputs[0], bs.inputs["Normal"])
body.data.materials.clear()
body.data.materials.append(baked)

# ---------- report ----------
def stats(ob):
    me = ob.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    xs = [v.co for v in me.vertices]
    return {"tris": tris, "min": [round(min(c[i] for c in xs), 3) for i in range(3)], "max": [round(max(c[i] for c in xs), 3) for i in range(3)]}
report = {"PumpBody": stats(body), "PumpDecals": stats(decals)}
json.dump(report, open(os.path.join(OUT, "pump_report.json"), "w"), indent=1)
print(json.dumps(report))

# ---------- export ----------
bpy.ops.object.select_all(action='DESELECT')
for ob in (body, decals):
    ob.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Pump.fbx"), use_selection=True, apply_unit_scale=True,
                         axis_forward='-Z', axis_up='Y', bake_space_transform=True, path_mode='COPY', embed_textures=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "Pump.glb"), export_format='GLB', use_selection=True, export_yup=True, export_apply=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Pump.blend"))

# ---------- preview renders: a dark lot at 3 AM, one light overhead like the canopy ----------
if RENDER:
    world = bpy.data.worlds.new("Night")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.007, 1)
    ground = bpy.data.meshes.new("Ground")
    gbm = bmesh.new()
    bmesh.ops.create_grid(gbm, x_segments=1, y_segments=1, size=20)
    gbm.to_mesh(ground)
    gob = bpy.data.objects.new("Ground", ground)
    stage_col.objects.link(gob)
    gm = bpy.data.materials.new("M_Ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.08, 0.08, 1)
    ground.materials.append(gm)
    ld = bpy.data.lights.new("Canopy", 'AREA')
    ld.energy = 900
    ld.size = 4
    ld.color = (0.85, 0.95, 0.9)
    lo = bpy.data.objects.new("Canopy", ld)
    lo.location = (0, -2.5, 12)
    stage_col.objects.link(lo)
    fill = bpy.data.lights.new("Fill", 'POINT')
    fill.energy = 60
    fill.color = (0.5, 0.6, 1.0)
    fo = bpy.data.objects.new("Fill", fill)
    fo.location = (-6, -6, 4)
    stage_col.objects.link(fo)
    cam_d = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_d)
    stage_col.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = 900, 1100
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    def aim(loc, target):
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    for fn, loc in (("render_front.png", (0, -13, 4.4)), ("render_front34.png", (6.5, -10.5, 5.0)), ("render_back34.png", (-6.5, 10.5, 5.0))):
        aim(loc, (0, 0, 4.0))
        cam_d.lens = 42
        scene.render.filepath = os.path.join(OUT, fn)
        bpy.ops.render.render(write_still=True)
        print("rendered", fn)
