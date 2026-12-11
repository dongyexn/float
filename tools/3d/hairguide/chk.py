"""두피가 머리카락 밖으로 나오는지: 두상 윗부분 점마다 중심→점 광선이 머리카락 메시와 만나는 가장 먼 거리와 비교"""
import json, sys, numpy as np
H = json.load(open('../hairhq/head_gl.json')); V = np.array(H['v']).reshape(-1, 3); top = V[V[:, 1] > (float(sys.argv[2]) if len(sys.argv) > 2 else 1.2)]
h = json.load(open(sys.argv[1]))['hi']; HV = np.array(h['v']).reshape(-1, 3); HF = np.array(h['f']).reshape(-1, 3); C = np.array([0, 1.06, .02])
v0 = HV[HF[:, 0]]; e1 = HV[HF[:, 1]] - v0; e2 = HV[HF[:, 2]] - v0; bad = []
for p in top:
    r = np.linalg.norm(p - C); d = (p - C) / r
    pv = np.cross(d, e2); det = (e1 * pv).sum(1); ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = C - v0; u = (s * pv).sum(1) * inv; q = np.cross(s, e1); v = (q @ d) * inv; t = (q * e2).sum(1) * inv
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
    tm = t[hit].max() if hit.any() else 0
    if tm < r + .004: bad.append((np.round(p, 3).tolist(), round(float(tm - r), 3)))
print('checked', len(top), 'poke', len(bad)); [print(b) for b in bad[:20]]
