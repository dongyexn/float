# FLOAT BGM — 메인 테마 '떠 있는 섬'. 모동숲풍 편성(나일론 기타·어쿠스틱 베이스·비브라폰·마림바·피아노·셰이커)에
# 메이플 캐시샵 BGM처럼 질리지 않게: C장조, 곧은 8분(스윙 없음) 120BPM, 단순한 온음계 화음, 곡 내내 같은 결(관악·독주 악기 없음), 중음역 중심.
# 32마디(A A B A) 64초 루프, 원형 렌더. python3 main.py <outdir>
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
mar = Bank(V + '/Idiophones/Struck Idiophones/Marimba/*_soft_01.wav', r'Outrigger_([A-G]#?\d)_soft')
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
BPM = 120.0; BEAT = 60 / BPM; BPB = 4
LB = 32; BARS = LB; OFF = 0.5
def T(bar, beat=0.0): return OFF + (bar * BPB + beat) * BEAT
END = T(BARS) + 6.0; N = int(END * SR); M.N = N

CH = {'C': (36, [52, 55, 60, 64]), 'Em': (40, [55, 59, 62, 64]), 'F': (41, [53, 57, 60, 64]), 'G': (43, [55, 59, 62, 67]),
      'Am': (45, [55, 60, 64, 67]), 'Dm': (38, [53, 57, 60, 62]), 'Gs': (43, [53, 55, 60, 62]), 'A7': (45, [55, 57, 61, 64]),
      'G7': (43, [53, 59, 62, 67])}
FIFTH = {'C': 43, 'Em': 47, 'F': 48, 'G': 38, 'Am': 40, 'Dm': 45, 'Gs': 38, 'A7': 40, 'G7': 38}
PA = [['C'], ['Em'], ['F'], ['G'], ['C'], ['Am'], ['Dm'], ['Gs', 'G']]
PB = [['F'], ['Em'], ['Dm'], ['G'], ['F'], ['Em', 'A7'], ['Dm'], ['G7']]
PROG = PA + PA + PB + PA
MA = [(0, 0, 72, 1), (0, 1, 76, .5), (0, 1.5, 79, 1), (0, 2.5, 76, .5), (0, 3, 74, 1),
      (1, 0, 71, 1), (1, 1, 74, .5), (1, 1.5, 76, 1.5), (1, 3, 79, 1),
      (2, 0, 81, 1.5), (2, 1.5, 79, .5), (2, 2, 77, 1), (2, 3, 76, 1),
      (3, 0, 74, 2), (3, 2.5, 71, .5), (3, 3, 74, 1),
      (4, 0, 72, 1), (4, 1, 76, .5), (4, 1.5, 79, 1), (4, 2.5, 84, .5), (4, 3, 83, 1),
      (5, 0, 81, 1), (5, 1, 79, .5), (5, 1.5, 76, 1), (5, 2.5, 79, .5), (5, 3, 81, 1),
      (6, 0, 77, 1), (6, 1, 76, .5), (6, 1.5, 74, 1), (6, 2.5, 72, .5), (6, 3, 74, 1),
      (7, 0, 72, 1), (7, 1, 74, 2.5), (7, 3.5, 67, .5)]
MB = [(0, 0, 77, .5), (0, .5, 76, .5), (0, 1, 77, 1), (0, 2, 81, 1), (0, 3, 77, 1),
      (1, 0, 76, .5), (1, .5, 74, .5), (1, 1, 76, 1), (1, 2, 79, 1), (1, 3, 76, 1),
      (2, 0, 74, .5), (2, .5, 72, .5), (2, 1, 74, 1), (2, 2, 77, 1), (2, 3, 81, 1),
      (3, 0, 79, 2), (3, 2, 74, 1), (3, 3, 71, 1),
      (4, 0, 77, .5), (4, .5, 76, .5), (4, 1, 77, 1), (4, 2, 81, 1), (4, 3, 77, 1),
      (5, 0, 76, .5), (5, .5, 74, .5), (5, 1, 76, 1), (5, 2, 79, 1), (5, 3, 73, 1),
      (6, 0, 74, 1), (6, 1, 77, 1), (6, 2, 81, 1.5), (6, 3.5, 79, .5),
      (7, 0, 77, 1), (7, 1, 74, 1), (7, 2, 71, 1), (7, 3, 67, 1)]
