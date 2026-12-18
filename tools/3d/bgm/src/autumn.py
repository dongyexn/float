# FLOAT BGM — 봄 테마 16판 — 메인 테마 26판 틀(인트로·A1·A2·B·A3, 밤판, 이음매 처리)을 그대로 쓰고 악기·선율·화음을 봄으로: F장조 104BPM, 하프·비올라/콘트라베이스 피치카토·알토 리코더·탬버린 (26판: 인트로 잔향 앞 네 마디만·짧고 적게, 리코더+클라리넷 두께·-3dB, 기타 -0.3dB / 25판: A1 네 마디로, 마지막 A 리드는 테너 리코더 은은하게 / 24판: A1 후반 A2로 잇기, 리드 사인파·-4dB·잔향↑ / 23판: 인트로 비브라폰 -0.5dB, A1 마림바 새 선율, A3 긴 리드 / 22판: 인트로=주 선율, A1=다른 선율 / 21판: 주 선율은 A2·A3만, 인트로 전용 선율·A1 받침, 인트로 전체 잔향, A2 끝 흔들기 뺌 / 20판: 인트로 윗선율 여린 비브라폰, 열린 하이햇 짧게·-0.5dB, A2 화음 변주 / 19판: 인트로 윗선율 하프, 기타 -0.5dB, 하이햇 3곳 / 18판: 인트로 윗선율 여리게, 인트로→본편 틱 고침 / 17판: 피아노 음정 그대로, 피아노 짧게·잔향 적게 / 16판: 건반 → 로우파이 피아노, A2 기타 14판으로 되돌림 / 15판: 스윙 0.59, 피아노→FM 전자피아노, 셰이커 A2부터, A2 우쿨렐레식, 꾸밈음·스타카토, NIGHT=1 밤 편곡 / 인트로 앞 네 마디 피아노 화음+주 선율, 셰이커 A1부터·잔향, 기타 세기 사람처럼 / 인트로 8마디, 로우파이 클랩, 피아노 +0.5·기타 -0.5dB, 온화한 EQ / 기타 -2dB·여운↑, 낮은 스네어 역할 림샷, 구간 넘김 필·마림바 대답 / 기타는 A2부터·A1은 피아노, A2·A3 로우파이 림샷, B 셰이커 쉼, 셰이커 -2dB / 인트로는 피아노+마림바 전용 선율, A3 위 음 반짝 뺌 / B 마디당 한 번 스트럼·긴 여운, 원곡 동기를 3도 올려 화음음에 앉힘 / 7판 다듬기 — B 4분 스트럼, A3 8분, 기타 잔향·여운↑ 음량↓, A의 E 화음을 add9로): 사용자 미디를 각색(E장조, 100BPM, 미디 동기·플럭 리듬을 살려 화음·선율을 넓힘). 모동숲풍 편성(나일론 기타·어쿠스틱 베이스·비브라폰·마림바·피아노·셰이커)에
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
HARP = Bank(os.environ.get('HARP_DN', '/home/claude/mc/src/harp_dn') + '/KSHarp_*.wav', r'KSHarp_([A-G]#?\d)_mf\d')   # 봄 20판: VCSL KSHarp를 잡음 제거한 사본(끝 1초를 잡음 견본으로 스펙트럼 게이트, 꼬리 잡음 12~18dB↓, harp_denoise.py)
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
ALT = Bank(V + '/Aerophones/Edge-blown Aerophones/Baroque Alto Recorder/Sustain/*.wav', r'AltRecorder_Sus_([A-G]#?\d)_rr1')   # 봄: 알토 리코더
ALTT = _autotune(ALT, 60, 92)
def _tailfade(b, ms=0.04):
    f = b.note
    def note(m, dur=None):
        x = np.array(f(m, dur), dtype=np.float32); n = min(len(x), int(ms * SR))
        x[-n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None]; return x
    b.note = note; return b
_VPZ = Bank(R + '/vsco/Strings/Viola Section/pizz/*_v1_rr1.wav', r'pizz_([A-G]#?\d)_v1_rr1')   # 봄 2판: 여린 층(v1)으로
_VPZ = _tailfade(_VPZ)
class _SoftPz:   # 봄 2판: 피치카토가 억세다 → 여린 층 + 줄 튕기는 첫 4ms를 눌러 둥글게 + 2.8kHz 대역 깎고 고역 닫음
    def note(self, m, dur):
        x = np.asarray(_VPZ.note(m, dur), dtype=np.float64)
        x = peak_eq(x, 2800, -3, 0.9)   # 봄 3판: 어택을 누르고 고역을 닫으니 공간감이 어색 → 원래 홀 녹음 그대로, 찌르는 대역만 살짝
        return x
VLAPZ = _SoftPz()
# 봄 8판: 소스가 얇다 → 비올라 섹션 두 번째 테이크(rr2)를 9ms 늦게 겹치고, 첼로 섹션 피치카토를 한 옥타브 아래로 받쳐 현악 피치카토 합주처럼
_VPZ2 = _tailfade(Bank(R + '/vsco/Strings/Viola Section/pizz/*_v1_rr2.wav', r'pizz_([A-G]#?\d)_v1_rr2'))
_CPZ = Bank(R + '/vsco/Strings/Cello Section/pizzT/*_v1_RR1.wav', r'pizzT_([A-G]#?[123])_v1_RR1')
_CPZ = _tailfade(_CPZ)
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
        b = nrm(_pkalign(peak_eq(np.asarray(_VPZ2.note(m, dur + 0.4), dtype=np.float64), 2800, -3, 0.9)))
        c = _pkalign(peak_eq(np.asarray(_CPZ.note(m - 12, dur + 0.4), dtype=np.float64), 2500, -3, 0.9))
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
CBPZ = Bank(R + '/vsco/Strings/Solo Contrabass/Pizz/*_v1_rr1.wav', r'Pizz_([A-G]#?\d)_v1_rr1')   # 봄: 콘트라베이스 피치카토
def _tailfade(b, ms=0.04):   # 봄 3판: 짧게 잘린 샘플(G1 0.96초 등)이 끝에서 뚝 → 실제 길이 끝 40ms 페이드
    f = b.note
    def note(m, dur=None):
        x = np.array(f(m, dur), dtype=np.float32); n = min(len(x), int(ms * SR))
        x[-n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None]; return x
    b.note = note; return b
CBPZ = _tailfade(CBPZ, 0.15)   # 17판 수정: 짧은 저음 샘플(G1 0.96초) 끝 40ms 페이드로는 뚝 → 150ms
OSN = {v: [one(p) for p in sorted(glob.glob(SN + f'/Snare Drum, Modern 1/Snare2_HitSN_v{v}_rr*_Mid.wav'))] for v in (3, 5)}   # 봄 4판: 탬버린 대신 오케스트라 스네어(여리게)
TAMB = [one(p) for p in sorted(glob.glob(ID + '/Tambourine 1/Tamb1_Hit_v1_rr*_Mid.wav'))]
vib, mar, HARP = _tailfade(vib), _tailfade(mar), _tailfade(HARP)   # 봄 3판: 샘플 끝 뚝 방지
def hp(m, ring, v):
    v = v * 0.8   # 봄 20판: 하프 세기 낮춤(여리게 뜯은 소리)
    x = filt(HARP.note(m, ring + 0.8), 'low', 2400 + 2600 * v).astype(np.float32) * v
    return env(x, ring, 0.5)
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
SW = 0.56                                    # 15판: 가벼운 스윙(8분 뒷박을 0.59박에)
def bacc(bt):   # 봄 18판: 박마다 강약 — 1박 또렷, 3박 조금, 2·4박 여리게, 뒷박 8분은 더 여리게
    return {0: 1.0, 2: 0.93, 1: 0.86, 3: 0.86}.get(bt, 0.74)
def sw(beat):
    w = np.floor(beat); f = beat - w
    return w + (f / 0.5 * SW if f <= 0.5 else SW + (f - 0.5) / 0.5 * (1 - SW))
