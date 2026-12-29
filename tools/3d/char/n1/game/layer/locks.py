"""가닥 짓기: 시안에서 딴 두 가장자리(F: 앞·아래쪽 — 이웃 위로 덮는 두툼한 쪽, B: 뒤쪽 — 이웃 밑으로 들어가는 쪽)와 끝점 → 사각 격자."""
from base import *
from math import comb
def bez(P,n=5,m=40):
    """점들을 차수 n 한 줄 곡선으로 고른다(양 끝 고정)"""
    P=np.asarray(P,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=l/l[-1];n=min(n,len(P)-1);B=lambda t:np.stack([comb(n,i)*t**i*(1-t)**(n-i) for i in range(n+1)],1)
    if n<2:return un(P[0]*(1-np.linspace(0,1,m))[:,None]+P[-1]*np.linspace(0,1,m)[:,None])
    b=B(t);X=np.linalg.lstsq(np.vstack([b[:,1:-1],1e-3*np.eye(n-1)]),np.vstack([P-b[:,[0]]*P[0]-b[:,[-1]]*P[-1],1e-3*np.linspace(P[0],P[-1],n+1)[1:-1]]),rcond=None)[0];return un(B(np.linspace(0,1,m))@np.vstack([P[0],X,P[-1]]))
def res(C,t):
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];return un(PC(l/l[-1]+np.arange(len(l))*1e-9,C,axis=0)(t))
class Mesh:
    def __init__(s):s.V=[];s.Q=[];s.UV=[];s.K=[];s.N=[];s.SW=[];s.W=[];s.FL=[];s.SH=[];s.names=[];s.n=0
    def add(s,P,uv,name,sw,wall=False,flip=False,N=None,fl=0.,sh=1.):
        a,b=P.shape[:2];I=s.n+np.arange(a*b).reshape(a,b);q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);q=q[:,::-1] if flip else q
        if name not in s.names:s.names.append(name)
        s.V.append(P.reshape(-1,3));s.Q.append(q);s.UV.append(uv.reshape(-1,2));s.SW.append(np.broadcast_to(sw,(a,b)).ravel());s.K.append(np.full(a*b,s.names.index(name)));s.W.append(np.full(a*b,wall));s.SH.append(np.broadcast_to(sh,(a,b)).ravel());s.FL.append(np.broadcast_to(fl,(a,b)).ravel());s.N.append((gridn(P) if N is None else N).reshape(-1,3)*(-1 if flip else 1));s.n+=a*b
def gridn(P):
    a=np.gradient(P,axis=0);b=np.gradient(P,axis=1);n=np.cross(a,b);l=np.linalg.norm(n,axis=-1,keepdims=True);n=n/(l+1e-15)
    if (l[-1]<1e-9).any():n[-1]=n[-2]
    return n
def smooth(P,m=80,s=3.2):
    P=np.asarray(P,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];l+=np.arange(len(l))*1e-7;q=np.linspace(0,l[-1],m);X=np.stack([np.interp(q,l,P[:,i]) for i in range(3)],1)
    e=np.concatenate([2*X[0]-X[1:20][::-1],X,2*X[-1]-X[-20:-1][::-1]]);return un(g1(e,s,axis=0)[19:-19])
