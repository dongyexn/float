"""헤어 01·02 피규어식 2파츠 시안 2차 (2026-12-11)
- 앞머리 파츠 하나 + 뒷머리 파츠 하나(가닥 덩어리를 앞뒤로 나눔, 뒷머리는 두피 베이스까지 품음).
- 정수리 쪽은 가닥 사이를 메워 한 덩어리(닫힘 연산 + 넓은 흐림), 끝 쪽은 원래 가닥 갈라짐 그대로(좁은 흐림).
  두 거리장을 높이(머리 중심에서 본 고도각)로 섞는다: 고도각 > HI 는 덩어리, < LO 는 원래 가닥, 사이는 부드럽게.
사용: python3 mk2.py 01|02 [VS=.006 FHI=35 FLO=12 BHI=5 BLO=-22 CL=.036]
출력: hair{id}_2p_C.json  {parts:{front:{v,q},back:{v,q}}}  (q = 삼각형)
"""
import sys, json, os, numpy as np
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
HID = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 and '=' not in sys.argv[2] else 'C'
P = dict(SL=.5, SIT=40, SNAP=.85, VS=.006, FHI=35., FLO=12., BHI=5., BLO=-22., CL=.036, TH=.011, SM=2.2, SO=.9, TGT=16000)
for a in sys.argv[2:]:
    if '=' in a: k, v = a.split('='); P[k] = float(v)
D0 = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D0, '..', 'base15')
d = json.load(open(os.path.join(B, 'hair%s_lite.json' % HID)))
v = np.array(d['hair']['v']).reshape(-1, 3); f = np.array(d['hair']['f']).reshape(-1, 3)
cv = np.array(d['cap']['v']).reshape(-1, 3); cf = np.array(d['cap']['f']).reshape(-1, 3)
C = np.array([0, 1.06, .02]); VS = P['VS']

# 가닥 덩어리(연결 성분) → 앞/뒤
key = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1].ravel()
import scipy.sparse as sp
n = key.max() + 1; ff = key[f]
A = sp.coo_matrix((np.ones(ff.size), (np.r_[ff[:, 0], ff[:, 1], ff[:, 2]], np.r_[ff[:, 1], ff[:, 2], ff[:, 0]])), shape=(n, n))
lab = sp.csgraph.connected_components(A + A.T)[1]
vl = np.zeros(n, int); vl[key] = 0
P3 = np.zeros((n, 3)); P3[key] = v
cz = np.array([P3[lab == c][:, 2].mean() for c in range(lab.max() + 1)])
front_c = cz > .03
fm = front_c[lab[ff[:, 0]]]
print('strands', lab.max() + 1, 'front', int(front_c.sum()))

lo = np.minimum(v.min(0), cv.min(0)) - .06; hi = np.maximum(v.max(0), cv.max(0)) + .06
shape = tuple((np.ceil((hi - lo) / VS)).astype(int) + 1)
xs, ys, zs = [lo[i] + np.arange(shape[i]) * VS for i in range(3)]
def surfmask(V, F):
    M = np.zeros(shape, bool)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    L = np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1))
    k = int(np.ceil(L.max() / (VS * .5))) + 1
    for i in range(k + 1):
        for j in range(k + 1 - i):
            p = a + (b - a) * (i / k) + (c - a) * (j / k)
            idx = np.round((p - lo) / VS).astype(int); M[idx[:, 0], idx[:, 1], idx[:, 2]] = True
    return M
G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1)
dv = G - C; el = np.degrees(np.arcsin(np.clip(dv[..., 1] / np.maximum(np.linalg.norm(dv, axis=-1), 1e-6), -1, 1)))
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

