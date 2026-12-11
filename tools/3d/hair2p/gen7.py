"""피규어식 헤어 2파츠 — 매끈한 바탕 껍질 + 큰 덩어리 몇 개를 거리장으로 녹여 붙임 (2026-12-11)
- 바탕 껍질: 헤어 01 실루엣을 크게 흐린 돔(gen6와 같은 바깥 반지름) — 면이 깨끗.
- 덩어리: 두피 위 곡선을 따라가는 굵은 잎(단면은 납작한 타원, 끝은 뾰족). 작은 k의 부드러운 합으로 붙여 골은 또렷하게.
- 앞머리 파츠 = 앞 덩어리 + 앞쪽 껍질(이음선 앞), 뒷머리 파츠 = 뒤·옆 덩어리 + 껍질 전체. 마칭 큐브(.0045) 후 가볍게 다듬기.
사용: python3 gen7.py 01 [TAG] [키=값] → hair01_2p_TAG.json
"""
import sys, json, math, os, numpy as np
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
D0 = os.path.dirname(os.path.abspath(__file__))
HID = sys.argv[1]; TAG = 'C'
P = dict(LUP=.5, VS=.0045, K=.012, BSIG=3., SHO=-.012, SEAMZ=-.05, SEAMK=.35, TW=1.0, SIT=6)
for a in sys.argv[2:]:
    if '=' in a: k, v = a.split('='); P[k] = float(v)
    else: TAG = a
src = open(os.path.join(D0, '..', 'hairhq', 'gen2.py')).read()
G = {}; exec(src[:src.index('# ---- 2. 머리 설계')].replace("open('head_gl.json')", "open('%s')" % os.path.join(D0, '..', 'hairhq', 'head_gl.json')).replace("E0, E1, NE = -40.0, 90.0, 66", "E0, E1, NE = -66.0, 90.0, 79"), G)
C = G['C']; dirv = G['dirv']; rad = G['rad']; shell = G['shell']
d = json.load(open(os.path.join(D0, '..', 'base15', 'hair%s_lite.json' % HID)))
hv = np.array(d['hair']['v']).reshape(-1, 3)
dv = hv - C; r = np.linalg.norm(dv, axis=1); az = np.degrees(np.arctan2(dv[:, 0], dv[:, 2])); el = np.degrees(np.arcsin(dv[:, 1] / r))
NA, NE = 90, 46
ia = np.clip(((az + 180) / 4).astype(int), 0, NA - 1); ie = np.clip(((el + 90) / 4).astype(int), 0, NE - 1)
RM = np.full((NA, NE), np.nan); np.fmax.at(RM, (ia, ie), r)
A_ = -180 + 4 * (np.arange(NA) + .5); E_ = -90 + 4 * (np.arange(NE) + .5); AA, EE = np.meshgrid(A_, E_, indexing='ij'); RH = rad(AA, EE)
HEM = np.full(NA, 90.)
for i in range(NA):
    m = ia == i
    if m.any(): HEM[i] = np.percentile(el[m], 3)
M = np.where(np.isnan(RM), RH + .035, RM); M = np.maximum(M, RH + .02); M = gaussian_filter(M, P['BSIG'], mode=('wrap', 'nearest'))
HEM = gaussian_filter(HEM, 2.5, mode='wrap')
def lerp2(T, a, e):
    fa = ((np.asarray(a) + 180) % 360) / 4 - .5; fe = (np.clip(e, -88, 88) + 90) / 4 - .5
    i0 = np.floor(fa).astype(int); j0 = np.clip(np.floor(fe).astype(int), 0, NE - 2); ta = fa - i0; te = np.clip(fe - j0, 0, 1); i0 %= NA; i1 = (i0 + 1) % NA
    return T[i0, j0] * (1 - ta) * (1 - te) + T[i1, j0] * ta * (1 - te) + T[i0, j0 + 1] * (1 - ta) * te + T[i1, j0 + 1] * ta * te
