# FLOAT BGM 공용 도구 — 샘플 은행·악기 음·믹서(2026-12-23 다시 씀: 예전 작업 세션의 mc2.py가 저장소에 없어 사라졌음).
# ※ 게임에 들어 있는 곡(main·spring·summer·autumn·winter.mp3)은 사라진 예전 mc2.py로 만든 원본이다. 이 새 도구로 다시 렌더하면 피아노가 원래와 다르게(거칠게) 들린다 — 사용자가 되돌림(2026-12-23). mp3를 덮어쓰지 말 것.
# 샘플 자리는 fetch.sh가 만든다(기본 /home/claude/mc/src, 환경변수 MC_SRC). 음 이름은 C3=60 표기(VCSL·VSCO2 기본).
import os, re, glob, functools, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, resample_poly
from math import gcd
SR = 44100
ROOT = os.environ.get('MC_SRC', '/home/claude/mc/src')
N = 0; rng = np.random.default_rng(7)
_NM = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def midi(s):
    m = re.match(r'([A-G]#?)(-?\d)$', s); return 12 * (int(m.group(2)) + 2) + _NM[m.group(1)]

@functools.lru_cache(maxsize=256)
def _sos(kind, fc, order): return butter(order, min(fc, SR * .49) / (SR / 2), kind, output='sos')
def filt(x, kind, fc, order=2):
    return sosfilt(_sos(kind, float(round(fc, 1)), order), np.asarray(x, dtype=np.float64), axis=0)
def peak_eq(x, f, db, q=1.0):
    A = 10 ** (db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A])
    return lfilter(b / a[0], a / a[0], x, axis=0)
def shelf(x, f, db, kind='high', s=0.8):
    A = 10 ** (db / 40); w = 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / 2 * np.sqrt((A + 1 / A) * (1 / s - 1) + 2); r = 2 * np.sqrt(A) * al
    k = 1 if kind == 'high' else -1
    b = [A * ((A + 1) + k * (A - 1) * c + r), -2 * k * A * ((A - 1) + k * (A + 1) * c), A * ((A + 1) + k * (A - 1) * c - r)]
    a = [(A + 1) - k * (A - 1) * c + r, 2 * k * ((A - 1) - k * (A + 1) * c), (A + 1) - k * (A - 1) * c - r]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)
def active_db(x):
    """소리가 나는 구간(0.1초 칸 중 최대 칸에서 30dB 안)의 RMS(dB)."""
    x = np.asarray(x, dtype=np.float64); n = int(.1 * SR); k = len(x) // n
    p = (x[:k * n] ** 2).reshape(k, n, -1).mean((1, 2)); m = p.max()
    return -120.0 if m <= 0 else 10 * np.log10(p[p > m * 1e-3].mean() + 1e-20)

class Bank:
    """파일 이름에서 음을 읽는 샘플 모음. raw = 앞 무음을 자르고 최댓값 1로 맞춘 원음(스테레오), note = 가장 가까운 샘플을 옮긴 음."""
    def __init__(self, pat, rx):
        self.files = {}; self.tune = 0.0; self._c = {}
        for p in sorted(glob.glob(pat)):
            m = re.search(rx, os.path.basename(p))
            if m: self.files.setdefault(midi(m.group(1)), p)
    def raw(self, k):
        if k in self._c: return self._c[k]
        x, sr = sf.read(self.files[k], dtype='float32', always_2d=True)
        if sr != SR: g = gcd(int(sr), SR); x = resample_poly(x, SR // g, sr // g, axis=0).astype(np.float32)
        if x.shape[1] == 1: x = np.repeat(x, 2, 1)
        x = x[:, :2]; e = np.abs(x).max(1); pk = float(e.max()) + 1e-9
        i = max(0, int(np.argmax(e > pk * .04)) - int(.003 * SR)); x = x[i:] / pk
        n = min(64, len(x)); x[:n] *= np.linspace(0, 1, n, dtype=np.float32)[:, None]
        self._c[k] = x; return x
    def near(self, m): return min(self.files, key=lambda q: (abs(q - m), q))
    def note(self, m, maxlen=None):
        k = self.near(m); x = self.raw(k); r = 2 ** ((m - k + self.tune) / 12)
        n = int(len(x) / r) - 2
        if maxlen is not None: n = min(n, int(maxlen * SR))
        if abs(r - 1) < 1e-6: return x[:n].copy()
        t = np.arange(n) * r; i = t.astype(int); f = (t - i)[:, None].astype(np.float32)   # 3차 보간
        P = np.pad(x, ((1, 3), (0, 0))); a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
        return (b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))).astype(np.float32)

V = ROOT + '/vcsl/Chordophones/Zithers/Upright Piano, Knight'
piano = Bank(V + '/Sustains/Player_vl1_rr1_*.wav', r'_rr1_([A-G]#?-?\d)\.')
piano2 = Bank(V + '/Sustains/Player_vl2_rr1_*.wav', r'_rr1_([A-G]#?-?\d)\.')
prel = Bank(V + '/Releases/Player_rel_rr1_*.wav', r'_rr1_([A-G]#?-?\d)\.')
viola = Bank(ROOT + '/vsco/Strings/Viola Section/susvib/*_v1_1.wav', r'susvib_([A-G]#?\d)_v1')
violin = Bank(ROOT + '/vsco/Strings/Violin Section/susVib/*_v1.wav', r'susVib_([A-G]#?\d)_v1')
cello = Bank(ROOT + '/vsco/Strings/Cello Section/susvib/*_v1_1.wav', r'susvib_([A-G]#?\d)_v1')

