"""긴 염주(승복, 2026-12-31): 목에 걸어 배까지 내려오는 알 줄. 겉옷마다 그 겉면에 당겨 얹은 줄(steth.py path)에 알을 고르게 꿴다. 알 하나는 한 무게로 움직여 찌그러지지 않는다.
   결과: n1game.json의 tie['염주|겉옷/알'|'/술']. 실행: python3 beads.py (jacket.py 뒤). 모두 사각형"""
import steth as S,numpy as np,json
from steth import *
RB=.0092;NB=53   # 알 수도 옷과 상관없이 같다
S.HALF=[(.0001,.4060,0),(.0230,.4180,0),(.0420,.4480,0),(.0560,.4850,0),(.0670,.5250,0),(.0735,.5560,.10),(.0750,.5760,.35),(.0730,.5900,.75),(.0700,.5915,1.15),(2.10,.5980,2),(2.45,.5930,2),(2.78,.5890,2),(np.pi,.5880,2)];S.r0=RB
def ball(c,r,ax,n=8,k=6):
    ax=un(ax);u=un(np.cross(ax,[.3,.2,1.]));v=np.cross(ax,u);t=np.arange(n)/n*2*np.pi;return [c+ax*r*np.cos(a)+(np.cos(t)[:,None]*u+np.sin(t)[:,None]*v)*r*np.sin(a) for a in np.linspace(.30,np.pi-.30,k)]
def one(ks,v):return [pc(J['one'][ks][k]) for k in v]
def cov(o):
    """알이 얹히는 겉면: 옷 종류마다 실제로 입는 천만 센다(여러 옷을 겹쳐 재면 얇은 옷에서 줄이 뜬다)"""
    tp=lambda k:cloth(J['n2']['tops'][k])[:3]
    L={'':lambda:[tp('긴팔티'),pc(J['shirt2']['셔츠']['깃'])],'오버':lambda:[tp('오버긴'),pc(J['shirt2']['셔츠|o']['깃'])]+one('승복',['깃평']),'니트':lambda:[tp('맨투맨'),tp('니트')],'장삼':lambda:[outer('장삼')]+one('승복',['장삼깃']),'가사':lambda:[outer('장삼')]+one('승복',['가사깃','가사','가사단'])}.get(o,lambda:[outer(o)])()
    P,N,W=[np.vstack([l[i] for l in L]) for i in range(3)];m=(N*un((P-[0,0,ZC])*[1,0,1]+[0,.02,0])).sum(1)>.05;return P[m],N[m],W[m]
# 줄의 자리는 하나다(2026-12-31 사용자: 옷에 따라 바뀌지 않게, 깃 위가 아니라 깃 옆으로). 앞 가운데 → 왼어깨 → 목 뒤 가운데까지 (자리, 겉면을 재는 방향). 옷마다 달라지는 것은 그 방향의 높이뿐
LN=[((0,.4060,.21),(0,0,1)),((.0250,.4190,.21),(0,0,1)),((.0450,.4500,.21),(0,0,1)),((.0600,.4880,.21),(0,0,1)),((.0720,.5280,.20),(.02,.05,1)),((.0820,.5620,.19),(.06,.18,.98)),((.0920,.5880,.165),(.15,.50,.85)),((.0995,.6010,.135),(.25,.85,.45)),((.1010,.6040,.100),(.28,.96,0)),((.0930,.6050,.062),(.25,.85,-.45)),((.0690,.6030,.028),(.16,.55,-.82)),((.0360,.5990,.010),(.06,.38,-.92)),((0,.5970,.004),(0,.34,-.94))]
def line(P,n=260):
    from scipy.interpolate import PchipInterpolator as PI
    A=np.array([a for a,_ in LN],float);D=un(np.array([d for _,d in LN],float));A=A-D*.045;A=np.vstack([A,(A[:-1]*[-1,1,1])[::-1]]);D=np.vstack([D,(D[:-1]*[-1,1,1])[::-1]]);p=A+D*.045;l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];v=np.linspace(0,l[-1],n);C=np.stack([PI(l,A[:,k])(v) for k in range(3)],1);D=un(np.stack([PI(l,D[:,k])(v) for k in range(3)],1))
    for _ in range(20):
        for q in(C,D):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    D=un(D);h=np.zeros(n)
    for i in range(n):
        w=P-C[i];t=w@D[i];m=(np.linalg.norm(w-t[:,None]*D[i],axis=1)<.0078)&(t>-.03)&(t<.12);h[i]=t[m].max() if m.any() else np.nan
    k=np.isnan(h);h[k]=np.interp(v[k],v[~k],h[~k]);h+=RB*.62;h0=h.copy()
    for _ in range(40):h[1:-1]=np.maximum((h[:-2]+2*h[1:-1]+h[2:])/4,h0[1:-1]-.0012)
    X=C+D*h[:,None];X=(X+X[::-1]*[-1,1,1])/2
    for _ in range(3):X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];return np.stack([np.interp(np.linspace(0,s[-1],n),s,X[:,k]) for k in range(3)],1)
