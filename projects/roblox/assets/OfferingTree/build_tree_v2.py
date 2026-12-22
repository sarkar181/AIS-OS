# Night Shift - Offering Tree v2 (2026-12-23): bigger, horned, with a burning crack in the trunk, a goat skull and a seven-point star.
# Reuses the helpers of build_offering_tree.py (v1). Everything is made here from code: nothing comes from a store.
# Run: blender -b --factory-startup --python build_tree_v2.py -- [--render] [--export]
# Units: studs. Z up, front = -Y. In Studio: (x, y, z) -> (x, z, -y). Out: out_v2/OfferingTreeV2.fbx, layout.json, preview_*.png
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_offering_tree as v1
from build_offering_tree import new_obj, tube, strip, solidify, bvh_of, tri_count, shade_smooth, uv_world, kink, frame, wrap_band
OUT = os.path.join(HERE, "out_v2")
os.makedirs(OUT, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
rng = random.Random(666 + 7)
v1.rng = rng
V = Vector


def smooth_path(pts, per=5):
    """Catmull-Rom through (x, y, z, r) points."""
    out = []
    P = [V(p[:3]) for p in pts]; R = [p[3] for p in pts]
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
        for k in range(per):
            t = k / per
            q = 0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
            out.append((q, R[i] + (R[i + 1] - R[i]) * t))
    out.append((P[-1], R[-1]))
    return out


def rtube(bm, path, sides=8, knob=0.0, ridges=0, cap=True):
    """Tapered tube along [(Vector, radius)], knob = random swelling, ridges = rings (horns)."""
    pts = [p for p, r in path]; rad = [r for p, r in path]
    d0 = (pts[1] - pts[0]).normalized()
    _, u, v = frame(d0)
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (u - d * u.dot(d)).normalized(); v = d.cross(u).normalized()
        r = rad[i] * (1 + (rng.uniform(-knob, knob) if knob else 0))
        if ridges and i % 2:
            r *= 1.16
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / sides) + v * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if cap:
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])


# ---------------------------------------------------------------- the tree
class T2(v1.Tree):
    pass


