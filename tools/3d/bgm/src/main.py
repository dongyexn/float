# FLOAT BGM — 메인 테마 '떠 있는 섬' 26판(인트로 잔향 앞 네 마디만·짧고 적게, 리코더+클라리넷 두께·-3dB, 기타 -0.3dB / 25판: A1 네 마디로, 마지막 A 리드는 테너 리코더 은은하게 / 24판: A1 후반 A2로 잇기, 리드 사인파·-4dB·잔향↑ / 23판: 인트로 비브라폰 -0.5dB, A1 마림바 새 선율, A3 긴 리드 / 22판: 인트로=주 선율, A1=다른 선율 / 21판: 주 선율은 A2·A3만, 인트로 전용 선율·A1 받침, 인트로 전체 잔향, A2 끝 흔들기 뺌 / 20판: 인트로 윗선율 여린 비브라폰, 열린 하이햇 짧게·-0.5dB, A2 화음 변주 / 19판: 인트로 윗선율 하프, 기타 -0.5dB, 하이햇 3곳 / 18판: 인트로 윗선율 여리게, 인트로→본편 틱 고침 / 17판: 피아노 음정 그대로, 피아노 짧게·잔향 적게 / 16판: 건반 → 로우파이 피아노, A2 기타 14판으로 되돌림 / 15판: 스윙 0.59, 피아노→FM 전자피아노, 셰이커 A2부터, A2 우쿨렐레식, 꾸밈음·스타카토, NIGHT=1 밤 편곡 / 인트로 앞 네 마디 피아노 화음+주 선율, 셰이커 A1부터·잔향, 기타 세기 사람처럼 / 인트로 8마디, 로우파이 클랩, 피아노 +0.5·기타 -0.5dB, 온화한 EQ / 기타 -2dB·여운↑, 낮은 스네어 역할 림샷, 구간 넘김 필·마림바 대답 / 기타는 A2부터·A1은 피아노, A2·A3 로우파이 림샷, B 셰이커 쉼, 셰이커 -2dB / 인트로는 피아노+마림바 전용 선율, A3 위 음 반짝 뺌 / B 마디당 한 번 스트럼·긴 여운, 원곡 동기를 3도 올려 화음음에 앉힘 / 7판 다듬기 — B 4분 스트럼, A3 8분, 기타 잔향·여운↑ 음량↓, A의 E 화음을 add9로): 사용자 미디를 각색(E장조, 100BPM, 미디 동기·플럭 리듬을 살려 화음·선율을 넓힘). 모동숲풍 편성(나일론 기타·어쿠스틱 베이스·비브라폰·마림바·피아노·셰이커)에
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
SNB = [one(p) for p in sorted(glob.glob(SN + '/Snare Drum, Modern 1/Snare2_HitNS_v2_rr*_Mid.wav'))] or STICK   # 줄 푼 스네어(몸통)
CLAP = [one(ID + f'/Claps/SoloClap_vl{k}.wav') for k in (2, 3)]
HAT = [one(p) for p in sorted(glob.glob(ID + '/Hi-Hat Cymbal/HiHat_HitC_v1_rr*_Mid.wav'))]
HATO = [one(p) for p in sorted(glob.glob(ID + '/Hi-Hat Cymbal/HiHat_HitO_rr*_Mid.wav'))]       # 19판: 열린 하이햇
HATP = [one(p) for p in sorted(glob.glob(ID + '/Hi-Hat Cymbal/HiHat_Close_rr*_Mid.wav'))]      # 19판: 페달 하이햇
HARP = Bank(V + '/Chordophones/Composite Chordophones/Concert Harp/KSHarp_*.wav', r'KSHarp_([A-G]#?\d)_mf\d')
HARP.files = {k - 12: p for k, p in HARP.files.items()}          # 하프 폴더만 표준 옥타브 표기
def _autotune(bank, lo=50, hi=100):
    import librosa
    tab = {}
    for k in bank.files:
        if not lo <= k <= hi: continue
        y = bank.raw(k).mean(axis=1)[int(0.05 * SR):int(1.2 * SR)]
        f0, v, _ = librosa.pyin(y, fmin=librosa.midi_to_hz(k - 6), fmax=librosa.midi_to_hz(k + 6), sr=SR, frame_length=4096)
        d = float(librosa.hz_to_midi(np.nanmedian(f0[v])) - k) if v.any() else 0.0
        tab[k] = d if abs(d) <= 0.4 else 0.0
    orig = bank.note
    def note(m, maxlen=None, _o=orig, _b=bank):
        k = min(_b.files, key=lambda q: (abs(q - m), q)); _b.tune = -tab.get(k, 0.0); return _o(m, maxlen)
    bank.note = note; return tab
