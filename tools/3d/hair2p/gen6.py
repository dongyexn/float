"""피규어(넨도로이드)식 헤어 2파츠 — 매끈한 면을 수식으로 짓는 방식 (2026-12-11)
- 바깥 면 = 헤어 01 실루엣(방향별 최대 반지름)을 크게 흐린 매끈한 돔 → 면이 처음부터 깨끗하다.
- 앞머리 파츠: 정수리 뒤의 이음선부터 이마 끝(앞머리 끝단)까지. 뒷머리 파츠: 정수리부터 목덜미 끝단까지(앞머리 밑으로도 깔림).
- 끝단은 뾰족한 끝(삼각 물결) + 끝 사이에서 위로 올라가며 사라지는 홈 몇 줄. 끝단으로 갈수록 얇아져 날이 선다.
- 격자(가로=방위, 세로=위→아래)로 바로 사각형 면. 바깥·안쪽 면 + 끝단 이음.
사용: python3 gen6.py 01 [키=값 ...] → hair01_2p_C.json (emb2.py로 보기)
"""
import sys, json, math, os, numpy as np
from scipy.ndimage import gaussian_filter
D0 = os.path.dirname(os.path.abspath(__file__))
HID = sys.argv[1]; TAG = 'C'
P = dict(BUL=.012, BFH=45., BIN=0., FW=55., FH=-12., OFF=.0, BSIG=3.5, NB=12, BAMP=9., FN=5, FAMP=10., GD=.016, GW=3.5, GUP=.45, TH=.035, EDGE=.004, SEAM=100., FOFF=.012, SWEEP=18.)
for a in sys.argv[2:]:
    if '=' in a: k, v = a.split('='); P[k] = float(v)
    else: TAG = a
src = open(os.path.join(D0, '..', 'hairhq', 'gen2.py')).read()
G = {}; exec(src[:src.index('# ---- 2. 머리 설계')].replace("open('head_gl.json')", "open('%s')" % os.path.join(D0, '..', 'hairhq', 'head_gl.json')).replace("E0, E1, NE = -40.0, 90.0, 66", "E0, E1, NE = -66.0, 90.0, 79"), G)
C = G['C']; dirv = G['dirv']; rad = G['rad']
d = json.load(open(os.path.join(D0, '..', 'base15', 'hair%s_lite.json' % HID)))
hv = np.array(d['hair']['v']).reshape(-1, 3)

# 헤어 01 실루엣: 방향별 최대 반지름(4도 격자) → 크게 흐림
dv = hv - C; r = np.linalg.norm(dv, axis=1); az = np.degrees(np.arctan2(dv[:, 0], dv[:, 2])); el = np.degrees(np.arcsin(dv[:, 1] / r))
NA, NE = 90, 46
ia = np.clip(((az + 180) / 4).astype(int), 0, NA - 1); ie = np.clip(((el + 90) / 4).astype(int), 0, NE - 1)
RM = np.full((NA, NE), np.nan); np.fmax.at(RM, (ia, ie), r)
A_ = -180 + 4 * (np.arange(NA) + .5); E_ = -90 + 4 * (np.arange(NE) + .5)
AA, EE = np.meshgrid(A_, E_, indexing='ij'); RH = rad(AA, EE)
HEM = np.full(NA, 90.)                                             # 방위별 머리카락 최저 고도(끝단)
for i in range(NA):
    m = ia == i
    if m.any(): HEM[i] = np.percentile(el[m], 3)
M = np.where(np.isnan(RM), RH + .035, RM); M = np.maximum(M, RH + .02)
M = gaussian_filter(M, P['BSIG'], mode=('wrap', 'nearest'))
HEM = gaussian_filter(HEM, 2.5, mode='wrap')
def outerR(a, e):
    fa = ((np.asarray(a) + 180) % 360) / 4 - .5; fe = (np.clip(e, -88, 88) + 90) / 4 - .5
    i0 = np.floor(fa).astype(int); j0 = np.clip(np.floor(fe).astype(int), 0, NE - 2); ta = fa - i0; te = np.clip(fe - j0, 0, 1)
    i0 %= NA; i1 = (i0 + 1) % NA
    return (M[i0, j0] * (1 - ta) * (1 - te) + M[i1, j0] * ta * (1 - te) + M[i0, j0 + 1] * (1 - ta) * te + M[i1, j0 + 1] * ta * te) + P['OFF']
def hemAt(a):
    fa = ((np.asarray(a) + 180) % 360) / 4 - .5; i0 = np.floor(fa).astype(int); t = fa - i0
    return HEM[i0 % NA] * (1 - t) + HEM[(i0 + 1) % NA] * t