def beads(o):
    P,N,W=cov(o);T=cKDTree(P);X=line(P);d=T.query(X)[0];print('길이',np.linalg.norm(np.diff(X,axis=0),axis=1).sum().round(3),o or '셔츠·티','줄과 천 사이',(d.min()*1e3).round(1),(d.max()*1e3).round(1),'mm')
    def wt(p,k=8):d,j=T.query(p,k);w=1/(d+.006)**2;w/=w.sum(-1)[...,None];return (W[j]*w[...,None]).sum(-2)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];n=NB;q=np.linspace(0,s[-1],n+1);C=np.stack([np.interp(q,s,X[:,k]) for k in range(3)],1);t=un(np.gradient(C,axis=0));w=wt(C)
    for _ in range(6):w[1:-1]=w[1:-1]*.5+(w[:-2]+w[2:])*.25
    al=[];ts=[]
    def add(L,R,w,k=None):
        a,Q,kk,_=loft(R,np.repeat(np.array(k or [.86]+[1]*(len(R)-2)+[.86],float)[:,None],len(R[0]),1));c=np.mean([r.mean(0) for r in R],0);L.append((a,Q,np.repeat(w[None],len(a),0),kk,lambda p,c=c:p-c))
    for i in range(1,n):add(al,ball(C[i],RB,t[i]),w[i])
    b=(C[0]+C[-1])/2;b[0]=0;wb=(w[0]+w[-1])/2;b=b+np.array([0,-.0015,.0030]);add(ts,ball(b,RB*1.55,np.array([0,1.,0]),12,7),wb)
    def fz(y):
        for r in(.012,.024,.05):
            m=(np.hypot(P[:,0],P[:,1]-y)<r)&(P[:,2]>ZC)
            if m.any():return P[m,2].max()
        return 0.
    y=b[1]-RB*1.5;z=lambda q:fz(q)+.0062;R=[]
    for yy,r in((y,.0030),(y-.0070,.0034),(y-.0080,.0062),(y-.0150,.0070),(y-.0165,.0052),(y-.0185,.0066),(y-.0440,.0098),(y-.0455,.0060)):a=np.arange(12)/12*2*np.pi;R.append(np.stack([np.cos(a)*r,0*a+yy,z(yy)+np.sin(a)*r*.75],1))
    add(ts,R,wb,[.7,.8,.9,.95,.7,.85,1,.6]);return al,ts
if __name__=='__main__':
    J=json.load(open(GJ))
    for o in('','오버','니트','장삼','가사','가운','바시티','데님','블레이저','숏패딩'):
        for n_,L in zip(('알','술'),beads(o)):J['tie']['염주'+('|'+o if o else '')+'/'+n_],n,q=join(L);print(o or '윗옷',n_,n,q)
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