def at(b0, seq, sh=0): return [(b0 + b, bt, m + sh, d) for b, bt, m, d in seq]
VIB = at(0, MA) + at(8, MA) + at(24, MA)
PNO = at(8, MA, -12)                     # 둘째 A: 피아노가 한 옥타브 아래로 같이
MAR = at(16, MB) + at(24, MA, 12)        # B는 마림바가 선율, 마지막 A는 마림바가 위에서 아주 작게
MARG = {16 + i: 1.0 for i in range(8)}; MARG.update({24 + i: 0.35 for i in range(8)})

def chord_at(b, beat):
    c = PROG[b]; return c[1] if len(c) > 1 and beat >= 2 else c[0]
def env(x, dur, rel=0.06, att=0.002):
    t = np.arange(len(x)) / SR
    return x * (np.clip(t / att, 0, 1) * np.clip((dur + rel - t) / rel, 0, 1))[:, None].astype(np.float32)

def lay(mx):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s)
    for b in range(BARS):
        # 기타: 뒷박마다 짧게 톡(통통 튀는 결), 1박엔 아주 작게 받침
        for bt, d, v in [(0, .35, .3), (.5, .3, .42), (1.5, .3, .4), (2.5, .3, .42), (3.5, .3, .38)]:
            voi = CH[chord_at(b, bt)][1]; st = T(b, bt) + J(0.004); dur = d * BEAT
            for j, m in enumerate(voi):
                x = filt(gtr.note(m, dur + 0.2), 'low', 1400 + 1500 * v).astype(np.float32) * (v * (1 - 0.06 * j) + J(0.015))
                mx.add('gtr', env(x, dur, 0.07), st + j * 0.008, pan=-0.28, rev=0.15)
        # 베이스: 근음·5음 두 박, 짝수 마디 끝엔 다음 근음으로 이어주는 8분 하나
        nxt = CH[PROG[(b + 1) % BARS][0]][0]; c0 = PROG[b][0]; c1 = PROG[b][-1]
        notes = [(0, CH[c0][0], 1.2), (2, CH[c1][0] if len(PROG[b]) > 1 else FIFTH[c0], 1.2)]
        if b % 2: notes.append((3.5, nxt - 1, .4))
        for bt, m, d in notes:
            while m > 48: m -= 12
            while m < 28: m += 12
            st = T(b, bt) + J(0.003); dur = d * BEAT
            x = filt(bas.note(m, dur + 0.2), 'low', 900).astype(np.float32) * (0.85 if bt == 0 else 0.7 if bt == 2 else 0.5)
            mx.add('bas', env(x, dur, 0.06), st, rev=0.06)
        # 타악: 셰이커 8분(곧게), 킥 1·3박 아주 작게
        for i in range(8):
            mx.add('shk', SHK[i % len(SHK)][:int(.18 * SR)] * ((1.0 if i % 2 else 0.6) + J(0.05)), T(b, i * .5) + J(0.004), pan=0.35, rev=0.15)
        for bt in (0, 2):
            mx.add('kick', filt(KICK[:int(.45 * SR)], 'low', 800).astype(np.float32) * (1.0 if bt == 0 else 0.7), T(b, bt), rev=0.04)
    def mel(tag, bank, seq, g, pan, rev, damp, lp, gb=None):
        for b, bt, m, d in seq:
            st = T(b, bt) + J(0.004); dur = d * BEAT
            x = bank.note(m, dur + damp + 0.3)
            vel = (0.62 if float(bt).is_integer() else 0.52) + 0.07 * np.sin(np.pi * ((b % 4) + bt / 4) / 4) + J(0.02)
            x = filt(x, 'low', lp * (0.45 + 0.6 * vel)).astype(np.float32) * g * vel * (gb.get(b, 1.0) if gb else 1.0)
            mx.add(tag, env(x, dur, damp), st, pan=pan, rev=rev)
    mel('vib', vib, VIB, 1.0, 0.15, 0.32, 0.4, 5000)
    mel('mar', mar, MAR, 1.0, -0.1, 0.3, 0.25, 4500, MARG)
    for b, bt, m, d in PNO:
        mx.add('pno', M.pnote(m, 0.4, d * BEAT), T(b, bt) + 0.01 + J(0.004), pan=-0.12, rev=0.28)

TARGET = {'vib': 0, 'mar': -1, 'pno': -7, 'gtr': -5, 'bas': -5, 'kick': -17, 'shk': -24}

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
    wavfile.write(od + '/float_bgm_main.wav', SR, (out * 32767).astype(np.int16))
    print('sec', round(len(out) / SR, 2), 'peak', round(float(np.abs(out).max()), 3))
