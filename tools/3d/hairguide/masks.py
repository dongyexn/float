"""Gemini 3면 시트 → 칸별 머리/피부/배경 마스크 (템플릿 2700×1100 좌표로 맞춤)"""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
def load(path):
    im = np.asarray(Image.open(path).convert('RGB').resize((2700, 1100), Image.LANCZOS)).astype(float) / 255
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    # 파란 점선·라벨 지우기: 가장 가까운 다른 픽셀 색으로 메움
    dash = (b > r + .03) & (b > g - .01)
    dash = ndi.binary_dilation(dash, iterations=2)
    for yk in (225, 630, 725, 856, 992):                             # 템플릿 기준선 줄(시트에서도 같은 자리)
        dash[yk - 6:yk + 7] = True
    _, (iy, ix) = ndi.distance_transform_edt(dash, return_indices=True)
    im = im[iy, ix]; r, g, b = im[..., 0], im[..., 1], im[..., 2]
    bg = (im.min(-1) > .9) | ((b > r + .05) & (im.min(-1) > .5))     # 흰 배경 + 파란 점선
    hair = (r - b > .09) & (r >= g)
    out = []
    for p in range(3):
        sl = np.s_[:, p * 900:(p + 1) * 900]
        H = hair[sl].copy(); H[:110] = False
        H = ndi.binary_opening(H, iterations=3)
        lab, n = ndi.label(H); sz = ndi.sum(H, lab, range(1, n + 1))
        H = lab == (1 + int(np.argmax(sz)))
        H = ndi.binary_closing(H, iterations=6); H = ndi.binary_fill_holes(H)
        B = bg[sl] & ~H; B = ndi.binary_opening(B, iterations=2)
        Sk = ~H & ~B; Sk[:110] = False
        out.append(dict(hair=H, skin=Sk, bg=~H & ~Sk, rgb=im[sl]))
    return out
if __name__ == '__main__':
    M = load(sys.argv[1])
    v = np.concatenate([np.stack([m['hair'] * 1., m['skin'] * .5, m['bg'] * .0], -1) for m in M], 1)
    Image.fromarray((v * 255).astype(np.uint8)).resize((1350, 550)).save(sys.argv[2])
