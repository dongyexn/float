# FLOAT 배경음 — 메인 테마 '떠다니는 구름 사이로' 3판(2026-12-23) — E장조 96BPM 가벼운 스윙. 피아노가 주인공, 가벼운 밴드.
# 3판: A3 선율 뒷부분을 새로 써 A2와 다르게(높은 도#까지 올라갔다 열린 채로 끝), 멜로디가 쉬는 C 8마디, 새 방 잔향·덜 답답한 마스터.
# python3 main.py <outdir>  (밤: NIGHT=1)
from kit import *
import kit as K
vib, mar, CLA, CBPZ, HAT, KMU, OSN = use('vib', 'mar', 'CLA', 'CBPZ', 'HAT', 'KMU', 'OSN')
BPM = 96.0; BPB = 4; SW = 0.58; BEAT = 60 / BPM
CH = {'Emaj9': (40, [56, 59, 63, 66]), 'C#m7': (37, [56, 59, 61, 64]), 'F#m9': (42, [56, 57, 61, 64]), 'B7sus': (47, [54, 57, 61, 64]),
      'B7': (47, [51, 54, 57, 61]), 'G#m7': (44, [54, 59, 63, 66]), 'Amaj7': (45, [56, 57, 61, 64]), 'B': (47, [54, 59, 61, 63]), 'G#7': (44, [54, 60, 63, 66])}
FIFTH = {'Emaj9': 47, 'C#m7': 44, 'F#m9': 37, 'B7sus': 42, 'B7': 42, 'G#m7': 39, 'Amaj7': 40, 'B': 42, 'G#7': 39}
THIRD = {'Emaj9': 4, 'C#m7': 3, 'F#m9': 3, 'B7sus': 5, 'B7': 4, 'G#m7': 3, 'Amaj7': 4, 'B': 4, 'G#7': 4}
SONG = song(PA=[['Emaj9'], ['C#m7'], ['F#m9'], ['B7sus', 'B7'], ['Emaj9'], ['G#m7'], ['Amaj7'], ['B7sus', 'B7']],
            PI=[['Amaj7'], ['B7sus'], ['Emaj9'], ['B7sus', 'B7']],
            PA2=[['Emaj9'], ['C#m7'], ['F#m9'], ['B7sus', 'B7'], ['Emaj9'], ['G#7'], ['C#m7'], ['B7sus', 'B7']],
            PB=[['Amaj7'], ['B'], ['G#m7'], ['C#m7'], ['F#m9'], ['B7'], ['Emaj9'], ['B7sus']],
            PC=[['Amaj7'], ['G#m7'], ['F#m9'], ['Emaj9'], ['Amaj7'], ['G#m7'], ['F#m9'], ['B7sus', 'B7']])   # 라에서 미까지 한 칸씩 내려앉음
# 주 선율: 뒷박에서 튀어 올라 '시–미–레#–시' 하고 웃는 훅
MA = [(0, .5, 71, .5), (0, 1, 76, 1), (0, 2, 75, .5), (0, 2.5, 71, 1.5),
      (1, 0, 73, .5), (1, .5, 71, .5), (1, 1, 68, 1), (1, 2, 73, 2),
      (2, .5, 73, .5), (2, 1, 76, 1), (2, 2, 78, .5), (2, 2.5, 80, 1.5),
      (3, 0, 78, 1.5), (3, 1.5, 76, .5), (3, 2, 75, 2),
      (4, .5, 71, .5), (4, 1, 76, 1), (4, 2, 75, .5), (4, 2.5, 83, 1.5),
      (5, 0, 80, 1), (5, 1, 78, .5), (5, 1.5, 75, 2.5),
      (6, .5, 73, .5), (6, 1, 76, .5), (6, 1.5, 80, 1), (6, 2.5, 78, .5), (6, 3, 76, 1),
      (7, 0, 76, 1.5), (7, 1.5, 73, .5), (7, 2, 71, 2)]
# A3: 앞 두 마디는 같은 훅, 셋째 마디부터 갈라져 라의 3음(높은 도#)에서 가장 넓게 열리고 레#에서 열린 채 멈춤 → C로
MA3 = MA[:8] + [(2, .5, 73, .5), (2, 1, 76, .5), (2, 1.5, 78, .5), (2, 2, 80, 1), (2, 3, 83, 1),
      (3, 0, 81, 1.5), (3, 1.5, 78, .5), (3, 2, 75, 2),
      (4, .5, 71, .5), (4, 1, 76, .5), (4, 1.5, 80, .5), (4, 2, 83, 2),
      (5, 0, 83, 1), (5, 1, 80, .5), (5, 1.5, 78, 1), (5, 2.5, 75, 1.5),
      (6, .5, 73, .5), (6, 1, 76, .5), (6, 1.5, 80, 1), (6, 2.5, 85, 1.5),
      (7, 0, 83, 1.5), (7, 1.5, 78, .5), (7, 2, 75, 2)]