# ---------- 곡 ----------
BPM = 76.0; BEAT = 60 / BPM; BPB = 4
IB = 8; LB = 28; OFF = 0.5             # 인트로 8마디(곡 마디 -4~3, 처음 한 번만) + 본편 28마디(반복). 25판: A1 뒤 네 마디(8~11) 뺌
CUT = (8, 9, 10, 11)
tb = lambda sb: sb - 4 if sb >= 12 else sb   # 뺀 마디만큼 뒤 마디를 당겨 놓는 시간축 마디 번호
CH = {'F': (41, [53, 57, 60, 64]), 'Gm7': (43, [53, 55, 58, 62]), 'Am7': (45, [55, 57, 60, 64]), 'Bb': (46, [53, 58, 62, 65]),
      'Dm7': (38, [53, 57, 60, 62]), 'Cs': (36, [53, 55, 58, 60]), 'C7': (36, [52, 55, 58, 60]), 'C': (36, [52, 55, 60, 64]),
      'Bbm': (46, [53, 57, 58, 62]), 'C9s': (36, [53, 55, 58, 62])}
FIFTH = {'F': 48, 'Gm7': 38, 'Am7': 40, 'Bb': 41, 'Dm7': 45, 'Cs': 43, 'C7': 43, 'C': 43, 'Bbm': 41, 'C9s': 43}
THIRD = {'F': 4, 'Gm7': 3, 'Am7': 3, 'Bb': 4, 'Dm7': 3, 'Cs': 5, 'C7': 4, 'C': 4, 'Bbm': 4, 'C9s': 5}
# 봄: F장조. A는 I–ii–iii–IV로 한 계단씩 오르다 IV–V로, B는 IV–V–iii–vi–ii–V–I(왕도 진행 꼴)
PI = [['Bbm'], ['C'], ['F'], ['Cs', 'C7']]
PA = [['F'], ['Gm7'], ['Am7'], ['Bb'], ['F'], ['Dm7'], ['Gm7'], ['Cs', 'C7']]
PA2 = [['F'], ['Gm7'], ['Am7'], ['Bb'], ['Dm7'], ['Bbm'], ['Gm7'], ['Cs', 'C7']]     # A2 변주: 뒤 네 마디 F→Dm7, Dm7→B♭maj7
PB = [['Bbm'], ['C'], ['Am7'], ['Dm7'], ['Gm7'], ['C'], ['F'], ['C9s']]
SONG = dict(enumerate(PA[:4] + PI + PA + PA2 + PB + PA, start=-4))   # 곡 마디 -4~35 (인트로 앞 네 마디는 주 선율이라 A 화음)
# 주 선율(봄): 라-솔-파-솔 하고 도로 내려앉았다 다시 뛰어오르는 4마디 동기를 두 번(끝만 다르게)
MA = [(0, 0, 72, .5), (0, .5, 74, .5), (0, 1, 77, .5), (0, 1.5, 81, 1.5), (0, 3, 79, .5), (0, 3.5, 77, .5),   # 봄 2판: '도레파 라~ 솔파' 한 마디 훅을
      (1, 0, 74, .5), (1, .5, 77, .5), (1, 1, 79, .5), (1, 1.5, 82, 1.5), (1, 3, 81, .5), (1, 3.5, 79, .5),            # 화음 따라 한 계단씩 올려 세 번(F→Gm7→Am7)
      (2, 0, 76, .5), (2, .5, 79, .5), (2, 1, 81, .5), (2, 1.5, 84, 1), (2, 2.5, 81, .5), (2, 3, 79, 1),
      (3, 0, 77, 1.5), (3, 1.5, 74, .5), (3, 2, 77, 2),
      (4, 0, 72, .5), (4, .5, 74, .5), (4, 1, 77, .5), (4, 1.5, 81, 1.5), (4, 3, 79, .5), (4, 3.5, 77, .5),
      (5, 0, 74, .5), (5, .5, 77, .5), (5, 1, 81, .5), (5, 1.5, 84, 1.5), (5, 3, 81, .5), (5, 3.5, 77, .5),
      (6, 0, 82, 1), (6, 1, 79, .5), (6, 1.5, 81, .5), (6, 2, 77, 1), (6, 3, 74, 1),
      (7, 0, 72, 1.5), (7, 1.5, 74, .5), (7, 2, 76, 1), (7, 3, 79, 1)]
MB = [one(p) for p in sorted(glob.glob(ID + '/Tambourine 1/Tamb1_Hit_v1_rr*_Mid.wav'))]
def hp(m, ring, v):
    v = v * 0.8   # 봄 20판: 하프 세기 낮춤(여리게 뜯은 소리)
    x = filt(HARP.note(m, ring + 0.8), 'low', 2400 + 2600 * v).astype(np.float32) * v
    return env(x, ring, 0.5)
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
SW = 0.56                                    # 15판: 가벼운 스윙(8분 뒷박을 0.59박에)
def bacc(bt):   # 봄 18판: 박마다 강약 — 1박 또렷, 3박 조금, 2·4박 여리게, 뒷박 8분은 더 여리게
    return {0: 1.0, 2: 0.93, 1: 0.86, 3: 0.86}.get(bt, 0.74)
def sw(beat):
    w = np.floor(beat); f = beat - w
    return w + (f / 0.5 * SW if f <= 0.5 else SW + (f - 0.5) / 0.5 * (1 - SW))
# ---------- 곡 ----------
BPM = 76.0; BEAT = 60 / BPM; BPB = 4
IB = 8; LB = 28; OFF = 0.5             # 인트로 8마디(곡 마디 -4~3, 처음 한 번만) + 본편 28마디(반복). 25판: A1 뒤 네 마디(8~11) 뺌
CUT = (8, 9, 10, 11)
tb = lambda sb: sb - 4 if sb >= 12 else sb   # 뺀 마디만큼 뒤 마디를 당겨 놓는 시간축 마디 번호
CH = {'F': (41, [53, 57, 60, 64]), 'Gm7': (43, [53, 55, 58, 62]), 'Am7': (45, [55, 57, 60, 64]), 'Bb': (46, [53, 58, 62, 65]),
      'Dm7': (38, [53, 57, 60, 62]), 'Cs': (36, [53, 55, 58, 60]), 'C7': (36, [52, 55, 58, 60]), 'C': (36, [52, 55, 60, 64]),
      'Bbm': (46, [53, 57, 58, 62]), 'C9s': (36, [53, 55, 58, 62])}
FIFTH = {'F': 48, 'Gm7': 38, 'Am7': 40, 'Bb': 41, 'Dm7': 45, 'Cs': 43, 'C7': 43, 'C': 43, 'Bbm': 41, 'C9s': 43}
THIRD = {'F': 4, 'Gm7': 3, 'Am7': 3, 'Bb': 4, 'Dm7': 3, 'Cs': 5, 'C7': 4, 'C': 4, 'Bbm': 4, 'C9s': 5}
# 봄: F장조. A는 I–ii–iii–IV로 한 계단씩 오르다 IV–V로, B는 IV–V–iii–vi–ii–V–I(왕도 진행 꼴)
PI = [['Bbm'], ['C'], ['F'], ['Cs', 'C7']]
PA = [['F'], ['Gm7'], ['Am7'], ['Bb'], ['F'], ['Dm7'], ['Gm7'], ['Cs', 'C7']]
PA2 = [['F'], ['Gm7'], ['Am7'], ['Bb'], ['Dm7'], ['Bbm'], ['Gm7'], ['Cs', 'C7']]     # A2 변주: 뒤 네 마디 F→Dm7, Dm7→B♭maj7
PB = [['Bbm'], ['C'], ['Am7'], ['Dm7'], ['Gm7'], ['C'], ['F'], ['C9s']]
SONG = dict(enumerate(PA[:4] + PI + PA + PA2 + PB + PA, start=-4))   # 곡 마디 -4~35 (인트로 앞 네 마디는 주 선율이라 A 화음)
# 주 선율(봄): 라-솔-파-솔 하고 도로 내려앉았다 다시 뛰어오르는 4마디 동기를 두 번(끝만 다르게)
MB = [(0, 0, 74, 1), (0, 1, 77, 1), (0, 2, 81, 2),
      (1, 0, 79, 1.5), (1, 1.5, 76, .5), (1, 2, 72, 2),
      (2, 0, 76, 1), (2, 1, 79, 1), (2, 2, 84, 2),
      (3, 0, 81, 1.5), (3, 1.5, 77, .5), (3, 2, 74, 2),
      (4, 0, 74, 1), (4, 1, 77, 1), (4, 2, 82, 2),
      (5, 0, 84, 1), (5, 1, 82, .5), (5, 1.5, 79, .5), (5, 2, 76, 2),
      (6, 0, 77, 1), (6, 1, 81, 1), (6, 2, 84, 1), (6, 3, 81, 1),
      (7, 0, 79, 2), (7, 2, 77, 1), (7, 3, 74, 1)]
