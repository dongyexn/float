# FLOAT 배경음 — 가을 '트렌치코트' 9판(2026-12-23) — D단조 재즈 보사 76BPM. 하몬 뮤트+열린 트럼펫, 피아노, 로즈, 업라이트 베이스.
# 9판: A3 트럼펫 뒷부분 새로 씀, 멜로디가 쉬는 C 8마디(로즈·베이스·가이드톤 트리오, 마디 끝에 피아노 한마디), 새 방 잔향.
from kit import *
import kit as K
CBPZ, EP, HAT, SHK, KMU, STICK, SNB, TPT, TPT3, TPTV, VLNS = use('CBPZ', 'EP', 'HAT', 'SHK', 'KMU', 'STICK', 'SNB', 'TPT', 'TPT3', 'TPTV', 'VLNS')
BPM = 76.0; BPB = 4; SW = 0.56; BEAT = 60 / BPM
CH = {'Dm9': (38, [53, 57, 60, 64]), 'Gm9': (43, [53, 57, 58, 62]), 'C13': (36, [52, 57, 58, 62]), 'Fmaj9': (41, [52, 55, 57, 60]),
      'Bbmaj7': (46, [53, 57, 58, 62]), 'Em7b5': (40, [55, 58, 62, 64]), 'A7b9': (45, [55, 58, 61, 64])}
FIFTH = {'Dm9': 45, 'Gm9': 38, 'C13': 43, 'Fmaj9': 48, 'Bbmaj7': 41, 'Em7b5': 46, 'A7b9': 40}
THIRD = {'Dm9': 3, 'Gm9': 3, 'C13': 4, 'Fmaj9': 4, 'Bbmaj7': 4, 'Em7b5': 3, 'A7b9': 4}
PA = [['Dm9'], ['Gm9'], ['C13'], ['Fmaj9'], ['Bbmaj7'], ['Em7b5'], ['A7b9'], ['Dm9']]
SONG = song(PA=PA, PI=[['Bbmaj7'], ['Em7b5'], ['A7b9'], ['A7b9']], PA2=PA[:4] + [['Gm9']] + PA[5:],
            PB=[['Gm9'], ['C13'], ['Fmaj9'], ['Bbmaj7'], ['Em7b5'], ['A7b9'], ['Dm9'], ['A7b9']],
            PC=[['Bbmaj7'], ['Gm9'], ['Dm9'], ['Dm9'], ['Bbmaj7'], ['Gm9'], ['Em7b5'], ['A7b9']])
# 주 선율(트럼펫): 점4분·점4분·4분(3-3-2)으로 출렁이는 보사 선율
MA = [(0, 0, 74, 1.5), (0, 1.5, 72, 1), (0, 2.5, 69, 1.5), (1, 0, 70, .5), (1, .5, 69, .5), (1, 1, 67, 1.5), (1, 2.5, 65, 1.5),
      (2, 0, 64, 1.5), (2, 1.5, 67, 1), (2, 2.5, 69, 1), (2, 3.5, 70, .5), (3, 0, 69, 3), (3, 3, 72, .5), (3, 3.5, 74, .5),
      (4, 0, 77, 1.5), (4, 1.5, 74, 1), (4, 2.5, 72, 1.5), (5, 0, 70, .5), (5, .5, 72, .5), (5, 1, 74, 1.5), (5, 2.5, 70, 1.5),
      (6, 0, 73, 1), (6, 1, 76, .5), (6, 1.5, 73, 1), (6, 2.5, 70, 1.5), (7, 0, 69, 2.5), (7, 3, 65, .5), (7, 3.5, 67, .5)]
MA3 = MA[:12] + [(3, 3, 74, .5), (3, 3.5, 76, .5), (4, 0, 77, 1), (4, 1, 81, .5), (4, 1.5, 79, 1), (4, 2.5, 77, 1.5),
      (5, 0, 76, 1.5), (5, 1.5, 74, .5), (5, 2, 70, 2), (6, 0, 73, .5), (6, .5, 76, .5), (6, 1, 79, 1.5), (6, 2.5, 76, 1.5), (7, 0, 77, 1), (7, 1, 76, .5), (7, 1.5, 74, 2.5)]
