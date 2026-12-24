"""붓질: 레퍼런스 3면도에서 딴 중심선을 두상에 투영해 다발을 만든다.
점 = ('F'|'S'|'B', u, v) : 앞·옆·뒤 그림(한 칸 644px, 원본 200px)의 화소 / ('P',k) : 가르마 위 0(이마)~1(가마 뒤) / ('D',방위,고도)"""
from flow import *
import flow
CY=.978+.015;PX=644.;PARTX=-.040
def unp(v,u,w,lift):
    o={'F':0,'S':PX,'B':2*PX}[v];a=(u-o-PX/2)/PX;y=CY+(PX/2-w)/PX-hd.HO[1]
    ax={'F':lambda s,z:np.array([s,y,z]),'S':lambda s,z:np.array([z,y,-s]),'B':lambda s,z:np.array([-s,y,-z])}[v]
    zs=np.linspace(.7,0,281);p=np.stack([ax(a,z) for z in zs]);
    l=np.linalg.norm(p,axis=1);h=l-(R(p/l[:,None])+lift);k=np.nonzero(h<=0)[0]
    if len(k):return p[k[0]]/l[k[0]]
    return p[np.argmin(h)]/l[np.argmin(h)]      # 윤곽 바깥 점은 가장 가까운 옆면으로
def part(k,x=None):
    a=np.radians(44+k*92);x=PARTX if x is None else x;return nrm(np.array([x/.43,np.sin(a),np.cos(a)]))
HA=[(150,.42,.39,.42),(322,.425,.39,.428),(410,.435,.39,.43),(490,.430,.38,.405),(545,.385,.35,.36),(570,.345,.32,.33),(600,.31,.29,.30)]   # 늘어뜨린 머리의 둘레: 높이(px) → 옆 반폭·앞·뒤
def hang(az,v,k=1.):
    A=np.array(HA);a,f,b=[PC(A[:,0],A[:,i])(v)*k for i in(1,2,3)];r=np.radians(az);c=np.cos(r);p=np.array([a*np.sin(r),CY+(PX/2-v)/PX-hd.HO[1],(f if c>0 else b)*c]);l=np.linalg.norm(p);return p/l,l-float(R(p[None]/l)[0])
def pt(q,l,mir):
    if q[0]=='R':d,_=hang(*q[1:]);return d*[-1,1,1] if mir else d
    if q[0]=='P':d=part(q[1],q[2] if len(q)>2 else None);return d
    d=dirv(q[1],q[2]) if q[0]=='D' else unp(q[0],q[1],q[2],l)
    if mir:d=d*[-1,1,1]
    return d
def brush(pts,w,L=None,mir=False,th=.034,up=.006,clr=.004,tt=.52,tp=1.9,tq=.85,nt=48,nu=19,arch=2.1,root=.2,rootw=.55,thp=.35,te=.28,rootfree=.10,ride=0,tipup=0,crease=(),born=0,grp=0,dx=0,dy=0,ws=1.):
    """w: 가운데 반폭(px). L: 점마다 띄움"""
    n=len(pts);L=np.array(L if L is not None else np.interp(np.linspace(0,1,n),[0,.35,.75,1],[.026,.062,.050,.040]))
    pts=[(q[0],q[1]+dx,q[2]+dy) if q[0] in 'FSB' and i>=n-2 else q for i,q in enumerate(pts)]
    D=np.array([pt(q,l,mir) for q,l in zip(pts,L)]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))];s/=s[-1]
    nt=max(10,int(round(nt*flow.QL)));nu=max(5,int(round((nu-1)*flow.QL/2))*2+1)
    tt_=np.linspace(0,1,200);q=nrm(CS(s,D,axis=0,bc_type='natural')(tt_));a_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];a_/=a_[-1]
    t=1-(1-np.linspace(0,1,nt))**1.35;u_=np.interp(t,a_,tt_);c=nrm(CS(s,D,axis=0,bc_type='natural')(u_));l=PC(s,L)(u_)
    e=1e-3;T=nrm(CS(s,D,axis=0,bc_type='natural')(np.clip(u_+e,0,1))-CS(s,D,axis=0,bc_type='natural')(np.clip(u_-e,0,1)));b=nrm(np.cross(c,T))
    x=np.clip((t-tt)/(1-tt),0,1);W=np.maximum(1-x**tp,0)**tq;W[-1]=0
    if born:W=W*(1-(1-np.clip(t/born,0,1))**2.2)**.8
    W*=rootw+(1-rootw)*ss(0,.45,t);hw=w*ws/PX/.45
    u=np.sin(np.linspace(-1,1,nu)*np.pi/2*.92)/np.sin(np.pi/2*.92);d=nrm(c[:,None]+b[:,None]*(hw*W[:,None]*u)[...,None])
    h=th*np.interp(t,[0,thp,.68,1],[root,1,.85,te]);A=np.maximum(1-np.abs(u)**arch,0)**.62;top=h[:,None]*A*(.35+.65*np.sqrt(W/W.max()))[:,None]
    for cu,cw,cd in crease:top-=cd*np.exp(-((u-cu)/cw)**2)[None]*(ss(.05,.3,t)*(1-ss(.78,1,t)))[:,None]
    emit(d,l[:,None]+up+0*top,top,h,A,W,u,t,clr=clr,born=born,rootfree=rootfree,grp=grp,ride=ride,tipup=tipup)
