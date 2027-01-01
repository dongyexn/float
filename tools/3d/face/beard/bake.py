"""수염 바탕표 굽기: 머리 겉면을 턱 안쪽 한 점(C)에서 본 거리표 → play/36-beard.js의 BRT.
얼굴형(char/nface/nface.json)이 바뀌면 다시 돌린다: python3 face/beard/bake.py"""
import json,base64,re,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__));T=os.path.join(D,'..','..')
q=json.load(open(T+'/char/nface/nface.json'))['head'];d=lambda s,t:np.frombuffer(base64.b64decode(s),t)
piv=np.array([0,1.473,.094]);hs=.907                         # 머리 배율(char.js RZ)을 풀어 얼굴 판 자리로
P=piv+(d(q['p'],'<i2').reshape(-1,3)/16384.-piv)/hs;I=d(q['i'],'<u2').reshape(-1,3).astype(int)
keep=~(((P[I][:,:,0].__abs__()>.352)&(P[I][:,:,2]<.19)).any(1)|((np.hypot(P[I][:,:,0],P[I][:,:,2]-.095)<.092)&(P[I][:,:,1]<.64)).any(1))   # 귀·목은 뺀다
I=I[keep];C=np.array([0,.86,.10]);A,B,E=P[I[:,0]]-C,P[I[:,1]]-C,P[I[:,2]]-C;e1,e2=B-A,E-A
th=np.arange(0,85,2);ph=np.arange(-74,15,2);R=np.full((len(th),len(ph)),np.nan)
for i,a in enumerate(np.radians(th)):
    for j,b in enumerate(np.radians(ph)):
        u=np.array([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)]);h=np.cross(u,e2);det=(e1*h).sum(1);ok=np.abs(det)>1e-12;f=np.where(ok,1/np.where(ok,det,1),0)
        s=-A;x=f*(s*h).sum(1);qv=np.cross(s,e1);y=f*(qv@u);t=f*(e2*qv).sum(1);m=ok&(x>=-1e-6)&(y>=-1e-6)&(x+y<=1+1e-6)&(t>.05)
        if m.any():R[i,j]=t[m].max()
bad=np.isnan(R);print('빈칸',bad.sum(),'범위',np.nanmin(R),np.nanmax(R))
from scipy.interpolate import NearestNDInterpolator
g=np.argwhere(~bad);R[bad]=NearestNDInterpolator(g,R[~bad])(np.argwhere(bad))
from scipy.ndimage import gaussian_filter
full=np.r_[R[:0:-1],R];full=gaussian_filter(full,.6,mode='nearest');R=full[len(th)-1:]
b=base64.b64encode(np.clip(R*65535,0,65535).astype('<u2').tobytes()).decode();p=T+'/play/36-beard.js'
if os.path.exists(p):
    s=open(p,encoding='utf8').read();s=re.sub(r"BRT='[^']*'",lambda m:"BRT='"+b+"'",s);open(p,'w',encoding='utf8').write(s)
print(R.shape,len(b));open('/tmp/w/brt.txt','w').write(b)