MB = [(0, .5, 70, .5), (0, 1, 74, 1), (0, 2, 77, 2), (1, 0, 76, 1.5), (1, 1.5, 74, .5), (1, 2, 70, 2), (2, .5, 69, .5), (2, 1, 72, 1), (2, 2, 76, 2), (3, 0, 74, 1.5), (3, 1.5, 72, .5), (3, 2, 69, 2),
      (4, .5, 67, .5), (4, 1, 70, 1), (4, 2, 74, 2), (5, 0, 73, 1.5), (5, 1.5, 70, .5), (5, 2, 76, 2), (6, 0, 77, 1), (6, 1, 76, .5), (6, 1.5, 74, 1), (6, 2.5, 72, 1.5), (7, 0, 73, 2), (7, 2, 76, 1), (7, 3, 79, 1)]
A1 = [(4, 0, 62, .5), (4, .5, 65, .5), (4, 1, 69, 1), (4, 2.5, 72, 1.5), (5, 0, 70, 1), (5, 1, 69, .5), (5, 1.5, 65, 2.5),
      (6, 0, 64, .5), (6, .5, 67, .5), (6, 1, 70, 1), (6, 2.5, 69, 1.5), (7, 0, 72, 1.5), (7, 1.5, 69, .5), (7, 2, 64, 2)]
LEAD = at(12, MA) + at(28, MA3)
SHP = [[(0, .7, 1), (.75, .28, 0), (1.5, 1.0, 1), (2.25, .3, 0), (3, .9, 1), (3.5, .45, 0)],                      # 셰이커 두 마디 무늬: 3-3-2 강세는 길게 쓸고 약음은 짧게 톡
       [(.5, .45, 0), (1, .85, 1), (1.75, .3, 0), (2.5, 1.0, 1), (3.25, .32, 0), (3.75, .55, 0)]]
def vibr(x, start=0.28, ramp=0.45, rate=5.1, cents=17.0, am=0.05):   # 늦게 걸리는 비브라토
    x = np.asarray(x, dtype=np.float64); n = len(x); t = np.arange(n) / SR; dp = np.clip((t - start) / ramp, 0, 1)
    ph = 2 * np.pi * rate * t + 0.3; src = (t - (2 ** (cents / 1200) - 1) / (2 * np.pi * rate) * dp * (1 + np.sin(ph))) * SR
    return np.stack([np.interp(src, np.arange(n), x[:, c]) for c in range(2)], 1) * (1 + am * dp * np.sin(ph + 0.8))[:, None]
def ep(m, vel, dur):   # 로즈풍 일렉 피아노
    x = filt(EP.note(m, dur + 0.8), 'low', (1500 if NIGHT else 2100) + 1700 * vel, 2); x = np.tanh(x * 1.3) / 1.3 * vel
    return env(st2(x), dur, 0.5, 0.006)
