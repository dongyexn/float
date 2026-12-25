"""팔을 든 자세의 이상적인 살(몸통 + 뿌리에서 매끈하게 휘는 팔 통)을 식으로 만들고, 게임의 뼈 계산(이중 사원수)으로 그 모양에 가장 가깝게 가도록 겨드랑이 보조 뼈(23)의 움직임을 푼다.
   python3 pose.py → 계수 PITC(각도 u 라디안: 회전, 바깥, 위 = a·u+b·u²+c·u³)와 그림 /tmp/pose.png. 팔 굵기나 AX를 바꾸면 다시 풀어 PITC에 넣고 weights.py의 pit·al도 맞춘다.
   점마다 무게를 따로 푸는 방식은 숫자는 맞아도 팔을 들 때 천이 갈라져 버렸다 — 무게는 매끈한 식 그대로 두고 뼈만 푼다."""
import numpy as np
from body import *
PITC=[[-.1116,-.1610,.0543],[.01035,.00406,-.00167],[.03569,.00430,-.00078]]
DEG=(-12,15,30,45,60,75,90);DW=(.05,.5,.8,1.,1.,.8,.4);SC=S0[0]+1j*S0[1];TA,TB=-.020,.100
def axis(d):   # 든 각도 d(도)에서 팔 가운데 선: 뿌리는 그대로, 팔 쪽은 뼈를 따라, 사이는 3차 곡선
    e=np.exp(1j*np.radians(d));t=np.linspace(-.05,L_ARM+.02,400);P=AX.at(t);z=P[:,0]+1j*P[:,1];R=SC+e*(z-SC)
    g=lambda s:(lambda q:q[0,0]+1j*q[0,1])(AX.at(np.array([s])));tn=lambda s:(g(s+1e-4)-g(s-1e-4))/2e-4
    a,b=g(TA),SC+e*(g(TB)-SC);h=TB-TA;ma,mb=tn(TA)*np.exp(1j*np.radians(.45*d))*h,e*tn(TB)*h;u=np.clip((t-TA)/h,0,1);H=(2*u**3-3*u**2+1)*a+(u**3-2*u**2+u)*ma+(3*u**2-2*u**3)*b+(u**3-u**2)*mb
    c=np.where(t<TA,z,np.where(t>TB,R,H));return t,z,c
def target(X,base,ra,kf,d):
    t,z0,c=axis(d);tq,rq=AX.q(X);tq=np.clip(tq,t[0],t[-1]);ip=lambda v:np.interp(tq,t,v.real)+1j*np.interp(tq,t,v.imag)
    T0,T1=np.gradient(z0,t),np.gradient(c,t);fr=(T1/np.abs(T1))/(T0/np.abs(T0));x=X[:,0]+1j*X[:,1];y=ip(c)+(x-ip(z0))*ip(fr)
    g=base(X)-(rq-ra(tq));m=sm(-.010,.012,g);p=X.copy();p[:,0]=X[:,0]*(1-m)+y.real*m;p[:,1]=X[:,1]*(1-m)+y.imag*m
    Cx=np.stack([c.real,c.imag,0*t+HC[2]],1);up=1j*T1/np.abs(T1)
    def f(q):
        v=q[:,None,:]-Cx[None];D=np.linalg.norm(v,axis=2);k=D.argmin(1);n=np.arange(len(q));w=v[n,k];s=w[:,0]*up.real[k]+w[:,1]*up.imag[k];return smin(base(q),D[n,k]-ra(t[k]),.020+.013*sm(-.012,.030,s))
    near=(np.abs(g)<.05);p[near]=proj(f,p[near],4);return p
OB=(.1286+.5010j,.1500+.5200j)   # 보조 뼈(23·25)가 도는 자리
def table(C):   # C[뼈][θ,mx,my][3] → 자세마다 [θ,dx,dy]. 팔을 내린 자세(0)에서는 반드시 제자리
    H=np.zeros((len(DEG),2,3))
    for k,d in enumerate(DEG):
        u=np.radians(d);pw=np.array([u,u*u,u**3])
        for b in(0,1):th,mx,my=C[b]@pw;z=mx+1j*my+OB[b]-np.exp(1j*th)*OB[b];H[k,b]=[th,z.real,z.imag]
    return H