STAC = set()
GR_A = []
def at(b0, seq, sh=0): return [(b0 + b, bt, m + sh, d) for b, bt, m, d in seq]
TEASE = [(0, 1, 74, 1), (0, 2, 77, 1), (0, 3, 81, 1), (1, 0, 79, 2), (1, 2, 76, 2),
         (2, 1, 77, 1), (2, 2, 81, 1), (2, 3, 84, 1), (3, 0, 82, 1.5), (3, 1.5, 79, .5), (3, 2, 76, 1), (3, 3, 72, 1)]   # 인트로 뒤 네 마디 마림바
ITOP = [(b - 4, bt, m, d) for b, bt, m, d in MA if b < 4]          # 인트로 앞 네 마디: 비브라폰이 봄 주 선율을 먼저
# A1(네 마디): 비올라 피치카토가 '도-파-미-파', '레-솔-파-솔', '미-라-솔-라'로 한 칸씩 올라가는 새싹 같은 선율
A1CM = [(4, .5, 72, .5), (4, 1, 77, 1), (4, 2, 76, .5), (4, 2.5, 77, 1.5),
        (5, .5, 74, .5), (5, 1, 79, 1), (5, 2, 77, .5), (5, 2.5, 79, 1.5),
        (6, .5, 76, .5), (6, 1, 81, 1), (6, 2, 79, .5), (6, 2.5, 81, 1.5),
        (7, .5, 77, .5), (7, 1, 82, 1), (7, 2, 79, 1), (7, 3, 76, .5), (7, 3.5, 74, .5)]   # 봄 12판: 앞 세 마디가 '뒷박 8분→2박' 꼴이라 최고음이 1박에 오면 당겨 들림 → 같은 꼴로 2박에   # 봄 10판: 끝 두 음이 예전 선율(라로 시작) 기준이라 새 A2(도로 시작)와 어긋남 → 솔-미-레로 내려와 도에 착지
