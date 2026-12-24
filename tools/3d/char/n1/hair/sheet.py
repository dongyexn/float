"""스케치 선 두 가닥 → 다발 하나. 바깥 부피(hull)는 앞·옆 윤곽선에서 바로 잰다."""
from brush import *
import flow
Y0=CY-hd.HO[1];q7=lambda u,v:((u-350)/700,Y0+(350-v)/700)
# 윤곽선(700px): 옆모습 앞·뒤, 앞모습 오른쪽
OF=[(322,42),(350,41),(400,38),(450,47),(500,68),(550,99),(600,152),(630,205),(648,250),(660,290),(670,330),(669,355),(658,382),(646,410),(636,440)]
OS=[(18,250),(18,275),(20,300),(27,325),(38,345),(60,372),(75,395)];OS=OS[::-1]+[(19,220),(27,185),(48,142),(98,98),(140,82),(200,58),(275,43),(350,43),(420,47),(490,64),(550,98),(600,148),(640,212),(660,260),(667,300),(669,340),(664,385),(650,420),(628,452),(606,485)]
import os as _os
if _os.environ.get('ST'):_z=np.load(f"/tmp/outl{_os.environ['ST']}.npz");OF=_z['OF'];OS=_z['OS']
def pol(P,ax):
    p=np.array([q7(*q) for q in P]);a=np.degrees(np.arctan2(p[:,1],ax*p[:,0]));a=np.where(a<-75,a+360,a);r=np.hypot(p[:,0],p[:,1]);i=np.argsort(a);a,r=a[i],r[i];k=np.r_[True,np.diff(a)>.5];return PC(a[k],r[k],extrapolate=False),a[0],a[-1],r[0],r[-1]
_f=pol(OF,1);_s=pol(OS,-1)                 # _s: 각도 0=앞, 90=위, 180=뒤
DC=.5/np.tan(np.radians(11));GA=np.arange(-120,300,3.);cf=np.ones(len(GA));cs=np.ones(len(GA))   # 보는 화면이 원근(22도)이라 윤곽을 그 카메라로 맞춘다
def ev(p,a):
    f,a0,a1,_,_=p;return f(np.clip(a,a0,a1))*np.interp(a,GA,cf if p is _f else cs)
def H(d,seam=True):
    d=np.asarray(d,float);el=np.degrees(np.arcsin(np.clip(d[...,1],-1,1)));h=np.hypot(d[...,0],d[...,2])+1e-9;c,s=d[...,2]/h,np.abs(d[...,0])/h
    aS=np.where(c>=0,el,180-el);rs=ev(_s,np.minimum(aS,215));rf=ev(_f,np.minimum(el,88));top=ev(_s,np.full_like(el,90.))
    rf=rf+(top-rf)*ss(70,90,el);r=(s**2/rf**2+c**2/rs**2)**-.5
    if seam:
        p=d*r[...,None];x=p[...,0]-PARTX;k=ss(-.02,.10,p[...,1]-.17)*np.where(d[...,2]<0,ss(-.42,-.28,p[...,2]),1);r=r-.062*k*np.exp(-(np.abs(x)/.066)**1.5)
    m=.010+.034*ss(-26,-6,el)*ss(60,100,np.degrees(np.arctan2(np.abs(d[...,0]),d[...,2])));b=R(d)+m;return b+.010*np.log1p(np.exp(np.clip((r-b)/.010,-30,30)))
def _fit():
    e=np.degrees(np.arcsin(np.linspace(-.6,.9995,150)));D=dirv(*[x.ravel() for x in np.meshgrid(np.linspace(-180,180,181),e)])
    for it in range(30):
        p=D*H(D,False)[:,None];er=[]
        for P,ax,c in((_f,(0,2,1),cf),(_s,(2,0,-1),cs)):
            z=p[:,ax[1]];x=(p[:,0] if P is _f else p[:,2]);k=DC/(DC-z);X=x*k;Y=Y0+(p[:,1]-Y0)*k;a=np.degrees(np.arctan2(Y,X));rr=np.hypot(X,Y);f,a0,a1,_,_=P
            lo=np.maximum(a0,-5);hi=min(a1,180 if P is _s else 88)
            for i,g in enumerate(GA):
                if lo<=g<=hi:
                    s=np.abs(a-g)<2.2
                    if s.any():q=float(f(g))/rr[s].max();c[i]*=q**.6;er.append(abs(q-1))
            ok=(GA>=lo)&(GA<=hi);c[~ok]=np.interp(GA[~ok],GA[ok],c[ok]);c[:]=gf(c,.6,mode='nearest')
    print('윤곽 맞춤 남은 차이',np.mean(er).round(4),np.max(er).round(4))
_fit()
def proj(q):
    if q[0]=='M':return nrm(proj(q[1])*(1-q[3])+proj(q[2])*q[3])      # 옆 그림과 뒤 그림에서 같은 점
    k,u,v=q
    if k=='D':return dirv(u,v)
    a,y=q7(u,v)
    if k=='T':return nrm(np.array([PARTX,y,-a]))
    g=lambda z:(a*(DC-z)/DC,Y0+(y-Y0)*(DC-z)/DC);f={'F':lambda z:[g(z)[0],g(z)[1],z],'S':lambda z:[z,g(z)[1],-g(z)[0]],'B':lambda z:[-g(z)[0],g(z)[1],-z]}[k];p=np.array([f(z) for z in np.linspace(.62,0,311)]);l=np.linalg.norm(p,axis=1);h=l-H(p/l[:,None]);i=np.nonzero(h<=0)[0];i=i[0] if len(i) else np.argmin(h);return p[i]/l[i]
