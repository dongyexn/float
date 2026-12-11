"""FLOAT 헤어 5차: 잎 모양 덩어리를 겹겹이 얹는 방식 (2026-12-11, 사용자 레퍼런스의 와이어 구조를 보고)
- 덩어리 하나 = 두피 위 곡선 경로를 따라가는 잎(뿌리 넓고 끝 뾰족), 단면은 위가 둥근 렌즈 → 덩어리끼리 골이 생긴다.
- 안쪽 층(낮게) / 바깥 층(높게)을 엇갈려 얹어 볼륨과 겹침을 만든다. 아래에는 두피 껍질(cap)이 빈틈을 막는다.
- 메시는 처음부터 사각형 격자(경로 방향 × 폭 방향).
사용: python3 gen5.py out.json
"""
import json, sys, math, numpy as np
src = open('../hairhq/gen2.py').read()
exec(src[:src.index('# ---- 2. 머리 설계')].replace("open('head_gl.json')", "open('../hairhq/head_gl.json')").replace("E0, E1, NE = -40.0, 90.0, 66", "E0, E1, NE = -66.0, 90.0, 79"))   # C, rad(), shell(), dirv()

P_VOL = .08
LEAVES = []
def leaf(root, tip, W, T=.032, lift=.03, ctrl=None, tipLift=None, layer=1, curl=0.):
    LEAVES.append(dict(root=root, tip=tip, ctrl=ctrl, W=W, T=T, lift=lift, tl=tipLift if tipLift is not None else lift * .55, curl=curl))

# ---- 설계: az 0=정면, +90=캐릭터 왼쪽, 180=뒤 / el 90=정수리 (C=(0,1.06,.02) 기준: 눈썹≈-15, 눈≈-27, 귀 아래≈-42) ----
for s in (-1, 1):
    # 앞머리: 가르마에서 관자놀이로 쓸리는 큰 커튼 덩어리 + 그 바깥 아래 한 장(끝이 바깥으로 살짝 튄다)
    leaf((s * 10, 82), (s * 62, -8), 50, T=.05, lift=.058, ctrl=(s * 30, 30), tipLift=.055)
    leaf((s * 6, 80), (s * 34, -2), 30, T=.044, lift=.05, ctrl=(s * 16, 18), tipLift=.05)              # 커튼 안쪽 끝(이마 가운데 ∩)
    leaf((s * 22, 82), (s * 60, -14), 46, T=.044, lift=.045, ctrl=(s * 40, 40), tipLift=.055)
    # 옆머리: 눈 옆으로 떨어지는 가닥 + 앞에서 뒤로 비스듬히 쓸리는 S자 두 장(귀 윗부분을 덮음)
    leaf((s * 44, 56), (s * 68, -28), 30, T=.036, lift=.05, ctrl=(s * 60, 22), tipLift=.05)
    leaf((s * 34, 76), (s * 112, -30), 44, T=.044, lift=.055, ctrl=(s * 86, 44), tipLift=.03)
    leaf((s * 60, 74), (s * 134, -32), 44, T=.044, lift=.05, ctrl=(s * 106, 40), tipLift=.03)
    # 윗머리: 정수리에서 옆으로
    leaf((s * 14, 80), (s * 84, 36), 42, T=.044, lift=.055, ctrl=(s * 48, 74), tipLift=.05)
    leaf((s * 160, 80), (s * 100, 40), 40, T=.044, lift=.055, ctrl=(s * 130, 74), tipLift=.05)
# 뒷머리(레퍼런스 뒷면): 정수리에서 내려오는 큰 가운데 덩어리 + 좌우로 괄호처럼 휘어 감싸는 덩어리, 아래층 끝이 사이로
leaf((180, 76), (180, -30), 80, T=.05, lift=.055, tipLift=.03)
for s in (-1, 1):
    leaf((s * 166, 78), (s * 148, -30), 48, T=.048, lift=.05, ctrl=(s * 136, 22), tipLift=.035)
    leaf((s * 146, 74), (s * 120, -30), 46, T=.046, lift=.05, ctrl=(s * 106, 22), tipLift=.05)
    leaf((s * 172, 52), (s * 162, -36), 40, T=.034, lift=.03, tipLift=.025)                            # 아래층
    leaf((s * 150, 50), (s * 134, -36), 40, T=.034, lift=.03, tipLift=.03)

def bez(a, c, b, s):
    a, c, b = map(np.array, (a, c, b)); s = s[:, None]
    return (1 - s) ** 2 * a + 2 * (1 - s) * s * c + s ** 2 * b

