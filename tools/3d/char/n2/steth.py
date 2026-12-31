"""청진기(2026-12-31): 목에 걸치는 액세서리. 옷 겉면을 실제로 재서 그 위에 얹는다: '청진기'는 윗옷만 입었을 때, '청진기|가운'처럼 겉옷마다 하나씩.
   줄(고무관)과 쇠(진동판·귀걸이 대)를 따로 담아 색을 나눈다. 결과: n1game.json의 tie. 실행: python3 steth.py (jacket.py 뒤). 모두 사각형."""
import numpy as np,json
from scipy.spatial import cKDTree
from knit import GJ,sm
from jacket import cloth,U
from tie import loft,join,J
from body import ZC
r0=.0068
def outer(k):
    q=J['outer'][k];n=len(U(q['p'],'<i2'))//3;W=np.zeros((n,27));np.add.at(W,(np.arange(n)[:,None],U(q['j'],'u1').reshape(-1,4)),U(q['w'],'<u2').reshape(-1,4)/65535.);return U(q['p'],'<i2').reshape(-1,3)/16384.,U(q['n'],'i1').reshape(-1,3)/127.,W/W.sum(1)[:,None]
def pc(q):
    n=len(U(q['p'],'<i2'))//3;W=np.zeros((n,27));np.add.at(W,(np.arange(n)[:,None],U(q['j'],'u1').reshape(-1,4)),U(q['w'],'u1').reshape(-1,4)/255.);return U(q['p'],'<i2').reshape(-1,3)/16384.,U(q['n'],'i1').reshape(-1,3)/127.,W/W.sum(1)[:,None]
un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def surf(o):
    if o:L=[outer(o)]
    else:L=[cloth(J['n2']['tops'][k])[:3] for k in('오버긴','맨투맨')]+[pc(J['shirt2'][k]['깃']) for k in('셔츠','셔츠|o') if '깃' in J['shirt2'].get(k,{})]
    P,N,W=[np.vstack([l[i] for l in L]) for i in range(3)]
    # 바깥을 보는 면만: 깃 안쪽 면까지 세면 줄이 깃 속으로 밀려 들어간다
    e=un((P-[0,0,ZC])*[1,0,1]+[0,.02,0]);m=(N*e).sum(1)>.05;return P[m],N[m],W[m]
