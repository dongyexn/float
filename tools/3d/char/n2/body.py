"""몸 새 격자(n2, 2026-12-25): 목 아래를 처음부터 다시 짠다.
 - 겉면은 식 하나(field): 매끈한 몸통 + 굵기 일정한 팔 원통 + 다리 원통 + 발 + 공 모양 손. 좌표는 게임에서 그리는 자리(1.8등신).
 - 격자: 몸통 옆구리에 팔 굵기만 한 네모 구멍(6×6칸)을 내고 그 둘레 24점에서 팔 통이 바로 나온다 → 팔은 팔 굵기만큼만 붙는다.
 - 점은 겉면 위에서 이웃과 고르게 편다(모두 사각형). 면 방향은 식의 기울기 그대로.
 - 무게는 구멍 둘레에서 몇 칸 안에 부드럽게 넘어간다(격자 위 조화 함수)."""
import numpy as np
from collections import defaultdict
from scipy.interpolate import PchipInterpolator as PC
import scipy.sparse as sp, scipy.sparse.linalg as sl
ZC=.096
S0=np.array([.11892,.55069,.0945]);HC=np.array([.264,.360,.0945]);U=(HC-S0)/np.linalg.norm(HC-S0);L_ARM=np.linalg.norm(HC-S0);EUP=np.array([-U[1],U[0],0.]);EZ=np.array([0,0,1.])
HR=.0645
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def capsule(p,a,b,ra,rb,sz=1.):
    d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);q=p-a-t[...,None]*d;q=q*np.array([1,1,sz]);return np.linalg.norm(q,axis=-1)-(ra+(rb-ra)*t)
class Torso:
    def __init__(s,y,A,zf,zb,n):s.y0,s.y1=y[0],y[-1];s.A,s.F,s.B,s.N=PC(y,A),PC(y,zf),PC(y,zb),PC(y,n)
    def R(s,y,th):
        y=np.clip(y,s.y0,s.y1);a=s.A(y);S,c=np.abs(np.sin(th)),np.cos(th);d=np.where(c>=0,s.F(y)-ZC,ZC-s.B(y));n=s.N(y);return((S/a)**n+(np.abs(c)/d)**n)**(-1/n)
    def d(s,p):
        z=p[...,2]-ZC;th=np.arctan2(p[...,0],z);r=np.hypot(p[...,0],z);y=p[...,1];R=s.R(y,th);g=(s.R(y+.003,th)-s.R(y-.003,th))/.006;return(r-R)/np.sqrt(1+g*g)
YK=[.262,.285,.31 ,.34 ,.37 ,.40 ,.43 ,.46 ,.49 ,.52 ,.55 ,.575,.598,.617,.632,.647,.70]
BODY=Torso(YK,
   [.1232,.1247,.1274,.1296,.1292,.1272,.1250,.1220,.1185,.1150,.1095,.0990,.0800,.0585,.0440,.0385,.0374],
   [.1612,.1660,.1735,.1815,.1868,.1892,.1905,.1912,.1908,.1892,.1855,.1795,.1690,.1530,.1375,.1295,.1274],
   [.0320,.0272,.0185,.0110,.0075,.0062,.0055,.0055,.0066,.0092,.0145,.0220,.0335,.0468,.0565,.0605,.0615],
   [2.40,2.42,2.42,2.42,2.42,2.4,2.4,2.36,2.3,2.25,2.2,2.12,2.05,2.,2.,2.,2.])
