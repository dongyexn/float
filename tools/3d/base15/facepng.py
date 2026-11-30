# 얼굴 파츠(투명 배경 4:3) → 게임용 데칼 데이터.
#   facepng/faces.json(표정 116종: id·이름·성별 m 남/f 여/u 공용·옛 번호) + facepng/w/<id>.webp(게임용 512×384)
#   → facepng/geo.json(머리에 붙는 격자 메시 하나. 표정은 같은 메시에 텍스처만 바꿔 쓴다)
#   python3 facepng.py [--src 원본폴더]   --src를 주면 원본(<id>.webp|png, 4:3)에서 w/를 다시 만든다(투명한 곳 RGB를 가장 가까운 그림 색으로 채워 테두리 어두워짐 방지)
#   틀(FRAME): 정면 three 좌표 x −0.40~0.40, y 0.50~1.10. 정면(+z)에서 −z로 쏴서 base15.glb 머리 겉면에 붙인다
#   (얼굴 파츠 붙여보기 페이지 decal.js와 같은 방식: 격자 96×72, 띄우기 0.0016, 옆으로 넘어가는 곳(법선 z<0.12) 버림).
#   법선은 머리 꼭짓점 법선을 무게중심으로 섞은 뒤 정면(+z) 쪽으로 FLAT만큼 눕혀, 눈구멍 굴곡 때문에 흰자에 얼룩이 지지 않게 한다.
#   체형·표정을 바꾸면 다시 돌린다
import json, struct, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
D = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(D, 'facepng')
LST = json.load(open(os.path.join(FD, 'faces.json'), encoding='utf-8')); KEYS = [f['id'] for f in LST]
GW, GH = 512, 384
X0, X1, Y0, Y1 = -0.40, 0.40, 0.50, 1.10; NX, NY, LIFT, FLAT = 96, 72, 0.0016, 0.6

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

if '--src' in sys.argv:
    SRC = sys.argv[sys.argv.index('--src') + 1]; os.makedirs(os.path.join(FD, 'w'), exist_ok=True)
    for k in KEYS:
        p = next(os.path.join(SRC, k + e) for e in ('.png', '.webp') if os.path.exists(os.path.join(SRC, k + e)))
        im = np.asarray(Image.open(p).convert('RGBa').resize((GW, GH), Image.LANCZOS).convert('RGBA')).copy(); al = im[..., 3]
        if (al > 0).any():
            _, (iy, ix) = ndi.distance_transform_edt(al == 0, return_indices=True); im[..., :3] = im[iy, ix, :3]
        Image.fromarray(im, 'RGBA').save(os.path.join(FD, 'w', k + '.webp'), 'WEBP', quality=88, alpha_quality=95, method=6)
imgs = [Image.open(os.path.join(FD, 'w', k + '.webp')).convert('RGBA') for k in KEYS]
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
json.dump({'keys': KEYS, 'names': [f['name'] for f in LST], 'sex': [f['sex'] for f in LST], 'v': r(V, 5), 'n': r(N, 4), 'uv': r(UV, 5), 'f': [int(t) for t in IDX]},
          open(os.path.join(FD, 'geo.json'), 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
print('faces', len(KEYS), 'verts', len(V), 'tris', len(IDX) // 3, 'webp', sum(os.path.getsize(os.path.join(FD, 'w', k + '.webp')) for k in KEYS), 'geo', os.path.getsize(os.path.join(FD, 'geo.json')))
