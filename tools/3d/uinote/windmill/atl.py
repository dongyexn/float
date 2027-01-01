import re
import cv2,numpy as np,glob,json,os
S={};Lst=[]
src=open('/tmp/w/sp2.py').read();DM={}
for q in re.findall(r'B=(\{.*?\})',src):DM.update(eval(q))
for f in sorted(glob.glob('/tmp/w/sp/*.png')):
    k=os.path.basename(f)[:-4]
    if k=='base' or k.split('_')[0] in 'cafe icecream optician petshop ramen riceMill stationery p28'.split():continue
    a=cv2.imread(f,-1);h,w=a.shape[:2]
    big=w>300;ax,ay=w/2,h*(.68 if big else .72)
    if k[:3] in('p44','p45'):
        q=a.astype(int);a[(q[...,2]-q[...,0]<45)&(np.arange(h)[:,None]<128)]=0;a[:,:68]=0;a[:,83:]=0
    m=(a[...,3]>24).astype(np.uint8)
    n,lb,st,ce=cv2.connectedComponentsWithStats(m,connectivity=8)
    keep=np.zeros_like(m)
    for i in range(1,n):
        x,y,ww,hh,ar=st[i]
        edge=x==0 or x+ww==w or y==0 or y+hh==h
        if edge and not (x<ax<x+ww and y+hh>ay-25):continue
        if big and y+hh<150:continue
        if ar<4 or (k[:3] in('p44','p45') and y+hh<128):continue
        if (not big and (ce[i][1]>ay+24 or y>ay+12)) or (big and y>ay+20 and y+hh==h):continue
        if not big and (x+ww<12 or x>w-12):continue
        keep[lb==i]=1
    if big and keep.any():
        ids=[i for i in range(1,n) if (keep[lb==i]).any()];mx=max(ids,key=lambda i:st[i][4]);kk,r=k.rsplit('_',1);dw,dd=DM[kk]
        if r=='1':dw,dd=dd,dw
        for i in ids:
            if i==mx:continue
            x,y,ww,hh,ar=st[i];px,py=(x+ww/2-ax)/.72,(y+hh-ay)/.72;u=(px/62.225+py/29.213)/2;v=(py/29.213-px/62.225)/2
            if abs(u)>dw/2+.45 or abs(v)>dd/2+.45:
                if ar>150 and y+hh>200:print('뺌',k,ar,round(u,1),round(v,1))
                keep[lb==i]=0
    if not keep.any():print('빈 그림',k);continue
    keep=cv2.dilate(keep,np.ones((3,3)));a[keep==0]=0
    ys,xs=np.where(a[...,3]>8);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    if x0==0 or y0==0 and 1 or x1==w or y1==h:print('끝에 닿음',k,x0,y0,x1,y1)
    c=a[y0:y1,x0:x1];H,W=c.shape[:2];bits=''
    al=cv2.resize((c[...,3]>60).astype(np.float32),(20,20),interpolation=cv2.INTER_AREA)>.25
    for r in al:bits+='%05x'%int(''.join('1' if q else '0' for q in r),2)
    Lst.append((k.replace('myHome','myhome'),c,round(float(ax-x0),1),round(float(ay-y0),1),bits))
import json as J
t=open('/tmp/w/ed/old.html').read();m=re.search(r'"stair_0":(\[.*?\])',t);q=J.loads(m.group(1));print(q)
import glob as G
pth=[p for p in G.glob('/tmp/claude-tool-results/*/*rpkwun*')][0];from PIL import Image
A=np.array(Image.open(pth).convert('RGBA'));c=cv2.cvtColor(A[q[1]:q[1]+q[3],q[0]:q[0]+q[2]],cv2.COLOR_RGBA2BGRA);Lst.append(('stair_0',c,q[4],q[5],q[6]))
Lst.sort(key=lambda q:-q[1].shape[0])
WA=4096;pages=[];x=y=rh=0;cur=np.zeros((4096,WA,4),np.uint8);nm=lambda:'s%d'%(len(pages)+1)
for k,c,ax,ay,b in Lst:
    h,w=c.shape[:2]
    if x+w>WA:x=0;y+=rh+2;rh=0
    if y+h>2400:pages.append(cur[:y]);cur=np.zeros((4096,WA,4),np.uint8);x=y=rh=0
    cur[y:y+h,x:x+w]=c;S[k]=[x,y,w,h,ax,ay,b,nm()];x+=w+2;rh=max(rh,h)
pages.append(cur[:y+rh])
from PIL import Image
for i,p in enumerate(pages):
    Image.fromarray(cv2.cvtColor(p,cv2.COLOR_BGRA2RGBA)).save(f'/tmp/w/ed/s{i+1}.webp',quality=88,alpha_quality=92,method=5);print(p.shape,os.path.getsize(f'/tmp/w/ed/s{i+1}.webp'))
b=Image.open('/tmp/w/sp/base.png');# 원점 281.1,12.9
b.save('/tmp/w/ed/land3.webp',quality=86,method=5);print(b.size,os.path.getsize('/tmp/w/ed/land3.webp'),b.getbbox())
json.dump(S,open('/tmp/w/ed/S.json','w'),separators=(',',':'));print(len(S))
