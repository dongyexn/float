# python3 tools/3d/sfx/mkamb.py <VCSL 경로> <HYOSIN 96 팩 압축 푼 경로>
# 환경음(2026-12-19): 가끔·작게 들리는 자연음 한 발, 줌을 당기면 화면 안 작은 것들의 소리(고리), 정각 차임, 재질별 놓기 소리, 이어 놓기 반짝.
#  · amb/*.mp3 — 필요할 때 불러오는 파일(index.html 옆 amb/로 복사). 고리는 같은 내용 3번(가운데 L초를 loopStart~loopEnd로) — mp3 앞 지연이 있어도 이음매가 맞는다
#  · sfx/mat_*.wav, sfx/spark.wav — 놓기 순간 바로 나야 해서 효과음과 함께 싣는다
# 재료: VCSL(CC0) 오션 드럼·튜뷸러 벨·아고고·우드블록·트라이앵글·마크 트리·볼 휘슬·장난감 기차 호루라기, HYOSIN 96종 팩(상업 이용 가능) 바람·물방울·유리잔. 나머지(새·풀벌레·매미·빗소리·개울·분수·바퀴·엔진·잎)는 직접 합성.
import sys, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(os.path.dirname(D), 'amb'); os.makedirs(A, exist_ok=True)
VC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/vcslx'; HY = sys.argv[2] if len(sys.argv) > 2 else '/tmp/h96/ARCHIVE.ZIP'
SR = 24000; rng = np.random.default_rng(20261219)
def ld(p, sr=SR):
    if p.endswith('.mp3'):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True, check=True)
        return np.frombuffer(r.stdout, np.float32).astype(np.float64)
    x, s = sf.read(p); x = x.mean(1) if x.ndim > 1 else x
    return resample_poly(x, sr, s) if s != sr else x
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def nrm(x, pk=0.9): return x / (np.abs(x).max() + 1e-12) * pk
def fade(x, a=0.01, b=0.05):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x
def pnoise(n, f0=None, f1=None, tilt=0.0):   # 주기적인(이음매 없는) 잡음: 주파수 영역에서 만들어 띠·기울기 적용
    F = np.fft.rfftfreq(n, 1 / SR); S = np.exp(2j * np.pi * rng.random(len(F))) * (np.maximum(F, 20) / 1000.0) ** (-tilt / 2)
    if f0: S[F < f0] *= np.exp(-((f0 - F[F < f0]) / (0.25 * f0)) ** 2)
    if f1: S[F > f1] *= np.exp(-((F[F > f1] - f1) / (0.25 * f1)) ** 2)
    S[0] = 0; return np.fft.irfft(S, n)
def cconv_lp(x, f):   # 원형 저역통과(고리 이음매 유지)
    X = np.fft.rfft(x); F = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (F / f) ** 4), len(x))
