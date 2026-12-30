# 타이틀 첫 화면의 섬 = 사용자가 놓은 '손바닥 섬'(og 가지 tools/icon/og/mini.md, 씨앗 7003). 봄, 낮·아침·저녁·밤.
# og 가지에 mini.patch를 입힌 작업 폴더에서 __TT(t,{w:2100,h:1950,f:15,el:28,sea:0,d:98,y:-1,rm:[[21.06,32.02]]})로 찍은 네 장을 받는다.
# 폭포 틈 메우기는 bank.py와 같다. 둑 가르기는 낮 그림으로 한 번만 하고 네 장에 같이 쓴다. 쓰는 법: home.py <찍은 폴더> <낼 폴더>
import sys,cv2,numpy as np
from PIL import Image
D,O=sys.argv[1:3];rd=lambda s:cv2.imread(f'{D}/{s}.png',-1).astype(np.float32);d=rd('day');B,G,R=d[...,0],d[...,1],d[...,2]
bank=((B<.72*R)&(np.maximum(R,G)>70)&(d[...,3]>200)).astype(np.uint8);bank=cv2.morphologyEx(bank,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(np.float32)
bank[1026:,:464]=0;bank[1046:]=0;bank=cv2.GaussianBlur(bank,(3,3),0);SO=(d[...,3]>229)&(R>B)
def fall(o):
    a=o.copy();mir=lambda y,ax,xs:o[y,np.where(xs>ax,2*ax-xs,xs)]
    for y in range(984,1500):
        end=465.5+(y-984)*.004;xs=np.arange(426,int(end)+1);k=np.clip((y-1014)/22,0,1);k=k*k*(3-2*k);c=mir(y,429,xs)*(1-k)+mir(y,447,xs)*k
        m=(np.clip((xs-426)/4,0,1)*np.clip((y-984)/5,0,1)*np.clip(end-xs+.5,0,1)*(1-bank[y,xs]))[:,None];ca=c[:,3:]/255;ba=o[y,xs][:,3:]/255
        if y>=1046:
            mix=np.concatenate([c[:,:3]*ca+o[y,xs][:,:3]*(1-ca),np.full_like(ca,255)],1);c=np.where(SO[y,xs][:,None],mix,np.where(ba>=ca,o[y,xs],c))
        a[y,xs]=o[y,xs]*(1-m)+c*m
    return a[...,[2,1,0,3]]
DK=np.ones(d.shape[:2],np.float32);DK[815:905,843:1004]=0# 밝은 나무다리는 등불이 아니다
def night(a):
    c=a[...,:3]/255;L=c@np.array([.3,.59,.11],np.float32);w=np.clip((c[...,0]-c[...,2])*3,0,1)*np.clip((L-.52)/.3,0,1);w=w*DK;g=c*w[...,None]
    bl=cv2.GaussianBlur(g,(0,0),3)*1.1+cv2.GaussianBlur(g,(0,0),11)*1.3;c=c*(1-.24*(1-w[...,None]))*np.array([.94,.97,1],np.float32)+bl*np.array([1.,.72,.40],np.float32);a[...,:3]=np.clip(c,0,1)*255;return a
b=None
for s in('day','dawn','dusk','night'):
    a=fall(rd(s));a=night(a) if s=='night' else a;i=Image.fromarray(a.round().clip(0,255).astype(np.uint8))
    b=b or i.getchannel('A').point(lambda v:255*(v>4)).getbbox();i=i.crop(b);i.resize((1400,round(1400*i.height/i.width)),Image.LANCZOS).save(f'{O}/home_{s}.webp',quality=84,method=6);print(s,i.size)
