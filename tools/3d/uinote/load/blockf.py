"""불러오기 화면: 화분이 잔디에 심긴 듯 앉게 한다 (OpenCV).
   python3 blockf.py 원본블록.webp → block.webp(풀 위에 화분 그림자) + blockf.webp(화분 밑동을 가리는 앞쪽 잎). 잎은 블록 그림의 윗가장자리 잎에서 떼어 쓴다."""
import sys, os, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
B = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
H, W = B.shape[:2]; CX, CY, RX, RY = 220, 84, 74, 26   # 화분 바닥 타원(블록 그림 화소)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(5)
no = cv2.resize(rng.random((H // 9, W // 9)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) - .5
# 그림자: 볕이 왼쪽 앞에서 온다 → 오른쪽 뒤로. 가장자리는 잎 크기로 들쭉날쭉
m = np.zeros((H, W), np.float32)
for k in np.linspace(0, 1, 24):
    cv2.ellipse(m, (int(CX + 78 * k), int(CY - 16 * k)), (int(RX * (1 + .10 * k)), int(RY * (1 - .1 * k))), 0, 0, 360, 1, -1)
sh = np.clip((cv2.GaussianBlur(m, (0, 0), 5) + no * .55 - .5) * 6 + .5, 0, 1)
sh = cv2.GaussianBlur(sh, (0, 0), 1.0)
grass = ((B[..., 1] > B[..., 2] * 1.05) & (yy < 175)).astype(np.float32)
d = np.sqrt(((xx - CX) / (RX + 6)) ** 2 + ((yy - CY - 5) / (RY + 6)) ** 2)
ao = np.clip(1.12 - d, 0, .3) / .3
out = B.copy()
f = (1 - sh[..., None] * grass[..., None] * (1 - np.array([.45, .74, .50], np.float32))) * (1 - .38 * (ao * grass)[..., None])
out[..., :3] *= f
cv2.imwrite(D + '/block.webp', (np.clip(out, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])
# 앞쪽 잎: 윗가장자리의 잎 끝이 위를 보는 조각을 타원 앞 호를 따라 뒤→앞으로 심는다
F = np.zeros_like(B); al = B[..., 3]
top = [int(np.argmax(al[:, x] > .5)) for x in range(W)]
src = [x for x in range(70, 212, 7)]
P = []
for row, (dr, n) in enumerate(((0, 17), (7, 16))):
    for i in range(n):
        a = np.pi * (.02 + .96 * (i + .5 * row) / (n - 1 + .5 * row))
        P.append((CY + np.sin(a) * (RY + dr * .8) + rng.uniform(-1.5, 1.5), CX - np.cos(a) * (RX + 2 + dr)))
for y, x in sorted(P):
    sx = src[rng.integers(len(src))]; w, h = 15, 26; t = min(top[sx - w:sx + w]) - 1; t = max(t, 0)
    p = B[t:t + h, sx - w:sx + w].copy()
    if rng.random() < .5: p = p[:, ::-1].copy()
    px = np.abs(np.arange(2 * w) - w + .5) / w
    p[..., 3] *= np.clip((1 - px) * 4, 0, 1)[None] * np.clip((h - np.arange(h)) / 15, 0, 1)[:, None]
    p[..., :3] *= np.array([.97, .97, .97], np.float32) * rng.uniform(.93, 1.05)
    Y, X = int(y) - 15, int(x) - w; r = F[Y:Y + h, X:X + 2 * w]; a = p[..., 3:4]
    r[..., :3] = (p[..., :3] * a + r[..., :3] * r[..., 3:4] * (1 - a)) / np.maximum(a + r[..., 3:4] * (1 - a), 1e-4)
    r[..., 3:4] = a + r[..., 3:4] * (1 - a)
cv2.imwrite(D + '/blockf.webp', (np.clip(F, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])
