"""시안 옆 그림에서 딴 귀. 좌표는 re.png(귀 확대, 8.235배) 픽셀"""
from hlib import *
ES=.86;KP=S/8.235*ES;OUT=np.array([(330,122),(410,145),(470,210),(502,300),(500,390),(470,470),(432,538),(378,584),(315,600),(256,584),(214,538),(190,468),(172,390),(185,230),(225,160),(275,130)],float)
INN=np.array([(222,320),(235,250),(285,212),(340,203),(400,228),(432,290),(436,370),(405,450),(335,512),(255,525),(210,492),(230,455),(254,420),(247,385),(230,355)],float)
UC,VC=330.,370.
def loop(p,n=400):
    q=[];m=len(p)
    for i in range(m):
        a,b,c,d=p[i-1],p[i],p[(i+1)%m],p[(i+2)%m]
        for t in np.linspace(0,1,n//m,endpoint=False):q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(q)
def field2():
    im=np.zeros((720,720),np.uint8);cv2.fillPoly(im,[np.round(loop(INN)).astype(np.int32)],1);d=cv2.distanceTransform(im,2,5)-cv2.distanceTransform(1-im,2,5);return cv2.GaussianBlur(d,(0,0),3)
DI=field2();_X,_Y=np.meshgrid(np.arange(720.),np.arange(720.))
_front=ss(330,240,_X)                                      # 앞쪽 골은 급하고, 뒤·아래는 완만하다
_wd=24+75*(1-_front)*ss(200,330,_Y)+20*ss(400,520,_Y);BOWL=ss(-6,1,DI/_wd*1.+0.)*0+ss(0,1,(DI+5)/_wd)
CREASE=np.exp(-((( _Y-(318+.38*(_X-240)))/17)**2))*ss(230,260,_X)*ss(380,320,_X)
_OI=np.zeros((720,720),np.uint8);cv2.fillPoly(_OI,[np.round(loop(OUT)).astype(np.int32)],1);DO=cv2.distanceTransform(_OI,2,5)
_sb=cv2.GaussianBlur(ss(-30,75,DI).astype(np.float32),(0,0),22)
HZ=.0145*np.sqrt(np.clip(1-(1-np.clip(DO/70,0,1))**2,0,1))-.0145*_sb
HZ=cv2.GaussianBlur(HZ,(0,0),7)*ES
smp=lambda M,u,v:cv2.remap(M.astype(np.float32),np.asarray(u,np.float32),np.asarray(v,np.float32),1)
YAW=np.radians(33);AX=np.array([np.sin(YAW),0,-np.cos(YAW)]);NN=np.array([np.cos(YAW),0,np.sin(YAW)]);CE=np.array([.352,.806,.104])
DX=lambda y:np.interp(y,[.69,.75,.80,.90],[.012,.021,.032,.041]) # 원본 머리가 시안보다 넓은 만큼 바깥으로
_t0=I0[(np.arange(len(P0))>=NB)[I0].all(1)&~EAR[I0].any(1)];_hx=hmap(P0[:,[2,1,0]],_t0[:,::-1],x0=-.30)      # 머리 옆면 높이 지도: (z,y)→x
_yy,_zz=np.meshgrid(np.linspace(.62,1.0,39),np.linspace(-.08,.27,39),indexing='ij');_hv=_hx(_zz,_yy);_hv[_hv<0]=np.nan
_ok=~np.isnan(_hv);_B=lambda y,z:np.stack([(y-.8)**i*(z-.1)**j for i in range(5) for j in range(5-i)],-1);_cf=np.linalg.lstsq(_B(_yy[_ok],_zz[_ok]),_hv[_ok],rcond=None)[0];HX=lambda y,z:_B(y,z)@_cf
U0,U1=165.,505.
# 시안 정면에서 잰 귀 바깥선(높이 v → 가로 x). 원본 머리가 넓은 만큼 DX를 더한다
_fv=np.array([122,145,200,260,330,400,480,560,612.]);_fx=(61.5+(np.array([1738,1766,1815,1843,1848,1830,1780,1700,1612.])-1400)/8.235)*S
_lo=loop(OUT,3200);_ur=np.array([_lo[np.abs(_lo[:,1]-v)<4,0].max() if (np.abs(_lo[:,1]-v)<4).any() else np.nan for v in np.arange(120,616,4.)]);_vv=np.arange(120,616,4.);_g=~np.isnan(_ur);UR=lambda v:np.interp(v,_vv[_g],gf(_ur[_g],3))
_yr=CE[1]+(367-_vv)*KP;_lr=PC(_fv,_fx)(np.clip(_vv,122,612))+DX(_yr)-HX(_yr,CE[2]-(UR(_vv)-UC)*KP);_lr=gf(np.maximum(_lr+.004+.014*ss(330,500,_vv)*ss(640,560,_vv),.034),5);# 주신 귀 그림(정면)에서 잰, 머리 가장자리 밖으로 나온 폭
_pv=[120,133,150,185,230,290,350,410,470,530,575,600,616];_pp=np.array([6,10.5,14.5,19,22.8,25.8,27,26.8,25.2,21,15,9.5,7])*.00325*ES
_xm=np.array([np.max(HX(np.full(60,y),np.linspace(-.05,.26,60))) for y in _yr]);_lr=gf(_xm+PC(_pv,_pp)(_vv)-HX(_yr,CE[2]-(UR(_vv)-UC)*KP),1.5)
ET=lambda u,v:np.clip((np.asarray(u)-U0)/np.maximum(UR(v)-U0,75),0,1.1)
# 귓불: 바깥선은 둥글게, 끝은 둥근 선(ROUND) 밖에서 볼 살 속으로 천천히 가라앉아 앞에서 봐도 끝이 서지 않는다
ROUND=np.array([(330,150),(440,210),(470,300),(465,390),(432,455),(385,500),(330,520),(290,500),(258,462),(232,400),(225,300),(250,200)],float)
_rm=np.zeros((720,720),np.uint8);cv2.fillPoly(_rm,[np.round(loop(ROUND)).astype(np.int32)],1);DR=cv2.GaussianBlur(cv2.distanceTransform(1-_rm,2,5),(0,0),8)
SK_=.012                                                  # 귓불이 살에 잠기는 정도(2026-12-28 사용자: 위쪽과 같은 느낌으로 — 예전 .042)
SINK=lambda u,v:SK_*(smp(DR,np.atleast_2d(u),np.atleast_2d(v)).reshape(np.shape(u))/60)**2*ss(410,520,v)*ss(470,330,u)
LIFT=lambda u,v:-SINK(u,v)-.0030*ss(.22,.0,ET(u,v))+np.interp(v,_vv,_lr)*ET(u,v)**1.45        # 앞쪽은 머리 살에 스치듯 붙어 나온다(이음매 없음)
def base(u,v):
    y=CE[1]+(367-v)*KP;z=CE[2]-(u-UC)*KP;return np.stack([HX(y,z)+LIFT(u,v),y,z],-1)
RB=.22;PW=2.1                                             # 귀 뒤: 테두리(r=1)에서 머리 살(r=RB)까지 오목하게 이어 붙인다 — 떠 있는 얇은 뒤판이면 뒤·아래에서 틈과 잘린 선이 보인다
# 귓불 아래(2026-12-28 사용자: 뒤·아래 이어짐이 어색하다): 앞판·뒤판을 테두리에서 한 겹으로 보고 둥글린 뒤, 살에 닿는 데서 눕혀 꼬리와 골이 지지 않게 한다
SG=.0130;GR=.0075;TH=.026                                  # 둥글기, 윤곽 지키기, 테두리 두께
def weld(nr,nb,nt):
    n=(nr+nb)*nt;m=np.arange(n);m[n-nt:]=np.arange((nr-1)*nt,nr*nt);return m
def weldN(V,F,nr,nb,nt):
    m=weld(nr,nb,nt);f=m[F];n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);N=np.zeros_like(V)
    for k in range(3):np.add.at(N,f[:,k],n)
    N=N[m];return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