def mp3(name, x, br='64k'):
    p = os.path.join(A, name + '.mp3'); y = np.clip(x, -1, 1).astype(np.float32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', br, p], input=y.tobytes(), check=True)
def loop3(name, x, br='64k'):   # 이음매 없는 L초 고리를 세 번 이어 저장. 게임은 loopStart=L, loopEnd=2L
    mp3(name, np.tile(nrm(x, 0.8), 3), br); return round(len(x) / SR, 4)
def wav(name, x, sr=24000):
    sf.write(os.path.join(D, name + '.wav'), np.clip(x, -1, 1).astype(np.float32), sr, subtype='PCM_16')
def room(x, rt=0.9, mix=0.25):   # 작은 잔향(공간감)
    n = int(rt * SR); t = np.arange(n) / SR; ir = rng.standard_normal(n) * np.exp(-6.9 * t / rt); ir = lp(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
    y = np.concatenate([x, np.zeros(n)]); w = np.convolve(x, ir); w = np.pad(w, (0, len(y) - len(w)))[:len(y)]; return y + mix * w * (np.abs(x).max() / (np.abs(w).max() + 1e-9))
LOOPS = {}

# ---------- 한 발(가끔·작게) ----------
def chirp(f0, f1, d, harm=0.18, curve=1.0):
    n = int(d * SR); t = np.linspace(0, 1, n); f = f0 + (f1 - f0) * t ** curve; ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.sin(np.pi * t) ** 1.5; return (np.sin(ph) + harm * np.sin(2 * ph)) * e
def bird(kind):
    out = np.zeros(int(2.6 * SR)); t = 0.05
    if kind == 0:   # 참새처럼 짹짹(짧은 내림 3~6번)
        for k in range(rng.integers(3, 7)):
            f = rng.uniform(3800, 4600); c = chirp(f + 900, f - 700, rng.uniform(.05, .08), .25); i = int(t * SR); out[i:i + len(c)] += c * rng.uniform(.7, 1); t += rng.uniform(.11, .2)
    elif kind == 1:   # 휘파람새풍 — 길게 오르고 떨며 내림
        c = chirp(2200, 3100, .55, .1, 2.0); i = int(t * SR); out[i:i + len(c)] += c * .8; t += .62
        n = int(.5 * SR); tt = np.arange(n) / SR; f = 3500 - 900 * tt / .5 + 380 * np.sin(2 * np.pi * 24 * tt); ph = 2 * np.pi * np.cumsum(f) / SR
        i = int(t * SR); out[i:i + n] += np.sin(ph) * np.sin(np.pi * tt / .5) ** 1.2 * .9
    elif kind == 2:   # 오목눈이풍 — 높고 빠른 지저귐
        for k in range(rng.integers(6, 11)):
            f = rng.uniform(5200, 6400); c = chirp(f, f + rng.uniform(-900, 900), rng.uniform(.025, .045), .1); i = int(t * SR); out[i:i + len(c)] += c * rng.uniform(.5, .9); t += rng.uniform(.05, .08)
    else:   # 두 음 '삐-요'
        for f0, f1 in ((3300, 3600), (3600, 2500)):
            c = chirp(f0, f1, .16, .15); i = int(t * SR); out[i:i + len(c)] += c; t += .22
    out = out[:int((t + .3) * SR)]; return nrm(room(hp(out, 1500), .6, .3), .8)
for k in range(4): mp3('bird%d' % k, bird(k))
bw = ld(VC + '/Aerophones/Edge-blown Aerophones/Ball Whistle/Main_BallWhistle_Short-001.wav'); mp3('bird4', nrm(room(fade(hp(bw, 900)), .6, .3), .7))   # 볼 휘슬(실연주 새 지저귐)
def crickets(d=4.0):   # 귀뚜라미: 4.6kHz 떨림 3~4번 묶음이 0.5초마다
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for v, fc, per, off in ((1.0, 4600, .52, 0), (.55, 4300, .61, .23)):
        car = np.sin(2 * np.pi * fc * t); g = np.zeros(n)
        for s in np.arange(off, d - .2, per):
            for k in range(rng.integers(3, 5)):
                i = int((s + k * .034) * SR); m = int(.022 * SR); g[i:i + m] += np.sin(np.pi * np.arange(m) / m)
        out += v * car * g
    e = np.minimum(1, np.minimum(t / .8, (d - t) / 1.0)); return nrm(room(out * e, .7, .35), .7)
mp3('cricket', crickets())
def cicada(d=5.5):   # 매미 '맴맴맴 매앰' — 웅웅대는 띠잡음이 박자로 조였다 풀림
    n = int(d * SR); t = np.arange(n) / SR; nz = bp(rng.standard_normal(n), 3800, 7200, 3)
    buzz = 0.5 + 0.5 * np.sin(2 * np.pi * 140 * t); pulse = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 2.6 * t - np.pi / 2)) ** 2
    e = np.minimum(1, t / 1.6) * np.minimum(1, (d - t) / 1.4); return nrm(room(nz * buzz * pulse * e, .5, .2), .6)
mp3('cicada', cicada())
wd = ld(HY + '/Vlog Mood/073 Wind.mp3'); mp3('wind0', nrm(fade(lp(wd, 3500), .3, .8), .7))
def gust(d=6.0):   # 높은 하늘 바람: 띠가 천천히 오르내리는 잡음
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); y = np.zeros(n); B = 2048
    for i in range(0, n, B):
        c = 380 + 520 * np.sin(np.pi * min(1, i / n)) + 160 * np.sin(i / SR * 1.7); y[i:i + B] = bp(x[max(0, i - 4096):i + B], c * .6, c * 1.7, 2)[-len(y[i:i + B]):]
    return nrm(lp(y, 1600) * np.sin(np.pi * t / d) ** 1.5, .7)
