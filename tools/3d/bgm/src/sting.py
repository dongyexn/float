# 이웃과 친해지는 순간의 짧은 피아노(2026-12-23) — 메인 테마 훅의 앞머리(시–미)에서 가져온 두세 음. 지금 흐르는 곡의 조로 옮겨 내므로 어느 화음 위에서도 부딪히지 않게 5음 음계(도레미솔라)만 쓴다.
# python3 sting.py <outdir> → heartE·heartC·askE·askC.wav(24kHz 모노, 게임용) + 시안 비교용 stingers.wav. E = 미장조 원본, C = 도장조(여름 곡용 — 멀리 옮기면 피아노 결이 변해서 따로 만든다)
from kit import *
from scipy.signal import fftconvolve, resample_poly
mar, HARP = use('mar', 'HARP'); IRS = room_ir(.9, .008, 5)
def ren(ev, n):
    M.N = int(n * SR); mx = M.Mix()
    for t, x, g, r in ev: mx.add('a', x, t, g, 0, r)
    y = mx.dry + .5 * np.stack([fftconvolve(mx.rev[:, c], IRS[:, c])[:M.N] for c in range(2)], 1)
    y = shelf(filt(y, 'high', 90), 5000, -2); e = int(.25 * SR); y[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.5; return y
P = lambda m, v, d: sp(m, v, d, None, 3200)
def heart(o, kind):      # 하트 한 단계: 시–미–솔#(5–1–3)이 톡톡 올라 머묾
    r = 76 + o; ev = [(0, P(r - 5, .34, .3), 1, .3), (.14, P(r, .38, .35), 1, .3), (.29, P(r + 4, .46, 1.0), 1, .4), (.30, P(r - 12, .26, 1.0), 1, .35), (.31, P(r - 5, .24, 1.0), 1, .35)]
    if kind == 'mar': ev += [(.29, env(st2(filt(mar.note(r + 16, 1), 'low', 3600)), .3, .3) * .1, 1, .4)]
    if kind == 'harp': ev += [(t, hp(m, .9, .3), .5, .4) for t, m in ((.29, r + 7), (.36, r + 12))]
    return ren(ev, 1.45)
def ask(o, kind):        # 부탁 들어줌: 시–미–파#–시(5–1–2–5) 메인 훅처럼 튀어 올라 활짝
    r = 76 + o; ev = [(0, P(r - 5, .36, .3), 1, .3), (.15, P(r, .4, .3), 1, .3), (.30, P(r + 2, .38, .3), 1, .3), (.45, P(r + 7, .5, 1.2), 1, .4)] + [(.46 + .02 * k, P(m, .26, 1.2), 1, .35) for k, m in enumerate((r - 12, r - 5, r + 4))]
    if kind == 'mar': ev += [(.45, env(st2(filt(mar.note(r + 7, 1), 'low', 3600)), .3, .3) * .12, 1, .4)]
    if kind == 'harp': ev += [(t, hp(m, 1, .3), .5, .4) for t, m in ((.45, r + 12), (.53, r + 14), (.61, r + 19))]
    return ren(ev, 1.9)
if __name__ == '__main__':
    od = sys.argv[1]; pick = 'pno'
    for n, f in (('heart', heart), ('ask', ask)):
        for t, o in (('E', 0), ('C', -4)):
            y = resample_poly(f(o, pick).mean(1), 80, 147); sf.write(f'{od}/{n}{t}.wav', y / np.abs(y).max() * .5, 24000, subtype='PCM_16')
    gap = np.zeros((int(.8 * SR), 2)); sf.write(od + '/stingers.wav', np.concatenate([np.concatenate([x, gap]) for k in ('pno', 'mar', 'harp') for x in (heart(0, k), ask(0, k))]), SR)
