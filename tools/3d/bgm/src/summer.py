# FLOAT 배경음 — 여름 '별하늘밤' 10판(2026-12-23) — C장조 72BPM, 여린 피아노 하나.
# 10판: A3 선율 뒷부분 새로 씀(높은 미까지 올라 별이 쏟아지듯 내려옴), 멜로디가 쉬는 C 8마디(화음 사이 별 두 알), 새 방 잔향·저음 몸통.
from kit import *
import kit as K
BPM = 72.0; BPB = 4; SW = 0.56; BEAT = 60 / BPM
CH = {'Fmaj9': (41, [52, 55, 57, 60]), 'Em7': (40, [55, 59, 62, 64]), 'Dm9': (38, [53, 57, 60, 64]), 'Cmaj9': (36, [52, 55, 59, 62]),
      'G7sus': (43, [53, 57, 60, 62]), 'G7': (43, [53, 57, 59, 64]), 'E7': (40, [56, 59, 62, 65]),
      'Abmaj9': (44, [55, 58, 60, 63]), 'Gm7': (43, [53, 58, 62, 65]), 'Fmaj7': (41, [52, 57, 60, 64]), 'Dbmaj7': (37, [53, 56, 60, 63])}
THIRD = {'Fmaj9': 4, 'Em7': 3, 'Dm9': 3, 'Cmaj9': 4, 'G7sus': 5, 'G7': 4, 'E7': 4, 'Abmaj9': 4, 'Gm7': 3, 'Fmaj7': 4, 'Dbmaj7': 4}
PA = [['Fmaj9'], ['Em7'], ['Dm9'], ['Cmaj9'], ['Fmaj9'], ['Em7'], ['Dm9'], ['G7sus', 'G7']]
SONG = song(PA=PA, PI=PA[4:], PA2=[['Fmaj9'], ['E7']] + PA[2:],
            PB=[['Abmaj9'], ['Gm7'], ['Fmaj7'], ['Em7'], ['Dm9'], ['Dbmaj7'], ['Cmaj9'], ['G7sus']],
            PC=[['Fmaj7'], ['Cmaj9'], ['Dm9'], ['Em7'], ['Fmaj7'], ['Cmaj9'], ['Dbmaj7'], ['G7sus', 'G7']])
MA = [(0, .5, 76, .5), (0, 1, 79, 1), (0, 2, 81, .5), (0, 2.5, 79, 1.5), (1, 0, 76, 1), (1, 1, 74, .5), (1, 1.5, 71, 2.5),
      (2, .5, 72, .5), (2, 1, 74, .5), (2, 1.5, 76, .5), (2, 2, 77, 1), (2, 3, 76, 1), (3, 0, 74, 1.5), (3, 1.5, 71, .5), (3, 2, 72, 2),
      (4, .5, 76, .5), (4, 1, 79, 1), (4, 2, 81, .5), (4, 2.5, 84, 1.5), (5, 0, 83, 1), (5, 1, 81, .5), (5, 1.5, 79, 2.5),
      (6, .5, 77, .5), (6, 1, 76, .5), (6, 1.5, 74, .5), (6, 2, 72, 1), (6, 3, 74, 1), (7, 0, 74, 1.5), (7, 1.5, 72, .5), (7, 2, 71, 2)]
MA3 = MA[:7] + [(2, .5, 74, .5), (2, 1, 77, .5), (2, 1.5, 81, 1.5), (2, 3, 79, 1), (3, 0, 79, 1.5), (3, 1.5, 76, .5), (3, 2, 74, 2),
      (4, .5, 76, .5), (4, 1, 79, .5), (4, 1.5, 84, .5), (4, 2, 88, 2), (5, 0, 86, 1), (5, 1, 83, .5), (5, 1.5, 79, 2.5),
      (6, .5, 77, .5), (6, 1, 81, 1), (6, 2, 84, .5), (6, 2.5, 81, .5), (6, 3, 77, 1), (7, 0, 76, 1.5), (7, 1.5, 74, .5), (7, 2, 71, 2)]
MB = [(0, 1, 79, 1), (0, 2, 75, 2), (1, 0, 77, 1.5), (1, 1.5, 74, .5), (1, 2, 70, 2), (2, 1, 76, 1), (2, 2, 72, 2), (3, 0, 74, 1.5), (3, 1.5, 71, .5), (3, 2, 67, 2),
      (4, 1, 77, 1), (4, 2, 81, 2), (5, 0, 80, 1.5), (5, 1.5, 77, .5), (5, 2, 72, 2), (6, 1, 76, 1), (6, 2, 79, 1), (6, 3, 83, 1), (7, 0, 81, 2), (7, 2, 77, 1), (7, 3, 74, 1)]