AR0,AR1=.0315,.0305
# 머리에 달린 목(그대로 쓴다)의 반지름: 어깨가 이 목으로 둥글게 타고 올라가 이음선이 보이지 않는다
_NA=np.radians([-30,0,30,60,90,120,150,180,210]);_NY=np.array([.560,.628,.635,.642,.648,.654,.660]);_NR=np.array([[.0535,.0554,.0600,.0628,.0601,.0555,.0536],[.0535,.0554,.0600,.0628,.0601,.0555,.0536],[.0538,.0557,.0606,.0637,.0609,.0560,.0541],[.0544,.0563,.0618,.0658,.0626,.0574,.0554],[.0554,.0573,.0637,.0686,.0650,.0593,.0570],[.0571,.0591,.0671,.0729,.0683,.0619,.0594],[.0594,.0618,.0730,.0789,.0728,.0654,.0624]])
from scipy.interpolate import RectBivariateSpline
_NS=RectBivariateSpline(_NY,_NA,np.c_[_NR[:,1],_NR,_NR[:,-2]],kx=1,ky=3,s=0)
def neckR(y,th):return _NS.ev(np.clip(y,.56,.660),np.abs(th))+.0004
def neckd(q):
    z=q[...,2]-.096;th=np.arctan2(q[...,0],z);y=q[...,1];r=np.hypot(q[...,0],z);d=r-neckR(y,th);return np.maximum(d,.575-y)
# 팔 가운데 선: 어깨에서 옆으로 나와 둥글게 떨어진다. 곧은 선이면 비스듬히 내려가며 옆구리를 스쳐 팔 두께의 1.6배 높이로 붙는다(2026-12-25)
class Axis:
    def __init__(s,Pa,th0,rho):
        s.Pa=np.array(Pa);s.th0=np.radians(th0);s.rho=rho;n=np.array([-np.sin(s.th0),-np.cos(s.th0)]);s.O=s.Pa+rho*n;H=HC[:2]
        lo,hi=s.th0,np.radians(85)
        for _ in range(60):   # 직선이 손 가운데를 지나는 각
            m=(lo+hi)/2;P=s.O+rho*np.array([np.sin(m),np.cos(m)]);v=H-P;c=v[0]*-np.sin(m)-v[1]*np.cos(m)
            if c>0:lo=m
            else:hi=m
        s.th1=lo;s.P1=s.O+rho*np.array([np.sin(lo),np.cos(lo)]);s.d1=np.array([np.cos(lo),-np.sin(lo)]);s.La=rho*(lo-s.th0);s.Ll=np.linalg.norm(H-s.P1);s.t0=L_ARM-s.La-s.Ll
    def th(s,t):return s.th0+np.clip((np.asarray(t,float)-s.t0)/s.rho,0,s.th1-s.th0)
    def at(s,t):
        t=np.asarray(t,float);a=s.th(t);P=s.O+s.rho*np.stack([np.sin(a),np.cos(a)],-1);u=t-s.t0;P=P+np.minimum(u,0)[...,None]*np.array([np.cos(s.th0),-np.sin(s.th0)])+np.maximum(u-s.La,0)[...,None]*s.d1;return np.concatenate([P,np.full(P.shape[:-1]+(1,),HC[2])],-1)
    def up(s,t):a=s.th(t);return np.stack([np.sin(a),np.cos(a),0*a],-1)
    def ring(s,t,ph,r):t=np.asarray(t,float)+0*ph;return s.at(t)+(np.cos(ph)[:,None]*EZ+np.sin(ph)[:,None]*s.up(t))*(np.zeros(len(ph))+r)[:,None]
    def q(s,p):   # → 선 위 자리 t(손 쪽으로 이어 잰다), 선에서 거리
        v=p[...,:2]-s.O;a=np.clip(np.arctan2(v[...,0],v[...,1]),s.th0,s.th1);F=s.O+s.rho*np.stack([np.sin(a),np.cos(a)],-1);d0=np.linalg.norm(p[...,:2]-F,axis=-1);u=(p[...,:2]-s.P1)@s.d1;u=np.maximum(u,0);G=s.P1+u[...,None]*s.d1;d1=np.linalg.norm(p[...,:2]-G,axis=-1);k=d1<d0
        return s.t0+np.where(k,s.La+u,s.rho*(a-s.th0)),np.hypot(np.where(k,d1,d0),p[...,2]-HC[2])
    def d(s,p,ra,rb,te=None):
        t,r=s.q(p);w=np.clip(t/(te or L_ARM),0,1);e=np.maximum(t-L_ARM,0);return np.hypot(r,e)-(ra+(rb-ra)*w)
    def side(s,p):t,_=s.q(p);return ((p-s.at(t))*s.up(t)).sum(-1)   # 선 위(+)·아래(−)
