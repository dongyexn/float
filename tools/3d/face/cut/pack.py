"""p_<얼굴>.npz(cut.py) → parts.json: 부위마다 1024×768 자리의 [x,y,w,h, webp]. 눈 윗선·눈썹 아랫선도 같이 재 둔다"""
from cut import *
import base64,json,sys
OUT=sys.argv[1] if len(sys.argv)>1 else 'parts.json'
mir=lambda p:p[:,::-1].copy()
P={}
def half(p):
    f=p.astype(np.float32);a=f[...,3:]/255;q=np.concatenate([f[...,:3]*a,a],2);q=cv2.resize(q,(1024,768),interpolation=cv2.INTER_AREA);A=q[...,3:]
    # 투명한 곳에도 가까운 색을 채워 테두리가 어두워지지 않게
    b=cv2.GaussianBlur(q,(0,0),2.2);rgb=np.where(A>.02,q[...,:3]/np.maximum(A,1e-4),b[...,:3]/np.maximum(b[...,3:],1e-5));return np.concatenate([rgb,A*255],2).clip(0,255).round().astype(np.uint8)
def put(k,t,p,prof=None):
    h=half(p);ys,xs=np.nonzero(h[...,3]>3)
    if len(ys)<20:return
    x0,x1,y0,y1=max(0,xs.min()-2),min(1024,xs.max()+3),max(0,ys.min()-2),min(768,ys.max()+3);c=h[y0:y1,x0:x1]
    ok,b=cv2.imencode('.webp',cv2.cvtColor(c,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,86]);e=[int(x0),int(y0),int(x1-x0),int(y1-y0),base64.b64encode(b).decode()]
    if prof:
        m=h[...,3]>110;L=[]
        for x in range(0,1024,16):
            q=np.nonzero(m[:,x:x+16].any(1))[0];L.append(-1 if len(q)<2 else int(q.min() if prof=='top' else q.max()))
        e.append(L)
    P.setdefault(k,{})[t]=e
def fillk(p,holes):
    """눈이 가리던 자리도 볼 색을 옅게 이어 붙인다"""
    H=cv2.dilate(holes.astype(np.uint8),EL(7))>0;f=p.astype(np.float32);a=f[...,3]/255;w=(~H).astype(np.float32);S=34
    s=lambda z:cv2.GaussianBlur(cv2.resize(z,(512,384),interpolation=cv2.INTER_AREA),(0,0),S/4)
    W=s(w)+1e-4;A=s(a*w)/W;C=np.stack([s(f[...,i]*a*w)/(s(a*w)+1e-5) for i in range(3)],2);A=cv2.resize(A,(2048,1536));C=cv2.resize(C,(2048,1536));A*=np.clip(cv2.resize(W,(2048,1536))*2.2,0,1)
    o=f.copy();o[...,:3][H]=C[H];o[...,3][H]=A[H]*255;m=cv2.GaussianBlur(H.astype(np.float32),(0,0),6)[...,None]
    r=np.concatenate([o[...,:3],o[...,3:]],2);r[...,3]=np.where(H,o[...,3],f[...,3]);return r.clip(0,255).astype(np.uint8)
CLEAN={'F07':'R','M46':'R','U11':'R','F39':'R','F41':'R','F28':'R','U23':'R','U01':'R','U03':'L','U18':'R','F40':0}
for k in KEEP:
    z=dict(np.load(f'p_{k}.npz'));eye=np.zeros((1536,2048),bool)
    for t in('eL','eR'):
        if t in z:eye|=z[t][...,3]>40;put(k,t,z[t],'top')
    for t in('bL','bR'):
        if t in z:put(k,t,z[t],'bot')
    if 'mo' in z:put(k,'m',z['mo'])
    if k in('U09','M46') and 'ex' in z:z['ex'][:760,:,3]=0
    if 'ex' in z and (z['ex'][...,3]>40).sum()>250:put(k,'x',z['ex'])
    for t in('kL','kR'):
        if t in z:z[t]=fillk(z[t],eye);put(k,t,z[t])
    if 'kW' in z:put(k,'kW',fillk(z['kW'],eye))
    s=CLEAN.get(k)
    if s:a='k'+s;b='kL' if s=='R' else 'kR';put(k+'*',a,z[a]);put(k+'*',b,mir(z[a]))
    # 윙크 얼굴: 뜬 눈·감은 눈을 각각 한 쌍으로
    if k in('M46','F16','F21'):
        o,c=('eL','eR') if k!='F21' else ('eR','eL')
        for n,t in((k+'o',o),(k+'c',c)):
            u='eR' if t=='eL' else 'eL';put(n,t,z[t],'top');put(n,u,mir(z[t]),'top')
json.dump(P,open(OUT,'w'),separators=(',',':'));import os;print(len(P),sum(len(v) for v in P.values()),os.path.getsize(OUT)//1024,'KB')
