# Night Shift customer vehicles. Built from code so every size is exact.
# Run:  blender -b --factory-startup --python build_vehicle.py -- sedan|pickup [--no-render]
# Blender is Z up, 1 unit = 1 m. Front of the vehicle points to -Y. Left side = +X.
# Origin = ground level, centred between the 4 wheels. Every object sits at the origin with
# identity transforms, so the parts stay assembled on import.
import bpy, bmesh, math, os, sys, json
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
KIND = next((a for a in argv if not a.startswith("--")), "sedan")
RENDER = "--no-render" not in argv
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, KIND)
os.makedirs(OUT, exist_ok=True)
rad = math.radians


class D(dict):
    __getattr__ = dict.get


# ------------------------------------------------------------------ vehicle specs
SEDAN = D(
    name="Car_Sedan",
    yf=-2.14, yr=2.14, W=0.875, Rf=0.28, Rr=0.24,
    axle=1.32, wheel_r=0.31, track=0.745, tire=dict(bead=0.19, side=0.285, w=0.097, sh=0.072),
    rim=[(0, 0.084), (0.045, 0.083), (0.11, 0.066), (0.16, 0.084), (0.196, 0.079), (0.183, -0.07), (0, -0.07)],
    arch_r=0.44, arch_zc=0.22, zf=0.26, w_in=0.60,
    # body side width factor by height (tumblehome + bulge)
    f=[(0.10, 0.90), (0.20, 0.935), (0.30, 0.965), (0.42, 0.988), (0.55, 1.0), (0.70, 0.995),
       (0.85, 0.978), (0.95, 0.958), (1.05, 0.94), (1.2, 0.92)],
    zs=[(-2.14, 0.66), (-2.10, 0.74), (-2.02, 0.80), (-1.85, 0.835), (-1.40, 0.88), (-0.90, 0.932),
        (-0.50, 0.942), (0.60, 0.95), (1.54, 0.958), (1.80, 0.972), (2.00, 0.968), (2.08, 0.935), (2.14, 0.845)],
    crown=[(-2.14, 0.02), (-1.90, 0.035), (-0.95, 0.032), (-0.85, 0.02), (1.50, 0.02), (1.62, 0.025), (2.14, 0.02)],
    zb=[(-2.14, 0.30), (-2.00, 0.27), (-1.86, 0.21), (-1.70, 0.20), (1.70, 0.20), (1.86, 0.21), (1.95, 0.24), (2.14, 0.32)],
    tubs=[(-0.86, 1.48, 0.40, 0.775)],               # y0, y1, floor z, lip x  (open cabin inside the body)
    cab=D(yA0=-0.90, yA1=-0.18, yC1=1.02, yC0=1.54, yB=0.12, yCf=(0.88, 0.92),
          x_belt=0.80, x_roof=0.665, z_gt=1.37, z_roof=1.392),
    side_seams=[(-0.80, 0.27), (0.12, 0.27), (0.86, 0.27)],  # door gaps: y, bottom z
    sill_seam=(-0.80, 0.86, 0.27),
    handles=[0.0, 0.74], handle_z=0.86,
    molding=(-0.78, 0.84, 0.56),
    top_seams=[  # (x, y) polylines on the top surface, mirrored to -X when flagged
        ("hood", True, None),
        ("line", False, [(-0.76, 1.62), (-0.5, 1.62), (-0.25, 1.62), (0, 1.62), (0.25, 1.62), (0.5, 1.62), (0.76, 1.62)]),
        ("line", True, [(0.48, 1.62), (0.48, 1.80), (0.48, 1.95), (0.48, 2.05), (0.48, 2.10), (0.48, 2.135)]),
    ],
    rear_seams=[[(-0.48, 0.58), (0.48, 0.58)], [(0.48, 0.58), (0.48, 0.85)], [(-0.48, 0.58), (-0.48, 0.85)]],
    head=D(z=(0.48, 0.60), x0=0.33, arc=36),
    tail=D(z=(0.62, 0.79), x0=0.50, arc=40),
    grille=D(x=0.30, z=(0.46, 0.59), bars=3),
    bumper_f=D(y_side=-1.92, prof=[(-0.03, 0.24), (0.03, 0.235), (0.055, 0.28), (0.06, 0.36), (0.045, 0.42), (-0.03, 0.43)]),
    bumper_r=D(y_side=1.92, prof=[(-0.03, 0.26), (0.03, 0.255), (0.055, 0.30), (0.06, 0.38), (0.045, 0.45), (-0.03, 0.46)]),
    plate_f=D(z=(0.275, 0.41)), plate_r=D(z=(0.62, 0.765)),
    fuel=D(y=1.48, z=0.80, r=0.085),
    mirror=D(y=-0.76, z=1.04),
    seats=[  # x centre, width, cushion y0..y1, back bottom (y,z), back top (y,z), headrest
        (0.38, 0.50, 0.02, 0.52, (0.50, 0.52), (0.64, 1.16), True),
        (-0.38, 0.50, 0.02, 0.52, (0.50, 0.52), (0.64, 1.16), True),
        (0.0, 1.40, 0.80, 1.22, (1.20, 0.50), (1.36, 1.02), False),
    ],
    dash=[(-0.86, 0.94), (-0.70, 1.00), (-0.48, 1.02), (-0.42, 0.95), (-0.45, 0.62), (-0.86, 0.55)],
    wheel=D(c=(0.38, -0.33, 0.90), n=(0, 0.82, 0.57), col=(0.38, -0.50, 0.80)),
    shelf=(1.36, 1.50, 0.925),
    cards=(-0.84, 1.46, 0.42),
    exhaust=D(x=-0.45, z=0.21),
)