HARPT = _autotune(HARP)
REC = Bank(V + '/Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/Sustain/*.wav', r'TenRecorder_Sus_([A-G]#?\d)_rr1')
RECT = _autotune(REC, 55, 90)
CLA = Bank(R + '/vsco/Woodwinds/Clarinet/susLong/*_v2_rr1_sum.wav', r'susLong_([A-G]#?\d)_v2_rr1')   # 26판: 리코더 밑에 클라리넷을 같은 음으로 겹쳐 두께
CLAT = _autotune(CLA, 55, 90)
SHK = [one(p) for p in sorted(glob.glob(ID + '/Shaker, Small/*Hit*rr*Mid*.wav'))] or [one(p) for p in sorted(glob.glob(ID + '/Shaker, Large/LShaker_Hit_rr*_Mid.wav'))]




NIGHT = os.environ.get('NIGHT') == '1'     # 15판: 밤 편곡(타악 없음, 더 어둡고 조용히)
def _ep_bank():
    b = Bank(V + '/Electrophones/TX81Z/FM Piano/*_vl1.wav', r'FMPiano_([A-G]#?\d)_vl1')
    b.files = {k - 12: p for k, p in b.files.items()}          # 이 폴더만 표준 옥타브 표기
    return b
EPB = _ep_bank()
_LR = np.random.default_rng(21)
def epn(m, vel, dur):
    """16판: 로우파이 피아노 — 업라이트 피아노를 펠트처럼 둥근 고역(1.1~2.6kHz),
    샘플레이트 낮춘 듯한 거칠기, 얕은 포화, 얕은 포화로."""
    x = M.piano.note(m, dur + 0.8)                     # 17판: 음정은 건드리지 않음(어긋남·흔들림 뺌)
    fc = 1100 + 1500 * vel
    x = filt(filt(x, 'low', fc, 4), 'high', 110).astype(np.float32)
    x = np.repeat(x[::2], 2, axis=0)[:len(x)]                                   # 22kHz처럼 거칠게
    t = np.arange(len(x)) / SR
    x = np.tanh(x * 1.6 * vel ** 1.2 / (np.abs(x).max() + 1e-9) * 1.2) * 0.6 * vel ** 1.2
    return (x * (np.clip(t / 0.006, 0, 1) * np.clip((dur + 0.25 - t) / 0.25, 0, 1))[:, None]).astype(np.float32)
SW = 0.59                                    # 15판: 가벼운 스윙(8분 뒷박을 0.59박에)
def sw(beat):
    w = np.floor(beat); f = beat - w
    return w + (f / 0.5 * SW if f <= 0.5 else SW + (f - 0.5) / 0.5 * (1 - SW))
# ---------- 곡 ----------
BPM = 100.0; BEAT = 60 / BPM; BPB = 4
IB = 8; LB = 28; OFF = 0.5             # 인트로 8마디(곡 마디 -4~3, 처음 한 번만) + 본편 28마디(반복). 25판: A1 뒤 네 마디(8~11) 뺌
CUT = (8, 9, 10, 11)
tb = lambda sb: sb - 4 if sb >= 12 else sb   # 뺀 마디만큼 뒤 마디를 당겨 놓는 시간축 마디 번호
CH = {'G#7': (44, [56, 60, 63, 66]), 'E9': (40, [56, 59, 64, 66]), 'E7': (40, [56, 59, 63, 64]), 'G#m7': (44, [56, 59, 63, 66]), 'A7': (45, [56, 57, 61, 64]), 'B': (47, [54, 59, 63, 66]),
      'Bs': (47, [54, 59, 64, 66]), 'C#m7': (37, [56, 59, 61, 64]), 'F#m7': (42, [57, 61, 64, 66]), 'B7': (47, [57, 59, 63, 66])}