def armk(p):  # 팔 위쪽(어깨)은 넉넉히, 아래쪽(겨드랑이)은 좁게 잇는다
    s=AX.side(p);return .015+.021*sm(-.034,.034,s)
AX=Axis((.126,.5525),7,.052)
def pitpt(torso,r):   # 팔 아랫면이 옆구리와 만나는 점(x, y, 선 위 자리 t)
    y=np.linspace(.42,AX.Pa[1],900);x=torso.A(y);p=np.stack([x,y,0*y+HC[2]],1);t,d=AX.q(p);k=np.nonzero(d-r(t)>0)[0][-1];return x[k],y[k],t[k]
LX=.0652
def leg(p):return capsule(p,np.array([LX-.0015,.300,.0965]),np.array([LX+.0025,.060,.0965]),.0575,.0555,.888)
smax=lambda a,b,k:-smin(-a,-b,k)
FZ0,FZ1=.0400,.2125   # 발 뒤꿈치·앞코 끝
def foot(p):
    """발(2026-12-25 새 디자인): 통통한 찹쌀떡 모양 앞코를 평평한 바닥으로 자른다. 위에서 보면 앞볼이 넓은 달걀꼴이고 발끝이 아주 조금 안쪽을 본다"""
    x=p[...,0]-(LX+.0035);y=p[...,1];z=p[...,2];u=np.clip((z-FZ0)/(FZ1-FZ0),0,1);w=.0465+.0115*sm(.15,.65,u);c=.0025*sm(.35,.95,u)
    h=.0455+.0105*sm(.30,.70,u);n=2.5;e=(np.abs((x+c)/w)**n+np.abs((z-(FZ0+FZ1)/2)/((FZ1-FZ0)/2))**n+np.abs((y-.0215)/h)**n)**(1/n);return (e-1)*.044
def footcut(d,p):return smax(d,-p[...,1],.017)   # 발바닥을 평평하게(모서리만 둥글게)
def field(torso,ar0,ar1,off=0.,legs=True,hand=True,yoke=(.0330,.0400),kb=None,neck=False,arms=True):
    kf=kb or armk
    def f(p):
        q=p.copy();q[...,0]=np.abs(q[...,0]);t=torso.d(q);a=AX.d(q,ar0,ar1)
        y=capsule(q,np.array([.036,.6000,.0950]),np.array([.116,.5480,.0945]),yoke[0],yoke[1]);up=smin(t,y,.050);k=kf(q);up=smin(up,a,k) if arms else t
        if neck:up=np.where(q[...,1]>.56,smin(up,neckd(q),.026*sm(.56,.60,q[...,1])+1e-4),up)
        if hand:up=smin(up,np.linalg.norm(q-HC,axis=-1)-HR,.016)
        if legs:
            L=footcut(smin(leg(q),foot(q),.034),q);L=np.where(p[...,0]<-.02,1,L);w=sm(.250,.360,q[...,1]);up0=up;up=L*(1-w)+up*w   # 골반~허벅지: 두 식을 높이로 섞는다(합치면 턱이 진다)
            up=np.where(q[...,1]<.250,L,up);up=np.where(q[...,0]>.165,up0,up)
        return up-off
    return f
def grad(f,X,e=4e-4):
    g=np.zeros_like(X)
    for i in range(3):d=np.zeros(3);d[i]=e;g[:,i]=(f(X+d)-f(X-d))/(2*e)
    return g
def proj(f,X,n=3):
    for _ in range(n):g=grad(f,X);m=(g*g).sum(1)[:,None]+1e-9;X=X-np.clip(f(X)[:,None]*g/m,-.012,.012)
    return X
class Mesh:
    def __init__(s):s.V=[];s.Q=[];s.tag=[]
    def add(s,p,t=''):s.V.append(np.array(p,float));s.tag.append(t);return len(s.V)-1
