# 카메라 자동 맞춤: 머리카락을 뺀 얼굴·몸이 시안과 가장 잘 겹치는 각도를 찾는다
import subprocess,json,sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
b={"mv":"stand","dress":True,"head":"hair","hs":"hair","face":"F12"}
def ren(L):
    sh=[]
    for i,(ry,rx,cx,cy,h) in enumerate(L):
        s=dict(ry=float(ry),rx=float(rx));s.update(b if i==0 else {});sh.append([s,0,[float(cx),float(cy),0],float(h)])
    subprocess.run(['timeout','280','python3','/home/claude/new/zs.py','/tmp/cf.png',json.dumps(sh),'4'],cwd='/home/claude/new',check=True,stdout=subprocess.DEVNULL)
    im=Image.open('/tmp/cf.png').convert('RGB');return [im.crop((i%4*700,i//4*700,i%4*700+700,i//4*700+700)).resize((384,384),1).crop((48,0,336,384)) for i in range(len(L))]
hairm=lambda a:(a.mean(2)<118)&(a[...,0]>=a[...,2]-4)&(a[...,0]-a[...,2]<70)
def lo(n,r):
    n,r=np.asarray(n).astype(float),r;m=~(G((hairm(n)|hairm(r)).astype(float),2)>.15);bg=(n.min(2)>200)&(r.min(2)>195);m&=~bg
    d=np.abs(np.stack([G(n[...,i]-r[...,i],1.0) for i in range(3)],-1)).mean(2);y=np.arange(384)[:,None];return (d*m).sum()/ (m.sum()+500)
st={'F':[0,0.02,0,.746,.823],'B':[3.14159,.02,0,.746,.823],'T':[0,.70,0,.70,.84],'S':[-1.45,.08,0,.746,.823]};rng=np.random.default_rng(1);out={}
for k in sys.argv[1]:
    r=np.asarray(Image.open(f'ref/h{k}.png').convert('RGB').resize((288,384),1)).astype(float);x=np.array(st[k]);sg=np.array([.06 if k=='S' else .004,.12 if k=='T' else .05,.01,.05,.04]);best=1e9
    for it in range(9):
        L=[x]+[x+rng.normal(size=5)*sg for _ in range(15)];v=np.array([lo(n,r) for n in ren(L)]);o=np.argsort(v);x=np.mean([L[i] for i in o[:3]],0) if v[o[0]]>=best-.02 else L[o[0]];
        if v[o[0]]<best:best=v[o[0]];xb=np.array(L[o[0]])
        x=.5*x+.5*xb;sg=sg*.72
    out[k]=[round(float(q),4) for q in xb];print(k,round(best,2),out[k],flush=True)
    d=json.load(open('cams.json')) if __import__('os').path.exists('cams.json') else {};d[k]=out[k];json.dump(d,open('cams.json','w'))
