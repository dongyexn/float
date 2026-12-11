"""FLOAT 헤어 3차 시안: 거리장(SDF)으로 빚는 점토 웨이브 단발 (2026-12-11)
- 굵은 튜브 덩어리(S자 경로, 끝은 반구)를 부드러운 합(smooth min)으로 녹여 붙이고, 두피 위 안쪽 부피를 더한다.
- 마칭 큐브 → Blender 줄이기로 고품질(hi)·게임용(lo) 두 판. 법선·AO는 거리장에서 직접 계산(골은 자연스럽게 어둡게).
- 두상 반지름 격자(shell)는 gen2.py와 같은 방식.
출력: hairhq3.json (gen2와 같은 형식: hi/lo/cap)
"""
import json, math, sys, time, numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from skimage.measure import marching_cubes

src = open('gen2.py').read()
exec(src[:src.index('# ---- 2. 머리 설계')])          # HV/HF, C, rad(), shell(), dirv()

# ---- 1. 덩어리(튜브) 설계 ----------------------------------------------------------
TUBES = []
def tube(root, tip, r0, r1, rmid=None, wave=0.0, wph=0.0, bend=0.0, lift=0.0, flip=0.0, n=40):
    TUBES.append(dict(root=root, tip=tip, r0=r0, r1=r1, rm=rmid or max(r0, r1) * 1.15, wave=wave, wph=wph, bend=bend, lift=lift, flip=flip, n=n))
PART = -22
# 앞머리: 폭이 다른 큰 덩어리 3개, 가르마에서 좌우로 쓸려 눈썹 위에서 짧게 끝난다
tube((PART - 4, 66), (-50, -2), .075, .08, .095, bend=-6, lift=.01, flip=-.02)
tube((PART + 10, 68), (6, -6), .09, .088, .11, bend=10, lift=.014, flip=-.02)
tube((PART + 26, 64), (52, -4), .08, .082, .1, bend=8, lift=.012, flip=-.02)
# 옆머리: 턱선까지 S웨이브, 끝은 바깥으로 C자 말림(아래가 넓은 종 모양)
for s_ in (-1, 1):
    for k, (a0, a1, e1, ph, rr_) in enumerate([(42, 82, -38, 0.0, .085), (70, 106, -42, 2.2, .078), (96, 128, -42, 4.1, .082)]):
        tube((s_ * a0, 74), (s_ * a1, e1), .072, rr_, .092, wave=1, wph=ph, bend=s_ * (-5 + 4 * k), lift=.025, flip=.12)
# 뒷머리: 목덜미 아래까지, 웨이브 위상과 굵기를 번갈아
for k, az in enumerate([140, 158, 180, -158, -140]):
    tube((az * .6, 80), (az, -42 + (k % 2) * 5), .08, .085 - (k % 2) * .01, .1, wave=1, wph=k * 2.1, bend=(-5 if k % 2 else 5), lift=.025, flip=.11)

def path(t):
    (a0, e0), (a1, e1) = t['root'], t['tip']; n = t['n']
    s = np.linspace(0, 1, n)
    az = a0 + (a1 - a0) * s + t['bend'] * np.sin(math.pi * s)
    el = e0 + (e1 - e0) * (1 - (1 - s) ** 1.3)
    if t['wave']:
        az = az + 7 * t['wave'] * np.clip((s - .25) / .25, 0, 1) * np.sin(s * 2 * math.pi * 1.6 + t['wph'])
    r = np.where(s < .35, t['r0'] + (t['rm'] - t['r0']) * np.sin(s / .35 * math.pi / 2), t['rm'] + (t['r1'] - t['rm']) * (np.clip(s - .35, 0, 1) / .65) ** 1.2)
    P, N = shell(az, el, 0)
    off = r * .78 + .004 + t['lift'] * s ** 2
    if t['wave']:
        off = off + .012 * t['wave'] * np.clip((s - .3) / .3, 0, 1) * np.cos(s * 2 * math.pi * 1.6 + t['wph'])
    off = off + t['flip'] * np.clip((s - .82) / .18, 0, 1) ** 2      # 끝 바깥으로 말림
    return P + N * off[:, None], r

# ---- 2. 거리장 ----------------------------------------------------------------------
VS = float(sys.argv[1]) if len(sys.argv) > 1 else .008
lo3 = np.array([-.66, .58, -.66]); hi3 = np.array([.66, 1.6, .7])
nx, ny, nz = (np.ceil((hi3 - lo3) / VS).astype(int) + 1)
xs, ys, zs = [lo3[i] + np.arange(n) * VS for i, n in enumerate((nx, ny, nz))]
D = np.full((nx, ny, nz), 1.0, np.float32)
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
t0 = time.time()
K = .042   # 덩어리 녹여 붙이는 정도(클수록 골이 얕고 넓다)
for t in TUBES:
    P, r = path(t)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; ra, rb = r[i], r[i + 1]
        m = max(ra, rb) + K * 2 + VS * 2
        i0 = np.clip(((np.minimum(a, b) - m - lo3) / VS).astype(int), 0, [nx, ny, nz]); i1 = np.clip(((np.maximum(a, b) + m - lo3) / VS).astype(int) + 2, 0, [nx, ny, nz])
        X = xs[i0[0]:i1[0]][:, None, None]; Y = ys[i0[1]:i1[1]][None, :, None]; Z = zs[i0[2]:i1[2]][None, None, :]
        pa = np.stack(np.broadcast_arrays(X - a[0], Y - a[1], Z - a[2]), -1); ba = b - a
        h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
        d = np.linalg.norm(pa - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)
        sub = D[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]
        D[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] = smin(sub, d.astype(np.float32), K)
