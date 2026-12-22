# python3 tools/3d/sfx/mkhome.py [SFX Kit 폴더] — 내 집 소리(2026-12-23). 재료: wyzowl SFX Kit(CC0, github.com/wyzowl/sfx-kit), 문은 Kenney RPG Audio(CC0)의 실제 문 녹음
# 문은 0.42초 동안 열리고 닫힌다 — 녹음을 섞지 않고 통째로 쓴다. 닫는 소리는 쿵 하는 순간이 문이 닿는 0.4초에 오게 뒤로 민다. 짧은 걸쇠·나무 소리를 합성했던 첫 판은 '똑 띡' 같아 버림(2026-12-23 사용자)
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
def rec(p, n, off=0):   # 문 녹음 통째로: 24kHz, 맨 위 고역만 살짝 누름
    x, sr = sf.read(p, always_2d=True); x = resample_poly(x.mean(1), 24000, sr); x = sosfilt(butter(1, 7000 / (SR / 2), output='sos'), x)
    if off: e = np.abs(x); x = np.concatenate([np.zeros(max(0, int(off * SR) - int(np.argmax(e)))), x])
    x = x[:int(n * SR)]; e = int(.12 * SR); x[-e:] *= np.linspace(1, 0, e) ** 1.5; return x / np.abs(x).max()
KR = os.environ.get('KENNEY_RPG', '/home/claude/mc/k2/audio/rpg-audio') + '/'
OUT = dict(
    dooro=(rec(KR + 'doorOpen_1.ogg', .9), -11),
    doorc=(rec(KR + 'doorClose_4.ogg', .95, .4), -10),
    furn=(mix(.26, [(0, L(F + 'wood-touch', .95, None, 2200), .9), (.004, L(I + 'light-soft', .9, None, 700), .5)]), -1),
    sit=(mix(.32, [(0, L(F + 'fabric-touch', .85, None, 2600), .8), (.03, L(I + 'light-soft', .75, None, 380), .35)]), -5),
    lamp=(mix(.1, [(0, L(C + 'rocker-soft', .95, None, 3800), .9), (.006, L(ME + 'switch-light', .9, 200, 3600), .35)]), -4))
ref = lk(sf.read(D + '/block.wav')[0])
for k, (x, d) in OUT.items():
    y = x * 10 ** ((ref + d - lk(x)) / 20); assert np.abs(y).max() < .99, (k, np.abs(y).max()); sf.write(f'{D}/{k}.wav', y, SR, subtype='PCM_16'); print(k, round(len(y) / SR, 2), '초 피크', round(np.abs(y).max(), 2))