VIB = at(20, MB)                                                # B는 비브라폰
LEAD = at(12, MA) + at(28, MA)                                  # A2는 알토 리코더, A3는 알토 리코더+클라리넷
GRACE = []
PNO = []
MAR = TEASE + at(28, MA, 12)
MARG = {28 + i: 0.3 for i in range(8)}
FILL = [(27, 2.5, 84, .5), (27, 3, 81, .5), (27, 3.5, 79, .5)]  # B 끝 마림바 짧은 넘김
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
# 봄 17판(2026-12-18): 98 → 90BPM, 피치카토 잔향 1.25 → 1.5배, 전체 따뜻하게(아래 마스터 EQ) / 16판: 104 → 98BPM, 악기마다 잔향을 조금씩 더(선율·하프·피치카토·비브라폰·마림바 +25%, 베이스·셰이커·스네어 +15%, 킥 그대로)
_REVK = {'lead': 1.25, 'vib': 1.25, 'mar': 1.25, 'hrp': 1.25, 'pzm': 1.5, 'pzz': 1.25, 'bas': 1.15, 'shk': 1.15, 'rim': 1.15}
_add0 = M.Mix.add
def _add(s, tag, x, t0, g=1.0, pan=0.0, rev=0.3, **k): return _add0(s, tag, x, t0, g=g, pan=pan, rev=min(0.9, rev * _REVK.get(tag, 1.0)), **k)
M.Mix.add = _add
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
                for j, m in enumerate([CH[chord_at(sb, bt)][0] + 12] + voi):   # 봄: 하프가 마디마다 한 번 아래서 위로 굴림
                    mx.add('hrp', hp(m, dur + 1.0, v * (1 - 0.05 * j)), st + j * 0.07, pan=-0.2 + 0.08 * j, rev=0.4)
        elif False:   # 봄 3판: A2 비올라 피치카토 반주는 뺌(필요 없음)
            # A2: 미디 플럭의 당김 리듬(3-3-3-3-2-2 16분)을 가운데·위 두 음으로, 1박엔 아래 음 울림
            for k, bt in enumerate((0, .75, 1.5, 2.25, 3, 3.5)):
                voi = CH[chord_at(sb, bt)][1]; v = gv(sb, bt, 0.33, rng)
                hits = ([voi[0]] if k == 0 else []) + [voi[1], voi[3]]      # 16판: 15판 우쿨렐레식(옥타브 위·짧게)은 너무 세서 14판으로 되돌림
                for j, m in enumerate(hits):
                    dur = (1.8 if j == 0 and k == 0 else .5) * BEAT
                    x = filt(VLAPZ.note(m + 12 if m < 60 else m, 0.9), 'low', 2400).astype(np.float32) * v * (0.85 if j < len(hits) - 1 else 1)   # 봄: 비올라 피치카토
                    mx.add('pzz', x, T(sb, bt) + j * 0.01 + J(0.004), pan=-0.25, rev=0.38)
        elif s in ('I', 'A1'):
            # 인트로·A1: 기타 대신 피아노가 여리게 분산화음(인트로 앞 두 마디 4분, 그 뒤 8분). 기타는 A2부터
            if sb < 0:   # 인트로 앞 네 마디: 왼손은 마디마다 화음 하나(4박), 오른손은 주 선율(PNO)
                for c, bt in ((SONG[sb][0], 0),) + (((SONG[sb][1], 2),) if len(SONG[sb]) > 1 else ()):
                    r = CH[c][0]; voi = CH[c][1]; d = (4 if len(SONG[sb]) == 1 else 2) * BEAT
                    for j, m in enumerate([r + 12 if r + 12 <= 52 else r] + voi[:3]):
                        mx.add('hrp', hp(m, d, 0.36 if j else 0.4), T(sb, bt) + j * 0.06 + J(0.004), pan=-0.2 + 0.08 * j, rev=0.35)
            else:
              for i in range(8):
                bt = i * 0.5; voi = CH[chord_at(sb, bt)][1]; m = voi[ARP8[i % 8]]
                mx.add('hrp', hp(m, 1.2 * BEAT, 0.38 * bacc(bt)), T(sb, bt) + J(0.004), pan=-0.2, rev=0.3)   # 봄: 하프 8분 분산화음(18판: 박 강약)
        elif s != 'B':
            # 빠르기 단계: 인트로 앞 두 마디 4분 → 인트로 뒤·A1 8분 → 마지막 A 16분
            fast = False; sub = 0.25 if fast else 0.5; pat = ARP16 if fast else ARP8
            idx = range(0, 8, 2) if sb < 2 else range(len(pat))
            for i in idx:
                bt = i * sub; voi = CH[chord_at(sb, bt)][1]; m = voi[pat[i]]
                acc = (i * sub) % 1 == 0
                v = gv(sb, bt, 0.3 if fast else 0.34, rng)
                ring = (0.7 if fast else 1.1 if sb >= 2 else 1.6) * BEAT
                mx.add('hrp', hp(m, ring, v), T(sb, bt) + J(0.004), pan=-0.2, rev=0.3)
        # 베이스 — A1: 근음·5음, A2: + 8분 이어주기, B: 기타 따라 1·2.5·4박, A3: 걷는 4분
        c0, c1 = SONG[sb][0], SONG[sb][-1]; r0 = CH[c0][0]; nxt = CH[SONG[nb][0]][0]
        if s == 'B':
            notes = [(0, r0, 3.8)]   # B: 마디마다 근음 하나 길게
        elif s == 'A3':
            third = r0 + THIRD[c0]
            notes = [(0, r0, .9), (1, third, .9), (2, FIFTH[c0] if len(SONG[sb]) == 1 else CH[c1][0], .9), (3, nxt - 1, .9)]
        else:
            notes = [(0, r0, 1.5), (2, CH[c1][0] if len(SONG[sb]) > 1 else FIFTH[c0], 1.5)]
            if s == 'A2': notes.append((3.5, nxt, .6))   # 18판: A2 베이스는 다음 화음 근음을 4박 뒷박에서 먼저 짚음(당김)
            elif s == 'A1' and sb % 2: notes.append((3.5, nxt - 1, .4))
        if sb < 0: notes = []                                      # 인트로 앞 네 마디는 피아노만
        for bt, m, d in notes:
            while m > 48: m -= 12
            while m < 28: m += 12
            x = filt(CBPZ.note(m, 1.6), 'low', 1200).astype(np.float32) * (0.85 if bt == 0 else 0.7)   # 봄: 콘트라베이스 피치카토
            mx.add('bas', env(x, d * BEAT + 0.15, 0.12), T(sb, bt) + J(0.003), rev=0.1)   # 봄 3판: 1.6초에서 잘리던 끝(뚝) → 다음 음 전에 페이드
        # 타악 — 셰이커 8분(인트로 셋째 마디부터), 킥 1·3박(B는 1박만), B 끝 넘김 자리는 비움
        if sb >= 12 and s != 'B' and not NIGHT:                    # 셰이커는 A2부터, B(쉬는 구간)·밤은 쉼
            for i in range(8):   # 19판: 18판 16분 셰이커는 되돌림(사용자)
                if sb == 27 and i >= 6: continue
                mx.add('shk', SHK[i % len(SHK)][:int(.18 * SR)] * ((1.0 if i % 2 else 0.6) + J(0.05)), T(sb, i * .5) + J(0.004), pan=0.35, rev=0.3)
        # 스네어 역할 림샷 — A2·A3 2·4박. 스틱 소리를 0.7배로 낮추고 줄 푼 스네어 몸통을 섞어 낮게, 로우파이로 거칠게
        hits = [(1, 1.0), (3, 1.0)] if s in ('A2', 'A3') else []
        if NIGHT: hits = []
        if sb == 7: hits = [(3, .55), (3.5, .7)]   # 봄 10판: 16분 넘김(3.75)이 피치카토 스윙 8분과 엇갈림 → 8분 둘로                # A1 끝(25판: 7마디): 기타 들어오기 전 작은 넘김
        if sb == 27: hits = [(3.5, .6), (3.75, .8)]                            # B 끝: A3로 돌아오기 전 넘김
        if sb == 35: hits = [(1, 1.0)]                                          # 마지막 마디 3·4박은 숨 한 번(처음으로 돌아가기 전)
        # 19판 하이햇 — A2: 페달 하이햇을 2·4박 클랩에 겹침, 19마디 4박 뒷박 열린 하이햇(B로 숨 쉬듯) / A3: 닫힌 하이햇 스윙 8분 아주 작게
        if False:
            for bt in (1, 3):
                mx.add('hatp', filt(HATP[(sb + bt) % len(HATP)][:int(.15 * SR)], 'high', 1500).astype(np.float32) * (0.9 + J(0.05)), T(sb, bt) + 0.004 + J(0.003), pan=0.3, rev=0.2)
            if sb == 19:
                x = filt(HATO[0][:int(.35 * SR)], 'high', 2500).astype(np.float32); t = np.arange(len(x)) / SR   # 20판: 0.9 → 0.35초로 짧게
                mx.add('hato', x * np.clip((0.35 - t) / 0.2, 0, 1)[:, None].astype(np.float32), T(sb, 3.5), pan=0.3, rev=0.3)
        if False:
            for i in range(8):
                if sb == 35 and i >= 4: continue
                v = (0.75 if i % 2 else 1.0) + J(0.06)
                x = filt(filt(HAT[(sb * 8 + i) % len(HAT)][:int(.12 * SR)], 'high', 3500), 'low', 9000).astype(np.float32)
                mx.add('hat', x * v, T(sb, i * .5) + J(0.004), pan=0.3, rev=0.18)
        for bt, g in ([] if NIGHT else hits):   # 봄 4판: 탬버린 → 오케스트라 스네어(콘서트 스네어 여린 타, 홀 울림 넉넉히)
            bank = OSN[5 if g >= 0.95 else 3]
            x = filt(filt(bank[int(sb * 2 + bt) % len(bank)][:int(.5 * SR)], 'high', 160), 'low', 7000).astype(np.float32)
            x = env(x if x.ndim > 1 else np.repeat(x[:, None], 2, 1), 0.38, 0.12)
            mx.add('rim', x * g * (0.9 + J(0.05)), T(sb, bt) + J(0.004), pan=0.12, rev=0.45)
        if sb >= 4 and not NIGHT:
            for bt in ((0,) if s == 'B' or sb == 35 else (0, 2)):
                mx.add('kick', env(np.repeat(filt(KICK[:int(.5 * SR)], 'low', 800).astype(np.float32)[:, None], 2, 1) if np.ndim(KICK) == 1 else filt(KICK[:int(.5 * SR)], 'low', 800).astype(np.float32), 0.33, 0.12) * (1.0 if bt == 0 else 0.7), T(sb, bt), rev=0.04)   # 17판 수정: 0.45초에서 뚝 잘리던 킥 끝(깨지는 소리) → 페이드
    def mel(tag, bank, seq, g, pan, rev, damp, lp, gb=None):
        for b, bt, m, d in seq:
            if b not in bars: continue
            st = T(b, bt) + J(0.004); dur = d * BEAT
            x = bank.note(m, dur + damp + 0.3)
            vel = (0.62 * bacc(bt) + 0.07 * np.sin(np.pi * ((b % 4) + bt / 4) / 4)) * 0.88 + J(0.02)   # 18판: 박 강약 / 19판: 윗선율 세기 살짝(×0.88)
            x = filt(x, 'low', lp * (0.45 + 0.6 * vel)).astype(np.float32) * g * vel * (gb.get(b, 1.0) if gb else 1.0)
            mx.add(tag, env(x, dur, damp), st, pan=pan, rev=rev)
    mel('vib', vib, VIB, 1.0, 0.15, 0.35, 0.4, 3800 if NIGHT else 5000)   # 봄: B 선율은 비브라폰
    mel('vib', vib, ITOP, 0.7, 0.15, 0.32, 0.4, 3800 if NIGHT else 5000)   # 23판: 인트로 비브라폰 -0.5dB
    # 봄 7판: 피치카토 벨로시티 — 마디마다 조금씩 커지는 오름 선율(4→7마디), 박 위는 또렷하게, 못갖춘 8분·뒷박은 여리게.
    # 여린 음일수록 고역도 닫혀 실제로 약하게 뜯은 소리처럼. 릴리즈는 0.7 → 1.1초
    PZB = {4: 0.43, 5: 0.44, 6: 0.47, 7: 0.48}   # 봄 20판: 피치카토 세기 ×0.85 /                 # 봄 8판: 벨로시티 전체를 약하게 — 오름 폭·강약 차이 줄임
    PZA = {0: 1.0, .5: 0.85, 1: 0.97, 2: 0.9, 2.5: 0.94, 3: 0.88, 3.5: 0.9}
    for b, bt, m, d in A1CM:
        if b not in bars: continue
        vel = PZB[b] * PZA.get(bt, 0.8) * (1 + J(0.04))
        if b == 7 and bt >= 3: vel *= 0.85                     # A2로 넘어가는 두 8분은 살며시
        dur = d * BEAT
        x = filt(PZE.note(m, dur + 1.6), 'low', 1400 + 3600 * vel).astype(np.float32) * vel * 1.45   # 여리게 뜯은 소리: 고역 더 닫음
        mx.add('pzm', env(x, dur, 1.1), T(b, bt) - 0.005 + J(0.003), pan=0.1, rev=0.36)   # 14판: 정렬로 생긴 6ms 앞여백만큼 당김
    for b, bt, m, d in LEAD:
        if b in bars:   # 25판: 리드는 테너 리코더(관악기, 은은하게 — 느린 어택, 고역·찌르는 대역 깎음, 잔향 넉넉히)
            dur = d * BEAT * (0.95 if d >= 1 else (0.7 if bt % 1 else 0.85))   # 18판: 뒷박 8분은 짧게 끊어 통통 튀게
            xr = snote(ALT, m, dur, att=0.06, rel=0.3, swell=0.05)
            xc = snote(CLA, m, dur, att=0.09, rel=0.3, swell=0.05) if b >= 28 else xr * 0   # 봄: A2는 알토 리코더만, A3는 클라리넷을 겹쳐 두껍게
            n_ = min(len(xr), len(xc)); x = xr[:n_] / (np.abs(xr).max() + 1e-9) + 0.7 * xc[:n_] / (np.abs(xc).max() + 1e-9)
            x = peak_eq(peak_eq(filt(x, 'low', 3800 if NIGHT else 4600, 2), 2800, -3.5, 1.0), 550, 2.5, 0.8) * (0.78 + 0.22 * bacc(bt))   # 18판 박 강약 / 26판: 550Hz +2.5dB로 몸통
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