def _loud(x):   # 첫 0.6초의 K 가중 비슷한 크기(dB)
    y = shelf(filt(np.asarray(x[:int(.6 * SR)], dtype=np.float64).mean(1), 'high', 60), 1500, 4); return 10 * np.log10((y ** 2).mean() + 1e-12)
def level(bank, lo, hi, amt=.7, cap=4.0, span=6):
    """건반마다 다른 녹음 크기를 고르게: 이웃 ±span 건반의 중앙값 쪽으로 차이의 amt만큼(최대 ±cap dB). 음높이는 건드리지 않는다."""
    L = {k: _loud(bank.raw(k)) for k in bank.files if lo - 2 <= k <= hi + 2}
    bank.gain = {k: float(np.clip((np.median([v for q, v in L.items() if abs(q - k) <= span]) - v0) * amt, -cap, cap)) for k, v0 in L.items()}; f = bank.note
    bank.note = lambda m, maxlen=None: f(m, maxlen) * np.float32(10 ** (bank.gain.get(bank.near(m), 0.0) / 20)); return bank
def pnote(m, vel, dur):
    """업라이트 피아노 한 음(음정 가공 없음): 여린 층과 센 층을 세기로 섞고, 건반을 떼면 댐퍼가 0.16초에 걸쳐 닿고 해머 돌아오는 소리가 아주 여리게."""
    vel = float(np.clip(vel, .02, 1)); w = np.clip((vel - .1) / .55, 0, .85)
    if not hasattr(piano, 'gain'): level(piano, 34, 98); piano.gain[43] = -3.0; piano.gain[41] = 2.0   # 솔2만 부풀던 것(측정)
    a = piano.note(m, dur + .7)
    if w > 0:   # 센 층은 배음(기음의 2.6배 위)만 얹는다 — 두 녹음을 통째로 겹치면 기음 위상이 반대인 건반(D#5·A5·C#6…)이 8~15dB 꺼졌음(2026-12-23 비평)
        b = filt(piano2.note(m, dur + .7), 'high', min(9000, 2.6 * 440 * 2 ** ((m - 69) / 12)), 4); n = min(len(a), len(b)); a = a[:n] + b[:n] * w * 1.2
    t = np.arange(len(a)) / SR; off = np.clip((t - dur) / .16, 0, None)
    x = a * np.exp(-3.2 * off)[:, None] * (np.clip((dur + .68 - t) / .1, 0, 1))[:, None]
    g = vel ** 1.7 * 10 ** ((np.clip(60 - m, 0, 24) * .17 + np.clip(m - 72, 0, 16) * .22) / 20)          # 셈여림 폭·저음 몸통(예전 곡과 맞춤)
    if m <= 88 and dur + .02 < len(a) / SR:
        r = prel.note(m, .5) * .035; i = int(dur * SR); n = min(len(r), len(x) - i)
        if n > 400: x[i:i + n] += r[:n] * np.linspace(1, 0, n)[:, None]
    e = min(len(x), int(.02 * SR)); x[-e:] *= np.linspace(1, 0, e)[:, None]
    return (x * g).astype(np.float32)

def snote(bank, m, dur, att=.2, rel=.5, swell=.08):
    """이어 울리는 음(현·관): 샘플보다 길면 안정된 구간을 0.35초 겹쳐 이어 늘리고, 천천히 열고 닫으며 가운데가 살짝 부푼다."""
    x = np.asarray(bank.note(m), dtype=np.float64); need = int((dur + rel) * SR)
    if len(x) < need:
        c = int(.35 * SR); s0, s1 = int(len(x) * .3), int(len(x) * .72)
        if s1 - s0 < 2 * c: c = max(200, (s1 - s0) // 3)
        w = np.linspace(0, 1, c)[:, None]; out = x[:s1].copy()
        while len(out) < need:
            seg = x[s0:s1]; out[-c:] = out[-c:] * np.sqrt(1 - w) + seg[:c] * np.sqrt(w); out = np.concatenate([out, seg[c:]])
        x = out
    x = x[:need]; t = np.arange(len(x)) / SR
    e = np.sin(np.clip(t / max(att, 1e-3), 0, 1) * np.pi / 2) ** 1.5 * np.cos(np.clip((t - dur) / rel, 0, 1) * np.pi / 2) ** 1.5
    e = e * (1 + swell * np.sin(np.pi * np.clip(t / max(dur, .1), 0, 1)))
    return x * e[:, None]

class Mix:
    """악기별 갈래(stem)로 쌓는 믹서. trim = 갈래마다 곱할 크기. rev = 방 잔향으로 보내는 양."""
    def __init__(self, trim=None):
        self.dry = np.zeros((N, 2)); self.rev = np.zeros((N, 2)); self.stem = {}; self.trim = trim or {}
    def add(self, tag, x, t0, g=1.0, pan=0.0, rev=0.3):
        x = np.asarray(x, dtype=np.float32)
        if x.ndim == 1: x = np.repeat(x[:, None], 2, 1)
        i = int(round(t0 * SR)); j = 0
        if i < 0: j = -i; i = 0
        n = min(len(x) - j, len(self.dry) - i)
        if n <= 0: return
        a = (pan + 1) * np.pi / 4; y = x[j:j + n] * (np.array([np.cos(a), np.sin(a)]) * np.sqrt(2) * g * self.trim.get(tag, 1.0))
        if tag not in self.stem: self.stem[tag] = np.zeros((len(self.dry), 2), dtype=np.float32)
        self.stem[tag][i:i + n] += y; self.dry[i:i + n] += y; self.rev[i:i + n] += y * rev
