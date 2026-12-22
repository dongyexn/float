# FLOAT 배경음 — 봄 '꽃의 행진' 22판(2026-12-23) — F장조 90BPM 가벼운 스윙. 피아노가 주인공, 하프·피치카토·플루트, 단순한 행진.
# 22판: A3 선율 뒷부분 새로 씀(높은 레까지 피었다 내려옴), 비올라가 화음과 함께 풀리게(Csus→C7에서 파→미), 멜로디가 쉬는 C 8마디, 새 방 잔향.
from kit import *
import kit as K
HARP, CLA, CBPZ, FLT, KMU, OSN, SHK = use('HARP', 'CLA', 'CBPZ', 'FLT', 'KMU', 'OSN', 'SHK')
BPM = 90.0; BPB = 4; SW = 0.58; BEAT = 60 / BPM
CH = {'Fmaj9': (41, [52, 55, 57, 60]), 'Dm9': (38, [53, 57, 60, 64]), 'Gm9': (43, [53, 57, 58, 62]), 'C9sus': (36, [53, 55, 58, 62]),
      'C7': (36, [52, 55, 58, 62]), 'Am7': (45, [55, 57, 60, 64]), 'Bbmaj7': (46, [53, 57, 58, 62]), 'D9sus': (38, [55, 57, 60, 64])}
FIFTH = {'Fmaj9': 48, 'Dm9': 45, 'Gm9': 38, 'C9sus': 43, 'C7': 43, 'Am7': 40, 'Bbmaj7': 41, 'D9sus': 45}
THIRD = {'Fmaj9': 4, 'Dm9': 3, 'Gm9': 3, 'C9sus': 5, 'C7': 4, 'Am7': 3, 'Bbmaj7': 4, 'D9sus': 5}
SONG = song(PA=[['Fmaj9'], ['Dm9'], ['Gm9'], ['C9sus', 'C7'], ['Fmaj9'], ['Am7'], ['Bbmaj7'], ['C9sus', 'C7']],
            PI=[['Bbmaj7'], ['C9sus'], ['Fmaj9'], ['C9sus', 'C7']],
            PA2=[['Fmaj9'], ['Dm9'], ['Gm9'], ['C9sus', 'C7'], ['Am7'], ['D9sus'], ['Gm9'], ['C9sus', 'C7']],
            PB=[['Bbmaj7'], ['Am7'], ['Gm9'], ['Fmaj9'], ['Bbmaj7'], ['Am7'], ['Gm9'], ['C9sus']],
            PC=[['Bbmaj7'], ['Am7'], ['Dm9'], ['Fmaj9'], ['Bbmaj7'], ['Am7'], ['Gm9'], ['C9sus', 'C7']])
# 주 선율: 8분으로 깡총 올라 길게 머무는 '도미솔 파미~'
MA = [(0, 0, 72, .5), (0, .5, 76, .5), (0, 1, 79, 1), (0, 2, 77, .5), (0, 2.5, 76, 1.5),
      (1, 0, 74, .5), (1, .5, 76, .5), (1, 1, 77, 1.5), (1, 2.5, 72, 1.5),
      (2, 0, 74, .5), (2, .5, 77, .5), (2, 1, 81, 1), (2, 2, 79, .5), (2, 2.5, 77, 1.5),
      (3, 0, 77, 1.5), (3, 1.5, 74, .5), (3, 2, 76, 2),
      (4, 0, 72, .5), (4, .5, 76, .5), (4, 1, 79, 1), (4, 2, 81, .5), (4, 2.5, 84, 1.5),
      (5, 0, 81, 1), (5, 1, 79, .5), (5, 1.5, 76, 2.5),
      (6, 0, 77, .5), (6, .5, 79, .5), (6, 1, 81, 1), (6, 2, 79, .5), (6, 2.5, 77, 1.5),
      (7, 0, 74, 1.5), (7, 1.5, 72, .5), (7, 2, 76, 2)]
MA3 = MA[:14] + [(3, 0, 82, 1), (3, 1, 79, .5), (3, 1.5, 77, .5), (3, 2, 79, 2),
      (4, 0, 81, .5), (4, .5, 79, .5), (4, 1, 81, .5), (4, 1.5, 84, 2.5),
      (5, 0, 84, 1), (5, 1, 81, .5), (5, 1.5, 79, .5), (5, 2, 76, 2),
      (6, 0, 77, .5), (6, .5, 81, .5), (6, 1, 86, 1.5), (6, 2.5, 84, 1.5),
      (7, 0, 82, 1), (7, 1, 79, 1), (7, 2, 76, 2)]