def grow():
    t = T2(); s = t.main
    base = s.add((0, 0, -1.0), 4.3); s.root = base
    trunk = s.chain(base, [(0.1, 0.1, 0.9, 3.6), (0.5, 0.0, 3.4, 2.85), (0.35, -0.2, 6.6, 2.5), (-0.45, 0.0, 10.0, 2.35),
                           (-0.35, 0.2, 13.2, 2.25), (0.05, 0.0, 16.2, 2.05)])
    fork = trunk[-1]
    # roots: long knuckled fingers. The two front ones reach round the altar like arms
    for ang, ln in [(-160, 7.5), (165, 8.0), (128, 7.2), (92, 8.2), (55, 7.4), (18, 8.0), (-18, 7.2)]:
        a = math.radians(ang + rng.uniform(-5, 5)); d = V((math.cos(a), math.sin(a), 0)); side = V((-d.y, d.x, 0)) * rng.uniform(-1.2, 1.2)
        q = lambda f, z, r, sw: (d.x * f + side.x * sw, d.y * f + side.y * sw, z, r)
        s.chain(trunk[1], [q(3.4, 0.75, 1.5, 0), q(3.4 + ln * 0.33, 0.55, 1.0, 0.6), q(3.4 + ln * 0.62, 0.3, 0.72, 0.2), q(3.4 + ln, -0.7, 0.35, 0.8)])
    for sx in (-1, 1):
        s.chain(trunk[1], [(sx * 3.3, -1.9, 0.8, 1.35), (sx * 4.9, -4.4, 0.55, 0.95), (sx * 5.1, -7.0, 0.35, 0.7), (sx * 4.0, -9.4, 0.12, 0.45), (sx * 2.9, -10.6, -0.5, 0.25)])
    nodes = []

    def limb(start, pts):
        ids = s.chain(start, [(x + rng.uniform(-.35, .35), y + rng.uniform(-.35, .35), z + rng.uniform(-.3, .3), r) for x, y, z, r in pts])
        nodes.append(ids); return ids
    # the horns: out, up and back in
    hornL = limb(fork, [(-3.2, 0.1, 18.6, 1.5), (-7.2, 0.4, 21.4, 1.25), (-10.8, 0.5, 25.8, 1.02), (-12.2, 0.2, 31.2, 0.8), (-10.8, -0.3, 36.6, 0.55), (-7.6, -0.6, 40.6, 0.26)])
    hornR = limb(fork, [(3.0, 0.0, 18.9, 1.5), (7.0, 0.2, 21.0, 1.25), (11.2, 0.0, 24.8, 1.02), (13.4, -0.4, 30.0, 0.8), (12.4, -0.6, 35.4, 0.55), (9.6, -0.9, 39.4, 0.26)])
    # the arms: they reach forward over whoever stands at the altar
    armL = limb(trunk[5], [(-4.0, -1.0, 14.6, 1.25), (-8.2, -2.6, 16.6, 1.02), (-11.0, -6.2, 16.2, 0.82), (-10.2, -10.4, 14.0, 0.62), (-8.4, -12.8, 12.6, 0.42)])
    armR = limb(trunk[4], [(3.9, -0.8, 11.8, 1.25), (8.0, -2.0, 14.0, 1.02), (11.6, -4.8, 14.9, 0.82), (12.2, -9.0, 13.6, 0.62), (10.6, -12.0, 11.9, 0.42)])
    # the rest, crooked and mostly behind
    others = [limb(fork, [(0.4, 1.8, 19.6, 1.3), (-1.0, 3.2, 24.0, 1.0), (0.6, 4.4, 28.6, 0.75), (-0.8, 4.0, 33.2, 0.4)]),
              limb(trunk[5], [(-2.4, 3.2, 15.6, 1.0), (-6.0, 6.8, 18.2, 0.8), (-8.0, 10.0, 22.2, 0.5), (-11.0, 11.0, 24.6, 0.28)]),
              limb(trunk[4], [(3.0, 3.0, 12.6, 1.0), (7.4, 5.6, 15.0, 0.78), (10.4, 9.0, 19.6, 0.5), (14.2, 9.6, 21.8, 0.28)]),
              limb(trunk[4], [(-3.6, 1.4, 11.2, 0.9), (-8.6, 2.2, 11.6, 0.7), (-13.0, 1.2, 13.4, 0.5), (-17.0, 1.8, 12.6, 0.28)])]
    t.limb_nodes = nodes
    # claws: five long curled fingers on each arm
    claws = []
    for ids, sx in ((armL, -1), (armR, 1)):
        tip = s.pts[ids[-1]]; d = (tip - s.pts[ids[-2]]).normalized()
        for k in range(5):
            f = (k - 2) / 2
            o = V((f * 1.9, -1.4 - 0.5 * (1 - abs(f)), 0.5 - 0.5 * abs(f)))
            claws.append(smooth_path([(*tip, 0.3), *[(*(tip + V((o.x * m, o.y * m2, z))), r) for m, m2, z, r in
                                                       ((0.6, 0.7, 0.45, 0.24), (1.15, 1.6, 0.25, 0.19), (1.35, 2.2, -1.3 + 0.35 * abs(f), 0.13), (1.15, 2.1, -3.0 + 0.7 * abs(f), 0.03))]], 3))
    # secondary branches + twigs
    for ids in (hornL, hornR, *others):
        for k in range(2, len(ids)):
            p = s.pts[ids[k]]; pd = (p - s.pts[ids[k - 1]]).normalized()
            for _ in range(2 if k == len(ids) - 1 else 1):
                t.secondary(p, kink(pd, 55, 0.2), rng.uniform(4.5, 7.5) * (0.7 + 0.4 * s.rad[ids[k]]), max(0.17, s.rad[ids[k]] * 0.5))
    for ids in (armL, armR):
        for k in (2, 3):
            p = s.pts[ids[k]]
            t.secondary(p, kink((V((p.x, 0, 0)).normalized() + V((0, 0, .6))).normalized(), 35, 0.2), rng.uniform(4, 6), 0.34)
    return t, trunk, claws, (armL, armR), nodes


def surface(bvh, u, z, yaw=-90):
    a = math.radians(yaw); n = V((math.cos(a), math.sin(a), 0)); tv = V((-n.y, n.x, 0))
    h = bvh.ray_cast(n * 9 + tv * u + V((0, 0, z)), -n, 12)
    return (h[0], h[1]) if h[0] is not None else (None, None)