FIFTH = {'G#7': 39, 'E9': 47, 'E7': 47, 'G#m7': 39, 'A7': 40, 'B': 42, 'Bs': 42, 'C#m7': 44, 'F#m7': 37, 'B7': 42}
THIRD = {'G#7': 4, 'E9': 4, 'E7': 4, 'G#m7': 3, 'A7': 4, 'B': 4, 'Bs': 5, 'C#m7': 3, 'F#m7': 3, 'B7': 4}
PI = [['E9'], ['G#m7'], ['A7'], ['Bs', 'B']]
PA = [['E9'], ['G#m7'], ['A7'], ['B'], ['E9'], ['G#m7'], ['C#m7'], ['B']]          # 미디의 I–iii–V를 I–iii–IV–V로 넓힘
PB = [['A7'], ['B'], ['G#m7'], ['C#m7'], ['F#m7'], ['B7'], ['E7'], ['B']]    # B: IV–V–iii–vi–ii–V7–I
PA2 = [['E9'], ['G#m7'], ['F#m7'], ['B'], ['E9'], ['G#7'], ['C#m7'], ['B']]   # A2만 화음 변주(IV→ii, iii→III7로 vi 끌어당김). 21판: 끝 마디 흔들기는 뺌
SONG = dict(enumerate(PI + PI + PA + PA2 + PB + PA, start=-4))   # 곡 마디 -4~35
# 선율(마디, 박, 음, 길이) — 2마디 묻고 2마디 답하는 같은 리듬 되풀이(외우기 쉽게)
# 선율: 미디 동기(B 못갖춘 → F# 도약 → E·D# 내려옴 → C#·D#)를 머리에 두고 나머지는 새로 씀
MA = [(0, 0, 80, 1), (0, 1, 78, .5), (0, 1.5, 76, 1.5), (0, 3, 75, .5), (0, 3.5, 76, .5),
      (1, 0, 75, 2), (1, 2, 78, .5), (1, 2.5, 80, .5), (1, 3, 78, 1),
      (2, 0, 76, 1.5), (2, 1.5, 73, .5), (2, 2, 76, 1), (2, 3, 81, 1),
      (3, 0, 78, 2), (3, 2, 75, 1), (3, 3, 71, 1),
      (4, 0, 80, 1), (4, 1, 78, .5), (4, 1.5, 76, 1.5), (4, 3, 75, .5), (4, 3.5, 73, .5),
      (5, 0, 75, 1), (5, 1, 78, 1), (5, 2, 80, 2),
      (6, 0, 80, 1), (6, 1, 78, .5), (6, 1.5, 76, 1), (6, 2.5, 75, .5), (6, 3, 73, 1),
      (7, 0, 75, 1.5), (7, 1.5, 73, .5), (7, 2, 71, 2)]
MB = [(0, 0, 76, 1.5), (0, 1.5, 73, .5), (0, 2, 80, 2),
      (1, 0, 78, 1.5), (1, 1.5, 75, .5), (1, 2, 78, 2),
      (2, 0, 75, 1.5), (2, 1.5, 71, .5), (2, 2, 78, 2),
      (3, 0, 76, 2), (3, 2, 73, 1), (3, 3, 71, 1),
      (4, 0, 73, 1.5), (4, 1.5, 76, .5), (4, 2, 81, 2),
      (5, 0, 78, 1), (5, 1, 75, 1), (5, 2, 81, 1), (5, 3, 78, 1),
      (6, 0, 80, 1.5), (6, 1.5, 78, .5), (6, 2, 76, 1), (6, 3, 75, 1),
      (7, 0, 78, 1), (7, 1, 73, 1), (7, 2, 75, 1), (7, 3, 71, 1)]
# 15판: 선율 장난기 — 몇 음은 짧게 끊고(쉼표), 몇 음엔 반음 아래 꾸밈음
STAC = {(1, 2), (1, 2.5), (5, 1), (6, 1)}                       # A 선율 안 (마디, 박): 반 길이로 끊음
MA = [(b, bt, m, d * 0.55 if (b, bt) in STAC else d) for b, bt, m, d in MA]
GR_A = [(0, 0, 80), (2, 3, 81), (4, 0, 80), (5, 2, 80)]          # 꾸밈음 붙일 음
def at(b0, seq, sh=0): return [(b0 + b, bt, m + sh, d) for b, bt, m, d in seq]
TEASE = [(0, 1, 76, 1), (0, 2, 78, 1), (0, 3, 80, 1), (1, 0, 78, 2), (1, 2, 75, 2),
         (2, 1, 76, 1), (2, 2, 80, 1), (2, 3, 81, 1), (3, 0, 76, 1.5), (3, 1.5, 78, .5), (3, 2, 75, 1), (3, 3, 71, 1)]   # 인트로 전용 선율(마림바)                                          # 인트로 끝: 미디처럼 B 하나로 넘김                       # 인트로 끝: 주제로 들어가는 두 음만
# 22판: 인트로 앞 네 마디는 주 선율(A 앞 네 마디), A1은 주 선율과 다른 선율(8분 두 개로 뛰어올라 점4분에 앉는 리듬, 낮은 데서 올라가는 모양)
ITOP = [(b - 4, bt, m, d) for b, bt, m, d in MA if b < 4]
# 23판: A1은 마림바(인트로 뒤 네 마디에서 이어서)가 노래하듯 차례로 오르내리는 선율 — 주 선율(높은 데서 점음표로 내려옴)과 반대로 4분음 위주 계단
A1CM = [(4, 0, 76, 1), (4, 1, 78, 1), (4, 2, 80, 1.5), (4, 3.5, 78, .5),
        (5, 0, 75, 3), (5, 3, 71, 1),
        (6, 0, 73, 1), (6, 1, 76, 1), (6, 2, 80, 1), (6, 3, 81, 1),
        (7, 0, 78, 2), (7, 2, 75, 1), (7, 3, 76, .5), (7, 3.5, 78, .5),   # 25판: A1이 네 마디라 여기서 E-F#로 A2 첫 G#에 넘김
        (8, 0, 80, 1.5), (8, 1.5, 78, .5), (8, 2, 76, 1), (8, 3, 78, 1),       # 24판: 후반은 G#로 차오르며 A2로 넘김
        (9, 0, 75, 1), (9, 1, 78, 1), (9, 2, 80, 2),
        (10, 0, 76, 1.5), (10, 1.5, 78, .5), (10, 2, 80, 2),
        (11, 0, 78, 1.5), (11, 1.5, 75, .5), (11, 2, 71, 1), (11, 3, 76, .5), (11, 3.5, 78, .5)]   # 끝 E-F#이 A2 첫 G#로 이어짐
