# python3 tools/3d/sfx/mkmore.py [SFX Kit 폴더] — 빈 동작을 채운 소리 12개(2026-12-25). 통통 세트와 같은 매트한 결(울림 없음), 블록보다 한참 작게
# 녹음: 옷·푹신한 가구·물 첨벙·냉장고 = wyzowl SFX Kit(CC0). 고양이·강아지도 실제 녹음(CC0). 나머지(바늘·선풍기·물줄기·새 이웃)는 합성
import os, sys, numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import mkbounce as B
from mkbounce import S, T, lp, hp, bp, reson, seq, thump, boing, lk, REF, resample_poly
K = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/mc/sfxkit') + '/sounds/'; R = np.random.default_rng(11)
def rec(p, rate=1., lo=60, hi=9000):
    x, sr = sf.read(K + p + '.wav', always_2d=True); x = x.mean(1); x = resample_poly(x, S, sr) if sr != S else x
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    x = lp(hp(x, lo), hi); return x / np.abs(x).max()
cur = lambda t, pts: np.interp(t, *zip(*pts))
PET = os.environ.get('PET_SRC', '/home/claude/mc/pet') + '/'   # 실제 녹음(CC0). 합성한 첫 판은 이상하게 들려 버림(2026-12-25 사용자)
def raw(p, rate=1., lo=150, hi=6500, cut=None):
    x, sr = sf.read(PET + p, always_2d=True); x = resample_poly(x.mean(1), S, sr); x = x[:int(cut * S)] if cut else x
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    x = lp(hp(x, lo), hi); n = int(.05 * S); x[-n:] *= np.linspace(1, 0, n) ** 1.5; return x / np.abs(x).max()
def meow(): return raw('cat-meow-short.wav')   # skymary, freesound.org/s/412017
def bark(v=0):   # freewavesamples.com 'Dog Bark'(Jason Champion) — 게임 안 효과음으로 써도 되는 무료 소리(원본 파일 배포는 금지, CC0 아님). 2026-12-25 사용자 확정: 1번 '멍멍'
    # 갈래는 같은 개 목소리로 리듬만 바꾼다(높이 차이 4% 안): 멍멍 / 멍 / 멍, 멍 / 멍멍멍. 거친 짖음은 화난 것처럼, 낑낑은 평범하지 않아 쓰지 않는다
    if v == 0: return raw('gamebark.wav', 1., 120, 6000)
    one = lambda r: raw('gamebark.wav', r, 120, 6000, .26); return seq([[(0, one(1.02), 1)], [(0, one(1.), 1), (.43, one(.97), .85)], [(0, one(1.), .9), (.24, one(1.03), 1), (.48, one(.98), .8)]][v - 1])
def needle():  # 턴테이블 바늘: 톡 얹고 지직
    n = int(.75 * S); c = np.zeros(n); i = R.integers(int(.06 * S), n - 200, 26); c[i] = R.uniform(-1, 1, 26) * R.uniform(.3, 1, 26) ** 2; c = bp(c, 700, 4500) * 14; t = np.arange(n) / S
    return seq([(0, thump(150, .016), .8), (0, B.burst(.03, 500, 2200, .004), .35), (0, c * np.clip((.75 - t) / .4, 0, 1), .22), (0, bp(R.standard_normal(n), 300, 2500) * .012 * np.clip((.75 - t) / .5, 0, 1), 1)])
def fan(up=True):   # 선풍기: 도는 바람이 차오르거나 잦아듦
    d = 1.1 if up else .9; t = T(d); g = (1 - np.exp(-t / .28)) if up else np.exp(-t / .28); f = 60 + 90 * g; q = reson(R.standard_normal(len(t)), 260 + 520 * g, 1.2) * (1 + .35 * np.sin(2 * np.pi * np.cumsum(5 + 17 * g) / S))
    e = np.minimum(t / .05, 1) * np.clip((d - t) / (.55 if up else .3), 0, 1); return seq([(0, thump(170, .012), .5), (0, lp(q / np.abs(q).max() * g + .16 * np.sin(2 * np.pi * np.cumsum(f) / S) * g, 2200) * e, 1)])