A1 = [(4, 1.5, 84, .5), (4, 2, 81, 2), (5, 1.5, 83, .5), (5, 2, 79, 2), (6, 1.5, 81, .5), (6, 2, 77, 1), (6, 3, 76, 1), (7, 0, 74, 2), (7, 2.5, 79, 1.5)]   # 별똥별
MEL = A1 + at(12, MA) + at(20, MB) + at(28, MA3)
GT = {}; TL = tails(MEL, 72)
def lay(mx, bars, T0):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s); P = lambda m, vel, dur, lp=None: sp(m, vel, dur, lp, 2700, 1750)
    T = lambda sb, bt: T0(sb, bt) + (0.07 * max(0.0, (bt - 1.5) / 2.5) ** 1.5 if sb % 4 == 3 else 0.0)
    arch = lambda sb, bt=0: 0.86 + 0.24 * np.sin(np.pi * (((sb % 8) + bt / 4) / 8))
    def chords(sb): c = SONG[sb]; return [(c[0], 0, 4)] if len(c) == 1 else [(c[0], 0, 2), (c[1], 2, 2)]
    for sb in bars:
        s = SEC(sb)
        for c, bt0, span in chords(sb):
            r = CH[c][0]; v = CH[c][1]; ten = r + 12 + THIRD[c]; hold = span * BEAT + 0.12; a = arch(sb, bt0)   # 페달은 화음이 바뀌면 뗀다
            stars = ((1.5, v[1] + 12), (2.5, v[3] + 12))[: (2 if span == 4 else 1)]                             # 높은 데서 화음음 둘(별 두 알)
            if sb < 4 or (s == 'C' and sb % 2 == 1):
                for o, m in stars: mx.add('pno', P(m, 0.27 * a + J(0.012), (span - o) * BEAT + 0.3, 3600) * 0.85, T(sb, bt0 + o) + J(0.01), pan=0.25, rev=0.62)
            if s == 'C' and sb % 2 == 0: mx.add('pno', P(v[2] + 12, .21 * a + J(.01), 1.8 * BEAT, 3600), T(sb, 2) + J(.01), pan=.25, rev=.62)
            if sb < 0:      # 근음+10도를 굴려 길게
                mx.add('lh', P(r, 0.32 * a, hold) * 1.25, T(sb, bt0) + J(0.004), pan=-0.03, rev=0.5)
                mx.add('lh', P(ten, 0.25 * a, hold - 0.08) * 1.25, T(sb, bt0) + 0.09 + J(0.004), pan=-0.05, rev=0.5)
            elif s in ('B', 'C'):   # 화음을 아래서 위로 천천히 굴려 길게, 윗음 둘만 여리게 다시(C는 더 느리게 굴리고 되풀이를 한 음으로)
                gap = .07 if s == 'B' else .13
                for j, m in enumerate([r, r + 7 if s == 'C' else ten] + ([ten] if s == 'C' else []) + v[2:]):
                    mx.add('lh', P(m, (0.29 if j == 0 else 0.22) * a + J(0.012), hold - j * gap), T(sb, bt0) + j * gap + J(0.004), pan=-0.05 + 0.06 * j, rev=0.52)
                if span == 4:
                    for j, m in enumerate(v[2:] if s == 'B' else v[2:3] if sb % 2 == 0 else []): mx.add('lh', P(m, 0.17 * a + J(0.01), 1.5 * BEAT), T(sb, 2.5) + j * 0.03, pan=-0.05, rev=0.52)
            elif s == 'A1' or sb < 4:
                mx.add('lh', P(r, 0.3 * a, hold), T(sb, bt0) + J(0.004), pan=-0.13, rev=0.48)
                for k in range(1, span): mx.add('lh', P((ten, v[2], v[3])[(k - 1) % 3], 0.2 * a + J(0.012), (span - k) * BEAT + 0.12), T(sb, bt0 + k) + J(0.006), pan=-.08, rev=0.48)
            else:           # A2: 8분 분산화음 / A3: 두 옥타브로 넓게
                pat = ([r, r + 7, ten, v[3], v[2] + 12 if span == 4 else v[3], v[3], ten, r + 7] if s == 'A2' else [r, r + 7, ten, v[2] + 12, v[3] + 12, v[2] + 12, ten, r + 7])[: int(span * 2)]
                for i, m in enumerate(pat):
                    bt = bt0 + i * 0.5; mx.add('lh', P(m, (0.29 if i == 0 else 0.21 if i % 2 == 0 else 0.18) * a + J(0.012), max(0.3, (bt0 + span - bt) * BEAT) + 0.12), T(sb, bt) + J(0.005), pan=-0.06 + 0.05 * (m > 55), rev=0.46)
    land(mx, bars, T, 72, 3 * BEAT)
    for b, bt, m, d in MEL:   # 오른손 — 긴 음엔 화음음 하나를 받치고, 꼭대기 긴 음엔 반음 아래 꾸밈음
        if b not in bars: continue
        sec = SEC(b); a = arch(b, bt); dur = d * BEAT + TL(b, bt, .6); ch = CH[SONG[b][-1] if bt >= 2 else SONG[b][0]]
        vel = (0.40 if d >= 1.5 else 0.33) * a * (0.9 if sec == 'B' else 1.0) * (1.0 if float(bt).is_integer() else 0.9) + J(0.015)
        if m >= 86: vel *= .88
        mx.add('pno', P(m, vel, dur), T(b, bt) + J(0.005), pan=0.03 if sec == 'A1' else 0.12, rev=0.5)
        if d >= 1.5 and sec != 'A1':
            lo = under(m, ch)
            if lo: mx.add('pno', P(lo, vel * 0.6, dur - .05), T(b, bt) + 0.02 + J(0.004), pan=0.05, rev=0.5)
            if m >= 81 and sec in ('A2', 'A3'): mx.add('pno', P(m - 1 if m != 88 else 86, vel * 0.5, 0.12), T(b, bt) - 0.07, pan=0.12, rev=0.5)
        if sec == 'A3' and d >= 1 and m < 84: mx.add('pno', P(m + 12, vel * 0.56, dur, 3800), T(b, bt) + 0.012 + J(0.004), pan=0.2, rev=0.55)
TARGET = {'pno': 0, 'lh': -4.2}
if __name__ == '__main__': run('summer', globals(), -22.7 if NIGHT else -21.6)