PICKUP = D(SEDAN)
PICKUP.update(
    name="Car_Pickup",
    yf=-2.50, yr=2.50, W=0.90, Rf=0.22, Rr=0.07,
    axle=1.55, wheel_r=0.36, track=0.77, tire=dict(bead=0.205, side=0.33, w=0.112, sh=0.085),
    rim=[(0, 0.094), (0.05, 0.093), (0.12, 0.072, 0.0), (0.175, 0.094), (0.212, 0.089), (0.198, -0.08), (0, -0.08)],
    arch_r=0.47, arch_zc=0.36, zf=0.42, w_in=0.60,
    f=[(0.25, 0.94), (0.40, 0.975), (0.55, 0.995), (0.75, 1.0), (0.95, 0.99), (1.10, 0.975), (1.25, 0.95), (1.5, 0.92)],
    zs=[(-2.50, 0.92), (-2.46, 0.99), (-2.38, 1.02), (-2.0, 1.035), (-0.85, 1.07), (0.60, 1.08), (2.40, 1.08), (2.47, 1.075), (2.50, 1.06)],
    crown=[(-2.5, 0.015), (-2.3, 0.03), (-0.95, 0.03), (-0.88, 0.015), (2.5, 0.012)],
    zb=[(-2.50, 0.44), (-2.25, 0.39), (-2.10, 0.38), (2.10, 0.38), (2.50, 0.42)],
    tubs=[(-0.80, 0.50, 0.55, 0.80), (0.64, 2.40, 0.80, 0.84)],
    cab=D(yA0=-0.85, yA1=-0.34, yC1=0.53, yC0=0.58, yB=None, yCf=(0.40, 0.44),
          x_belt=0.82, x_roof=0.70, z_gt=1.71, z_roof=1.742),
    side_seams=[(-1.03, 0.47), (0.40, 0.47), (0.57, 0.40)],
    sill_seam=(-1.03, 0.40, 0.47),
    handles=[0.28], handle_z=0.98,
    molding=None,
    top_seams=[("hood", True, None),
               ("line", False, [(-0.80, 0.57), (-0.55, 0.57), (-0.28, 0.57), (0, 0.57), (0.28, 0.57), (0.55, 0.57), (0.80, 0.57)])],
    rear_seams=[[(-0.72, 0.60), (0.72, 0.60)], [(0.72, 0.60), (0.72, 1.05)], [(-0.72, 0.60), (-0.72, 1.05)]],
    head=D(z=(0.74, 0.86), x0=0.40, arc=30),
    tail=D(z=(0.70, 1.00), x0=0.76, arc=80),
    grille=D(x=0.38, z=(0.66, 0.86), bars=4),
    bumper_f=D(y_side=-2.26, prof=[(-0.03, 0.42), (0.04, 0.415), (0.07, 0.46), (0.075, 0.58), (0.05, 0.64), (-0.03, 0.645)]),
    bumper_r=D(y_side=2.36, prof=[(-0.03, 0.43), (0.05, 0.425), (0.09, 0.47), (0.095, 0.56), (0.06, 0.60), (-0.03, 0.605)]),
    plate_f=D(z=(0.46, 0.60)), plate_r=D(z=(0.66, 0.80)),
    fuel=D(y=1.20, z=0.93, r=0.08),
    mirror=D(y=-0.72, z=1.17),
    seats=[(0.36, 0.66, 0.0, 0.42, (0.40, 0.62), (0.48, 1.28), True),
           (-0.35, 0.64, 0.0, 0.42, (0.40, 0.62), (0.48, 1.28), True)],
    dash=[(-0.80, 1.06), (-0.62, 1.16), (-0.42, 1.18), (-0.36, 1.10), (-0.40, 0.75), (-0.80, 0.70)],
    wheel=D(c=(0.38, -0.27, 1.05), n=(0, 0.78, 0.63), col=(0.38, -0.44, 0.94)),
    shelf=None,
    cards=(-0.78, 0.48, 0.58),
    exhaust=D(x=-0.50, z=0.34),
)

C = {"sedan": SEDAN, "pickup": PICKUP}[KIND]


# ------------------------------------------------------------------ smooth 1D curves
def pchip(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; n = len(pts)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0] * (n - 2) + [d[-1]]
    for i in range(1, n - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i])

    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = max(k for k in range(n - 1) if xs[k] <= x)
        h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i]
                + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1])
    return f


F, ZS, CR, ZB = pchip(C.f), pchip(C.zs), pchip(C.crown), pchip(C.zb)


def plan_w(y):
    W, Rf, Rr = C.W, C.Rf, C.Rr
    if y < C.yf + Rf:
        dy = C.yf + Rf - y; return W - Rf + math.sqrt(max(0.0, Rf * Rf - dy * dy))
    if y > C.yr - Rr:
        dy = y - (C.yr - Rr); return W - Rr + math.sqrt(max(0.0, Rr * Rr - dy * dy))
    return W


def bottom(y):
    z = ZB(y)
    for a in (-C.axle, C.axle):
        dy = y - a
        if abs(dy) <= C.arch_r:
            z = max(z, C.arch_zc + math.sqrt(C.arch_r ** 2 - dy * dy))
    return z


def tub_at(y):
    for t in C.tubs:
        if t[0] - 1e-6 <= y <= t[1] + 1e-6:
            return t
    return None


def half_ring(y):
    """Body cross-section at station y, x >= 0, from the bottom centre round to the top centre."""
    w, zs, c, zb, zf = plan_w(y), ZS(y), CR(y), bottom(y), C.zf
    if abs(zb - zf) < 0.012:
        zb = zf + 0.012 if zb >= zf else zf - 0.012
    w_in = min(C.w_in, 0.85 * w)
    s0z = zs - 0.035
    pts = [(0.0, zf), (w_in, zf), (w_in, zb)]
    for t in (0.0, 0.17, 0.42, 0.7):
        z = zb + (s0z - zb) * t; pts.append((w * F(z), z))
    pts.append((w * F(s0z), s0z))
    pts.append((w * F(zs) - 0.018, zs))
    tub = tub_at(y)
    if tub:
        lip = min(tub[3], w * F(zs) - 0.045)
        pts += [(lip, zs), (lip - 0.01, tub[2]), (0.0, tub[2])]
    else:
        pts += [(w * 0.80, zs + 0.6 * c), (w * 0.42, zs + 0.93 * c), (0.0, zs + c)]
    return pts