MB = [(0, 0, 74, 1), (0, 1, 77, 1), (0, 2, 81, 2), (1, 0, 79, 1.5), (1, 1.5, 76, .5), (1, 2, 72, 2),
      (2, 0, 74, 1), (2, 1, 77, 1), (2, 2, 82, 2), (3, 0, 81, 1.5), (3, 1.5, 79, .5), (3, 2, 76, 2),
      (4, 0, 77, 1), (4, 1, 81, 1), (4, 2, 86, 2), (5, 0, 84, 1.5), (5, 1.5, 81, .5), (5, 2, 79, 2),
      (6, 0, 77, 1), (6, 1, 81, 1), (6, 2, 79, 1), (6, 3, 77, 1), (7, 0, 79, 2), (7, 2, 77, 1), (7, 3, 74, 1)]
A1 = [(4, .5, 72, .5), (4, 1, 76, .5), (4, 1.5, 79, .5), (4, 2, 84, 2), (5, .5, 69, .5), (5, 1, 72, .5), (5, 1.5, 77, .5), (5, 2, 81, 2),
      (6, .5, 70, .5), (6, 1, 74, .5), (6, 1.5, 77, .5), (6, 2, 82, 2), (7, 0, 79, 1), (7, 1, 77, 1), (7, 2, 76, 1), (7, 3, 74, 1)]
