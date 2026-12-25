# python3 tools/3d/sfx/mkbounce.py — 통통(고무공) 효과음 세트(2026-12-25 사용자 채택). 전부 합성이라 외부 재료·라이선스 없음
# 음이 살짝 눌렸다(내려갔다) 튀어 오르는 배음 넷 + 움직이는 울림통. 울림(리버브) 없음. 시안 다섯 단계 전부는 프로젝트 문서 float-polish/candy-sfx.py
import numpy as np, soundfile as sf, os, sys
from scipy.signal import butter, sosfilt, lfilter, resample_poly
S = 48000; R = np.random.default_rng(3)
T = lambda d: np.arange(int(d * S)) / S
lp = lambda x, f, o=2: sosfilt(butter(o, f / (S / 2), output='sos'), x)
hp = lambda x, f, o=2: sosfilt(butter(o, f / (S / 2), 'high', output='sos'), x)
bp = lambda x, a, b: hp(lp(x, b), a)
osc = lambda f, h=(1,): sum(g * np.sin((k + 1) * 2 * np.pi * np.cumsum(f) / S) for k, g in enumerate(h))
def env(t, a, d, hold=0): return np.clip(t / a, 0, 1) ** .7 * np.exp(-np.clip(t - a - hold, 0, None) / d)
def burst(d, a, b, dec): t = T(d); return bp(R.standard_normal(len(t)), a, b) * np.exp(-t / dec) * np.clip(t / .0008, 0, 1)
def add(y, x, at=0, g=1.):
    i = int(at * S); n = max(len(y), i + len(x)); y = np.pad(y, (0, n - len(y))); y[i:i + len(x)] += x * g; return y
def reson(x, f, q):   # 움직이는 울림통(입 모양) — 한 표본씩
    y = np.zeros(len(x)); a = b = 0.
    for i in range(len(x)):
        g = np.tan(np.pi * min(f[i], 9000) / S); k = 1 / q; v = (x[i] - b - (g + k) * a) / (1 + g * (g + k)); bd = g * v + a; lo = g * bd + b; a += 2 * g * v; b += 2 * g * bd; y[i] = bd
    return y
def smack(f0=500, f1=1500, d=.03):   # 입술 '뽁'
    t = T(.09); x = R.standard_normal(len(t)) * np.exp(-t / .006); return lp(reson(x, f0 * (f1 / f0) ** np.clip(t / d, 0, 1), 7), 4200) * np.exp(-t / .022)
# ---- 통통: 고무공 — 살짝 눌렸다(음이 내려갔다) 튀어 오른다
def boing(f, dip=.72, up=1.35, d=.07, n=.05):
    t = T(d * 6); q = f * np.where(t < n * .4, 1 - (1 - dip) * np.sin(np.pi / 2 * t / (n * .4)), dip + (up - dip) * (1 - np.exp(-(t - n * .4) / (n * .5)))); x = osc(q, (1, .42, .2, .08))
    return lp(reson(x, 500 + 900 * np.clip(t / n, 0, 1) * np.exp(-t / .12), 1.6) * .7 + x * .45, 2600) * env(t, .003, d)
def seq(parts):
    y = np.zeros(1)
    for at, x, g in parts: y = add(y, x, at, g)
    return y