def emit(d,base,top,h,A,w,u,t,clr=.004,born=0,rootfree=0,grp=0,ride=0,tipup=0):
    nt,nu=top.shape;r=R(d);own=r+np.maximum(base+top,.004);M=gf(under(d,r),(1.6,1.2),mode='nearest');soft=.006;k0=own-M
    own=M+clr+soft*np.log1p(np.exp(np.clip((k0-clr)/soft,-30,30)))
    if ride:own=gf(M,(3.2,3.2),mode='nearest')+clr+top*ride+tipup*ss(.55,1,t)[:,None]**1.4;base=own-top-r
    if rootfree:g_=ss(.02,rootfree,t)[:,None];own=(r+np.maximum(base+top*.6,.004)+.0008*(len(PT)%5))*(1-g_)+own*g_
    own=np.maximum(own,r+.004)
    for j in(0,-1):
        fl=ss(.016,.040,base[:,j]+r[:,j]-M[:,j]);e_=np.maximum((M[:,j]-.010)*(1-fl)+(r[:,j]+base[:,j])*fl,own[:,nu//2]-flow.SK);own[:,j]=e_ if not rootfree else e_*g_[:,0]+(own[:,j]-.003)*(1-g_[:,0])
    f_=ss(0,.30,w)[:,None];tg=own[:,nu//2:nu//2+1];own=tg+(own-tg)*f_
    if born:own=own-(.036*(1-ss(0,born*1.1,t))**1.3)[:,None]*(1-.25*A)
    P=hd.HO+d*own[...,None];uB=u[1:-1][::2];iB=np.arange(1,nu-1)[::2];lowr=np.minimum(own[:,iB]-.006*f_-.0005,np.maximum(r[:,iB]+base[:,iB]-.22*h[:,None]*A[iB],r[:,iB]+.002));Bt=hd.HO+d[:,iB]*lowr[...,None]
    PT.append(zoom3(d,own));k=len(iB);V=np.concatenate([P,Bt[:,::-1]],1);m=nu+k;idx=np.arange(nt*m).reshape(nt,m);Q=[[idx[i,j],idx[i,(j+1)%m],idx[i+1,(j+1)%m],idx[i+1,j]] for i in range(nt-1) for j in range(m)]
    for j in range((m-2)//2):Q.append([idx[0,j+1],idx[0,j],idx[0,m-1-j],idx[0,m-2-j]])
    LK.append(dict(V=V.reshape(-1,3),Q=np.array(Q),t=np.repeat(t[:,None],m,1).ravel(),u=np.tile(np.r_[u,uB[::-1]],nt),bot=np.tile(np.r_[np.zeros(nu),np.ones(k)],nt)>0,grp=grp,name='',nt=nt,m=m))
def base(hl,lift,na=288,ne=30):
    """두께 있는 바탕(짧게 친 옆·뒷머리). hl(방위)=밑선 고도, lift(방위,밑선에서 올라온 정도)"""
    na=int(na*(.4+.6*flow.QL))//2*2;ne=int(ne*(.4+.6*flow.QL));x_=np.linspace(-180,180,4001);w_=1+7*np.exp(-((np.abs(x_)-83)/15)**2)+1.5*(np.abs(x_)>105)+5*(np.abs(x_)<32);c_=np.r_[0,np.cumsum((w_[1:]+w_[:-1])/2)];az=np.interp(np.arange(na)/na*c_[-1],c_,x_);h=hl(az);V=[];own=[];ds=[];g=np.r_[0,0,np.linspace(0,1,ne)[1:]**1.5]
    for i,k in enumerate(g):
        e=h+(89.5-h)*k;d=dirv(az,e);l=(-.006 if i==0 else lift(az,(e-h)));r=R(d)+l;V.append(hd.HO+d*r[:,None]);ds.append(d);own.append(r)
    V=np.array(V);n=len(g);idx=np.arange(n*na).reshape(n,na);Q=[[idx[i,j],idx[i,(j+1)%na],idx[i+1,(j+1)%na],idx[i+1,j]] for i in range(n-1) for j in range(na)]
    d=np.array(ds)[1:].reshape(-1,3);PT.append(np.c_[d,np.array(own)[1:].ravel()])
    LK.append(dict(V=V.reshape(-1,3),Q=np.array(Q),t=np.full(n*na,.5),u=np.zeros(n*na),bot=np.zeros(n*na,bool),grp=-1,name='cap'))
def ang(d):return np.degrees(np.arctan2(d[0],d[2])),np.degrees(np.arcsin(d[1]))
def trace_hl(P):
    """옆·앞 그림에서 딴 헤어라인 점 → 방위별 고도(좌우 같게)"""
    A=np.array([ang(unp(*p,.012)) for p in P]);A[:,0]=np.abs(A[:,0]);A=A[np.argsort(A[:,0])];return A
