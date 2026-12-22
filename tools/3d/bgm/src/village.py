# FLOAT 배경음 — 섬마을 '떠다니는 구름 사이로'(섬마을 편곡) 1판(2026-12-23) — D장조 84BPM, 메인 테마를 소박하게.
# 드럼 없음(셰이커만 아주 작게). 나일론 기타가 손가락으로 뜯고, 업라이트 피아노가 한 손으로 노래, 콘트라베이스·마림바·낮은 플루트. 화음은 7·9음을 덜어 낸 단순한 것.
from kit import *
import kit as K
GTN, mar, CBPZ, FLT, SHK, CLA = use('GTN', 'mar', 'CBPZ', 'FLT', 'SHK', 'CLA')
BPM = 84.0; BPB = 4; SW = 0.56; BEAT = 60 / BPM; TR = -2      # 메인(E장조)의 음을 온음 내려 D장조로
CH = {'D': (38, [57, 62, 66, 69]), 'Bm': (35, [54, 59, 62, 66]), 'Em': (40, [55, 59, 64, 67]), 'Asus': (33, [57, 62, 64, 69]), 'A': (33, [57, 61, 64, 69]),
      'F#m': (42, [54, 57, 61, 66]), 'G': (43, [55, 59, 62, 67]), 'D/F#': (42, [57, 62, 66, 69])}
FIFTH = {'D': 45, 'Bm': 42, 'Em': 35, 'Asus': 40, 'A': 40, 'F#m': 37, 'G': 38, 'D/F#': 45}
SONG = song(PA=[['D'], ['Bm'], ['Em'], ['Asus', 'A'], ['D'], ['F#m'], ['G'], ['Asus', 'A']], PI=[['G'], ['D/F#'], ['Em'], ['Asus', 'A']],
            PA2=[['D'], ['Bm'], ['Em'], ['Asus', 'A'], ['D'], ['F#m'], ['Bm'], ['Asus', 'A']],
            PB=[['G'], ['A'], ['F#m'], ['Bm'], ['Em'], ['A'], ['D'], ['Asus']],
            PC=[['G'], ['D/F#'], ['Em'], ['D'], ['G'], ['D/F#'], ['Em'], ['Asus', 'A']])
# 메인 훅 그대로, 긴 음을 늘리고 지나가는 음을 덜었다(E장조 표기)
MA = [(0, .5, 71, .5), (0, 1, 76, 1), (0, 2, 75, .5), (0, 2.5, 71, 1.5), (1, 0, 73, 1), (1, 1, 68, 1), (1, 2, 73, 2),
      (2, .5, 73, .5), (2, 1, 76, 1), (2, 2, 78, .5), (2, 2.5, 80, 1.5), (3, 0, 78, 1.5), (3, 1.5, 76, .5), (3, 2, 75, 2),
      (4, .5, 71, .5), (4, 1, 76, 1), (4, 2, 75, .5), (4, 2.5, 83, 1.5), (5, 0, 80, 1.5), (5, 1.5, 78, .5), (5, 2, 75, 2),
      (6, .5, 73, .5), (6, 1, 76, 1), (6, 2, 80, 1), (6, 3, 76, 1), (7, 0, 76, 1.5), (7, 1.5, 73, .5), (7, 2, 71, 2)]
MA3 = MA[:11] + [(3, 0, 76, 1), (3, 1, 78, 1), (3, 2, 78, 2)] + [(4, .5, 71, .5), (4, 1, 76, .5), (4, 1.5, 80, .5), (4, 2, 83, 2), (5, 0, 80, 1), (5, 1, 78, 1), (5, 2, 75, 2),
      (6, 0, 76, 1), (6, 1, 80, 1), (6, 2, 81, 1), (6, 3, 80, 1), (7, 0, 78, 2), (7, 2, 75, 2)]