GT = {}
def lay(mx, bars, T0):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s); P = lambda m, vel, dur: sp(m, vel, dur, None, 2800, 1850)
    T = lambda sb, bt: T0(sb, bt) + (0.06 * max(0.0, (bt - 1.5) / 2.5) ** 1.5 if sb % 4 == 3 else 0.0)
    arch = lambda sb, bt=0: 0.86 + 0.24 * np.sin(np.pi * (((sb % 8) + bt / 4) / 8))
    for sb in bars:
        s = SEC(sb); c0 = SONG[sb][0]; r0 = CH[c0][0]; nxt = CH[SONG[nextbar(sb)][0]][0]; v = CH[c0][1]; stop = lambda bt: sb == LAST and bt > 2.6
        # 로즈 — 보사 결로 1박·2박 뒷박·3박 뒷박 / 인트로 앞·B는 마디에 한 번 길게 / C는 한 화음을 아래서 위로 흘려 놓음
        for o, d, vv in ([(0, 3.9, 0.34)] if sb < 0 or s == 'B' else [(0, 2.4, .33), (2.5, 1.4, .22)] if s == 'C' else [(0, 1.4, 0.34), (1.5, 0.9, 0.24), (2.5, 1.4, 0.27)]):
            for j, m in enumerate([53, 57, 60, 62] if sb in (4, 26, 35) else v): mx.add('ep', ep(m, vv + J(0.012), d * BEAT), T(sb, o) + j * (0.035 if s == 'C' and o == 0 else 0.008) + J(0.004), pan=0.0 + 0.06 * j, rev=0.42)
        ap = nxt - 1 if (nxt - 1) % 12 != r0 % 12 else nxt + 1
        if sb < 0: notes = [(0, r0, 3.8)]
        elif s == 'B': notes = [(0, r0, 2.5), (2.5, FIFTH[c0], 1.3)]
        elif s == 'A3': notes = [(0, r0, .95), (1, r0 + THIRD[c0], .95), (2, FIFTH[c0], .95), (3, nxt + 1 if (nxt + 1) % 12 != r0 % 12 else nxt - 1, .8)]
        else: notes = [(0, r0, 1.4), (1.5, FIFTH[c0], .5), (2, FIFTH[c0], 1.4), (3.5, ap, .3)]
        for bt, m, d in notes:
            while m > 48: m -= 12
            while m < 31: m += 12
            mx.add('bas', env(st2(filt(CBPZ.note(m, 3.0), 'low', 900)), d * BEAT + 0.1, 0.12) * (0.85 if bt == 0 else 0.7), T(sb, bt) + J(0.004), rev=0.12)
        if not NIGHT and 0 <= sb and s != 'B':   # 보사 그루브(밤엔 없음)
            full = s in ('A2', 'A3'); lvl = 1.0 if full else 0.6
            for i in range(8):
                if sb == LAST and i >= 7: continue
                mx.add('hat', env(st2(filt(filt(HAT[(sb * 8 + i) % len(HAT)][:int(.12 * SR)], 'high', 3500), 'low', 9000)), 0.07, 0.04) * lvl * ((0.75 if i % 2 else 0.42) + J(0.05)), T(sb, i * .5) + J(0.004), pan=0.28, rev=0.22)
            if full or s == 'C':
                for k, (bt, g, lng) in enumerate(SHP[sb % 2]):
                    if stop(bt): continue
                    x = st2(SHK[(sb * 6 + k) % len(SHK)][:int((.24 if lng else .09) * SR)]).copy()
                    if lng: n0 = int(.025 * SR); x[:n0] *= (np.linspace(0, 1, n0) ** 0.7)[:, None].astype(np.float32)
                    mx.add('shk', env(x, (.18 if lng else .06), (.06 if lng else .03)) * (g + J(0.04)) * (1 if full else .7), T(sb, bt) - (0.02 if lng else 0) + J(0.004), pan=-0.3, rev=0.26)
            for bt, g in ((0, 1.0), (1.5, 0.55), (2, 0.85), (3.5, 0.55)):
                if stop(bt): continue
                mx.add('kick', env(st2(filt(KMU[int(sb + bt * 2) % len(KMU)][:int(.5 * SR)], 'low', 900)), 0.3, 0.12) * g * lvl, T(sb, bt) + J(0.004), rev=0.06)
            if full:
                for bt in ((0, 1.5, 3) if sb % 2 == 0 else (1, 2.5)):
                    mx.add('rim', env(st2(filt(STICK[int(sb * 3 + bt * 2) % len(STICK)][:int(.25 * SR)], 'low', 4500)), 0.15, 0.08) * (0.9 + J(0.05)), T(sb, bt) + J(0.004), pan=0.12, rev=0.3)
                for bt in (0.75, 2.25, 3.25):
                    mx.add('gst', env(st2(filt(SNB[int(sb * 2 + bt * 4) % len(SNB)][:int(.15 * SR)], 'low', 3000)), 0.08, 0.05) * (0.8 + J(0.08)), T(sb, bt) + J(0.005), pan=0.1, rev=0.25)
        if s in ('A2', 'A3', 'C'):   # 비올라·첼로 가이드톤 + 비올라 패드
            g3 = (r0 + THIRD[c0]) % 12; g7 = (r0 + (11 if 'maj' in c0 else 10)) % 12
            m = min([q for q in range(55, 68) if q % 12 in (g3, g7)], key=lambda q: (abs(q - GT.get('p', 60)), q)); GT['p'] = m; k_ = 1.2 if s == 'C' else 1
            mx.add('gt', strn(M.viola, m, 3.92 * BEAT, .65 * k_, 2200 if NIGHT else 3000, .35, .5), T(sb, 0) + 0.04, pan=.1, rev=0.48)
            mx.add('gt', strn(M.cello, m - 12, 3.92 * BEAT, .35 * k_, 1900, .4, .5), T(sb, 0) + 0.05, pan=0.001, rev=0.48)
            if s != 'C':
                for k, m in enumerate(sorted(v)[:3]): mx.add('pad', strn(M.viola, m, 4 * BEAT, .45, 2700, .8, .8), T(sb, 0) + 0.05, pan=(-0.3, 0, 0.3)[k], rev=0.5)
        if s in ('B', 'A3'):   # 쌀쌀한 공기 — 높은 바이올린 둘
            for k, m in enumerate(sorted(v)[-2:]): mx.add('str', strn(VLNS, m + 12, 4 * BEAT, .5, 4000 if NIGHT else 5200, 1.0, .9), T(sb, 0) + 0.06, pan=(-0.4, 0.4)[k], rev=0.6)
    for b, bt, m, d in LEAD:   # 트럼펫 — 하몬(차가운 날) + 열린 트럼펫(따뜻한 몸통)
        if b not in bars: continue
        a = arch(b, bt); long_ = d >= 1.5; dur = d * BEAT * (0.96 if d >= 1 else (0.72 if bt % 1 else 0.85)); nz = lambda y: y / (np.abs(y).max() + 1e-9)
        x = nz(K._onset(snote(TPT, m, dur, att=0.06 if long_ else 0.035, rel=0.5 if long_ else 0.3, swell=0.14 if long_ else 0.04)))
        o = nz(filt(K._onset(snote(TPTV, m, dur, att=0.07 if long_ else 0.04, rel=0.5 if long_ else 0.3, swell=0.12 if long_ else 0.04)), 'low', 2400, 2))
        if long_ and a > 1.0: y = nz(snote(TPT3, m, dur, att=0.08, rel=0.5, swell=0.14)); n_ = min(len(x), len(y)); x = x[:n_] + 0.3 * (a - 1.0) * 4 * y[:n_]
        if d >= 1: x = vibr(x, start=0.22 if long_ else 0.3)
        n_ = min(len(x), len(o)); x = peak_eq(filt(0.62 * x[:n_] + 0.55 * o[:n_], 'low', 3200 if NIGHT else 4200, 2), 1200, 1.5, 0.9)
        mx.add('sax', st2(x * a * ((0.92 if float(bt).is_integer() else 0.78) + J(0.03))), T(b, bt) + 0.012 + J(0.006), pan=0.05, rev=0.75)
    TLP = tails(A1 + at(20, MB))
    for seq, base in ((A1, 0.36), (at(20, MB) + [(27, 2.5, 76, .5), (27, 3, 73, .5), (27, 3.5, 70, .5)], 0.38)):   # 피아노 — A1 소개, B 노래
        for b, bt, m, d in seq:
            if b not in bars or (b == 27 and bt in (2, 3) and d == 1): continue
            a = arch(b, bt); vel = (base if d >= 1.5 else base - 0.06) * a * (1.0 if float(bt).is_integer() else 0.9) + J(0.015); dur = d * BEAT + TLP(b, bt, .7)
            mx.add('pno', P(m, vel, dur), T(b, bt) + J(0.005), pan=0.12, rev=0.6)
            if d >= 1.5:
                lo = under(m, CH[SONG[b][0]])
                if lo: mx.add('pno', P(lo, vel * 0.6, dur - .05), T(b, bt) + 0.025, pan=0.05, rev=0.5)
                if m >= 74: mx.add('pno', P(m - 1, vel * 0.5, 0.12), T(b, bt) - 0.07, pan=0.12, rev=0.5)
    for b in bars:   # 마디 끝 피아노 대답(C는 두 마디에 한 번)
        if (SEC(b) in ('A2', 'A3') and b not in (15, 19, 31, 35)) or b in (37, 39, 41):
            for j, m in enumerate([q for k, q in enumerate(CH[SONG[b][0]][1]) if not (k == 1 and SONG[b][0] in ('Gm9', 'C13', 'Bbmaj7'))]): mx.add('pno', P(m + 12, 0.24 * arch(b, 3.5) + J(0.012), (.6 if b < 36 else 1.2) * BEAT), T(b, 3.5 if b < 36 else 1.5) + j * 0.035 + J(0.004), pan=0.15, rev=0.5)
TARGET = {'pno': 0, 'sax': -5.5, 'gt': -8, 'pad': -13, 'shk': -28, 'gst': -26, 'str': -17, 'hat': -27, 'rim': -19, 'kick': -20, 'ep': -5.5, 'bas': -4}
if __name__ == '__main__': run('autumn', globals(), -23.2 if NIGHT else -20.2)
