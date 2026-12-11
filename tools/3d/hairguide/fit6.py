"""TRELLIS.2 결과(머리+얼굴 통째) → 머리카락만 떼어 base15 두상에 맞춰 얹기 (2026-12-11)
1) 텍스처 색으로 머리/피부 나누기(어두운 갈색=머리), 이웃 다수결로 다듬고 피부에 붙은 눈썹·속눈썹 조각 제거, 큰 덩어리만
2) 피부 점들을 우리 두상 면에 맞춰 크기·위치만 맞춤(회전 없음, ICP)
3) 두피를 뚫는 점은 두상 밖으로 밀어냄
4) Blender로 고품질(hi)·게임용(lo) 줄이기 → hairhq 형식 JSON
사용: python3 fit6.py s03/trellis.glb s03/hair.json [hi=120000 lo=8000 margin=.008 sx=1 sy=1 sz=1 dy=0 dz=0]
"""
import sys, json, numpy as np, scipy.sparse as sp
from scipy.spatial import cKDTree
GLB, OUT = sys.argv[1], sys.argv[2]
P = dict(EYEY=.05, SMO=0, D=.08, BAND=.06, FIT=1, REMAP=0, NECK=.12, K=1., W=.96, TOPUP=.03, ZC=.06, SKD=.008, hi=120000, lo=8000, margin=.008, sx=1., sy=1., sz=1., dy=0., dz=0.)
for a in sys.argv[3:]:
    k, v = a.split('='); P[k] = float(v)

import bpy
def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    o = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = o.data
    img = [n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs[0].links)][0]
    w, h = img.size; px = np.array(img.pixels[:]).reshape(h, w, 4)
    V = np.array([o.matrix_world @ v.co for v in me.vertices]); V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)   # glTF 좌표로
    uv = me.uv_layers.active.data; col = np.zeros((len(V), 3)); cnt = np.zeros(len(V)); F = []
    for p in me.polygons:
        F.append(list(p.vertices))
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; u, v = uv[li].uv
            col[vi] += px[min(h - 1, int(v * h)), min(w - 1, int(u * w)), :3]; cnt[vi] += 1
    col /= np.maximum(cnt, 1)[:, None]
    inv = np.unique(np.round(V / 1e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()   # 이음새 꼭짓점 합치기
    nv = inv.max() + 1; c = np.bincount(inv)
    V2 = np.zeros((nv, 3)); np.add.at(V2, inv, V); V2 /= c[:, None]
    C2 = np.zeros((nv, 3)); np.add.at(C2, inv, col); C2 /= c[:, None]
    F2 = inv[np.array(F)]; F2 = F2[(F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 0] != F2[:, 2])]
    return V2, F2, C2
V, F, C = load(); nv = len(V)

# 1) 머리/피부 나누기
lum = C @ [.3, .55, .15]; h = (lum < .32).astype(float)
r = np.concatenate([F[:, 0], F[:, 1], F[:, 2], F[:, 1], F[:, 2], F[:, 0]]); c = np.concatenate([F[:, 1], F[:, 2], F[:, 0], F[:, 0], F[:, 1], F[:, 2]])
A = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(nv, nv)); A.data[:] = 1; deg = np.asarray(A.sum(1)).ravel()
for _ in range(6): h = (A @ h + h) / (deg + 1)
hf = (h > .5)[F].sum(1) >= 2
hair = np.where(hf)[0]; skin = np.where(~hf)[0]
SV = np.unique(F[skin].ravel())
dd, _ = cKDTree(V[SV]).query(V[F[hair]].mean(1)); cz = V[F[hair]].mean(1); hair = hair[(dd > P['SKD']) & ~((dd < .025) & (cz[:, 2] > .15) & (cz[:, 1] < P['EYEY']))]   # 얼굴 앞 눈 테두리 조각
def comps(fi):
    Fs = F[fi]; B = sp.csr_matrix((np.ones(Fs.size), (np.repeat(np.arange(len(fi)), 3), Fs.ravel())), shape=(len(fi), nv))
    return sp.csgraph.connected_components(B @ B.T)[1]
lab = comps(hair); sz = np.bincount(lab); hair = hair[lab == np.argmax(sz)]                                         # 가장 큰 덩어리만(눈 테두리 조각 제외)
print('faces hair', len(hair), 'skin', len(skin))