MEL = A1 + at(12, MA) + at(20, MB) + at(28, MA3)
# C: 선율 대신 피치카토가 두 마디에 한 번, 두 음만 톡(꽃잎이 떨어지듯)
DOTS = [(37, 2, 76, 1), (37, 3, 72, 1), (39, 2, 79, 1), (39, 3, 76, 1), (41, 2, 76, 1), (41, 3, 79, 1)]
GT = {}; TL = tails(MEL, 77)
def lay(mx, bars, T0):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s)
    T = lambda sb, bt: T0(sb, bt) + (0.05 * max(0.0, (bt - 1.5) / 2.5) ** 1.5 if sb % 4 == 3 else 0.0)
    arch = lambda sb, bt=0: 0.86 + 0.24 * np.sin(np.pi * (((sb % 8) + bt / 4) / 8))
    def chords(sb): c = SONG[sb]; return [(c[0], 0, 4)] if len(c) == 1 else [(c[0], 0, 2), (c[1], 2, 2)]
    def pizz(b, bt, m, d, vel):
        x = filt(PZE.note(m, d * BEAT + 2.4), 'low', 1700 + 3800 * vel) * vel * 1.45
        mx.add('pzm', env(st2(x), d * BEAT, 1.8), T(b, bt) - 0.005 + J(0.003), pan=0.1, rev=0.45)
    for sb in bars:
        s = SEC(sb); nxt = CH[SONG[nextbar(sb)][0]][0]; c0 = SONG[sb][0]; r0 = CH[c0][0]; cE = SONG[sb][-1]
        lpI = (600 + 3400 * ((sb + 4) / 8) ** 1.6) if sb < 4 else None
        for c, bt0, span in chords(sb):
            r = CH[c][0]; v = CH[c][1]; ten = r + 12 + THIRD[c]; a = arch(sb, bt0); hold = span * BEAT + 0.12
            if s == 'B':     # 하프가 아래서 위로 굴림
                for j, m in enumerate([r + 12, r + 19, ten] + v[2:]):
                    mx.add('lh', hp(m, hold - j * 0.05, (0.42 if j == 0 else 0.36) * a), T(sb, bt0) + j * 0.07 + J(0.004), pan=-0.05 + 0.06 * j, rev=0.45)
                continue
            # 하프: 짝수 마디는 3-3-2로 묶어 굴림, 홀수 마디는 두 옥타브를 타고 올라 꼭대기에서 멈춤 / C는 홀수 마디를 비워 여운만
            th = THIRD[c]; pcs = {r % 12, (r + th) % 12, (r + 7) % 12}
            if 'maj' in c: pcs.add((r + 2) % 12)
            elif '7' in c or '9' in c: pcs.add((r + 10) % 12)
            lad = [q for q in range(r + 12, r + 46) if q % 12 in pcs]
            if span == 2: pat = [(0, lad[0], 1.0), (.5, lad[2], .7), (1, lad[4], .88), (1.5, lad[3], .68)]
            elif s == 'C' and sb % 2: pat = [(0, lad[0], .95), (.5, lad[2], .62), (1, lad[4], .8)]
            elif sb % 2 == 0: pat = [(0, lad[0], 1.0), (.5, lad[2], .62), (1, lad[3], .7), (1.5, lad[5], .92), (2, lad[3], .6), (2.5, lad[4], .68), (3, lad[6], .9), (3.5, lad[4], .62)]
            else: pat = [(0, lad[0], 1.0), (.5, lad[1], .6), (1, lad[2], .66), (1.5, lad[3], .72), (2, lad[4], .78), (2.5, lad[5], .84), (3, lad[7], .95)]
            for k_, (bo, m, w) in enumerate(pat):
                bt = bt0 + bo; last = k_ == len(pat) - 1
                y = hp(m, (bt0 + span - bt) * BEAT + (0.5 if last else 0.25), 0.44 * w * a * (0.9 if sb < 4 else 1.15 if s == 'C' else 1.0) + J(0.012))
                if lpI: y = filt(y, 'low', lpI).astype(np.float32)
                mx.add('lh', y, T(sb, bt) + J(0.005), pan=-0.1 + 0.02 * (m - r - 12), rev=0.42)
            if sb in (19, LAST) and bt0 + span >= 4:   # 글리산도: 다음 구간으로 쏟아져 들어감
                for k_, m in enumerate(lad[2:12]): mx.add('lh', hp(m, 0.9, 0.18 + 0.025 * k_), T(sb, 3.0) + k_ * 0.1 * BEAT, pan=-0.2 + 0.05 * k_, rev=0.5)
        if sb >= 0:   # 콘트라베이스 피치카토
            ap = nxt - 1 if (nxt - 1) % 12 != r0 % 12 else nxt + 1
            if s in 'BC': notes = [(0, r0, 3.6)] + ([(2.5, FIFTH[c0], 1.2)] if s == 'C' and cE == c0 else [])
            elif s == 'A3': notes = [(0, r0, .95), (1, r0 + THIRD[c0], .95), (2, CH[cE][0], .95), (3, ap, .8)]
            else: notes = [(0, r0, 1.6), (2, CH[cE][0] if cE != c0 else FIFTH[c0], 1.2), (3.5, ap, .28)]
            for bt, m, d in notes:
                while m > 48: m -= 12
                while m < 31: m += 12
                mx.add('bas', env(st2(filt(CBPZ.note(m, 3.0), 'low', 900)), d * BEAT + 0.1, 0.12) * (0.85 if bt == 0 else 0.7), T(sb, bt) + J(0.004), rev=0.12)
        if not NIGHT and sb >= 4:   # 행진: 큰북 1·3, 작은북 2·4, 4마디 끝 '4·4반'. 셰이커 뒷박 8분. A1·B·C는 셰이커만
            full = s in ('A2', 'A3'); lvl = 1.0 if full else 0.45 if s in 'BC' else 0.6
            for k, bt in enumerate((.5, 1.5, 2.5, 3.5)):
                if sb == LAST and bt > 3: continue
                mx.add('shk', env(st2(SHK[(sb * 4 + k) % len(SHK)][:int(.09 * SR)]), .06, .03) * (0.62 + J(0.04)) * lvl, T(sb, bt) + J(0.004), pan=0.3, rev=0.28)
            if full:
                for bt in (0, 2): mx.add('kick', env(st2(filt(KMU[int(sb + bt) % len(KMU)][:int(.5 * SR)], 'low', 800)), 0.3, 0.12) * (1.0 if bt == 0 else 0.8), T(sb, bt) + J(0.004), rev=0.08)
                for k, (bt, g) in enumerate([(1, 0.85), (3, 0.9)] + ([(3.5, 0.6)] if sb % 4 == 3 else [])):
                    L_ = OSN[3]; x = filt(filt(L_[int(sb * 3 + k) % len(L_)][:int(.5 * SR)], 'high', 110), 'low', 3800)
                    mx.add('rim', env(st2(peak_eq(x, 210, 3.5, 1.0)), 0.35, 0.12) * (g + J(0.04)), T(sb, bt) + 0.01 + J(0.004), pan=0.1, rev=0.42)
        if s in ('A3', 'C'):   # 클라리넷 가이드톤
            for c, bt0, span in chords(sb):
                g3 = (CH[c][0] + THIRD[c]) % 12; g7 = (CH[c][0] + (11 if 'maj' in c else 10)) % 12
                m = min([q for q in range(56, 69) if q % 12 in (g3, g7)], key=lambda q: (abs(q - GT.get('p', 62)), q)); GT['p'] = GT[sb, bt0] = m
                mx.add('cla', strn(CLA, m, span * BEAT * 0.97, 0.6 * (1.8 if s == 'C' else 1), 2800, 0.3, 0.5), T(sb, bt0) + 0.04, pan=0.1, rev=0.5)
        if s in ('A2', 'A3', 'B', 'C'):   # 비올라 섹션 패드 — 화음이 풀릴 때 함께 풀림
            for c, bt0, span in chords(sb):
                for k, m in enumerate(q for q in sorted(CH[c][1])[:3] if not (s in ('A3', 'C') and abs(q - GT.get((sb, bt0), 0)) == 1)):   # 클라리넷과 반음이면 비운다
                   
                    mx.add('pad', strn(M.viola, m, span * BEAT, 0.45 * (1.6 if s == 'C' else 1), 2800, 0.8 if span == 4 else .3, 0.8 if span == 4 else .4), T(sb, bt0) + 0.05, pan=(-0.3, 0, 0.3)[k], rev=0.5)
        if sb in (7, 27): rswell(mx, 84, T(sb, 4))
    land(mx, bars, T, 77, 3 * BEAT)
    for b, bt, m, d in DOTS:
        if b in bars: pizz(b, bt, m, d, .31 + J(0.01))
    # 선율 — A1 피치카토 합주, A2·A3 피아노, B 플루트(적힌 음보다 한 옥타브 아래 — 낮고 부드러운 음역)
    for b, bt, m, d in MEL:
        if b not in bars: continue
        sec = SEC(b); a = arch(b, bt); dur = d * BEAT; on = float(bt).is_integer(); ch = CH[SONG[b][-1] if bt >= 2 else SONG[b][0]]
        if sec == 'B':
            dd = dur * (0.96 if d >= 1 else (0.72 if bt % 1 else 0.86))
            x = snote(FLT, m - 12, dd, att=0.07, rel=0.5, swell=0.07); x = filt(x / (np.abs(x).max() + 1e-9), 'low', 3400 if NIGHT else 4600, 2) * a * ((0.92 if on else 0.78) + J(0.03))
            mx.add('vib', st2(x), T(b, bt) + 0.012 + J(0.005), pan=0.22, rev=0.7); continue
        if sec == 'A1': pizz(b, bt, m, d, (0.36 if d >= 1.5 else 0.3) * a + J(0.015)); continue
        vel = (0.42 if d >= 1.5 else 0.35) * a * (1.0 if on else 0.9) + J(0.015)
        x = sp(m, vel, dur + TL(b, bt, .6)); mx.add('pno', x, T(b, bt) + J(0.005), pan=0.1, rev=0.48)
        if d >= 1: echo(mx, x, T(b, bt), BEAT)
        if d >= 1.5:
            lo = under(m, ch)
            if lo: mx.add('pno', sp(lo, vel * 0.6, dur + TL(b, bt, .4)), T(b, bt) + 0.025, pan=0.05, rev=0.48)
            if m >= 80: mx.add('pno', sp(m - 1, vel * 0.5, 0.12), T(b, bt) - 0.07, pan=0.1, rev=0.48)
        if sec == 'A3' and b < 34: mx.add('pno', sp(m + 12, vel * 0.52, dur + TL(b, bt, .4), 4000), T(b, bt) + 0.012, pan=0.2, rev=0.55)
TARGET = {'pno': 0, 'vib': -6, 'pzm': -8.5, 'lh': -6, 'bas': -5, 'pad': -13, 'cla': -11, 'dly': -14, 'fx': -16, 'shk': -28, 'kick': -19, 'rim': -22}
if __name__ == '__main__': run('spring', globals(), -23.2 if NIGHT else -20.2)
