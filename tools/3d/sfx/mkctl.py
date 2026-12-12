# FLOAT 조작 효과음(2026-12-12) — 점프·첨벙·헤엄. 샘플 없이 합성(mksfx.py와 같은 크기 기준·마무리)
# python3 tools/3d/sfx/mkctl.py  → tools/3d/sfx/{jump,splash,swim0,swim1}.wav
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

OUT = os.path.dirname(os.path.abspath(__file__))
SR = 24000
rng = np.random.default_rng(11)

def lp(x, fc, o=2): return sosfilt(butter(o, fc, 'low', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def env(n, att, dec):
    t = np.arange(n) / SR; return np.clip(t / max(att, 1e-4), 0, 1) * np.exp(-np.clip(t - att, 0, None) / dec)
def noise(dur, a, b, att=0.003, dec=0.05):
    n = int(dur * SR); return bp(rng.standard_normal(n), a, b) * env(n, att, dec)
def sweep(f0, f1, dur, att=0.006, dec=None):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur); ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.clip(t / att, 0, 1) * (np.exp(-t / dec) if dec else np.clip((dur - t) / (dur * 0.6), 0, 1) ** 1.5)
    return np.sin(ph) * e
def fit(x, length, fade=0.03):
    n = int(length * SR); x = np.pad(x, (0, max(0, n - len(x))))[:n]
    k = int(fade * SR); x[-k:] *= np.linspace(1, 0, k) ** 2; return x
def mix(*parts, length=None):
    end = max(int(t * SR) + len(x) for x, t, g in parts)
    out = np.zeros(max(end, int((length or 0) * SR)))
    for x, t, g in parts:
        i = int(t * SR); out[i:i + len(x)] += x * g
    return fit(out, length) if length else out
def save(name, x, rms_db, lpf=10000):
    x = lp(x, lpf, 2); x = x - np.mean(x)
    e = np.abs(x); act = e > e.max() * 0.05
    cur = 20 * np.log10(np.sqrt((x[act] ** 2).mean()) + 1e-12)
    x = x * 10 ** ((rms_db - cur) / 20)
    pk = np.abs(x).max()
    if pk > 0.89: x *= 0.89 / pk
    k = int(0.004 * SR); x[:k] *= np.linspace(0, 1, k) ** 0.5
    k = int(0.02 * SR); x[-k:] *= np.linspace(1, 0, k)
    sf.write(f'{OUT}/{name}.wav', x.astype(np.float32), SR, subtype='PCM_16')
    print(f'{name:8s} {len(x) / SR:5.2f}s')

# 점프: 짧게 올라가는 '뿅' + 발 구르는 바스락
save('jump', mix((sweep(380, 760, 0.11, 0.004, 0.05), 0, 0.8), (sweep(760, 1150, 0.06, 0.003, 0.03), 0.03, 0.25), (noise(0.05, 900, 3500, 0.002, 0.012), 0, 0.35), length=0.18), -30)
# 첨벙: 낮은 '퐁' + 물방울 알갱이 여러 개
drops = mix(*[(noise(0.05, 1500 + 400 * k, 5000, 0.002, 0.014 + 0.004 * k), 0.02 + 0.035 * k + rng.uniform(0, .012), 0.9 - 0.12 * k) for k in range(6)])
save('splash', mix((sweep(260, 120, 0.14, 0.004, 0.06), 0, 0.9), (noise(0.25, 350, 2600, 0.006, 0.07), 0, 0.8), (drops, 0, 0.6), length=0.42), -27)
# 헤엄 한 번 젓기: 부드러운 물 가르는 소리 두 가지
for k in range(2):
    save(f'swim{k}', mix((noise(0.16, 300 + 120 * k, 1800 + 300 * k, 0.03, 0.05), 0, 1.0), (noise(0.05, 2200, 5200, 0.003, 0.012), 0.07, 0.25), length=0.22), -36)