HD=[None]
def setHead(P,T):
    """귀가 실제로 붙을 머리 살의 높이(HX는 근사식이라 귓불 자리에서 .005쯤 떠 있다)"""
    from scipy.interpolate import RegularGridInterpolator as RI
    f=hmap(P[:,[2,1,0]],T[:,::-1],x0=-.30);y=np.arange(.62,1.0,.004);z=np.arange(-.12,.26,.004);Y,Z=np.meshgrid(y,z,indexing='ij');g=f(Z,Y);b=(g<.1)|~np.isfinite(g);g=np.where(b,HX(Y,Z),g);from scipy.ndimage import gaussian_filter as G;HD[0]=RI((y,z),G(g,1.),bounds_error=False,fill_value=None)
HR=lambda y,z:HD[0](np.stack(np.broadcast_arrays(y,z),-1))
def lobe(V,F,UV,nr,nb,nt):
    from scipy.interpolate import LinearNDInterpolator as LI
    from scipy.ndimage import gaussian_filter as G3,map_coordinates as MC
    nf=nr*nt;d=.0014;h=V[:,0]-HR(V[:,1],V[:,2]);o=np.array([.64,-.06,-.045]);N3=(232,215,118);y=o[0]+d*np.arange(N3[0]);z=o[1]+d*np.arange(N3[1]);k=o[2]+d*np.arange(N3[2]);Y,Z=np.meshgrid(y,z,indexing='ij')
    f=lambda a,b:LI(V[a:b,1:],h[a:b],fill_value=-1)(Y,Z);A,B=f(0,nf),f(nf,len(V));m=np.zeros(Y.shape,np.uint8);cv2.fillPoly(m,[np.round((V[nf-nt:nf][:,[2,1]]-[o[1],o[0]])/d*16).astype(np.int32)],1,shift=4);A=np.where(m>0,A,-1)
    B=np.where(B<-.5,-1,np.minimum(B,A-TH));c=lambda t:np.clip(t/d+.5,0,1);K=k[None,None];Q=(c(A[...,None]-K)*c(K-B[...,None])).astype(np.float32);r_=int(round(GR/d));Q=np.ascontiguousarray(cv2.dilate(Q,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r_+1,2*r_+1))));Q=np.maximum(c(-K+np.zeros(Y.shape+(1,))),Q);Q=G3(Q.astype(np.float32),SG/d);g=np.gradient(Q,d)
    p=np.c_[V[:,1:],h];rr=np.r_[np.repeat(np.linspace(0,1,nr)**.85,nt),np.ones(nb*nt)];w=ss(.35,.80,rr)*ss(190,300,UV[:,0]);q=p.copy();on=ss(-2.4*SG,-.9*SG,h)*(w>0)
    for _ in range(40):
        t=((q-o)/d).T;v=MC(Q,t,order=1,mode='nearest');e=np.stack([MC(a,t,order=1,mode='nearest') for a in g],1);l=(e**2).sum(1);st=((.5-v)/np.maximum(l,60.))[:,None]*e;sl=np.linalg.norm(st,axis=1)[:,None];st*=np.minimum(1,.0015/np.maximum(sl,1e-9));q+=st*(on>0)[:,None]
    q=p+(q-p)*(w*on)[:,None];q[:,2]-=.0034*(1-ss(.0,.045,q[:,2]))*ss(0,.6,w);P=np.c_[HR(q[:,0],q[:,1])+q[:,2],q[:,:2]]
    import scipy.sparse as sp                            # 겹쳐 접힌 실 같은 면을 편다
    m=weld(nr,nb,nt);n=len(V);P=P[m];f=m[F];e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];e=e[e[:,0]!=e[:,1]];A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();A.data[:]=1;c_=np.asarray(A.sum(1)).ravel();ok=c_>0;lw=(ss(.55,.85,rr)*ss(200,300,UV[:,0]))[:,None]*.5
    for _ in range(14):
        L=np.zeros_like(P);L[ok]=(A@P)[ok]/c_[ok][:,None]-P[ok];P=P+L*lw
    P=P[m]
    # 뒤판이 앞판을 뚫고 나오지 않게(귀가 얇은 앞쪽)
    tb=np.repeat(np.linspace(0,1,nb),nt);bk=P[nf:];top=LI(P[:nf,1:],P[:nf,0],fill_value=9)(bk[:,1],bk[:,2]);bk[:,0]=np.where(tb<.93,np.minimum(bk[:,0],top-.006*(1-ss(.75,.93,tb))-.0005),bk[:,0]);h0=np.clip(bk[:nt,0]-HR(bk[:nt,1],bk[:nt,2])+.003,0,None);h0=np.max([np.roll(h0,k) for k in range(-6,7)],0);h0=sum(np.roll(h0,k)*np.exp(-(k/6)**2) for k in range(-12,13))/sum(np.exp(-(k/6)**2) for k in range(-12,13));bk[:,0]-=np.tile(h0,nb)*(1-ss(.0,.55,tb));gb=bk.reshape(nb,nt,3);hh=(bk[:,0]-HR(bk[:,1],bk[:,2])).reshape(nb,nt);hh[0]=np.minimum(hh[0],-.003);G4=np.dstack([hh,gb[...,1],gb[...,2]]);wt=(1-ss(.0,.62,np.linspace(0,1,nb)))[:,None,None]
    for _ in range(60):
        an=(np.roll(G4,1,1)+np.roll(G4,-1,1))/2;rd=an.copy();rd[1:-1]=(G4[2:]+G4[:-2])/2;G4=G4+wt*.5*((an+rd)/2-G4);G4[0,:,0]=np.minimum(G4[0,:,0],-.003)
    bk=G4.reshape(-1,3);bk=np.c_[HR(bk[:,1],bk[:,2])+bk[:,0],bk[:,1:]];P[nf:]=bk
    return P,w[:,None]
