"""FLOAT 헤어 4차: Gemini 3면 시트(템플릿 위에 그린 머리) → 3D (2026-12-11)
- 시트의 머리 실루엣으로 깎아 만든다(가림 고려 실루엣 깎기). 얼굴이 보이는 칸은 얼굴 앞쪽만, 배경 칸은 그 줄 전체를 깎는다.
- 대각선이 상자처럼 부풀지 않게 두피에서 TMAX 이상 떨어진 곳은 버리고, 정수리처럼 두께가 0인 곳은 TMIN 껍질을 더한다.
- 시트에 그린 덩어리 경계선(어두운 선)을 세 방향에서 표면에 투영해 홈으로 판다.
사용: python3 gen4.py s01/sheet.png s01/hair.json
출력 형식은 hairhq3.json과 같다(hi/lo/cap) → viewer2_tpl로 본다.
"""
import json, sys, time, numpy as np
from scipy import ndimage as ndi
from scipy.ndimage import map_coordinates, gaussian_filter
from skimage.measure import marching_cubes
from masks import load

SHEET, OUT = sys.argv[1], sys.argv[2]
P = dict(VS=.006, TMAX=.11, TMIN=.03, SIG=1.3, GROOVE=.016, GSIG=2., GAIN=1., RB=28., LT=.03)
for a in sys.argv[3:]:
    k, v = a.split('='); P[k] = float(v)
VS = P['VS']; S = 916.7; TOP = 1.62
t0 = time.time()
M = load(SHEET)

# ---- 두상(몸 전체 메시) → 방향별 깊이 지도 ----
H = json.load(open('../hairhq/head_gl.json'))
HV = np.array(H['v']).reshape(-1, 3); HF = np.array(H['f']).reshape(-1, 3)
HF = HF[HV[HF].max(1)[:, 1] > .55]
v0, v1, v2 = HV[HF[:, 0]], HV[HF[:, 1]], HV[HF[:, 2]]; e1, e2 = v1 - v0, v2 - v0
def hits(O, d):
    """평행 광선 O(n,3), 방향 d(3) → 첫·끝 교차 거리(없으면 nan)"""
    p = np.cross(d, e2); det = (e1 * p).sum(-1); ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    tn = np.full(len(O), np.nan); tf = np.full(len(O), np.nan)
    for i in range(0, len(O), 256):
        s = O[i:i + 256, None, :] - v0[None]; u = (s * p).sum(-1) * inv
        q = np.cross(s, e1[None]); v = (q * d).sum(-1) * inv; t = (q * e2[None]).sum(-1) * inv
        h = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        a = np.where(h, t, np.inf).min(1); b = np.where(h, t, -np.inf).max(1)
        tn[i:i + 256] = np.where(np.isfinite(a), a, np.nan); tf[i:i + 256] = np.where(np.isfinite(b), b, np.nan)
    return tn, tf

lo3 = np.array([-.62, .5, -.62]); hi3 = np.array([.62, 1.52, .66])
nx, ny, nz = (np.ceil((hi3 - lo3) / VS).astype(int) + 1)
xs, ys, zs = [lo3[i] + np.arange(n) * VS for i, n in enumerate((nx, ny, nz))]
X, Y = np.meshgrid(xs, ys, indexing='ij')
tn, tf = hits(np.stack([X.ravel(), Y.ravel(), np.full(X.size, 3.)], 1), np.array([0, 0, -1.]))
ZF = (3 - tn).reshape(nx, ny); ZB = (3 - tf).reshape(nx, ny)            # 정면 쪽 표면 z, 뒤쪽 표면 z
Yb, Zb = np.meshgrid(ys, zs, indexing='ij')
tn, tf = hits(np.stack([np.full(Yb.size, 3.), Yb.ravel(), Zb.ravel()], 1), np.array([-1, 0, 0.]))
XP = (3 - tn).reshape(ny, nz); XN = (3 - tf).reshape(ny, nz)            # +x 쪽 표면, -x 쪽 표면
print('depth maps %.1fs' % (time.time() - t0))

