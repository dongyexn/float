"""머리 4차: 본편 원형(v398)의 두상 겉면을 방향별 반지름으로 직접 떠서, 각진 면만 매끈하게 편 것 + 볼살 조금.
원형 메시 → 광선 → 구면 가우스(얼굴 가운데는 좁게) → 새 사각 격자"""
import numpy as np,json,os
from scipy.spatial import cKDTree
from body2 import ss
from hd_v1 import cubesphere
OH=.853;C0=np.array([0,.5223+.5*OH,-.012]);RATIO=1.69;Y0=.568;H=Y0/(RATIO-1)*1.0;S=H/OH;ZO=.004
LOW=float(os.environ.get('LOW',.10));WD=float(os.environ.get('WD',.0175));HL=.26   # 하관: h<HL를 LOW만큼 눌러 짧게, 볼 옆 너비 WD
CK=.0150          # 볼살(머리 높이 비율)
lowf=lambda h:LOW*(np.maximum(HL-h,0)**1.5)/np.sqrt(HL)      # 끌어올릴 양(높이 비율). 입께는 조금, 턱 밑은 많이
Y0-=float(lowf(np.array(.0)))*H                             # 턱은 목 위 그대로, 머리가 그만큼 내려온다
HO=np.array([0,Y0+.5*H,ZO])
_f='/tmp/oldhead_r.npz'
def _raw():
    D=json.load(open('/tmp/d398.json'));x=[r for r in D['nude']['R'] if r['n']=='chrBody'][0];P=np.array(x['A']['position']).reshape(-1,3)-[0,0,.094];F=np.array(x['I']).reshape(-1,3)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as cc
    q=np.round(P*1e4).astype(int);_,ix,iv=np.unique(q,axis=0,return_index=True,return_inverse=True);G=ix[iv.ravel()][F]
    _,l=cc(coo_matrix((np.ones(len(G)*3),(G.ravel(),G[:,[1,2,0]].ravel())),shape=(len(P),)*2),directed=False)
    top=l[np.argmax(P[:,1])];T=P[G[(l[G[:,0]]==top)&(P[G][:,:,1].max(1)>.45)]]
    n=16000;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);t=np.pi*(1+5**.5)*i;d=np.stack([np.sin(ph)*np.cos(t),np.cos(ph),np.sin(ph)*np.sin(t)],1);d=np.concatenate([d,d*[-1,1,1]])
    r=np.zeros(len(d));A=T[:,0]-C0;e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0]
    for s in range(0,len(d),500):
        w=d[s:s+500][:,None];h=np.cross(w,e2[None]);a=(h*e1).sum(-1);a=np.where(np.abs(a)<1e-12,1e-12,a);u=-(h*A).sum(-1)/a;q=np.cross(-A,e1);v=(w*q).sum(-1)/a;t=(e2*q).sum(-1)/a;ok=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0002)&(t>1e-3);r[s:s+500]=np.where(ok,t,9).min(1)
    p=C0+d*r[:,None];fl=(d[:,1]<0)&((p[:,1]<.5235)|(r>5));r[fl]=(C0[1]-.5228)/-d[fl,1]     # 목이 이어지던 밑면은 평평하게 막는다
    np.savez(_f,d=d,r=r);return d,r
_d,_r=(lambda z:(z['d'],z['r']))(np.load(_f)) if os.path.exists(_f) else _raw()
_t=cKDTree(_d)
def _g(d,R):
    d=np.asarray(d,float);fr=np.clip(d@np.array([0,-.30,.954]),-1,1);sg=np.deg2rad(5.0-2.6*ss(.86,.985,fr));o=np.zeros(len(d))
    for s in range(0,len(d),4000):
        D_,I=_t.query(d[s:s+4000],700);w=np.exp(-.5*(D_/sg[s:s+4000,None])**2);o[s:s+4000]=(w*R[I]).sum(1)/w.sum(1)
    return o
_r1=_g(_d,_r)          # 펴면서 줄어드는 만큼 되돌린다(뺀 차이를 더한다)
def r0(d):
    """매끈하게 편 원형 반지름(원형 크기)"""
    return _g(d,_r+(_r-_r1)*.9)