def ear2(nr=22,nb=10,nt=72):
    L_=loop(OUT,1600)-[UC,VC];a=np.arctan2(L_[:,1],L_[:,0]);o=np.argsort(a);T=np.linspace(-np.pi,np.pi,nt,endpoint=False);R=np.interp(T,a[o],np.hypot(*L_.T)[o],period=2*np.pi)
    V=[];F=[];UVp=[]
    for side,rs in((1,np.linspace(0,1,nr)**.85),(-1,RB+(1-RB)*np.linspace(0,1,nb))):
        b0=len(V)
        for r in rs:
            u=UC+np.cos(T)*R*r;v=VC+np.sin(T)*R*r;b_=(VC-v)/245.
            z=(smp(HZ,u[None],v[None])[0]*(1-r**12)*ss(.0,.40,ET(u,v)) if side>0 else -.011*np.sqrt(max(1-r**3,0))*np.ones(nt))
            P_=base(u,v)+NN*z[:,None]
            if side<0:
                t=(r-RB)/(1-RB);uo,vo=UC+np.cos(T)*R,VC+np.sin(T)*R;P_=base(u,v);l=LIFT(u,v);lr=LIFT(uo,vo);g=np.where(lr>0,lr*t**PW,lr)-.007*(1-t)**2;P_[:,0]+=np.minimum(g,l-.010*np.sqrt(max(1-r**3,0)))-l
            V+=list(P_);UVp+=list(np.c_[u,v])
        n=len(rs)
        for i in range(n-1):
            for j in range(nt):
                a_,b2=b0+i*nt+j,b0+i*nt+(j+1)%nt;q=[[a_,b2+nt,a_+nt],[a_,b2,b2+nt]];F+=q if side>0 else [k[::-1] for k in q]
    V=np.array(V);F=np.array(F);nf=nr*nt
    UVp=np.array(UVp);V,lo=lobe(V,F,UVp,nr,nb,nt)
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);
    if (fn[:(nr-1)*nt*2]@NN).sum()<0:F=F[:,::-1]
    N=normals(V,F,1);UVp=np.array(UVp)
    # 귀 앞선은 머리 살과 이어 보이게 면 방향을 머리 것으로 잇는다
    y,z=V[:,1],V[:,2];h_=1e-3;H=np.stack([np.ones(len(V)),-(HX(y+h_,z)-HX(y-h_,z))/(2*h_),-(HX(y,z+h_)-HX(y,z-h_))/(2*h_)],-1);H/=np.linalg.norm(H,axis=1)[:,None];d=smp(DO,UVp[:,0][None],UVp[:,1][None])[0];uu,vv_=UVp.T;bu=base(uu+4,vv_)-base(uu-4,vv_);bv=base(uu,vv_+4)-base(uu,vv_-4);Nb=np.cross(bu,bv);Nb/=np.linalg.norm(Nb,axis=1)[:,None];Nb*=np.sign(Nb[:,:1]);fs_=np.arange(len(V))<nf;N=np.where(fs_[:,None],N*.66+Nb*.34,N);k=(ss(34,4,d)*ss(290,190,UVp[:,0]))[:,None];N=N*(1-k)+H*k;N/=np.linalg.norm(N,axis=1)[:,None]
    # 뒤판 끝은 테두리에서 앞판과 같은 면 방향으로(모서리 선이 서지 않게)
    rb_=np.repeat(np.linspace(0,1,nb),nt);w=ss(.50,1,rb_)[:,None];rim=np.tile(N[nf-nt:nf],(nb,1));B=N[nf:]*(1-w)+rim*w;N[nf:]=B/np.linalg.norm(B,axis=1)[:,None]
    Nw=weldN(V,F,nr,nb,nt)*1.;Nw*=np.sign((Nw*N).sum(1).mean());N=N*(1-lo)+Nw*lo;N/=np.linalg.norm(N,axis=1)[:,None]
    # 귀 뿌리 막음(2026-12-28 사용자: 뒤에서 귀가 뚫려 보인다): 뿌리 끝이 살에서 뜬 자리로 앞판 뒷면이 보였다 — 뿌리에서 살 속으로 들어가는 면 한 줄
    UVp=np.array(UVp);r0=np.arange(nf,nf+nt);r1=np.roll(r0,-1);e0=np.arange(len(V),len(V)+nt);e1=np.roll(e0,-1);X=V[r0].copy();X[:,0]=np.minimum(X[:,0]-.002,HR(X[:,1],X[:,2])-.012);es={(a,b) for t in F.tolist() for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))};w=np.r_[np.c_[r0,r1,e1],np.c_[r0,e1,e0]];w=w[:,::-1] if (int(r0[3]),int(r1[3])) in es else w
    V=np.r_[V,X];F=np.r_[F,w];N=np.r_[N,N[r0]];UVp=np.r_[UVp,UVp[r0]]
    return V,F,N,np.array(UVp),nf
