# FLOAT 배경음 — 겨울 '눈 오는 밤, 불 켜진 창가' 6판(2026-12-23) — E♭장조 3/4 왈츠 84BPM. 피아노 왈츠, 프렌치 호른·바순·비올라.
# 6판: A3 선율 뒷부분 새로 씀(높은 도에서 빌려 온 A♭m의 도♭으로 꺼지듯), 멜로디가 쉬는 C 8마디(왈츠 반주에 높은 눈송이만), 새 방 잔향·저음 몸통.
from kit import *
import kit as K
HORN, BSN = use('HORN', 'BSN')
BPM = 84.0; BPB = 3; SW = 0.5; BEAT = 60 / BPM
CH = {'Ebmaj9': (39, [55, 58, 62, 65]), 'Cm9': (36, [51, 55, 58, 62]), 'Fm9': (41, [51, 55, 56, 60]), 'Bb9sus': (46, [53, 56, 60, 63]),
      'Gm7': (43, [53, 58, 62, 65]), 'Abmaj7': (44, [55, 60, 63, 67]), 'Abm6': (44, [53, 59, 63, 65]), 'C9': (36, [52, 55, 58, 62])}
FIFTH = {'Ebmaj9': 46, 'Cm9': 43, 'Fm9': 48, 'Bb9sus': 41, 'Gm7': 38, 'Abmaj7': 39, 'Abm6': 39, 'C9': 43}
THIRD = {'Ebmaj9': 4, 'Cm9': 3, 'Fm9': 3, 'Bb9sus': 5, 'Gm7': 3, 'Abmaj7': 4, 'Abm6': 3, 'C9': 4}
SONG = song(PA=[['Ebmaj9'], ['Cm9'], ['Fm9'], ['Bb9sus'], ['Ebmaj9'], ['Gm7'], ['Abmaj7'], ['Abm6']],
            PI=[['Abmaj7'], ['Abm6'], ['Ebmaj9'], ['Bb9sus']],
            PA2=[['Ebmaj9'], ['Cm9'], ['Fm9'], ['Bb9sus'], ['Gm7'], ['C9'], ['Fm9'], ['Bb9sus']],
            PB=[['Abmaj7'], ['Gm7'], ['Fm9'], ['Ebmaj9'], ['Abmaj7'], ['Gm7'], ['Cm9'], ['Bb9sus']],
            PC=[['Ebmaj9'], ['Abmaj7'], ['Ebmaj9'], ['Cm9'], ['Fm9'], ['Abm6'], ['Ebmaj9'], ['Bb9sus']])
MA = [(0, 0, 70, 1), (0, 1, 74, 1), (0, 2, 72, 1), (1, 0, 70, 2), (1, 2, 67, 1), (2, 0, 68, 1), (2, 1, 72, 1), (2, 2, 75, 1), (3, 0, 77, 2), (3, 2, 75, 1),
      (4, 0, 74, 1), (4, 1, 79, 1), (4, 2, 77, 1), (5, 0, 74, 2), (5, 2, 70, 1), (6, 0, 72, 1), (6, 1, 75, 1), (6, 2, 79, 1), (7, 0, 77, 2), (7, 2, 75, 1)]
MA3 = MA[:8] + [(3, 0, 72, 2), (3, 2, 70, 1), (4, 0, 70, 1), (4, 1, 79, 1), (4, 2, 82, 1), (5, 0, 82, 2), (5, 2, 77, 1), (6, 0, 75, 1), (6, 1, 79, 1), (6, 2, 84, 1), (7, 0, 83, 2), (7, 2, 80, 1)]
MB = [(0, 0, 72, 1), (0, 1, 75, 2), (1, 0, 74, 1), (1, 1, 70, 2), (2, 0, 72, 1), (2, 1, 68, 1), (2, 2, 67, 1), (3, 0, 70, 3),
      (4, 0, 72, 1), (4, 1, 75, 1), (4, 2, 79, 1), (5, 0, 77, 2), (5, 2, 74, 1), (6, 0, 75, 1), (6, 1, 74, 1), (6, 2, 70, 1), (7, 0, 72, 2), (7, 2, 75, 1)]