mp3('wind1', gust())
def rain(d=14.0):   # 빗소리: 부드러운 쏴 + 잔 물방울, 천천히 차올랐다 잦아듦
    n = int(d * SR); t = np.arange(n) / SR; bed = lp(hp(rng.standard_normal(n), 400), 4200) * .5
    dr = np.zeros(n); idx = rng.integers(0, n - 600, int(d * 90))
    for i in idx:
        m = rng.integers(80, 260); f = rng.uniform(1800, 5200); dr[i:i + m] += np.sin(2 * np.pi * f * np.arange(m) / SR) * np.exp(-np.arange(m) / (m / 4)) * rng.uniform(.1, .5)
    e = np.minimum(1, t / 4) * np.minimum(1, (d - t) / 4); return nrm((bed + dr) * e, .6)
mp3('rain', rain())
def leaves(d=1.6):   # 잎 바스락
    n = int(d * SR); t = np.arange(n) / SR; x = bp(rng.standard_normal(n), 1800, 7000, 2)
    fl = np.clip(lp(rng.standard_normal(n), 14), 0, None); fl /= fl.max() + 1e-9
    return nrm(x * fl * np.sin(np.pi * t / d), .6)
mp3('leaves', leaves())
tw = ld(VC + '/Aerophones/Edge-blown Aerophones/Train Whistle, Toy/Main_TrainLow_Double-001.wav'); mp3('whistle', nrm(room(fade(lp(tw, 4000)), .9, .35), .6))
# 정각 차임 — 튜뷸러 벨(마을 시계탑): 6·18시는 네 음(미–도–레–솔), 12시는 두 음
TB = VC + '/Idiophones/Struck Idiophones/Tubular Bells 1/'
def bell(note):
    base = {'C4': 'chimes_C4_p_rr1.wav', 'E4': 'chimes_E4_pp_rr3.wav', 'D4': 'chimes_D4_p_rr1.wav', 'G#3': 'chimes_G#3_p_rr2.wav'}
    if note == 'G3': x = ld(TB + base['G#3']); return resample_poly(x, 18, 17)[:int(5 * SR)]   # 반음 내림
    return ld(TB + base[note])[:int(5 * SR)]
def motif(notes, gap):
    out = np.zeros(int((gap * len(notes) + 4.5) * SR))
    for k, nt in enumerate(notes):
        b = fade(lp(bell(nt), 5000), .002, .8); i = int(k * gap * SR); out[i:i + len(b)] += b[:len(out) - i]
    return nrm(room(out, 1.6, .3), .7)
mp3('chime4', motif(['E4', 'C4', 'D4', 'G3'], .85)); mp3('chime2', motif(['C4', 'G3'], .9))

# ---------- 고리(줌 가까이 화면 안 물체) ----------
od = ld(VC + '/Membranophones/Other Membranophones/Ocean Drum/OceanDrum_Sus_2_Mid.wav')
def waves(L=8.0):   # 파도: 오션 드럼 쏴아를 두 번 겹쳐 원형으로
    n = int(L * SR); seg = lp(od, 3500); seg = seg[:min(len(seg), n)]; out = np.zeros(n)
    for off in (0, n // 2):
        e = np.sin(np.pi * np.arange(len(seg)) / len(seg)) ** 1.2; idx = (np.arange(len(seg)) + off) % n; np.add.at(out, idx, seg * e)
    return out
LOOPS['waves'] = loop3('waves', waves())
def stream(L=6.0):   # 개울: 졸졸(작은 공명 거품) + 낮은 쏴
    n = int(L * SR); bed = pnoise(n, 300, 2600, 1.0) * .4; out = bed.copy()
    for k in range(int(L * 34)):
        i = rng.integers(0, n); m = rng.integers(200, 700); f0 = rng.uniform(500, 1400); tt = np.arange(m) / SR
        b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.9 * tt / tt[-1])) / SR) * np.exp(-tt / (tt[-1] / 3)) * rng.uniform(.1, .35); out[(i + np.arange(m)) % n] += b
    return out