# ======================= 가을 테마 8판 '트렌치코트'(트럼펫 나올 때 가운데 음역 채움, 트럼펫 -1.5dB) / 7판 / 4판(따뜻하지만 쌀쌀하게: 트럼펫 두 겹·높은 현, 실제 녹음 드럼) / 3판(2판 + 드럼 걷어냄: 핑거 스냅 2·4박·서스펜디드 심벌 스웰, 트럼펫 비브라토·잔향 넉넉히) — 늦은 밤 바, 럼 한 잔. D단조 재즈 보사(볼레로 결), 76BPM 거의 곧은 8분 =======================
# 화음: Dm9–Gm9–C13–Fmaj9–B♭maj7–Em7♭5–A7♭9–Dm9 (ii–V로 이어지는 어른스러운 진행), B는 Gm9에서 시작해 A7♭9로 돌아옴
CH = {'Dm9': (38, [53, 57, 60, 64]), 'Gm9': (43, [53, 57, 58, 62]), 'C13': (36, [52, 57, 58, 62]), 'Fmaj9': (41, [52, 55, 57, 60]),
      'Bbmaj7': (46, [53, 57, 58, 62]), 'Em7b5': (40, [55, 58, 62, 64]), 'A7b9': (45, [55, 58, 61, 64])}
FIFTH = {'Dm9': 45, 'Gm9': 38, 'C13': 43, 'Fmaj9': 48, 'Bbmaj7': 41, 'Em7b5': 46, 'A7b9': 40}
THIRD = {'Dm9': 3, 'Gm9': 3, 'C13': 4, 'Fmaj9': 4, 'Bbmaj7': 4, 'Em7b5': 3, 'A7b9': 4}
PA = [['Dm9'], ['Gm9'], ['C13'], ['Fmaj9'], ['Bbmaj7'], ['Em7b5'], ['A7b9'], ['Dm9']]
PA2 = [['Dm9'], ['Gm9'], ['C13'], ['Fmaj9'], ['Gm9'], ['Em7b5'], ['A7b9'], ['Dm9']]   # A2 변주: 5마디를 Gm9로
PB = [['Gm9'], ['C13'], ['Fmaj9'], ['Bbmaj7'], ['Em7b5'], ['A7b9'], ['Dm9'], ['A7b9']]
PI = [['Bbmaj7'], ['Em7b5'], ['A7b9'], ['A7b9']]
SONG = dict(enumerate(PA[:4] + PI + PA + PA2 + PB + PA, start=-4))
# 주 선율(테너 색소폰): 뒷박에서 느긋하게 들어와 길게 끄는 한숨 같은 선율, 끝은 F–E–D로 가라앉음
# 5판 주 선율(트럼펫): 점4분·점4분·4분(3-3-2)으로 출렁이는 보사 선율 — 레~ 도~ 라, 시♭라 솔~ 파~
MA = [(0, 0, 74, 1.5), (0, 1.5, 72, 1), (0, 2.5, 69, 1.5),
      (1, 0, 70, .5), (1, .5, 69, .5), (1, 1, 67, 1.5), (1, 2.5, 65, 1.5),
      (2, 0, 64, 1.5), (2, 1.5, 67, 1), (2, 2.5, 69, 1), (2, 3.5, 70, .5),
      (3, 0, 69, 3), (3, 3, 72, .5), (3, 3.5, 74, .5),
      (4, 0, 77, 1.5), (4, 1.5, 74, 1), (4, 2.5, 72, 1.5),
      (5, 0, 70, .5), (5, .5, 72, .5), (5, 1, 74, 1.5), (5, 2.5, 70, 1.5),
      (6, 0, 73, 1), (6, 1, 76, .5), (6, 1.5, 73, 1), (6, 2.5, 70, 1.5),
      (7, 0, 69, 2.5), (7, 3, 65, .5), (7, 3.5, 67, .5)]
MB = [(0, .5, 70, .5), (0, 1, 74, 1), (0, 2, 77, 2), (1, 0, 76, 1.5), (1, 1.5, 74, .5), (1, 2, 70, 2),
      (2, .5, 69, .5), (2, 1, 72, 1), (2, 2, 76, 2), (3, 0, 74, 1.5), (3, 1.5, 72, .5), (3, 2, 69, 2),
      (4, .5, 67, .5), (4, 1, 70, 1), (4, 2, 74, 2), (5, 0, 73, 1.5), (5, 1.5, 70, .5), (5, 2, 76, 2),
      (6, 0, 77, 1), (6, 1, 76, .5), (6, 1.5, 74, 1), (6, 2.5, 72, 1.5), (7, 0, 73, 2), (7, 2, 76, 1), (7, 3, 79, 1)]
A1CM = [(4, 0, 62, .5), (4, .5, 65, .5), (4, 1, 69, 1), (4, 2.5, 72, 1.5), (5, 0, 70, 1), (5, 1, 69, .5), (5, 1.5, 65, 2.5),
        (6, 0, 64, .5), (6, .5, 67, .5), (6, 1, 70, 1), (6, 2.5, 69, 1.5), (7, 0, 72, 1.5), (7, 1.5, 69, .5), (7, 2, 64, 2)]
