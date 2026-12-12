# FLOAT 효과음 만들기 — 동물의 숲처럼 나무·건반 타악기 위주의 부드럽고 통통 튀는 소리
# 재료: VCSL(Versilian Community Sample Library, CC0) 실연주 샘플 + 짧은 합성(노이즈·사인 스윕)
# 출력: tools/3d/sfx/*.wav (24kHz 모노 16비트) — mkplay.py가 base64로 index.html에 싣는다
# python3 tools/3d/sfx/mksfx.py [VCSL 경로]   (VCSL: https://github.com/sgossner/VCSL, 필요한 폴더만 sparse checkout)
import os, sys, glob, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from math import gcd

V = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('VCSL', '/home/claude/mc/src/vcsl')
OUT = os.path.dirname(os.path.abspath(__file__))
SR = 24000
I, P, M = V + '/Idiophones/Struck Idiophones', V + '/Idiophones/Plucked Idiophones', V + '/Membranophones/Struck Membranophones'
rng = np.random.default_rng(7)

def load(p):
    x, sr = sf.read(p, dtype='float64', always_2d=True); x = x.mean(1)
    g = gcd(SR, sr); x = resample_poly(x, SR // g, sr // g)
    e = np.abs(x); i0 = max(0, int(np.argmax(e > e.max() * 0.04)) - 24)
    x = x[i0:]; return x / (np.abs(x).max() + 1e-12)

_pc = {}
def f0midi(p):
    """샘플의 실제 음높이(파일 이름 옥타브 표기가 라이브러리마다 달라서 직접 잰다)."""
    if p in _pc: return _pc[p]
    import librosa
    x = load(p)[: int(0.5 * SR)]
    f, v, _ = librosa.pyin(x, fmin=60, fmax=4200, sr=SR, frame_length=1024)
    m = float(librosa.hz_to_midi(np.nanmedian(f[v]))) if v.any() else None
    _pc[p] = m; return m

NAMES = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def bank(pattern):
    """음높이를 재되, 파일 이름의 음이름과 어긋나는 측정(배음을 잡은 경우)은 이름+옥타브 보정값으로 대신한다."""
    import re
    rows = []
    for p in sorted(glob.glob(pattern)):
        mm = re.search(r'_([A-G]#?)(-?\d)_', os.path.basename(p))
        nm = 12 * (int(mm.group(2)) + 1) + NAMES[mm.group(1)] if mm else None
        rows.append((p, nm, f0midi(p)))
    offs = [round((m - n) / 12) * 12 for p, n, m in rows if n is not None and m is not None and abs(((m - n) + 6) % 12 - 6) < 0.6]
    off = int(np.median(offs)) if offs else 0
    out = []
    for p, n, m in rows:
        if m is not None and (n is None or abs(((m - n) + 6) % 12 - 6) < 0.6): out.append((m, p))
        elif n is not None: out.append((float(n + off), p))
    assert out, pattern
    return out

def tone(bk, midi, length=None):
    m0, p = min(bk, key=lambda q: abs(q[0] - midi))
    x = load(p); r = 2 ** ((midi - m0) / 12)              # r>1 = 높게(빨리)
    n = int(round(len(x) / r)); x = np.interp(np.arange(n) * r, np.arange(len(x)), x)
    if length: x = fit(x, length)
    return x

def shift(x, semis):
    r = 2 ** (semis / 12); n = int(round(len(x) / r))
    return np.interp(np.arange(n) * r, np.arange(len(x)), x)

def fit(x, length, fade=0.03):
    n = int(length * SR); x = np.pad(x, (0, max(0, n - len(x))))[:n]
    k = int(fade * SR); x[-k:] *= np.linspace(1, 0, k) ** 2; return x

def lp(x, fc, o=2): return sosfilt(butter(o, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, o=2): return sosfilt(butter(o, fc, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)

def env(n, att, dec):
    t = np.arange(n) / SR; return np.clip(t / max(att, 1e-4), 0, 1) * np.exp(-np.clip(t - att, 0, None) / dec)

def noise(dur, a, b, att=0.003, dec=0.05):
    n = int(dur * SR); return bp(rng.standard_normal(n), a, b) * env(n, att, dec)

def sweep(f0, f1, dur, att=0.006, dec=None, shape='sine'):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) if shape == 'sine' else (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph))
    e = np.clip(t / att, 0, 1) * (np.exp(-t / dec) if dec else np.clip((dur - t) / (dur * 0.6), 0, 1) ** 1.5)
    return y * e

def mix(*parts, length=None):
    """parts: (신호, 시작초, 크기)"""
    end = max(int(t * SR) + len(x) for x, t, g in parts)
    out = np.zeros(max(end, int((length or 0) * SR)))
    for x, t, g in parts:
        i = int(t * SR); out[i:i + len(x)] += x * g
    return fit(out, length) if length else out

def save(name, x, rms_db, lpf=10000):
    x = lp(x, lpf, 2)
    x = x - np.mean(x)
    e = np.abs(x); act = e > e.max() * 0.05
    cur = 20 * np.log10(np.sqrt((x[act] ** 2).mean()) + 1e-12)
    x = x * 10 ** ((rms_db - cur) / 20)
    pk = np.abs(x).max()
    if pk > 0.89: x *= 0.89 / pk
    k = int(0.004 * SR); x[:k] *= np.linspace(0, 1, k) ** 0.5    # 첫 샘플 딸깍 방지
    k = int(0.02 * SR); x[-k:] *= np.linspace(1, 0, k)
    sf.write(f'{OUT}/{name}.wav', x.astype(np.float32), SR, subtype='PCM_16')
    print(f'{name:10s} {len(x) / SR:5.2f}s  peak {20 * np.log10(np.abs(x).max()):5.1f}dB')

XY = bank(I + '/Xylophone/Soft Mallets/*_pp_*.wav')
MAR = bank(I + '/Marimba/*_soft_01.wav')
KAL = bank(P + '/Kalimba, Kenya/*.wav')
GL = bank(I + '/Glockenspiel/glock_soft_*.wav')
CHI = bank(I + '/Hand Chimes/sus_*.wav')
WB = lambda k='pp_rr1': load(f'{I}/Woodblock/wood_click_{k}.wav')
SLO = lambda v=1: load(f'{I}/Slit Drum/LogDrumLo_MedM_v{v}_rr1_Sum.wav')
SHI = lambda v=1: load(f'{I}/Slit Drum/LogDrumHi_MedM_v{v}_rr1_Sum.wav')
CLV = lambda v=1: load(f'{I}/Claves/Claves1_Hit_v{v}_rr1_Mid.wav')
BGL = lambda v=1: load(f'{M}/Bongos/BongoL_HitMuted2_v{v}_rr1_Mid.wav')
RAT = load(f'{I}/Ratchet/Ratchet2_Crank_v1_rr1_Mid.wav')

C5 = 72
# ---- UI ----
save('tap', mix((shift(WB('pp_rr1'), 4), 0, 0.8), (tone(XY, 96, 0.12), 0, 0.12), length=0.12), -27)
save('pick', mix((tone(XY, C5, 0.45), 0, 1.0), (shift(WB('pp_rr2'), 2), 0, 0.15), length=0.45), -24)
save('item', mix((tone(KAL, 69, 0.35), 0, 1.0), (shift(WB('pp_rr3'), 6), 0, 0.12), length=0.35), -25)
save('open', mix((tone(KAL, 67, 0.4), 0, 0.8), (tone(KAL, 74, 0.4), 0.055, 1.0), (sweep(330, 720, 0.09), 0, 0.22), length=0.45), -23)
save('close', mix((tone(KAL, 74, 0.4), 0, 0.8), (tone(KAL, 67, 0.4), 0.055, 1.0), (sweep(620, 300, 0.09), 0, 0.2), length=0.45), -24)
save('on', mix((tone(MAR, 76, 0.3), 0, 0.9), (tone(MAR, 81, 0.35), 0.05, 1.0), length=0.4), -24)
save('off', mix((tone(MAR, 81, 0.3), 0, 0.9), (tone(MAR, 76, 0.35), 0.05, 1.0), length=0.4), -25)
save('paint', mix((tone(XY, 84, 0.14), 0, 1.0), length=0.14), -30)
# ---- 편집 ----
save('block', mix((lp(shift(SLO(1), -2), 1400), 0, 1.0), (noise(0.09, 300, 1600, 0.002, 0.03), 0, 0.5), (tone(MAR, 60, 0.25), 0.005, 0.25), length=0.3), -20, 7000)
save('road', mix((lp(shift(CLV(1), -5), 3200), 0, 1.0), (noise(0.05, 1500, 4500, 0.001, 0.012), 0, 0.35), (lp(shift(SLO(1), 3), 900), 0, 0.4), length=0.22), -21)
rust = mix(*[(noise(0.08, 2500, 7500, 0.004, 0.022), k * 0.045, 1 - 0.18 * k) for k in range(4)])   # 잎 바스락: 짧은 알갱이 네 번
save('tree', mix((rust, 0, 0.45), (tone(KAL, 76, 0.4), 0.035, 0.9), (tone(KAL, 79, 0.4), 0.11, 0.75), length=0.5), -22)
save('build', mix((lp(SHI(2), 2500), 0, 0.9), (tone(MAR, 60, 0.3), 0.02, 0.55), (tone(MAR, 64, 0.3), 0.065, 0.55), (tone(MAR, 67, 0.3), 0.11, 0.6), (tone(MAR, 72, 0.5), 0.155, 0.7), (tone(GL, 96, 0.5), 0.2, 0.12), length=0.75), -20)
save('erase', mix((sweep(980, 290, 0.17, 0.004, 0.09, 'tri'), 0, 0.8), (lp(noise(0.16, 150, 1500, 0.01, 0.05), 1200), 0.02, 0.7), (shift(WB('pp_rr2'), -6), 0, 0.35), length=0.3), -21)
save('rotate', mix((hp(RAT[: int(0.07 * SR)], 400), 0, 0.7), (shift(WB('pp_rr1'), 8), 0.01, 0.5), length=0.12), -25)
save('no', mix((lp(tone(MAR, 50, 0.16), 1100), 0, 1.0), (lp(tone(MAR, 48, 0.22), 1100), 0.12, 0.9), length=0.36), -24, 3000)
kr = tone(KAL, 72, 0.3)[::-1]; kr = kr * np.linspace(0.2, 1, len(kr)) ** 2
save('undo', mix((kr, 0, 0.8), (shift(WB('pp_rr3'), 3), 0.3, 0.5), (tone(KAL, 67, 0.25), 0.3, 0.5), length=0.55), -24)
save('redo', mix((tone(KAL, 72, 0.3), 0, 0.8), (tone(KAL, 79, 0.35), 0.06, 0.8), length=0.42), -24)
save('height', mix((shift(WB('mp'), -2), 0, 1.0), (tone(XY, 79, 0.15), 0, 0.2), length=0.16), -25)
save('photo', mix((hp(CLV(2), 1200), 0, 0.6), (noise(0.14, 2500, 9000, 0.002, 0.05), 0.025, 0.45), (tone(GL, 91, 0.6), 0.12, 0.25), length=0.7), -23)
save('save', mix((tone(CHI, 72, 0.9), 0, 0.7), (tone(CHI, 76, 0.9), 0.09, 0.7), (tone(CHI, 79, 1.0), 0.18, 0.8), length=1.1), -24)
# ---- 주민 발소리(조작하기) — 실제 녹음 발소리를 재질별로 4~6개씩(같은 소리 반복 방지) ----
# 풀·포장·눈: Kenney Impact Sounds(CC0, kenney.nl) / 모래: Fantozzi Footsteps(CC0, freesound 팩 10338·OpenGameArt)
# 동숲처럼 가볍게: 앞 침묵 자르기 → 0.22~0.26초 길이·짧은 꼬리 → 두 반음 높여 작은 발 → 120Hz 아래·7kHz 위 깎기
KEN = os.environ.get('KENNEY_IMPACT', '/home/claude/ext/wm/audio/sfx/footsteps')
FZ = os.environ.get('FANTOZZI', '/home/claude/ext/fz/Assets/Audio/Fantozzi-footsteps/flac')
def foot(p, length, semis=2.0, hpf=120, lpf=7000):
    x = load(p); x = shift(x, semis); x = hp(lp(x, lpf, 2), hpf, 2)
    n = int(length * SR); x = np.pad(x, (0, max(0, n - len(x))))[:n]
    x *= np.exp(-np.clip(np.arange(n) / SR - length * 0.45, 0, None) / (length * 0.18))   # 꼬리를 빨리 접는다
    return fit(x, length, 0.02)
for k in range(5):
    save(f'stepg{k}', foot(f'{KEN}/footstep_grass_00{k}.ogg', 0.24, 2.5, 150, 6500), -31)
    save(f'steph{k}', foot(f'{KEN}/footstep_concrete_00{k}.ogg', 0.16, 1.5, 140, 5500), -32)
    save(f'stepw{k}', foot(f'{KEN}/footstep_snow_00{k}.ogg', 0.26, 2.0, 150, 6500), -31)
for k, nm in enumerate(['SandL1', 'SandR1', 'SandL2', 'SandR2', 'SandL3', 'SandR3']):
    save(f'steps{k}', foot(f'{FZ}/Fantozzi-{nm}.flac', 0.24, 2.0, 160, 6000), -32)
save('land', mix((lp(BGL(1), 900), 0, 1.0), (noise(0.06, 900, 3500, 0.002, 0.015), 0, 0.3), length=0.18), -27)