def drops(d, n, lo, hi, dens=None):   # 물방울 무리 — 하나하나는 음이 오르는 짧은 방울
    y = np.zeros(int((d + .1) * S))
    for at in np.sort(R.uniform(0, 1, n) if dens is None else R.beta(*dens, n)) * d:
        f = R.uniform(lo, hi); t = T(R.uniform(.015, .04)); i = int(at * S); y[i:i + len(t)] += np.sin(2 * np.pi * np.cumsum(f * (1 + 9 * t)) / S) * np.exp(-t / (len(t) / S / 4)) * np.clip(t / .001, 0, 1) * R.uniform(.2, 1) * (lo / f) ** .4
    return y
def water():   # 수도꼭지: 졸졸
    d = .95; x = drops(d, 330, 600, 2600); t = np.arange(len(x)) / S; n = bp(R.standard_normal(len(x)), 700, 3800) * .16; return lp(x * .5 + n, 4200) * np.clip(t / .07, 0, 1) * np.clip((d - t) / .3, 0, 1)
def flush():   # 물 내림: 쏴 하고 꾸르륵 잦아듦
    d = 1.5; t = T(d + .1); n = reson(R.standard_normal(len(t)), cur(t, [(0, 500), (.25, 1100), (.8, 620), (1.6, 260)]), 1.1); g = cur(t, [(0, 0), (.1, 1), (.55, .75), (1.1, .22), (1.6, 0)]); return seq([(0, thump(140, .02), .5), (0, lp(n / np.abs(n).max() * g, 2800), 1), (.55, drops(.85, 70, 260, 800, (1.5, 2)), .35)])
OUT = dict(
    cloth=(lambda: rec('foley/foley-fabric-slide', 1.1, 150, 6500), -11),
    soft=(lambda: seq([(0, rec('foley/foley-fabric-touch', .8, 60, 2400), .7), (.012, thump(92, .045), .8)]), -5),
    meow=(meow, -10), bark=(bark, -10),
    bark2=(lambda: bark(1), -10), bark3=(lambda: bark(2), -10), bark4=(lambda: bark(3), -10),
    meow2=(lambda: raw('catkvv.wav'), -10), meow3=(lambda: raw('catnos.wav'), -10), meow4=(lambda: raw('catq.wav'), -10),   # KVV_Audio freesound 728095 · Therealnoshoes 650748(두 군데), 모두 CC0
    needle=(needle, -10), fanon=(lambda: fan(True), -14), fanoff=(lambda: fan(False), -14),
    water=(water, -13), flush=(flush, -13), tub=(lambda: rec('everyday-props/props-splash', .82, 80, 3600), -11),
    fridge=(lambda: seq([(0, rec('foley/foley-fabric-touch', 1.3, 200, 2600), .35), (.035, rec('impacts/impact-light-soft', .72, 50, 750), .9), (.05, rec('foley/foley-wood-touch', .8, 100, 1300), .2)]), -8),
    hello=(lambda: seq([(0, boing(494, .85, 1.1, .035, .035), .75), (.1, boing(392, .85, 1.1, .035, .035), .7), (.2, boing(588, .8, 1.25, .06, .045), .9)]), -5))
if __name__ == '__main__':
    for k, (f, g) in OUT.items():
        if len(sys.argv) > 2 and k not in sys.argv[2:]: continue   # mkmore.py <SFX Kit 폴더> bark — 하나만 다시
        x = hp(f(), 50); e = np.abs(x) > np.abs(x).max() * .004; x = x[max(0, int(np.argmax(e)) - 48):len(x) - int(np.argmax(e[::-1]))].copy(); x[:24] *= np.linspace(0, 1, 24); n = min(len(x) // 3, int(.02 * S)); x[-n:] *= np.linspace(1, 0, n)
        y = resample_poly(x * 10 ** ((REF + g - lk(x)) / 20), 1, 2); assert np.abs(y).max() < .99, k; sf.write(f'{D}/{k}.wav', y, 24000, subtype='PCM_16')
        F = np.abs(np.fft.rfft(y)) ** 2; q = np.fft.rfftfreq(len(y), 1 / 24000); print(f'{k:7}{len(y)/24000:.2f}s 피크{np.abs(y).max():.2f} 중심{(F*q).sum()/F.sum():.0f}Hz')