out = {}
for part, mask in (('front', fm), ('back', ~fm)):
    S = surfmask(v, f[mask])
    occ = ndi.distance_transform_edt(~S) * VS < P['TH']                    # 가닥을 속까지 채운 덩어리(얇은 껍질 두께 TH)
    occ = ndi.binary_fill_holes(occ)
    capO = None
    if part == 'back':                                                      # 두피 베이스는 덩어리 쪽에만(끝 갈라짐 사이를 메우지 않게)
        capS = surfmask(cv, cf); capO = ndi.distance_transform_edt(~capS) * VS < P['TH'] * .8
    it = int(round(P['CL'] / VS))
    mass = ndi.binary_closing(np.pad(occ | capO if capO is not None else occ, it), iterations=it)[it:-it, it:-it, it:-it]   # 가닥 사이 틈을 메운 한 덩어리
    mass = ndi.binary_fill_holes(mass)
    Fo = ndi.gaussian_filter(occ.astype(np.float32), P['SO'])
    Fm = ndi.gaussian_filter(mass.astype(np.float32), P['SM'])
    w = ss(el, P['FLO'], P['FHI']) if part == 'front' else ss(el, P['BLO'], P['BHI'])
    Fd = w * Fm + (1 - w) * Fo
    V, Fc, _, _ = marching_cubes(Fd, .5, spacing=(VS, VS, VS)); V = V + lo; Fc = Fc[:, ::-1]
    # 깔끔하게(피규어 파츠처럼): 정수리 덩어리는 강하게, 끝은 약하게 다듬고 → 끝은 원래 가닥 면으로 당겨 붙여 날을 살린다
    from scipy.spatial import cKDTree
    dv_ = V - C; wv = ss(np.degrees(np.arcsin(np.clip(dv_[:, 1] / np.linalg.norm(dv_, axis=1), -1, 1))), *((P['FLO'], P['FHI']) if part == 'front' else (P['BLO'], P['BHI'])))
    nv_ = len(V); r_ = np.r_[Fc[:, 0], Fc[:, 1], Fc[:, 2]]; c_ = np.r_[Fc[:, 1], Fc[:, 2], Fc[:, 0]]
    Lm = sp.csr_matrix((np.ones(len(r_)), (r_, c_)), shape=(nv_, nv_)); Lm = Lm + Lm.T; Lm.data[:] = 1; dg = np.asarray(Lm.sum(1)).ravel()[:, None]
    lam = (P['SL'] * (.25 + .75 * wv))[:, None]
    for _ in range(int(P['SIT'])):
        V = V + lam * (Lm @ V / dg - V); V = V - lam * 1.06 * (Lm @ V / dg - V)
    if P['SNAP'] > 0:
        Fm_ = f[mask]; a_, b_, c3 = v[Fm_[:, 0]], v[Fm_[:, 1]], v[Fm_[:, 2]]; smp = []
        for i in range(6):
            for j in range(6 - i): smp.append(a_ + (b_ - a_) * i / 5 + (c3 - a_) * j / 5)
        smp = np.concatenate(smp); _, ii = cKDTree(smp).query(V)
        k_ = (P['SNAP'] * (1 - wv) ** 1.5)[:, None]; V = V + k_ * (smp[ii] - V)
    # 작은 조각 제거 + 줄이기
    import bpy, bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new(part); me.from_pydata([tuple(p) for p in V], [], [tuple(t) for t in Fc]); me.update()
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if P['TGT'] < len(Fc):
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = P['TGT'] / len(Fc); bpy.ops.object.modifier_apply(modifier='d')
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    V2 = [list(map(lambda a: round(a, 5), x.co)) for x in bm.verts]; Q = [[x.index for x in t.verts] for t in bm.faces]; bm.free()
    out[part] = {'v': [c for p in V2 for c in p], 'q': Q}
    print(part, 'mc tris', len(Fc), '->', len(Q))
json.dump({'opt': TAG, 'src': 'hair%s' % HID, 'params': P, 'parts': out}, open(os.path.join(D0, 'hair%s_2p_%s.json' % (HID, TAG)), 'w'))