MB = [(0, 0, 73, 1), (0, 1, 76, 1), (0, 2, 80, 2), (1, 0, 78, 1.5), (1, 1.5, 75, .5), (1, 2, 71, 2), (2, 0, 75, 1), (2, 1, 78, 1), (2, 2, 80, 2), (3, 0, 76, 3),
      (4, 0, 76, 1), (4, 1, 73, 1), (4, 2, 78, 2), (5, 0, 75, 1.5), (5, 1.5, 73, .5), (5, 2, 71, 2), (6, 0, 76, 1), (6, 1, 80, 1), (6, 2, 83, 2), (7, 0, 78, 2), (7, 2, 76, 2)]
A1 = [(4, 1, 83, .5), (4, 1.5, 80, .5), (4, 2, 76, 2), (5, 1, 80, .5), (5, 1.5, 76, .5), (5, 2, 73, 2), (6, 1, 81, .5), (6, 1.5, 76, .5), (6, 2, 73, 2), (7, 0, 78, 2), (7, 2, 75, 2)]
MEL = [(b, bt, m + TR, d) for b, bt, m, d in A1 + at(12, MA) + at(20, MB) + at(28, MA3)]
DOTS = [(37, 1, 78, 1), (37, 2, 74, 2), (39, 1, 81, 1), (39, 2, 78, 2), (41, 1, 78, 1), (41, 2, 81, 2)]
GT = {}; TL = tails(MEL, 74)
def lay(mx, bars, T0):
    rng = M.rng; J = lambda s=0.007: rng.normal(0, s)
    T = lambda sb, bt: T0(sb, bt) + (0.06 * max(0.0, (bt - 1.5) / 2.5) ** 1.5 if sb % 4 == 3 else 0.0)
    arch = lambda sb, bt=0: 0.86 + 0.24 * np.sin(np.pi * (((sb % 8) + bt / 4) / 8))
    def chords(sb): c = SONG[sb]; return [(c[0], 0, 4)] if len(c) == 1 else [(c[0], 0, 2), (c[1], 2, 2)]
    def gt(sb, bt, m, v, ring): mx.add('gtr', env(st2(peak_eq(filt(filt(GTN.note(m, ring + .5), 'low', (1500 if NIGHT else 2200) + 2600 * v), 'high', 90), 180, -3, .9)) * v, ring, .35), T(sb, bt) + J(), pan=-.08 + .012 * (m - 50), rev=.38)
    for sb in bars:
        s = SEC(sb); c0 = SONG[sb][0]; r0 = CH[c0][0]; cE = SONG[sb][-1]
        for c, bt0, span in chords(sb):   # 기타 손가락 주법: 엄지가 근음–5음, 검지·중지가 뒷박에 위 줄 / B·C는 한 번 흘려 내리고 가운데만
            r = CH[c][0] + (12 if CH[c][0] < 40 else 0); v = CH[c][1]; a = arch(sb, bt0); f5 = r + (7 if c != 'D/F#' else 8)
            if s in ('B', 'C') or sb < 0:
                for j, m in enumerate([r] + v[: (4 if span == 4 else 3)]): gt(sb, bt0 + j * .06, m, (.35 if j == 0 else .42) * a * (1.15 if s == 'C' else 1), span * BEAT - j * .04)
                if span == 4 and s == 'B':
                    for bt, m in ((2, v[1]), (2.5, v[2]), (3, v[3]), (3.5, v[2])): gt(sb, bt, m, .26 * a + J(.015), (4 - bt) * BEAT + .1)
                elif span == 4 and s == 'C':
                    for bt, m in ((1.5, v[2]), (2, v[3]), (2.5, v[1]), (3, v[2])): gt(sb, bt, m, .27 * a + J(.015), (4 - bt) * BEAT + .1)
                continue
            pat = [(0, r, .37), (.5, v[2], .35), (1, v[1], .37), (1.5, v[3], .4), (2, f5, .34), (2.5, v[2], .35), (3, v[1], .37), (3.5, v[2], .32)][: int(span * 2)]
            for bt, m, w in pat: gt(sb, bt0 + bt, m, w * a + J(.018), (span - bt) * BEAT * (1 if bt in (0, 2) else .9) + .12)
        if sb >= 0:   # 콘트라베이스 — 한 마디 두 음, B·C는 한 음
            for bt, m, d in ([(0, r0, 3.4)] if s in 'BC' else [(0, r0, 1.8), (2, CH[cE][0] if cE != c0 else FIFTH[c0], 1.7)]):
                while m > 46: m -= 12
                while m < 31: m += 12
                mx.add('bas', env(st2(filt(CBPZ.note(m, 3.0), 'low', 800)), d * BEAT, .15) * (.85 if bt == 0 else .68), T(sb, bt) + J(.004), rev=.12)
        if not NIGHT and s in ('A2', 'A3'):
            for k, bt in enumerate((.5, 1.5, 2.5, 3.5)):
                mx.add('shk', env(st2(SHK[(sb * 4 + k) % len(SHK)][:int(.09 * SR)]), .06, .03) * ((.6 if k % 2 else .45) + J(.05)), T(sb, bt) + J(.005), pan=.3, rev=.3)
        if s in ('A3', 'C'):   # 낮은 플루트(C)·클라리넷(A3)이 3음을 길게
            for c, bt0, span in chords(sb):
                third = (CH[c][0] + (3 if 'm' in c or c == 'D/F#' else 4)) % 12 if c not in ('Asus', 'D/F#') else 2
                m = min([q for q in range(57, 70) if q % 12 in (third, CH[c][1][0] % 12)], key=lambda q: (abs(q - GT.get('p', 62)), q)); GT['p'] = m
                mx.add('cla' if s == 'A3' else 'flc', strn(CLA if s == 'A3' else FLT, m, span * BEAT * .96, .55, 2600, .3, .5), T(sb, bt0) + .04, pan=-.05 if s == 'A3' else .3, rev=.5)
    for b, bt, m, d in [(b, bt, m, d) for b, bt, m, d in DOTS if b in bars]:   # C: 마림바 두 음씩 두 마디에 한 번
        mx.add('mar', env(st2(filt(mar.note(m, 1.4), 'low', 3600)), .6, .5) * .55, T(b, bt) + J(.004), pan=.25, rev=.5)
    land(mx, bars, T, 74, 3 * BEAT)
    for b, bt, m, d in MEL:
        if b not in bars: continue
        s = SEC(b); a = arch(b, bt); dur = d * BEAT; on = float(bt).is_integer(); ch = CH[SONG[b][-1] if bt >= 2 else SONG[b][0]]
        if s in ('A1', 'B'):   # A1·B: 마림바가 노래, 긴 음은 두 손으로 여리게 굴림 / B는 낮은 플루트를 한 옥타브 아래 겹쳐 숨을 넣음
            mx.add('mar', env(st2(filt(mar.note(m, 1.6), 'low', 4200)), max(.5, dur), .5) * ((.62 if on else .5) * a + J(.02)), T(b, bt) + J(.004), pan=.12, rev=.45)
            if s == 'B': x = snote(FLT, m - 12, dur * .95, .08, .45, .07); mx.add('flt', st2(filt(x / (np.abs(x).max() + 1e-9), 'low', 3800) * a * (.9 if on else .75)), T(b, bt) + .012 + J(.005), pan=.05, rev=.65)
            continue
        vel = (.41 if d >= 1.5 else .34) * a * (1 if on else .9) + J(.015)
        mx.add('pno', sp(m, vel, dur + TL(b, bt, .5)), T(b, bt) + J(.006), pan=.08, rev=.45)
        if s == 'A3' and d >= 1.5:   # 뒤에는 6도·3도 아래로 한 음만 받침
            lo = under(m, ch)
            if lo: mx.add('pno', sp(lo, vel * .6, dur + TL(b, bt, .3)), T(b, bt) + .02, pan=.03, rev=.45)
TARGET = {'pno': 0, 'mar': -4, 'flt': -8, 'gtr': -5, 'bas': -5, 'cla': -12, 'flc': -7, 'shk': -29}
if __name__ == '__main__': run('village', globals(), -23.4 if NIGHT else -20.4)