R0=(.006,.128,.012,.170)                                      # 얼굴 그림 왼쪽 아래 빈 자리: u0,u1,v0,v1
W0_=(90.,550.,95.,640.)
def paint(tex):
    """귀 안쪽 분홍과 골 그늘을 얼굴 그림의 빈 자리에"""
    H,W=tex.shape[:2];x0,x1,y0,y1=int(R0[0]*W),int(R0[1]*W),int((1-R0[3])*H),int((1-R0[2])*H);U,Vv=np.meshgrid(np.linspace(W0_[0],W0_[1],x1-x0),np.linspace(W0_[2],W0_[3],y1-y0));d=smp(DI,U,Vv);bo=smp(BOWL,U,Vv);fr=smp(_front,U,Vv);cr=smp(CREASE*BOWL,U,Vv)
    sb=smp(cv2.GaussianBlur(ss(-10,60,DI).astype(np.float32),(0,0),16),U,Vv);top=smp(cv2.GaussianBlur((ss(-12,8,DI)*ss(80,20,DI)*ss(330,215,_Y)).astype(np.float32),(0,0),13),U,Vv);al=np.clip(.30*sb+.34*top,0,.6);k=np.clip(1.1*top,0,1)[...,None]
    c=np.array([150,172,236.])*(1-k)+np.array([128,150,220.])*k;assert tex[y0:y1,x0:x1,3].max()==0;t=np.dstack([c,al*255]).astype(np.uint8);tex=tex.copy();tex[y0:y1,x0:x1]=t;m=np.zeros((H,W),bool);m[max(y0-6,0):y1+6,max(x0-6,0):x1+6]=1;m[y0:y1,x0:x1]=0;tex[m,:3]=t[...,:3].reshape(-1,3).mean(0);return tex