# 줄이 지나는 자리(앞에서 본 x,y와 재는 방향). 입은 사람 왼쪽 가슴의 진동판 → 목 뒤 → 오른쪽 귀걸이
HALF=[(.0690,.4700,0),(.0715,.4950,0),(.0745,.5250,0),(.0760,.5520,.10),(.0750,.5750,.35),(.0720,.5900,.75),(.0690,.5900,1.15),(2.10,.5960,2),(2.45,.5905,2),(2.78,.5860,2),(np.pi,.5850,2)]   # 끝이 2인 줄은 목 뒤: (둘레 각, 높이). 접힌 깃의 바깥을 돈다
def path(S,n=150):
    P,N,W=S;H=np.array(HALF);A=np.vstack([H,(H[:-1]*[-1,1,1])[::-1]]);side=np.r_[np.ones(len(H)),-np.ones(len(H)-1)];C=[]
    for (x,y,a),s in zip(A,side):
        if a==2:
            f=abs(x);d=un(np.array([np.sin(f)*(1 if s>0 else -1),.12,np.cos(f)]));c=np.array([0,y,ZC]);v=P-c;t=v@d;q=np.linalg.norm(v-t[:,None]*d,axis=1);m=(q<.010)&(t>0);C.append(c+d*(t[m].max()+r0+.0012));continue
          # a: 앞(0)에서 어깨 위(.8)를 지나 목 뒤(1.8)로 도는 방향
        d=un(np.array([0,.9*np.sin(min(a,1.57)) if a<1.6 else .45,np.cos(a*1.0)*1.0]));z=ZC+.03 if a<.6 else ZC-.012 if a<1.3 else ZC-.045;c=np.array([x,y,z]) if a<.6 else np.array([x,.57,z]);v=P-c;t=v@d;q=np.linalg.norm(v-t[:,None]*d,axis=1);m=(q<.011)&(t>-.02);h=t[m].max() if m.any() else .05;C.append(c+d*(h+r0+.0012))
    C=np.array(C)
    from scipy.interpolate import PchipInterpolator as PI
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];X=np.stack([PI(s,C[:,k])(np.linspace(0,s[-1],n)) for k in range(3)],1);T=cKDTree(P);X0=X.copy();an=sm(.565,.540,X[:,1])[:,None]*.35   # 앞자락은 라펠 위에 머물게 붙잡는다
    for it in range(700):   # 팽팽하게 당기며 옷에 닿는 데서만 밀려난다
        X[1:-1]=X[1:-1]*.5+(X[:-2]+X[2:])*.25;X[:,:2]+=(X0-X)[:,:2]*an
        if it%2==0:
            d,j=T.query(X,10);w=1/(d+.003)**2;w/=w.sum(1)[:,None];q=(P[j]*w[...,None]).sum(1);nn=un((N[j]*w[...,None]).sum(1));e=((X-q)*nn).sum(1);X+=nn*np.maximum(r0+.0010-e,0)[:,None]*.8
        X=(X+X[::-1]*[-1,1,1])/2
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];return np.stack([np.interp(np.linspace(0,s[-1],n),s,X[:,k]) for k in range(3)],1)
def pipe(X,r,m=10,flat=None):
    """점을 잇는 둥근 줄. r은 점마다 굵기"""
    X=np.array(X);r=np.broadcast_to(r,len(X));T=un(np.gradient(X,axis=0));u=un(np.cross(T[0],[0,0,1.]));R=[];a=np.arange(m)/m*2*np.pi
    for x,t,q in zip(X,T,r):u=un(u-t*(u@t));v=np.cross(t,u);R.append(x+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*q)
    return R
def ends(R,X,r):
    """양 끝을 둥글게 막는다"""
    A=lambda i,j:(R[i]-X[i])*.72+X[i]+un(X[i]-X[j])*r*.55
    return [A(0,1)*1.]+list(R)+[A(-1,-2)*1.]
def disc(c,n,prof,m=20):
    n=un(n);u=un(np.cross([0,1.,0],n));v=np.cross(n,u);a=np.arange(m)/m*2*np.pi;return [c+n*h+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*q for q,h in prof]