VIB = at(12, MA)
LEAD = at(28, MA)                                              # 23판: 마지막 A(1분 17초~)는 비브라폰 대신 부드러운 긴 리드
GRACE = [(b0 + b, bt, m, .1) for b0 in (-4, 12) for b, bt, m in GR_A if b0 + b < 0 or b0 > 0]
PNO = at(12, MA, -12)
MAR = TEASE + at(20, MB) + at(28, MA, 12) + [(15, 3.5, 78, .5), (19, 2.5, 75, .5), (19, 3, 78, .5), (19, 3.5, 80, .5)]   # A2 끝·중간 마림바 대답(선율이 길게 머무는 자리)
MARG = {28 + i: 0.35 for i in range(8)}
FILL = [(27, 2.5, 83, .5), (27, 3, 80, .5), (27, 3.5, 78, .5)]  # B 끝 마림바 짧은 넘김
SEC = lambda sb: 'I' if sb < 4 else ['A1', 'A2', 'B', 'A3'][(sb - 4) // 8]

def chord_at(sb, beat):
    c = SONG[sb]; return c[1] if len(c) > 1 and beat >= 2 else c[0]
def env(x, dur, rel=0.06, att=0.002):
    t = np.arange(len(x)) / SR
    return x * (np.clip(t / att, 0, 1) * np.clip((dur + rel - t) / rel, 0, 1))[:, None].astype(np.float32)

ARP8 = [0, 1, 2, 3, 2, 1, 2, 3]                                 # 5판: 보통 빠르기(8분) 올라갔다 내려오기
ARP16 = [0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 2, 1]        # 빠른 분산화음(16분)
def snare(sb, bt):
    a = CLAP[int(sb * 2 + bt) % len(CLAP)][:int(.3 * SR)].mean(1); b = SNB[int(sb + bt) % len(SNB)][:int(.35 * SR)].mean(1)
    a = np.interp(np.arange(0, len(a), 0.85), np.arange(len(a)), a)         # 13판: 박수(약 3반음 낮게) + 줄 푼 스네어 몸통 = 로우파이 클랩
    n = max(len(a), len(b)); x = np.zeros(n); x[:len(a)] += a / (np.abs(a).max() + 1e-9); x[:len(b)] += 0.8 * filt(b, 'low', 1800) / (np.abs(b).max() + 1e-9)
    x = np.repeat(x[::3], 3)[:n]                                              # 샘플레이트 낮춘 듯 거칠게
    x = np.tanh(filt(filt(x, 'low', 2200), 'high', 160) * 1.8) / 1.8
    t = np.arange(n) / SR; return (x * np.clip((0.28 - t) / 0.12, 0, 1))
def lead(m, dur, vel):
    """24판 리드: 사인파(+옥타브 위 사인 아주 조금) — 맑고 귀여운 소리. 0.15초 뒤부터 6Hz ±8센트 떨림, 어택 15ms, 릴리즈 0.3초."""
    rel = 0.3; n = int((dur + rel) * SR); t = np.arange(n) / SR; f = 440 * 2 ** ((m - 69) / 12)
    vib_ = 1 + (2 ** (0.08 / 12) - 1) * np.sin(2 * np.pi * 6.0 * t) * np.clip((t - 0.15) / 0.2, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib_) / SR
    x = np.sin(ph) + 0.12 * np.sin(2 * ph)
    env_ = np.clip(t / 0.015, 0, 1) * np.exp(-0.6 * t) * np.clip((dur + rel - t) / rel, 0, 1) ** 1.5
    x = x * env_ * vel / 1.12
    return np.stack([x, x], 1).astype(np.float32)
def gv(sb, bt, base, rng):
    """기타 세기: 박 강약(1박 > 3박 > 2·4박 > 뒷박) + 4마디 단위로 부풀었다 가라앉음 + 손 떨림."""
    acc = 0.06 if bt % 4 == 0 else 0.03 if bt % 4 == 2 else 0.0 if bt % 1 == 0 else -0.03
    return max(0.12, base + acc + 0.05 * np.sin(np.pi * (((sb - 4) % 4) * 4 + bt) / 16) + rng.normal(0, 0.035))
def lay(mx, bars, T):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s)
    for sb in bars:
        s = SEC(sb); nb = 4 if sb == 3 else sb + 1
        if nb >= 36: nb = 4
        # 기타 — A: 뜯는 분산화음(울림 남김), B: 1·2.5·4박 부드러운 스트럼(3-3-2), 인트로 앞 두 마디는 반 박자씩 성기게
        if s == 'B':
            for bt, d, v in [(0, 3.9, gv(sb, 0, .32, rng))]:   # B: 마디에 한 번 천천히 쓸고 길게 울림(쉬어 가기)
                if sb == 27 and bt == 3: continue                      # B 끝 한 박 비움(넘김 자리)
                voi = CH[chord_at(sb, bt)][1]; st = T(sb, bt) + J(0.004); dur = d * BEAT
                for j, m in enumerate(voi):
                    x = filt(gtr.note(m, dur + 1.4), 'low', 1300 + 1400 * v).astype(np.float32) * (v * (1 - 0.07 * j) * (1 + rng.normal(0, 0.08)))
                    mx.add('gtr', env(x, dur, 1.3), st + j * 0.04, pan=-0.25, rev=0.34)
        elif s == 'A2':
            # A2: 미디 플럭의 당김 리듬(3-3-3-3-2-2 16분)을 가운데·위 두 음으로, 1박엔 아래 음 울림
            for k, bt in enumerate((0, .75, 1.5, 2.25, 3, 3.5)):
                voi = CH[chord_at(sb, bt)][1]; v = gv(sb, bt, 0.33, rng)
                hits = ([voi[0]] if k == 0 else []) + [voi[1], voi[3]]      # 16판: 15판 우쿨렐레식(옥타브 위·짧게)은 너무 세서 14판으로 되돌림
                for j, m in enumerate(hits):
                    dur = (1.8 if j == 0 and k == 0 else .5) * BEAT
                    x = filt(gtr.note(m, dur + 0.6), 'low', 1400 + 1500 * v).astype(np.float32) * v * (0.85 if j < len(hits) - 1 else 1)
                    mx.add('gtr', env(x, dur, 0.32), T(sb, bt) + j * 0.008 + J(0.003), pan=-0.25, rev=0.32)
        elif s in ('I', 'A1'):
            # 인트로·A1: 기타 대신 피아노가 여리게 분산화음(인트로 앞 두 마디 4분, 그 뒤 8분). 기타는 A2부터
            if sb < 0:   # 인트로 앞 네 마디: 왼손은 마디마다 화음 하나(4박), 오른손은 주 선율(PNO)
                for c, bt in ((SONG[sb][0], 0),) + (((SONG[sb][1], 2),) if len(SONG[sb]) > 1 else ()):
                    r = CH[c][0]; voi = CH[c][1]; d = (4 if len(SONG[sb]) == 1 else 2) * BEAT
                    for j, m in enumerate([r + 12 if r + 12 <= 52 else r] + voi[:3]):
                        mx.add('pno', epn(m, 0.34 if j else 0.38, d * 0.85), T(sb, bt) + j * 0.012 + J(0.004), pan=-0.12, rev=0.18)
            else:
              for i in range(8):
                bt = i * 0.5; voi = CH[chord_at(sb, bt)][1]; m = voi[ARP8[i % 8]]
                mx.add('pno', epn(m, 0.3 if bt % 1 else 0.36, 0.6 * BEAT), T(sb, bt) + J(0.004), pan=-0.12, rev=0.16)   # 17판: 분산화음은 짧게·잔향 적게(퍼지지 않게)
        elif s != 'B':
            # 빠르기 단계: 인트로 앞 두 마디 4분 → 인트로 뒤·A1 8분 → 마지막 A 16분
            fast = False; sub = 0.25 if fast else 0.5; pat = ARP16 if fast else ARP8
            idx = range(0, 8, 2) if sb < 2 else range(len(pat))
            for i in idx:
                bt = i * sub; voi = CH[chord_at(sb, bt)][1]; m = voi[pat[i]]
                acc = (i * sub) % 1 == 0
                v = gv(sb, bt, 0.3 if fast else 0.34, rng)
                ring = (0.7 if fast else 1.1 if sb >= 2 else 1.6) * BEAT
                x = filt(gtr.note(m, ring + 0.6), 'low', 1400 + 1600 * v).astype(np.float32) * v
                mx.add('gtr', env(x, ring, 0.45), T(sb, bt) + J(0.004), pan=-0.25, rev=0.32)
        # 베이스 — A1: 근음·5음, A2: + 8분 이어주기, B: 기타 따라 1·2.5·4박, A3: 걷는 4분
        c0, c1 = SONG[sb][0], SONG[sb][-1]; r0 = CH[c0][0]; nxt = CH[SONG[nb][0]][0]
        if s == 'B':
            notes = [(0, r0, 3.8)]   # B: 마디마다 근음 하나 길게
        elif s == 'A3':
            third = r0 + THIRD[c0]
            notes = [(0, r0, .9), (1, third, .9), (2, FIFTH[c0] if len(SONG[sb]) == 1 else CH[c1][0], .9), (3, nxt - 1, .9)]
        else:
            notes = [(0, r0, 1.5), (2, CH[c1][0] if len(SONG[sb]) > 1 else FIFTH[c0], 1.5)]
            if s == 'A2' or (s == 'A1' and sb % 2): notes.append((3.5, nxt - 1, .4))
        if sb < 0: notes = []                                      # 인트로 앞 네 마디는 피아노만
        for bt, m, d in notes:
            while m > 48: m -= 12
            while m < 28: m += 12
            x = filt(bas.note(m, d * BEAT + 0.2), 'low', 900).astype(np.float32) * (0.85 if bt == 0 else 0.7)
            mx.add('bas', env(x, d * BEAT, 0.06), T(sb, bt) + J(0.003), rev=0.06)
        # 타악 — 셰이커 8분(인트로 셋째 마디부터), 킥 1·3박(B는 1박만), B 끝 넘김 자리는 비움
        if sb >= 12 and s != 'B' and not NIGHT:                    # 셰이커는 A2부터, B(쉬는 구간)·밤은 쉼
            for i in range(8):
                if sb == 27 and i >= 6: continue
                mx.add('shk', SHK[i % len(SHK)][:int(.18 * SR)] * ((1.0 if i % 2 else 0.6) + J(0.05)), T(sb, i * .5) + J(0.004), pan=0.35, rev=0.3)
        # 스네어 역할 림샷 — A2·A3 2·4박. 스틱 소리를 0.7배로 낮추고 줄 푼 스네어 몸통을 섞어 낮게, 로우파이로 거칠게
        hits = [(1, 1.0), (3, 1.0)] if s in ('A2', 'A3') else []
        if NIGHT: hits = []
        if sb == 7: hits = [(3, .55), (3.5, .7), (3.75, .85)]                # A1 끝(25판: 7마디): 기타 들어오기 전 작은 넘김
        if sb == 27: hits = [(3.5, .6), (3.75, .8)]                            # B 끝: A3로 돌아오기 전 넘김
        if sb == 35: hits = [(1, 1.0)]                                          # 마지막 마디 3·4박은 숨 한 번(처음으로 돌아가기 전)
        # 19판 하이햇 — A2: 페달 하이햇을 2·4박 클랩에 겹침, 19마디 4박 뒷박 열린 하이햇(B로 숨 쉬듯) / A3: 닫힌 하이햇 스윙 8분 아주 작게
        if not NIGHT and s == 'A2':
            for bt in (1, 3):
                mx.add('hatp', filt(HATP[(sb + bt) % len(HATP)][:int(.15 * SR)], 'high', 1500).astype(np.float32) * (0.9 + J(0.05)), T(sb, bt) + 0.004 + J(0.003), pan=0.3, rev=0.2)
            if sb == 19:
                x = filt(HATO[0][:int(.35 * SR)], 'high', 2500).astype(np.float32); t = np.arange(len(x)) / SR   # 20판: 0.9 → 0.35초로 짧게
                mx.add('hato', x * np.clip((0.35 - t) / 0.2, 0, 1)[:, None].astype(np.float32), T(sb, 3.5), pan=0.3, rev=0.3)
        if not NIGHT and s == 'A3':
            for i in range(8):
                if sb == 35 and i >= 4: continue
                v = (0.75 if i % 2 else 1.0) + J(0.06)
                x = filt(filt(HAT[(sb * 8 + i) % len(HAT)][:int(.12 * SR)], 'high', 3500), 'low', 9000).astype(np.float32)
                mx.add('hat', x * v, T(sb, i * .5) + J(0.004), pan=0.3, rev=0.18)
        for bt, g in ([] if NIGHT else hits):
            x = snare(sb, bt)
            mx.add('rim', np.repeat(x[:, None], 2, 1).astype(np.float32) * g * (0.9 + J(0.05)), T(sb, bt) + J(0.004), pan=0.12, rev=0.2)
        if sb >= 4 and not NIGHT:
            for bt in ((0,) if s == 'B' or sb == 35 else (0, 2)):
                mx.add('kick', env(np.repeat(filt(KICK[:int(.5 * SR)], 'low', 800).astype(np.float32)[:, None], 2, 1) if np.ndim(KICK) == 1 else filt(KICK[:int(.5 * SR)], 'low', 800).astype(np.float32), 0.33, 0.12) * (1.0 if bt == 0 else 0.7), T(sb, bt), rev=0.04)   # 2026-12-18 수정: 0.45초에서 뚝 잘리던 킥 끝 → 페이드
    def mel(tag, bank, seq, g, pan, rev, damp, lp, gb=None):
        for b, bt, m, d in seq:
            if b not in bars: continue
            st = T(b, bt) + J(0.004); dur = d * BEAT
            x = bank.note(m, dur + damp + 0.3)
            vel = (0.62 if float(bt).is_integer() else 0.52) + 0.07 * np.sin(np.pi * ((b % 4) + bt / 4) / 4) + J(0.02)
            x = filt(x, 'low', lp * (0.45 + 0.6 * vel)).astype(np.float32) * g * vel * (gb.get(b, 1.0) if gb else 1.0)
            mx.add(tag, env(x, dur, damp), st, pan=pan, rev=rev)
    mel('vib', vib, VIB, 1.0, 0.15, 0.32, 0.4, 3800 if NIGHT else 5000)
    mel('vib', vib, ITOP, 0.944, 0.15, 0.32, 0.4, 3800 if NIGHT else 5000)   # 23판: 인트로 비브라폰 -0.5dB
    mel('mar', mar, A1CM, 1.0, -0.1, 0.3, 0.3, 4500)
    for b, bt, m, d in LEAD:
        if b in bars:   # 25판: 리드는 테너 리코더(관악기, 은은하게 — 느린 어택, 고역·찌르는 대역 깎음, 잔향 넉넉히)
            dur = d * BEAT * (0.95 if d >= 1 else 0.85)
            xr = snote(REC, m, dur, att=0.07, rel=0.3, swell=0.05)
            xc = snote(CLA, m, dur, att=0.09, rel=0.3, swell=0.05)
            n_ = min(len(xr), len(xc)); x = xr[:n_] / (np.abs(xr).max() + 1e-9) + 0.75 * xc[:n_] / (np.abs(xc).max() + 1e-9)
            x = peak_eq(peak_eq(filt(x, 'low', 3800 if NIGHT else 4600, 2), 2800, -3.5, 1.0), 550, 2.5, 0.8) * (0.92 + 0.08 * (bt == 0))   # 26판: 550Hz +2.5dB로 몸통
            mx.add('lead', x, T(b, bt) + 0.02 + J(0.004), pan=0.12, rev=0.5)
    for b, bt, m, d in GRACE:                                   # 반음 아래 꾸밈음(짧게 미끄러져 들어감)
        if b in bars:
            x = filt(vib.note(m - 1, 0.4), 'low', 3000).astype(np.float32) * 0.32
            mx.add('vib', env(x, 0.07, 0.05), T(b, bt) - 0.07, pan=0.15, rev=0.32)
    mel('mar', mar, MAR + FILL, 1.0, -0.1, 0.3, 0.25, 4500, MARG)
    for b, bt, m, d in PNO:
        if b not in bars: continue
        if b < 0:   # 20판: 인트로 윗선율은 비브라폰을 여리고 어둡게(곡의 주 선율 악기로 미리 살짝)
            ring = d * BEAT + 0.3
            x = filt(vib.note(m, ring + 0.6), 'low', 2600).astype(np.float32) * 0.3
            mx.add('vib', env(x, ring, 0.4), T(b, bt) + 0.008 + J(0.004), pan=0.15, rev=0.32)
        else:
            mx.add('pno', epn(m, 0.4, d * BEAT * 0.9), T(b, bt) + 0.01 + J(0.004), pan=-0.12, rev=0.18)