def lock(M,name,F,B,tip,off=0.,root=.012,rt=.30,h=.018,hb=.006,tipz=.004,wall=.030,nr=30,nc=13,grow=.030,gf=.004,sw=1.,tw=.30,flick=None,crease=(),edge=.004,rs=.0,rt0=.35,wfl=0.,hull=None,uv0=0.,s=2.4,up=(0.,.16),h0=.55,mid_=True,mn=.010,dk=.52,ub=None,upb=None,bw=.15,gt=.62,fk=(.62,1.8)):
    """up: 단차가 생기기 시작·끝나는 자리(그 위는 이웃과 한 면). h0: 뿌리 쪽 단차 비율. off: 겉부피에서 이만큼 아래(위로 갈수록 root만큼 더 묻힌다, rt까지 풀린다). h: 앞 가장자리가 솟는 높이, hb: 뒤 가장자리가 내려가는 깊이"""
    HH=hull or H;t=np.linspace(0,1,nr);t=1-(1-t)**1.12
    a=res(smooth(list(F)+[tip],s=s),t);b=res(smooth(list(B)+[tip],s=s),t)
    x=b-a;w=np.linalg.norm(x,axis=1);wd=un(np.where(w[:,None]<1e-6,np.roll(x,1,0),x));wd[0]=wd[1];g=ss(1,gt,t)*(rt0+(1-rt0)*ss(0,.08,t));w0=np.linalg.norm(x,axis=1);b=un(b+wd*(grow*g)[:,None]);a=un(a-wd*(gf*g)[:,None])
    w=np.arccos(np.clip((a*b).sum(1),-1,1));wf=np.maximum(np.clip(w/.20,0,1),wfl*(1-ss(.45,.8,t)));u=np.linspace(0,1,nc);u=.6*(1-np.cos(np.pi*u))/2+.4*u
    d=un(a[:,None]*(1-u)[None,:,None]+b[:,None]*u[None,:,None]);T=t[:,None]
    # 단면: 앞 가장자리 바로 안쪽이 가장 높고 뒤로 완만히 낮아진다. 끝으로 갈수록 가운데가 솟은 잎
    saw=ss(-.17,.11,u)*(1-.85*np.clip((u-.12)/.88,0,1)**1.25);leaf=1-np.abs(2*u-1)**2.4;m=ss(1-tw,1,T)
    pr=(h*(saw*1.0)[None]-hb*ss(.35,1.0,u)[None])*(1-m)+(h*.62*leaf[None])*m
    rp=ss(up[0],up[1],T)*(h0+(1-h0)*ss(.25,.75,T));rb=rp if upb is None else ss(upb[0],upb[1],T)*(h0+(1-h0)*ss(.25,.75,T));mu=ss(.35,.8,u)[None];pr=pr*wf[:,None]**.8*rp if upb is None else pr*wf[:,None]**.8*(rp*(1-mu)+rb*mu)+h*.55*rp*mu*(1-ss(upb[0],upb[1],T))
    gz=np.clip(grow*g/(w0+grow*g+1e-6),2e-3,.9)[:,None];pr=pr-.007*ss(1-gz*1.15,1-gz*.35,u[None])*(g>.02)[:,None]      # 이웃 밑으로 들어간 띠
    lay=-off-root*(1-ss(0,rt,T))
    for c_,g_,s_ in crease:pr=pr-g_*np.exp(-((u-c_)/s_)**2)[None]*ss(.10,.35,T)*ss(1,.85,T)
    r=HH(d)+lay+pr-h*.55*rp;r=r-(tipz)*ss(.75,1,T)**2
    ee=np.zeros(nc);ee[0]=1;ee[-1]=.6;ee[1]=.25;ee[-2]=.15;r=r-edge*ee[None]*np.minimum(1,wf[:,None]*1.6)*(.12+.88*rp)
    r=np.maximum(r,R(d)+mn+np.minimum(0,pr))
    P=HO+d*r[...,None]
    if flick is not None:P=P+np.asarray(flick,float)[None,None]*(ss(fk[0],1,T)**fk[1])[...,None]
    if mid_:P[0,:,0]=-.005*np.sign(P[2:6,:,0].mean())      # 가르마에서 좌우가 맞닿는다
    N=gridn(P);out=un(P-HO)
    fl=(N*out).sum()<0
    uv=np.stack([np.broadcast_to(.16+.68*u[None],d.shape[:2]),np.broadcast_to(uv0+(1-uv0)*T,d.shape[:2])],-1);SWt=sw*ss(.45,1,T)**1.4
    fw=1-rp/rp.max()*ss(0,.10,T) if up[1]>.2 else 1-ss(0,.045,T);fw=fw*(1-ss(.40,.78,u)[None]*(0 if upb is None or upb[0]>0 else 1))*np.ones((1,nc));uc=1-gz;SH=1-dk*(rb/rb.max() if ub is None else np.maximum(rp/rp.max(),ub*ss(1,.7,T)))*wf[:,None]**.5*ss(1,.80,T)*np.where(u[None]>uc-.05,1.,np.exp(-((uc-.05-u[None])/bw)))*ss(0,.03,T);SH=SH*(1+.05*np.exp(-((u[None]-.12)/.10)**2)*rp);M.add(P,uv,name,SWt,flip=fl,fl=fw,sh=SH)
    # 옆벽: 두 가장자리에서 살 쪽으로 내려간다
    mid=P[:,nc//2]
    for c,s in((0,1),(nc-1,-1)):
        e=P[:,c];de=un(e-HO);re=np.linalg.norm(e-HO,axis=1);inw=un(mid-e+1e-9);rows=[]
        for k,(g_,dp) in enumerate(((0,0),(.10,.35),(.34,1.))):
            q=e+inw*(np.minimum(np.linalg.norm(mid-e,axis=1),.05)*g_)[:,None];dq=un(q-HO);rq=np.linalg.norm(q-HO,axis=1);th=wall*dp*np.minimum(1,.25+wf*1.2)*np.where(t>.8,1-.55*ss(.8,1,t),1);rows.append(HO+dq*np.maximum(rq-th,np.minimum(rq,R(dq)+.004))[:,None])
        W=np.stack(rows,1);nw=gridn(W);o=e-mid;f2=(nw[:,0]*o).sum()<0
        M.add(W,np.stack([np.broadcast_to(np.array([.05,.03,.02]) if s>0 else np.array([.95,.97,.98]),W.shape[:2]),np.broadcast_to(uv0+(1-uv0)*T,W.shape[:2])],-1),name,SWt,wall=True,flip=f2,fl=fw[:,[c]],N=un(nw*(-1 if f2 else 1)*.55+un(W-HO)*.6)*(-1 if f2 else 1))
    return P
