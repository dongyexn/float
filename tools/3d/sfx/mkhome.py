# python3 tools/3d/sfx/mkhome.py [SFX Kit 폴더] — 내 집 소리(2026-12-23). 재료: wyzowl SFX Kit(CC0, github.com/wyzowl/sfx-kit)
# 문은 0.42초 동안 열리고 닫힌다 — 여는 소리는 걸쇠가 먼저, 닫는 소리는 0.4초 자리에서 문이 닿고 걸쇠. 울림 없이 매트하게, 삐걱임 없음.
import os, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
K = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/mc/sfxkit') + '/sounds/'; D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
def L(p, rate=1.0, lo=None, hi=None):
    x, sr = sf.read(K + p + '.wav', always_2d=True); x = x.mean(1)
    x = resample_poly(x, 1, 2) if sr == 48000 else x
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    if hi: x = sosfilt(butter(2, hi / (SR / 2), output='sos'), x)
    if lo: x = sosfilt(butter(2, lo / (SR / 2), 'high', output='sos'), x)
    return x / (np.abs(x).max() + 1e-9)
def mix(n, parts):
    y = np.zeros(int(n * SR))
    for t, x, g in parts: i = int(t * SR); m = min(len(x), len(y) - i); y[i:i + m] += x[:m] * g
    e = int(.02 * SR); y[-e:] *= np.linspace(1, 0, e); return y
def lk(x):   # K 가중, 0.1초 최대(level.py와 같은 자)
    from scipy.signal import lfilter
    y = resample_poly(np.pad(x, (0, 2400)), 2, 1); y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], y)
    y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y); c = np.cumsum(np.pad(y * y, (0, 4800))); return 10 * np.log10((c[4800:] - c[:-4800]).max() / 4800 + 1e-14)
F, ME, I, C = 'foley/foley-', 'mechanical/mechanical-', 'impacts/impact-', 'interface/click-'
slide = L(F + 'wood-slide', 1.35, 120, 1500)
OUT = dict(
    dooro=(mix(.46, [(0, L(ME + 'latch-light', .8, 150, 3200), .5), (.05, slide, .22), (.012, L(F + 'wood-touch', .9, None, 1400), .35)]), -3),
    doorc=(mix(.56, [(.02, slide, .2), (.385, L(I + 'light-soft', .8, None, 900), .9), (.39, L(F + 'wood-touch', .8, None, 1300), .55), (.42, L(ME + 'latch-light', .85, 150, 3000), .3)]), -2),
    furn=(mix(.26, [(0, L(F + 'wood-touch', .95, None, 2200), .9), (.004, L(I + 'light-soft', .9, None, 700), .5)]), -1),
    sit=(mix(.32, [(0, L(F + 'fabric-touch', .85, None, 2600), .8), (.03, L(I + 'light-soft', .75, None, 380), .35)]), -5),
    lamp=(mix(.1, [(0, L(C + 'rocker-soft', .95, None, 3800), .9), (.006, L(ME + 'switch-light', .9, 200, 3600), .35)]), -4))
ref = lk(sf.read(D + '/block.wav')[0])
for k, (x, d) in OUT.items():
    y = x * 10 ** ((ref + d - lk(x)) / 20); assert np.abs(y).max() < .99, (k, np.abs(y).max()); sf.write(f'{D}/{k}.wav', y, SR, subtype='PCM_16'); print(k, round(len(y) / SR, 2), '초 피크', round(np.abs(y).max(), 2))
