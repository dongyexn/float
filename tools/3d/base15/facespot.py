# 얼굴 PNG 국소 손질: 지정 점 둘레에서 (1) 눈꺼풀·눈동자·흰자에 둘러싸인 구멍(피부 비침)·회색 조각 → 흰자,
# (2) 흰자 위 작은 어두운 점 → 흰자, (3) 어두운 선 가장자리 울퉁불퉁 → 열고 닫아 매끈하게
import cv2,numpy as np,sys
from scipy import ndimage as ndi
disk=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def nf(img,bad,good):
  _,(iy,ix)=ndi.distance_transform_edt(~good,return_indices=True); o=img.copy(); o[bad]=img[iy[bad],ix[bad]]; return o
def spot(a,x,y,r=60,k=6):
  sl=(slice(y-r,y+r),slice(x-r,x+r)); s=a[sl].copy(); al=s[...,3]
  lab=cv2.cvtColor(s[...,:3],cv2.COLOR_BGR2LAB).astype(np.float32); L=lab[...,0]; ch=np.hypot(lab[...,1]-128,lab[...,2]-128)
  dark=(al>150)&(L<120); white=(al>200)&(L>185)&(ch<26)
  # 어두운 선 매끈하게(작은 점 제거 포함)
  ds=cv2.morphologyEx(cv2.morphologyEx(dark.astype(np.uint8),cv2.MORPH_OPEN,disk(k)),cv2.MORPH_CLOSE,disk(6))>0
  lb,n=ndi.label(ds); sz=ndi.sum(ds,lb,range(1,n+1)); ds=np.isin(lb,np.where(sz>=150)[0]+1)
  op=(al>200)|ds
  hole=ndi.binary_fill_holes(np.pad(op,1,constant_values=False))[1:-1,1:-1]&~op   # 둘러싸인 구멍
  towhite=(hole|(dark&~ds)|((al>120)&~ds&(L>=120)&(ch<30)&(L<=225)))&~ds
  # 흰자에 닿은 것만(눈 밖 피부 쪽은 건드리지 않음)
  near_w=ndi.binary_dilation(white,iterations=25)
  inner=np.zeros_like(near_w); inner[10:-10,10:-10]=True
  towhite&=near_w&inner
  rgb=s[...,:3].copy()
  wcol=np.median(s[...,:3][white&~towhite&(L>215)],axis=0); rgb[towhite]=wcol
  todark=ds&~dark&inner; rgb=nf(rgb,todark,dark&ds)
  A=al.astype(np.float32); A[towhite|todark]=255
  chg=ndi.binary_dilation(towhite|todark,iterations=1)
  rs=cv2.GaussianBlur(rgb.astype(np.float32),(0,0),0.6); As=cv2.GaussianBlur(A,(0,0),0.6)
  rgb=np.where(chg[...,None],rs,rgb); A=np.where(chg&~(towhite|todark),As,A)
  s[...,:3]=np.clip(rgb,0,255).astype(np.uint8); s[...,3]=np.clip(A,0,255).astype(np.uint8); a[sl]=s
  return a
SPOTS={'T7':[(755,640,6),(1300,635,11)],'T9':[(1300,640,11)],'F7':[(754,590,6),(1303,595,6)]}
if __name__=='__main__':
  D=sys.argv[1] if len(sys.argv)>1 else '.'
  for nm,pts in SPOTS.items():
    a=cv2.imread('%s/%s.png'%(D,nm),cv2.IMREAD_UNCHANGED)
    for x,y,k in pts: a=spot(a,x,y,k=k)
    cv2.imwrite('%s/%s.png'%(D,nm),a,[cv2.IMWRITE_PNG_COMPRESSION,9])
