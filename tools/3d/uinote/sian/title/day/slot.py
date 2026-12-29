# 빈 섬(flat_*)·빈 자리 윤곽(slot) 그림 만들기: 게임에서 찍은 빈 섬 → 자르기, 윤곽은 OpenCV로 매끈하게 다듬어 점선
import cv2,numpy as np
from PIL import Image
O='/home/claude/float/tools/3d/uinote/title/'
R={n:Image.open(f'/tmp/w/fm_{n}.png').convert('RGBA') for n in('day','dawn','dusk','night')}
b=Image.fromarray((np.array(R['day'])[...,3]>12).astype('uint8')*255).getbbox()
for n,i in R.items():
    i=i.crop(b);h=round(760*i.height/i.width);i=i.resize((760,h),Image.LANCZOS)
    if n=='night':a=np.array(i).astype(float);a[...,:3]*=[.72,.74,.78];i=Image.fromarray(a.astype('uint8'))
    i.save(O+f'flat_{n}.webp',quality=82,method=6)
S=2;W,H=760*S,510*S;m=np.zeros((H,W),np.uint8)
a=np.array(Image.open(O+'city_day.webp').convert('RGBA'))[...,3];a=cv2.resize(a,(int(620*S),int(620*S*a.shape[0]/a.shape[1])));y=(H-a.shape[0])//2;x=(W-a.shape[1])//2;m[y:y+a.shape[0],x:x+a.shape[1]]=a
m=cv2.morphologyEx((m>90).astype(np.uint8)*255,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(321,321)))
h=cv2.convexHull(np.vstack([k for k in cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]]));m[:]=0;cv2.fillPoly(m,[h],255)
m=(cv2.GaussianBlur(m,(0,0),42)>127).astype(np.uint8)*255
c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0].astype(float)
d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[c,c[:1]],axis=0).T))];L=d[-1];n=round(L/(54*S));p=L/n;A=np.zeros((H,W),np.uint8);c2=np.r_[c,c[:1]]
at=lambda s:np.array([np.interp(s%L,d,c2[:,0]),np.interp(s%L,d,c2[:,1])])
for k in range(n):
    q=np.array([at(k*p+u) for u in np.linspace(0,p*.52,24)]);cv2.polylines(A,[np.round(q*16).astype(np.int32)],False,255,9*S,cv2.LINE_AA,4)
fill=cv2.GaussianBlur(m,(0,0),3).astype(float)*.2;al=np.maximum(fill,A.astype(float)*.92)
o=np.dstack([np.full((H,W,3),255,np.uint8),al.astype(np.uint8)]);Image.fromarray(o).resize((760,510),Image.LANCZOS).save(O+'slot.webp',quality=86,method=6)
