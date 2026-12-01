# Retarget one stride of a Rokoko mocap walk onto the Lamplighter rig (rotations only, in place).
# blender -b --factory-startup --python retarget_walk.py -- <fbx> <out.json>
# Output rotations are in the rig's space (Roblox basis: +X right, +Y up, -Z forward), as DELTAS around the
# stride's average pose, parent-relative per rig joint, so the rig keeps its own rest pose and proportions.
import bpy, sys, json, math
from mathutils import Vector, Matrix, Quaternion

args = sys.argv[sys.argv.index("--") + 1:]
fbx, out = args[0], args[1]
SAMPLES = 32

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx, automatic_bone_orientation=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
sc = bpy.context.scene
f0, f1 = [int(v) for v in arm.animation_data.action.frame_range]
PB = arm.pose.bones
MW = arm.matrix_world

def wpos(name):
    return MW @ PB[name].head
def wrot(name):
    return (MW.to_3x3() @ PB[name].matrix.to_3x3()).normalized()

# character frame from the hips: right = RightThigh - LeftThigh, up = world Z, forward = up x right
def char_frame():
    right = wpos("RightThigh") - wpos("LeftThigh")
    right.z = 0
    right.normalize()
    up = Vector((0, 0, 1))
    fwd = up.cross(right).normalized()
    return Matrix((right, fwd, up)).transposed()  # columns = right, fwd, up

# char frame (r, f, u) -> Roblox (+X right, -Z forward, +Y up)
B = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).transposed()
B = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
# columns of B: image of r, f, u
B = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
B = Matrix.Identity(3)
B[0][0], B[1][0], B[2][0] = 1, 0, 0     # r -> +X
B[0][1], B[1][1], B[2][1] = 0, 0, -1    # f -> -Z
B[0][2], B[1][2], B[2][2] = 0, 1, 0     # u -> +Y
Binv = B.inverted()

# ---- 1. find a clean stride: left foot height peaks (swing) in the steady middle of the take ----
heights = []
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    heights.append(wpos("LeftFoot").z)
lo, hi = min(heights), max(heights)
thr = lo + 0.45 * (hi - lo)
peaks = [i for i in range(1, len(heights) - 1) if heights[i] > thr and heights[i] >= heights[i - 1] and heights[i] > heights[i + 1]]
# collapse near-duplicate peaks
clean = []
for p in peaks:
    if not clean or p - clean[-1] > 20:
        clean.append(p)
periods = [b - a for a, b in zip(clean, clean[1:])]
med = sorted(periods)[len(periods) // 2]
mid = len(clean) // 2
best = min(range(len(periods)), key=lambda i: abs(periods[i] - med) + 0.2 * abs(i - mid))
a = f0 + clean[best]
b = f0 + clean[best + 1]
period_s = (b - a) / 60.0

# ---- 2. sample the stride (plus the exact end, for loop correction) ----
BONES = ["Hips", "Spine2", "Spine3", "Neck", "Head", "LeftArm", "LeftForeArm", "LeftHand", "RightArm", "RightForeArm",
         "RightHand", "LeftThigh", "LeftShin", "LeftFoot", "RightThigh", "RightShin", "RightFoot"]
def q_of(m3):
    return m3.to_quaternion().normalized()
frames = [a + (b - a) * k / SAMPLES for k in range(SAMPLES + 1)]
rot = {n: [] for n in BONES}
hips = []
for fr in frames:
    sc.frame_set(int(fr), subframe=fr - int(fr))
    F = char_frame()
    Fi = F.inverted()
    for n in BONES:
        rot[n].append(q_of(B @ (Fi @ wrot(n)) @ Binv))
    hp = Fi @ (wpos("Hips") - Vector((0, 0, 0)))
    hips.append(B @ hp)

def qmean(qs):
    ref = qs[0]
    acc = Quaternion((0, 0, 0, 0))
    for q in qs:
        q2 = q if ref.dot(q) >= 0 else -q
        acc = Quaternion((acc.w + q2.w, acc.x + q2.x, acc.y + q2.y, acc.z + q2.z))
    return acc.normalized()

# deltas around the stride's mean pose (world/char space)
D = {}
for n in BONES:
    m = qmean(rot[n][:SAMPLES]).inverted()
    D[n] = [(q @ m).normalized() for q in rot[n]]
# torso = halfway between pelvis and chest
D["Torso"] = [D["Hips"][i].slerp(D["Spine3"][i], 0.5) for i in range(SAMPLES + 1)]

# rig joint -> (driving bone, parent bone). Mapped by PHYSICAL side: the rig's *R joints sit on the
# character's left (-X, lantern hand), so mocap Left* drives rig *R.
MAP = {
    "RootJoint": ("Torso", None),
    "Neck": ("Neck", "Torso"), "HeadJoint": ("Head", "Neck"),
    "ShoulderR": ("LeftArm", "Torso"), "ElbowR": ("LeftForeArm", "LeftArm"), "WristR": ("LeftHand", "LeftForeArm"),
    "ShoulderL": ("RightArm", "Torso"), "ElbowL": ("RightForeArm", "RightArm"), "WristL": ("RightHand", "RightForeArm"),
    "HipR": ("LeftThigh", "Torso"), "KneeR": ("LeftShin", "LeftThigh"), "AnkleR": ("LeftFoot", "LeftShin"),
    "HipL": ("RightThigh", "Torso"), "KneeL": ("RightShin", "RightThigh"), "AnkleL": ("RightFoot", "RightShin"),
}
result = {"period": period_s, "samples": SAMPLES, "frames": [a, b], "joints": {}, "hips": []}
for j, (bone, parent) in MAP.items():
    seq = []
    for i in range(SAMPLES + 1):
        q = D[bone][i] if parent is None else (D[parent][i].inverted() @ D[bone][i]).normalized()
        seq.append(q)
    # loop correction: spread the end-vs-start mismatch over the stride so it never snaps
    err = (seq[SAMPLES] @ seq[0].inverted()).normalized()
    fixed = []
    for i in range(SAMPLES):
        corr = Quaternion().slerp(err, i / SAMPLES).inverted()
        q = (corr @ seq[i]).normalized()
        fixed.append([round(q.w, 5), round(q.x, 5), round(q.y, 5), round(q.z, 5)])
    result["joints"][j] = fixed
# hips bob/sway around the mean (metres, Roblox basis), forward travel removed
mean = Vector((0, 0, 0))
for v in hips[:SAMPLES]:
    mean += v
mean /= SAMPLES
drift = hips[SAMPLES] - hips[0]
for i in range(SAMPLES):
    v = hips[i] - mean - drift * (i / SAMPLES - 0.5)
    result["hips"].append([round(v.x, 4), round(v.y, 4), 0.0])
result["hipHeight"] = round(sum(h.z for h in [wpos("Hips")]) , 3)
with open(out, "w") as f:
    json.dump(result, f)
print("STRIDE frames", a, b, "period", round(period_s, 2), "s; peaks", len(clean), "median", med)