thump = lambda f=120, d=.04: osc(f * (1 + .7 * np.exp(-T(d * 6) / .012))) * env(T(d * 6), .002, d)
SET = dict(
  tap=lambda: boing(560, .8, 1.25, .024, .03),
  block=lambda: seq([(0, boing(300, .7, 1.45, .045, .05), 1), (0, thump(140, .03), .6)]),
  build=lambda: seq([(0, thump(110, .05), .9), (0, boing(230, .62, 1.5, .07, .07), 1), (.15, boing(345, .75, 1.35, .05, .05), .6), (.26, boing(460, .8, 1.25, .035, .035), .35)]),
  erase=lambda: seq([(0, smack(1300, 500, .03), .5), (0, boing(520, .45, .5, .05, .09), 1)]),
  rotate=lambda: boing(430, .62, 1.12, .045, .07),
  undo=lambda: seq([(0, boing(560, .8, .9, .035, .04), .9), (.095, boing(400, .6, .72, .05, .06), 1)]),
  no=lambda: seq([(0, boing(210, .8, .78, .05, .06), 1), (.125, boing(178, .75, .7, .07, .07), 1)]),
  heart=lambda: seq([(0, boing(390, .8, 1.2, .05, .04), .8), (.125, boing(585, .8, 1.35, .065, .045), 1)]),
  ask=lambda: seq([(0, boing(330, .8, 1.2, .045, .04), .75), (.105, boing(440, .8, 1.2, .045, .04), .85), (.21, boing(660, .78, 1.35, .075, .05), 1)]),
  furn=lambda: seq([(0, thump(110, .045), 1), (.003, boing(215, .7, 1.1, .045, .05), .8)]))
# 2026-12-25: 나무는 가볍게·도로는 낮고 납작하게(블록과 구분), 사진 = 짧은 '찰칵' 뒤 통, 저장 = 톡톡-통(같은 음 둘 뒤에 올라감)
SET['tree'] = lambda: seq([(0, boing(405, .74, 1.4, .036, .045), 1), (0, thump(190, .02), .3)])
SET['road'] = lambda: seq([(0, boing(222, .74, 1.18, .042, .05), 1), (0, thump(98, .04), .95)])
SET['photo'] = lambda: seq([(0, smack(1700, 700, .016), 1), (.075, smack(900, 1900, .014), .8), (.085, boing(520, .8, 1.2, .035, .035), .55)])
SET['save'] = lambda: seq([(0, boing(440, .8, 1.1, .026, .03), .75), (.085, boing(440, .8, 1.1, .026, .03), .75), (.19, boing(660, .76, 1.25, .07, .05), 1)])
def lk(x):   # K 가중, 0.1초 최대(48k)
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], np.pad(x, (0, 4800))); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y)
    c = np.cumsum(np.pad(y * y, (4800, 0))); return 10 * np.log10((c[4800:] - c[:-4800]).max() / 4800 + 1e-14)
SET['redo'] = lambda: seq([(0, boing(400, .8, 1.12, .035, .04), .9), (.095, boing(560, .75, 1.3, .05, .045), 1)])   # 되돌리기를 뒤집어 올라가게
REF = -19.465   # 예전 블록 소리의 크기(기준)
LV = dict(tap=-6, block=0, build=1, erase=-1, rotate=-3, undo=-2, redo=-2, no=-3, heart=-4, ask=-3, furn=-1, tree=-1, road=0, photo=-3, save=-3)
OUT = dict(tap='tap paint height', block='block')   # 칠하기·높이는 연달아 나므로 짧고 작은 톡
if __name__ == '__main__':
    D = os.path.dirname(os.path.abspath(__file__))
    for k, f in SET.items():
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue   # mkbounce.py tree road — 고른 것만 다시
        if k == 'erase': R.bit_generator.state = {'bit_generator': 'PCG64', 'state': {'state': 152230439179684595133263114757347759209, 'inc': 222003063171874261427395693950637096479}, 'has_uint32': 0, 'uinteger': 0}   # 고른 시안과 똑같은 '뽁' 잡음
        x = hp(f(), 60); e = np.abs(x) > np.abs(x).max() * .002; x = x[:len(x) - int(np.argmax(e[::-1])) + 200].copy(); n = min(len(x), int(.008 * S)); x[-n:] *= np.linspace(1, 0, n)
        y = resample_poly(x * 10 ** ((REF + LV[k] - lk(x)) / 20), 1, 2); assert np.abs(y).max() < .99
        for q in OUT.get(k, k).split(): sf.write(f'{D}/{q}.wav', y, 24000, subtype='PCM_16')
        print(k, round(len(y) / 24000, 2), '초 피크', round(float(np.abs(y).max()), 2))