LEAD = at(12, MA) + at(28, MA)
VIB = at(20, MB)
FILL = [(27, 2.5, 76, .5), (27, 3, 73, .5), (27, 3.5, 70, .5)]
ITOP = []; TEASE = []; MAR = []
EP = _tailfade(gm_bank('electric_piano_1'))
SNAP = one(R + '/vsco/Perc/snap.mp3')   # 핑거 스냅(HYOSIN 96종 팩 068, 상업 이용 가능)
_cr = one(R + '/vsco/Perc/susp_hit_softmall_roll2_cresc.wav')   # VSCO 1 서스펜디드 심벌 부드러운 말렛 크레셴도 롤
_cr = np.asarray(_cr, dtype=np.float32); _cr = _cr.mean(1) if _cr.ndim > 1 else _cr
_k = int(0.02 * SR); _e = np.convolve(np.abs(_cr), np.ones(_k) / _k, 'same'); CYMR_PK = int(np.argmax(_e))
_cr = _cr[max(0, CYMR_PK - int(2.6 * SR)):CYMR_PK + int(1.8 * SR)]; CYMR_PK = min(CYMR_PK, int(2.6 * SR))
_n = len(_cr); _cr = _cr * np.clip(np.arange(_n) / (0.5 * SR), 0, 1) * np.clip((_n - np.arange(_n)) / (1.2 * SR), 0, 1)
CYMR = np.repeat(filt(_cr, 'high', 300)[:, None], 2, 1).astype(np.float32)
TPTV = _tailfade(Bank(R + '/vsco/Brass/Trumpet/susvib/*_v1_rr1.wav', r'susvib_([A-G]#?\d)_v1_rr1'))   # 4판: 열린 트럼펫 비브라토 녹음(실제 떨림) — 고역을 닫아 플뤼겔혼처럼 따뜻하게 겹침
VLNS = Bank(R + '/vsco/Strings/Violin Section/susVib/*.wav', r'_([A-G]#?\d)_')
KMU = [one(p) for p in sorted(glob.glob(R + '/vsco/Perc/bdrum_muted_pp_*.wav'))]   # VSCO 1 뮤트 베이스드럼 pp
def vibr(x, start=0.28, ramp=0.45, rate=5.1, cents=17.0, am=0.05):   # 3판: 트럼펫 비브라토 — 늦게 걸리는 지연 비브라토(음높이 ±17센트, 세기 ±5%)
    x = np.asarray(x, dtype=np.float64); n = len(x); t = np.arange(n) / SR
    depth = np.clip((t - start) / ramp, 0, 1)
    D = (2 ** (cents / 1200) - 1) / (2 * np.pi * rate)                 # 지연 진폭(초)
    ph = 2 * np.pi * rate * t + 0.3
    src = (t - D * depth * (1 + np.sin(ph))) * SR
    y = np.stack([np.interp(src, np.arange(n), x[:, c]) for c in range(x.shape[1])], 1) if x.ndim > 1 else np.interp(src, np.arange(n), x)
    g = 1 + am * depth * np.sin(ph + 0.8)
    return y * (g[:, None] if y.ndim > 1 else g)
TPT = _tailfade(Bank(R + '/vsco/Brass/Trumpet/harmonM-sus/*_v1_rr1.wav', r'harmonM-sus_([A-G]#?\d)_v1_rr1'))   # 2판: 하몬 뮤트 트럼펫(VSCO2 CE 실제 녹음) — 바 구석의 그 소리
TPT3 = _tailfade(Bank(R + '/vsco/Brass/Trumpet/harmonM-sus/*_v3_rr1.wav', r'harmonM-sus_([A-G]#?\d)_v3_rr1'))
def st2(x):
    x = np.asarray(x, dtype=np.float32); return x if x.ndim > 1 else np.repeat(x[:, None], 2, 1)
def ep(m, vel, dur):   # 로즈풍 일렉 피아노 — 따뜻하게(고역 닫고 살짝 포화)
    x = filt(np.asarray(EP.note(m, dur + 0.8), dtype=np.float64), 'low', (1500 if NIGHT else 1900) + 1600 * vel, 2)
    x = np.tanh(x * 1.3) / 1.3 * vel
    t = np.arange(len(x)) / SR; e = np.clip(t / 0.006, 0, 1) * np.clip((dur + 0.5 - t) / 0.5, 0, 1)
    return (st2(x) * e[:, None]).astype(np.float32)
def jg(m, vel, dur):
    x = filt(np.asarray(JG.note(m, dur + 0.8), dtype=np.float64), 'low', 1600 + 1600 * vel, 2) * vel
    t = np.arange(len(x)) / SR; e = np.clip(t / 0.004, 0, 1) * np.clip((dur + 0.4 - t) / 0.4, 0, 1)
    return (st2(x) * e[:, None]).astype(np.float32)
def pf(m, vel, dur):   # 어쿠스틱 피아노(펠트처럼 둥글게)
    return st2(filt(np.asarray(M.pnote(m, vel, dur), dtype=np.float64), 'low', (1600 if NIGHT else 2000) + 2400 * vel, 2)).astype(np.float32)
_bn = np.random.default_rng(3).standard_normal(int(0.6 * SR))
def brush(dur, g):   # 브러시 쓸기(합성): 대역 잡음이 부드럽게 차올랐다 사라짐
    n = int(dur * SR); x = filt(filt(_bn[:n], 'high', 900), 'low', 5000)
    t = np.arange(n) / SR; e = np.clip(t / (dur * 0.35), 0, 1) * np.clip((dur - t) / (dur * 0.6), 0, 1)
    return st2(x * e * g * 0.25)
