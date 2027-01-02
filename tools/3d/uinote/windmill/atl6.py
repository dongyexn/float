import cv2,numpy as np,glob,os,json
from PIL import Image
DM={'bgMill':(3,3),'bgCafe':(3,2),'bgShop':(4,2),'observatory':(2,2),'cpGlamp':(2,2),'cpFire':(2,2),'cpPlay':(2,2),'bgHerb':(4,3)};S={};Q=[]
for f in sorted(glob.glob('/tmp/w/sp6/*.png')):
    k=os.path.basename(f)[:-4];kk,r=k.rsplit('_',1);a=cv2.imread(f,-1);h,w=a.shape[:2];big=w>300;ax,ay=w/2,h*(.68 if big else .72)
    if kk=='p94':
        q=a.astype(int);a[(q[...,1]>q[...,2]+12)&(q[...,1]>q[...,0]+40)]=0
    m=(a[...,3]>24).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=8);keep=np.zeros_like(m);dw,dd=DM.get(kk,(1,1))
    if r in '13':dw,dd=dd,dw
    for i in range(1,n):
        x,y,ww,hh,ar=st[i];px,py=(x+ww/2-ax)/.72,(y+hh-ay)/.72
        if big:
            u=(px/62.225+py/29.213)/2;v=(py/29.213-px/62.225)/2;ok=ar==st[1:,4].max() or (-dw/2-.2<u<dw/2+.3 and -dd/2-.2<v<dd/2+.3 and y>30) or (kk=='cpFire' and abs(px)<140 and y>ay-170)
        else:ok=abs(px)<60 and (ar>200 or kk=='p93' and abs(py)<50)
        if ok:keep[lb==i]=1
    keep=cv2.dilate(keep,np.ones((3,3)));a[keep==0]=0
    if kk=='p94':# 물에 잠긴 밑이 잘려 비어 보인다: 배 안쪽을 나무색으로 메운다
        b=(a[...,3]>60).astype(np.uint8);b[:int(ay)-22]=0;cs,_=cv2.findContours(cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((9,9))),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cs,key=cv2.contourArea);hu=np.zeros_like(b);cv2.fillPoly(hu,[cv2.convexHull(c)],1);hu=(hu==1)&(a[...,3]<200);a[hu]=(74,128,176,255)
    ys,xs=np.where(a[...,3]>8);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;c=a[y0:y1,x0:x1]
    al=cv2.resize((c[...,3]>60).astype(np.float32),(20,20),interpolation=cv2.INTER_AREA)>.25;bits=''.join('%05x'%int(''.join('1' if q else '0' for q in r_),2) for r_ in al)
    Q.append((k,c,round(float(ax-x0),1),round(float(ay-y0),1),bits));print(k,c.shape[:2])
Q.sort(key=lambda q:-q[1].shape[0]);cur=np.zeros((1400,2048,4),np.uint8);x=y=rh=0
for k,c,ax,ay,b in Q:
    h,w=c.shape[:2]
    if x+w>2048:x=0;y+=rh+2;rh=0
    cur[y:y+h,x:x+w]=c;S[k]=[x,y,w,h,ax,ay,b,'s2'];x+=w+2;rh=max(rh,h)
Image.fromarray(cv2.cvtColor(cur[:y+rh],cv2.COLOR_BGRA2RGBA)).save('/tmp/w/ed6/s2.webp',quality=88,alpha_quality=92,method=5);json.dump(S,open('/tmp/w/ed6/S2.json','w'))
p=cur[:y+rh].astype(float);al=p[...,3:]/255;cv2.imwrite('/tmp/w/ed6/s2v.jpg',p[...,:3]*al+np.array([90,190,120])*(1-al))
