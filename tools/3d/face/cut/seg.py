import cv2,numpy as np
D='/mnt/user-data/outputs/facepng/v2/'
KEEP=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'keep.txt')).read().split()
def load(k):return cv2.cvtColor(cv2.imread(D+k+'.png',-1),cv2.COLOR_BGRA2RGBA)
def blushmask(m):
    """볼 색: 붉고 부드러운 면(윤곽선·혀·홍채는 자리로 거른다)"""
    r,g,b,a=[m[...,i].astype(np.int16) for i in range(4)]
    return (a>6)&(r>195)&(r-g>28)&(r-b>38)&(g>85)&(g<222)
def comps(mask):
    n,l,s,c=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=8);return n,l,s,c
