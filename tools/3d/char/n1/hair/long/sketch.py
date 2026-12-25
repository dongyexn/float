# 스케치 겹침: 시안 선(빨강) + 게임 선(파랑), 네 방향 → /tmp/sk.png, 방향별 /tmp/sk_F.png …
import sys;sys.path.insert(0,'/home/claude/new/game')
from gs import go
import numpy as np,cv2
B="hc:'#523629',top:'반팔티',body:'#3d5a8a',hr:5,fk:54,bt:'fem'"
import re
src=open('cmp4.py').read()
S=eval(re.search(r'^S=(.*)$',src,re.M).group(1)) if re.search(r'^S=(.*)$',src,re.M) else None
P=1800
go(S,'/tmp/x.png',len(S),P//2);go(S,'/tmp/skg.png',len(S),P)
g=cv2.imread('/tmp/skg.png');N=900
def line(im):
    b=cv2.bilateralFilter(im,9,28,7);l=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype(np.float32);l=cv2.GaussianBlur(l,(0,0),1.6)
    m=sum(cv2.Sobel(l[...,c],cv2.CV_32F,1,0)**2+cv2.Sobel(l[...,c],cv2.CV_32F,0,1)**2 for c in range(3))**.5
    # 머리 결: 어두운 골
    k=cv2.morphologyEx(l[...,0],cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
    gx=cv2.Sobel(l,cv2.CV_32F,1,0)[...,0];gy=cv2.Sobel(l,cv2.CV_32F,0,1)[...,0];e=cv2.Canny(cv2.normalize(l[...,0],None,0,255,cv2.NORM_MINMAX).astype(np.uint8),14,34)
    return cv2.dilate(e,np.ones((2,2),np.uint8))>0
O=[]
for i,(n,ox,oy) in enumerate((('F',62,68),('S',126,61),('B',62,70),('T',62,90))):
    t=cv2.imread('/tmp/t%s.png'%n)
    t=cv2.copyMakeBorder(t,0,200,0,200,cv2.BORDER_REPLICATE)[oy:oy+N,ox:ox+N];t=cv2.resize(t,(P,P),interpolation=cv2.INTER_CUBIC);G=g[:P,i*P:(i+1)*P]
    a,b=line(t),line(G);o=np.full((P,P,3),255,np.uint8);o[b]=(230,120,20);o[a]=(40,40,225);o[a&b]=(60,20,60);cv2.imwrite('/tmp/sk_%s.png'%n,o);O.append(o)
    A=np.full((P,P,3),255,np.uint8);A[a]=(40,40,225);cv2.imwrite('/tmp/skt_%s.png'%n,A)
cv2.imwrite('/tmp/sk.png',np.hstack([cv2.resize(o,(900,900),interpolation=cv2.INTER_AREA) for o in O]))