MB = [(0, 0, 76, 1), (0, 1, 80, 1), (0, 2, 83, 1.5), (0, 3.5, 80, .5), (1, 0, 78, 1.5), (1, 1.5, 75, .5), (1, 2, 73, 2),
      (2, 0, 75, 1), (2, 1, 78, 1), (2, 2, 83, 1.5), (2, 3.5, 80, .5), (3, 0, 76, 1.5), (3, 1.5, 80, .5), (3, 2, 83, 2),
      (4, 0, 85, 1), (4, 1, 81, 1), (4, 2, 78, 1.5), (4, 3.5, 76, .5), (5, 0, 75, 1), (5, 1, 78, 1), (5, 2, 81, 1.5), (5, 3.5, 78, .5),
      (6, 0, 76, .5), (6, .5, 80, .5), (6, 1, 83, 1), (6, 2, 87, 1.5), (6, 3.5, 83, .5), (7, 0, 78, 2), (7, 2, 76, 1), (7, 3, 73, 1)]
A1 = [(4, 1, 83, .5), (4, 1.5, 80, .5), (4, 2, 76, 2), (5, 1, 80, .5), (5, 1.5, 76, .5), (5, 2, 73, 2),
      (6, 1, 81, .5), (6, 1.5, 78, .5), (6, 2, 73, 1), (6, 3, 76, 1), (7, 0, 78, 2), (7, 2, 75, 1), (7, 3, 76, 1)]
