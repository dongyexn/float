"""딴 스케치 선을 게임 화면 위에 겹친다. python3 overlay.py <게임 4면 그림(4000x1000)> <나갈 그림>"""
import sys,pickle;import sketch;from base import *
g=cv2.imread(sys.argv[1]);o=[]
for i,k in enumerate(('front','side','back','top')):
    a=g[:,i*1000:i*1000+1000].copy();r,h,e=sketch.ridge(k);w=(np.clip(r*1.5,0,1)*.9)[...,None];a=(a*(1-w)+np.array([60,30,230])*w).astype(np.uint8);o.append(a)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]))
