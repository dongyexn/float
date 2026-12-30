# 타이틀용 작은 섬(34~44칸): cap.js로 찍은 낮·아침·저녁·밤을 같은 상자로 잘라 webp로.
# 씨앗: city g:city:round:12:40 · port g:port:bay:22:44 · resort g:resort:bay:5:40 · farm g:farm:oval:33:40 · flat 빈 섬 40칸 (모두 :43)
# 폭포는 섬 바닥 아래에서 흐려지게 자른다. 쓰는 법: small.py <찍은 폴더> <낼 폴더>
import sys,numpy as np,cv2
from PIL import Image
D,O=sys.argv[1:3];ST=('dawn','day','dusk','night')
def night(a):
    c=a[...,:3]/255;L=c@np.array([.3,.59,.11],np.float32);w=np.clip((c[...,0]-c[...,2])*3,0,1)*np.clip((L-.52)/.3,0,1);g=c*w[...,None]
    bl=cv2.GaussianBlur(g,(0,0),3)*1.1+cv2.GaussianBlur(g,(0,0),11)*1.3;c=c*(1-.24*(1-w[...,None]))*np.array([.94,.97,1],np.float32)+bl*np.array([1.,.72,.40],np.float32);a[...,:3]=np.clip(c,0,1)*255;return a
for t in('city','port','resort','farm','flat'):
    I={s:np.asarray(Image.open(f'{D}/{t}_{s}.png').convert('RGBA')).astype(np.float32) for s in ST};A=I['day']
    n,lb,st,_=cv2.connectedComponentsWithStats((A[...,3]>8).astype(np.uint8));k=1+st[1:,4].argmax();x,y,w,h=st[k][:4]
    # 섬 바닥 = 파랗지 않은 불투명 점의 맨 아래
    rock=(A[...,3]>250)&(A[...,0]>A[...,2]);ys=np.where(rock.sum(1)>12)[0];b=ys.max()
    y1=min(A.shape[0],int(b+w*.14));ram=np.clip((y1-np.arange(A.shape[0]))/(w*.17),0,1)[:,None]
    for s,a in I.items():
        a[...,3]*=(cv2.dilate((lb==k).astype(np.uint8),np.ones((5,5)))>0)*ram
        if s=='night':a=night(a)
        i=Image.fromarray(a.round().clip(0,255).astype(np.uint8)).crop((x,y,x+w,y1));i=i.resize((1240,round(1240*i.height/i.width)),Image.LANCZOS);i.save(f'{O}/{t}_{s}.webp',quality=82,method=6)
    print(t,i.size,round((b-y)/(y1-y),3))
