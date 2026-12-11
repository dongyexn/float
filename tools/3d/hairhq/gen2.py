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
def clump(root, tip, w, th, off=.018, lift=.02, curl=.0, bend=0.0, mid=None, sh=1.0, name='', tipr=0, wave=0.0, wph=0.0):
    CL.append(dict(root=root, tip=tip, w=w, th=th, off=off, lift=lift, curl=curl, bend=bend, mid=mid, sh=sh, name=name, tipr=tipr, wave=wave, wph=wph))
PART = -20  # 살짝 옆 가르마(캐릭터 오른쪽)
# v2 · 점토 웨이브 단발(두근두근타운류 화풍 참고, 디자인은 FLOAT 자체)
# 앞머리: 두툼한 판 3갈래, 끝은 눈썹 위에서 둥글게
for i, (a0, a1, e1, w, bd) in enumerate([(-28, -38, -12, .4, -3), (-12, -12, -15, .42, 3), (4, 12, -16, .42, 5), (20, 36, -12, .38, 6)]):
    clump((PART + 6 + a0 * .45, 66 - abs(a0) * .2), (a1, e1), w, .055, off=.01, lift=.03, curl=.3, bend=bd, name='bang%d' % i, tipr=1, wave=0)
clump((PART - 26, 68), (-60, -18), .3, .05, off=.01, lift=.02, curl=.2, bend=-4, name='partR', tipr=1, wave=.4)
# 옆머리: 턱선까지 S웨이브, 끝은 바깥으로 살짝 뻗침
for s_ in (-1, 1):
    for k, (az1, e1, w, ph) in enumerate([(72, -40, .3, 0), (98, -44, .32, 1.6), (124, -42, .31, 3.0)]):
        clump((s_ * (34 + k * 30), 72), (s_ * az1, e1), w + .04, .07, off=.012, lift=.09, curl=-.9, bend=s_ * -4, name='side%d%d' % (s_, k), tipr=1, wave=1, wph=ph)
# 뒷머리: 목덜미 아래 턱선 높이까지 웨이브, 끝 말림 방향을 섞는다
JIT = [0, .6, -.4, .9, -.2, .5, -.8, .3, -.5, .7]
for k in range(10):
    az = 132 + k * (96 / 9); az = az if az <= 180 else az - 360; j = JIT[k]
    clump((az, 74), (az + j * 5, -42 + j * 4), .34 + j * .03, .072, off=.012, lift=.09, curl=-.8 + j * .15, bend=j * 6, name='back%d' % k, tipr=1, wave=1, wph=k * 1.3)
# 정수리: 덮개 덩어리 없이 모든 뿌리를 가마(정수리 뒤쪽 한 점)로 모은다

# ---- 3. 덩어리 메시 ---------------------------------------------------------------
def build(c, NS, NR):
    (a0, e0), (a1, e1) = c['root'], c['tip']
    t = np.linspace(0, 1, NS)
    s = t * t * (3 - 2 * t) * .3 + t * .7                    # 뿌리 쪽 촘촘
    az = a0 + (a1 - a0) * s + c['bend'] * np.sin(math.pi * s)
    el = e0 + (e1 - e0) * (1 - (1 - s) ** 1.25)              # 먼저 두상을 타고 넘어 내려간다
    # 두께·폭: 뿌리→1/3 지점 최대→끝으로 가늘게, 끝은 둥글게 모임
    tp = np.where(s < .33, .85 + .15 * np.sin(s / .33 * math.pi / 2), 1.0)
    if c.get('tipr'):   # 둥근 끝: 끝 18%에서 반원으로 닫힘(점토 덩어리)
        tip = np.clip((s - .82) / .18, 0, 1); tp = tp * (1 - .25 * np.clip((s - .5) / .32, 0, 1)) * np.sqrt(np.clip(1 - tip ** 2, 0, 1)) * .97 + .03
    else:
        tip = np.clip((s - .58) / .42, 0, 1); tp = tp * (1 - tip ** 1.8) * .97 + .03
    W = c['w'] * tp; TH = c['th'] * (tp ** .8)
    off = c['off'] + c['lift'] * s ** 2 + TH                 # 중심선 = 두상 + 띄움 + 두께
    P, N = shell(az, el, 0)
    P = P + N * off[:, None]
    # 끝 말림: 끝으로 갈수록 두상 쪽으로
    P = P - N * (c['curl'] * .06 * np.clip((s[:, None] - .6) / .4, 0, 1) ** 2)
    if c.get('wave'):   # S웨이브: 안팎으로 출렁(덩어리째)
        wv = c['wave'] * np.clip((s - .3) / .3, 0, 1) * np.sin(s * 2.2 * math.pi * 2 + c.get('wph', 0))
        P = P + N * (.008 * wv)[:, None]
        Bw = np.cross(np.gradient(P, axis=0), N); Bw /= np.linalg.norm(Bw, axis=1, keepdims=True)
        P = P + Bw * (.03 * wv)[:, None]      # 좌우 S자 흔들림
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

