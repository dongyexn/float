"""긴 염주(승복, 2026-12-31): 목에 걸어 배까지 내려오는 알 줄. 겉옷마다 그 겉면에 당겨 얹은 줄(steth.py path)에 알을 고르게 꿴다. 알 하나는 한 무게로 움직여 찌그러지지 않는다.
   결과: n1game.json의 tie['염주|겉옷/알'|'/술']. 실행: python3 beads.py (jacket.py 뒤). 모두 사각형"""
import steth as S,numpy as np,json
from steth import *
RB=.0092
S.HALF=[(.0001,.4060,0),(.0230,.4180,0),(.0420,.4480,0),(.0560,.4850,0),(.0670,.5250,0),(.0735,.5560,.10),(.0750,.5760,.35),(.0730,.5900,.75),(.0700,.5915,1.15),(2.10,.5980,2),(2.45,.5930,2),(2.78,.5890,2),(np.pi,.5880,2)];S.r0=RB
def ball(c,r,ax,n=8,k=6):
    ax=un(ax);u=un(np.cross(ax,[.3,.2,1.]));v=np.cross(ax,u);t=np.arange(n)/n*2*np.pi;return [c+ax*r*np.cos(a)+(np.cos(t)[:,None]*u+np.sin(t)[:,None]*v)*r*np.sin(a) for a in np.linspace(.30,np.pi-.30,k)]
def beads(o):
    P,N,W=surf(o);T=cKDTree(P);X=path((P,N,W),260)
    def wt(p,k=20):d,j=T.query(p,k);w=1/(d+.006)**2;w/=w.sum(-1)[...,None];return (W[j]*w[...,None]).sum(-2)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];n=int(round(s[-1]/(RB*1.90)));q=np.linspace(0,s[-1],n+1);C=np.stack([np.interp(q,s,X[:,k]) for k in range(3)],1);t=un(np.gradient(C,axis=0));w=wt(C)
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
    y=b[1]-RB*1.5;z=lambda q:max(fz(q)+.0075,b[2]-.004);R=[]
    for yy,r in((y,.0030),(y-.0070,.0034),(y-.0080,.0062),(y-.0150,.0070),(y-.0165,.0052),(y-.0185,.0066),(y-.0440,.0098),(y-.0455,.0060)):a=np.arange(12)/12*2*np.pi;R.append(np.stack([np.cos(a)*r,0*a+yy,z(yy)+np.sin(a)*r*.75],1))
    add(ts,R,wb,[.7,.8,.9,.95,.7,.85,1,.6]);return al,ts
if __name__=='__main__':
    J=json.load(open(GJ))
    for o in('','가운','바시티','데님','블레이저','숏패딩'):
        for n_,L in zip(('알','술'),beads(o)):J['tie']['염주'+('|'+o if o else '')+'/'+n_],n,q=join(L);print(o or '윗옷',n_,n,q)
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