def grid(f,torso,nh,hs,ys,ytop,ts,r_arm,neck_y,i0=None,j0=None,upn=6,ht=None,loop=None):
    """몸통 반쪽 + 팔 통. nh 반 바퀴 칸, hs 구멍 한 변 칸수, ys 구멍 위까지의 높이들, ts 팔 고리 자리"""
    ht=ht or hs;M=Mesh();i0=i0 if i0 is not None else nh//2-hs//2
    def ring(y):
        t=np.linspace(0,np.pi,401);P=np.stack([np.sin(t),0*t,np.cos(t)],1)*torso.R(np.full_like(t,y),t)[:,None]+[0,y,ZC];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);return np.stack([np.interp(u,s,P[:,k]) for k in range(3)],1)
    G=[[M.add(q,'t') for q in ring(y)] for y in ys];top=np.array([M.V[i] for i in G[-1]]);nk=ring(neck_y[0]) if np.ndim(neck_y[0])==0 else neck_y[0]
    for a in range(1,upn):
        w=a/upn;m=top*(1-w)+nk*w;m[:,1]+=.012*np.sin(np.pi*w);G.append([M.add(q,'t') for q in m])
    for y in neck_y:G.append([M.add(q,'n') for q in (ring(y) if np.ndim(y)==0 else y)])
    G=np.array(G);nj=len(G);hole={(j,i) for j in range(j0,j0+ht) for i in range(i0,i0+hs)}
    for j in range(nj-1):
        for i in range(nh):
            if(j,i) not in hole:M.Q.append([G[j,i],G[j,i+1],G[j+1,i+1],G[j+1,i]])
    for j in range(j0+1,j0+ht):
        for i in range(i0+1,i0+hs):M.V[G[j,i]]=None
    per=[G[j0,i] for i in range(i0,i0+hs)]+[G[j,i0+hs] for j in range(j0,j0+ht)]+[G[j0+ht,i] for i in range(i0+hs,i0,-1)]+[G[j,i0] for j in range(j0+ht,j0,-1)]
    m=2*(hs+ht);ph=np.deg2rad(-45)-np.arange(m)*2*np.pi/m;dr=np.cos(ph)[:,None]*EZ+np.sin(ph)[:,None]*AX.up(L_ARM);tw_=AX.q(np.array([[float(torso.A(.54)),.54,HC[2]]]))[0][0];t0=tw_+.004-.014*np.sin(ph)
    P0_=AX.ring(t0,ph,r_arm(t0))
    for k,i in enumerate(per):M.V[i]=loop[k] if loop is not None else P0_[k];M.tag[i]='h'
    rows=[per]
    for a,t in enumerate(ts):
        w=sm(0,1,min(1,(a+1)/5));tt=(t0+(t-tw_))*(1-w)+t*w;tt=np.maximum(tt,t0+.006*(a+1));rows.append([M.add(q,'a%d'%a) for q in AX.ring(tt,ph,r_arm(tt))])
    for A,B in zip(rows,rows[1:]):
        for k in range(m):M.Q.append([A[k],A[(k+1)%m],B[(k+1)%m],B[k]])
    return M,G,rows,dr
def edges(Q):
    c=defaultdict(int)
    for q in Q:
        for k in range(4):a,b=q[k],q[(k+1)%4];c[(min(a,b),max(a,b))]+=1
    return c
def relax(M,f,fix,it=260,rate=.5,free_x0=True):
    n=len(M.V);X=np.array([v if v is not None else [9,9,9] for v in M.V]);E=np.array(sorted(edges(M.Q)));mid=np.abs(X[:,0])<1e-6;w1=np.where(mid[E[:,0]]&~mid[E[:,1]],2.,1.);w2=np.where(mid[E[:,1]]&~mid[E[:,0]],2.,1.);used=np.zeros(n,bool);used[np.unique(E)]=1;fx=np.zeros(n,bool);fx[list(fix)]=1;mv=used&~fx
    A=proj(f,X[mv],4);X[mv]=A;X[mid&mv,0]=0
    for i in range(it):
        S=np.zeros_like(X);C=np.zeros(n);np.add.at(S,E[:,0],X[E[:,1]]*w1[:,None]);np.add.at(C,E[:,0],w1);np.add.at(S,E[:,1],X[E[:,0]]*w2[:,None]);np.add.at(C,E[:,1],w2);d=S/np.maximum(C,1)[:,None]-X;d[mid,0]=0;d=d[mv];Y=X[mv];g=grad(f,Y);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;d-=(d*g).sum(1)[:,None]*g;Y=proj(f,Y+rate*d,1);X[mv]=Y;X[mid&mv,0]=0
    X[mv]=proj(f,X[mv],3);X[mid&mv,0]=0
    for v in range(n):
        if used[v]:M.V[v]=X[v]