# ---- 칸 픽셀 조회 ----
def px(img, u, v):
    u = np.clip(np.round(u).astype(int), 0, 899); v = np.clip(np.round(v).astype(int), 0, 1099); return img[v, u]
Xg = xs[:, None, None]; Yg = ys[None, :, None]; Zg = zs[None, None, :]
vv = (TOP - Yg) * S
# 정면(+z에서 봄): u = 450 + x*S
uF = 450 + Xg * S; uS = 450 - Zg * S; uB = 450 - Xg * S
def cls(m, u, v):
    return px(m['hair'], u, v), px(m['skin'], u, v)
keep = np.ones((nx, ny, nz), bool)
hF, sF = cls(M[0], np.broadcast_to(uF, (nx, ny, 1)), np.broadcast_to(vv, (nx, ny, 1)))
zf = ZF[:, :, None]; zb = ZB[:, :, None]
keep &= hF | (sF & np.isfinite(zf) & ~(Zg > np.nan_to_num(zf, nan=-9)))
hB, sB = cls(M[2], np.broadcast_to(uB, (nx, ny, 1)), np.broadcast_to(vv, (nx, ny, 1)))
keep &= hB | (sB & np.isfinite(zb) & ~(Zg < np.nan_to_num(zb, nan=9)))
hS, sS = cls(M[1], np.broadcast_to(uS, (1, ny, nz)), np.broadcast_to(vv, (1, ny, nz)))
xp = XP[None]; xn = XN[None]
sideOK = np.where(Xg >= 0, np.isfinite(xp) & ~(Xg > np.nan_to_num(xp, nan=-9)), np.isfinite(xn) & ~(Xg < np.nan_to_num(xn, nan=9)))
keep &= hS | (sS & sideOK)
head = np.isfinite(zf) & (Zg <= np.nan_to_num(zf, nan=-9)) & (Zg >= np.nan_to_num(zb, nan=9))
dist = ndi.distance_transform_edt(~head) * VS
hair = keep & ~head & (dist <= P['TMAX'])
lab, n = ndi.label(hair); sz = ndi.sum(hair, lab, range(1, n + 1)); hair = lab == (1 + int(np.argmax(sz)))
near = ndi.binary_dilation(hair, iterations=int(.1 / VS))                    # 가르마 홈처럼 실루엣이 파인 곳도 두피 껍질로 덮는다
shellv = near & ~head & (dist <= P['TMIN']) & (hF | ~sF | (Zg < np.nan_to_num(zf, nan=9) - .02))   # 얼굴 앞은 더하지 않음
hair = hair | (shellv & ~(sF & (Zg > np.nan_to_num(zf, nan=9) - .03) & ~hF))
print('voxels', int(hair.sum()), '%.1fs' % (time.time() - t0))

# 얇은 곳이 흐림에 녹아 구멍 나지 않게: 머리 아래 두개골 속(살 밑 .02)을 같이 채운다(안쪽 면은 살 속에 숨음)
core = ndi.binary_erosion(head, iterations=int(.02 / VS)) & ndi.binary_dilation(hair, iterations=int(.05 / VS))
D = gaussian_filter((hair | core).astype(np.float32), P['SIG'])
V, F, _, _ = marching_cubes(D, .5, spacing=(VS, VS, VS))
V = V + lo3
gx, gy, gz = np.gradient(D, VS)
def samp(A, Pt):
    return map_coordinates(A, ((Pt - lo3) / VS).T, order=1, mode='nearest')
def normals(Pt):
    n = -np.stack([samp(gx, Pt), samp(gy, Pt), samp(gz, Pt)], 1); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
N = normals(V)
print('mc', len(V), len(F))

# ---- 그린 경계선 → 홈 ----
from lt import linemap
def lines(m):
    L, _ = linemap(m, P['LT'], 12, 120)
    L = ndi.binary_closing(L, iterations=3)
    b = np.clip(ndi.distance_transform_edt(~L) / P['RB'], 0, 1)      # 선에서 멀수록 1
    prof = np.sqrt(1 - (1 - b) ** 2)                                 # 덩어리 단면: 둥근 봉우리
    return gaussian_filter(1 - prof, P['GSIG'])