GT = {}
def lay(mx, bars, T0):
    rng = M.rng; J = lambda s=0.006: rng.normal(0, s)
    def T(sb, bt):   # 2판: 4마디 악구 끝 마디 3~4박을 살짝 늦게(숨), 다음 첫 박은 제자리
        return T0(sb, bt) + (0.06 * max(0.0, (bt - 1.5) / 2.5) ** 1.5 if sb % 4 == 3 else 0.0)
    arch = lambda sb, bt=0: 0.86 + 0.24 * np.sin(np.pi * (((sb % 8) + bt / 4) / 8))   # 8마디 셈여림 아치
    for sb in bars:
        s = SEC(sb); nb = 4 if sb == 3 else sb + 1
        if nb >= 36: nb = 4
        c0 = SONG[sb][0]; r0 = CH[c0][0]; nxt = CH[SONG[nb][0]][0]
        # 로즈 — 보사 결로 1박에 눌러 1.5박, 2박 뒷박·3박 뒷박에 여리게 / 인트로 앞·B는 마디에 한 번 길게
        hits = [(0, 3.9, 0.34)] if (sb < 0 or s == 'B') else [(0, 1.4, 0.34), (1.5, 0.9, 0.24), (2.5, 1.4, 0.27)]
        for o, d, v in hits:
            c = chord_at(sb, o)
            for j, m in enumerate(CH[c][1]):
                mx.add('ep', ep(m, v + J(0.012), d * BEAT), T(sb, o) + j * 0.008 + J(0.004), pan=-0.18 + 0.1 * j, rev=0.4)
        # 콘트라베이스(업라이트) — 보사: 근음 1박·5음 2박 뒷박·5음 3박·다음 근음 접근 / B는 길게 / A3는 4분 걷기
        if sb < 0: notes = [(0, r0, 3.8)]
        elif s == 'B': notes = [(0, r0, 2.5), (2.5, FIFTH[c0], 1.3)]
        elif s == 'A3': notes = [(0, r0, .95), (1, r0 + THIRD[c0], .95), (2, FIFTH[c0], .95), (3, nxt + 1 if (nxt + 1) % 12 != r0 % 12 else nxt - 1, .95)]
        else: notes = [(0, r0, 1.4), (1.5, FIFTH[c0], .5), (2, FIFTH[c0], 1.4), (3.5, nxt - 1 if (nxt - 1) % 12 != r0 % 12 else nxt + 1, .5)]
        for bt, m, d in notes:
            while m > 48: m -= 12
            while m < 31: m += 12
            x = filt(CBPZ.note(m, 1.6), 'low', 900).astype(np.float32) * (0.85 if bt == 0 else 0.7)
            mx.add('bas', env(st2(x), d * BEAT + 0.1, 0.12), T(sb, bt) + J(0.004), rev=0.12)
        # 5판: 보사 그루브(밤엔 없음) — 하이햇 8분(뒷박 강세) + 16분 사이 아주 여린 셰이커, 킥 보사 무늬(1·2&·3·4&), 크로스스틱 3-2, 스네어 고스트노트. A1·인트로 뒤는 하이햇·킥만, B는 쉼
        if not NIGHT and 0 <= sb and s != 'B':
            full = s in ('A2', 'A3'); lvl = 1.0 if full else 0.6
            for i in range(8):
                if sb == 35 and i >= 7: continue
                x = filt(filt(HAT[(sb * 8 + i) % len(HAT)][:int(.12 * SR)], 'high', 3500), 'low', 9000)
                mx.add('hat', env(st2(x), 0.07, 0.04) * lvl * ((0.75 if i % 2 else 0.42) + J(0.05)), T(sb, i * .5) + J(0.004), pan=0.28, rev=0.22)
            if full:   # 7판: 셰이커가 박을 찍지 않고 리듬을 연주 — 선율·베이스의 3-3-2(1·2&·4박)에 맞춘 두 마디 무늬, 강세는 길게 쓸어(앞에서 살짝 끌어옴) 약음은 짧게 톡
                PAT = [[(0, .7, 1), (.75, .28, 0), (1.5, 1.0, 1), (2.25, .3, 0), (3, .9, 1), (3.5, .45, 0)],
                       [(.5, .45, 0), (1, .85, 1), (1.75, .3, 0), (2.5, 1.0, 1), (3.25, .32, 0), (3.75, .55, 0)]][sb % 2]
                for k, (bt, g, lng) in enumerate(PAT):
                    if sb == 35 and bt > 3: continue
                    x = np.asarray(SHK[(sb * 6 + k) % len(SHK)][:int((.24 if lng else .09) * SR)], dtype=np.float32)
                    if lng:   # 쓸기: 앞 25ms를 부드럽게 열어 '샤-' 하고 들어오게
                        n0 = int(.025 * SR); x = x.copy(); w_ = np.linspace(0, 1, n0) ** 0.7; x[:n0] *= w_[:, None] if x.ndim > 1 else w_
                    x = env(st2(x), (.18 if lng else .06), (.06 if lng else .03))
                    mx.add('shk', x * (g + J(0.04)), T(sb, bt) - (0.02 if lng else 0) + J(0.004), pan=-0.3, rev=0.26)
            for bt, g in ((0, 1.0), (1.5, 0.55), (2, 0.85), (3.5, 0.55)):
                if sb == 35 and bt > 3: continue
                x = filt(KMU[int(sb + bt * 2) % len(KMU)][:int(.5 * SR)], 'low', 900)
                mx.add('kick', env(st2(x), 0.3, 0.12) * g * lvl, T(sb, bt) + J(0.004), rev=0.06)
            if full:
                for bt in ((0, 1.5, 3) if sb % 2 == 0 else (1, 2.5)):
                    if sb == 35 and bt > 2: continue
                    x = filt(STICK[int(sb * 3 + bt * 2) % len(STICK)][:int(.25 * SR)], 'low', 4500)
                    mx.add('rim', env(st2(x), 0.15, 0.08) * (0.9 + J(0.05)), T(sb, bt) + J(0.004), pan=0.12, rev=0.3)
                for bt in (0.75, 2.25, 3.25):   # 고스트노트(줄 푼 스네어를 아주 여리게)
                    if sb == 35 and bt > 3: continue
                    x = filt(SNB[int(sb * 2 + bt * 4) % len(SNB)][:int(.15 * SR)], 'low', 3000)
                    mx.add('gst', env(st2(x), 0.08, 0.05) * (0.8 + J(0.08)), T(sb, bt) + J(0.005), pan=0.1, rev=0.25)
        # 5판: 채움 — A2·A3에 비올라 섹션이 가운데 음역에서 화음을 따뜻하게 깔고(아주 느리게), 피아노가 A2에서도 마디 끝 빈자리에 대답
        if s in ('A2', 'A3'):   # 8판: 가운데 음역 채움 — 비올라·첼로가 화음의 3음·7음을 가장 가깝게 이어 가는 느린 대선율(가이드톤)
            for c, bt0, span in [(SONG[sb][0], 0, 4 if len(SONG[sb]) == 1 else 2)] + ([(SONG[sb][1], 2, 2)] if len(SONG[sb]) > 1 else []):
                g3 = (CH[c][0] + THIRD[c]) % 12; g7 = (CH[c][0] + (11 if 'maj' in c else 10)) % 12
                cand = [m for m in range(55, 68) if m % 12 in (g3, g7)]
                prev = GT.get('p', 60); m = min(cand, key=lambda q: (abs(q - prev), q)); GT['p'] = m
                x = snote(M.viola, m, span * BEAT * 0.98, att=0.35, rel=0.5, swell=0.1)
                x = filt(x, 'low', 2200 if NIGHT else 2800).astype(np.float32) / (np.abs(x).max() + 1e-9) * (0.55 + 0.1 * (bt0 == 0))
                mx.add('gt', st2(x), T(sb, bt0) + 0.04, pan=-0.12, rev=0.45)
                xc = snote(M.cello, m - 12, span * BEAT * 0.98, att=0.4, rel=0.5, swell=0.1)
                xc = filt(xc, 'low', 1800).astype(np.float32) / (np.abs(xc).max() + 1e-9) * 0.35
                mx.add('gt', st2(xc), T(sb, bt0) + 0.05, pan=-0.25, rev=0.45)
        if s in ('A2', 'A3'):
            c = SONG[sb][0]
            for k, m in enumerate(sorted(CH[c][1])[:3]):
                x = snote(M.viola, m, 4 * BEAT, att=0.8, rel=0.8, swell=0.05)
                x = filt(x, 'low', 2600).astype(np.float32) / (np.abs(x).max() + 1e-9) * 0.45
                mx.add('pad', st2(x), T(sb, 0) + 0.05, pan=(-0.3, 0, 0.3)[k], rev=0.5)
        # 4판: 쌀쌀한 공기 — B·A3에 바이올린 섹션이 아주 높이서 화음 윗음 둘을 느리게 깔아(차가운 빛), 마디마다 다시 숨
        if s in ('B', 'A3'):
            c = SONG[sb][0]; tops = sorted(CH[c][1])[-2:]
            for k, m in enumerate(tops):
                x = snote(VLNS, m + 12, 4 * BEAT, att=1.0, rel=0.9, swell=0.06)
                x = filt(x, 'low', 4000 if NIGHT else 5200).astype(np.float32) / (np.abs(x).max() + 1e-9) * 0.5
                mx.add('str', st2(x), T(sb, 0) + 0.06, pan=(-0.4, 0.4)[k], rev=0.6)
        if sb in (7, 19, 27, 35):   # 다음 구간 첫 박에 꼭대기
            mx.add('cym', CYMR * 0.7, T(sb, 4) - CYMR_PK / SR, pan=0.2, rev=0.5)
    # 트럼펫(A2·A3) — 숨처럼 부풀었다 가라앉는 긴 음, 뒷박 짧게, 악구 아치. 악구 꼭대기의 긴 음엔 센 테이크(v3)를 살짝 섞어 밝게
    for b, bt, m, d in LEAD:
        if b not in bars: continue
        a = arch(b, bt); long_ = d >= 1.5
        dur = d * BEAT * (0.96 if d >= 1 else (0.72 if bt % 1 else 0.85))
        x = snote(TPT, m, dur, att=0.06 if long_ else 0.035, rel=0.5 if long_ else 0.3, swell=0.14 if long_ else 0.04)
        x = _onset(np.asarray(x, dtype=np.float64)); x = x / (np.abs(x).max() + 1e-9)
        o = snote(TPTV, m, dur, att=0.07 if long_ else 0.04, rel=0.5 if long_ else 0.3, swell=0.12 if long_ else 0.04)
        o = _onset(np.asarray(o, dtype=np.float64)); o = filt(o, 'low', 2300, 2); o = o / (np.abs(o).max() + 1e-9)
        if long_ and a > 1.0:
            y = snote(TPT3, m, dur, att=0.08, rel=0.5, swell=0.14); n_ = min(len(x), len(y)); x = x[:n_] + 0.3 * (a - 1.0) * 4 * y[:n_] / (np.abs(y).max() + 1e-9)
        if long_ or d >= 1: x = vibr(x, start=0.22 if long_ else 0.3)
        n_ = min(len(x), len(o)); x = 0.62 * x[:n_] + 0.55 * o[:n_]   # 4판: 하몬(차가운 날) + 열린 트럼펫(따뜻한 몸통·실제 비브라토)
        x = peak_eq(filt(x, 'low', 3200 if NIGHT else 4200, 2), 1200, 1.5, 0.9)
        x = x * a * ((0.92 if float(bt).is_integer() else 0.78) + J(0.03))
        mx.add('sax', st2(x), T(b, bt) + 0.012 + J(0.006), pan=0.05, rev=0.75)   # 3판: 잔향 넉넉히
    # 피아노 — A1 소개(화음음 아래 받침·여린 셈여림), B 노래(긴 음 아래 화음음, 꼭대기 긴 음엔 반음 아래 꾸밈음), A3 마디 끝 대답
    def piano_line(seq, base, voiced):
        for b, bt, m, d in seq:
            if b not in bars: continue
            a = arch(b, bt); vel = (base if d >= 1.5 else base - 0.06) * a * (1.0 if float(bt).is_integer() else 0.9) + J(0.015)
            dur = d * BEAT + 0.7
            mx.add('pno', pf(m, vel, dur), T(b, bt) + J(0.005), pan=0.12, rev=0.6)
            if voiced and d >= 1.5:
                c = chord_at(b, bt); cand = {x % 12 for x in [CH[c][0]] + CH[c][1]}
                lows = [x for x in range(m - 9, m - 2) if x % 12 in cand]
                if lows: mx.add('pno', pf(max(lows), vel * 0.5, dur - 0.2), T(b, bt) + 0.025, pan=0.05, rev=0.5)
                if m >= 74: mx.add('pno', pf(m - 1, vel * 0.42, 0.12), T(b, bt) - 0.07, pan=0.12, rev=0.5)
    piano_line(A1CM, 0.36, True)
    piano_line(VIB + FILL, 0.42, True)
    for b in list(range(12, 20)) + list(range(28, 36)):
        if b in bars and b not in (15, 19, 31, 35):
            c = SONG[b][-1]
            for j, m in enumerate(CH[c][1]):
                mx.add('pno', pf(m + 12, 0.22 * arch(b, 3.5) + J(0.012), 1.2 * BEAT), T(b, 3.5) + j * 0.035 + J(0.004), pan=0.15, rev=0.48)