def full_ring(y, pts=None):
    pts = pts or half_ring(y)
    mid = pts[1:-1]
    return ([Vector((0, y, pts[0][1]))] + [Vector((x, y, z)) for x, z in mid] +
            [Vector((0, y, pts[-1][1]))] + [Vector((-x, y, z)) for x, z in reversed(mid)])


def top_surface(x, y):
    """z and 2D outward normal (nx, nz) of the top surface at (x, y)."""
    pts = half_ring(y)[-4:]  # shoulder, T1, T2, centre
    x = abs(x)
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x1 <= x <= x0:
            t = (x - x1) / (x0 - x1) if x0 != x1 else 0
            nx, nz = (z0 - z1), (x0 - x1)  # perpendicular, pointing up/out
            L = math.hypot(nx, nz)
            return z1 + (z0 - z1) * t, (nx / L, nz / L)
    return pts[0][1], (0.6, 0.8)


def side_normal(y, z):
    w = plan_w(y); e = 0.01
    dx = (w * F(z + e) - w * F(z - e)) / (2 * e)
    L = math.hypot(1, dx)
    return Vector((1 / L, 0, -dx / L))


# ------------------------------------------------------------------ mesh builder
class MB:
    def __init__(s): s.v, s.f = [], []

    def vert(s, p): s.v.append(Vector(p)); return len(s.v) - 1

    def loft(s, rings, closed=True, caps=True):
        idx = [[s.vert(p) for p in r] for r in rings]; n = len(rings[0])
        for A, B in zip(idx, idx[1:]):
            for i in range(n if closed else n - 1):
                j = (i + 1) % n; s.f.append([A[i], A[j], B[j], B[i]])
        if caps:
            for ids, pts in ((idx[0], rings[0]), (idx[-1], rings[-1])):
                if n <= 4: s.f.append(list(ids))
                else:
                    ci = s.vert(sum(pts, Vector()) / n)
                    for i in range(n): s.f.append([ci, ids[i], ids[(i + 1) % n]])

    def prism(s, pts, nrm, a, b):
        """Planar loop pts pushed to offsets a and b along nrm, closed solid."""
        nrm = Vector(nrm).normalized()
        s.loft([[Vector(p) + nrm * a for p in pts], [Vector(p) + nrm * b for p in pts]], caps=False)
        n = len(pts); base = len(s.v) - 2 * n
        s.f.append([base + i for i in range(n)]); s.f.append([base + n + i for i in reversed(range(n))])

    def box(s, x0, x1, y0, y1, z0, z1):
        s.prism([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, 1), 0, z1 - z0)

    def beam(s, p0, p1, width, thick, wdir=(1, 0, 0)):
        p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized()
        wv = Vector(wdir).normalized(); tv = wv.cross(d).normalized()
        wv = d.cross(tv).normalized()
        sec = [wv * width / 2 + tv * thick / 2, -wv * width / 2 + tv * thick / 2,
               -wv * width / 2 - tv * thick / 2, wv * width / 2 - tv * thick / 2]
        s.loft([[p0 + q for q in sec], [p1 + q for q in sec]])

    def ribbon(s, pts, nrms, out=0.003, inn=0.004, hw=0.004):
        """Thin triangular strip on a surface: a panel gap line."""
        rings = []
        for i, (p, n) in enumerate(zip(pts, nrms)):
            p, n = Vector(p), Vector(n).normalized()
            t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
            sv = t.cross(n).normalized()
            rings.append([p + n * out, p - n * inn + sv * hw, p - n * inn - sv * hw])
        s.loft(rings)

    def revolve(s, prof, centre, outsign, segs, phase=-math.pi / 2):
        """Profile (r, a[, wave]) around the X axis through centre; a is outboard offset."""
        c = Vector(centre); rows = []
        for p in prof:
            r, a = p[0], p[1]; wave = p[2] if len(p) > 2 else 0.0
            if r < 1e-9:
                rows.append(s.vert(c + Vector((a * outsign, 0, 0)))); continue
            row = []
            for k in range(segs):
                th = phase + 2 * math.pi * k / segs
                aa = a + (wave if k % 2 else -wave)
                row.append(s.vert(c + Vector((aa * outsign, r * math.cos(th), r * math.sin(th)))))
            rows.append(row)
        closed = all(isinstance(r, list) for r in rows)
        pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else [])
        for A, B in pairs:
            for k in range(segs):
                j = (k + 1) % segs
                if isinstance(A, int): s.f.append([A, B[j], B[k]])
                elif isinstance(B, int): s.f.append([A[k], A[j], B])
                else: s.f.append([A[k], A[j], B[j], B[k]])

    def torus(s, c, n, R, r, seg=14, mseg=4):
        c, n = Vector(c), Vector(n).normalized()
        e1 = Vector((1, 0, 0)); e2 = n.cross(e1).normalized()
        rows = []
        for i in range(seg):
            u = 2 * math.pi * i / seg; radial = e1 * math.cos(u) + e2 * math.sin(u)
            rows.append([c + radial * R + (radial * math.cos(2 * math.pi * j / mseg) + n * math.sin(2 * math.pi * j / mseg)) * r
                         for j in range(mseg)])
        idx = [[s.vert(p) for p in row] for row in rows]
        for i in range(seg):
            A, B = idx[i], idx[(i + 1) % seg]
            for j in range(mseg):
                k = (j + 1) % mseg; s.f.append([A[j], A[k], B[k], B[j]])

    def cyl_y(s, x, z, r, y0, y1, seg=8):
        ring = [Vector((x + r * math.cos(2 * math.pi * k / seg), 0, z + r * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
        s.prism([p + Vector((0, y0, 0)) for p in ring], (0, 1, 0), 0, y1 - y0)


def mirror_x(fn):
    """Call fn(sign) for both sides."""
    for sg in (1, -1): fn(sg)


# ------------------------------------------------------------------ build parts
parts = {n: MB() for n in ["Body_Paint", "Body_Trim", "Glass", "Interior", "Tire_FL", "Tire_FR", "Tire_RL", "Tire_RR",
                           "Rim_FL", "Rim_FR", "Rim_RL", "Rim_RR", "Headlight_L", "Headlight_R",
                           "Taillight_L", "Taillight_R", "Plate_Front", "Plate_Rear", "FuelCap"]}
P, T, G, I = parts["Body_Paint"], parts["Body_Trim"], parts["Glass"], parts["Interior"]

# --- body stations
ys = set()
for th in (0, 20, 40, 60, 80, 90):
    ys.add(C.yf + C.Rf - C.Rf * math.cos(rad(th))); ys.add(C.yr - C.Rr + C.Rr * math.cos(rad(th)))
for a in (-C.axle, C.axle):
    for k in range(10):
        ys.add(a + C.arch_r * math.cos(math.pi - k * math.pi / 9))
for t in C.tubs:
    ys.update([t[0] - 0.02, t[0], t[1], t[1] + 0.04])
ys.update([C.cab.yB or 0.12, C.yf + C.Rf + 0.06, C.yr - C.Rr - 0.06])
mid0, mid1 = -C.axle + C.arch_r, C.axle - C.arch_r
for k in range(1, 5): ys.add(mid0 + (mid1 - mid0) * k / 5)
ys = sorted(ys)
stations = [ys[0]]
for y in ys[1:]:
    if y - stations[-1] > 0.008: stations.append(y)
P.loft([full_ring(y) for y in stations])

# --- cabin
cb = C.cab
zb0 = ZS(cb.yB if cb.yB is not None else (cb.yA0 + cb.yC0) / 2)


def xs(z): return cb.x_belt + (cb.x_roof - cb.x_belt) * (z - zb0) / (cb.z_gt - zb0)


n_side = Vector((cb.z_gt - zb0, 0, cb.x_belt - cb.x_roof)).normalized()


def SP(y, z, sg=1, off=0.0):
    v = Vector((xs(z), y, z)) + n_side * off
    return Vector((v.x * sg, v.y, v.z))


def NS(sg): return Vector((n_side.x * sg, 0, n_side.z))


BL, TL = SP(cb.yA0, ZS(cb.yA0)), SP(cb.yA1, cb.z_gt)
RB, RT = SP(cb.yC0, ZS(cb.yC0)), SP(cb.yC1, cb.z_gt)
mx = lambda v: Vector((-v.x, v.y, v.z))
n_ws = (mx(BL) - BL).cross(TL - BL).normalized()
if n_ws.y > 0: n_ws = -n_ws
n_rw = (mx(RB) - RB).cross(RT - RB).normalized()
if n_rw.y < 0: n_rw = -n_rw

# glass
G.prism([BL, TL, mx(TL), mx(BL)], n_ws, -0.008, -0.013)
G.prism([RB, RT, mx(RT), mx(RB)], n_rw, -0.008, -0.013)
yCb, yCt = cb.yCf


def side_glass(sg):
    if cb.yB is None:
        polys = [[SP(cb.yA0, ZS(cb.yA0), sg), SP(yCb + 0.02, ZS(yCb), sg), SP(yCt + 0.02, cb.z_gt, sg), SP(cb.yA1, cb.z_gt, sg)]]
    else:
        polys = [[SP(cb.yA0, ZS(cb.yA0), sg), SP(cb.yB + 0.02, ZS(cb.yB), sg), SP(cb.yB + 0.02, cb.z_gt, sg), SP(cb.yA1, cb.z_gt, sg)],
                 [SP(cb.yB - 0.02, ZS(cb.yB), sg), SP(yCb + 0.02, ZS(yCb), sg), SP(yCt + 0.02, cb.z_gt, sg), SP(cb.yB - 0.02, cb.z_gt, sg)]]
    for poly in polys: G.prism(poly, NS(sg), -0.008, -0.013)


mirror_x(side_glass)

# A pillars (paint): beam that wraps the side plane and the windshield plane


def a_pillar(sg):
    b, t = (BL, TL) if sg > 0 else (mx(BL), mx(TL))
    ns, along = NS(sg), (t - b).normalized()
    v = ns.cross(along).normalized(); v = v if v.y > 0 else -v
    u = n_ws.cross(along).normalized(); u = u if u.x * sg < 0 else -u
    rings = []
    for tt in (-0.06, 0.985):
        c = b + (t - b) * tt
        rings.append([c + v * 0.07 + ns * 0.006, c + ns * 0.006 + n_ws * 0.006, c + u * 0.06 + n_ws * 0.006,
                      c - ns * 0.03 - n_ws * 0.03])
    P.loft(rings)


mirror_x(a_pillar)


def c_pillar(sg):
    P.prism([SP(yCb, ZS(yCb) - 0.01, sg), SP(cb.yC0 + 0.01, ZS(cb.yC0) - 0.01, sg),
             SP(cb.yC1 + 0.01, cb.z_gt + 0.005, sg), SP(yCt, cb.z_gt + 0.005, sg)], NS(sg), 0.006, -0.05)


mirror_x(c_pillar)

# roof
xr, zr = cb.x_roof, cb.z_roof
roof_y = [cb.yA1 - 0.035, cb.yA1 - 0.012, (cb.yA1 + cb.yC1) / 2, cb.yC1 + 0.012, cb.yC1 + 0.035]
rings = []
for i, y in enumerate(roof_y):
    k, dz = (0.93, -0.012) if i in (0, 4) else (1.0, 0.0)
    h = [(0.0, cb.z_gt - 0.012), (k * (xr + 0.012), cb.z_gt - 0.012), (k * (xr + 0.012), zr - 0.018 + dz),
         (k * (xr - 0.015), zr - 0.003 + dz), (k * xr * 0.5, zr + 0.005 + dz), (0.0, zr + 0.008 + dz)]
    rings.append(full_ring(y, h))
P.loft(rings)

# window trims (black): belt strips, top frame, B pillars, cowl, wipers


def window_trim(sg):
    T.prism([SP(cb.yA0 + 0.05, ZS(cb.yA0) - 0.006, sg), SP(yCb, ZS(yCb) - 0.006, sg),
             SP(yCb, ZS(yCb) + 0.026, sg), SP(cb.yA0 + 0.095, ZS(cb.yA0) + 0.026, sg)], NS(sg), 0.009, -0.03)
    T.prism([SP(cb.yA1 + 0.04, cb.z_gt - 0.032, sg), SP(yCt - 0.005, cb.z_gt - 0.032, sg),
             SP(yCt - 0.005, cb.z_gt - 0.004, sg), SP(cb.yA1 + 0.02, cb.z_gt - 0.004, sg)], NS(sg), 0.007, -0.02)
    if cb.yB is not None:
        T.prism([SP(cb.yB - 0.035, ZS(cb.yB) - 0.005, sg), SP(cb.yB + 0.035, ZS(cb.yB) - 0.005, sg),
                 SP(cb.yB + 0.035, cb.z_gt, sg), SP(cb.yB - 0.035, cb.z_gt, sg)], NS(sg), 0.008, -0.04)


mirror_x(window_trim)
zc = ZS(cb.yA0) + CR(cb.yA0)
T.box(-cb.x_belt, cb.x_belt, cb.yA0 - 0.06, cb.yA0 + 0.04, ZS(cb.yA0) - 0.005, zc + 0.012)


def ws_point(x, y, lift=0.012):
    # point on the windshield plane at (x, y)
    z = BL.z + (y - BL.y) * (TL.z - BL.z) / (TL.y - BL.y)
    return Vector((x, y, z)) + n_ws * lift


for x0, x1 in ((-0.08, 0.58), (-0.70, -0.02)):
    T.beam(ws_point(x0, cb.yA0 + 0.035), ws_point(x1, cb.yA0 + 0.06), 0.014, 0.012, wdir=n_ws)

# --- panel gaps (black ribbons)


def side_seam(y, zbot, sg):
    w = plan_w(y); zs = ZS(y); s0z = zs - 0.035
    zz = [zbot + (s0z - zbot) * t for t in (0, 0.25, 0.5, 0.75, 1.0)]
    pts = [Vector((sg * w * F(z), y, z)) for z in zz] + [Vector((sg * (w * F(zs) - 0.018), y, zs))]
    nr = [Vector((side_normal(y, z).x * sg, 0, side_normal(y, z).z)) for z in zz] + [Vector((0.7 * sg, 0, 0.7))]
    T.ribbon(pts, nr)


for y, zbot in C.side_seams:
    mirror_x(lambda sg: side_seam(y, zbot, sg))
y0, y1, zsill = C.sill_seam
mirror_x(lambda sg: T.ribbon([Vector((sg * C.W * F(zsill), y, zsill)) for y in (y0, (y0 + y1) / 2, y1)],
                             [Vector((side_normal(0, zsill).x * sg, 0, side_normal(0, zsill).z))] * 3))


def top_seam(xy):
    pts, nr = [], []
    for x, y in xy:
        z, (nx, nz) = top_surface(x, y)
        pts.append(Vector((x, y, z))); nr.append(Vector((math.copysign(nx, x) if x else 0, 0, nz)))
    T.ribbon(pts, nr)


for kind, mirrored, xy in C.top_seams:
    if kind == "hood":
        ya, yb_ = C.yf + 0.07, cb.yA0 - 0.065
        xy = [(min(0.76, 0.86 * plan_w(y)), y) for y in [ya + (yb_ - ya) * k / 5 for k in range(6)]]
    top_seam(xy)
    if mirrored: top_seam([(-x, y) for x, y in xy])
for line in C.rear_seams:
    T.ribbon([Vector((x, C.yr, z)) for x, z in line], [Vector((0, 1, 0))] * len(line))

# --- handles, side molding, mirrors
for yh in C.handles:
    mirror_x(lambda sg: T.box(*sorted((sg * (C.W * F(C.handle_z) - 0.006), sg * (C.W * F(C.handle_z) + 0.014))),
                              yh - 0.065, yh + 0.065, C.handle_z - 0.018, C.handle_z + 0.018))
if C.molding:
    m0, m1, mz = C.molding
    mirror_x(lambda sg: T.box(*sorted((sg * (C.W * F(mz) - 0.006), sg * (C.W * F(mz) + 0.009))), m0, m1, mz - 0.025, mz + 0.025))


def mirror_part(sg):
    my, mz = C.mirror.y, C.mirror.z
    xa = xs(mz) - 0.01
    T.box(*sorted((sg * (xa - 0.01), sg * (xa + 0.09))), my - 0.035, my + 0.03, ZS(my) - 0.01, mz - 0.02)
    xi, xo = xa + 0.07, xa + 0.22
    inner = [(xi, my - 0.025, mz - 0.04), (xi, my + 0.028, mz - 0.04), (xi, my + 0.028, mz + 0.045), (xi, my - 0.025, mz + 0.045)]
    outer = [(xo, my - 0.035, mz - 0.055), (xo, my + 0.035, mz - 0.055), (xo, my + 0.035, mz + 0.06), (xo, my - 0.035, mz + 0.06)]
    fl = lambda q: Vector((q[0] * sg, q[1], q[2]))
    T.loft([[fl(q) for q in inner], [fl(q) for q in outer]])


mirror_x(mirror_part)

# --- outline sweeps: bumpers, lamp lenses


def outline(end, prm, z):
    kind, val = prm
    if end == "front": yend, R, sgn = C.yf, C.Rf, -1
    else: yend, R, sgn = C.yr, C.Rr, 1
    yc = yend - sgn * R
    fz = F(z)
    if kind == "flat": return Vector((val * fz, yend, z)), Vector((0, sgn, 0))
    if kind == "side": return Vector((C.W * fz, val, z)), Vector((1, 0, 0))
    th = rad(val)
    return (Vector((fz * (C.W - R + R * math.sin(th)), yc + sgn * R * math.cos(th), z)),
            Vector((math.sin(th), sgn * math.cos(th), 0)).normalized())


def sweep(mb, end, params, prof, sg=1):
    rings = []
    for prm in params:
        ring = []
        for d, z in prof:
            p, n = outline(end, prm, z)
            q = p + n * d
            ring.append(Vector((q.x * sg, q.y, q.z)))
        rings.append(ring)
    mb.loft(rings)


def bumper(end, spec):
    arcs = [90, 70, 50, 30, 12, 0]
    half = [("side", spec.y_side)] + [("arc", a) for a in arcs]
    rings = []
    for prm in half + [("flat", 0.0)] + [("mirror", p) for p in reversed(half)]:
        ring = []
        for d, z in spec.prof:
            p, n = outline(end, prm[1] if prm[0] == "mirror" else prm, z)
            q = p + n * d
            if prm[0] == "mirror": q.x = -q.x
            ring.append(q)
        rings.append(ring)
    T.loft(rings)


bumper("front", C.bumper_f)
bumper("rear", C.bumper_r)


def lens(mb, end, spec, sg):
    z0, z1 = spec.z
    params = [("flat", spec.x0), ("arc", 0)] + [("arc", spec.arc * k / 2) for k in (1, 2)]
    sweep(mb, end, params, [(-0.004, z0), (0.012, z0), (0.012, z1), (-0.004, z1)], sg)


lens(parts["Headlight_L"], "front", C.head, 1); lens(parts["Headlight_R"], "front", C.head, -1)
lens(parts["Taillight_L"], "rear", C.tail, 1); lens(parts["Taillight_R"], "rear", C.tail, -1)

# grille: recessed panel + horizontal bars
g = C.grille
T.box(-g.x, g.x, C.yf - 0.012, C.yf + 0.01, g.z[0], g.z[1])
for k in range(g.bars):
    zc_ = g.z[0] + (g.z[1] - g.z[0]) * (k + 0.5) / g.bars
    T.box(-g.x - 0.012, g.x + 0.012, C.yf - 0.03, C.yf - 0.008, zc_ - 0.009, zc_ + 0.009)

# plates (front sits on the bumper face, rear on the trunk lid / tailgate)
dmax_f = max(d for d, z in C.bumper_f.prof)
parts["Plate_Front"].box(-0.152, 0.152, C.yf - dmax_f - 0.008, C.yf - dmax_f + 0.009, *C.plate_f.z)
parts["Plate_Rear"].box(-0.152, 0.152, C.yr - 0.003, C.yr + 0.010, *C.plate_r.z)

# wheel-well liners (black) just under the painted arch roof


def liner(a, sg):
    r1, r2 = C.arch_r - 0.004, C.arch_r - 0.018
    rings = []
    for k in range(8):
        ph = math.pi - k * math.pi / 7
        y1, z1 = a + r1 * math.cos(ph), C.arch_zc + r1 * math.sin(ph)
        y2, z2 = a + r2 * math.cos(ph), C.arch_zc + r2 * math.sin(ph)
        xo = C.W * F(z1) - 0.012
        rings.append([Vector((sg * (C.w_in + 0.005), y1, z1)), Vector((sg * xo, y1, z1)),
                      Vector((sg * xo, y2, z2)), Vector((sg * (C.w_in + 0.005), y2, z2))])
    T.loft(rings)


for a in (-C.axle, C.axle):
    mirror_x(lambda sg: liner(a, sg))

# underbody + exhaust
T.box(-C.w_in + 0.02, C.w_in - 0.02, C.yf + 0.22, C.yr - 0.22, C.zf - 0.11, C.zf + 0.01)
T.cyl_y(C.exhaust.x, C.exhaust.z, 0.028, C.yr - 0.30, C.yr + 0.05)

# fuel flap on the LEFT (+X) rear quarter
fy, fz, fr = C.fuel.y, C.fuel.z, C.fuel.r
fc = Vector((plan_w(fy) * F(fz), fy, fz)); fn = side_normal(fy, fz)
e_up = Vector((0, 0, 1)) - fn * fn.z; e_up.normalize(); e_fw = fn.cross(e_up)
oct_ = [fc + (e_fw * math.cos(rad(22.5 + 45 * k)) + e_up * math.sin(rad(22.5 + 45 * k))) * fr for k in range(8)]
parts["FuelCap"].prism(oct_, fn, 0.004, -0.004)

# --- wheels
tw = C.tire
tire_prof = [(tw["bead"], tw["sh"] + 0.013), (tw["side"], tw["w"]), (C.wheel_r, tw["sh"]),
             (C.wheel_r, -tw["sh"]), (tw["side"], -tw["w"]), (tw["bead"], -tw["sh"] - 0.013)]
for tag, sx, sy in (("FL", 1, -1), ("FR", -1, -1), ("RL", 1, 1), ("RR", -1, 1)):
    ctr = (sx * C.track, sy * C.axle, C.wheel_r)
    parts["Tire_" + tag].revolve(tire_prof, ctr, sx, 20)
    parts["Rim_" + tag].revolve(C.rim, ctr, sx, 20)

# --- interior (dark)
I.prism([(0, y, z) for y, z in C.dash], (1, 0, 0), 0.76, -0.76)
wc = Vector(C.wheel.c)
I.torus(wc, C.wheel.n, 0.18, 0.018)
I.beam(wc, C.wheel.col, 0.045, 0.045)
I.beam(wc + Vector((-0.17, 0, 0)), wc + Vector((0.17, 0, 0)), 0.03, 0.02, wdir=(0, 0, 1))
for xc, wdt, cy0, cy1, bb, bt, headrest in C.seats:
    fl = tub_at((cy0 + cy1) / 2)[2]
    I.box(xc - wdt / 2, xc + wdt / 2, cy0, cy1, fl + 0.02, fl + 0.16)
    I.beam((xc, *bb), (xc, *bt), wdt - 0.02, 0.10)
    if headrest:
        top = Vector((xc, *bt)); d = (top - Vector((xc, *bb))).normalized()
        I.beam(top - d * 0.02, top + d * 0.15, 0.26, 0.075)
if C.shelf:
    I.box(-0.76, 0.76, C.shelf[0], C.shelf[1], C.shelf[2], C.shelf[2] + 0.02)
I.box(-0.10, 0.10, C.wheel.c[1] - 0.12, (C.seats[0][3] if C.shelf else 0.35), tub_at(0)[2], tub_at(0)[2] + 0.18)
cy0, cy1, cz0 = C.cards
mirror_x(lambda sg: I.box(*sorted((sg * 0.748, sg * 0.758)), cy0, cy1, cz0, ZS(0.0) - 0.012))

# ------------------------------------------------------------------ objects + materials
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'; scene.unit_settings.scale_length = 1.0
col = bpy.data.collections.new(C.name); scene.collection.children.link(col)


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


MATS = {  # object -> (material name, colour, roughness, metallic, alpha)
    "Body_Paint": ("Paint", "#8a8a8a", 0.5, 0.0, 1), "Body_Trim": ("BlackPlastic", "#1b1b1c", 0.65, 0.0, 1),
    "Glass": ("Glass", "#1d2629", 0.06, 0.0, 0.38), "Interior": ("InteriorDark", "#232220", 0.9, 0.0, 1),
    "Tire": ("Rubber", "#151515", 0.9, 0.0, 1), "Rim": ("Silver", "#9fa3a7", 0.42, 0.7, 1),
    "Headlight": ("LensCream", "#efe6c8", 0.15, 0.0, 1), "Taillight": ("LensRed", "#9e1a16", 0.2, 0.0, 1),
    "Plate": ("PlateWhite", "#e9e7e0", 0.5, 0.0, 1), "FuelCap": ("Paint_FuelCap", "#8a8a8a", 0.5, 0.0, 1),
}
mat_cache = {}


def material(obname):
    key = next(k for k in MATS if obname.startswith(k))
    name, colr, rough, metal, alpha = MATS[key]
    if name in mat_cache: return mat_cache[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(colr)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    if key == "Headlight":
        b.inputs["Emission Color"].default_value = lin("#fff1cc"); b.inputs["Emission Strength"].default_value = 0.0
    m.diffuse_color = lin(colr)[:3] + [alpha]
    mat_cache[name] = m
    return m


SHARP = {"Body_Paint": 50, "Body_Trim": 40, "Glass": 30, "Interior": 40, "Tire": 40, "Rim": 35}
root = bpy.data.objects.new(C.name, None); col.objects.link(root)
objs = {}
for name, mb in parts.items():
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in mb.v], [], mb.f); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    ng = [f for f in bm.faces if len(f.verts) > 4]
    if ng: bmesh.ops.triangulate(bm, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.parent = root
    me.materials.append(material(name))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=rad(next((v for k, v in SHARP.items() if name.startswith(k)), 30)))
    mod = ob.modifiers.new("WN", 'WEIGHTED_NORMAL'); mod.keep_sharp = True; mod.weight = 50; mod.mode = 'FACE_AREA'
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier="WN")
    objs[name] = ob

# ------------------------------------------------------------------ checks
report = {"vehicle": C.name, "objects": {}, "total_tris": 0}
all_pts = []
for name, ob in objs.items():
    me = ob.data; me.calc_loop_triangles()
    bm = bmesh.new(); bm.from_mesh(me)
    r = {"tris": len(me.loop_triangles),
         "boundary_edges": sum(1 for e in bm.edges if e.is_boundary),
         "non_manifold_edges": sum(1 for e in bm.edges if not e.is_manifold),
         "inconsistent_normals": sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous),
         "signed_volume": round(bm.calc_volume(signed=True), 5),
         "ngons": sum(1 for f in bm.faces if len(f.verts) > 4),
         "degenerate": sum(1 for f in bm.faces if f.calc_area() < 1e-9),
         "materials": len(me.materials)}
    bm.free()
    pts = [v.co for v in me.vertices]; all_pts += pts if name != "Body_Trim" else []
    r["min"] = [round(min(p[i] for p in pts), 4) for i in range(3)]
    r["max"] = [round(max(p[i] for p in pts), 4) for i in range(3)]
    report["objects"][name] = r; report["total_tris"] += r["tris"]
