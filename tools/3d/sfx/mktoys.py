# python3 tools/3d/sfx/mktoys.py <SFX Kit 폴더> [이름…] — 만지작 소품과 그림일기 소리(2026-12-26). 거의 합성, 종이·달칵만 SFX Kit(CC0) 녹음
# 오르골 가락 소리는 파일이 아니라 게임이 만든다(myhome/toyplay.js). 시안 전체는 프로젝트 문서 float-polish/toy-sounds.py
import sys, os, numpy as np, soundfile as sf
from mkbounce import S, T, lp, hp, bp, seq, boing, thump, smack, lk, REF, resample_poly
KIT = sys.argv[1] + '/sounds/'; R = np.random.default_rng(11)
def rec(p, rate=1., lo=120, hi=6500):
    x, r = sf.read(KIT + p + '.wav'); x = x.mean(1) if x.ndim > 1 else x; x = resample_poly(x, S, r)
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    x = lp(hp(x, lo), hi); n = min(len(x) // 3, int(.015 * S)); x[-n:] *= np.linspace(1, 0, n); return x / abs(x).max()
def wind(n=9, dt=.075, f=800, up=1.02):   # 태엽 드르륵
    p = []; t = 0
    for i in range(n): p += [(t, smack(f * up ** i, f * 1.7 * up ** i, .01), .7 + .3 * (i % 2)), (t, thump(190, .012), .35)]; t += dt * (1 + R.uniform(-.06, .06))
    return seq(p)
def pencil():   # 한 획 사각 — 글자를 쓰거나 그릴 때마다 높이를 조금씩 바꿔 이어 낸다
    d = .13; u = T(d); return lp(bp(np.random.default_rng(2).standard_normal(len(u)), 1300, 4200) * np.sin(np.pi * u / d) ** .8 * (1 + .55 * np.sin(2 * np.pi * 70 * u)), 4600)
OUT = dict(wind=(wind, -11), lid=(lambda: seq([(0, rec('foley/foley-wood-touch', 1., 120, 4200), .5), (.06, boing(260, .8, 1.15, .035, .04), .55)]), -12),
    globe=(lambda: seq([(0, smack(500, 900, .03), .35), (.10, smack(650, 420, .03), .3)] + [(.04 + i * .062, boing(f, .92, 1.05, .05, .02), .55 - .045 * i) for i, f in enumerate((1175, 988, 1319, 880, 1047, 784, 880, 659))]), -11),
    tapein=(lambda: seq([(0, rec('foley/foley-plastic-slide', 1.1, 200, 4500), .35), (.17, rec('mechanical/mechanical-latch-light', .95, 120, 4200), .9), (.17, thump(150, .03), .5)]), -12),
    tapere=(lambda: seq([(0, rec('interface/click-latch-soft', .9, 120, 4500), .7)] + [(.07 + i * .030 * (1 - .012 * i), smack(520 + 16 * i, 760 + 20 * i, .008), .42) for i in range(20)] + [(.60, rec('interface/click-latch-firm', .9, 120, 4200), .8)]), -12),
    page=(lambda: rec('everyday-props/props-page-turn', 1.05, 160, 5200), -13), pencil=(pencil, -18),
    stamp=(lambda: seq([(0, thump(105, .05), 1.), (0, smack(700, 380, .02), .4), (0, boing(196, .72, 1.12, .05, .05), .6), (.17, smack(420, 900, .02), .22)]), -7))
for k, (f, g) in OUT.items():
    if len(sys.argv) > 2 and k not in sys.argv[2:]: continue
    x = f(); e = abs(x) > abs(x).max() * .004; x = x[max(0, int(np.argmax(e)) - 48):len(x) - int(np.argmax(e[::-1]))]; x = x * 10 ** ((REF + g - lk(x)) / 20)
    y = resample_poly(x, 1, 2); y[-60:] *= np.linspace(1, 0, min(60, len(y))); sf.write(os.path.dirname(os.path.abspath(__file__)) + '/' + k + '.wav', y, 24000, subtype='PCM_16'); print(k, '%.2f초 피크%.2f' % (len(y) / 24000, abs(y).max()))