LOOPS['stream'] = loop3('stream', stream())
def fountain(L=5.0):   # 분수: 물 떨어지는 쏴 + 잔 물튐
    n = int(L * SR); out = pnoise(n, 700, 6000, 0.6) * .6
    for k in range(int(L * 60)):
        i = rng.integers(0, n); m = rng.integers(60, 200); out[(i + np.arange(m)) % n] += bp(rng.standard_normal(m), 2500, 7000) * np.exp(-np.arange(m) / (m / 3)) * rng.uniform(.2, .6)
    return out
LOOPS['fountain'] = loop3('fountain', fountain())
def clatter(L=1.6):   # 열차 바퀴 '덜컹-덜컹' + 낮은 울림(고리 길이 = 레일 이음 두 번)
    n = int(L * SR); out = pnoise(n, 40, 500, 1.5) * .35; t = np.arange(n) / SR
    for s, g in ((0, 1), (.13, .8), (.8, .95), (.93, .75)):
        m = int(.09 * SR); tt = np.arange(m) / SR; hit = bp(rng.standard_normal(m), 250, 2200) * np.exp(-tt / .018) + .8 * np.sin(2 * np.pi * 70 * tt) * np.exp(-tt / .03)
        out[(int(s * SR) + np.arange(m)) % n] += hit * g * 1.4
    return out
LOOPS['clatter'] = loop3('clatter', clatter())
def engine(L=2.0):   # 차 엔진 웅 — 낮은 배음이 살짝 흔들림(원형: 주기에 맞춘 주파수)
    n = int(L * SR); t = np.arange(n) / SR; out = pnoise(n, 30, 320, 2.0) * .6
    for h, g in ((1, 1), (2, .5), (3, .25)):
        f = round(42 * h * L) / L; out += g * .35 * np.sin(2 * np.pi * f * t + .4 * np.sin(2 * np.pi * (1 / L) * t))
    return out
LOOPS['engine'] = loop3('engine', engine())
ag = ld(VC + '/Idiophones/Struck Idiophones/Agogo Bells/Agogo_High_v2_rr1_Mid.wav')
def xbell(L=0.84):   # 건널목 '땡 땡' — 아고고 높은 종을 0.42초마다(살짝 짧게 끊어 전자종처럼)
    n = int(L * SR); out = np.zeros(n); h = fade(ag[:int(.38 * SR)], .001, .12)
    for s in (0, n // 2): idx = (s + np.arange(len(h))) % n; np.add.at(out, idx, h)
    return out
LOOPS['xbell'] = loop3('xbell', xbell())
# ---------- 놓기 재질·반짝(효과음과 함께 싣는다) ----------
wav('mat_wood', nrm(fade(ld(VC + '/Idiophones/Struck Idiophones/Woodblock/wood_click_pp_rr1.wav')[:int(.25 * SR)], .001, .08), .8))
wav('mat_glass', nrm(fade(ld(HY + '/Foley/089 Glass Clink.mp3')[:int(.34 * SR)], .001, .1), .8))
wav('mat_metal', nrm(fade(ld(VC + '/Idiophones/Struck Idiophones/Triangles/Triangle1_HitM_v1_rr2_Mid.wav')[:int(.35 * SR)], .001, .2), .8))
wav('mat_water', nrm(fade(ld(HY + '/Vlog Mood/069 Water Drop.mp3')[:int(.6 * SR)], .001, .2), .8))
mk = ld(VC + '/Idiophones/Struck Idiophones/Mark Trees/Legacy/windchimes_fastAsc1.wav'); wav('spark', nrm(fade(hp(mk, 2500)[:int(1.1 * SR)], .005, .5), .7))
def rainl(L=6.0):   # 빗소리 고리(2026-12-19): 부드러운 쏴 + 잔 물방울, 원형
    n = int(L * SR); out = pnoise(n, 500, 4000, 0.8) * .5
    for k in range(int(L * 80)):
        i = rng.integers(0, n); m = rng.integers(80, 240); f = rng.uniform(1800, 5000)
        out[(i + np.arange(m)) % n] += np.sin(2 * np.pi * f * np.arange(m) / SR) * np.exp(-np.arange(m) / (m / 4)) * rng.uniform(.08, .35)
    return out
LOOPS['rainl'] = loop3('rainl', rainl())
print('LOOPS', LOOPS)
