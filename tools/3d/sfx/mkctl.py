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
# 첨벙·헤엄(2026-12-13 마크풍): 실제 물소리 — wyzowl SFX Kit(CC0) props-splash 녹음. 첨벙은 통째로, 헤엄은 물방울 꼬리 부분을 네 군데 잘라 낮게
import glob, sys
from scipy.signal import resample_poly
KIT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('SFXKIT', '/home/claude/ext/sfx-kit')
sp, sr0 = sf.read(glob.glob(KIT + '/sounds/**/props-splash.wav', recursive=True)[0], always_2d=True)
sp = resample_poly(sp.mean(1), SR, sr0); e = np.abs(sp); sp = sp[max(0, int(np.argmax(e > e.max() * .03)) - 24):]
save('splash', fit(sp, 0.6, 0.12), -27, 7000)
for k, (a, b, f) in enumerate([(0.06, 0.26, 3000), (0.12, 0.32, 2600), (0.0, 0.2, 2200), (0.18, 0.4, 2800)]):
    seg = sp[int(a * SR):int(b * SR)].copy(); n = len(seg); seg *= np.clip(np.arange(n) / (0.015 * SR), 0, 1)
    save(f'swim{k}', fit(lp(seg, f, 2), b - a, 0.06), -35, f)
