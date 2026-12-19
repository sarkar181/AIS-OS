"""Night Shift first-person hands: meshes_v3.txt (slim gloves with cuffs, finger bones, weights, slim sleeves) to
NightShift_Hands.glb. Two skinned hands (15 finger/hand bones + Fore, the forearm, for the cuff), two plain sleeves.
Grip poses are in grips.txt."""
import json, struct, numpy as np, pathlib
here = pathlib.Path(__file__).parent
M, cur = {}, None
for line in (here/'meshes_v3.txt').read_text().splitlines():
    t = line.split()
    if t[0] == 'mesh': cur = M[t[1]] = dict(b=[], v=[], t=[], f=[], rel=None)
    elif t[0] == 'bone': cur['b'].append((t[1], None if t[2] == '-' else t[2], np.array(t[3:], float)))
    elif t[0] == 'rel': cur['rel'] = np.array(t[1:], float)
    elif t[0] == 'v': cur['v'].append((np.array(t[1:4], float), [(t[i], float(t[i+1])) for i in range(4, len(t), 2)]))
    elif t[0] == 't': cur['t'].append([float(x) for x in t[1:]])
    elif t[0] == 'f': cur['f'].append([tuple(int(x)-1 for x in c.split('/')) for c in t[1:]])
buf, views, accs, nodes, meshes, skins, roots = bytearray(), [], [], [], [], [], []
def acc(a, ct, ty, mm=False):
    while len(buf) % 4: buf.append(0)
    views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes)); buf.extend(a.tobytes())
    d = dict(bufferView=len(views)-1, componentType=ct, count=len(a), type=ty)
    if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    accs.append(d); return len(accs)-1
def mat(c):
    m = np.eye(4); m[:3, 3] = c[:3]; m[:3, :3] = c[3:].reshape(3, 3); return m
for name, s in M.items():
    P = np.array([v[0] for v in s['v']]); F = np.array([[c[0] for c in f] for f in s['f']])
    N = np.zeros_like(P); fn = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]])
    for i in range(3): np.add.at(N, F[:, i], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    ids, corners = {}, []
    tri = []
    for f in s['f']:
        for c in f:
            if c not in ids: ids[c] = len(corners); corners.append(c)
            tri.append(ids[c])
    vi = [c[0] for c in corners]; mid = (P.min(0)+P.max(0))/2
    att = dict(POSITION=acc((P[vi]-(0 if s['b'] else mid)).astype('<f4'), 5126, 'VEC3', True), NORMAL=acc(N[vi].astype('<f4'), 5126, 'VEC3'),
               TEXCOORD_0=acc(np.array([s['t'][c[1]] for c in corners], '<f4'), 5126, 'VEC2'))
    node = dict(name=name, mesh=len(meshes))
    if s['b']:
        pre = name[0] + '_'; wrist = np.array([1., 0, 0, 0])
        rel = mat(s['rel']); fore = np.eye(4); fore[:3, 3] = [P[:, 0].mean(), P[:, 1].max()-.1, P[:, 2].mean()]  # any rest place works, the cuff only needs the offset
        B = s['b'] + [('Fore', 'Hand', np.concatenate([fore[:3, 3], np.eye(3).flatten()]))]
        idx = {b[0]: i for i, b in enumerate(B)}; world = [mat(b[2]) for b in B]; base = len(nodes)
        for i, (n, p, _) in enumerate(B):
            loc = world[i] if p is None else np.linalg.inv(world[idx[p]]) @ world[i]
            nodes.append(dict(name=pre+n, matrix=loc.T.flatten().tolist()))
            if p: nodes[base+idx[p]].setdefault('children', []).append(base+i)
        J, W = np.zeros((len(vi), 4), '<u2'), np.zeros((len(vi), 4), '<f4')
        for i, v in enumerate(vi):
            for k, (n, w) in enumerate(s['v'][v][1][:4]): J[i, k], W[i, k] = idx[n], w
        W /= W.sum(1, keepdims=True); att.update(JOINTS_0=acc(J, 5123, 'VEC4'), WEIGHTS_0=acc(W, 5126, 'VEC4'))
        ibm = np.array([np.linalg.inv(m).T.flatten() for m in world], '<f4')
        skins.append(dict(joints=list(range(base, base+len(world))), inverseBindMatrices=acc(ibm, 5126, 'MAT4'), skeleton=base))
        node['skin'] = len(skins)-1; roots.append(base)
    meshes.append(dict(name=name, primitives=[dict(attributes=att, indices=acc(np.array(tri, '<u2'), 5123, 'SCALAR'))]))
    nodes.append(node); roots.append(len(nodes)-1)
    print(name, len(P), 'verts', len(F), 'tris', len(s['b']), 'bones size', (P.max(0)-P.min(0)).round(5), 'centre', mid.round(5))
j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=roots)], nodes=nodes, meshes=meshes, skins=skins, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(buf))])).encode()
j += b' ' * (-len(j) % 4); buf += b'\0' * (-len(buf) % 4)
(here/'NightShift_Hands.glb').write_bytes(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)