# 2) 우리 두상에 맞추기
H = json.load(open('../hairhq/head_gl.json')); HV = np.array(H['v']).reshape(-1, 3); HF = np.array(H['f']).reshape(-1, 3)
HF = HF[HV[HF].min(1)[:, 1] > .6]
rng = np.random.default_rng(0); a = rng.random((len(HF) * 40, 2)); m = a.sum(1) > 1; a[m] = 1 - a[m]
ti = np.repeat(np.arange(len(HF)), 40); Q = HV[HF[ti, 0]] + a[:, :1] * (HV[HF[ti, 1]] - HV[HF[ti, 0]]) + a[:, 1:] * (HV[HF[ti, 2]] - HV[HF[ti, 0]])
# 크기·위치: 시트(템플릿 위 디자인)의 머리 실루엣에 맞춘다 — 폭 = 시트 정면 폭, 꼭대기 = 정수리 + TOPUP, 앞뒤 중심 = 두상 중심
HVall = V[np.unique(F[hair].ravel())]
s = P['W'] / np.ptp(HVall[:, 0])
t = np.array([-HVall[:, 0].mean() * s, 1.375 + P['TOPUP'] - HVall[:, 1].max() * s, P['ZC'] - (HVall[:, 2].max() + HVall[:, 2].min()) / 2 * s])
dd = np.zeros(1)
if P['FIT'] == 1:   # 피부(얼굴·귀)를 우리 두상 면에 맞춘다(입력 그림이 우리 두상 비율일 때)
    Pn = V[SV]; Pn = Pn[Pn[:, 1] > Pn[:, 1].min() + P['NECK']]
    tq = cKDTree(Q)
    for _ in range(60):
        X = Pn * s + t; dd, ii = tq.query(X); w = dd < np.percentile(dd, 80)
        A_, B_ = Pn[w], Q[ii[w]]; ma, mb = A_.mean(0), B_.mean(0)
        s = ((A_ - ma) * (B_ - mb)).sum() / ((A_ - ma) ** 2).sum(); t = mb - ma * s
print('fit scale %.4f t %s mean dist %.4f' % (s, np.round(t, 4), dd.mean()))
u, inv = np.unique(F[hair].ravel(), return_inverse=True)
HVt = V[u] * s + t
c0 = np.array([0, 1.06, .02]); HVt = c0 + (HVt - c0) * [P['sx'], P['sy'], P['sz']] + [0, P['dy'], P['dz']]
Fh = inv.reshape(-1, 3)

# 3) 두피 밖으로: 두상 반지름(gen2의 rad) 기준
src = open('../hairhq/gen2.py').read()
G = {}; exec(src[:src.index('# ---- 2. 머리 설계')].replace("open('head_gl.json')", "open('../hairhq/head_gl.json')").replace("E0, E1, NE = -40.0, 90.0, 66", "E0, E1, NE = -66.0, 90.0, 79"), G)
dv = HVt - G['C']; rr = np.linalg.norm(dv, axis=1); az = np.degrees(np.arctan2(dv[:, 0], dv[:, 2])); el = np.degrees(np.arcsin(np.clip(dv[:, 1] / rr, -1, 1)))
# 트렐리스 두상 반지름 rT(방향): 피부 점 + 머리카락 안쪽 껍질(방향별 최소 반지름)을 4도 격자에 모아 매끈하게
from scipy.ndimage import gaussian_filter, minimum_filter
Sk = V[SV] * s + t; Sk = c0 + (Sk - c0) * [P['sx'], P['sy'], P['sz']] + [0, P['dy'], P['dz']]
def sph(X):
    d = X - G['C']; r = np.linalg.norm(d, axis=1); return r, np.degrees(np.arctan2(d[:, 0], d[:, 2])), np.degrees(np.arcsin(np.clip(d[:, 1] / r, -1, 1)))
NA_, NE_ = 90, 45
def binidx(a_, e_): return np.clip(((a_ + 180) / 4).astype(int), 0, NA_ - 1), np.clip(((e_ + 90) / 4).astype(int), 0, NE_ - 1)
RT = np.full((NA_, NE_), np.inf)
for X in (HVt, Sk):
    r_, a_, e_ = sph(X); i_, j_ = binidx(a_, e_); np.minimum.at(RT, (i_, j_), r_)