def hemAt(a):
    fa = ((np.asarray(a) + 180) % 360) / 4 - .5; i0 = np.floor(fa).astype(int); t = fa - i0; return HEM[i0 % NA] * (1 - t) + HEM[(i0 + 1) % NA] * t

# ---- 덩어리 설계 (az 0=정면, +90=캐릭터 왼쪽 / el) ----
FR, BK = [], []
def leaf(L, root, ctrl, tip, w, t=.03, lift=0.):
    L.append(dict(root=root, ctrl=ctrl, tip=tip, w=w, t=t, lift=lift))
# 앞머리: 가르마(약간 오른쪽) 기준 왼쪽으로 크게 쓸리는 덩어리 + 오른쪽 짧은 덩어리, 끝은 S로 말림
leaf(FR, (-8, 74), (10, 30), (34, -14), .075, .034, .006)
leaf(FR, (2, 76), (34, 34), (58, -8), .07, .032, .004)
leaf(FR, (-14, 72), (-8, 28), (-4, -16), .062, .03, .002)
leaf(FR, (-18, 70), (-34, 30), (-42, -12), .066, .03, .004)
leaf(FR, (-30, 66), (-58, 26), (-66, -20), .06, .028, .0)
# 옆·뒤: 정수리 뒤에서 방사형으로, 끝은 목덜미 끝단에서 뾰족
for s in (-1, 1):
    leaf(BK, (s * 40, 68), (s * 74, 24), (s * 82, -30), .07, .03)
    leaf(BK, (s * 80, 72), (s * 104, 20), (s * 110, -36), .075, .03)
    leaf(BK, (s * 130, 76), (s * 128, 20), (s * 128, -40), .08, .032)
    leaf(BK, (s * 160, 78), (s * 156, 20), (s * 154, -44), .08, .032)
leaf(BK, (180, 80), (180, 20), (180, -46), .085, .034)

def bez(a, c, b, s):
    a, c, b = map(np.array, (a, c, b)); s = s[:, None]; return (1 - s) ** 2 * a + 2 * (1 - s) * s * c + s ** 2 * b
def wrapd(x): return (x + 180) % 360 - 180
def path(L, n=48):
    r0 = np.array(L['root'], float); t0 = np.array(L['tip'], float); c0 = np.array(L['ctrl'], float)
    t0[0] = r0[0] + wrapd(t0[0] - r0[0]); c0[0] = r0[0] + wrapd(c0[0] - r0[0])
    s = np.linspace(0, 1, n); A = bez(r0, c0, t0, s)
    Ro = lerp2(M, A[:, 0], A[:, 1])
    Dd = dirv(A[:, 0], A[:, 1]); t_ = L['t'] * np.clip(1 - s ** 2.5, 0, 1) ** .5; Pp = C + Dd * (Ro + P['SHO'] + L['lift'] + P['LUP'] * t_)[:, None]
    w = L['w'] * np.clip(np.sin(np.clip(s / .15, 0, 1) * math.pi / 2), .6, 1) * np.clip(1 - s ** 2.2, 0, 1) ** .6
    t = L['t'] * np.clip(1 - s ** 2.5, 0, 1) ** .5 + .002
    return Pp, Dd, w, t