g=lambda a,s:np.exp(-(a/s)**2)
def ray(d):return r0(d)*S
def surf(d,lift=0):
    P=HO+d*ray(d)[:,None];q=(P-[0,Y0,ZO])/H;x,h,z=np.abs(q[:,0]),q[:,1],q[:,2];ck=CK*g(x-.285,.125)*g(h-.185,.085)*ss(.0,.20,z)*H
    P[:,0]+=np.sign(P[:,0])*ck*.62;P[:,2]+=ck*.55
    P[:,0]*=1-.045*g(h-.055,.060)*ss(-.1,.15,z);P[:,1]-=.011*g(x,.11)*g(h-.01,.07)*ss(.05,.25,z)*H
    P[:,2]+=(.0085*g(x,.022)*g(h-.268,np.where(h>.268,.040,.024))-.0025*g(h-.385,.060)*(1-ss(.34,.44,x)))*ss(.05,.2,z)*H
    P[:,0]*=1+WD*np.exp(-((h-.16)/.15)**2)*ss(-.25,.05,z);P[:,1]+=lowf(h)*H
    return P+(d*lift if lift else 0)
def head_f(p):
    v=np.asarray(p)-HO;l=np.linalg.norm(v,axis=-1)+1e-9;return l-ray(v/l[...,None])
def normals(d,e=4e-3):
    a=np.cross(d,[0,1.,.013]);a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(d,a);u=lambda v:v/np.linalg.norm(v,axis=1)[:,None];n=np.cross(surf(u(d+a*e))-surf(u(d-a*e)),surf(u(d+b*e))-surf(u(d-b*e)));n*=np.sign((n*d).sum(1))[:,None];return u(n)
def head(n=26):
    d,Q=cubesphere(n);f=np.array([0,-.36,.933]);c=d@f;d=d+f*(.30*ss(.35,1.,c))[:,None]*np.maximum(c,0)[:,None];d/=np.linalg.norm(d,axis=1)[:,None];return surf(d),Q,normals(d)
def _ear():
    """원형 귀(왼쪽) 겉면: 납작한 만큼 편 방향으로 광선을 쏜 반지름"""
    D=json.load(open('/tmp/d398.json'));x=[r for r in D['nude']['R'] if r['n']=='chrBody'][0];P=np.array(x['A']['position']).reshape(-1,3)-[0,0,.094];F=np.array(x['I']).reshape(-1,3)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as cc
    q=np.round(P*1e4).astype(int);_,ix,iv=np.unique(q,axis=0,return_index=True,return_inverse=True);G=ix[iv.ravel()][F];_,l=cc(coo_matrix((np.ones(len(G)*3),(G.ravel(),G[:,[1,2,0]].ravel())),shape=(len(P),)*2),directed=False)
    for k in np.unique(l[G[:,0]]):
        u=np.unique(G[l[G[:,0]]==k])
        if P[u].min(0)[0]>.3 and .6<P[u].min(0)[1]<.8:break
    T=P[G[l[G[:,0]]==k]];c=(P[u].min(0)+P[u].max(0))/2;U,s_,V=np.linalg.svd(P[u]-P[u].mean(0),full_matrices=False);c=P[u].mean(0);h=np.abs((P[u]-c)@V.T).max(0);return T,c,V,h
def ear(n=8):
    d,Q=cubesphere(n);T,c,V,h=_ear();nf=6000;i=np.arange(nf)+.5;ph=np.arccos(1-2*i/nf);t=np.pi*(1+5**.5)*i;e=np.stack([np.sin(ph)*np.cos(t),np.cos(ph),np.sin(ph)*np.sin(t)],1);w=(e*h)@V;A=T[:,0]-c;e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];r=np.zeros(nf)
    for s in range(0,nf,500):
        x=w[s:s+500][:,None];k=np.cross(x,e2[None]);a=(k*e1).sum(-1);a=np.where(np.abs(a)<1e-14,1e-14,a);u=-(k*A).sum(-1)/a;q=np.cross(-A,e1);v=(x*q).sum(-1)/a;tt=(e2*q).sum(-1)/a;ok=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0002)&(tt>1e-3);r[s:s+500]=np.where(ok,tt,-1).max(1)
    tr=cKDTree(e[r>0]);rr=r[r>0]
    def g(q,s,R=rr):D_,I=tr.query(q,160);W=np.exp(-.5*(D_/s)**2);return (W*R[I]).sum(1)/W.sum(1)
    r1=g(e[r>0],.17);R=g(d,.17,rr+(rr-r1)*.9);P=c+((d*R[:,None]*h)@V);P=HO+(P-C0)*S
    if np.linalg.det(V)<0:Q=Q[:,::-1]
    return np.concatenate([P,P*[-1,1,1]]),np.concatenate([Q,(Q+len(P))[:,::-1]])