everything = [v.co for ob in objs.values() for v in ob.data.vertices]
report["bounds_all"] = {"min": [round(min(p[i] for p in everything), 3) for i in range(3)],
                        "max": [round(max(p[i] for p in everything), 3) for i in range(3)]}
bx = [p for p in everything]
report["length"] = round(report["bounds_all"]["max"][1] - report["bounds_all"]["min"][1], 3)
report["height"] = round(report["bounds_all"]["max"][2], 3)
report["width_body"] = round(2 * max(abs(v.co.x) for v in objs["Body_Paint"].data.vertices), 3)
report["width_mirrors"] = round(report["bounds_all"]["max"][0] - report["bounds_all"]["min"][0], 3)
report["tire_min_z"] = min(report["objects"]["Tire_" + t]["min"][2] for t in ("FL", "FR", "RL", "RR"))
report["wheel_diameter"] = round(2 * C.wheel_r, 3)
fails = []
for n, r in report["objects"].items():
    if r["tris"] > 3000: fails.append(f"{n} over 3000 tris")
    if r["boundary_edges"] or r["non_manifold_edges"]: fails.append(f"{n} not watertight")
    if r["inconsistent_normals"] or r["signed_volume"] <= 0: fails.append(f"{n} normals")
    if r["ngons"] or r["degenerate"]: fails.append(f"{n} ngons/degenerate")
