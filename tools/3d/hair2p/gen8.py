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
P = dict(KR=.035, KT=.007, VT=.05, VS_=.03, VSIDE=.03, HF=8., LUP=.5, VS=.0045, K=.012, BSIG=3., SHO=-.012, SEAMZ=-.05, SEAMK=.35, TW=1.0, SIT=6)
for a in sys.argv[2:]:
    if '=' in a: k, v = a.split('='); P[k] = float(v)
    else: TAG = a
src = open(os.path.join(D0, '..', 'hairhq', 'gen2.py')).read()
G = {}; exec(src[:src.index('# ---- 2. 머리 설계')].replace("open('head_gl.json')", "open('%s')" % os.path.join(D0, '..', 'hairhq', 'head_gl.json')).replace("E0, E1, NE = -40.0, 90.0, 66", "E0, E1, NE = -66.0, 90.0, 79"), G)
C = G['C']; dirv = G['dirv']; rad = G['rad']; shell = G['shell']
NA, NE = 90, 46
A_ = -180 + 4 * (np.arange(NA) + .5); E_ = -90 + 4 * (np.arange(NE) + .5); AA, EE = np.meshgrid(A_, E_, indexing='ij'); RH = rad(AA, EE)
fr = np.cos(np.radians(AA)) * .5 + .5                                    # 1=정면, 0=뒤
VOL = P['VT'] * np.clip((EE + 10) / 60, 0, 1) ** .7 + P['VS_'] * (1 - fr) * np.clip((EE + 45) / 40, 0, 1) + P['VSIDE'] * np.abs(np.sin(np.radians(AA))) * np.clip((EE + 30) / 40, 0, 1)
M = gaussian_filter(RH + VOL + .02, P['BSIG'], mode=('wrap', 'nearest'))
HEM = np.interp(np.abs(A_), [0, 40, 70, 100, 140, 180], [P['HF'], P['HF'], -20, -34, -40, -42])
def lerp2(T, a, e):
    fa = ((np.asarray(a) + 180) % 360) / 4 - .5; fe = (np.clip(e, -88, 88) + 90) / 4 - .5
    i0 = np.floor(fa).astype(int); j0 = np.clip(np.floor(fe).astype(int), 0, NE - 2); ta = fa - i0; te = np.clip(fe - j0, 0, 1); i0 %= NA; i1 = (i0 + 1) % NA
    return T[i0, j0] * (1 - ta) * (1 - te) + T[i1, j0] * ta * (1 - te) + T[i0, j0 + 1] * (1 - ta) * te + T[i1, j0 + 1] * ta * te
def hemAt(a):
    fa = ((np.asarray(a) + 180) % 360) / 4 - .5; i0 = np.floor(fa).astype(int); t = fa - i0; return HEM[i0 % NA] * (1 - t) + HEM[(i0 + 1) % NA] * t

# ---- 새 디자인(창작): 오른쪽 가르마의 옆으로 쓸린 짧은 머리. 앞머리 5덩어리(왼쪽으로 쓸려 눈썹 위에서 뾰족), 구레나룻 1쌍, 뒤는 정수리 뒤 가마에서 방사형 7 + 안쪽 층 ----
FR, BK = [], []
def leaf(L, root, ctrl, tip, w, t=.032, lift=0.):
    L.append(dict(root=root, ctrl=ctrl, tip=tip, w=w, t=t, lift=lift))
PA = -22                                                                 # 가르마 방위(캐릭터 오른쪽)
# 가르마 왼쪽: 같은 방향(캐릭터 왼쪽)으로 나란히 쓸리는 큰 덩어리 3개 — 서로 겹치지 않게 폭을 간격에 맞춤
for k in range(3):
    o = k * 30
    leaf(FR, (PA + 6 + o * .5, 80 - k * 4), (PA + 22 + o, 36), (PA + 46 + o * 1.1, -10 + k * 4), .07, .036, .006 - k * .002)
# 가르마 오른쪽: 반대로 짧게 2개
leaf(FR, (PA - 4, 78), (PA - 12, 34), (PA - 22, -8), .065, .032, .002)
leaf(FR, (PA - 22, 74), (PA - 40, 30), (PA - 50, -14), .065, .03, .0)
leaf(FR, (-58, 58), (-70, 20), (-70, -30), .055, .028, .0)              # 구레나룻
leaf(FR, (60, 60), (72, 20), (74, -30), .055, .028, .0)
for s_ in (-1, 1):                                                       # 옆
    leaf(BK, (s_ * 70, 74), (s_ * 94, 24), (s_ * 100, -36), .08, .032)
for az in (180, 154, -154, 128, -128):                                   # 뒤 바깥층
    d_ = ((az - 180 + 180) % 360) - 180
    leaf(BK, (180 + d_ * .2, 82), (az + d_ * .1, 22), (az, -44 + abs(d_) / 10), .09, .034, .006)
for az in (167, -167, 141, -141):                                        # 뒤 안쪽층(끝만 사이로)
    leaf(BK, (az, 60), (az, 10), (az, -48), .07, .026, -.006)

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
            a, b = Pp[i], Pp[i + 1]; m = max(w[i], w[i + 1]) + P['KR'] * 2 + VS * 2
            i0 = np.clip(((np.minimum(a, b) - m - lo3) / VS).astype(int), 0, [nx, ny, nz]); i1 = np.clip(((np.maximum(a, b) + m - lo3) / VS).astype(int) + 2, 0, [nx, ny, nz])
            X = Gp[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]
            ba = b - a; pa = X - a; h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
            q = pa - h[..., None] * ba
            nrm = Nn[i] * (1 - h[..., None]) + Nn[i + 1] * h[..., None]
            qn = (q * nrm).sum(-1); qt = np.linalg.norm(q - qn[..., None] * nrm, axis=-1)
            ww = np.maximum(w[i] + (w[i + 1] - w[i]) * h, .003); tt = np.maximum(t[i] + (t[i + 1] - t[i]) * h, .002)
            dd = (np.sqrt((qt / ww) ** 2 + (qn / tt) ** 2) - 1) * np.minimum(ww, tt)     # 납작한 타원 단면
            sub = Dd[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]
            kk = P['KT'] + (P['KR'] - P['KT']) * max(0., 1 - (i / (len(Pp) - 1)) / .25)
            Dd[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] = smin(sub, dd.astype(np.float32), kk)
    return Dd
seam = (Gp[..., 2] - (P['SEAMZ'] + P['SEAMK'] * (Gp[..., 1] - 1.2)))  # 이음선 앞쪽 > 0
headIn = rg - (rad(ag, eg) + .003)
Db = leaves(BK, np.maximum(shellD, seam - .03))                       # 뒷머리 껍질은 앞머리 이음선 조금 안쪽까지만
Df = leaves(FR, np.maximum(shellD + .002, -seam * 1.0))      # 앞쪽 껍질은 4mm 더 바깥(뒷머리 덮음)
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
