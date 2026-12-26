"""p_<얼굴>.npz(cut.py) → parts.json: 부위마다 1024×768 자리의 [x,y,w,h, webp]. 눈 윗선·눈썹 아랫선도 같이 재 둔다"""
from cut import *
from blush import *
import base64,json,sys
FIXPUT=put
OUT=sys.argv[1] if len(sys.argv)>1 else 'parts.json'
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
for k in KEEP:
    z,E2=fix(k);z.update({'e'+s:E2[s] for s in E2})     # 잘못 오린 눈·뭉개진 눈동자 고침
    for t in('eL','eR'):
        if t in z:put(k,t,z[t],'top')
    for t in('bL','bR'):
        if t in z:put(k,t,z[t],'bot')
    if 'mo' in z:put(k,'m',z['mo'])
    for t,p in soft(k,z).items():put(k,t,p)             # 홍조는 가장자리로 갈수록 옅어지게
    # 윙크 얼굴: 뜬 눈·감은 눈을 각각 한 쌍으로
    if k in('M46','F16','F21'):
        o,c=('eL','eR') if k!='F21' else ('eR','eL')
        for n,t in((k+'o',o),(k+'c',c)):
            u='eR' if t=='eL' else 'eL';q=pair(z[t],E[k+t[1]],k) if n[-1]=='o' else mirx(z[t])
            put(n,t,z[t],'top');put(n,u,q,'top')
# 속눈썹 없는 얼굴의 반짝 눈: M44 눈에 F15의 별 눈동자
z=load('M44');d=load('F15')['eL'];ed=E['F15L']
for s in 'LR':
    p,e=z['e'+s],E['M44'+s];I,lid=inner(p,e,8,.95);put('M44s','e'+s,FIXPUT(p,e,samp(flat(d),ed,e),I&~lid),'top')
# 안 쓰는 조각은 싣지 않는다(cut/use.json: 화면·표정·모음에서 쓰는 것)
import os
if os.path.exists('use.json'):
    U=json.load(open('use.json'));P={k:{t:v for t,v in p.items() if k+t in U} for k,p in P.items()};P={k:p for k,p in P.items() if p}
json.dump(P,open(OUT,'w'),separators=(',',':'));import os;print(len(P),sum(len(v) for v in P.values()),os.path.getsize(OUT)//1024,'KB')