if report["total_tris"] >= 6000: fails.append("total over 6000 tris")
if abs(report["tire_min_z"]) > 1e-4: fails.append("tires do not touch Z=0")
report["fails"] = fails
with open(os.path.join(OUT, f"{C.name}_report.json"), "w") as fh: json.dump(report, fh, indent=1)
print(json.dumps({k: v for k, v in report.items() if k != "objects"}, indent=1))
for n, r in report["objects"].items(): print(f"  {n:13s} {r['tris']:5d} tris  vol {r['signed_volume']}")

# ------------------------------------------------------------------ export
bpy.ops.object.select_all(action='DESELECT')
root.select_set(True)
for ob in objs.values(): ob.select_set(True)
bpy.context.view_layer.objects.active = root
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"{C.name}.fbx"), use_selection=True, apply_unit_scale=True,
                         apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y',
                         object_types={'EMPTY', 'MESH'}, mesh_smooth_type='FACE', use_mesh_modifiers=True,
                         bake_space_transform=True, add_leaf_bones=False, path_mode='AUTO')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"{C.name}.glb"), export_format='GLB', use_selection=True,
                          export_yup=True, export_apply=True)

# ------------------------------------------------------------------ renders (stage is not exported)
if RENDER:
    stage = bpy.data.collections.new("Stage"); scene.collection.children.link(stage)
    me = bpy.data.meshes.new("Floor"); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30); bm.to_mesh(me); bm.free()
    floor = bpy.data.objects.new("Floor", me); stage.objects.link(floor)
    fm = bpy.data.materials.new("FloorMat"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin("#55585c")
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    me.materials.append(fm)
    world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]

    def light(name, kind, loc, energy, color="#ffffff", size=2.0, target=(0, 0, 0.6)):
        ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = lin(color)[:3]
        if kind == 'AREA': ld.size = size
        lo = bpy.data.objects.new(name, ld); lo.location = loc; stage.objects.link(lo)
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return lo

    cam_d = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_d); stage.objects.link(cam); scene.camera = cam

    def aim(loc, target):
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
    scene.render.image_settings.file_format = 'PNG'
    try: scene.eevee.taa_render_samples = 64
    except Exception: pass
    try: scene.view_settings.view_transform = 'AgX'
    except Exception: pass
    L = C.yr - C.yf; H = report["height"]
    studio = [light("Key", 'AREA', (-4.5, -5.0, 6.0), 1400, size=5),
              light("Fill", 'AREA', (6.0, 2.0, 3.0), 450, size=5),
              light("Rim", 'AREA', (0.5, 7.5, 3.5), 800, size=4),
              light("Top", 'AREA', (0, 0, 5.5), 300, size=6)]
    bg.inputs[0].default_value = lin("#9aa0a6"); bg.inputs[1].default_value = 0.35
    s = L / 4.4
    shots = [("render_front34.png", (-4.3 * s, -5.6 * s, 1.75 * s), (0, -0.35 * s, 0.55 * H / 1.4), 50, False),
             ("render_rear34.png", (4.4 * s, 5.5 * s, 1.85 * s), (0, 0.35 * s, 0.55 * H / 1.4), 50, False),
             ("render_side.png", (9.0, 0, H * 0.48), (0, 0, H * 0.48), 0, True)]
    for fn, loc, tgt, lens_mm, ortho in shots:
        aim(loc, tgt)
        cam_d.type = 'ORTHO' if ortho else 'PERSP'
        if ortho: cam_d.ortho_scale = L * 1.12
        else: cam_d.lens = lens_mm
        scene.render.filepath = os.path.join(OUT, fn)
        bpy.ops.render.render(write_still=True)
    # 3 AM: cold canopy light from above the pumps, dark forest world
    for l in studio: l.hide_render = True
    light("Canopy", 'AREA', (-2.6, -0.6, 4.6), 1300, color="#dcefff", size=2.5, target=(0, 0, 0.5))
    light("ForestRim", 'AREA', (4.5, 4.0, 1.8), 120, color="#4f6f99", size=4)
    if objs.get("Headlight_L"):
        for hn in ("Headlight_L", "Headlight_R"):
            objs[hn].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0
    bg.inputs[0].default_value = lin("#06080c"); bg.inputs[1].default_value = 0.4
    cam_d.type = 'PERSP'; cam_d.lens = 35
    aim((-3.2 * s, -4.6 * s, 1.45), (0.2, 0.2, 0.6))
    scene.render.filepath = os.path.join(OUT, "render_3am.png")
    bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{C.name}.blend"))
print("DONE", C.name)