# ---- 거리장 ----
VS = P['VS']; lo3 = np.array([-.62, .55, -.62]); hi3 = np.array([.62, 1.55, .66])
nx, ny, nz = (np.ceil((hi3 - lo3) / VS).astype(int) + 1)
xs, ys, zs = [lo3[i] + np.arange(n) * VS for i, n in enumerate((nx, ny, nz))]
Gp = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1)
dg = Gp - C; rg = np.linalg.norm(dg, axis=-1); ag = np.degrees(np.arctan2(dg[..., 0], dg[..., 2])); eg = np.degrees(np.arcsin(np.clip(dg[..., 1] / np.maximum(rg, 1e-6), -1, 1)))
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
Ro_g = lerp2(M, ag, eg)
shellD = rg - (Ro_g + P['SHO'] - .004)                                  # 바탕 껍질(덩어리보다 살짝 안쪽)
cut = (hemAt(ag) + 6 - eg) * rg * math.pi / 180                        # 끝단 위로만(덩어리 끝이 그 아래로 나온다)
shellD = np.maximum(shellD, cut)
def leaves(LL, base):
    Dd = base.astype(np.float32).copy()
    for L in LL:
        Pp, Nn, w, t = path(L)
        for i in range(len(Pp) - 1):
            a, b = Pp[i], Pp[i + 1]; m = max(w[i], w[i + 1]) + P['K'] * 2 + VS * 2
            i0 = np.clip(((np.minimum(a, b) - m - lo3) / VS).astype(int), 0, [nx, ny, nz]); i1 = np.clip(((np.maximum(a, b) + m - lo3) / VS).astype(int) + 2, 0, [nx, ny, nz])
            X = Gp[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]
            ba = b - a; pa = X - a; h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
            q = pa - h[..., None] * ba
            nrm = Nn[i] * (1 - h[..., None]) + Nn[i + 1] * h[..., None]
            qn = (q * nrm).sum(-1); qt = np.linalg.norm(q - qn[..., None] * nrm, axis=-1)
            ww = np.maximum(w[i] + (w[i + 1] - w[i]) * h, .003); tt = np.maximum(t[i] + (t[i + 1] - t[i]) * h, .002)
            dd = (np.sqrt((qt / ww) ** 2 + (qn / tt) ** 2) - 1) * np.minimum(ww, tt)     # 납작한 타원 단면
            sub = Dd[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]
            Dd[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] = smin(sub, dd.astype(np.float32), P['K'])
    return Dd
seam = (Gp[..., 2] - (P['SEAMZ'] + P['SEAMK'] * (Gp[..., 1] - 1.2)))  # 이음선 앞쪽 > 0
headIn = rg - (rad(ag, eg) + .003)
Db = leaves(BK, shellD)
Df = leaves(FR, np.maximum(shellD + .006 * 0 - .004, -seam * 1.0))      # 앞쪽 껍질은 4mm 더 바깥(뒷머리 덮음)
Db = np.maximum(Db, -headIn); Df = np.maximum(Df, -headIn)             # 두개골 안은 비움

import scipy.sparse as sp
def mesh(Dd):
    V, F, _, _ = marching_cubes(Dd, 0.0, spacing=(VS, VS, VS)); V = V + lo3; F = F[:, ::-1]
    n = len(V); r_ = np.r_[F[:, 0], F[:, 1], F[:, 2]]; c_ = np.r_[F[:, 1], F[:, 2], F[:, 0]]
    L = sp.csr_matrix((np.ones(len(r_)), (r_, c_)), shape=(n, n)); L = L + L.T; L.data[:] = 1; dgc = np.asarray(L.sum(1)).ravel()[:, None]
    for _ in range(int(P['SIT'])):
        V = V + .5 * (L @ V / dgc - V); V = V - .53 * (L @ V / dgc - V)
    import bpy, bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new('h'); me.from_pydata([tuple(p) for p in V], [], [tuple(t) for t in F]); me.update()
    ob = bpy.data.objects.new('h', me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, 40000 / len(ob.data.polygons)); bpy.ops.object.modifier_apply(modifier='d')
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    V2 = [c for x in bm.verts for c in (round(x.co[0], 5), round(x.co[1], 5), round(x.co[2], 5))]; Q = [[x.index for x in t.verts] for t in bm.faces]; bm.free()
    return {'v': V2, 'q': Q}
out = {'front': mesh(Df), 'back': mesh(Db)}
json.dump({'opt': TAG, 'params': P, 'parts': out}, open(os.path.join(D0, 'hair%s_2p_%s.json' % (HID, TAG)), 'w'))
print('front', len(out['front']['q']), 'back', len(out['back']['q']))