def euv(p):return np.c_[R0[0]+(p[:,0]-W0_[0])/(W0_[1]-W0_[0])*(R0[1]-R0[0]),R0[3]-(p[:,1]-W0_[2])/(W0_[3]-W0_[2])*(R0[3]-R0[2])]
def tuck2(Q):
    """귀 자리 머리카락을 귀 뒤로"""
    s=np.where(Q[:,0]<0,-1,1.);o_=Q.copy();X=abs(Q[:,0]);u=UC-(Q[:,2]-CE[2])/KP;v=367-(Q[:,1]-CE[1])/KP;L_=loop(OUT,800)-[UC,VC];a=np.arctan2(L_[:,1],L_[:,0]);o=np.argsort(a);r=np.hypot(u-UC,v-VC)/np.interp(np.arctan2(v-VC,u-UC),a[o],np.hypot(*L_.T)[o],period=2*np.pi)
    in_=(r<1.4)&(X>.2);b=np.full(len(Q),9.);b[in_]=HX(Q[in_,1],Q[in_,2]);lim=b+np.maximum(LIFT(u,v)-.032,.004);w=ss(1.38,1.06,r)*in_*ss(150,215,u);X2=np.where(X>lim,lim+.08*(X-lim),X);o_[:,0]=s*(X*(1-w)+X2*w);return o_
