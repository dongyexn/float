# python3 tools/3d/sfx/level.py — mksfx.py·mkpack96.py 다음에 돌린다(2026-12-22 재점검).
# 발소리: 재질 사이 최대 8dB 차이(차도가 가장 작고 돌이 가장 큼)를 없앤다 — 모든 발소리 파일을 같은 체감 크기(K 가중, 0.1초 최대)로. 여러 번 돌려도 결과가 같다.
# 긴 소리(저장·불가·되돌리기 등)는 짧은 팝과 같은 크기면 더 크게 들려서 1~1.5dB 작게.
import glob, os, numpy as np, soundfile as sf
from scipy.signal import lfilter, resample_poly
D = os.path.dirname(os.path.abspath(__file__))
def lk(x, sr):
    y = resample_poly(x, 2, 1) if sr == 24000 else x; assert sr in (24000, 48000), sr
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], y)
    y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y); n = 4800
    c = np.cumsum(np.pad(y * y, (0, n))); return 10 * np.log10((c[n:] - c[:-n]).max() / n + 1e-14)
def to(p, target):
    x, sr = sf.read(p); g = 10 ** ((target - lk(x, sr)) / 20); y = x * g
    assert np.abs(y).max() < .98, p
    sf.write(p, y, sr, subtype='PCM_16'); return round(20 * np.log10(g), 1)
STEP = -33.3   # 게임에서 0.45 × 효과음 0.5 를 곱하면 약 -46(두 귀 합 -44)
for p in sorted(glob.glob(D + '/step*.wav')): print(os.path.basename(p), to(p, STEP), end=' · ')
ref = lk(*sf.read(D + '/block.wav')); print()   # 블록 놓기(팝)가 기준
for k, d in dict(photo=0, save=-1, no=-1.5, rotate=-1, undo=-1, redo=-1, erase=0).items(): print(k, to(D + '/' + k + '.wav', ref + d))