ok = np.isfinite(RT)
from scipy.interpolate import griddata
gi, gj = np.meshgrid(np.arange(NA_), np.arange(NE_), indexing='ij')
RT[~ok] = griddata(np.c_[gi[ok], gj[ok]], RT[ok], np.c_[gi[~ok], gj[~ok]], method='nearest')
RT = gaussian_filter(minimum_filter(RT, 3, mode='wrap'), 1.5, mode='wrap')
i_, j_ = binidx(az, el); off = np.maximum(rr - RT[i_, j_], 0)
if P['REMAP']:
    rn = G['rad'](az, el) + P['margin'] + off * P['K']
    HVt = G['C'] + dv / rr[:, None] * rn[:, None]
    print('remap off mean %.3f max %.3f' % (off.mean(), off.max()))
else:                # 두피를 뚫는 점만 밖으로
    # 두피 근처 띠를 순서 유지하며 압축: x = r - 두피, [-D, BAND] → [margin, BAND] (안쪽 면이 바깥 면을 넘지 않게)
    rh = G['rad'](az, el); x = rr - rh; D, BD, m_ = P['D'], P['BAND'], P['margin']
    ins = (x < BD) & (el > -55)
    xn = np.where(x < -D, m_ * .5, m_ + (np.clip(x, -D, BD) + D) * (BD - m_) / (BD + D))
    HVt[ins] = G['C'] + dv[ins] / rr[ins, None] * (rh[ins] + xn[ins])[:, None]
    print('squeezed', int(ins.sum()), 'of', len(HVt), 'below -D', int((x < -D).sum()))

# 표면 긁힘(생성 잡음) 줄이기: Taubin(부피 유지) 다듬기
if P['SMO']:
    nv_ = len(HVt); r = np.concatenate([Fh[:, 0], Fh[:, 1], Fh[:, 2], Fh[:, 1], Fh[:, 2], Fh[:, 0]]); c = np.concatenate([Fh[:, 1], Fh[:, 2], Fh[:, 0], Fh[:, 0], Fh[:, 1], Fh[:, 2]])
    L = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(nv_, nv_)); L.data[:] = 1; dg = np.asarray(L.sum(1)).ravel()[:, None]
    for _ in range(int(P['SMO'])):
        HVt = HVt + .5 * (L @ HVt / np.maximum(dg, 1) - HVt); HVt = HVt - .53 * (L @ HVt / np.maximum(dg, 1) - HVt)

# 4) 줄이기 + 내보내기
def decimate(V_, F_, target):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new('h'); me.from_pydata([tuple(p) for p in V_], [], [tuple(f) for f in F_]); me.update()
    ob = bpy.data.objects.new('h', me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if target < len(F_):
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = target / len(F_); bpy.ops.object.modifier_apply(modifier='d')
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    V2 = np.array([tuple(v.co) for v in bm.verts]); F2 = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V2, F2
def pack(V_, F_):
    fn = np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]]); vn = np.zeros_like(V_)
    for k in range(3): np.add.at(vn, F_[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    if ((vn * (V_ - G['C'])).sum(1) < 0).mean() > .5: F_ = F_[:, ::-1]; vn = -vn
    # 간단한 AO: 두피에 가까울수록 어둡게
    d_ = V_ - G['C']; r_ = np.linalg.norm(d_, axis=1); a_ = np.degrees(np.arctan2(d_[:, 0], d_[:, 2])); e_ = np.degrees(np.arcsin(np.clip(d_[:, 1] / r_, -1, 1)))
    ao = np.clip(.55 + (r_ - G['rad'](a_, e_)) / .12 * .45, .55, 1)
    rd = lambda x, k=5: np.round(x, k).ravel().tolist(); Z = np.zeros(len(V_))
    return dict(v=rd(V_), n=rd(vn, 4), ng=rd(vn, 4), f=F_.ravel().tolist(), t=rd(Z + .5, 2), tg=rd(np.zeros((len(V_), 3)), 1), ed=rd(Z, 1), ao=rd(ao, 3), tris=len(F_))
O = dict(hi=pack(*decimate(HVt, Fh, int(P['hi']))), lo=pack(*decimate(HVt, Fh, int(P['lo']))), params=P, fit=[float(s)] + t.tolist())
O['cap'] = dict(v=[0] * 9, f=[0, 1, 2], n=[0, 1, 0] * 3, ao=[1, 1, 1])
json.dump(O, open(OUT, 'w'), separators=(',', ':'))
print('hi', O['hi']['tris'], 'lo', O['lo']['tris'])
