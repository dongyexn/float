# 새 섬 미리 보기 그림(uinote/title/isl/<풍경>-<생김새>_<시각>.webp): 풍경 셋 × 생김새 열하나 + 항구 셋, 50칸 섬 36개.
# 찍기: 빌드한 게임을 열고(window.__NOME=1) __dbg.mkIsl(2, 씨앗) → __CAPSHOT(시각,1500). 씨앗은 title.html의 PSD(풍경,생김새)와 같아야 한다.
#   J 목록·시각(낮 11, 아침 6.5, 저녁 17.9, 밤 21.5)은 아래 ST. gen.js 판이 오르면 PSD의 끝 번호를 올리고 다시 찍는다(그림 = 실제로 만들어지는 섬).
#   50판(2027-01-01): 생김새가 하나라 풍경마다 셋씩 <풍경>-f<번호>, 씨앗 g:<풍경>:free:<번호>:50:50. 번호는 title.html의 PV(건물이 많은 섬으로 고름).
# 자르기·폭포 끝·밤 불빛은 small.py와 같다(play/93-title.js proc도 같은 처리). 쓰는 법: pool.py <찍은 폴더> <낼 폴더>
import sys,os,glob,numpy as np,cv2
from PIL import Image
D,O=sys.argv[1:3];ST=('day','dawn','dusk','night');os.makedirs(O,exist_ok=True)
def night(a):
    c=a[...,:3]/255;L=c@np.array([.3,.59,.11],np.float32);w=np.clip((c[...,0]-c[...,2])*3,0,1)*np.clip((L-.52)/.3,0,1);g=c*w[...,None]
    bl=cv2.GaussianBlur(g,(0,0),3)*1.1+cv2.GaussianBlur(g,(0,0),11)*1.3;c=c*(1-.08*(1-w[...,None]))*np.array([.94,.97,1],np.float32)+bl*np.array([1.,.72,.40],np.float32);a[...,:3]=np.clip(c,0,1)*255;return a
for f in sorted(glob.glob(D+'/*_night.png')):
    t=os.path.basename(f)[:-10];I={s:np.asarray(Image.open(f'{D}/{t}_{s}.png').convert('RGBA')).astype(np.float32) for s in ST};A=I['day']
    n,lb,st,_=cv2.connectedComponentsWithStats((A[...,3]>8).astype(np.uint8));k=1+st[1:,4].argmax()
    big=[i for i in range(1,n) if st[i,4]>.03*st[k,4]]# 군도는 여러 덩이
    x=min(st[i,0] for i in big);y=min(st[i,1] for i in big);x1=max(st[i,0]+st[i,2] for i in big);w=x1-x;M=np.isin(lb,big)
    rock=(A[...,3]>250)&(A[...,0]>A[...,2])&M;b=np.where(rock.sum(1)>12)[0].max();y1=min(A.shape[0],int(b+w*.14));ram=np.clip((y1-np.arange(A.shape[0]))/(w*.17),0,1)[:,None]
    for s,a in I.items():
        a[...,3]*=(cv2.dilate(M.astype(np.uint8),np.ones((5,5)))>0)*ram
        if s=='night':a=night(a)
        i=Image.fromarray(a.round().clip(0,255).astype(np.uint8)).crop((x,y,x1,y1));i=i.resize((1100,round(1100*i.height/i.width)),Image.LANCZOS);i.save(f'{O}/{t}_{s}.webp',quality=80,method=6)
    print(t,i.size,len(big),flush=True)