def wrap(az): return (np.asarray(az) + 180) % 360 - 180
def build(L, NS, NU):
    s = np.linspace(0, 1, NS)
    r0, t0 = np.array(L['root'], float), np.array(L['tip'], float)
    d = t0 - r0; d[0] = wrap(d[0]); t0 = r0 + d
    c = np.array(L['ctrl'], float) if L['ctrl'] else (r0 + t0) / 2
    if L['ctrl']: c[0] = r0[0] + wrap(c[0] - r0[0])
    A = bez(r0, c, t0, s)                                     # (az, el) 경로
    tg = np.gradient(A, axis=0); ce = np.cos(np.radians(np.clip(A[:, 1], -70, 70)))          # 정수리 근처에서 폭이 경도로 폭주하지 않게
    px = -tg[:, 1]; py = tg[:, 0] * ce; nn = np.hypot(px, py) + 1e-9; px /= nn; py /= nn
    w = L['W'] / 2 * np.clip(np.sin(np.clip(s / .12, 0, 1) * math.pi / 2), .5, 1) * np.clip(1 - s ** 2, 0, 1) ** .9   # 넓게 가다 끝은 뾰족하게
    th = (L['T'] * np.sqrt(np.clip(1 - s ** 2, 0, 1)) + .003) * np.clip(s / .16, 0, 1) ** .6
    lift = L['lift'] + (L['tl'] - L['lift']) * s ** 1.5
    lift = lift * np.clip(s / .2, 0, 1) ** .8
    u = np.cos(np.linspace(math.pi, 0, NU))                  # -1..1, 가장자리에 촘촘
    AZ = A[:, 0:1] + (px / ce)[:, None] * w[:, None] * u[None]
    EL = A[:, 1:2] + py[:, None] * w[:, None] * u[None]
    P, N = shell(AZ, EL, 0)
    bul = np.sqrt(np.clip(1 - u ** 2, 0, 1))[None]
    hang = (np.clip(-22 - EL, 0, None) / 24) ** 2 * .05                 # 귀 아래로는 두상을 감지 않고 떨어지게
    vol = P_VOL * np.clip((EL + 30) / 50, 0, 1) ** .8                     # 레퍼런스처럼 머리 전체를 크게 부풀림
    off_top = hang + vol + lift[:, None] + th[:, None] * bul - L['curl'] * u[None] ** 2
    off_bot = hang + vol + lift[:, None] - th[:, None] * .3 * bul
    top = P + N * off_top[..., None]; bot = P + N * off_bot[..., None]
    # 고리: 위 면(u: -1→1) + 아래 면(u: 1→-1, 양 끝 제외)
    ring = np.concatenate([top, bot[:, ::-1][:, 1:-1]], 1)
    sh = np.concatenate([.62 + .38 * bul[0], np.full(NU - 2, .45)])[None].repeat(NS, 0)
    M = ring.shape[1]
    q = []
    for i in range(NS - 1):
        for j in range(M):
            a, b = i * M + j, i * M + (j + 1) % M
            q.append((a, b, b + M, a + M))
    return ring.reshape(-1, 3), np.array(q), sh.reshape(-1)

CAPN = []
def cap(NA_, NE_):
    az = np.linspace(-180, 180, NA_); el = np.linspace(-34, 90, NE_)
    Aa, Ee = np.meshgrid(az, el, indexing='ij')
    hl = np.where(np.abs(Aa) < 30, 40 - np.abs(Aa) * .6, np.interp(np.abs(Aa), [30, 70, 120, 180], [22, -12, -26, -30]))
    E2 = hl + (90 - hl) * (Ee - el[0]) / (el[-1] - el[0])
    P, N = shell(Aa, np.minimum(E2, 89.4), 0)
    N = N + dirv(Aa, E2) * 1.0; N /= np.linalg.norm(N, axis=-1, keepdims=True)      # 정수리 극점에서 법선이 틀어지지 않게
    P = P + N * (.022 + .11 * (lambda x: x * x * (3 - 2 * x))(np.clip((E2 - 38) / 44, 0, 1)) + P_VOL * np.clip((E2 + 30) / 50, 0, 1) ** .8)[..., None]      # 정수리 볼륨: 잎 뿌리가 이 안으로 묻힌다
    P[:, -1] = P[:, -1].mean(0)                                            # 극점 닫기
    q = []
    for i in range(NA_ - 1):
        for j in range(NE_ - 1):
            a = i * NE_ + j; q.append((a, a + NE_, a + NE_ + 1, a + 1))
    CAPN.append(N.reshape(-1, 3))
    return P.reshape(-1, 3), np.array(q), (.5 + .45 * np.clip((E2 - 55) / 25, 0, 1)).reshape(-1)

def assemble(NS, NU, capN):
    V, Q, SH = [], [], []; o = 0
    for L in LEAVES:
        v, q, sh = build(L, NS, NU); V.append(v); Q.append(q + o); SH.append(sh); o += len(v)
    v, q, sh = cap(*capN); V.append(v); Q.append(q + o); SH.append(sh)
    return np.concatenate(V), np.concatenate(Q), np.concatenate(SH)

def pack(V, Q, SH):
    F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vn = np.zeros_like(V)
    for k in range(3): np.add.at(vn, F[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    cn = CAPN.pop(0); vn[-len(cn):] = -cn if (vn[-len(cn):] * cn).sum() < 0 else cn
    out = (vn * (V - C)).sum(1) < 0                           # 바깥을 보게(대부분)
    if out.mean() > .5: F = F[:, ::-1]; vn = -vn
    pr = V - C; pr /= np.linalg.norm(pr, axis=1, keepdims=True)
    ns = .5 * vn + .5 * pr; ns /= np.linalg.norm(ns, axis=1, keepdims=True)
    r = lambda a, k=5: np.round(a, k).ravel().tolist(); Z = np.zeros(len(V))
    return dict(v=r(V), n=r(vn, 4), ng=r(vn, 4), f=F.ravel().tolist(), q=Q.ravel().tolist(), t=r(Z + .5, 2), tg=r(np.zeros((len(V), 3)), 1), ed=r(Z, 1), ao=r(SH, 3), tris=len(F))

import os
if os.environ.get('ONLY'): LEAVES[:] = [LEAVES[int(i)] for i in os.environ['ONLY'].split(',')]
O = dict(hi=pack(*assemble(56, 17, (91, 40))), lo=pack(*assemble(14, 5, (37, 14))), clumps=len(LEAVES))
O['cap'] = dict(v=[0] * 9, f=[0, 1, 2], n=[0, 1, 0] * 3, ao=[1, 1, 1])
json.dump(O, open(sys.argv[1], 'w'), separators=(',', ':'))
print('leaves', len(LEAVES), 'hi', O['hi']['tris'], 'lo', O['lo']['tris'])
