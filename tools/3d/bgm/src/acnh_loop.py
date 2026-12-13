# FLOAT BGM — 모동숲 느낌 01. 가벼운 스윙 재즈팝: 나일론 기타 컴핑 · 어쿠스틱 베이스 · 브러시 느낌 드럼 · 비브라폰 선율 · 피아노 · 플루트
# 게임용 루프판: 96BPM, 32마디(A A B A) 끊김 없이 반복. 세기를 낮추고 어둡게, UI 효과음 대역(2.5~5kHz)을 비워 둠.
# 한 바퀴를 0.5초 앞여유를 두고 연주한 뒤, 끝을 넘친 잔향·꼬리를 앞에 되접어 더한다(원형 렌더 — 이음매 없음).
# python3 acnh_loop.py <outdir>
# 샘플: VCSL·VSCO2 CE(CC0), FluidR3_GM 나일론 기타·어쿠스틱 베이스(CC BY 3.0, gleitz/midi-js-soundfonts)
import os, sys, glob, re, numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault('NODRUMS', '1')
import mc2 as M
from mc2 import Bank, filt, snote, peak_eq, SR

R = M.ROOT
V = R + '/vcsl'
NOTE = {'C': 0, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
def gm_bank(ins):
    b = Bank('/nonexistent', 'x')
    for p in glob.glob(f'{R}/gm/{ins}/*.mp3'):
        m = re.match(r'([A-G]b?)(\d)\.mp3', os.path.basename(p))
        b.files[12 * (int(m.group(2)) + 1) + NOTE[m.group(1)]] = p   # 표준 표기(A3=57, 측정 확인)
    return b
gtr, bas = gm_bank('acoustic_guitar_nylon'), gm_bank('acoustic_bass')
vib = Bank(V + '/Idiophones/Struck Idiophones/Vibraphone/Soft Mallets/*_v2_*.wav', r'Vibes_soft_([A-G]#?\d)_v2')
flu = Bank(R + '/vsco/Woodwinds/Flute/susvib/*_v1_*.wav', r'susvib_([A-G]#?\d)_v1')
glk = Bank(V + '/Idiophones/Struck Idiophones/Glockenspiel/glock_medium_*.wav', r'glock_medium_([A-G]#?\d)_')
pno = M.piano
SN = V + '/Membranophones/Struck Membranophones'; ID = V + '/Idiophones/Struck Idiophones'
def one(p):
    import soundfile as sf
    x, sr = sf.read(p, dtype='float32', always_2d=True); x = x.mean(1)
    if sr != SR:
        import librosa; x = librosa.resample(x, orig_sr=sr, target_sr=SR)
    e = np.abs(x); i0 = max(0, int(np.argmax(e > e.max() * 0.05)) - 30)
    return np.repeat(x[i0:, None], 2, 1).astype(np.float32)
KICK = one(SN + '/Bass Drum 2/bassdrum_hit_pp1.wav')
STICK = [one(p) for p in sorted(glob.glob(SN + '/Snare Drum, Modern 1/Snare2_stick_v1_rr*_Mid.wav'))]
HAT = [one(p) for p in sorted(glob.glob(ID + '/Hi-Hat Cymbal/HiHat_HitC_v1_rr*_Mid.wav'))]
SHK = [one(p) for p in sorted(glob.glob(ID + '/Shaker, Small/*Hit*rr*Mid*.wav'))] or [one(p) for p in sorted(glob.glob(ID + '/Shaker, Large/LShaker_Hit_rr*_Mid.wav'))]

# ---------- 곡 ----------
BPM = 96.0; BEAT = 60 / BPM; BPB = 4; SW = 0.62   # 8분음 뒷박을 0.62박에(가벼운 스윙)
def sw(beat):
    w = np.floor(beat); f = beat - w
    return w + (f / 0.5 * SW if f <= 0.5 else SW + (f - 0.5) / 0.5 * (1 - SW))
LB = 32; BARS = LB; OFF = 0.5
def T(bar, beat=0.0):
    x = bar * BPB + sw(beat)
    return OFF + x * BEAT
END = T(BARS) + 6.0; N = int(END * SR); M.N = N

# 화음: 이름 → (베이스 근음, 기타 보이싱)
CH = {'F': (41, [53, 57, 60, 64]), 'Dm': (38, [53, 57, 60, 62]), 'Gm': (43, [53, 58, 62, 65]), 'C7': (36, [52, 55, 58, 60]),
      'A7': (45, [55, 57, 61, 64]), 'G7': (43, [53, 59, 62, 65]), 'Bb': (46, [53, 57, 58, 62]), 'Am': (45, [55, 60, 64, 67]),
      'D7': (38, [54, 57, 60, 62]), 'C7s': (36, [53, 55, 58, 60]), 'F9': (41, [57, 60, 64, 67])}
FIFTH = {'F': 48, 'Dm': 45, 'Gm': 38, 'C7': 43, 'A7': 40, 'G7': 38, 'Bb': 41, 'Am': 40, 'D7': 45, 'C7s': 43, 'F9': 48}
PA = [['F'], ['Dm'], ['Gm'], ['C7'], ['F'], ['A7'], ['Dm', 'G7'], ['Gm', 'C7']]
PB = [['Bb'], ['Am'], ['Gm'], ['C7s', 'C7'], ['Bb'], ['Am', 'D7'], ['Gm'], ['C7']]
PE = PA[:6] + [['Dm', 'G7'], ['Gm', 'C7'], ['F'], ['F9']]       # 마지막 A + 꼬리 두 마디
PROG = PA + PA + PB + PA
assert len(PROG) == BARS
# 선율 (마디, 박, 음, 길이)
MA = [(0, .5, 69, .5), (0, 1, 72, 1), (0, 2, 69, .5), (0, 2.5, 72, 1.5),
      (1, .5, 74, .5), (1, 1, 77, 1), (1, 2, 76, .5), (1, 2.5, 74, 1.5),
      (2, .5, 70, .5), (2, 1, 74, 1), (2, 2, 72, .5), (2, 2.5, 70, .5), (2, 3, 69, 1),
      (3, 0, 67, 1.5), (3, 2, 64, .5), (3, 2.5, 67, .5), (3, 3, 70, 1),
      (4, .5, 69, .5), (4, 1, 72, 1), (4, 2, 69, .5), (4, 2.5, 72, 1.5),
      (5, .5, 73, .5), (5, 1, 76, 1), (5, 2, 73, .5), (5, 2.5, 76, 1), (5, 3.5, 79, .5),
      (6, 0, 77, 1), (6, 1, 74, .5), (6, 1.5, 77, 1), (6, 2.5, 76, .5), (6, 3, 71, 1),
      (7, 0, 72, 1.5), (7, 2, 70, .5), (7, 2.5, 67, .5), (7, 3, 64, 1)]
MB = [(0, 0, 74, 1.5), (0, 1.5, 72, .5), (0, 2, 74, 2),
      (1, 0, 72, 1.5), (1, 1.5, 69, .5), (1, 2, 72, 2),
      (2, 0, 70, 1), (2, 1, 72, 1), (2, 2, 74, 1), (2, 3, 77, 1),
      (3, 0, 77, 2), (3, 2, 76, 2),
      (4, 0, 74, 1.5), (4, 1.5, 72, .5), (4, 2, 74, 1), (4, 3, 77, 1),
      (5, 0, 81, 1.5), (5, 1.5, 79, .5), (5, 2, 78, 2),
      (6, 0, 79, 1), (6, 1, 77, 1), (6, 2, 74, 1), (6, 3, 70, 1),
      (7, 0, 72, 2), (7, 2, 70, .5), (7, 2.5, 67, .5), (7, 3, 64, 1)]
MEND = MA[:26] + [(6, 0, 77, 1), (6, 1, 74, .5), (6, 1.5, 77, 1), (6, 2.5, 76, .5), (6, 3, 74, 1),
                  (7, 0, 72, 1), (7, 1, 70, .5), (7, 1.5, 69, .5), (7, 2, 67, 1), (7, 3, 76, 1), (8, 0, 77, 6)]
INTRO = [(0, 2, 72, .5), (0, 2.5, 76, .5), (0, 3, 79, 1), (1, 2, 77, .5), (1, 2.5, 74, .5), (1, 3, 69, 1),
         (2, 2, 70, .5), (2, 2.5, 74, .5), (2, 3, 77, 1), (3, 1, 76, .5), (3, 1.5, 74, .5), (3, 2, 72, .5), (3, 2.5, 70, .5), (3, 3, 67, 1)]
def at(b0, seq, sh=0): return [(b0 + b, bt, m + sh, d) for b, bt, m, d in seq]
VIB = sum([at(p * LB, MA) + at(p * LB + 8, MA) + at(p * LB + 24, MA) for p in range(1)], [])
PNO = sum([at(p * LB + 8, MA, -12) + at(p * LB + 24, MA, 12) for p in range(1)], [])   # 둘째 A는 한 옥타브 아래, 마지막 A는 위로 아주 작게
FLU = sum([at(p * LB + 16, MB) for p in range(1)], [])
GLK = []

def chord_at(b, beat):
    c = PROG[b]; return c[1] if len(c) > 1 and beat >= 2 else c[0]
def env(x, dur, rel=0.06, att=0.002):
    t = np.arange(len(x)) / SR
    return x * (np.clip(t / att, 0, 1) * np.clip((dur + rel - t) / rel, 0, 1))[:, None].astype(np.float32)

def lay(mx):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s)
    sec = lambda b: [1, 2, 3, 4][(b % LB) // 8]
    for b in range(BARS):
        s = sec(b); tail = False
        # 기타: 1박 길게, 2박 뒷박·3박 뒷박 짧게, 4박 — 가볍게 긁는 컴핑
        pat = [(0, 1.7, .5, 1), (2, 1.2, .42, 1)] + ([(3.5, .45, .3, -1)] if b % 2 else [])
        for bt, d, v, dirn in pat:
            nm = chord_at(b, bt); voi = CH[nm][1]
            st = T(b, bt) + J(); dur = T(b, bt + d) - T(b, bt)
            order = voi if dirn > 0 else voi[::-1]
            for j, m in enumerate(order):
                x = gtr.note(m, dur + 0.2)
                x = filt(x, 'low', 1500 + 1600 * v).astype(np.float32) * (v * (0.85 if dirn < 0 else 1) * (1 - 0.06 * j) + J(0.02))
                mx.add('gtr', env(x, dur, 0.08), st + j * (0.026 if dirn > 0 else 0.014), pan=-0.28, rev=0.18)
        # 베이스: A는 2비트(근음·5음 + 다음 근음으로 반음 접근), B는 4비트 걷기
        nxt = PROG[(b + 1) % BARS][0]
        r0 = CH[PROG[b][0]][0]
        if tail:
            notes = [(0, r0, 3.8)] if b == 36 else [(0, 29, 6)]
        elif s == 3:
            c0 = PROG[b][0]; c1 = PROG[b][-1]
            walk = [CH[c0][0], CH[c0][0] + (7 if c0 == 'C7s' else 3 if c0 in ('Am', 'Gm', 'Dm') else 4), CH[c1][0] if len(PROG[b]) > 1 else FIFTH[c0], CH[nxt][0] - 1]
            notes = [(i, m, .9) for i, m in enumerate(walk)]
        else:
            c1 = PROG[b][-1]
            notes = [(0, r0, 1.8), (2, CH[c1][0] if len(PROG[b]) > 1 else FIFTH[PROG[b][0]], 1.0), (3, CH[nxt][0] + (1 if b % 2 else -1), .8)]
            if s == 0: notes = [(0, r0, 1.8), (2, FIFTH[PROG[b][0]], 1.8)]
        for bt, m, d in notes:
            while m > 48: m -= 12
            while m < 28: m += 12
            st = T(b, bt) + J(0.004); dur = T(b, bt + d) - T(b, bt)
            x = filt(bas.note(m, dur + 0.2), 'low', 900).astype(np.float32) * (0.85 if bt == 0 else 0.65)
            mx.add('bas', env(x, dur, 0.07), st, pan=0.0, rev=0.08)
        # 드럼: 하이햇 스윙 8분, 2·4박 스틱(림), 1·3박 아주 작은 킥, B엔 셰이커
        if not tail:
            for i in range(8):
                bt = i * 0.5; v = (0.45 if i % 2 else 0.7)
                mx.add('hat', filt(filt(HAT[(b * 8 + i) % len(HAT)][:int(.12 * SR)], 'high', 3000), 'low', 7000).astype(np.float32) * (v + J(0.05)), T(b, bt) + J(0.004), pan=0.3, rev=0.15)
            if s > 0:
                for bt in (0,):
                    mx.add('kick', filt(KICK[:int(.5 * SR)], 'low', 900).astype(np.float32) * (1.0 if bt == 0 else 0.75), T(b, bt), rev=0.05)
            if s == 3:
                for i in range(8):
                    mx.add('shk', SHK[i % len(SHK)][:int(.2 * SR)] * (0.7 if i % 2 else 1.0), T(b, i * .5) + J(0.005), pan=-0.4, rev=0.2)
        elif b == 36:
            mx.add('kick', filt(KICK[:int(.6 * SR)], 'low', 900).astype(np.float32), T(b))
    def mel(tag, bank, seq, g, pan, rev, damp, lp):
        for b, bt, m, d in seq:
            st = T(b, bt) + J(0.005); dur = T(b, bt + d) - T(b, bt)
            x = bank.note(m, dur + damp + 0.3)
            vel = (0.62 if float(bt).is_integer() else 0.52) + 0.08 * np.sin(np.pi * ((b % 4) + bt / 4) / 4) + J(0.02)   # 4마디 단위로 살짝 부풀었다 가라앉음
            x = filt(x, 'low', lp * (0.45 + 0.6 * vel)).astype(np.float32) * g * vel
            mx.add(tag, env(x, dur, damp), st, pan=pan, rev=rev)
    mel('vib', vib, VIB, 1.0, 0.15, 0.35, 0.5, 5000)
    for b, bt, m, d in PNO:
        st = T(b, bt) + 0.012 + J(0.005); dur = T(b, bt + d) - T(b, bt)
        mx.add('pno', M.pnote(m, 0.32 if m > 70 else 0.42, dur) * (0.5 if m > 70 else 1), st, pan=-0.12, rev=0.3)
    for b, bt, m, d in FLU:
        st = T(b, bt) + 0.02; dur = T(b, bt + d) - T(b, bt) - 0.03
        x = snote(flu, m, dur, att=0.09, rel=0.25, swell=0.04)
        mx.add('flu', peak_eq(filt(x, 'low', 4500), 2500, -3.0, 1.0) * 0.8, st, pan=0.22, rev=0.35)

TARGET = {'vib': 0, 'flu': -1.5, 'pno': -7, 'gtr': -4, 'bas': -5, 'hat': -26, 'kick': -16, 'shk': -26}

def room_ir(rt=1.1, pre=0.012, seed=4):
    r = np.random.default_rng(seed); n = int((rt + 0.2) * SR); t = np.arange(n) / SR
    ir = r.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]
    ir = filt(filt(ir, 'low', 5500), 'high', 250)
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return (ir / np.sqrt((ir ** 2).sum(axis=0)).mean()).astype(np.float32)

