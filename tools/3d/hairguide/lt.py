"""시트의 덩어리 경계선 추출 확인용(디버그 이미지)"""
import sys
import numpy as np
from masks import load
from skimage.morphology import remove_small_objects
from scipy import ndimage as ndi
from PIL import Image
def linemap(m, thr=.06, er=12, mn=120):
    lum = ndi.gaussian_filter(m['rgb'] @ np.array([.3, .55, .15]), 1)
    r = ndi.grey_closing(lum, size=(11, 11)) - lum          # 검은 가는 선 강조(블랙 톱햇)
    r = r * ndi.binary_erosion(m['hair'], iterations=er)
    return remove_small_objects(r > thr, max_size=mn), r
if __name__ == '__main__':
    M = load(sys.argv[1]); out = []
    for m in M:
        L, r = linemap(m, float(sys.argv[3]))
        out.append(np.stack([L * 1., np.clip(r / .15, 0, 1), r * 0], -1))
    Image.fromarray((np.concatenate(out, 1) * 255).astype(np.uint8)).resize((1350, 550)).save(sys.argv[2])