def spikes(u, n, amp, ph=0.):
    """u∈[0,1] 끝단 물결: 끝(아래로 뾰족)과 끝 사이(위로 둥근). 반환 = 고도 감소량(도), 홈 위치까지의 거리(0..1)"""
    x = u * n + ph; f = x - np.floor(x)                             # 0..1 한 끝 안
    tip = amp * (1 - np.abs(2 * f - 1)) ** 2.2                       # 가운데가 가장 아래로(뾰족)
    gap = np.abs(f - 0) ; gap = np.minimum(gap, 1 - f)              # 끝 사이(홈)까지 거리
    return tip, gap

def shell(AZ, ELtop, ELbot, n, amp, ph, offAdd, sweep=0.):
    """AZ: (NU,) 방위, ELtop/ELbot: (NU,) 위·아래 고도 → (NU,NV) 바깥·안쪽 점"""
    NU, NV = len(AZ), 120
    u = np.linspace(0, 1, NU)[:, None]; v = np.linspace(0, 1, NV)[None, :]
    tip, gap = spikes(u, n, amp, ph)
    elb = ELbot[:, None] - tip
    E = ELtop[:, None] + (elb - ELtop[:, None]) * v
    Az = AZ[:, None] + sweep * v ** 1.5 * np.sign(AZ[:, None] + 1e-6) * (np.abs(AZ[:, None]) < 120)   # 앞머리는 바깥으로 쓸림
    D = dirv(Az, E)
    ro = outerR(Az, np.minimum(E, 88)) + offAdd
    groove = P['GD'] * np.exp(-(gap * n * 2 / P['GW'] * 3) ** 2) * np.clip((v - (1 - P['GUP'])) / P['GUP'], 0, 1) ** 1.2
    bul = P['BUL'] * np.cos(gap * 2 * math.pi) * np.clip((v - (1 - P['GUP'])) / P['GUP'], 0, 1) ** .7
    th = P['EDGE'] + (P['TH'] - P['EDGE']) * np.clip((1 - v) / .35, 0, 1) ** .8   # 끝단으로 얇아짐
    Ro = ro - groove + bul
    Ri = np.maximum(Ro - th, rad(Az, E) + .004)
    Ri = np.minimum(Ri, Ro - P['EDGE'])
    return C + D * Ro[..., None], C + D * Ri[..., None]

def closed(Po, Pi, wrapU):
    NU, NV = Po.shape[:2]
    V = np.concatenate([Po.reshape(-1, 3), Pi.reshape(-1, 3)]); off = NU * NV; Q = []
    for i in range(NU - (0 if wrapU else 1)):
        i2 = (i + 1) % NU
        for j in range(NV - 1):
            a, b, c, d_ = i * NV + j, i2 * NV + j, i2 * NV + j + 1, i * NV + j + 1
            Q.append([a, d_, c, b]); Q.append([off + a, off + b, off + c, off + d_])
        a, b = i * NV + NV - 1, i2 * NV + NV - 1; Q.append([a, b, off + b, off + a])          # 끝단 이음
        if not wrapU:
            pass
    if not wrapU:                                                     # 옆 가장자리 이음
        for i in (0, NU - 1):
            for j in range(NV - 1):
                a, d_ = i * NV + j, i * NV + j + 1
                Q.append([a, off + a, off + d_, d_] if i == 0 else [a, d_, off + d_, off + a])
    for j in range(NV - 1):                                           # 위 가장자리(앞머리 이음선)
        pass
    return V, Q

out = {}
# 뒷머리: 방위 전체, 정수리(88도) → 끝단
NUb = 361; AZb = np.linspace(-180, 180, NUb)
hemb = hemAt(AZb)
front = np.abs(AZb) < P['SEAM'] * .9
hemb = np.where(front, np.maximum(hemb, P['BFH']), hemb)                  # 앞쪽(얼굴)은 앞머리 밑에 숨게 높게
Po, Pi = shell(AZb, np.full(NUb, 88.), hemb, int(P['NB']), P['BAMP'], .5, -P['BIN'] * front[:, None] * 0 + 0.)
V, Q = closed(Po, Pi, True); out['back'] = {'v': np.round(V, 5).ravel().tolist(), 'q': Q}
# 앞머리: 방위 ±SEAM, 정수리 뒤 이음선(105도 → 옆은 25도) → 이마 끝단
NUf = 181; AZf = np.linspace(-P['SEAM'], P['SEAM'], NUf)
etop = 25 + 80 * np.cos(np.radians(AZf / P['SEAM'] * 90)) ** .6
hemf = hemAt(AZf); hemf = np.where(np.abs(AZf) < P['FW'], np.minimum(hemf, P['FH']), hemf)
Po, Pi = shell(AZf, etop, hemf, int(P['FN']), P['FAMP'], .5, P['FOFF'], P['SWEEP'])
V, Q = closed(Po, Pi, False); out['front'] = {'v': np.round(V, 5).ravel().tolist(), 'q': Q}
json.dump({'opt': TAG, 'params': P, 'parts': out}, open(os.path.join(D0, 'hair%s_2p_%s.json' % (HID, TAG)), 'w'))
print('back quads', len(out['back']['q']), 'front quads', len(out['front']['q']))
