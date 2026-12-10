"""FLOAT 헤어 고품질 원본 생성기 (2026-12-11)
- 헤어 02와 무관한 새 머리: 사이드로 쓸린 앞머리 + 둥근 단발.
- 두상(base15 머리)을 따라 덩어리(clump) 띠를 곡선 경로로 만든다. 폴리곤 제한 없음(hi) / 같은 설계로 해상도만 낮춘 저폴리(lo).
- 법선: 덩어리 자체 법선과 머리 전체를 감싸는 타원체(대리 형상) 법선을 섞는다(normal sphering) → 홈은 실루엣에만, 음영은 공처럼 매끈.
출력: hairhq.json  {hi:{parts:[...]}, lo:{...}, cap:{...}}  좌표 = three.js(Y 위, +Z 정면), base15 머리 모델 공간.
"""
import json, math, numpy as np

HEAD = json.load(open('head_gl.json'))
HV = np.array(HEAD['v']).reshape(-1, 3); HF = np.array(HEAD['f']).reshape(-1, 3)
C = np.array([0.0, 1.06, 0.02])            # 두상 중심(광선 시작점)

# ---- 1. 두상 반지름 격자 r(az, el) -------------------------------------------------
A0, A1, NA = -180.0, 180.0, 181           # az: 0 = 정면(+z), +90 = 캐릭터 왼쪽(+x)
E0, E1, NE = -40.0, 90.0, 66              # el: 0 = 수평, 90 = 정수리
AZ = np.linspace(A0, A1, NA); EL = np.linspace(E0, E1, NE)
def dirv(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], -1)
def raycast(O, D):
    v0, v1, v2 = HV[HF[:, 0]], HV[HF[:, 1]], HV[HF[:, 2]]
    e1, e2 = v1 - v0, v2 - v0
    out = np.full(len(D), np.nan)
    for i in range(0, len(D), 512):
        d = D[i:i + 512][:, None, :]
        p = np.cross(d, e2[None]); det = (e1[None] * p).sum(-1)
        ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        s = O - v0[None]; u = (s * p).sum(-1) * inv
        q = np.cross(s, e1[None]); v = (d * q).sum(-1) * inv; t = (e2[None] * q).sum(-1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        t = np.where(hit, t, np.inf).max(-1, initial=-np.inf) if False else np.where(hit, t, -np.inf).max(-1)
        out[i:i + 512] = np.where(np.isfinite(t), t, np.nan)
    return out
G = np.stack(np.meshgrid(AZ, EL, indexing='ij'), -1).reshape(-1, 2)
R = raycast(C, dirv(G[:, 0], G[:, 1])).reshape(NA, NE)
# 구멍 메우기 + 부드럽게(두상만, 귀·코 같은 돌출은 무시하려고 강하게)
for j in range(NE):
    col = R[:, j]; m = np.isnan(col)
    if m.all(): R[:, j] = np.nanmean(R); continue
    col[m] = np.interp(np.where(m)[0], np.where(~m)[0], col[~m]); R[:, j] = col
def blur(X, k, it):
    for _ in range(it):
        Y = X.copy()
        Y[1:-1] = (X[:-2] + X[1:-1] * k + X[2:]) / (k + 2)
        Y[0] = Y[-1] = (X[-2] + X[0] * k + X[1]) / (k + 2)
        Z = Y.copy(); Z[:, 1:-1] = (Y[:, :-2] + Y[:, 1:-1] * k + Y[:, 2:]) / (k + 2); X = Z
    return X
R = blur(R, 2, 6)
def rad(az, el):
    az = (np.asarray(az, float) + 180) % 360 - 180; el = np.clip(el, E0, E1)
    fi = (az - A0) / (A1 - A0) * (NA - 1); fj = (el - E0) / (E1 - E0) * (NE - 1)
    i0 = np.clip(np.floor(fi).astype(int), 0, NA - 2); j0 = np.clip(np.floor(fj).astype(int), 0, NE - 2)
    a = fi - i0; b = fj - j0
    return (R[i0, j0] * (1 - a) * (1 - b) + R[i0 + 1, j0] * a * (1 - b) + R[i0, j0 + 1] * (1 - a) * b + R[i0 + 1, j0 + 1] * a * b)
def shell(az, el, off=0.0):
    d = dirv(az, el); r = rad(az, el)[..., None]
    p = C + d * r
    h = .6
    px = C + dirv(az + h, el) * rad(az + h, el)[..., None]; pe = C + dirv(az, el + h) * rad(az, el + h)[..., None]
    n = np.cross(px - p, pe - p); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    n = np.where((n * d).sum(-1, keepdims=True) < 0, -n, n)
    return p + n * off, n

# ---- 2. 머리 설계: 덩어리 목록 -------------------------------------------------------
# root/tip: (az, el) 도. w: 폭(두상 위 거리), th: 두께, off: 뿌리 띄움, lift: 끝 들림, curl: 끝 안쪽 말림, bend: 중간 휘어짐(az 방향, 도)
CL = []
def clump(root, tip, w, th, off=.018, lift=.02, curl=.0, bend=0.0, mid=None, sh=1.0, name=''):
    CL.append(dict(root=root, tip=tip, w=w, th=th, off=off, lift=lift, curl=curl, bend=bend, mid=mid, sh=sh, name=name))
PART = -28  # 가르마(캐릭터 오른쪽)
# 앞머리: 가르마 쪽에서 왼쪽(+x)으로 쓸려 내려와 눈썹에 걸친다. 끝 높이·폭을 조금씩 다르게
for i, (a0, a1, e1, w, bd) in enumerate([(-32, -46, -10, .27, -4), (-20, -26, -15, .3, 5), (-8, -4, -17, .31, 8), (4, 16, -16, .3, 10), (16, 36, -13, .29, 9), (28, 56, -8, .26, 7), (36, 72, -6, .22, 6)]):
    clump((PART + 8 + a0 * .35, 64 - abs(a0) * .25), (a1, e1), w, .034, off=.006, lift=.012, curl=.35, bend=bd, name='bang%d' % i)
clump((PART - 6, 72), (-66, -8), .22, .034, off=.006, lift=.01, curl=.4, bend=-6, name='partR')
# 옆머리: 관자놀이를 덮고 귀 윗부분을 살짝 덮으며 뾰족하게
for s_ in (-1, 1):
    for k, (az1, e1, w) in enumerate([(80, -16, .22), (100, -20, .23), (120, -24, .23)]):
        clump((s_ * (38 + k * 22), 72), (s_ * az1, e1), w, .038, off=.006, lift=.008, curl=.55, bend=s_ * -5, name='side%d%d' % (s_, k))
# 뒷머리: 정수리에서 내려와 목덜미 위에서 안쪽으로 말리는 단발
JIT = [0, .6, -.4, .9, -.2, .5, -.8, .3, -.5, .7, -.3, .4]   # 덩어리마다 길이·폭·휨을 조금씩 다르게(같은 모양 반복 금지)
for k in range(12):
    az = 128 + k * (104 / 11); az = az if az <= 180 else az - 360; j = JIT[k]
    clump((az * .45, 82), (az + j * 6, -27 - 5 * math.sin(k / 11 * math.pi) + j * 5), .25 + j * .03, .042, off=.006, lift=.012, curl=.6 + j * .15, bend=j * 7, name='back%d' % k)
# 정수리 덮개
for k in range(6):
    az = -150 + k * 60
    clump((az, 88), (az + 20, 50), .28, .03, off=.006, lift=.0, curl=.0, bend=8, name='crown%d' % k)

# ---- 3. 덩어리 메시 ---------------------------------------------------------------
def build(c, NS, NR):
    (a0, e0), (a1, e1) = c['root'], c['tip']
    t = np.linspace(0, 1, NS)
    s = t * t * (3 - 2 * t) * .3 + t * .7                    # 뿌리 쪽 촘촘
    az = a0 + (a1 - a0) * s + c['bend'] * np.sin(math.pi * s)
    el = e0 + (e1 - e0) * (1 - (1 - s) ** 1.25)              # 먼저 두상을 타고 넘어 내려간다
    # 두께·폭: 뿌리→1/3 지점 최대→끝으로 가늘게, 끝은 둥글게 모임
    tp = np.where(s < .33, .85 + .15 * np.sin(s / .33 * math.pi / 2), 1.0)
    tip = np.clip((s - .58) / .42, 0, 1); tp = tp * (1 - tip ** 1.8) * .97 + .03     # 끝은 늦게 모여 뾰족하되 둥근 어깨
    W = c['w'] * tp; TH = c['th'] * (tp ** .8)
    off = c['off'] + c['lift'] * s ** 2 + TH                 # 중심선 = 두상 + 띄움 + 두께
    P, N = shell(az, el, 0)
    P = P + N * off[:, None]
    # 끝 말림: 끝으로 갈수록 두상 쪽으로
    P = P - N * (c['curl'] * .06 * tip[:, None] ** 2)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    B = np.cross(T, N); B /= np.linalg.norm(B, axis=1, keepdims=True)
    Nn = np.cross(B, T)
    ph = np.linspace(0, 2 * math.pi, NR, endpoint=False)
    cu, sv = np.cos(ph), np.sin(ph)
    sv = np.where(sv > 0, np.abs(sv) ** .75, -np.abs(sv) ** 1.3)   # 윗면은 둥글게 부풀고 아랫면은 납작하게(두상에 붙게)
    V = (P[:, None, :] + B[:, None, :] * (W[:, None, None] * cu[None, :, None] * .5)
         + Nn[:, None, :] * (TH[:, None, None] * sv[None, :, None]))
    V = V.reshape(-1, 3)
    F = []
    for i in range(NS - 1):
        for j in range(NR):
            a = i * NR + j; b = i * NR + (j + 1) % NR; cc = (i + 1) * NR + (j + 1) % NR; d = (i + 1) * NR + j
            F += [a, b, cc, a, cc, d]
    # 뿌리 막기(가운데 점)
    rc = len(V); V = np.vstack([V, P[0]])
    for j in range(NR): F += [rc, (j + 1) % NR, j]
    tc = len(V); V = np.vstack([V, P[-1]])
    base = (NS - 1) * NR
    for j in range(NR): F += [tc, base + j, base + (j + 1) % NR]
    tt = np.concatenate([np.repeat(s, NR), [0, 1]])
    ED = np.concatenate([np.tile(np.abs(np.cos(ph)) ** 6, NS), [0, 0]])
    TT = np.vstack([np.repeat(T, NR, 0), T[0], T[-1]])
    return V, np.array(F), tt, TT, ED

def vnormals(V, F):
    F = F.reshape(-1, 3); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)