MEL = A1 + at(12, MA) + at(20, MB) + at(28, MA3)
# C: 선율 대신 비브라폰이 두 마디에 한 번, 두 음으로 대답한다(멀리 지나가는 구름)
DOTS = [(36, 2.5, 80, 1.5), (37, 0, 78, 1.5), (38, 2.5, 76, 1.5), (39, 0, 75, 1.5), (40, 2.5, 85, 1.5), (41, 0, 83, 1.5), (42, 2.5, 80, 1.5)]
GT = {}; TL = tails(MEL, 76)
def lay(mx, bars, T0):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s)
    T = lambda sb, bt: T0(sb, bt) + (0.05 * max(0.0, (bt - 1.5) / 2.5) ** 1.5 if sb % 4 == 3 else 0.0)      # 4마디 악구 끝에서 숨
    arch = lambda sb, bt=0: 0.86 + 0.24 * np.sin(np.pi * (((sb % 8) + bt / 4) / 8))
    def chords(sb): c = SONG[sb]; return [(c[0], 0, 4)] if len(c) == 1 else [(c[0], 0, 2), (c[1], 2, 2)]
    for sb in bars:
        s = SEC(sb); nxt = CH[SONG[nextbar(sb)][0]][0]; c0 = SONG[sb][0]; r0 = CH[c0][0]; cE = SONG[sb][-1]
        lpI = (600 + 3400 * ((sb + 4) / 8) ** 1.6) if sb < 4 else None          # 인트로 8마디 동안 필터가 천천히 열림
        for c, bt0, span in chords(sb):
            r = CH[c][0] if CH[c][0] <= 47 else CH[c][0] - 12
            v = CH[c][1]; ten = r + 12 + THIRD[c]; a = arch(sb, bt0); hold = span * BEAT + 0.12
            if s == 'B':     # 왼손을 아래서 위로 굴려 길게
                for j, m in enumerate([r, r + 7, ten] + v[2:]):
                    mx.add('lh', sp(m, (0.27 if j == 0 else 0.2) * a + J(0.01), hold - j * 0.05), T(sb, bt0) + j * 0.06 + J(0.004), pan=-0.2 + 0.07 * j, rev=0.5)
                continue
            if s == 'C':     # 멜로디가 쉬는 동안: 왼손은 근음–5음–10도까지만 오르고 오른손 자리의 화음음 둘이 뒷박에서 여리게 답함
                pat = [(0, r, .27), (.5, r + 7, .17), (1, ten, .2), (1.5, v[2], .2), (2.5, v[3], .22), (3, v[1], .16)] if span == 4 else [(0, r, .26), (.5, r + 7, .17), (1, ten, .2), (1.5, v[3], .18)]
                for bo, m, w in pat:
                    mx.add('lh', 1.2 * sp(m, w * a + J(0.01), (span - bo) * BEAT + .12), T(sb, bt0 + bo) + J(0.005), pan=-0.2 + 0.05 * (m > 55), rev=0.5)
                continue
            hi = v[2] + 12 if s == 'A3' else v[3]                                   # 8분 분산화음, A3는 두 옥타브로 넓게
            pat = [r, r + 7, ten, hi, v[3] + (12 if s == 'A3' else 0), hi, ten, r + 7][: int(span * 2)]
            for i, m in enumerate(pat):
                bt = bt0 + i * 0.5; vel = (0.27 if i == 0 else 0.2 if i % 2 == 0 else 0.16) * a * (0.9 if sb < 4 else 1.0) + J(0.012)
                mx.add('lh', sp(m, vel, max(0.3, (bt0 + span - bt) * BEAT) + 0.12, lpI), T(sb, bt) + J(0.005), pan=-0.2 + 0.05 * (m > 55), rev=0.45)
        # 콘트라베이스 피치카토
        if sb >= 0:
            ap = nxt - 1 if (nxt - 1) % 12 != r0 % 12 else nxt + 1
            if s in 'BC': notes = [(0, r0, 3.6)] + ([(3.5, ap, .28)] if s == 'C' and sb % 2 else [])
            elif s == 'A3': notes = [(0, r0, .95), (1, r0 + THIRD[c0], .95), (2, CH[cE][0], .95), (3, ap, .8)]
            else: notes = [(0, r0, 1.6), (2, CH[cE][0] if cE != c0 else FIFTH[c0], 1.2), (3.5, ap, .28)]
            for bt, m, d in notes:
                while m > 48: m -= 12
                while m < 31: m += 12
                mx.add('bas', env(st2(filt(CBPZ.note(m, 3.0), 'low', 900)), d * BEAT + 0.1, 0.12) * (0.85 if bt == 0 else 0.7), T(sb, bt) + J(0.004), rev=0.12)
        # 가벼운 드럼(밤엔 없음) — A2·A3는 하이햇 스윙 8분·뮤트 킥·여린 스네어, A1·C는 하이햇만, B는 쉼
        if not NIGHT and sb >= 0 and s != 'B':
            full = s in ('A2', 'A3'); lvl = 1.0 if full else 0.42 if s == 'C' else 0.55
            for i in range(8):
                if sb == LAST and i >= 7: continue
                x = filt(filt(HAT[(sb * 8 + i) % len(HAT)][:int(.12 * SR)], 'high', 3500), 'low', 9000)
                mx.add('hat', env(st2(x), 0.07, 0.04) * lvl * ((0.72 if i % 2 else 0.42) + J(0.05)), T(sb, i * .5) + J(0.004), pan=0.28, rev=0.22)
            if full:
                for bt, g in ((0, 1.0), (2.5, 0.7)) + (((1.5, 0.45),) if sb % 2 else ()):
                    mx.add('kick', env(st2(filt(KMU[int(sb + bt * 2) % len(KMU)][:int(.5 * SR)], 'low', 900)), 0.3, 0.12) * g, T(sb, bt) + J(0.004), rev=0.06)
                for bt in (1, 3):
                    L_ = OSN[3]; x = filt(filt(L_[int(sb * 2 + bt) % len(L_)][:int(.5 * SR)], 'high', 110), 'low', 3600)
                    mx.add('rim', env(st2(peak_eq(x, 210, 4.0, 1.0)), 0.32, 0.12) * (0.9 + J(0.05)), T(sb, bt) + 0.01 + J(0.004), pan=0.1, rev=0.4)
        # A3·C: 클라리넷이 3음·7음을 잇는 느린 대선율(C에선 이것이 가장 앞의 노래)
        if s in ('A3', 'C'):
            for c, bt0, span in chords(sb):
                g3 = (CH[c][0] + THIRD[c]) % 12; g7 = (CH[c][0] + (11 if 'maj' in c else 10)) % 12
                m = min([q for q in range(56, 69) if q % 12 in (g3, g7)], key=lambda q: (abs(q - GT.get('p', 62)), q)); GT['p'] = GT[sb, bt0] = m
                mx.add('cla', strn(CLA, m, span * BEAT * 0.97, 0.6 * (1.9 if s == 'C' else 1), 2800, 0.3, 0.5), T(sb, bt0) + 0.04, pan=-0.15, rev=0.5)
        # 비올라 섹션 패드 — 화음이 마디 가운데서 바뀌면 함께 바꾼다 / C에선 조금 앞으로
        if s in ('A2', 'A3', 'B', 'C'):
            for c, bt0, span in chords(sb):
                for k, m in enumerate(q for q in sorted(CH[c][1])[:3] if not (s in ('A3', 'C') and abs(q - GT.get((sb, bt0), 0)) == 1)):   # 클라리넷과 반음이면 비운다
                   
                    mx.add('pad', strn(M.viola, m, span * BEAT, 0.45 * (1.6 if s == 'C' else 1), 2800, 0.8 if span == 4 else .35, 0.8 if span == 4 else .45), T(sb, bt0) + 0.05, pan=(-0.3, 0, 0.3)[k], rev=0.5)
        if sb in (7, 27): rswell(mx, 83, T(sb, 4))                                   # A2·A3 첫 박으로 빨려 드는 역재생 피아노
    land(mx, bars, T, 76, 3 * BEAT)
    for b, bt, m, d in DOTS:
        if b not in bars: continue
        x = env(st2(filt(vib.note(m, 3.0), 'low', 3600)), d * BEAT, 0.5) * (0.42 if bt else .34)
        mx.add('vib', x, T(b, bt) + J(0.004), pan=0.3, rev=0.65); echo(mx, x, T(b, bt), BEAT, 0.35)
    # 선율 — A1 피아노 높은 소개, A2·A3 피아노(긴 음엔 화음음 받침·꼭대기 꾸밈음·점8분 딜레이), A3는 옥타브 위 작게, B 비브라폰(+마림바)
    for b, bt, m, d in MEL:
        if b not in bars: continue
        sec = SEC(b); a = arch(b, bt); dur = d * BEAT; on = float(bt).is_integer(); ch = CH[SONG[b][-1] if bt >= 2 else SONG[b][0]]
        if sec == 'B':   # 긴 음엔 아래 화음음 겹음, 모든 울림은 화음이 바뀌기 전에 댐핑
            cb = (2 if bt < 2 and len(SONG[b]) > 1 else 4) - bt; lim = cb * BEAT - 0.02
            damp = lambda z, hold, rel=0.22: env(st2(z), min(hold, max(0.05, lim - rel)), rel)
            g_ = (0.52 * a * (1.0 if bt % 2 == 0 else 0.86 if on else 0.68) + J(0.02)) * (1.08 if d >= 1.5 else 1.0); rel = 0.28 if d <= .5 else 0.4
            x = filt(vib.note(m, dur + 1.2), 'low', 3800 if NIGHT else 5600) * g_
            mx.add('vib', damp(x, dur, rel) if cb <= d + 0.6 else env(st2(x), dur, rel + .1 * (d > .5)), T(b, bt) + J(0.004), pan=0.15, rev=0.5)
            lo = under(m, ch) if d >= 1 else None
            if lo: mx.add('vib', damp(filt(vib.note(lo, dur + 1.0), 'low', 4400) * g_ * 0.55, dur), T(b, bt) + 0.012 + J(0.003), pan=-0.05, rev=0.5)
            if d <= 0.5: mx.add('vib', env(st2(filt(mar.note(m - 12, 0.9), 'low', 3000) * 0.3 * a), 0.35, 0.3), T(b, bt) + 0.008, pan=-0.12, rev=0.4)
            continue
        vel = (0.42 if d >= 1.5 else 0.35) * a * (1.0 if on else 0.9) * (0.9 if sec == 'A1' else 1.0) + J(0.015)
        x = sp(m, vel, dur + TL(b, bt, .6)); mx.add('pno', x, T(b, bt) + J(0.005), pan=0.1, rev=0.48)
        if sec == 'A1': continue
        if d >= 1: echo(mx, x, T(b, bt), BEAT)
        if d >= 1.5:
            lo = under(m, ch)
            if lo: mx.add('pno', sp(lo, vel * 0.6, dur + TL(b, bt, .4)), T(b, bt) + 0.025, pan=0.05, rev=0.48)
            if m >= 80: mx.add('pno', sp(m - 1, vel * 0.5, 0.12), T(b, bt) - 0.07, pan=0.1, rev=0.48)
        if sec == 'A3': mx.add('pno', sp(m + 12, vel * 0.52, dur + TL(b, bt, .4), 4000), T(b, bt) + 0.012, pan=0.2, rev=0.55)
TARGET = {'pno': 0, 'vib': -4.5, 'lh': -5, 'bas': -5, 'pad': -13, 'cla': -11, 'dly': -14, 'fx': -16, 'hat': -27, 'kick': -20, 'rim': -19}
if __name__ == '__main__': run('main', globals(), -23.2 if NIGHT else -20.2)