def master(mx):
    ir = room_ir()
    wet = np.stack([fftconvolve(mx.rev[:, c], ir[:, c])[:N] for c in range(2)], axis=1)
    out = mx.dry + wet * 0.6
    out = filt(filt(out, 'low', 9000), 'high', 40, 4)
    out = peak_eq(out, 250, -1.5, 0.8)          # 저중역 탁함 살짝 덜기
    out = peak_eq(out, 3500, -4.0, 0.9)         # UI·발소리가 사는 대역을 비워 둠
    i0 = int(round(OFF * SR)); L = int(round(LB * BPB * BEAT * SR))
    y = out[i0:i0 + L].copy(); tl = out[i0 + L:]; y[:len(tl)] += tl; y[L - i0:] += out[:i0]   # 원형으로 접기
    out = y
    m = out.mean(1, keepdims=True); out = m + (out - m) * 0.8   # 폭 살짝 좁게(배경으로)
    out *= 10 ** (-22 / 20) / np.sqrt((out ** 2).mean())
    pk = np.abs(out).max(); return out * (0.8 / pk if pk > 0.8 else 1.0)

if __name__ == '__main__':
    od = sys.argv[1]
    if len(sys.argv) > 2:   # 음높이 확인
        import librosa
        for nm, bk in [('gtr', gtr), ('bas', bas), ('vib', vib), ('flu', flu), ('glk', glk)]:
            out = []
            for k in sorted(bk.files)[::max(1, len(bk.files) // 5)]:
                y = bk.raw(k).mean(1)[int(.05 * SR):int(1.0 * SR)]
                f0, v, _ = librosa.pyin(y, fmin=30, fmax=4000, sr=SR, frame_length=4096)
                out.append(f'{k}:{float(librosa.hz_to_midi(np.nanmedian(f0[v]))) if v.any() else 0:.1f}')
            print(nm, ' '.join(out))
        sys.exit()
    M.rng = np.random.default_rng(7); m0 = M.Mix(); lay(m0)
    lv = {k: M.active_db(v) for k, v in m0.stem.items()}; del m0
    trim = {k: 10 ** ((lv['vib'] + TARGET[k] - lv[k]) / 20) for k in lv}
    M.rng = np.random.default_rng(7); mx = M.Mix(trim); lay(mx)
    l2 = {k: M.active_db(v) for k, v in mx.stem.items()}
    print(' '.join(f'{k}{l2[k] - l2["vib"]:+.1f}' for k in sorted(l2, key=lambda k: -l2[k])))
    out = master(mx)
    wavfile.write(od + '/float_bgm_acnh1_loop.wav', SR, (out * 32767).astype(np.int16))
    print('sec', round(len(out) / SR, 2), 'peak', round(float(np.abs(out).max()), 3))
