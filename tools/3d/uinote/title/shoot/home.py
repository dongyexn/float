# 타이틀 첫 화면의 섬 = 풍차섬(gen.js HANDL, 씨앗 g:resort:hand:1:50:43). 봄, 낮·아침·저녁·밤.
# 배치를 바꾸면 여기로 타이틀 네 장과 링크 그림을 같이 다시 찍는다(2026-12-31):
#  1) mkplay.py → tsrv.py --hash '#still-pv' → og 가지 tools/icon/og/cap.js를 넣고 __TT(11,{w:2100,h:1950,f:15,el:28,sea:0,d:98,y:-1,rm:[[21.06,32.02]]}) → day.png
#  2) block3d.html bgMill 날개의 k<4를 잠깐 k<0으로 바꿔 다시 띄우고 낮 11·아침 6.5·저녁 17.9·밤 21.5 → nb_day·nb_dawn·nb_dusk·nb_night.png (끝나면 되돌린다)
#  3) python3 home.py <찍은 폴더> <낼 폴더> → home_*.webp. 날개는 title.html이 따로 돌리므로 자르는 상자는 날개 있는 day.png로 잡는다(축 왼쪽 48%, 위 9.88%)
#  4) 링크 그림: og 가지의 bank.py day.png → 잘라 mini_day.webp → og.py → icons/og.jpg
# DK(등불로 보지 않을 자리)는 배치마다 밤 그림을 보고 고친다.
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
DK=np.ones(d.shape[:2],np.float32);DK[640:712,1245:1366]=0;DK[1000:1150,440:640]=0# 밝은 나무 부두와 가로등 옆 흙벽은 등불이 아니다
def night(a):
    c=a[...,:3]/255;L=c@np.array([.3,.59,.11],np.float32);w=np.clip((c[...,0]-c[...,2])*3,0,1)*np.clip((L-.52)/.3,0,1);w=w*DK;g=c*w[...,None]
    bl=cv2.GaussianBlur(g,(0,0),3)*1.1+cv2.GaussianBlur(g,(0,0),11)*1.3;c=c*(1-.24*(1-w[...,None]))*np.array([.94,.97,1],np.float32)+bl*np.array([1.,.72,.40],np.float32);a[...,:3]=np.clip(c,0,1)*255;return a
b=Image.fromarray(d[...,3].astype(np.uint8)).point(lambda v:255*(v>4)).getbbox()
for s in('day','dawn','dusk','night'):
    a=fall(rd('nb_'+s));a=night(a) if s=='night' else a;i=Image.fromarray(a.round().clip(0,255).astype(np.uint8))
    i=i.crop(b);i.resize((1400,round(1400*i.height/i.width)),Image.LANCZOS).save(f'{O}/home_{s}.webp',quality=84,method=6);print(s,i.size)