def assemble(NS, NR):
    allV, allF, allT, allTT, allE, off = [], [], [], [], [], 0
    for c in CL:
        V, F, tt, TT, ED = build(c, NS, NR)
        allV.append(V); allF.append(F + off); allT.append(tt); allTT.append(TT); allE.append(ED); off += len(V)
    V = np.vstack(allV); F = np.concatenate(allF); tt = np.concatenate(allT); TT = np.vstack(allTT); ED = np.concatenate(allE)
    return V, F, tt, TT, ED

hi = assemble(56, 22); lo = assemble(11, 8)
# ---- 4. 대리 타원체(머리 전체) 법선 섞기 ---------------------------------------------
Vall = hi[0]; mn, mx = Vall.min(0), Vall.max(0); EC = (mn + mx) / 2; ER = (mx - mn) / 2
EC[1] -= .04  # 중심을 살짝 내려 윗면이 더 둥글게
def proxyN(V):
    n = (V - EC) / (ER ** 2); return n / np.linalg.norm(n, axis=1, keepdims=True)
def pack(V, F, tt, TT, ED, mix):
    Ng = vnormals(V, F); Np = proxyN(V)
    N = Ng * (1 - mix) + Np * mix; N /= np.linalg.norm(N, axis=1, keepdims=True)
    r = lambda a, k=5: np.round(a, k).ravel().tolist()
    return dict(v=r(V), n=r(N, 4), ng=r(Ng, 4), f=F.tolist(), t=r(tt, 3), tg=r(TT, 3), ed=r(ED, 3), tris=len(F) // 3)
OUT = dict(hi=pack(*hi, .55), lo=pack(*lo, .55), ell=dict(c=EC.tolist(), r=ER.tolist()), clumps=len(CL))
# 헤어 베이스(두피): 헤어 02의 캡을 .006 띄워 재사용
cap = json.load(open('../base15/hair02_lite.json'))['cap']
CV = np.array(cap['v']).reshape(-1, 3); CF = np.array(cap['f'])
CN = vnormals(CV, CF); CV2 = CV + CN * .006
OUT['cap'] = dict(v=np.round(CV2, 5).ravel().tolist(), f=CF.tolist(), n=np.round(proxyN(CV2), 4).ravel().tolist())
json.dump(OUT, open('hairhq.json', 'w'), separators=(',', ':'))
print('clumps', len(CL), 'hi tris', OUT['hi']['tris'], 'lo tris', OUT['lo']['tris'], 'ellipsoid', np.round(EC, 3), np.round(ER, 3))