def build():
    v1.clear(); v1.mats(); M = v1.MAT
    M["dark"] = v1.material("Dark", "#050404"); M["ember"] = v1.material("Ember", "#ff5a1e"); M["horn"] = v1.material("Horn", "#3a322a")
    M["stick"] = v1.material("Stick", "#6b5a45"); M["sign"] = v1.material("Sign", "#4a0f0c")
    layout = {"objects": {}, "talismans": [], "charms": [], "effigies": [], "colliders": []}
    T, trunk_ids, claws, arms, nodes = grow()
    trunk = T.main.build("Trunk", M["bark"], subsurf=2)
    v1.bark_displace(trunk, strength=0.5, scale=0.34, stretch=6.0, seed=1)
    v1.bark_displace(trunk, strength=0.8, scale=1.6, stretch=1.3, seed=5)
    v1.decimate_to(trunk, 14000)
    lb = v1.build_tubes(T.mid, "Limbs", M["bark"], 7)
    cb = bmesh.new()
    for c in claws: rtube(cb, c, sides=7, knob=0.12)
    clawob = new_obj("Claws", cb, M["bark"])
    tw = v1.build_tubes(T.twig, "Twigs", M["bark"], 3)
    bvh = bvh_of(trunk)
    allb = bvh_of(trunk, lb)
    P, R = T.main.pts, T.main.rad

    # ---- the burning crack: it runs up the trunk from the roots and forks, like the tree split from inside
    z0, z1 = 1.2, 9.6
    def crack(pts, name_w):
        """pts = [(u, z, half width)]: jagged strips laid on the bark; returns (charred edge, glowing core) rows."""
        out = []
        for i in range(len(pts) - 1):
            (u0, za, w0), (u1, zb, w1) = pts[i], pts[i + 1]
            n = max(2, int(math.hypot(u1 - u0, zb - za) / 0.3))
            for k in range(n + (i == len(pts) - 2)):
                t = k / n; j = rng.uniform(-.11, .11)
                out.append((u0 + (u1 - u0) * t + j, za + (zb - za) * t, (w0 + (w1 - w0) * t) * rng.uniform(.7, 1.3)))
        return out
    MAIN = [(0.5, 1.0, .12), (0.1, 2.3, .3), (0.75, 3.5, .34), (-0.05, 4.8, .52), (0.55, 5.7, .42), (-0.35, 6.9, .46), (0.1, 7.9, .26), (-0.3, 9.6, .04)]
    SIDE = [[(0.7, 3.5, .2), (1.5, 4.2, .16), (1.45, 5.0, .1), (2.0, 5.9, .02)], [(-0.05, 4.8, .22), (-0.95, 5.5, .17), (-1.0, 6.4, .1), (-1.6, 7.3, .02)],
            [(0.1, 2.3, .18), (-0.8, 2.0, .14), (-1.5, 1.2, .03)], [(-0.3, 6.9, .16), (0.7, 7.5, .11), (0.95, 8.5, .02)]]
    lines = [crack(MAIN, 1)] + [crack(q, 1) for q in SIDE]
    def lay(name, k, off, mat, extra=0.0):
        bm = bmesh.new()
        for ln in lines:
            prev = None
            for u, z, w in ln:
                row = []
                for f in (-1, 0, 1):
                    p, n = surface(bvh, u + f * (w * k + extra * min(1, w * 6)), z)
                    if p is None: p, n = V((u + f * w, -2.6, z)), V((0, -1, 0))
                    row.append(bm.verts.new(p + n * off))
                if prev:
                    for a_ in range(2): bm.faces.new((prev[a_], prev[a_ + 1], row[a_ + 1], row[a_]))
                prev = row
        return new_obj(name, bm, mat)
    maw = lay("CrackChar", 1.0, 0.06, M["dark"], extra=0.16)
    glow = lay("CrackGlow", 0.42, 0.10, M["ember"])
    splin = bmesh.new()   # bark torn outward along both edges
    for ln in lines[:3]:
        for u, z, w in ln[1:-1]:
            for sg in (-1, 1):
                if rng.random() < .35: continue
                p, n = surface(bvh, u + sg * (w + .17), z)
                if p is None: continue
                L = rng.uniform(.35, .95); tipv = p + n * rng.uniform(.18, .45) + V((sg * rng.uniform(.0, .3), 0, L * rng.choice((1, 1, -.6))))
                rtube(splin, [(p - n * .1, .15), (p.lerp(tipv, .55) + n * .06, .09), (tipv, .01)], sides=5)
    lipob = new_obj("CrackSplinters", splin, M["bark"])

    # ---- the star of the seven: sticks lashed to the trunk, the goat skull in the middle
    sc = V((-0.25, 0, 13.1)); SR = 3.7
    fy = min((surface(bvh, u, 13.1)[0] or V((0, -2.2, 0))).y for u in (-0.8, 0, 0.8)) - 0.22
    tip = lambda k: V((sc.x + math.sin(2 * math.pi * k / 7) * SR, fy, sc.z + math.cos(2 * math.pi * k / 7) * SR))
    st = bmesh.new(); rp = bmesh.new()
    for k in range(7):
        a, b = tip(k), tip(k + 3); d = (b - a).normalized(); y = V((0, -0.05 * k, 0))
        a2, b2 = a - d * rng.uniform(.3, .7) + y, b + d * rng.uniform(.3, .7) + y
        side = V((d.z, 0, -d.x))
        rtube(st, [(a2, 0.08), (a2.lerp(b2, .3) + side * rng.uniform(-.1, .1), 0.13), (a2.lerp(b2, .7) + side * rng.uniform(-.1, .1), 0.12), (b2, 0.06)], sides=6, knob=.12)
        c = tip(k)
        for j in range(4):
            ring = [c + V((math.cos(q) * .2, -0.12 + math.sin(q) * .24, (j - 1.5) * .09 + math.sin(q * 2) * .03)) for q in [2 * math.pi * m / 8 for m in range(9)]]
            tube(rp, ring, 0.035, sides=4)
        for j in range(2):  # frayed ends
            e = c + V((rng.uniform(-.1, .1), -.25, -.1)); tube(rp, [e, e + V((rng.uniform(-.15, .15), -.05, -.45)), e + V((rng.uniform(-.2, .2), 0, -rng.uniform(.8, 1.4)))], .025, sides=4)
    hoop = [(sc + V((math.sin(q) * (SR + rng.uniform(-.08, .08)), fy - sc.y + .06, math.cos(q) * (SR + rng.uniform(-.08, .08)))), 0.085) for q in [2 * math.pi * m / 40 for m in range(41)]]
    rtube(st, hoop, sides=5, knob=.15, cap=False)
    stick = new_obj("StarSticks", st, M["stick"]); starrope = new_obj("StarRope", rp, M["rope"])

    # goat skull, hung nose down: lofted along the face, then the eye sockets and the nose are cut out of it for real
    S = 1.5; so = V((sc.x, fy - 0.8, sc.z + 0.9))
    prof = [(0.42, .2, .14, .2), (.28, .5, .36, .14), (0.05, .66, .5, .06), (-.25, .7, .56, 0), (-.5, .8, .56, -.02), (-.75, .84, .52, -.02), (-1.0, .68, .47, -.03), (-1.3, .47, .42, -.05), (-1.7, .37, .37, -.05),
            (-2.15, .32, .31, -.03), (-2.6, .3, .25, 0), (-2.95, .27, .18, .04), (-3.15, .16, .1, .07)]
    sk = bmesh.new(); rings = []; seg = 24
    for z, w, d, cy in prof:
        rg = []
        for k in range(seg):
            q = 2 * math.pi * k / seg; x, y = math.sin(q), -math.cos(q)
            sq = (abs(x) ** 3 + abs(y) ** 3) ** (-1 / 3)          # squarer than an ellipse: a flat brow and flat cheeks
            sq = 1 + (sq - 1) * .55
            rg.append(sk.verts.new(so + S * V((x * w * sq, cy + y * d * sq + (.05 if abs(x) < .15 and y < 0 and -2.2 < z < -.2 else 0), z))))
        rings.append(rg)
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            j = (k + 1) % seg; sk.faces.new((a[k], a[j], b[j], b[k]))
    sk.faces.new(rings[0]); sk.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(sk, faces=sk.faces)
    skull = new_obj("GoatSkull", sk, M["bone"])
    mod = skull.modifiers.new("ss", "SUBSURF"); mod.levels = 1; v1.apply_all(skull)
    cut = bmesh.new()
    for sgx in (-1, 1):   # slanted sockets: high outside, low inside = a glare
        rot = Matrix.Rotation(sgx * math.radians(-24), 4, 'Y') @ Matrix.Rotation(sgx * math.radians(38), 4, 'Z')
        bmesh.ops.create_uvsphere(cut, u_segments=14, v_segments=10, radius=1, matrix=Matrix.Translation(so + S * V((sgx * .56, -.47, -.62))) @ rot @ Matrix.Diagonal((S * .3, S * .34, S * .21, 1)))
        # the nose: two long drops that lean together at the top
        bmesh.ops.create_uvsphere(cut, u_segments=10, v_segments=8, radius=1, matrix=Matrix.Translation(so + S * V((sgx * .115, -.3, -2.55))) @ Matrix.Rotation(sgx * math.radians(9), 4, 'Y') @ Matrix.Diagonal((S * .085, S * .2, S * .42, 1)))
    cutter = new_obj("Cutter", cut, M["dark"])
    bo = skull.modifiers.new("cut", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = cutter; bo.solver = "EXACT"; v1.apply_all(skull)
    bpy.data.objects.remove(cutter)
    # brow plates, cheek bones, a cracked seam and the upper teeth
    ex = bmesh.new()
    for sgx in (-1, 1):
        rtube(ex, [(so + S * V((sgx * x, y, z)), S * r) for x, y, z, r in ((.16, -.55, -.62, .05), (.38, -.6, -.42, .085), (.66, -.5, -.3, .1), (.88, -.24, -.42, .08))], sides=7, knob=.08)
        rtube(ex, [(so + S * V((sgx * x, y, z)), S * r) for x, y, z, r in ((.88, -.2, -.5, .07), (.86, -.3, -.85, .075), (.66, -.38, -1.12, .07), (.42, -.3, -1.45, .04))], sides=7, knob=.08)
        for i in range(7):
            q = so + S * V((sgx * (.27 + .012 * i), .1 - .01 * i, -2.75 + .17 * i)); rtube(ex, [(q, S * .05), (q + S * V((sgx * .1, .06, -.03)), S * .045), (q + S * V((sgx * .13, .2, -.06)), S * .02)], sides=5)
    exo = new_obj("SkullBones", ex, M["bone"])
    sd = bmesh.new()   # black behind the holes, so nothing shows through
    for sgx in (-1, 1):
        bmesh.ops.create_uvsphere(sd, u_segments=10, v_segments=7, radius=1, matrix=Matrix.Translation(so + S * V((sgx * .48, -.22, -.63))) @ Matrix.Diagonal((S * .26, S * .16, S * .2, 1)))
        bmesh.ops.create_uvsphere(sd, u_segments=8, v_segments=6, radius=1, matrix=Matrix.Translation(so + S * V((sgx * .11, -.17, -2.55))) @ Matrix.Diagonal((S * .09, S * .09, S * .38, 1)))
    sock = new_obj("GoatSockets", sd, M["dark"])
    ey = bmesh.new()
    for sgx in (-1, 1):
        bmesh.ops.create_uvsphere(ey, u_segments=8, v_segments=6, radius=S * .04, matrix=Matrix.Translation(so + S * V((sgx * .47, -.47, -.64))) @ Matrix.Diagonal((1.6, .6, .8, 1)))
    eyes = new_obj("GoatEyes", ey, M["ember"])
    hb = bmesh.new()
    for sgx in (-1, 1):
        pth = smooth_path([(*(so + S * V((sgx * x, y, z))), S * r) for x, y, z, r in ((.3, .06, .12, .25), (.55, .0, .95, .25), (1.25, -.08, 1.8, .22), (2.3, -.18, 2.1, .175), (3.15, -.36, 1.55, .125), (3.35, -.6, .6, .08), (2.85, -.85, -.1, .015))], 7)
        rtube(hb, pth, sides=10, ridges=1)
    horns = new_obj("GoatHorns", hb, M["horn"])

    # ---- cloth, rope wraps
    c1 = bmesh.new()
    for (z, w, tl) in ((10.4, 1.0, .5),):
        c = V((0, 0, z)); wrap_band(c1, bvh, c, V((0.05, 0, 1)), width=w, tilt=tl, off=.09)
    for ids in nodes[:4]:
        a_, b_ = P[ids[1]], P[ids[2]]; wrap_band(c1, bvh, a_.lerp(b_, .4), b_ - a_, width=.8, tilt=.18, off=.06)
    def under(p, r):
        h = allb.ray_cast(p + V((0, 0, .02)), V((0, 0, -1)), r + 1.5); return (h[0] if h[0] is not None else p - V((0, 0, r))) + V((0, 0, .05))
    spots = []
    for ids in nodes:
        for k in range(1, len(ids) - 1):
            for f in (.25, .75):
                p = P[ids[k]].lerp(P[ids[k + 1]], f); spots.append((p, (R[ids[k]] + R[ids[k + 1]]) / 2))
    rng.shuffle(spots)
    for p, r in spots[:26]:
        if p.z < 9: continue
        t0 = under(p, r)
        for _ in range(rng.choice((2, 3, 4))):
            strip(c1, t0 + V((rng.uniform(-.25, .25), rng.uniform(-.25, .25), 0)), rng.uniform(1.4, 4.6), width=rng.uniform(.14, .3), twist=rng.uniform(-.9, .9), sway=rng.uniform(.03, .2))
    cloth = new_obj("Cloth", c1, M["cloth"]); solidify(cloth, .04)
    rb = bmesh.new()
    for (p, r) in random.Random(7).sample(T.hang, min(9, len(T.hang))):
        for turn in range(3):
            tube(rb, [p + V((math.cos(a) * (r + .06), math.sin(a) * (r + .06), turn * .09 + k * .009 - .1)) for k, a in enumerate([2 * math.pi * m / 10 for m in range(11)])], .035, sides=5)
    ropes = new_obj("RopeWraps", rb, M["rope"])

    # ---- seven stick dolls hang under the arms and low limbs (one mesh, cloned in Studio; pivot = top of the string)
    eb = bmesh.new()
    def stickp(a, b, r): rtube(eb, [(V(a), r), (V(a).lerp(V(b), .5) + V((rng.uniform(-.04, .04), 0, 0)), r * 1.1), (V(b), r * .7)], sides=5)
    Zt = -1.6
    tube(eb, [V((0, 0, 0)), V((.02, 0, -.8)), V((0, 0, Zt + .1))], .025, sides=4)
    for dx in (-.05, .05): stickp((dx, 0, Zt + .15), (dx * 1.5, 0, Zt - 1.25), .06)          # spine
    stickp((-.72, 0, Zt - .28), (.72, 0, Zt - .42), .055); stickp((-.68, .05, Zt - .42), (.7, .05, Zt - .3), .045)  # arms
    for sg in (-1, 1): stickp((sg * .05, 0, Zt - 1.1), (sg * .52, 0, Zt - 2.15), .055); stickp((sg * .7, 0, Zt - .35), (sg * .95, 0, Zt - .85), .035)
    ringp = [V((math.cos(a) * .24, 0, Zt + .12 + math.sin(a) * .28)) for a in [2 * math.pi * m / 10 for m in range(11)]]; tube(eb, ringp, .045, sides=5)
    for (z, h) in ((-.35, .34), (-1.12, .24)):
        for j in range(4): tube(eb, [V((math.cos(a) * .15, math.sin(a) * .15, Zt + z + (j - 1.5) * h / 4 + math.sin(a) * .05)) for a in [2 * math.pi * m / 7 for m in range(8)]], .03, sides=4)
    eff = new_obj("Effigy", eb, M["stick"])
    cand = []
    for ids in list(arms) + nodes[4:]:
        for k in range(1, len(ids) - 1):
            p = P[ids[k]].lerp(P[ids[k + 1]], .55); r = (R[ids[k]] + R[ids[k + 1]]) / 2
            if p.z > 11 and p.z < 22: cand.append(under(p, r))
    cand.sort(key=lambda p: p.y)
    pick = []
    for p in cand:
        if all((p - q).length > 3.2 for q in pick): pick.append(p)
        if len(pick) == 7: break
    layout["effigies"] = [[p.x, p.y, p.z, rng.uniform(-40, 40)] for p in pick]
    hang = [(under(p, r)) for p, r in T.hang if p.z > 12]; rng.shuffle(hang)
    layout["talismans"] = [[p.x, p.y, p.z, rng.uniform(0, 360)] for p in hang[:9]]
    layout["charms"] = [[p.x, p.y, p.z, rng.uniform(0, 360)] for p in hang[9:17]]

    # ---- the sign on the ground: the same star, ash and old red. Centre at the origin of its own object
    gb = bmesh.new(); GR = 4.4
    def line(a, b, w):
        n = 14; d = (b - a).normalized(); s_ = V((-d.y, d.x, 0)); prev = None
        for i in range(n + 1):
            q = a.lerp(b, i / n) + s_ * rng.uniform(-.03, .03); ww = w * rng.uniform(.55, 1.15)
            row = (gb.verts.new(q - s_ * ww), gb.verts.new(q + s_ * ww))
            if prev and rng.random() > .06: gb.faces.new((prev[0], row[0], row[1], prev[1]))
            prev = row
    tg = lambda k: V((math.sin(2 * math.pi * k / 7) * GR, math.cos(2 * math.pi * k / 7) * GR, 0))
    for k in range(7): line(tg(k), tg(k + 3), .085)
    for rad_, w in ((GR + .12, .09), (GR + .62, .05)):
        for i in range(28): line(V((math.sin(2 * math.pi * i / 28) * rad_, math.cos(2 * math.pi * i / 28) * rad_, 0)), V((math.sin(2 * math.pi * (i + 1) / 28) * rad_, math.cos(2 * math.pi * (i + 1) / 28) * rad_, 0)), w)
    for k in range(7):  # a small mark between the points
        a = 2 * math.pi * (k + .5) / 7; c = V((math.sin(a) * (GR + .37), math.cos(a) * (GR + .37), 0)); r_ = V((math.sin(a), math.cos(a), 0)); s_ = V((r_.y, -r_.x, 0))
        line(c - r_ * .16, c + r_ * .16, .03); line(c - s_ * .12 - r_ * .05, c + s_ * .12 - r_ * .05, .03)
    for f in gb.faces:
        f.normal_update()
        if f.normal.z < 0: f.normal_flip()
    me = bpy.data.meshes.new("GroundSign"); gb.to_mesh(me); gb.free(); me.materials.append(M["sign"])
    sign = bpy.data.objects.new("GroundSign", me); bpy.context.scene.collection.objects.link(sign)
    layout["sign_radius"] = GR
    layout["skull"] = list(so); layout["maw"] = [0, fy - .6, 5.2]

    for za, zb in ((0, 4), (4, 10), (10, 16.5)):
        rr = max(R[i] for i in trunk_ids if za <= P[i].z <= zb); layout["colliders"].append({"z0": za, "z1": zb, "r": rr * .95})
    every = [trunk, lb, clawob, tw, maw, glow, lipob, stick, starrope, skull, exo, sock, eyes, horns, cloth, ropes, eff, sign]
    for ob in every:
        shade_smooth(ob, 45); uv_world(ob, 7.0 if ob.name in ("Trunk", "Limbs", "Twigs", "Claws", "CrackSplinters") else 3.0)
    tot = 0
    for ob in every:
        bb = [V(c) for c in ob.bound_box]; lo = [min(v[i] for v in bb) for i in range(3)]; hi = [max(v[i] for v in bb) for i in range(3)]
        layout["objects"][ob.name] = {"tris": tri_count(ob), "min": lo, "max": hi}; tot += tri_count(ob)
    layout["total"] = tot
    json.dump(layout, open(os.path.join(OUT, "layout.json"), "w"), indent=1)
    print("TRIS", tot, {k: v["tris"] for k, v in layout["objects"].items()})
    return every, layout


def render(every, layout):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_shadows = True
    w = bpy.data.worlds.new("w"); w.color = (.09, .1, .14); sc.world = w
    v1.MAT["bark"].diffuse_color = (.3, .25, .21, 1)
    sc.render.resolution_x = sc.render.resolution_y = 1000
    e = bpy.data.objects["Effigy"]
    for x, y, z, r in layout["effigies"]:
        c = e.copy(); c.location = (x, y, z); c.rotation_euler = (0, 0, math.radians(r)); sc.collection.objects.link(c)
    e.hide_render = True
    s = bpy.data.objects["GroundSign"]; s.location = (0, -11.5, .05)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60); new_obj("Ground", bm, v1.material("G", "#33382f"))
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
    for name, loc, tgt, lens in (("front", (0, -62, 9), (0, 0, 19), 40), ("player", (1.5, -24, 5), (0, 0, 11), 24), ("skull", (3, -14, 9), (-.2, -2, 12), 40), ("crack", (1.5, -14, 5), (0, -2, 5.4), 36), ("side", (48, -30, 10), (0, -2, 18), 40)):
        cd.lens = lens; cam.location = loc; cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, f"preview_{name}.png"); bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    every, layout = build()
    if "--export" in ARGS:
        for o in bpy.context.view_layer.objects: o.select_set(o in every)
        bpy.context.view_layer.objects.active = every[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "OfferingTreeV2.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                                 apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", bake_space_transform=True)
    if "--render" in ARGS: render(every, layout)