def finish(M,f,extra=None):
    """쓰는 점만 추려 좌우를 잇고 면 방향을 맞춘다 → X,N,Q,(반쪽 번호 표)"""
    used=sorted({i for q in M.Q for i in q});mp={k:i for i,k in enumerate(used)};X=np.array([M.V[i] for i in used]);Q=np.array([[mp[i] for i in q] for q in M.Q]);N=grad(f,X);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    return X,N,Q,mp
def orient(X,N,Q):
    fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]]);d=(fn*N[Q].sum(1)).sum(1);Q=Q.copy();Q[d<0]=Q[d<0][:,::-1];return Q
def mirror(X,Ns,Q,tol=1e-5):
    n=len(X);mid=X[:,0]<tol;m=np.zeros(n,int);k=n
    for v in range(n):
        if mid[v]:m[v]=v
        else:m[v]=k;k+=1
    o=np.zeros(k,int);sg=np.ones(k);o[:n]=np.arange(n)
    for v in range(n):
        if m[v]!=v:o[m[v]]=v;sg[m[v]]=-1
    XX=X[o].copy();XX[:,0]*=sg;NN=[]
    for N in Ns:q=N[o].copy();q[:,0]*=sg;NN.append(q)
    return XX,NN,np.vstack([Q,m[Q][:,::-1]]),o,sg
def harmonic(n,Q,fixed):
    """fixed: {점: 값}. 나머지는 이웃 평균"""
    E=np.array(sorted(edges(Q)));A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();D=np.asarray(A.sum(1)).ravel();Lp=sp.diags(D)-A;fx=np.array(sorted(fixed));val=np.array([fixed[i] for i in fx],float);fr=np.setdiff1d(np.arange(n),fx);x=np.zeros((n,)+val.shape[1:]);x[fx]=val
    if len(fr):x[fr]=sl.spsolve(Lp[fr][:,fr].tocsc(),-(Lp[fr][:,fx]@val))
    return x