def tf(th,dd,a_=None):a=np.exp(.5j*th);return a,.5*dd*np.conj(a)       # z' = e^{iθ}z + d → 평면 사원수
def skin(x,w,H,k):   # w[점,3] = 팔·23·25 몫, H 보조 뼈 표[자세][2][θ,dx,dy]
    A=1-w.sum(-1)+0j;B=0j*A;e=np.exp(1j*np.radians(DEG[k]));tr=[tf(np.radians(DEG[k]),SC-e*SC)]+[tf(h[0],h[1]+1j*h[2]) for h in H[k]]
    for q,(a,b) in enumerate(tr):A=A+w[...,q]*a;B=B+w[...,q]*b
    n=np.abs(A);A,B=A/n,B/n;return A*A*x+2*B*A
if __name__=='__main__':
    from weights import *
    from scipy.optimize import least_squares
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f,X,N,Q,I=body();rows=I['rows'];arm={i for r in rows[1:] for i in r}|{i for i,t in enumerate(I['tag']) if t=='d'};n=len(X)
    base=field(BODY,AR0,AR1,neck=True,arms=False,hand=False,legs=False);ra=lambda t:AR0+(AR1-AR0)*np.clip(t,0,None)/L_ARM
    t=AX.q(X)[0];on=(X[:,0]>.035)&(X[:,1]>.42)&(t<.125)&(X[:,1]<.625);i=np.nonzero(on)[0];x=X[i,0]+1j*X[i,1]
    TG=[(lambda q:q[:,0]+1j*q[:,1])(target(X[i],base,ra,None,d)) for d in DEG];SQ=np.sqrt(DW);NR=N[i,0]+1j*N[i,1]
    f3=[None]*len(DEG)
    def run(pit,al):
        W,a=weights(X,Q,crease(f),rows[0],arm,legs=True,hand=True,pit=pit,al=al);w=np.stack([W[:,[6,7,8]].sum(1),W[:,23],0*t],1)[i]
        def res(c):
            H=table(np.stack([c.reshape(3,3),np.zeros((3,3))]));return [skin(x,w,H,k)-TG[k] for k in range(len(DEG))]
        # 겉면에서 벗어난 만큼만(면을 따라 미끄러지는 건 괜찮다): 가장 가까운 목표점까지 거리
        from scipy.spatial import cKDTree
        TR=[cKDTree(np.c_[t_.real,t_.imag,X[i,2]]) for t_ in TG]
        def g(c):
            e=[]
            for k,r in enumerate(res(c)):
                y=TG[k]+r;d,j=TR[k].query(np.c_[y.real,y.imag,X[i,2]]);e.append(SQ[k]*d*np.minimum(1,w[:,1]*4+.1))
                e.append(.5*SQ[k]*np.abs(r)*(w[:,1]>.05))
            return np.r_[np.concatenate(e),c*np.tile([.02,.02,.02,.02,.02,.02,.02,.02,.02],1)]
        s=least_squares(g,np.array([.3,0,0,0,0,0,.03,0,0.]),x_scale=np.r_[[.3]*3,[.01]*6],max_nfev=30);return s.cost,s.x,w
    best=None
    for pit in(.040,.050):
        for al in(.024,.032,.040):
            c,p,w=run(pit,al);print(pit,al,round(c*1e4,3),np.round(p,3));best=min(best or(9e9,),(c,pit,al,p.tolist()))
    print(best);c,p,w=run(best[1],best[2]);H=table(np.stack([p.reshape(3,3),np.zeros((3,3))]))
    F,ax=plt.subplots(1,4,figsize=(20,6))
    for a,k in zip(ax,(2,3,4,6)):
        y=skin(x,w,H,k);a.scatter(TG[k].real,TG[k].imag,c='#ccc',s=4);a.scatter(y.real,y.imag,c=w[:,1],s=6,cmap='jet');a.set_aspect('equal');a.set_xlim(.03,.26);a.set_ylim(.42,.68)
    plt.tight_layout();plt.savefig('/tmp/pose.png',dpi=65)