def mir_(D):    # 왼쪽 반: 가르마가 가운데서 비껴 있으므로 가르마 가까운 곳은 덜, 먼 곳은 그대로 뒤집는다
    p=D*H(D,False)[...,None];x=p[...,0];p=p.copy();p[...,0]=-x-.080*(1-ss(.12,.34,x))*ss(-.2,.0,p[...,1]);return nrm(p)
def edge(P,m,shift=0):
    if m:P=[(q[0],q[1]-20,q[2]) if q[0]=='T' else q for q in P]      # 좌우 뿌리를 엇갈려 십자 이음을 없앤다
    D=np.array([proj(q) for q in P]);D=mir_(D) if m else D
    D[0]=nrm(D[0]-.020*nrm(D[1]-D[0]))
    k=np.r_[True,np.linalg.norm(np.diff(D,axis=0),axis=1)>.012];D=D[k];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))];tt=np.linspace(0,1,300);q=gf(nrm(PC(s/s[-1],D,axis=0)(tt)),(4,0),mode='nearest');q[0]=D[0];q[-1]=D[-1];return nrm(q)
def sheet(eL,eR,m=False,dep=.045,off=0,tip=0,tpw=1.6,nt=56,nu=19,arch=2.0,grp=0,name='',clr=.003,ws=.17,tr=1.5,hang=.04,ridge=(),root=0,rl=.3,sink=.008,flat=None,thick=.050,ext=(0,0),soft=(1,1)):
    a,b=edge(eL,m),edge(eR,m);tt=np.linspace(0,1,300);nt=max(12,int(round(nt*QL_())));nu=max(7,int(round((nu-1)*QL_()/2))*2+1)
    t=1-(1-np.linspace(0,1,nt))**tr;a=np.stack([np.interp(t,tt,a[:,i]) for i in range(3)],1);b=np.stack([np.interp(t,tt,b[:,i]) for i in range(3)],1);b[-1]=a[-1]=nrm(a[-1]+b[-1])
    v_=b-a;v_=v_*(np.maximum(1,.13/(np.linalg.norm(v_,axis=1)+1e-6))*ss(1,.70,t))[:,None];v_=np.where((np.linalg.norm(b-a,axis=1)<.01)[:,None],0,v_);a,b=nrm(a-v_*ext[0]),nrm(b+v_*ext[1])
    if m:a,b=b,a;soft=soft[::-1]
    u=np.sin(np.linspace(-1,1,nu)*np.pi/2*.94)/np.sin(np.pi/2*.94);k=((u+1)/2)[None,:,None];d=nrm(a[:,None]*(1-k)+b[:,None]*k);W=np.linalg.norm(b-a,axis=1);w=np.minimum(1,W/ws)**.75
    w=np.minimum(w,np.where(t>.5,1,1));A=np.maximum(1-np.abs(u)**arch,0)**.80;o=off(d) if callable(off) else off
    if flat:    # 이웃과 한 덩어리로 시작하는 쪽: t0까지는 골 없이 이어지다 t1에서 갈라진다
        sd,t0,t1=flat;sd=-sd if m else sd;z=ss(t0,t1,t)[:,None];A=np.where(u*sd>0,1-(1-A)*z,A+0*z)
    A=1-(1-A)*np.where(u<0,soft[0],soft[1]);A=np.broadcast_to(A,d.shape[:2])
    for cu,cw,cd in ridge:A=A-cd*np.exp(-((u-cu)/cw)**2)
    dp=dep*w[:,None];own=H(d)+o-dp*(1-A)-.25*dep*(1-w)[:,None]+tip*ss(.60,1,t)[:,None]**tpw-root*(1-ss(0,rl,t))[:,None]
    r=R(d);M=gf(under(d,r),(1.2,1.0),mode='nearest');sf=.006;q=M+clr*A;g=own-q;own=q+sf*np.log1p(np.exp(np.clip(g/sf,-30,30)))
    for j in(0,-1):
        gap=own[:,j]-M[:,j];hg=hang*(1+4*(1-ss(.25,.60,t)));z=ss(hg*.6,hg,gap)
        if flat and (j==0)==(sd<0):z=np.maximum(z,1-ss(t0,t1,t));own[:,j]=(M[:,j]-sink*(1+2.2*(1-ss(.35,.75,t))))*(1-z)+own[:,j]*z
    own=np.maximum(own,r+.004);f=ss(0,.35,w)[:,None];c=own[:,nu//2][:,None];own=c+(own-c)*f
    P=hd.HO+d*own[...,None];uB=u[1:-1][::2];iB=np.arange(1,nu-1)[::2];rim=np.minimum(own[:,:1],own[:,-1:]);Ab=np.broadcast_to(A,d.shape[:2])[:,iB];Th=thick*(.42+.58*np.sqrt(np.clip(1-uB**2,0,1)))*(.55+.45*f);low=np.maximum(np.minimum(own[:,iB],own[:,iB])-Th,r[:,iB]-.012);B=hd.HO+d[:,iB]*low[...,None]
    PT.append(zoom3(d,own));kk=len(iB);V=np.concatenate([P,B[:,::-1]],1);n=nu+kk;I=np.arange(nt*n).reshape(nt,n);Q=[[I[i,j],I[i,(j+1)%n],I[i+1,(j+1)%n],I[i+1,j]] for i in range(nt-1) for j in range(n)]
    for j in range((n-2)//2):Q.append([I[0,j+1],I[0,j],I[0,n-1-j],I[0,n-2-j]])
    LK.append(dict(V=V.reshape(-1,3),Q=np.array(Q),t=np.repeat(t[:,None],n,1).ravel(),u=np.tile(np.r_[u,uB[::-1]],nt),bot=np.tile(np.r_[np.zeros(nu),np.ones(kk)],nt)>0,grp=grp,name=name,nt=nt,m=n))
def QL_():return flow.QL
