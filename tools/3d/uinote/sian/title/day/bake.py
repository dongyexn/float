# 구운 그림을 자르고(모든 시각 같은 상자) webp로. 밤은 등불만 살짝 번지게
import numpy as np,cv2,glob,os
from PIL import Image
D='/tmp/w/day/';O='/tmp/w/art10/';os.makedirs(O,exist_ok=True)
def box(L):
    b=None
    for p in L:
        q=Image.open(p).convert('RGBA').getchannel('A').point(lambda v:255*(v>8)).getbbox();b=q if b is None else (min(b[0],q[0]),min(b[1],q[1]),max(b[2],q[2]),max(b[3],q[3]))
    return b
def night(i,k):
    a=np.asarray(i).astype(np.float32);c=a[...,:3]/255;A=a[...,3:]/255;L=c@np.array([.3,.59,.11],np.float32);w=np.clip((c[...,0]-c[...,2])*3,0,1)*np.clip((L-.52)/.3,0,1);g=c*w[...,None]
    bl=cv2.GaussianBlur(g,(0,0),3)*1.1+cv2.GaussianBlur(g,(0,0),11)*1.3;c=c*(1-.24*k*(1-w[...,None]))*np.array([1-.06*k,1-.03*k,1],np.float32)+bl*np.array([1.,.72,.40],np.float32)*k;a[...,:3]=np.clip(c,0,1)*255;return Image.fromarray(a.round().astype(np.uint8))
R={}
L=sorted(glob.glob(D+'i[01][0-9].png'));b=box(L);NK=[1,1,.35,0,0,0,0,0,0,.0,.6,1,1]
for k,p in enumerate(L):
    i=Image.open(p).convert('RGBA').crop(b);i=night(i,NK[k]) if NK[k] else i;i.save(O+f'i{k:02d}.webp',quality=80,method=6)
R['city']=(b[2]-b[0])/(b[3]-b[1])
ST=('dawn','day','dusk','night')
for t in('port','resort','farm'):
    L=[D+f'{t}_{s}.png' for s in ST];b=box(L);R[t]=(b[2]-b[0])/(b[3]-b[1])
    for s,p in zip(ST,L):
        i=Image.open(p).convert('RGBA').crop(b);i=night(i,1) if s=='night' else i;i.resize((760,round(760/R[t])),Image.LANCZOS).save(O+f'{t}_{s}.webp',quality=80,method=6)
for n,w in(('la',1150),('lb',1150),('c0',420),('c1',420),('c2',420),('c3',420)):
    L=[D+f'{n}_{s}.png' for s in ST];w0=Image.open(L[0]).size;I=[Image.open(p).convert('RGBA').resize(w0,Image.LANCZOS) for p in L]
    b=None
    for i in I:
        q=i.getchannel('A').point(lambda v:255*(v>8)).getbbox();b=q if b is None else (min(b[0],q[0]),min(b[1],q[1]),max(b[2],q[2]),max(b[3],q[3]))
    R[n]=(b[2]-b[0])/(b[3]-b[1])
    for s,i in zip(ST,I):i.crop(b).resize((w,round(w/R[n])),Image.LANCZOS).save(O+f'{n}_{s}.webp',quality=88,method=6)
G='/tmp/w/gm/'
for V,PX in((1,'s'),(2,'w')):
  GV=G+f'v{V}/'
  for n in 'mabcs':
      w=dict(m=1100,s=240).get(n,400);d=np.asarray(Image.open(GV+f'g1{n}.png').convert('RGBA')).astype(np.float32)
      for s in ST:
          a=d if s=='day' else np.asarray(Image.open(GV+f'{s}_{n}.png').convert('RGBA')).astype(np.float32)
          if s=='dusk':a=a*.35+d*.65
          if s=='dawn':a=a*.5+d*.5
          if s=='night':a=a*np.array([.88,.88,.92,1],np.float32)
          i=Image.fromarray(a.round().astype(np.uint8));i.resize((w,round(i.height*w/i.width)),Image.LANCZOS).save(O+f'{PX}{n}_{s}.webp',quality=86,method=6)
for k in('body','rays','full','cres'):Image.open(D+f'so_{k}.png').resize((288,288),Image.LANCZOS).save(O+f'os_{k}.webp',quality=90,method=6)
for p in glob.glob(O+'o[sm][123].webp'):os.remove(p)
for q in('sun','ray','moon'):
    if os.path.exists(O+q+'.webp'):os.remove(O+q+'.webp')
import json;json.dump(R,open(O+'r.json','w'));print(R,sum(os.path.getsize(p) for p in glob.glob(O+'*.webp'))/1e6)
