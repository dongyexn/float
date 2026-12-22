# 그림에서 골(어두운 선)·경계(명암 턱)를 뽑는다. 700px 좌표의 2배(1400)로 저장
from PIL import Image,ImageDraw;import numpy as np
from scipy.ndimage import gaussian_filter as G
src=Image.open('/mnt/user-data/uploads/6e14cccb-image.png').convert('RGB');OX=[57,335,607];C={}
for k,n in enumerate('FSB'):
    im=src.crop((OX[k],62,OX[k]+200,262)).resize((1400,1400),Image.LANCZOS);a=np.asarray(im).astype(float)
    L=np.log(a.mean(2)+12);L=G(L,3);hair=G((a[...,0]<150).astype(float),2)>.5
    v=0
    for s in(4,7):   # 어두운 골: 헤세 최대 고윳값
        xx=G(L,s,order=(0,2));yy=G(L,s,order=(2,0));xy=G(L,s,order=(1,1));e=(xx+yy)/2+np.sqrt(((xx-yy)/2)**2+xy**2);v=np.maximum(v,np.maximum(e,0)*s**2)
    g=np.hypot(G(L,4,order=(0,1)),G(L,4,order=(1,0)))*4
    m=np.clip(v/.05,0,1)*.7+np.clip(g/.10,0,1)*.45;m=np.clip(m,0,1);C[n]=m;np.save(f'/tmp/seam{n}.npy',m)
    o=Image.fromarray((255-m*255).astype('uint8')).convert('RGB').crop((0,0,1400,980));d=ImageDraw.Draw(o)
    for q in range(0,700,50):
        c=(120,190,255) if q%100==0 else (215,235,255);d.line([(q*2,0),(q*2,980)],fill=c);d.line([(0,q*2),(1400,q*2)],fill=c);d.text((q*2+2,2),str(q),fill=(255,0,0),font_size=20);d.text((2,q*2+2),str(q),fill=(255,0,0),font_size=20)
    o.save(f'e{n}.png')