hi = assemble(64, 24); lo = assemble(14, 10)
# ---- 4. 대리 타원체(머리 전체) 법선 섞기 ---------------------------------------------
Vall = hi[0]; mn, mx = Vall.min(0), Vall.max(0); EC = (mn + mx) / 2; ER = (mx - mn) / 2
EC[1] -= .04  # 중심을 살짝 내려 윗면이 더 둥글게
def proxyN(V):
    n = (V - EC) / (ER ** 2); return n / np.linalg.norm(n, axis=1, keepdims=True)
def aoOf(V):
    d = V - C; r = np.linalg.norm(d, axis=1); az = np.degrees(np.arctan2(d[:, 0], d[:, 2])); el = np.degrees(np.arcsin(np.clip(d[:, 1] / r, -1, 1)))
    h = r - rad(az, el); return np.clip((h - .01) / .08, 0, 1)
def pack(V, F, tt, TT, ED, mix):
    Ng = vnormals(V, F); Np = proxyN(V); AO = aoOf(V)
    N = Ng * (1 - mix) + Np * mix; N /= np.linalg.norm(N, axis=1, keepdims=True)
    r = lambda a, k=5: np.round(a, k).ravel().tolist()
    return dict(v=r(V), n=r(N, 4), ng=r(Ng, 4), f=F.tolist(), t=r(tt, 3), tg=r(TT, 3), ed=r(ED, 3), ao=r(AO, 3), tris=len(F) // 3)
OUT = dict(hi=pack(*hi, .3), lo=pack(*lo, .3), ell=dict(c=EC.tolist(), r=ER.tolist()), clumps=len(CL))
# 헤어 베이스(두피): 헤어 02의 캡을 .006 띄워 재사용
cap = json.load(open('../base15/hair02_lite.json'))['cap']
CV = np.array(cap['v']).reshape(-1, 3); CF = np.array(cap['f'])
CN = vnormals(CV, CF); CV2 = CV + CN * (.045 + .05 * np.clip((CV[:, 1] - 1.15) / .2, 0, 1))[:, None]   # 안쪽 부피: 덩어리 사이 틈을 안에서 채운다
# 정수리 돔: 두상 위(높이 60~90도)에 안쪽 부피와 같은 두께로 덮는다(캡 꼭대기 구멍 가림)
NAz, NEl = 48, 10; da = np.linspace(-180, 180, NAz, endpoint=False); de = np.linspace(58, 89.5, NEl)
AA, EE = np.meshgrid(da, de, indexing='ij'); Pd, Nd = shell(AA.ravel(), EE.ravel(), 0)
Pd = Pd + Nd * (.06 + .08 * np.clip((EE.ravel()[:, None] - 60) / 14, 0, 1))   # 덩어리 표면 높이까지
add = []
for a_ in range(NAz):
    for e_ in range(NEl - 1):
        p0 = a_ * NEl + e_; p1 = ((a_ + 1) % NAz) * NEl + e_
        add += [p0, p1, p1 + 1, p0, p1 + 1, p0 + 1]
ci = len(CV2) + len(Pd); top = Pd[[a_ * NEl + NEl - 1 for a_ in range(NAz)]].mean(0)
for a_ in range(NAz): add += [a_ * NEl + NEl - 1, ((a_ + 1) % NAz) * NEl + NEl - 1, ci - len(CV2)]
add = np.array(add) + len(CV2); CV2 = np.vstack([CV2, Pd, top]); CF = np.concatenate([CF, add])
OUT['cap'] = dict(ao=[1.0] * len(CV2), v=np.round(CV2, 5).ravel().tolist(), f=CF.tolist(), n=np.round(proxyN(CV2), 4).ravel().tolist())
json.dump(OUT, open('hairhq2.json', 'w'), separators=(',', ':'))
print('clumps', len(CL), 'hi tris', OUT['hi']['tris'], 'lo tris', OUT['lo']['tris'], 'ellipsoid', np.round(EC, 3), np.round(ER, 3))