A1 = [(4, 0, 79, 1), (4, 1, 77, 1), (4, 2, 74, 1), (5, 0, 75, 1), (5, 1, 74, 1), (5, 2, 70, 1), (6, 0, 72, 1), (6, 1, 75, 1), (6, 2, 79, 1), (7, 0, 77, 2), (7, 2, 75, 1)]
MEL = A1 + at(12, MA) + at(20, MB) + at(28, MA3)
GT = {}; TL = tails(MEL, 79)
def lay(mx, bars, T0):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s); P = lambda m, vel, dur, lp=None: sp(m, vel, dur, lp, 2700, 1750)
    T = lambda sb, bt: T0(sb, bt) + (0.06 * max(0.0, (bt - 1.0) / 2.0) ** 1.5 if sb % 4 == 3 else 0.0)
    arch = lambda sb, bt=0: 0.86 + 0.24 * np.sin(np.pi * (((sb % 8) + bt / 3) / 8)); bar = 3 * BEAT
    for sb in bars:
        s = SEC(sb); c = SONG[sb][0]; r = CH[c][0]; v = CH[c][1]; a = arch(sb)
        if sb < 0: mx.add('lh', P(r, 0.3 * a, bar + 0.15) * 1.2, T(sb, 0) + J(0.004), pan=-0.15, rev=0.5)
        elif s == 'B':     # 근음–5음–10도를 굴려 길게
            for j, m in enumerate([r, r + 7, r + 12 + THIRD[c]]):
                mx.add('lh', P(m, (0.28 if j == 0 else 0.21) * a + J(0.01), bar + 0.15 - j * 0.3 * BEAT), T(sb, j * 0.5) + J(0.004), pan=-0.06 + 0.08 * j, rev=0.52)
        else:              # 왈츠: 1박 근음(홀수 마디는 5음으로 걸어감), 2·3박 화음 여리게
            rb = r if sb % 2 == 0 or s == 'A1' or FIFTH[c] >= r + 12 else FIFTH[c]
            while rb > 47: rb -= 12
            mx.add('lh', P(rb, 0.31 * a + J(0.01), bar + 0.12), T(sb, 0) + J(0.004), pan=-0.06, rev=0.45)
            for bt in (1, 2):
                if s == 'C' and bt == 2 and sb % 2: continue
                for j, m in enumerate(v[1:]): mx.add('lh', P(m, (0.19 if bt == 1 else 0.165) * a * (1.15 if s == 'C' else 1) + J(0.01), 0.8 * BEAT), T(sb, bt) + j * 0.006 + J(0.004), pan=0.03 + 0.05 * j, rev=0.45)
        if sb < 0 or s in ('B', 'A3', 'C'): mx.add('pad', strn(BSN, r + 12 if r < 41 else r, bar * 0.98, 0.42, 1700, 0.5), T(sb, 0) + 0.03, pan=-0.15, rev=0.5)   # 바순 근음
        if sb < 4 or s in ('A3', 'C'):
            for k, m in enumerate(v[1:3]): mx.add('pad', strn(M.viola, m, bar * 0.98, 0.32 * (1.8 if s == 'C' else 1), 2600, 0.7), T(sb, 0) + 0.05, pan=(-0.1, 0.2)[k], rev=0.5)
        if sb < 4 or (s == 'C' and sb % 2 == 0):      # 눈: 아주 높은 화음음 셋을 천천히 흩음
            for k, m in enumerate(sorted(v)[1:]):
                mx.add('pno', P(m + 24 if m + 24 <= 91 else m + 12, (0.22 + 0.02 * k) * a * (1.2 if s == 'C' else 1) + J(0.01), (3 - k) * BEAT + 0.8, 3800) * 0.9, T(sb, k) + 0.04 + J(0.01), pan=0.25, rev=0.62)
        if s == 'A2':      # 바순 가이드톤(3음·7음)
            g3 = (CH[c][0] + THIRD[c]) % 12; g7 = (CH[c][0] + (11 if 'maj' in c else 10)) % 12
            m = min([q for q in range(50, 62) if q % 12 in (g3, g7)], key=lambda q: (abs(q - GT.get('p', 55)), q)); GT['p'] = m
            mx.add('pad', strn(BSN, m, bar * 0.98, 0.5, 2000, 0.4), T(sb, 0) + 0.04, pan=-0.08, rev=0.48)
    land(mx, bars, T, 79, 3 * BEAT)
    for b, bt, m, d in MEL:
        if b not in bars: continue
        sec = SEC(b); a = arch(b, bt); dur = d * BEAT; ch = CH[SONG[b][0]]
        if sec == 'B': mx.add('mel', strn(HORN, m - 12, dur * 0.97, 0.9 * a, 2700, 0.16), T(b, bt) + 0.02 + J(0.005), pan=0.05, rev=0.55); continue   # 멀리서 부르는 호른
        vel = (0.40 if bt == 0 else 0.35) * a * (0.92 if sec == 'A1' else 1.0) + J(0.015)
        mx.add('pno', P(m, vel, dur + TL(b, bt, .6)), T(b, bt) + J(0.005), pan=0.12, rev=0.5)
        if d >= 2 and sec != 'A1':
            lo = under(m, ch)
            if lo: mx.add('pno', P(lo, vel * 0.6, dur + TL(b, bt, .4)), T(b, bt) + 0.025, pan=0.05, rev=0.5)
            if m >= 77: mx.add('pno', P(m - 1, vel * 0.5, 0.12), T(b, bt) - 0.07, pan=0.12, rev=0.5)
        if sec == 'A3' and b >= 32 and d < 3: mx.add('pno', P(m - 12, vel * 0.42, dur + TL(b, bt, .4), 3600), T(b, bt) + 0.014, pan=0.2, rev=0.55)   # 뒤 네 마디만 옥타브로 넓힘
TARGET = {'pno': 0, 'mel': -1, 'lh': -5, 'pad': -11}
if __name__ == '__main__': run('winter', globals(), -23.1 if NIGHT else -20.1)
