"""팔을 든 자세의 이상적인 살(몸통 + 뿌리에서 매끈하게 휘는 팔 통)을 식으로 만들고, 게임의 뼈 계산(이중 사원수)으로 그 모양에 가장 가깝게 가도록 겨드랑이 보조 뼈(23)의 움직임을 푼다.
   python3 pose.py → 계수 PITC(겨드랑이 뼈 23, 어깨 위 뼈 25. 각도 u 라디안: 회전, 바깥, 위 = a·u+b·u²+c·u³)와 그림 /tmp/pose.png. 팔 굵기나 AX를 바꾸면 다시 풀어 PITC에 넣고 weights.py의 pit·al도 맞춘다.
   점마다 무게를 따로 푸는 방식은 숫자는 맞아도 팔을 들 때 천이 갈라져 버렸다 — 무게는 매끈한 식 그대로 두고 뼈만 푼다."""
import numpy as np
from body import *
PITC=[[[0.4164, -0.1846, -0.1358], [0.0061, 0.001, 0.002], [0.0334, 0.0008, 0.003]], [[0.348, -0.1731, 0.0685], [0.002, 0.0108, -0.0043], [-0.0062, 0.0332, -0.0085]]]
TH=(.5,.45)
DEG=(-12,15,30,45,60,75,90);DW=(.05,.4,.7,1.,1.,1.,1.);SC=S0[0]+1j*S0[1];TA,TB=-.020,.100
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
        v=q[:,None,:]-Cx[None];D=np.linalg.norm(v,axis=2);k=D.argmin(1);n=np.arange(len(q));w=v[n,k];s=w[:,0]*up.real[k]+w[:,1]*up.imag[k];return smin(base(q),D[n,k]-ra(t[k]),.022+(.011+.055*sm(15,80,d))*sm(-.012,.030,s))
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
    from scipy.spatial import cKDTree
    TR=[cKDTree(np.c_[t_.real,t_.imag,X[i,2]]) for t_ in TG]
    import sys;kw=dict(al=float(sys.argv[1]),pit=float(sys.argv[2])) if len(sys.argv)>2 else {};W,a=weights(X,Q,crease(f),rows[0],arm,legs=True,hand=True,**kw);w=np.stack([W[:,[6,7,8]].sum(1),W[:,23],W[:,25]],1)[i]
    PRI=np.zeros(18);PRI[0]=TH[0];PRI[9]=TH[1];REG=np.tile([.25,.15,.15]+[.03]*6,2)   # 보조 뼈는 팔이 든 각도의 중간쯤을 따라 돈다: 몸통 0 → 보조 뼈 절반 → 팔 전부로 나눠 꺾어야 턱이 안 생긴다
    def g(c):   # 겉면에서 벗어난 만큼(면을 따라 미끄러지는 건 조금만 본다)
        H=table(c.reshape(2,3,3));e=[]
        for k in range(len(DEG)):
            y=skin(x,w,H,k);d,j=TR[k].query(np.c_[y.real,y.imag,X[i,2]]);v=w[:,1]+w[:,2];e+=[SQ[k]*d*np.minimum(1,v*4+.1),.4*SQ[k]*np.abs(y-TG[k])*(v>.05)]
        return np.r_[np.concatenate(e),(c-PRI)*REG]
    c0=np.array([.0,0,0,0,0,0,.035,0,0.,.3,0,0,0,0,0,.02,0,0]);s=least_squares(g,c0,x_scale=np.tile(np.r_[[.3]*3,[.01]*6],2),max_nfev=60);C=s.x.reshape(2,3,3);print('비용',s.cost*1e4);print('PITC=',np.round(C,4).tolist());H=table(C);print(np.round(H[:,:,0],2).tolist())
    # 겉선이 꺾이는 정도: 90도에서 앞에서 본 윤곽
    F,ax=plt.subplots(1,5,figsize=(25,6))
    for q,k in zip(ax,(2,3,4,5,6)):
        y=skin(x,w,H,k);q.scatter(TG[k].real,TG[k].imag,c='#bbb',s=4);q.scatter(y.real,y.imag,c=w[:,1]-w[:,2],s=6,cmap='jet');q.set_aspect('equal');q.set_xlim(.03,.26);q.set_ylim(.42,.68)
    plt.tight_layout();plt.savefig('/tmp/pose.png',dpi=65)