GF, GS, GB = lines(M[0]), lines(M[1]), lines(M[2])
if len(OUT) > 5:
    from PIL import Image
    Image.fromarray((np.concatenate([GF, GS, GB], 1) * 255).clip(0, 255).astype(np.uint8)).resize((1350, 550)).save(OUT[:-5] + '_g.png')
def look(G, u, v):
    return map_coordinates(G, np.stack([np.clip(v, 0, 1099), np.clip(u, 0, 899)]), order=1)
v_ = (TOP - V[:, 1]) * S
wF = np.clip(N[:, 2], 0, 1) ** 2; wB = np.clip(-N[:, 2], 0, 1) ** 2; wS = np.abs(N[:, 0]) ** 2
g = (wF * look(GF, 450 + V[:, 0] * S, v_) + wB * look(GB, 450 - V[:, 0] * S, v_) + wS * look(GS, 450 - V[:, 2] * S, v_)) / np.maximum(wF + wB + wS, 1e-6)
g = np.clip(g * P['GAIN'], 0, 1)
# 정수리·두피에 붙은 쪽(안쪽 면)은 파지 않음
inner = samp(gaussian_filter(head.astype(np.float32), 1.), V + N * .02) > .3
g[inner] = 0
dv = samp(dist.astype(np.float32), V)                     # 두피까지 거리: 홈이 두피를 뚫지 않게
V = V - N * np.minimum(P['GROOVE'] * g, np.maximum(dv - .014, 0))[:, None]
print('groove mean %.3f' % g.mean())

def decimate(V, F, target):
    import bpy, bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new('h'); me.from_pydata([tuple(p) for p in V], [], [tuple(f) for f in F]); me.update()
    ob = bpy.data.objects.new('h', me); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if target < len(F):
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = target / len(F); m.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier='d')
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    V2 = np.array([tuple(v.co) for v in bm.verts]); F2 = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return V2, F2
GV = g
DS = gaussian_filter(D, 7); sx, sy, sz_ = np.gradient(DS, VS)
def proxyN(Pt):
    n = -np.stack([samp(sx, Pt), samp(sy, Pt), samp(sz_, Pt)], 1); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def pack(V2, F2):
    # 법선: 메시 면 법선 평균(홈이 음영에 보이게), 홈 값은 가장 가까운 원본 점에서
    from scipy.spatial import cKDTree
    _, idx = cKDTree(V).query(V2)
    fn = np.cross(V2[F2[:, 1]] - V2[F2[:, 0]], V2[F2[:, 2]] - V2[F2[:, 0]])
    vn = np.zeros_like(V2)
    for k in range(3): np.add.at(vn, F2[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
    if (vn * N[idx]).sum(1).mean() < 0: F2 = F2[:, ::-1]; vn = -vn
    ao = np.clip(1 - .55 * GV[idx], 0, 1)
    r = lambda a, k=5: np.round(a, k).ravel().tolist(); Z = np.zeros(len(V2))
    ns = .45 * vn + .55 * proxyN(V2); ns /= np.maximum(np.linalg.norm(ns, axis=1, keepdims=True), 1e-9)
    return dict(v=r(V2), n=r(ns, 4), ng=r(vn, 4), f=F2.ravel().tolist(), t=r(Z + .5, 2), tg=r(np.zeros((len(V2), 3)), 1), ed=r(Z, 1), ao=r(ao, 3), tris=len(F2))
Vh, Fh = decimate(V, F, 120000); Vl, Fl = decimate(V, F, 8000)
O = dict(hi=pack(Vh, Fh), lo=pack(Vl, Fl), params=P)
O['cap'] = dict(v=[0] * 9, f=[0, 1, 2], n=[0, 1, 0] * 3, ao=[1, 1, 1])
json.dump(O, open(OUT, 'w'), separators=(',', ':'))
print('hi', O['hi']['tris'], 'lo', O['lo']['tris'], 'total %.1fs' % (time.time() - t0))
