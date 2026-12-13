# FLOAT BGM — 메인 테마 6판: 사용자 미디(ref.mid, E장조 138BPM, I–I–iii–iii/V 4마디 반복, 플럭 당김 리듬, 옥타브 베이스, 플루트 선율)를 FLOAT 편성으로 편곡. 모동숲풍 편성(나일론 기타·어쿠스틱 베이스·비브라폰·마림바·피아노·셰이커)에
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
gtr, bas = gm_bank('acoustic_guitar_steel'), gm_bank('acoustic_bass')   # 기타: 스틸 줄 어쿠스틱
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
import mido, collections
BPM = 138.0; BEAT = 60 / BPM; BPB = 4
IB = 4; LB = 40; OFF = 0.5            # 인트로 4마디 + 본편 40마디(A 16 · B 8 · A' 16)
REF = os.environ.get('REF', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref.mid'))
def load_ref():
    m = mido.MidiFile(REF); tpb = m.ticks_per_beat; t = 0; on = {}; N = collections.defaultdict(list)
    for msg in m.tracks[0]:
        t += msg.time
        if msg.type == 'note_on' and msg.velocity > 0: on[(msg.channel, msg.note)] = t
        elif msg.type in ('note_off', 'note_on') and (msg.channel, msg.note) in on:
            s0 = on.pop((msg.channel, msg.note)); N[msg.channel].append((s0 / tpb, (t - s0) / tpb, msg.note))
    return {k: sorted(v) for k, v in N.items()}
RF = load_ref()                         # 0: 플루트 선율, 1: 베이스(16분 옥타브), 2: 플럭 윗줄, 9: 드럼
def root_at(beat):                      # 원곡 베이스로 그 순간의 화음 근음(음이름)
    b = [n for st, d, n in RF[1] if st <= beat % 64 + 1e-6]
    return (b[-1] if b else 28) % 12
UNDER = {4: [59, 64], 8: [63, 68], 11: [66, 71], 3: [63, 66]}   # 플럭 윗줄 아래에 받칠 두 음(E · G#m · B · D# 지나감)
SEC = lambda sb: 'I' if sb < 4 else 'A1' if sb < 20 else 'B' if sb < 28 else 'A2'
def ref_seq(ch, b0, nbars, sh=0):
    """원곡 채널 ch의 0~nbars마디를 곡 마디 b0부터 놓는다(넘치는 음도 그대로 — 원형 렌더가 접어 준다)."""
    return [(b0 + st // 4, st % 4, n + sh, d) for st, d, n in RF[ch] if st < nbars * 4 + 0.01]
MEL = ref_seq(0, 4, 16) + ref_seq(0, 28, 16)                     # A·A' 선율 = 원곡 선율 그대로
MAR = [(b, bt, m + 12, d) for b, bt, m, d in ref_seq(0, 28, 16)]    # A'는 마림바가 한 옥타브 위에서 작게
# B(8마디): 화음은 그대로, 마림바가 짧은 대선율
CM = [(0, 0, 80, 1.5), (0, 1.5, 78, .5), (0, 2, 76, 2), (1, 0, 75, 1), (1, 1, 76, 1), (1, 2, 78, 2),
      (2, 0, 75, 1.5), (2, 1.5, 73, .5), (2, 2, 71, 2), (3, 0, 73, 1), (3, 1, 75, 1), (3, 2, 78, 2)]
CM2 = CM[:9] + [(3, 0, 73, 1), (3, 1, 75, 1), (3, 2, 71, 1), (3, 3, 70, 1)]
BMAR = [(20 + b, bt, m, d) for b, bt, m, d in CM] + [(24 + b, bt, m, d) for b, bt, m, d in CM2]

def env(x, dur, rel=0.06, att=0.002):
    t = np.arange(len(x)) / SR
    return x * (np.clip(t / att, 0, 1) * np.clip((dur + rel - t) / rel, 0, 1))[:, None].astype(np.float32)

def lay(mx, bars, T):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s)
    for sb in bars:
        s = SEC(sb); rb = (sb - 4) % 4 if sb >= 4 else sb      # 원곡 4마디 반복 안 위치
        # 기타(플럭 리듬) — 원곡 윗줄 + 아래 두 음. 인트로 첫 두 마디는 윗줄만, B는 윗줄만 여리게
        for st, d, n in RF[2]:
            if not (rb * 4 <= st < rb * 4 + 4): continue
            bt = st - rb * 4; r = root_at(rb * 4 + bt + 0.01)
            notes = [n] if (sb < 2 or s == 'B') else UNDER.get(r, []) + [n]
            v = (0.36 if sb < 2 or s == 'B' else 0.42) + J(0.02)
            for j, m in enumerate(notes):
                x = filt(gtr.note(m, .45 * BEAT + 0.3), 'low', 1500 + 1600 * v).astype(np.float32) * v * (0.75 if j < len(notes) - 1 else 1)
                mx.add('gtr', env(x, .45 * BEAT, 0.1), T(sb, bt) + j * 0.006 + J(0.003), pan=-0.25, rev=0.22)
        # 베이스 — 원곡 16분 옥타브를 8분으로 덜어 냄(정박 낮은 근음, 뒷박 옥타브 위). 인트로는 셋째 마디부터. B는 마디 처음 긴 음
        if sb >= 2:
            if s == 'B':
                r = [n for st, d, n in RF[1] if abs(st - rb * 4) < 1e-6][0]
                x = filt(bas.note(r + 12, 3.6 * BEAT + 0.2), 'low', 800).astype(np.float32) * 0.8
                mx.add('bas', env(x, 3.6 * BEAT, 0.1), T(sb, 0), rev=0.08)
            else:
                for st, d, n in RF[1]:
                    if not (rb * 4 <= st < rb * 4 + 4) or (st * 2) % 1: continue    # 8분 칸만
                    bt = st - rb * 4; m = n + 12 if n < 36 else n
                    x = filt(bas.note(m, .42 * BEAT + 0.2), 'low', 900).astype(np.float32) * (0.85 if bt % 1 == 0 else 0.6)
                    mx.add('bas', env(x, .42 * BEAT, 0.05), T(sb, bt) + J(0.003), rev=0.06)
        # 타악 — 셰이커 8분(뒷박에 힘, 원곡 오픈 하이햇 자리), 킥 4분(A에서만 아주 작게)
        if sb >= 2:
            for i in range(8):
                mx.add('shk', SHK[i % len(SHK)][:int(.18 * SR)] * ((1.0 if i % 2 else 0.5) * (0.6 if s == 'B' else 1) + J(0.05)), T(sb, i * .5) + J(0.004), pan=0.35, rev=0.15)
        if s in ('A1', 'A2'):
            for bt in range(4):
                mx.add('kick', filt(KICK[:int(.4 * SR)], 'low', 700).astype(np.float32) * (1.0 if bt % 2 == 0 else 0.75), T(sb, bt), rev=0.04)
    def mel(tag, bank, seq, g, pan, rev, damp, lp):
        for b, bt, m, d in seq:
            if b not in bars and not (b >= 4 + LB and 4 in bars): continue
            dur = d * BEAT
            x = bank.note(m, dur + damp + 0.3)
            vel = (0.62 if float(bt).is_integer() else 0.54) + J(0.02)
            x = filt(x, 'low', lp * (0.45 + 0.6 * vel)).astype(np.float32) * g * vel
            mx.add(tag, env(x, dur, damp), T(b, bt) + J(0.004), pan=pan, rev=rev)
    mel('vib', vib, MEL, 1.0, 0.15, 0.32, 0.5, 5000)
    mel('mar', mar, MAR, 0.35, -0.1, 0.3, 0.25, 4500)
    mel('mar', mar, BMAR, 1.0, -0.1, 0.3, 0.25, 4500)

TARGET = {'vib': 0, 'mar': -2, 'gtr': -4, 'bas': -5, 'kick': -17, 'shk': -23}

def room_ir(rt=1.1, pre=0.012, seed=4):
    r = np.random.default_rng(seed); n = int((rt + 0.2) * SR); t = np.arange(n) / SR
    ir = r.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]
    ir = filt(filt(ir, 'low', 5500), 'high', 250)
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return (ir / np.sqrt((ir ** 2).sum(axis=0)).mean()).astype(np.float32)
IR = room_ir()

def render(bars, first, nbars, tail, trim):
    """bars를 first 마디가 OFF초에 오도록 연주. 길이 = OFF + nbars마디 + tail초. 마스터 전 처리까지(정규화 없음)."""
    T = lambda sb, bt=0.0: OFF + ((sb - first) * BPB + bt) * BEAT
    n = int((OFF + nbars * BPB * BEAT + tail) * SR); M.N = n; globals()['N'] = n
    mx = M.Mix(trim); lay(mx, bars, T)
    wet = np.stack([fftconvolve(mx.rev[:, c], IR[:, c])[:n] for c in range(2)], axis=1)
    out = mx.dry + wet * 0.6
    out = filt(filt(out, 'low', 9000), 'high', 40, 4)
    out = peak_eq(out, 250, -1.5, 0.8)
    out = peak_eq(out, 3500, -4.0, 0.9)
    m = out.mean(1, keepdims=True); out = m + (out - m) * 0.8
    return out, mx.stem

if __name__ == '__main__':
    od = sys.argv[1]
    body = list(range(4, 4 + LB)); intro = list(range(0, 4))
    M.rng = np.random.default_rng(7); _, st = render(body, 4, LB, 3.0, None)
    lv = {k: M.active_db(v) for k, v in st.items()}
    trim = {k: 10 ** ((lv['vib'] + TARGET[k] - lv[k]) / 20) for k in lv}
    M.rng = np.random.default_rng(7); B, st = render(body, 4, LB, 3.0, trim)
    l2 = {k: M.active_db(v) for k, v in st.items()}
    print(' '.join(f'{k}{l2[k] - l2["vib"]:+.1f}' for k in sorted(l2, key=lambda k: -l2[k])))
    i0 = int(round(OFF * SR)); L = int(round(LB * BPB * BEAT * SR))
    y = B[i0:i0 + L].copy(); tl = B[i0 + L:]; y[:len(tl)] += tl; y[L - i0:] += B[:i0]; B = y      # 원형으로 접기
    M.rng = np.random.default_rng(3); I, _ = render(intro, 0, IB, 2.5, trim)
    IL = int(round(IB * BPB * BEAT * SR)); pre = int(0.45 * SR)                                # 앞여유 0.05초만 남김
    Ihead, Itail = I[pre:i0 + IL], I[i0 + IL:]
    fd = np.linspace(1, 0, len(Itail))[:, None] ** 2; Itail = Itail * fd
    B1 = B.copy(); B1[:len(Itail)] += Itail                                                     # 첫 바퀴 앞 2초에만 인트로 꼬리
    W = 2.5                                                                                     # 반복 시작점: 본편 2.5초 지점(인트로 꼬리 뒤)
    full = np.concatenate([Ihead, B1, B[:int((W + 1.0) * SR)]])
    g = 10 ** (-22 / 20) / np.sqrt((B ** 2).mean()); full *= g; B *= g
    pk = np.abs(full).max(); full *= (0.8 / pk if pk > 0.8 else 1.0); B *= (0.8 / pk if pk > 0.8 else 1.0)
    ls = len(Ihead) / SR + W; le = ls + L / SR
    wavfile.write(od + '/float_bgm_main6_game.wav', SR, (full * 32767).astype(np.int16))
    wavfile.write(od + '/float_bgm_main6_loop.wav', SR, (B * 32767).astype(np.int16))
    lis = np.concatenate([Ihead, B1, B, B[:int(6 * SR)]]); t = np.arange(len(lis)) / SR; lis = lis * np.clip((len(lis) / SR - t) / 4, 0, 1)[:, None]
    wavfile.write(od + '/float_bgm_main6_listen.wav', SR, (lis * 32767).astype(np.int16))
    print('intro', round(len(Ihead) / SR, 3), 'ls', round(ls, 4), 'le', round(le, 4), 'file', round(len(full) / SR, 2))