for t in TUBES:   # 끝 컬 덩어리: 끝점에 둥근 공(r1의 1.25배)
    P, r = path(t); c = P[-1]; RB = r[-1] * 1.25
    m = RB + K * 2 + VS * 2
    i0 = np.clip(((c - m - lo3) / VS).astype(int), 0, [nx, ny, nz]); i1 = np.clip(((c + m - lo3) / VS).astype(int) + 2, 0, [nx, ny, nz])
    X = xs[i0[0]:i1[0]][:, None, None]; Y = ys[i0[1]:i1[1]][None, :, None]; Z = zs[i0[2]:i1[2]][None, None, :]
    d = np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2) - RB
    sub = D[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]; D[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] = smin(sub, d.astype(np.float32), K)
print('tubes', len(TUBES), 'grid', (nx, ny, nz), 'time %.1fs' % (time.time() - t0))
# 안쪽 부피: 두피를 띄운 껍질(머리선 위쪽만)
G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
dv = G - C; rr = np.linalg.norm(dv, axis=1); az = np.degrees(np.arctan2(dv[:, 0], dv[:, 2])); el = np.degrees(np.arcsin(np.clip(dv[:, 1] / np.maximum(rr, 1e-6), -1, 1)))
hl = -5 - 34 * (1 - np.cos(np.radians(az))) / 2               # 안쪽 부피 아래 끝: 정면은 눈썹 위(앞머리 판) → 옆·뒤는 단발 길이
hl = np.maximum(hl, -36)
inner = (rr - (rad(az, el) + .06)).reshape(nx, ny, nz)
cutv = (np.radians(hl - el) * rr).reshape(nx, ny, nz)              # 머리선 아래면 양수
inner = np.maximum(inner, cutv)
D = smin(D, inner.astype(np.float32), K * 1.4)
# 얼굴 쪽 비우기: 이마 아래 정면은 머리카락이 들어오지 않게(눈썹 위까지만)
face = (rr - (rad(az, el) + .012)).reshape(nx, ny, nz)
fz = ((np.abs(az) < 62) & (el < -9)).reshape(nx, ny, nz)
D = np.where(fz, np.maximum(D, -face), D)
D = gaussian_filter(D, .7)

# ---- 3. 메시 · 법선 · AO -----------------------------------------------------------
V, F, Nn, _ = marching_cubes(D, 0.0, spacing=(VS, VS, VS))
V = V + lo3; F = F[:, ::-1]
print('mc verts', len(V), 'tris', len(F))
gx, gy, gz = np.gradient(D, VS)
def samp(A, P):
    c = ((P - lo3) / VS).T; return map_coordinates(A, c, order=1, mode='nearest')
def normalsAt(P):
    n = np.stack([samp(gx, P), samp(gy, P), samp(gz, P)], 1); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def aoAt(P, N):
    o = np.zeros(len(P))
    for i, h in enumerate((.015, .03, .05, .075)):
        o += (h - samp(D, P + N * h)) / h * (.5 ** i)
    return np.clip(1 - o * .55, 0, 1)

def decimate(V, F, target):
    import bpy, bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new('h'); me.from_pydata([tuple(p) for p in V], [], [tuple(f) for f in F]); me.update()
    ob = bpy.data.objects.new('h', me); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, target / len(F)); m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier='d')
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    V2 = np.array([tuple(v.co) for v in bm.verts]); F2 = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return V2, F2

def pack(V, F):
    N = normalsAt(V); AO = aoAt(V, N)
    r = lambda a, k=5: np.round(a, k).ravel().tolist()
    Z = np.zeros(len(V))
    return dict(v=r(V), n=r(N, 4), ng=r(N, 4), f=F.ravel().tolist(), t=r(Z + .5, 2), tg=r(np.zeros((len(V), 3)), 1), ed=r(Z, 1), ao=r(AO, 3), tris=len(F))
Vh, Fh = decimate(V, F, 80000)
Vl, Fl = decimate(V, F, 6000)
OUT = dict(hi=pack(Vh, Fh), lo=pack(Vl, Fl), clumps=len(TUBES))
OUT['cap'] = dict(v=[0, 0, 0, 0, 0, 0, 0, 0, 0], f=[0, 1, 2], n=[0, 1, 0, 0, 1, 0, 0, 1, 0], ao=[1, 1, 1])   # 안쪽 부피가 두피를 대신함
json.dump(OUT, open('hairhq3.json', 'w'), separators=(',', ':'))
print('hi', OUT['hi']['tris'], 'lo', OUT['lo']['tris'], 'total %.1fs' % (time.time() - t0))