def make(o):
    S=surf(o);P,N,W=S;T=cKDTree(P);X=path(S)
    def wt(p,k=16):d,j=T.query(p,k);w=1/(d+.006)**2;w/=w.sum(-1)[...,None];return (W[j]*w[...,None]).sum(-2)
    def rest(x,y,g):   # 앞에서 잰 겉면 높이(반지름 g 안에서 가장 높은 곳)
        m=(np.hypot(P[:,0]-x,P[:,1]-y)<g)&(P[:,2]>ZC);return P[m,2].max()
    WX=wt(X)
    for _ in range(24):WX[1:-1]=WX[1:-1]*.5+(WX[:-2]+WX[2:])*.25
    tub=[];met=[];K=lambda R,k=1.:np.full((len(R),len(R[0])),k)
    def add(L,R,w,k=1.,ks=None):
        q,Q,kk,f=loft(R,K(R,k) if ks is None else np.repeat(np.array(ks)[:,None],len(R[0]),1));w=np.asarray(w);w=np.repeat(w,len(R[0]),0) if w.ndim==2 else np.repeat(w[None],len(q),0);R=np.array(R);c=R.mean(1);c[0]=c[1]*1.;c[-1]=c[-2]*1.;t_=cKDTree(q);c=np.repeat(c,R.shape[1],0);f=lambda p:p-c[t_.query(p)[1]]   # 막은 면은 안쪽 고리의 가운데에서 바깥으로
        L.append((q,Q,w,kk,f))
    R=ends(pipe(X,r0),X,r0);add(tub,R,np.vstack([WX[:1],WX,WX[-1:]]))
    # 진동판(왼쪽 가슴): 줄 끝에서 짧은 쇠 목이 나와 둥근 판에 붙는다
    e=X[0];dn=un(X[0]-X[6]);dn[2]=0;dn=un(dn);R_=.0250;c=e+dn*(R_+.0085);d,j=T.query([c[0],c[1],rest(c[0],c[1],.012)],20);nn=un(N[j].mean(0)*[.8,.5,1]);c[2]=rest(c[0],c[1],R_*.80)+.0046;w0=wt(c,24)*.5+WX[0]*.5
    q=np.array([e+dn*(-.0040),e+dn*.0015,e+dn*.0070,c-dn*(R_-.004)]);q[2:,2]=q[2:,2]*.4+c[2]*.6;add(met,ends(pipe(q,[.0082,.0082,.0058,.0058],10),q,.004),w0,.92)
    add(met,disc(c,nn,[(R_*.55,-.0040),(R_*.90,-.0036),(R_,-.0012),(R_,.0022),(R_*.94,.0042),(R_*.84,.0046),(R_*.80,.0020)],24),w0,ks=[.6,.7,.85,1,1.,.95,.62])
    add(tub,disc(c,nn,[(R_*.83,.0010),(R_*.83,.0036),(R_*.76,.0044),(R_*.45,.0050),(R_*.16,.0052)],24),w0,ks=[.7,.9,1,1.,1.])
    # 귀걸이 대(오른쪽 가슴): 줄이 끝나는 이음쇠에서 두 갈래로 벌어졌다가 끝이 모인다
    e=X[-1];dn=un(X[-1]-X[-7]);dn[2]=0;dn=un(dn);sd=np.array([-dn[1],dn[0],0]);wE=WX[-1]
    q=np.array([e-dn*.0050,e,e+dn*.0070]);add(tub,ends(pipe(q,[.0088,.0094,.0086],12),q,.006),wE,.86)
    for s in(1,-1):
        t=np.linspace(0,1,15);off=.0185*np.sin(np.pi*np.minimum(t*.80,1))**.8+.0042;Y=np.array([e+dn*(.0060+.0600*a)+sd*s*b for a,b in zip(t,off)]);z=np.array([rest(y[0],y[1],.009) for y in Y])+.0060
        for i in range(1,len(z)):z[i]=max(z[i],z[i-1]-.0022)
        z[:3]=np.maximum(z[:3],e[2])
        for _ in range(10):z[1:-1]=z[1:-1]*.5+(z[:-2]+z[2:])*.25
        Y[:,2]=z;w=wt(Y,24)
        for _ in range(10):w[1:-1]=w[1:-1]*.5+(w[:-2]+w[2:])*.25
        w=w*.5+wE*.5;add(met,ends(pipe(Y,.0041,8),Y,.003),np.vstack([w[:1],w,w[-1:]]))
        a=Y[-1];g=un(Y[-1]-Y[-3]);q=np.array([a-g*.0028,a+g*.0008,a+g*.0046,a+g*.0076]);add(tub,ends(pipe(q,[.0052,.0078,.0078,.0052],10),q,.004),w[-1],.9)
    return tub,met