def corner(a,x,y,r=60):
  # 눈꺼풀 아랫선을 직선으로 맞춰(눈동자 왼쪽 윤곽까지) 위 = 눈꺼풀 색, 아래 = 흰자 → 턱·주머니 정리
  sl=(slice(y-r,y+r),slice(x-r,x+r)); s=a[sl].copy(); al=s[...,3]
  lab=cv2.cvtColor(s[...,:3],cv2.COLOR_BGR2LAB).astype(np.float32); L=lab[...,0]; ch=np.hypot(lab[...,1]-128,lab[...,2]-128)
  dark=(al>150)&(L<120); white=(al>200)&(L>185)&(ch<26)
  # 눈동자 왼쪽 윤곽: 아래쪽 행들의 가장 왼쪽 어두운 점(흰자 오른쪽)
  ys=np.arange(r,2*r-5); pts=[]
  for yy in ys:
    w_=np.nonzero(white[yy])[0]
    if not len(w_): continue
    d_=np.nonzero(dark[yy,w_.min():])[0]
    if len(d_): pts.append((yy,d_[0]+w_.min()))
  py,px=np.array(pts).T; ce=np.polyfit(py,px,1)
  # 눈꺼풀 아랫선: 흰자 위쪽 끝(열마다) — 윤곽에서 멀리 떨어진 왼쪽 열들로 직선
  xmax=int(np.polyval(ce,r))-12; lb=[]
  for xx in range(0,xmax):
    w_=np.nonzero(white[:,xx]&(np.arange(2*r)>r-45))[0]
    if len(w_): lb.append((xx,w_.min()))
  lx,ly=np.array(lb).T; keep=lx>=lx.max()-14; cl=np.array([0.0,np.median(ly[keep])])
  Y,X=np.indices(L.shape); xe=np.polyval(ce,Y); yl=np.polyval(cl,X)
  zone=(X<xe-1)&(np.abs(Y-yl)<9)&(X>lx.max()-16)
  tw=zone&dark&(Y>yl+0.5); td=zone&~dark&(Y<=yl-0.5)&(al>100)
  hc=ndi.binary_closing(dark,structure=np.ones((1,31)))&~dark&(Y<r+5)&(Y>r-40)&(al>100)   # 눈꺼풀·눈동자 사이 작은 흰 주머니
  td|=hc
  wcol=np.median(s[...,:3][white&(L>215)],axis=0); dcol=np.median(s[...,:3][dark&zone],axis=0)
  rgb=s[...,:3].astype(np.float32); rgb[tw]=wcol; rgb[td]=dcol
  ch_=ndi.binary_dilation(tw|td,iterations=1); rs=cv2.GaussianBlur(rgb,(0,0),0.7); rgb=np.where(ch_[...,None],rs,rgb)
  s[...,:3]=np.clip(rgb,0,255).astype(np.uint8); s[...,3][tw|td]=255; a[sl]=s; print('corner',int(tw.sum()),int(td.sum())); return a
CORNER={'T7':[(1300,635)],'T9':[(1300,640)]}
if __name__=='__main__':
  for nm,pts in CORNER.items():
    a=cv2.imread('%s/%s.png'%(D,nm),cv2.IMREAD_UNCHANGED)
    for x,y in pts: a=corner(a,x,y)
    cv2.imwrite('%s/%s.png'%(D,nm),a,[cv2.IMWRITE_PNG_COMPRESSION,9])

def gap(a,x,y,r=45):
  # 눈꺼풀·눈동자·흰자로 둘러싸인 틈(피부색·회색 삼각형)과 흰자 안 세로 이음매 → 흰자로 평평하게
  sl=(slice(y-r,y+r),slice(x-r,x+r)); s=a[sl].copy(); al=s[...,3]
  lab=cv2.cvtColor(s[...,:3],cv2.COLOR_BGR2LAB).astype(np.float32); L=lab[...,0]; ch=np.hypot(lab[...,1]-128,lab[...,2]-128)
  dark=(al>150)&(L<120); white=(al>200)&(L>185)&(ch<26)
  reg=ndi.binary_fill_holes(cv2.morphologyEx((dark|white).astype(np.uint8),cv2.MORPH_CLOSE,disk(9))>0)
  fix=reg&~dark&~ndi.binary_dilation(dark,iterations=1)&~ndi.binary_dilation(~reg,iterations=4)
  wcol=np.median(s[...,:3][white&(L>215)],axis=0)
  rgb=s[...,:3].astype(np.float32); m=cv2.GaussianBlur(fix.astype(np.float32),(0,0),0.8)
  rgb=rgb*(1-m[...,None])+wcol*m[...,None]
  s[...,:3]=np.clip(rgb,0,255).astype(np.uint8); s[...,3]=np.maximum(al,(m*255).astype(np.uint8)); a[sl]=s; return a
GAP={'F7':[(752,582),(1305,588)]}
if __name__=='__main__':
  for nm,pts in GAP.items():
    a=cv2.imread('%s/%s.png'%(D,nm),cv2.IMREAD_UNCHANGED)
    for x,y in pts: a=gap(a,x,y)
    cv2.imwrite('%s/%s.png'%(D,nm),a,[cv2.IMWRITE_PNG_COMPRESSION,9])