TARGET = {'vib': 0, 'mar': -1, 'pno': -6.5, 'hrp': -6, 'gtr': -8.8, 'bas': -5, 'kick': -17, 'shk': -26, 'rim': -16, 'hat': -28, 'hatp': -25, 'hato': -22.5, 'lead': -3}

def room_ir(rt=1.1, pre=0.012, seed=4):
    r = np.random.default_rng(seed); n = int((rt + 0.2) * SR); t = np.arange(n) / SR
    ir = r.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]
    ir = filt(filt(ir, 'low', 5500), 'high', 250)
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return (ir / np.sqrt((ir ** 2).sum(axis=0)).mean()).astype(np.float32)
IR = room_ir()

def render(bars, first, nbars, tail, trim):
    """bars를 first 마디가 OFF초에 오도록 연주. 길이 = OFF + nbars마디 + tail초. 마스터 전 처리까지(정규화 없음)."""
    T = lambda sb, bt=0.0: OFF + ((tb(sb) - tb(first)) * BPB + sw(bt)) * BEAT
    n = int((OFF + nbars * BPB * BEAT + tail) * SR); M.N = n; globals()['N'] = n
    mx = M.Mix(trim); lay(mx, bars, T)
    wet = np.stack([fftconvolve(mx.rev[:, c], IR[:, c])[:n] for c in range(2)], axis=1)
    out = mx.dry + wet * 0.6
    out = filt(filt(out, 'low', 5500 if NIGHT else 8000), 'high', 40, 4)
    out = peak_eq(out, 220, 1.0, 0.8)                         # 13판: 온화하게 — 저중역 살짝 채우고
    out = out - 0.25 * filt(out, 'high', 4500)                 # 4.5kHz 위 약 2.5dB 내림
    out = peak_eq(out, 3500, -4.0, 0.9)
    m = out.mean(1, keepdims=True); out = m + (out - m) * 0.8
    return out, mx.stem