TARGET = {'pno': 0, 'sax': -3, 'gt': -8, 'pad': -13, 'shk': -28, 'gst': -26, 'cym': -24, 'str': -17, 'hat': -27, 'rim': -19, 'kick': -20, 'ep': -5.5, 'bas': -4}


def room_ir(rt=1.1, pre=0.012, seed=4):
    r = np.random.default_rng(seed); n = int((rt + 0.2) * SR); t = np.arange(n) / SR
    ir = r.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]
    ir = filt(filt(ir, 'low', 5500), 'high', 250)
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return (ir / np.sqrt((ir ** 2).sum(axis=0)).mean()).astype(np.float32)
IR = room_ir()
def hall_ir(rt=2.3, pre=0.028, seed=11):
    # 봄 5판: 피치카토 전용 홀 — 초기 반사 몇 개 + 고역이 저역보다 빨리 사라지는 꼬리(현악 녹음 홀처럼 따뜻하게)
    r = np.random.default_rng(seed); n = int((rt + 0.3) * SR); t = np.arange(n) / SR
    nz = r.standard_normal((n, 2))
    lo = filt(nz, 'low', 1800) * np.exp(-6.9 * t / rt)[:, None]
    hi = filt(filt(nz, 'high', 1800), 'low', 6000) * np.exp(-6.9 * t / (rt * 0.45))[:, None] * 0.6
    ir = filt(lo + hi, 'high', 180) * np.clip(t / 0.06, 0, 1)[:, None]          # 꼬리는 60ms에 걸쳐 차오름(확산)
    for d, g, p in ((0.011, 0.5, 0.3), (0.017, 0.4, -0.4), (0.026, 0.33, 0.2), (0.037, 0.27, -0.2)):   # 초기 반사
        i = int(d * SR); ir[i, 0] += g * (1 - p) * 8; ir[i, 1] += g * (1 + p) * 8
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return (ir / np.sqrt((ir ** 2).sum(axis=0)).mean()).astype(np.float32)
IRP = hall_ir()

def render(bars, first, nbars, tail, trim):
    """bars를 first 마디가 OFF초에 오도록 연주. 길이 = OFF + nbars마디 + tail초. 마스터 전 처리까지(정규화 없음)."""
    T = lambda sb, bt=0.0: OFF + ((tb(sb) - tb(first)) * BPB + sw(bt)) * BEAT
    n = int((OFF + nbars * BPB * BEAT + tail) * SR); M.N = n; globals()['N'] = n
    mx = M.Mix(trim); lay(mx, bars, T)
    wet = np.stack([fftconvolve(mx.rev[:, c], IR[:, c])[:n] for c in range(2)], axis=1)
    out = mx.dry + wet * 0.6
    if False:   # 봄 6판: 전용 홀 안 씀 (5판: 피치카토 전용 홀 잔향
        out = out + 0.42 * np.stack([fftconvolve(mx.stem['pzm'][:, c], IRP[:, c])[:n] for c in range(2)], axis=1)
    out = filt(filt(out, 'low', 5000 if NIGHT else 7000), 'high', 40, 4)   # 17판: 8 → 7kHz
    out = peak_eq(out, 220, 1.0, 0.8)                         # 13판: 온화하게 — 저중역 살짝 채우고
    out = peak_eq(out, 380, 1.5, 0.9)                         # 17판: 더 따뜻하게 — 380Hz 몸통 +1.5dB
    out = out - 0.4 * filt(out, 'high', 4000)                  # 17판: 4kHz 위 약 4.4dB 내림(16판 4.5kHz 위 2.5dB)
    out = peak_eq(out, 3500, -4.0, 0.9)
    m = out.mean(1, keepdims=True); out = m + (out - m) * 0.8
    return out, mx.stem

if __name__ == '__main__':
    od = sys.argv[1]
    body = [b for b in range(4, 36) if b not in CUT]; intro = list(range(-4, 4))
    M.rng = np.random.default_rng(7); _, st = render(body, 4, LB, 3.0, None)
    lv = {k: M.active_db(v) for k, v in st.items()}
    trim = {k: 10 ** ((lv['pno'] + TARGET[k] - lv[k]) / 20) for k in lv}
    M.rng = np.random.default_rng(7); B, st = render(body, 4, LB, 3.0, trim)
    l2 = {k: M.active_db(v) for k, v in st.items()}
    print(' '.join(f'{k}{l2[k] - l2["pno"]:+.1f}' for k in sorted(l2, key=lambda k: -l2[k])))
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
    wavfile.write(od + '/float_bgm_autumn_' + ('night_' if NIGHT else '') + 'game.wav', SR, (full * 32767).astype(np.int16))
    wavfile.write(od + '/float_bgm_autumn_' + ('night_' if NIGHT else '') + 'loop.wav', SR, (B * 32767).astype(np.int16))
    lis = np.concatenate([full[:len(Ihead) + len(B1)], B, B[:int(6 * SR)]]); t = np.arange(len(lis)) / SR;   # 감상용도 게임 파일과 같은 음량 lis = lis * np.clip((len(lis) / SR - t) / 4, 0, 1)[:, None]
    wavfile.write(od + '/float_bgm_autumn_' + ('night_' if NIGHT else '') + 'listen.wav', SR, (lis * 32767).astype(np.int16))
    print('intro', round(len(Ihead) / SR, 3), 'ls', round(ls, 4), 'le', round(le, 4), 'file', round(len(full) / SR, 2))