def radio(o):
    """어깨 무전기(2026-12-31 경찰): 왼쪽 가슴 위에 집은 송수화기와 허리 옆으로 내려가는 꼬인 줄. 몸·쇠 두 조각"""
    S=surf(o);P,N,W=S;T=cKDTree(P)
    def at(x,y,g=.010):
        m=(np.hypot(P[:,0]-x,P[:,1]-y)<g)&(P[:,2]>ZC);d=np.hypot(P[m,0]-x,P[m,1]-y);w=1/(d+.002)**2;n=un((N[m]*w[:,None]).sum(0));return np.array([x,y,P[m,2].max()]),n
    def wt(p,k=16):d,j=T.query(p,k);w=1/(d+.006)**2;w/=w.sum(-1)[...,None];return (W[j]*w[...,None]).sum(-2)
    bk=[];mt=[];K=lambda R,k:np.repeat(np.array(k,float)[:,None],len(R[0]),1)
    def add(L,R,w,k):
        q,Q,kk,f=loft(R,K(R,k));R=np.array(R);c=R.mean(1);c[0]=c[1];c[-1]=c[-2];t_=cKDTree(q);c=np.repeat(c,R.shape[1],0);w=np.asarray(w);w=np.repeat(w,R.shape[1],0) if w.ndim==2 else np.repeat(w[None],len(q),0);L.append((q,Q,w,kk,lambda p:p-c[t_.query(p)[1]]))
    x,y=.0990,.5480;p,n=at(x,y);w=wt(p+n*0,24);t=np.arange(28)/28*2*np.pi;c,s=np.cos(t),np.sin(t);r=(np.abs(c)**4+np.abs(s)**4)**-.25;ux=un(np.cross([0,1.,0],n));uy=np.cross(n,ux)
    box=lambda c0,a,b,pr:[c0+n*h+np.outer(c*r*a*k,ux)+np.outer(s*r*b*k,uy) for k,h in pr]
    add(bk,box(p,.0150,.0200,[(.92,-.004),(1.,0),(1.,.0088),(.95,.0116),(.82,.0128),(.5,.0130)]),w,[.7,.85,1,1,1,1])
    for i in(-1,0,1):add(mt,box(p+uy*(.0055+i*.0042),.0088,.0011,[(1.,.0118),(1.,.0137),(.7,.0140)]),w,[.8,1,1])   # 소리 구멍 세 줄
    a=p+ux*.0085+uy*.0190+n*.0050;q=np.array([a,a+uy*.0060,a+uy*.0150,a+uy*.0175]);add(bk,ends(pipe(q,[.0038,.0036,.0030,.0030],8),q,.003),w,[.9]*6)
    # 꼬인 줄: 아래에서 나와 옆구리로 내려간다
    A=np.array([(x,y-.0190),(x+.000,.505),(x+.004,.462),(x+.008,.420),(x+.010,.385)]);from scipy.interpolate import PchipInterpolator as PI
    m=170;v=np.linspace(0,1,m);cx,cy=[PI(np.linspace(0,1,5),A[:,k])(v) for k in(0,1)];B=np.array([at(a_,b_,.012)[0] for a_,b_ in zip(cx[::6],cy[::6])]);cz=np.interp(v,v[::6],B[:,2])
    for _ in range(60):cz[1:-1]=cz[1:-1]*.5+(cz[:-2]+cz[2:])*.25
    C=np.stack([cx,cy,cz+.0058],1);tg=un(np.gradient(C,axis=0));nr=un(np.cross(tg,[1.,0,.3]));bi=np.cross(tg,nr);ph=v*2*np.pi*15;X=C+(nr*np.cos(ph)[:,None]+bi*np.sin(ph)[:,None])*.0034*np.minimum(1,np.minimum(v,1-v)*12)[:,None];w_=wt(C,20)
    for _ in range(20):w_[1:-1]=w_[1:-1]*.5+(w_[:-2]+w_[2:])*.25
    w_=w_*sm(0,.12,v)[:,None]+w*(1-sm(0,.12,v))[:,None];add(bk,ends(pipe(X,.0019,6),X,.0018),np.vstack([w_[:1],w_,w_[-1:]]),[.92]*(m+2));return bk,mt
if __name__=='__main__':
    J=json.load(open(GJ));T=J['tie']
    for o in('','가운','바시티','데님','블레이저','숏패딩'):
        t,m=make(o);k='청진기'+('|'+o if o else '')
        for n_,L in(('줄',t),('쇠',m)):T[k+'/'+n_],n,q=join(L);print(k,n_,'점',n,'사각형',q)
        b,m=radio(o);k='무전기'+('|'+o if o else '')
        for n_,L in(('줄',b),('쇠',m)):T[k+'/'+n_],n,q=join(L);print(k,n_,'점',n,'사각형',q)
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
