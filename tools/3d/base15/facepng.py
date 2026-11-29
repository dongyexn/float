# 얼굴 파츠 PNG(투명 배경, 2048×1536) → 게임용 데칼 데이터.
#   facepng/T1~T9.png(남자) · F1~F11.png(여자) → facepng/atlas.webp(칸 1024×768, 4열×5행) + facepng/geo.json(머리에 붙는 격자 메시)
#   틀(FRAME): 정면 three 좌표 x −0.40~0.40, y 0.50~1.10. 정면(+z)에서 −z로 쏴서 base15.glb 머리 겉면에 붙인다
#   (얼굴 파츠 붙여보기 페이지 decal.js와 같은 방식: 격자 96×72, 띄우기 0.0016, 옆으로 넘어가는 곳(법선 z<0.12) 버림).
#   법선은 머리 꼭짓점 법선을 무게중심으로 섞은 뒤 정면(+z) 쪽으로 FLAT만큼 눕혀, 눈구멍 굴곡 때문에 흰자에 얼룩이 지지 않게 한다.
#   python3 facepng.py   (체형·PNG를 바꾸면 다시 돌린다)
import json, struct, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
D = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(D, 'facepng')
KEYS = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11']
NAMES = ['씩', '무표정', '미소', '장난', '화남', '울상', '시큰둥', '쑥스', '부루퉁', '웃음', '윙크', '미소', '뾰로통', '울먹', '방긋', '차분', '새침', '졸림', '수줍', '놀람']; SEX = ['m'] * 9 + ['f'] * 11
X0, X1, Y0, Y1 = -0.40, 0.40, 0.50, 1.10; NX, NY, LIFT, FLAT = 96, 72, 0.0016, 0.6
CW, CH, COLS, ROWS = 1024, 768, 4, 5

b = open(os.path.join(D, 'base15.glb'), 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + jl]); B = b[20 + jl + 8:]
def acc(i):
    a = J['accessors'][i]; bv = J['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]
    r = np.frombuffer(B, dt, a['count'] * n, bv.get('byteOffset', 0) + a.get('byteOffset', 0)); return r.reshape(-1, n) if n > 1 else r
pr = J['meshes'][0]['primitives'][0]; P = acc(pr['attributes']['POSITION']).astype(np.float64); F = acc(pr['indices']).astype(np.int64).reshape(-1, 3)
F = F[(P[F][:, :, 1] > 0.45).all(1)]                       # 머리만
A, Bv, C = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; fn = np.cross(Bv - A, C - A)
VN = np.zeros_like(P); [np.add.at(VN, F[:, k], fn) for k in range(3)]; VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-12)

def hit(x, y):                                              # 정면에서 −z로 쏜 광선이 처음 닿는 곳(가장 앞의 z)
    d = (Bv[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - Bv[:, 0]) * (A[:, 1] - C[:, 1])
    with np.errstate(divide='ignore', invalid='ignore'):
        l1 = ((Bv[:, 1] - C[:, 1]) * (x - C[:, 0]) + (C[:, 0] - Bv[:, 0]) * (y - C[:, 1])) / d
        l2 = ((C[:, 1] - A[:, 1]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (y - C[:, 1])) / d
    l3 = 1 - l1 - l2; ok = (np.abs(d) > 1e-14) & (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
    if not ok.any(): return None
    z = l1 * A[:, 2] + l2 * Bv[:, 2] + l3 * C[:, 2]; z[~ok] = -9; i = int(np.argmax(z)); f = F[i]
    n = l1[i] * VN[f[0]] + l2[i] * VN[f[1]] + l3[i] * VN[f[2]]; n /= np.linalg.norm(n)
    return np.array([x, y, z[i]]), n

def grid(img):                                              # 칸마다 알파가 있는지(이웃 한 칸까지)
    W = 256; H = round(256 * img.height / img.width); a = np.asarray(img.resize((W, H), Image.BILINEAR))[..., 3] > 4
    on = np.zeros((NY, NX), bool); ys, xs = np.nonzero(a); on[np.minimum(NY - 1, ys * NY // H), np.minimum(NX - 1, xs * NX // W)] = True
    return ndi.binary_dilation(on, np.ones((3, 3), bool))

imgs = [Image.open(os.path.join(FD, k + '.png')).convert('RGBA') for k in KEYS]
on = np.zeros((NY, NX), bool)
for im in imgs: on |= grid(im)
vid = -np.ones((NY + 1) * (NX + 1), int); V, N, UV, IDX = [], [], [], []
def vert(i, j):
    k = j * (NX + 1) + i
    if vid[k] != -1: return vid[k]
    u, v = i / NX, j / NY; h = hit(X0 + u * (X1 - X0), Y1 - v * (Y1 - Y0))
    if h is None or h[1][2] < 0.12: vid[k] = -2; return -2
    p, n = h; nf = n + FLAT / (1 - FLAT) * np.array([0, 0, 1.0]); nf /= np.linalg.norm(nf)
    vid[k] = len(V); V.append(p + n * LIFT); N.append(nf); UV.append((u, 1 - v)); return vid[k]
for j in range(NY):
    for i in range(NX):
        if not on[j, i]: continue
        a, bb, c, d = vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)
        if min(a, bb, c, d) < 0: continue
        IDX += [a, d, bb, bb, d, c]
r = lambda x, q: [round(float(t), q) for t in np.asarray(x).ravel()]
json.dump({'keys': KEYS, 'names': NAMES, 'sex': SEX, 'cell': [COLS, ROWS], 'v': r(V, 5), 'n': r(N, 4), 'uv': r(UV, 5), 'f': [int(t) for t in IDX]},
          open(os.path.join(FD, 'geo.json'), 'w'), separators=(',', ':'))

# 아틀라스: 칸 k = (k%COLS, k//COLS), 위에서부터. 투명한 곳 RGB는 가장 가까운 그림 색으로 채워(밉맵·선형 보간 때 어두운 테두리 방지)
at = np.zeros((CH * ROWS, CW * COLS, 4), np.uint8)
for k, im in enumerate(imgs):
    s = np.asarray(im.convert('RGBa').resize((CW, CH), Image.LANCZOS).convert('RGBA')).copy(); al = s[..., 3]
    if (al > 0).any():
        _, (iy, ix) = ndi.distance_transform_edt(al == 0, return_indices=True); s[..., :3] = s[iy, ix, :3]
    at[(k // COLS) * CH:(k // COLS + 1) * CH, (k % COLS) * CW:(k % COLS + 1) * CW] = s
Image.fromarray(at, 'RGBA').save(os.path.join(FD, 'atlas.webp'), 'WEBP', quality=90, alpha_quality=100, method=6)
print('verts', len(V), 'tris', len(IDX) // 3, 'atlas', os.path.getsize(os.path.join(FD, 'atlas.webp')), 'geo', os.path.getsize(os.path.join(FD, 'geo.json')))
