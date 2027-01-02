# 타이틀 첫 화면의 섬 = 풍차섬(gen.js HANDL, 씨앗 g:resort:hand:1:50:43). 봄, 낮·아침·저녁·밤.
# 배치를 바꾸면 여기로 타이틀 네 장과 링크 그림을 같이 다시 찍는다(2027-01-02, 19x17칸·새 풍차):
#  1) mkplay.py → python3 uinote/title/shoot/fw.py (폭포를 둑까지 넓힘, play.html만 고친다) → tsrv.py → tools/icon/og/cap.js를 넣고
#     __TT(11,{w:2100,h:1950,f:15,el:28,sea:0,d:98,y:-1,rm:[[35.02,24.06],[18.94,33.02],[21.06,33.02]]}) → day.png (rm = 폭포 끝 돌. 한 장마다 서버를 새로 띄운다 — 메모리)
#  2) mkplay.py → fw.py nb (날개·축머리도 뺌) → 낮 11·아침 6.5·저녁 17.9·밤 21.5 → nb_day·nb_dawn·nb_dusk·nb_night.png
#  3) python3 home.py <찍은 폴더> <낼 폴더> → home_*.webp + mini_day.webp(링크 그림용, 날개 있음). 마지막에 mkplay.py로 play.html을 되돌린다
#  4) 날개 축: window.__PX(18.5,4.16,19.21)과 그 자리에서 x·y로 한 칸 간 점 → title.html의 .ml left·top·matrix. 섬 그림 비율이 바뀌면 aspect-ratio와 .hw inset도
#  5) mini_day.webp → tools/icon/og/ → python3 tools/icon/og/og.py → icons/og.jpg
# DK(등불로 보지 않을 자리)는 배치마다 밤 그림을 보고 고친다.
import sys,cv2,numpy as np
from PIL import Image
D,O=sys.argv[1:3];rd=lambda s:cv2.imread(f'{D}/{s}.png',-1).astype(np.float32);B=(249,262,1914,1576)# 날개가 도는 꼭대기까지 넣은 상자
N=rd('nb_night');W=[(396,1024,-1),(1664,1162,1)]# 폭포가 둑과 만나는 모서리: 뒤쪽 흰 벽이 비친다 → 그 줄의 물빛을 이어 바른다
def edge(o):
    a=o.copy()
    for cx,cy,g in W:
        for y in range(cy-12,cy+34):
            xs=np.arange(cx-10,cx+12) if g<0 else np.arange(cx+11,cx-11,-1);b,G,r=N[y,xs,0],N[y,xs,1],N[y,xs,2];m=(r>30)&(b>r*.72)&(G>=r*.98)
            if not m.any():continue
            k=np.where(m)[0];s=max(0,k[0]-2);a[y,xs[max(0,k[0]-1):k[-1]+2]]=o[y,xs[s]]
        y0,y1,x0,x1=cy-14,cy+36,cx-12,cx+14;ch=np.abs(a[y0:y1,x0:x1]-o[y0:y1,x0:x1]).max(2)>1;f=cv2.GaussianBlur(a[y0:y1,x0:x1],(1,7),0);a[y0:y1,x0:x1][ch]=f[ch]
    return a
DK=np.ones(N.shape[:2],np.float32);DK[930:1060,1480:1700]=0# 밝은 나무 나루는 등불이 아니다
def night(a):
    c=a[...,:3]/255;L=c@np.array([.3,.59,.11],np.float32);w=np.clip((c[...,0]-c[...,2])*3,0,1)*np.clip((L-.52)/.3,0,1);w=w*DK;g=c*w[...,None]
    bl=cv2.GaussianBlur(g,(0,0),3)*1.1+cv2.GaussianBlur(g,(0,0),11)*1.3;c=c*(1-.24*(1-w[...,None]))*np.array([.94,.97,1],np.float32)+bl*np.array([1.,.72,.40],np.float32);a[...,:3]=np.clip(c,0,1)*255;return a
for s,n in(('nb_day','home_day'),('nb_dawn','home_dawn'),('nb_dusk','home_dusk'),('nb_night','home_night'),('day','mini_day')):
    a=edge(rd(s))[...,[2,1,0,3]];a=night(a) if 'night' in s else a;i=Image.fromarray(a.round().clip(0,255).astype(np.uint8)).crop(B)
    i.resize((1400,round(1400*i.height/i.width)),Image.LANCZOS).save(f'{O}/{n}.webp',quality=84,method=6);print(n,i.size)