if __name__ == '__main__':
    od = sys.argv[1]
    body = [b for b in range(4, 36) if b not in CUT]; intro = list(range(-4, 4))
    M.rng = np.random.default_rng(7); _, st = render(body, 4, LB, 3.0, None)
    lv = {k: M.active_db(v) for k, v in st.items()}
    trim = {k: 10 ** ((lv['vib'] + TARGET[k] - lv[k]) / 20) for k in lv}
    M.rng = np.random.default_rng(7); B, st = render(body, 4, LB, 3.0, trim)
    l2 = {k: M.active_db(v) for k, v in st.items()}
    print(' '.join(f'{k}{l2[k] - l2["vib"]:+.1f}' for k in sorted(l2, key=lambda k: -l2[k])))
    i0 = int(round(OFF * SR)); L = int(round(LB * BPB * BEAT * SR))
    preB = B[:i0].copy(); y = B[i0:i0 + L].copy(); tl = B[i0 + L:]; y[L - i0:] += B[:i0]; B1 = y.copy(); y[:len(tl)] += tl; B = y   # 원형으로 접기. 18판: 첫 바퀴(B1)엔 끝에서 접어 온 꼬리를 넣지 않음(인트로 뒤 '틱' 원인)
    M.rng = np.random.default_rng(3); I, ist = render(intro, -4, IB, 2.5, trim)
    # 21판: 인트로만 전체에 은은한 잔향(2.4초)을 더 건다 — 본편으로 들어서며 소리가 가까워짐
    IR2 = room_ir(rt=1.6, pre=0.03, seed=9)                                       # 26판: 비브라폰 나오는 앞 네 마디만, 짧고(1.6초) 적게(0.22)
    e4 = int((OFF + 4 * BPB * BEAT) * SR); wv = np.clip((e4 + int(0.4 * SR) - np.arange(len(I))) / (0.4 * SR), 0, 1)[:, None]
    I = I + 0.22 * filt(np.stack([fftconvolve((I * wv)[:, c], IR2[:, c])[:len(I)] for c in range(2)], 1), 'high', 250)
    if 'hrp' in ist and False: print('hrp vs vib', round(M.active_db(ist['hrp']) - l2['vib'], 1), 'intro pno vs vib', round(M.active_db(ist['pno']) - l2['vib'], 1))
    IL = int(round(IB * BPB * BEAT * SR)); pre = int(0.45 * SR)                                # 앞여유 0.05초만 남김
    Ihead, Itail = I[pre:i0 + IL].copy(), I[i0 + IL:]
    Ihead[-i0:] += preB                                                                         # 본편 첫 박 직전에 미리 시작한 음(손 떨림으로 당겨진 음)도 이어 붙임
    fd = np.linspace(1, 0, len(Itail))[:, None] ** 2; Itail = Itail * fd
    B1[:len(Itail)] += Itail                                                                    # 첫 바퀴 앞에만 인트로 꼬리
    W = 3.2                                                                                     # 반복 시작점: 본편 3.2초(인트로 꼬리 2.5초·접은 꼬리 3초 뒤)
    full = np.concatenate([Ihead, B1, B[:int((W + 1.0) * SR)]])
    g = 10 ** ((-25 if NIGHT else -22) / 20) / np.sqrt((B ** 2).mean()); full *= g; B *= g
    pk = np.abs(full).max(); full *= (0.8 / pk if pk > 0.8 else 1.0); B *= (0.8 / pk if pk > 0.8 else 1.0)
    ls = len(Ihead) / SR + W; le = ls + L / SR
    wavfile.write(od + '/float_bgm_main26_' + ('night_' if NIGHT else '') + 'game.wav', SR, (full * 32767).astype(np.int16))
    wavfile.write(od + '/float_bgm_main26_' + ('night_' if NIGHT else '') + 'loop.wav', SR, (B * 32767).astype(np.int16))
    lis = np.concatenate([full[:len(Ihead) + len(B1)], B, B[:int(6 * SR)]]); t = np.arange(len(lis)) / SR;   # 감상용도 게임 파일과 같은 음량 lis = lis * np.clip((len(lis) / SR - t) / 4, 0, 1)[:, None]
    wavfile.write(od + '/float_bgm_main26_' + ('night_' if NIGHT else '') + 'listen.wav', SR, (lis * 32767).astype(np.int16))
    print('intro', round(len(Ihead) / SR, 3), 'ls', round(ls, 4), 'le', round(le, 4), 'file', round(len(full) / SR, 2))
