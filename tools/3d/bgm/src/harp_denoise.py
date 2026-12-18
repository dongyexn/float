# 봄 20판: VCSL Concert Harp(KSHarp) 샘플 잡음 제거 — 녹음이 작아(피크 0.01~0.35) 키우면 잡음이 거칠게 들림
# 끝 1초를 잡음 견본으로 noisereduce 스펙트럼 게이트(stationary, 0.9) → /home/claude/mc/src/harp_dn (24비트)
import glob, os, sys, numpy as np, soundfile as sf, noisereduce as nr
src = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/mc/src/vcsl/Chordophones/Composite Chordophones/Concert Harp'
dst = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/mc/src/harp_dn'; os.makedirs(dst, exist_ok=True)
for p in sorted(glob.glob(src + '/KSHarp_*.wav')):
    x, sr = sf.read(p); X = x[:, None] if x.ndim == 1 else x; tail = X[-int(sr):]
    y = np.stack([nr.reduce_noise(y=X[:, c], sr=sr, y_noise=tail[:, c], stationary=True, prop_decrease=0.9) for c in range(X.shape[1])], 1)
    sf.write(dst + '/' + os.path.basename(p), y[:, 0] if x.ndim == 1 else y, sr, subtype='PCM_24')
