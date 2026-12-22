# FLOAT BGM 공통 틀(2026-12-23: 곡마다 복사돼 있던 악기·잔향·마스터·이음매 코드를 하나로) — 곡 파일은 악보와 lay()만 가진다.
# 마디 번호: 인트로 -4~3(처음 한 번), A1 4~7, A2 12~19, B 20~27, A3 28~35, C 36~43(멜로디가 쉬는 구간). 8~11은 비워 둔 번호.
import os, sys, glob, re, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, resample_poly
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc2 as M
from mc2 import Bank, filt, snote, peak_eq, shelf, SR
R = M.ROOT; V = R + '/vcsl'
NIGHT = os.environ.get('NIGHT') == '1'     # 밤 편곡(타악 없음, 더 어둡고 조용히)
NOTE = {'C': 0, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
def gm_bank(ins):
    b = Bank('/nonexistent', 'x')
    for p in glob.glob(f'{R}/gm/{ins}/*.mp3'):
        m = re.match(r'([A-G]b?)(\d)\.mp3', os.path.basename(p))
        if m: b.files[12 * (int(m.group(2)) + 1) + NOTE[m.group(1)]] = p   # 표준 표기(A3=57)
    return b
def one(p):   # 타악 한 방(모노로 모아 스테레오로)
    x, sr = sf.read(p, dtype='float32', always_2d=True); x = x.mean(1)
    if sr != SR: g = gcd(int(sr), SR); x = resample_poly(x, SR // g, sr // g).astype(np.float32)
    e = np.abs(x); i0 = max(0, int(np.argmax(e > e.max() * 0.05)) - 30)
    return np.repeat(x[i0:, None], 2, 1).astype(np.float32)
def _tailfade(b, ms=0.04):   # 짧게 잘린 샘플이 끝에서 뚝 끊기지 않게
    f = b.note
    def note(m, dur=None):
        x = np.array(f(m, dur), dtype=np.float32); n = min(len(x), int(ms * SR))
        x[-n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None]; return x
    b.note = note; return b
def _autotune(bank, lo=50, hi=100, fl=4096):   # 샘플마다 음높이를 재서 어긋난 만큼만 바로잡음(하프·목관. 피아노는 손대지 않음)
    import librosa
    tab = {}
    for k in bank.files:
        if not lo <= k <= hi: continue
        y = bank.raw(k).mean(axis=1)[int(0.05 * SR):int(1.2 * SR)]
        f0, v, _ = librosa.pyin(y, fmin=librosa.midi_to_hz(k - 6), fmax=librosa.midi_to_hz(k + 6), sr=SR, frame_length=fl, hop_length=1024)
        d = float(librosa.hz_to_midi(np.nanmedian(f0[v])) - k) if v.any() else 0.0
        tab[k] = d if abs(d) <= 0.4 else 0.0
    orig = bank.note
    def note(m, maxlen=None):
        k = bank.near(m); bank.tune = -tab.get(k, 0.0); return orig(m, maxlen)
    bank.note = note; return bank
SN = V + '/Membranophones/Struck Membranophones'; ID = V + '/Idiophones/Struck Idiophones'
hits = lambda pat: [one(p) for p in sorted(glob.glob(pat))]
def _load(name):   # 쓰는 악기만 그때 연다
    if name == 'vib': return _tailfade(Bank(ID + '/Vibraphone/Soft Mallets/*_v2_*.wav', r'Vibes_soft_([A-G]#?\d)_v2'))
    if name == 'mar': return _tailfade(Bank(ID + '/Marimba/*_soft_01.wav', r'Outrigger_([A-G]#?\d)_soft'))
    if name == 'HARP':
        b = Bank(os.environ.get('HARP_DN', R + '/harp_dn') + '/KSHarp_*.wav', r'KSHarp_([A-G]#?\d)_mf\d')   # 잡음 줄인 사본(harp_denoise.py)
        b.files = {k - 12: p for k, p in b.files.items()}; return _tailfade(M.level(_autotune(b), 40, 96))
    if name == 'CLA': return _autotune(Bank(R + '/vsco/Woodwinds/Clarinet/susLong/*_v2_rr1_sum.wav', r'susLong_([A-G]#?\d)_v2_rr1'), 55, 90)
    if name == 'CBPZ': return _tailfade(M.level(_autotune(Bank(R + '/vsco/Strings/Solo Contrabass/Pizz/*_v1_rr1.wav', r'Pizz_([A-G]#?\d)_v1_rr1'), 28, 50, 8192), 28, 50, 1.0, 7, 12), 0.15)
    if name == '_VPZ': return _tailfade(Bank(R + '/vsco/Strings/Viola Section/pizz/*_v1_rr1.wav', r'pizz_([A-G]#?\d)_v1_rr1'))
    if name == '_VPZ2': return _tailfade(Bank(R + '/vsco/Strings/Viola Section/pizz/*_v1_rr2.wav', r'pizz_([A-G]#?\d)_v1_rr2'))
    if name == '_CPZ': return _tailfade(Bank(R + '/vsco/Strings/Cello Section/pizzT/*_v1_RR1.wav', r'pizzT_([A-G]#?[123])_v1_RR1'))
    if name == 'FLT':
        return Bank(R + '/vsco/Woodwinds/Flute/susvib/*_v1_1.wav', r'susvib_([A-G]#?\d)_v1_1')
    if name == 'HORN': return _tailfade(Bank(R + '/vsco/Brass/F Horn/sus/*_v1_1.wav', r'sus_([A-G]#?\d)_v1_1'))
    if name == 'BSN': return _tailfade(Bank(R + '/vsco/Woodwinds/Bassoon/sus/*_v1_1.wav', r'Bassoon_([A-G]#?\d)_v1_1'))
    if name == 'EP': return _tailfade(gm_bank('electric_piano_1'))
    if name == 'GTN': return _tailfade(M.level(gm_bank('acoustic_guitar_nylon'), 40, 76), 0.2)
    if name == 'TPT': return _tailfade(Bank(R + '/vsco/Brass/Trumpet/harmonM-sus/*_v1_rr1.wav', r'harmonM-sus_([A-G]#?\d)_v1_rr1'))
    if name == 'TPT3': return _tailfade(Bank(R + '/vsco/Brass/Trumpet/harmonM-sus/*_v3_rr1.wav', r'harmonM-sus_([A-G]#?\d)_v3_rr1'))
    if name == 'TPTV': return _tailfade(Bank(R + '/vsco/Brass/Trumpet/susvib/*_v1_rr1.wav', r'susvib_([A-G]#?\d)_v1_rr1'))
    if name == 'VLNS': return Bank(R + '/vsco/Strings/Violin Section/susVib/*.wav', r'_([A-G]#?\d)_')
    if name == 'STICK': return hits(SN + '/Snare Drum, Modern 1/Snare2_stick_v1_rr*_Mid.wav')
    if name == 'SNB': return hits(SN + '/Snare Drum, Modern 1/Snare2_HitNS_v2_rr*_Mid.wav')
    if name == 'OSN': return {3: hits(SN + '/Snare Drum, Modern 1/Snare2_HitSN_v3_rr*_Mid.wav')}
    if name == 'HAT': return hits(ID + '/Hi-Hat Cymbal/HiHat_HitC_v1_rr*_Mid.wav')
    if name == 'SHK': return hits(ID + '/Shaker, Small/*Hit*rr*Mid*.wav') or hits(ID + '/Shaker, Large/LShaker_Hit_rr*_Mid.wav')
    if name == 'KMU': return hits(R + '/vsco/Perc/bdrum_muted_pp_*.wav')
    raise KeyError(name)
def use(*names):
    for n in names:
        if n not in globals(): globals()[n] = _load(n)
    return [globals()[n] for n in names]
class _SoftPz:   # 봄 2판: 피치카토가 억세다 → 여린 층 + 줄 튕기는 첫 4ms를 눌러 둥글게 + 2.8kHz 대역 깎고 고역 닫음
    def note(self, m, dur):
        x = np.asarray(use('_VPZ')[0].note(m, dur), dtype=np.float64)
        x = peak_eq(x, 2800, -3, 0.9)   # 봄 3판: 어택을 누르고 고역을 닫으니 공간감이 어색 → 원래 홀 녹음 그대로, 찌르는 대역만 살짝
        return x
VLAPZ = _SoftPz()
# 봄 8판: 소스가 얇다 → 비올라 섹션 두 번째 테이크(rr2)를 9ms 늦게 겹치고, 첼로 섹션 피치카토를 한 옥타브 아래로 받쳐 현악 피치카토 합주처럼
def _onset(y, th=0.5, lead=0.008):   # 봄 11판: 12% 문턱은 첼로 B3처럼 앞에 잡음이 있으면 틀림(최고음 어긋남) → 5ms로 고른 포락선이 50%에 닿는 곳을 8ms 자리에 맞춤
    a = np.abs(y).max(1) if y.ndim > 1 else np.abs(y)
    k = int(.005 * SR); e = np.convolve(a, np.ones(k) / k, 'same')
    i = int(np.argmax(e > th * e.max())) - int(lead * SR)
    if i >= 0: return y[i:]
    return np.concatenate([np.zeros((-i,) + y.shape[1:]), y])
def _pkalign(y, lead=0.006, fade=0.004):
    # 봄 14판: 섹션 샘플은 여러 명이 조금씩 따로 뜯어 큰 덩어리가 늦게 옴 → 각 레이어의 가장 센 지점(첫 0.2초 안, 5ms 평균) 6ms 앞에서 자르고 4ms로 열어
    # 세 레이어의 '뜯는 순간'을 같은 자리에 맞춤(앞에 흩어진 작은 뜯김은 버림)
    a = np.abs(y).max(1); k = int(.005 * SR); e = np.convolve(a, np.ones(k) / k, 'same')
    p = int(np.argmax(e[:int(.2 * SR)])); i = max(0, p - int(lead * SR))
    y = y[i:].copy(); n = int(fade * SR); y[:n] *= np.linspace(0, 1, n)[:, None]
    return y
class _EnsPz:   # 14판: 8판 세 겹(비올라 첫 테이크 + 두 번째 테이크 + 첼로 옥타브 아래)으로 되돌리고 정렬만 새로
    def note(self, m, dur):
        nrm = lambda y: y / (np.abs(y).max() + 1e-9)
        a = nrm(_pkalign(np.asarray(VLAPZ.note(m, dur + 0.4), dtype=np.float64)))
        b = nrm(_pkalign(peak_eq(np.asarray(use('_VPZ2')[0].note(m, dur + 0.4), dtype=np.float64), 2800, -3, 0.9)))
        c = _pkalign(peak_eq(np.asarray(use('_CPZ')[0].note(m - 12, dur + 0.4), dtype=np.float64), 2500, -3, 0.9))
        c = nrm(filt(filt(c, 'high', 120), 'low', 2200))
        n = max(len(a), len(b), len(c))   # 15판: 가장 짧은 레이어 길이로 자르던 것(시♭은 0.24초에서 통째로 끊김) → 짧은 레이어는 뒤를 0으로 채움
        pad = lambda y: np.concatenate([y, np.zeros((n - len(y), 2))]) if len(y) < n else y
        a, b, c = pad(a), pad(b), pad(c)
        # 첼로는 섹션이 20~35ms 뒤에 한 번 더 뜯김(두 번째 덩어리) → 두 레이어의 세기 변화를 첫 테이크(어택 또렷)에 따라가게 눌러 한 번에 뜯은 소리로
        k = int(.005 * SR); ev = lambda y: np.convolve(np.abs(y).max(1), np.ones(k) / k, 'same') + 1e-6
        ea = ev(a)
        for y in (b, c):
            g = np.clip(ea / ev(y), 0.0, 1.2); g = np.convolve(g, np.ones(k) / k, 'same')
            t = np.arange(len(g)) / SR; w = np.clip((t - 0.05) / 0.04, 0, 1)   # 15판: 어택(첫 50ms)만 첫 테이크에 맞추고 90ms 이후는 원래 울림 그대로 — 14판은 첼로 몸통까지 눌러 한 겹이 빠진 듯했음
            y *= (g * (1 - w) + w)[:, None]
        # 레이어끼리 어택에서 위상이 반대면 첫 뜯김이 서로 깎여 뒤쪽이 더 커짐(플램처럼 들림) → 첫 15ms가 가장 세게 합쳐지도록 극성 선택
        w = int(.015 * SR); best = None
        for sb_ in (1, -1):
            for sc_ in (1, -1):
                x = a + 0.55 * sb_ * b + 0.4 * sc_ * c; v = (x[:w] ** 2).sum()
                if best is None or v > best[0]: best = (v, x)
        return best[1]
PZE = _EnsPz()
# ---------- 음 하나 ----------
def st2(x):
    x = np.asarray(x, dtype=np.float32); return x if x.ndim > 1 else np.repeat(x[:, None], 2, 1)
def env(x, dur, rel=0.06, att=0.002):
    t = np.arange(len(x)) / SR
    return x * (np.clip(t / att, 0, 1) * np.clip((dur + rel - t) / rel, 0, 1))[:, None].astype(np.float32)
def hp(m, ring, v):   # 하프(여리게 뜯음)
    v = v * 0.8
    return env(filt(HARP.note(m, ring + 0.8), 'low', 2700 + 3000 * v).astype(np.float32) * v, ring, 0.5)
def sp(m, vel, dur, lp=None, base=3000, night=1900):   # 피아노(업라이트, 음정 그대로) — 펠트처럼 둥글게, 세기 따라 고역이 열림
    return st2(peak_eq(filt(M.pnote(m, vel, dur), 'low', lp or ((night if NIGHT else base) + 4200 * vel), 2), 1500, 2.5, .7)).astype(np.float32)
def strn(bank, m, dur, g, lp, att=0.4, rel=0.6):
    x = snote(bank, m, dur, att=att, rel=rel, swell=0.08)
    return st2(filt(x, 'low', lp)).astype(np.float32) / (np.abs(x).max() + 1e-9) * g
# ---------- 공간: 초기 반사 + 고역이 먼저 사라지는 꼬리(예전엔 평평한 잡음 꼬리라 얕고 뿌옇게 들렸음) ----------
def room_ir(rt=1.35, pre=0.014, seed=4):
    r = np.random.default_rng(seed); n = int((rt * 1.25 + 0.1) * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    nz = r.standard_normal((n, 2))
    for lo, hi, k, g in ((180, 500, 1.12, .8), (500, 1600, 1.0, 1.0), (1600, 3600, .72, .8), (3600, 7500, .42, .5)):   # 대역마다 다른 잔향 시간
        ir += g * filt(filt(nz, 'high', lo), 'low', hi) * np.exp(-6.9 * t / (rt * k))[:, None]
    ir *= np.clip(t / 0.035, 0, 1)[:, None] ** .7
    e = np.sqrt((ir[:int(.2 * SR)] ** 2).mean()); er = np.zeros((n, 2))
    for d, g, p in ((.0067, .9, .55), (.0113, .8, -.6), (.0171, .62, .25), (.0229, .55, -.35), (.0313, .42, .7), (.0397, .36, -.7)):
        er[int(d * SR)] += g * 9 * e * np.array([1 - p, 1 + p])
    ir += filt(er, 'low', 4500); ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0)).mean()
IR = room_ir()
_REVK = {'vib': 1.25, 'mar': 1.25, 'pzm': 1.5, 'bas': 1.15, 'shk': 1.15, 'rim': 1.15}
_add0 = M.Mix.add
M.Mix.add = lambda s, tag, x, t0, g=1.0, pan=0.0, rev=0.3: _add0(s, tag, x, t0, g=g, pan=pan, rev=min(0.9, rev * _REVK.get(tag, 1.0)))
# ---------- 이펙트 ----------
def echo(mx, x, t0, BEAT, g=0.28):   # 점8분 핑퐁 딜레이(왼쪽 → 오른쪽), 되울림은 어둡게
    y = filt(x, 'low', 2800).astype(np.float32)
    mx.add('dly', y * g, t0 + 0.75 * BEAT, pan=-0.6, rev=0.4)
    mx.add('dly', filt(y, 'low', 1900).astype(np.float32) * g * 0.5, t0 + 1.5 * BEAT, pan=0.6, rev=0.45)
def rswell(mx, m, t_end, g=0.5):   # 역재생 스웰 — 피아노 한 음을 잔향째 뒤집어 다음 구간 첫 박으로 빨려 들어가게
    x = M.pnote(m, 0.45, 2.4).mean(1); w = fftconvolve(x, IR[:, 0])[: len(x) + int(1.5 * SR)]
    w = filt(w, 'low', 3000)[::-1]; w = w / (np.abs(w).max() + 1e-9); n = len(w); w = w * np.clip(np.arange(n) / (0.8 * SR), 0, 1)
    mx.add('fx', st2(w) * g, t_end - n / SR, pan=0.0, rev=0.2)
# ---------- 악보 도우미 ----------
OFF = 0.5; IB = 8; LAST = 43; CUT = (8, 9, 10, 11); BODY = [b for b in range(4, LAST + 1) if b not in CUT]; LB = len(BODY)
tb = lambda sb: sb - 4 if sb >= 12 else sb
SEC = lambda sb: 'I' if sb < 4 else 'A1' if sb < 12 else 'A2' if sb < 20 else 'B' if sb < 28 else 'A3' if sb < 36 else 'C'
nextbar = lambda sb: 4 if sb in (3, LAST) else 12 if sb == 7 else sb + 1
def at(b0, seq, sh=0): return [(b0 + b, bt, m + sh, d) for b, bt, m, d in seq]
def song(PA, PI, PA2, PB, PC):   # 곡 마디 → 화음
    S = dict(enumerate(PA[:4] + PI, start=-4)); S.update(enumerate(PA[:4], start=4)); S.update(enumerate(PA2, start=12))
    S.update(enumerate(PB, start=20)); S.update(enumerate(PA, start=28)); S.update(enumerate(PC, start=36)); return S
def swing(SW): return lambda b: np.floor(b) + ((b % 1) / .5 * SW if b % 1 <= .5 else SW + (b % 1 - .5) / .5 * (1 - SW))
def tails(MEL, end=None):   # 다음 선율음이 1~2반음 거리면 울림 꼬리를 짧게(반음이 겹쳐 번지지 않게). end = C 첫 박의 해결음
    L = sorted(MEL, key=lambda e: (tb(e[0]), e[1])); D = {}
    for i, (b, bt, m, d) in enumerate(L):
        nx = L[i + 1][2] if i + 1 < len(L) else None
        if b == 35 and (i + 1 == len(L) or L[i + 1][0] != 35): nx = end
        D[b, bt] = nx is not None and 1 <= abs(nx - m) <= 2
    return lambda b, bt, t: min(t, .1) if D.get((b, bt)) else t
def under(m, chord, lo=9, hi=2):   # 긴 음 아래에 받칠 화음음
    c = {q % 12 for q in [chord[0]] + list(chord[1])}; L = [q for q in range(m - lo, m - hi) if q % 12 in c]; return max(L) if L else None
def land(mx, bars, T, m, dur, vel=.27):   # A3의 열린 끝을 C 첫 박에서 피아노 한 음으로 받아 내려놓는다
    if 36 in bars: mx.add('pno', sp(m, vel, dur, None, 2800, 1800), T(36, 0) + .01, pan=.08, rev=.55)
# ---------- 렌더·마스터·이음매 ----------
def master(mx):
    n = M.N; wet = np.stack([fftconvolve(mx.rev[:, c], IR[:, c])[:n] for c in range(2)], axis=1)
    out = mx.dry + wet * 0.55
    out = filt(filt(out, 'low', 5600 if NIGHT else 9000), 'high', 38, 4)
    out = peak_eq(peak_eq(out, 220, 1.0, 0.8), 380, 1.0, 0.9)                 # 따뜻한 몸통
    out = peak_eq(out, 3300, -2.5, 0.8); out = shelf(out, 5000, -2.5)          # 찌르는 대역만 조금(예전 -4·-4.4dB는 답답했음)
    m = out.mean(1, keepdims=True); return m + (out - m) * 0.9
def run(name, g, lufs):
    """g: 곡 파일의 이름표(BPM, BPB, SW, lay, TARGET). lufs = 본편 음량(예전 게임 파일과 같게)."""
    import pyloudnorm
    from scipy.io import wavfile
    od = sys.argv[1]; BEAT = 60 / g['BPM']; BPB = g['BPB']; sw = swing(g['SW']); lay = g['lay']; TARGET = g['TARGET']; only = os.environ.get('STEMS')
    def render(bars, first, nbars, tail, trim):
        T = lambda sb, bt=0.0: OFF + ((tb(sb) - tb(first)) * BPB + sw(bt)) * BEAT
        M.N = int((OFF + nbars * BPB * BEAT + tail) * SR); mx = M.Mix(trim); lay(mx, bars, T); return master(mx), mx.stem
    M.rng = np.random.default_rng(7); _, st = render(BODY, 4, LB, 3.0, None)
    lv = {k: M.active_db(v) for k, v in st.items()}; trim = {k: 10 ** ((lv['pno'] + TARGET[k] - lv[k]) / 20) for k in lv}
    if only: trim = {k: (v if k in only.split(',') else 0.0) for k, v in trim.items()}
    g.get('GT', {}).clear(); M.rng = np.random.default_rng(7); B, st = render(BODY, 4, LB, 3.0, trim)
    i0 = int(round(OFF * SR)); L = int(round(LB * BPB * BEAT * SR)); preB = B[:i0].copy(); y = B[i0:i0 + L].copy(); tl = B[i0 + L:]
    y[L - i0:] += B[:i0]; B1 = y.copy(); y[:len(tl)] += tl; B = y                                 # 원형으로 접기(첫 바퀴 B1엔 접어 온 꼬리 없음)
    M.rng = np.random.default_rng(3); I, _ = render(list(range(-4, 4)), -4, IB, 2.5, trim)
    IL = int(round(IB * BPB * BEAT * SR)); pre = int(0.45 * SR); Ihead, It = I[pre:i0 + IL].copy(), I[i0 + IL:]
    Ihead[-i0:] += preB; It = It * np.linspace(1, 0, len(It))[:, None] ** 2; B1[:len(It)] += It
    W = 3.2; full = np.concatenate([Ihead, B1, B[:int((W + 1.0) * SR)]])                           # 되풀이 시작점 = 본편 3.2초(꼬리들이 다 사라진 뒤)
    k = 10 ** ((lufs - pyloudnorm.Meter(SR).integrated_loudness(B)) / 20); pk = np.abs(full).max() * k; k *= min(1.0, 0.89 / pk); full *= k; B *= k
    ls = len(Ihead) / SR + W; tag = name + ('_night' if NIGHT else '')
    wavfile.write(f'{od}/{tag}.wav', SR, (full * 32767).astype(np.int16))
    if not only: wavfile.write(f'{od}/{tag}_loop.wav', SR, (B * 32767).astype(np.int16))
    print(tag, 'ls', round(ls, 5), 'le', round(ls + L / SR, 5), 'file', round(len(full) / SR, 2), 'peak', round(min(pk, .89), 2))