def body():
    f=field(BODY,AR0,AR1,neck=True);ra=lambda t:AR0+(AR1-AR0)*np.clip(t,0,None)/L_ARM
    nh=44;hs=10;j0=17;yb=.284;ya=.501;ys=np.r_[np.linspace(yb,ya,j0,endpoint=False),np.linspace(ya,.576,hs+1)]
    tw=L_ARM-HR*.86;ts=np.linspace(.036,tw-.004,17)
    th=np.linspace(0,np.pi,nh+1);nr=lambda y,o:np.stack([np.sin(th)*(neckR(y,th)+o),0*th+y,.096+np.cos(th)*(neckR(y,th)+o)],1)*np.where(np.isin(np.arange(nh+1),[0,nh]),0,1)[:,None]**np.array([1,0,0])
    M,G,rows,dr=grid(f,BODY,nh,hs,ys,None,ts,ra,[nr(.6335,.0),nr(.6415,0),nr(.6495,0),nr(.6545,-.0022)],j0=j0,upn=7)
    fix=set(G[-1])
    # 손: 공 위 고리 + 네모 뚜껑
    m=4*hs;rw=ra(tw);p0=np.arcsin(rw/HR)
    for k,ph in enumerate(np.linspace(p0+.20,np.pi*.78,11)):
        r=[M.add(HC+HR*(-np.r_[AX.d1,0]*np.cos(ph)+dr[a]*np.sin(ph)),'d') for a in range(m)];fix|=set(r) if k>1 else set()
        for a in range(m):M.Q.append([rows[-1][a],rows[-1][(a+1)%m],r[(a+1)%m],r[a]])
        rows.append(r)
    def cap(loop,n1,n2,center,R,tag,flat=None):
        C=np.zeros((n1+1,n2+1),int)
        for i in range(n1):C[i,0]=loop[i];C[n1-i,n2]=loop[n1+n2+i]
        for j in range(n2):C[n1,j]=loop[n1+j];C[0,n2-j]=loop[2*n1+n2+j]
        new=[]
        for i in range(1,n1):
            for j in range(1,n2):
                s,t=j/n2,i/n1;V=lambda a,b:M.V[C[a,b]];q=(1-s)*V(i,0)+s*V(i,n2)+(1-t)*V(0,j)+t*V(n1,j)-((1-s)*(1-t)*V(0,0)+s*(1-t)*V(0,n2)+(1-s)*t*V(n1,0)+s*t*V(n1,n2))
                if R:q=center+(q-center)/np.linalg.norm(q-center)*R
                C[i,j]=M.add(q,tag);new.append(C[i,j])
        for a in range(n1):
            for b in range(n2):M.Q.append([C[a,b],C[a,b+1],C[a+1,b+1],C[a+1,b]])
        return new
    fix|=set(cap(rows[-1],hs,hs,HC,HR,'d'))
    # 다리: 몸통 아랫단(반 바퀴) + 가랑이 줄 → 36점 고리
    b=list(G[0]);fz,bz=M.V[b[0]],M.V[b[-1]];cr=[M.add([0,yb-.010*np.sin(np.pi*k/8),bz[2]*(1-k/8)+fz[2]*k/8],'c') for k in range(1,8)];lr=b+cr;LL=np.array([M.V[i] for i in lr]);la=np.unwrap(np.arctan2(LL[:,0]-LX,LL[:,2]-ZC));sg=np.sign(la[-1]-la[0]);n=len(lr);u0=(la-sg*np.arange(n)*2*np.pi/n).mean();la=u0+sg*np.arange(n)*2*np.pi/n;ld=np.stack([np.sin(la),0*la,np.cos(la)],1);prev=lr;LR=[lr]
    for y in np.r_[np.linspace(.270,.100,17),.090,.081,.072,.063,.054,.045,.036,.028,.021,.015,.010,.006,.0035]:
        w=sm(.105,.035,y);c=np.array([LX+.0035*w,y,.0965+.030*w]);r_=np.full(n,.02)
        rm=np.where(ld[:,0]<0,(c[0]-.0035)/np.maximum(-ld[:,0],1e-6),9.)
        for _ in range(60):r_=np.minimum(np.clip(r_-f(c+ld*r_[:,None])*.7,.01,.15),rm)
        p=c+ld*r_[:,None];p[:,0]=np.maximum(p[:,0],.0035);r=[M.add(q,'l') for q in p]
        for a in range(n):M.Q.append([r[a],r[(a+1)%n],prev[(a+1)%n],prev[a]])
        prev=r;LR.append(r)
    off=int(np.argmax([M.V[i][2] for i in prev]))-5;lp=[prev[(i+off)%n] for i in range(n)];cap(lp,10,n//2-10,None,None,'s')
    relax(M,f,fix)
    X,N,Q,mp=finish(M,f);Q=orient(X,N,Q);rn=[[mp[i] for i in r] for r in rows];inn=[mp[i] for i in cr];tag=[M.tag[k] for k in sorted(mp,key=mp.get)]
    return f,X,N,Q,dict(rows=rn,tag=tag,lr=[[mp[i] for i in r] for r in LR],G=[[mp.get(i,-1) for i in r] for r in G],cr=inn)
if __name__=='__main__':
    f,X,N,Q,I=body();print('반쪽 점',len(X),'면',len(Q));E=np.array(sorted(edges(Q)));L=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1);print('변 길이 mm',np.percentile(L*1000,[0,5,50,95,100]).round(1),'겉면 오차',np.abs(f(X)).max())
    c=edges(Q);print('열린 변',sum(1 for v in c.values() if v==1),'셋 이상',sum(1 for v in c.values() if v>2))
    q=X[Q];n1=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);n2=np.cross(q[:,3]-q[:,2],q[:,1]-q[:,2]);print('뒤집힌 면',int(((n1*n2).sum(1)<0).sum()))
