"""강아지·고양이 새 모델 굽기: 부피 식(SDF) → 사각형 메시(표면 그물) → 뼈 가중치 + 무늬 값.
   python3 bake.py [품종 …]  → pets2.json (좌표·법선·가중치·무늬 값, base64)
   · 단위: 옛 모델과 같게 키 ≈ 1, y 위, z 앞. 쉬는 자세의 다리는 곧게 선다(걷기는 petkit.js가 발부터 맞춘다)
   · 털색은 여기서 칠하지 않는다. 점마다 '흰 자리·짙은 자리·얼룩까지의 거리'만 적고 색은 셰이더가 고른다 → 어떤 색이든 경계가 깨끗하다"""
import numpy as np,json,base64,sys,os
D=os.path.dirname(os.path.abspath(__file__))
A=np.array
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def rot(rx=0,ry=0,rz=0):
    rx,ry,rz=np.radians([rx,ry,rz]);c,s=np.cos,np.sin
    X=A([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=A([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=A([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]])
    return Y@X@Z
def ell(P,c,r,R=None):
    q=P-A(c)
    if R is not None:q=q@R
    r=A(r,float);k0=np.linalg.norm(q/r,axis=1);k1=np.linalg.norm(q/(r*r),axis=1)
    return np.where(k1>1e-9,k0*(k0-1)/np.maximum(k1,1e-9),-r.min())
def cone(P,a,b,r1,r2):
    a,b=A(a,float),A(b,float);ba=b-a;t=np.clip(((P-a)@ba)/max(ba@ba,1e-9),0,1)
    return np.linalg.norm(P-a-t[:,None]*ba,axis=1)-(r1+(r2-r1)*t)
def rcone(P,a,b,r1,r2):
    """양 끝 공을 매끈하게 잇는 진짜 원뿔 — 가파르게 모여도 끝에 혹이 생기지 않는다"""
    a,b=A(a,float),A(b,float);ba=b-a;l=np.linalg.norm(ba);n=ba/l;q=P-a;y=q@n;x=np.linalg.norm(q-y[:,None]*n,axis=1);s_=np.clip((r1-r2)/l,-.98,.98);c_=np.sqrt(1-s_*s_);k=y*c_-x*s_
    return np.where(k<0,np.hypot(x,y)-r1,np.where(k>c_*l,np.hypot(x,y-l)-r2,x*c_+y*s_-r1))
def flat(P,c,R,ln,r1,r2,th,bend=0,tip=False,inn=None):
    """납작한 귀: 제 좌표에서 y로 ln만큼 뻗고, 앞뒤(z)는 th배로 얇다"""
    q=(P-A(c))@R;q=q.copy();q[:,2]+=bend*np.clip(q[:,1]/ln,0,1.3)**2*ln
    u=np.clip(q[:,1]/ln,0,1);tq=th+(.90-th)*u**3 if tip else th;z=q[:,2].copy();q[:,2]/=tq;d=cone(q,(0,0,0),(0,ln,0),r1,r2)*(.55+.45*tq)
    if inn:
        q[:,2]=z;c2=ell(q,(0,ln*.36,r1*th*1.02),(r1*inn*.92,ln*.62,r1*th*.62));d=-smin(-d,c2,.014)
    return d,(P-A(c))@R
def pinna(P,c,R,w,ln,inn,rd=.035,h=.027):
    """세모 귀: 모서리가 둥근 세모판(밑변 2w, 높이 ln), 앞은 얕게 파이고 뒤는 볼록하다"""
    q=(P-A(c))@R;x=np.abs(q[:,0]);y=q[:,1];z=q[:,2]
    n=A([ln,w])/np.hypot(ln,w);e=(x-w)*n[0]+y*n[1]            # 옆변
    t=np.clip(((x-w)*-w+y*ln)/(w*w+ln*ln),0,1);cor=np.hypot(x-(w-w*t),y-ln*t);d2=np.where((e>0)|(y<0),np.where(y<0,np.where(x<w,-y,np.hypot(x-w,y)),cor),np.maximum(e,-y))
    k=np.clip(y/ln,0,1);hh=h*(2.15-1.95*k);lowb=np.clip(.34-y/ln,0,1)*.085;zz=np.abs(z+.010*(1-k))-hh
    d=np.hypot(np.maximum(d2,0),np.maximum(zz,0))+np.minimum(np.maximum(d2,zz),0)-rd+lowb
    if inn:
        v=ell(q,(0,ln*.56,h*1.12+rd+.012),(w*.60,ln*.44,.019));d=-smin(-d,v,.030)
    return d,q
BN=['pel','che','head','earL','earR','t1','t2','t3']+[a+b for a in('FL','FR','HL','HR') for b in('u','l','p')]+['hqL','hqR','hfL','hfR','tng'];BI={n:i for i,n in enumerate(BN)}

# ---------------- 따로 만드는 조각(귀·꼬리·털방울) ----------------
def spl(K,t):
    """점들을 지나는 매끈한 길. t 0~1"""
    from scipy.interpolate import CubicSpline
    K=A(K,float);u=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(K,axis=0),axis=1)))];u/=u[-1];c=CubicSpline(u,K,bc_type='natural');return c(t),c(t,1)
def prof(L,t):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(np.linspace(0,1,len(L)),L)(np.clip(t,0,1))
def ball(c,r,n=10,m=14):
    V=[];Q=[]
    for i in range(n+1):
        for j in range(m):
            a,p=np.pi*i/n,2*np.pi*j/m;V.append([np.sin(a)*np.cos(p),np.cos(a),np.sin(a)*np.sin(p)])
    V=A(V);
    for i in range(n):
        for j in range(m):Q.append([i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j])
    return V,A(Q)
def scal(D,n=26,sh=2.2):
    """방향마다 0~1: 큰 털 송이 n개가 고르게 놓인 얕은 물결(골은 부드럽다)"""
    i=np.arange(n)+.5;h=1-2*i/n;q=np.sqrt(1-h*h);C=np.c_[q*np.cos(i*2.39996),h,q*np.sin(i*2.39996)]
    a=np.arccos(np.clip(D@C.T,-1,1));w=np.sqrt(4*np.pi/n)*.62;b=np.clip(1-(a/w)**2*.5,0,1);k=14;return np.log(np.exp(b*k).sum(1))/k-.12
def mnorm(V,Q):
    """점 법선: 같은 자리 점은 하나로 모아 잰다"""
    _,iv=np.unique(np.round(V,6),axis=0,return_inverse=True);iv=iv.ravel();f=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);S=np.zeros((iv.max()+1,3))
    for i in range(4):np.add.at(S,iv[Q[:,i]],f)
    N=S[iv];return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def sweep(K,W,T,S,m=20,n=20,dish=0,down=None,bump=None,tip=.9,cap=None):
    """길 K를 따라 타원 단면(너비 W, 두께 T)을 훑는다. S=너비 방향. 끝은 둥글게 닫힌다. → 점, 사각형, (길 위치 t, 너비 u -1~1, 앞뒤 v)"""
    L=np.linalg.norm(np.diff(spl(K,np.linspace(0,1,40))[0],axis=0),axis=1).sum();e=cap or min(.45,max(W[-1],T[-1])/L*tip)
    b=np.linspace(0,np.pi/2,7)[1:];t=np.r_[np.linspace(0,1-e,n),1-e+e*np.sin(b)];k=np.r_[np.ones(n),np.cos(b)];k[0]=.02
    C,D=spl(K,t);D/=np.linalg.norm(D,axis=1,keepdims=True);S=A(S,float);S=np.broadcast_to(S,C.shape) if S.ndim==1 else np.stack([prof(S[:,i],t) for i in range(3)],1)
    X=S-D*(S*D).sum(1,keepdims=True);X/=np.linalg.norm(X,axis=1,keepdims=True);Z=np.cross(X,D);w=prof(W,t)*k;h=prof(T,t)*k;a=np.arange(m)*2*np.pi/m
    ca,sa=np.cos(a),np.sin(a);V=C[:,None]+X[:,None]*(w[:,None]*ca)[...,None];z=h[:,None]*sa
    if dish:z=z-np.where(sa>0,1,.35)*dish*(1-ca**2)*np.clip(np.sin(np.pi*np.clip(t,0,1))[:,None],0,1)**.7
    if down is not None:z=z+np.where(sa<0,1,0)*sa*(prof(down,t)*k)[:,None]   # 한쪽으로만 늘어지는 털
    V=V+Z[:,None]*z[...,None]
    if bump:
        q=V-C[:,None];l=np.linalg.norm(q,axis=2,keepdims=True);am,fr=bump;ph=t[:,None]*fr*np.pi*2;V=V+q/np.maximum(l,1e-6)*(am*k[:,None]*np.clip(t*6,0,1)[:,None]*(.5+.5*np.cos(ph+np.where(np.arange(m)%2,0,0)[None]+2.*np.sin(a*3+ph*.5)[None]*.6)))[...,None]
    R=len(t);V=V.reshape(-1,3);I=np.arange(R*m).reshape(R,m);Q=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4)
    if np.einsum('ij,ij->',mnorm(V,Q),V-np.repeat(C,m,0))<0:Q=Q[:,::-1]
    return V,Q,np.repeat(t,m),np.tile(ca,R),np.tile(sa,R)
def pom(c,r,am=.05,n=22,R=None,a=18,b=26):
    """털방울: 매끈한 공에 얕은 송이 물결"""
    V,Q=ball(0,1,a,b);V=V*(1+am*(scal(V,n)-.6))[:,None];V=V*A(r,float)
    if R is not None:V=V@A(R).T
    V=V+A(c,float)
    if (mnorm(V,Q)*(V-A(c,float))).sum()<0:Q=Q[:,::-1]
    return V,Q
def frill(c,r,n,th0,hf,hb,am,puff=.035,flare=.05,m=96,k=18,R=None):
    """털 자락 조각: 타원 겉을 위(th0)에서 아랫단까지 덮는다. 아랫단은 둥근 톱니 n개, 앞 hf·뒤 hb(도). 면은 매끈하고 다발마다 살짝 도톰하다"""
    ph=np.arange(m)*2*np.pi/m;x=np.abs((ph*n/(2*np.pi)+.5)%1-.5)*2;tip=1-x**1.6;f=.5+.5*np.cos(ph);hem=np.radians(hb+(hf-hb)*f)+np.radians(am)*(tip-.5);V=[]
    for i in range(k+5):
        s_=min(i/k,1);t=np.radians(th0)+(hem-np.radians(th0))*s_;q=1+puff*ss(.35,1,s_)*(tip-.35)+flare*ss(.4,1,s_)
        if i>k:a=(i-k)/4*np.pi/2;q=q-.16*(1-np.cos(a));t=t+.05*np.sin(a*2)*.6-.10*(1-np.cos(a))
        V.append(np.stack([r[0]*q*np.sin(t)*np.sin(ph),r[1]*q*np.cos(t),r[2]*q*np.sin(t)*np.cos(ph)],1))
    V=np.stack(V);I=np.arange(V.shape[0]*m).reshape(-1,m);Q=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4);V=V.reshape(-1,3)
    if (mnorm(V,Q)[m*4:m*k]*V[m*4:m*k]).sum()<0:Q=Q[:,::-1]
    return (V if R is None else V@R.T)+A(c,float),Q
def cl(phi,n,sd=1,lo=.62):
    """방향 phi(0=앞, 좌우 같음)의 털 갈래: 갈래 가운데 1, 골 0, 길이는 갈래마다 다르다"""
    x=np.abs(phi)*n/np.pi/2;i=np.round(x).astype(int);L=lo+(1-lo)*np.random.default_rng(sd).random(64);return np.cos(np.pi*(x-i))**.75*L[i]
def coat(P,c,r,n,am=.05,hem=.30,sd=1,top=.05,R=None):
    """긴 털 덩어리: 위는 매끈하고 아래로 갈수록 갈래가 져 끝이 들쭉날쭉한 자락"""
    q=P-A(c,float)
    if R is not None:q=q@R
    q=q.copy();k=cl(np.arctan2(np.abs(q[:,0])/r[0],q[:,2]/r[2]),n,sd);w=ss(top*r[1],-.75*r[1],q[:,1])*ss(.25,.62,np.hypot(q[:,0]/r[0],q[:,2]/r[2]));s=1+w*am*(k-.35);q[:,0]/=s;q[:,2]/=s;q[:,1]=np.where(q[:,1]<0,q[:,1]/(1+hem*(k-.45)*w),q[:,1]);return ell(q,(0,0,0),r)*.82

# ---------------- 품종 ----------------
BASE=dict(leg=.27,lr=.074,paw=.088,lx=.115,fz=.15,hz=-.235,br=(.155,.150),chest=1.06,belly=1.0,head=(.300,.272,.268),hc=(0,.150,.115),
  cheek=.0,muz=None,ear='drop',tail='up',fluff=None,nose=(.040,.028,.026),eye=dict(x=28,y=-4,w=.044,h=.057),scale=.186)
def B(**k):
    b={**BASE,**(dict(scale=.163) if k['kind']=='cat' else {}),**k};b['eye']={**BASE['eye'],**k.get('eye',{})};return b
BREED={
 'mix':  B(kind='dog',sk=dict(up=30),ear='drop',tail='mid',muz=(.136,.098,.118,-.092,.200)),
 'shiba':B(kind='dog',ear='tri',tail='curl',muz=(.116,.084,.118,-.092,.200),cheek=.025,head=(.296,.268,.260),eye=dict(x=27.5,w=.042,h=.053)),
 'jindo':B(kind='dog',sk=dict(jaw=.84,zx=.47,zr=(.108,.110,.125),pitch=19),ear='jindo',tail='sickle',leg=.315,lr=.070,paw=.080,lx=.110,fz=.165,hz=-.245,br=(.148,.150),muz=(.126,.102,.142,-.084,.192),head=(.268,.252,.254),eye=dict(x=25,y=-1,w=.041,h=.050)),
 'corgi':B(kind='dog',sit=dict(up=.10,sq=.64,rz=.03,ry=.02,nape=.032,back=.006),ear='big',tail='stub',leg=.160,lr=.080,paw=.090,fz=.19,hz=-.290,br=(.176,.166),muz=(.112,.082,.128,-.090,.200),cheek=.05,head=(.290,.258,.258),scale=.186),
 'poodle':B(kind='dog',sk=dict(jaw=.94,zx=.50,zr=(.115,.112,.120),pitch=18),sit=dict(hx=.110,hf=.30,tp=-.35,rz=.02,ry=.0),ear='puff',tail='pom',leg=.285,lr=.064,paw=.070,br=(.140,.135),fluff='poodle',head=(.262,.236,.236),muz=(.098,.080,.128,-.080,.180),eye=dict(x=29,w=.042,h=.053)),
 'bichon':B(kind='dog',hq=(.118,.225,.190),sit=dict(rz=.02,ry=.0,nape=.022,back=.0),ear='none',tail='puff',leg=.200,lr=.082,paw=.086,br=(.165,.158),fluff='bichon',head=(.262,.240,.240),muz=(.104,.080,.095,-.075,.180),eye=dict(x=28,w=.044,h=.053,y=-2)),
 'malt':B(kind='dog',sk=dict(jaw=.92,zx=.50,zr=(.112,.108,.118),pitch=16,up=27),sit=dict(rz=.02,ry=.0),ear='malt',tail='over',leg=.210,lr=.060,paw=.072,lx=.096,fz=.130,hz=-.205,br=(.138,.138),head=(.258,.240,.238),nose=(.036,.026,.024),eye=dict(x=28,y=-2,w=.045,h=.054),scale=.168),
 'pom':B(kind='dog',sk=dict(jaw=.88,zx=.50,zr=(.112,.108,.118),pitch=17),hq=(.112,.205,.185),sit=dict(rz=.02,ry=.0,nape=.03,back=.004),ear='pom',tail='fan',leg=.190,lr=.055,paw=.062,lx=.092,fz=.125,hz=-.195,br=(.158,.156),fluff='pom',head=(.250,.236,.234),nose=(.034,.025,.023),eye=dict(x=28,y=-2,w=.043,h=.051),scale=.166),
 'shih':B(kind='dog',sk=dict(jaw=.96,zx=.50,zy=-.22,zr=(.126,.114,.122),pitch=10,sy=-.036,asp=1.25,up=14,eye=0),sit=dict(up=.10,sq=.66,rz=.02,ry=.0,nape=.03,back=.005),ear='shih',tail='over',leg=.168,lr=.072,paw=.082,lx=.108,fz=.155,hz=-.245,br=(.162,.154),head=(.274,.256,.244),nose=(.038,.025,.022),eye=dict(x=29.5,y=-3,w=.050,h=.057),scale=.176),
 'dachs':B(kind='dog',sk=dict(jaw=.84,zx=.47,zr=(.105,.105,.120),pitch=17,sy=-.018,fy=.27,fz=-.018,up=33),sit=dict(up=.13,sq=.54,rz=.03,ry=.02,nape=.032,back=.006),ear='long',tail='thin',leg=.140,lr=.070,paw=.084,fz=.26,hz=-.36,br=(.144,.138),head=(.258,.236,.244),hc=(0,.165,.120),muz=(.102,.088,.146,-.072,.182),eye=dict(x=27,w=.041,h=.052)),
 'chi':B(kind='dog',sk=dict(up=26,jaw=.80,zx=.46,zy=-.24,zr=(.096,.090,.106),pitch=14,sy=-.028,top=1.0,fy=.36,fz=.012),sit=dict(hf=.24),ear='chi',tail='chi',leg=.232,lr=.048,paw=.058,lx=.076,fz=.116,hz=-.180,br=(.108,.114),head=(.248,.236,.224),hc=(0,.156,.108),muz=(.1,.1,.1,0,0),nose=(.041,.030,.026),eye=dict(x=32,y=-2.5,w=.055,h=.065),scale=.160),
 'beagle':B(kind='dog',sk=dict(jaw=.92,zx=.50,zr=(.116,.112,.124),pitch=17,up=28),ear='beagle',tail='bgl',leg=.235,lr=.068,paw=.082,lx=.110,fz=.165,hz=-.260,br=(.150,.148),head=(.272,.254,.254),nose=(.042,.030,.027),eye=dict(x=27.5,y=-2,w=.045,h=.055),scale=.180),
 'husky':B(kind='dog',ear='tri',tail='brush',leg=.275,lr=.076,br=(.158,.154),muz=(.116,.086,.132,-.090,.200),cheek=.075,head=(.294,.264,.260),fluff='ruff',eye=dict(x=27.5,w=.042,h=.053)),
 'golden':B(kind='dog',sit=dict(qz=.006,sq=.70,rz=.01,ry=.0,tp=-.1),ear='gold',tail='flag',leg=.265,lr=.078,paw=.090,lx=.120,fz=.195,hz=-.320,br=(.168,.170),head=(.236,.238,.248),hc=(0,.176,.160),muz=(.1,.1,.1,0,0),fluff='gold',nose=(.046,.032,.027),eye=dict(x=27,y=5,w=.040,h=.050),scale=.202),
 'kshort':B(kind='cat',sk=dict(top=.98),ear='cat',tail='cat',lr=.066,paw=.078,lx=.105,br=(.140,.140),head=(.264,.258,.252),muz=(.094,.060,.050,-.098,.222),nose=(.024,.017,.016),eye=dict(x=30,y=-4,w=.052,h=.059)),
 'siam': B(kind='cat',sk=dict(jaw=.88,zx=.50,zr=(.110,.108,.115),pitch=26,sy=-.036,fz=-.004),ear='catbig',tail='whip',leg=.300,lr=.054,paw=.066,lx=.090,br=(.118,.122),head=(.246,.226,.240),muz=(.084,.060,.080,-.082,.205),nose=(.023,.016,.016),eye=dict(x=29,y=-1,w=.048,h=.053)),
 'rblue':B(kind='cat',ear='catblue',tail='catlong',leg=.285,lr=.057,paw=.069,lx=.094,br=(.127,.130),head=(.246,.238,.244),muz=(.084,.060,.080,-.082,.205),nose=(.023,.016,.016),eye=dict(x=30.5,y=-1,w=.049,h=.056)),
 'persian':B(kind='cat',scale=.166,sk=dict(zy=-.16,top=1.02,pitch=10,eye=0,fz=-.020,sz=.93),hq=(.128,.212,.205),sit=dict(up=.10,cp=.5,sq=.64,nape=.035,back=.004),ear='catsmall',tail='plume',leg=.172,lr=.082,paw=.088,lx=.120,br=(.186,.170),fluff='long',head=(.280,.272,.246),muz=(.092,.052,.040,-.066,.226),nose=(.024,.016,.012),eye=dict(x=29.5,y=-4,w=.054,h=.060)),
 'munch':B(kind='cat',sk=dict(top=.98),sit=dict(up=.085,sq=.70,nape=.032,back=.006),ear='cat',tail='catlong',leg=.118,lr=.068,paw=.080,lx=.110,fz=.18,hz=-.30,br=(.146,.142),head=(.264,.258,.252),muz=(.094,.060,.050,-.098,.222),nose=(.024,.017,.016),eye=dict(x=30,y=-4,w=.054,h=.062)),
 'fold': B(kind='cat',sk=dict(top=1.0,zy=-.14),ear='fold',tail='catfat',leg=.215,lr=.074,paw=.086,br=(.160,.155),head=(.280,.272,.262),muz=(.098,.062,.046,-.102,.230),nose=(.024,.017,.016),eye=dict(x=29.5,y=-5,w=.056,h=.063)),
}

# 실제 두상에서 잰 값(두개 길이 = 1): 주둥이 길이, 스톱 각(도), 주둥이 굵기 앞·뿌리  ·  콧등이 숙은 각은 고개를 든 자세 기준
SK={'mix':(.50,28,.46,.70),'shiba':(.52,28,.46,.66),'jindo':(.63,24,.44,.68),'corgi':(.57,40,.43,.71),'poodle':(.73,30,.40,.60),'bichon':(.44,45,.42,.62),'dachs':(.62,23,.41,.57),'malt':(.46,34,.40,.60),'beagle':(.58,30,.48,.70),'pom':(.46,36,.36,.60),'shih':(.20,48,.50,.68),'chi':(.60,44,.44,.64),
 'husky':(.54,32,.40,.70),'golden':(.47,27,.50,.78),'kshort':(.24,24,.40,.70),'siam':(.40,2,.42,.66),'rblue':(.32,14,.41,.66),'persian':(.07,60,.40,.60),'munch':(.24,24,.40,.70),'fold':(.19,34,.42,.70)}
def anat(b):
    """잰 비율 → 우리 두상. 줄이는 규칙: 두개는 그대로 둥글게, 주둥이 길이 ×KL·굵기 ×KD, 스톱 각은 ×.75+24(이마를 조금 더 둥글게), 품종 사이 차례는 지킨다. 이마는 그 각만큼 뒤로 눕힌다(sh)"""
    m,st,df,dr=SK[b['_n']];rx,ry,rz=b['head'];C=2*rz;dog=b['kind']=='dog';o={**dict(top=.95,jaw=.90 if dog else .93,zx=.53 if dog else .55,zy=-.23 if dog else -.18,zr=A([.120,.115,.130])+b['cheek']*.25,asp=1.12 if dog else 1.40,pitch=20 if dog else 30,sy=-.030 if dog else -.052,sz=.90,mk=.040 if dog else .030,pad=None,eye=1,fy=.34,fz=0,up=24,shm=.24 if b['ear'] in('tri','jindo','big','chi','pom') else .10),**b.get('sk',{})}
    KL,KD=(.21,.78) if dog else (.26,.66);L=m*C*KL;p=np.radians(o['pitch']);u=A([0,-np.sin(p),np.cos(p)]);n=A([0,-np.cos(p),-np.sin(p)])   # 콧등 방향, 콧등에 직각(아래)
    S=A([0,o['sy'],rz*o['sz']]);N=S+u*L;hp=df*C*.5*KD;hR=dr*C*.5*KD;T=N+n*hp-u*hp*.55;R=S+n*hR-u*hR*.6
    ch=N+n*hp*1.62-u*hp*1.05;e=b['eye'];a,c=np.radians(e['x']),np.radians(e['y'])*rx/ry
    o.update(S=S,N=N,hp=hp,hr=hR,T=tuple(T),R=tuple(R),C=tuple(ch),cr=hp*.62,brow=np.clip((st-20)/30,-.4,1)*.026,sh=float(np.clip(np.tan(np.radians(90-o['pitch']-(st*.75+o['up'])))-.12,0,o['shm'])),muz=(hp*o['asp']*1.12,hp*1.22,hp,float(T[1]-.006),float(T[2])))
    if not dog and o['pad'] is None:g=.80 if b['_n']=='siam' else 1.;o['pad']=(hp*.88*g,(hp*1.10*g,hp*1.00*g,hp*1.02*g),hp*(.60 if g==1 else .42))
    # 눈자리: 눈 가운데서 안쪽(콧등 쪽) 아래
    r=.92;d=A([np.sin(a)*np.cos(c)*rx,np.sin(c)*ry,np.cos(a)*np.cos(c)*rz]);o['ey']=tuple(d*1.30+A([-.012,-.006,0]));o['es']=(.075,.075,.085) if dog else (.080,.080,.080)
    return o

# ---- 처음부터 따로 짠 머리: 시중 캐릭터 모델들이 얼굴을 줄이는 방식(부위의 높이·너비·들고남)만 읽어 우리 부피 식으로 새로 적었다. Q=(|x|,y,z), 머리 중심 기준 ----
def cat_head(Q,hr,o):
    """고양이: 콧등이 두 눈 사이에서 코까지 한 번에 이어지고, 코 바로 밑에 작은 볼록 둘이 붙고, 턱은 그 밑에 숨는다. 주둥이는 얼굴에서 '달라붙은 공'이 아니라 솟은 자리"""
    ny,z0,g,lg=o['ny'],o['z0'],o['g'],o['lg'];d=ell(Q,(0,hr[1]*.02,-hr[2]*.04),(hr[0]*o['top'],hr[1]*.98,hr[2]*.96))
    d=smin(d,ell(Q,(hr[0]*.36,-hr[1]*.30,hr[2]*.02),(hr[0]*o['ck'],hr[1]*.64,hr[2]*.82)),.08)                     # 통통한 볼
    d=smin(d,ell(Q,(0,hr[1]*.30,hr[2]*.46),(hr[0]*.66,hr[1]*.50,hr[2]*.47)),.07)                                 # 둥근 이마
    d=smin(d,rcone(Q,(0,ny+.055,z0-.052),(0,ny-.006,z0-.020+lg),.052,.034*g),.050)                                  # 콧등
    d=smin(d,ell(Q,(.034*g,ny-.034*g,z0-.026+lg),(.050*g,.040*g,.048*g)),.030)                                    # 볼록 둘
    return smin(d,ell(Q,(0,ny-.074*g,z0-.050+lg*.7),(.046*g,.030*g,.044*g)),.034)                                  # 턱
def golden_head(Q,hr,o):
    """골댕이: 넓고 편평한 이마, 낮은 스톱, 길고 뭉툭하게 네모난 주둥이, 두툼한 윗입술과 벌어진 아래턱(늘 웃는다)"""
    d=ell(Q,(0,.010,-.020),(.228,.228,.236));d=smin(d,ell(Q,(.082,-.066,.026),(.128,.126,.166)),.080)
    d=smin(d,ell(Q,(.056,.074,.128),(.096,.074,.086)),.070)                                                     # 눈두덩
    d=smin(d,rcone(Q*A([1/1.06,1,1]),(0,-.040,.150),(0,-.066,.262),.092,.070),.050)                              # 뭉툭한 주둥이
    d=smin(d,ell(Q,(.038,-.098,.236),(.055,.054,.076)),.034)                                                     # 윗입술
    return smin(d,ell(Q,(0,-.146,.206),(.074,.050,.076)),.040)                                                   # 아래턱: 웃는 입이 그려질 둥근 면
HEAD={'golden':(golden_head,dict(muz=(.096,.076,.09,-.064,.262)))}
for k_,o_ in dict(kshort={},munch={},fold=dict(ck=.72,lg=.004),persian=dict(ny=-.040,lg=-.016,ck=.74,g=1.06),siam=dict(z0=.246,lg=.016,g=.90,ck=.52,ny=-.050),rblue=dict(z0=.254,lg=.014,g=.97,ck=.56,ny=-.050)).items():
    o_={**dict(ny=-.054,z0=.266,g=1.05,lg=.008,top=1.,ck=.66),**o_};HEAD[k_]=(cat_head,{**o_,'muz':(.074*o_['g'],.050*o_['g'],.05,o_['ny']-.026*o_['g'],o_['z0'])})
def cloud(P,c,r,n,rb,k=.030,skip=None,sd=1,tw=0.):
    """뭉게구름: 덩어리 겉에 큰 송이 n개를 고르게 얹어 잇는다. 송이 크기는 조금씩 다르다"""
    c,r=A(c,float),A(r,float);i=np.arange(n)+.5;h=1-2*i/n;q=np.sqrt(1-h*h);D=np.c_[q*np.cos(i*2.39996+tw),h,q*np.sin(i*2.39996+tw)];S=np.random.default_rng(sd).uniform(.86,1.14,n);d=ell(P,c,r)
    for v,s in zip(D,S):
        if skip and skip(v):continue
        d=smin(d,np.linalg.norm(P-(c+v*r*(1-.35*(s-1))),axis=1)-rb*s,k)
    return d

def model(b):
    """뼈 자리와 덩어리 목록. 덩어리 = (이름, 거리 함수, 가중치 함수, 붙는 너비)"""
    L=b['leg'];rx,ry=b['br'];by=L+ry*.72;fz,hz,lx=b['fz'],b['hz'],b['lx'];pw=b['paw'];ay=pw*.55
    J={'pel':(0,by,hz+.03),'che':(0,by,fz*.35),}
    hc=A([0,by+b['hc'][1]+b['head'][1]*.55,fz+b['hc'][2]]);J['head']=(0,by+.075,fz+.035);J['_hc']=tuple(hc)
    for s,x in(('L',1),('R',-1)):
        for f,z in(('F',fz),('H',hz)):
            top=L+.035
            J[f+s+'u']=(x*lx,top,z);J[f+s+'p']=(x*lx,ay,z);J[f+s+'l']=(x*lx,(top+ay)/2,z)
    PR=[]
    def one(n):
        i=BI[n];return lambda P:{i:np.ones(len(P))}
    def tor(P):
        t=ss(hz*.75,fz*.75,P[:,2]);return {0:1-t,1:t}
    rc=ry*b['chest'];zb=hz-.005;zf=fz+.0
    PR.append(('body',lambda P:smin(smin(ell(P,(0,by-.004,zb+.02),(rx*1.0,ry*1.02,rx*1.06)),ell(P,(0,by+.012,zf-.01),(rx*b['chest'],rc*1.04,rx*1.08)),.06),
        cone(P*A([ry/rx,1,1]),(0,by,zb+.02),(0,by+.008,zf),ry*.93*b['belly'],ry*.95),.05),tor,.05))
    PR.append(('neck',lambda P:cone(P,(0,by+.02,fz-.01),(0,hc[1]-.10,hc[2]-.07),rx*.92,.172),lambda P:(lambda t:{1:1-t,2:t})(ss(by+.05,by+.15,P[:,1]+(P[:,2]-fz)*.5)),.075))
    for f in('F','H'):
        for s,x in(('L',1),('R',-1)):
            u,l,p=J[f+s+'u'],J[f+s+'l'],J[f+s+'p'];iu,il,ip=BI[f+s+'u'],BI[f+s+'l'],BI[f+s+'p'];lr=b['lr'];tk=1.0
            def wl(P,u=u,l=l,p=p,iu=iu,il=il,ip=ip,f=f):
                y=P[:,1];h=(u[1]-p[1])/2;a=ss(l[1]+h*.42,l[1]-h*.42,y);c=ss(p[1]+h*.50,p[1]-h*.15,y);r=ss(u[1]+.055,u[1]-.035,y);bd=0 if f=='H' else 1
                return {bd:1-r,iu:r*(1-a),il:r*a*(1-c),ip:r*a*c}
            def dl(P,u=u,p=p,f=f,x=x):
                d=cone(P,(u[0]*.94,u[1]+.02,u[2]),(p[0],p[1]+.005,p[2]),lr*(1.34 if f=='H' else 1.20),lr*1.00)
                pa=ell(P,(p[0],lr*.60,p[2]+lr*.26),(lr*1.12,lr*.80,lr*1.30));pa=np.maximum(pa,-(P[:,1]-.0))  # 발바닥은 평평하게
                return -smin(-smin(np.maximum(d,-P[:,1]+.0),pa,.055),P[:,1],.026)
            PR.append(('leg'+f+s,dl,wl,.045))
    # 머리: 실제 두개골의 부위대로 — 뇌머리(둥근 통) · 이마(스톱) · 광대·씹는 근육(볼) · 주둥이 쐐기 · 아래턱 · 눈자리. 비율은 ref/measure.py로 잰 값(SK)을 치비로 줄인 것
    hr=b['head'];ck=b['cheek'];oh=one('head');K_=anat(b);HD=HEAD.get(b['_n']);b['muz']=HD[1]['muz'] if HD else K_['muz']
    def dh(P):
        q=P-hc;ax=np.abs(q[:,0]);Q=np.c_[ax,q[:,1],q[:,2]];k=K_
        if HD:return HD[0](Q,hr,HD[1])
        V0=Q;Q=Q.copy();yy=Q[:,1]-k['S'][1];Q[:,2]+=k['sh']*(np.sqrt(yy*yy+.0016)+yy)*.5*ss(-.16,.14,Q[:,2])   # 이마 눕히기
        d=ell(Q,(0,hr[1]*.02,-hr[2]*.04),(hr[0]*k['top'],hr[1]*.98,hr[2]*.96))                             # 뇌머리
        d=smin(d,ell(Q,(0,-hr[1]*.30,-hr[2]*.02),(hr[0]*k['jaw'],hr[1]*.70,hr[2]*.90)),.07)                # 아래 얼굴(귀 밑~턱)
        zr=A(k['zr'],float)*A([1,1,1.42]);d=smin(d,ell(Q,(hr[0]*k['zx'],hr[1]*k['zy'],hr[2]*.22-zr[2]*.28),zr),.08)                               # 광대·볼
        d=smin(d,ell(Q,(0,hr[1]*k['fy'],hr[2]*.50+k['brow']+k['fz']),(hr[0]*.62,hr[1]*.46,hr[2]*.46)),.06)             # 이마
        Q=V0;s_=k['asp'];w=lambda p:(p[0],p[1]*s_,p[2]);m=rcone(Q*A([1,s_,1]),w(k['R']),w(k['T']),k['hr']*s_,k['hp']*s_)*.88
        d=smin(d,m,k['mk'])                                                                                # 주둥이: 뿌리는 두 눈 사이, 끝은 코
        d=smin(d,rcone(Q,(0,-hr[1]*.55,hr[2]*.30),k['C'],k['hp']*.95,k['cr']),.030)                         # 아래턱
        if k['eye']:d=-smin(-d,ell(Q,k['ey'],k['es'])*1.,.030)                                              # 눈자리: 콧등 옆 얕은 골
        if b['_n']=='shih':d=smin(d,ell(V0,(.070,k['T'][1]-.030,k['T'][2]-.034),(.078,.052,.056)),.022)   # 코 밑에서 양옆으로 갈라진 수염
        if b['_n']=='chi':d=smin(d,ell(V0,(0,hr[1]*.34,-.012),(hr[0]*.80,hr[1]*.74,hr[2]*.84)),.07)   # 봉긋한 정수리
        if b['_n']=='chi':# 눈: 견종 표준대로 크고 둥글게 차오르되 불거지지는 않는다 — 눈 둘레가 얕게 꺼지고 눈알만 도톰하다
            ec,en=EY;d=smin(d,ell(V0,ec,(.062,.072,.050),en),.012)
        return d
    if b['_n']=='chi':
        e=b['eye'];a=np.radians(e['x']);p0=A([np.sin(a),e['y']*np.pi/180*hr[0]/hr[1],np.cos(a)]);EY=(A([9.,9,9]),np.eye(3));t=.30
        for _ in range(60):t-=float(dh((hc+p0*t)[None])[0])*.8
        z=A([np.sin(a*.8),0,np.cos(a*.8)]);x=np.cross([0,1,0],z);EY=(p0*t-z*.003,np.stack([x,[0,1,0],z],1))
    PR.append(('head',dh,oh,.045))
    if b['_n']=='poodle':# 정수리 솜: 머리에 살짝 녹여 얹는다(따로 꽂으면 가발 같다)
        tc=hc+A([0,hr[1]*.54,-.030]);tr=A([hr[0]*1.05,hr[1]*.84,hr[2]*1.06])
        def tk(P):
            q=(P-tc)/tr;D=q/np.maximum(np.linalg.norm(q,axis=1),1e-9)[:,None];return ell(P,tc,tr)
        PR.append(('head',tk,oh,.034))
    if b['_n']=='bichon':# 뭉게구름 머리: 큰 송이들이 얼굴을 둥글게 감싼다(얼굴 앞은 비운다)
        # 손질한 비숑은 '동그란 솜사탕' 하나다: 거의 완전한 공 + 얼굴 둘레 테 + 자잘하고 얕은 송이. 귀는 공 속에 묻힌다
        i=np.arange(46)+.5;h=1-2*i/46;q_=np.sqrt(1-h*h);D=np.c_[q_*np.cos(i*2.39996),h,q_*np.sin(i*2.39996)];D=D[(D[:,0]>-.02)&~((D[:,2]>.50)&(D[:,1]<.55))];S=np.random.default_rng(4).uniform(.9,1.1,len(D));bc=A([0,.050,-.050]);br_=A([.262,.262,.238]);RM=[]
        for t in np.radians(np.linspace(-78,90,8)):RM.append((np.cos(t)*.205,.022+np.sin(t)*.205,.096))
        def bb(P):
            q=P-hc;q=np.c_[np.abs(q[:,0]),q[:,1],q[:,2]];d=ell(q,bc,br_*1.19)
            for v,s in zip(D,S):d=smin(d,np.linalg.norm(q-(bc+v*br_),axis=1)-.070*s,.060)
            for c in RM:d=smin(d,np.linalg.norm(q-A(c),axis=1)-.074,.045)
            return d
        PR.append(('head',bb,oh,.030))
    # 귀: 머리와 섞지 않고 따로 만든 조각을 꽂는다 → 귀와 머리 사이가 또렷하다
    E=b['ear'];EX=[];hx,hy,hz_=hr
    for s,x in(('L',1),('R',-1)):
        n='ear'+s;i_=BI[n];H=lambda K:[hc+A([x*p[0]*hx,p[1]*hy,p[2]]) for p in K]
        def put(K,W,T,S,root,inn=False,**k):
            V,Q,t,u,v=sweep(H(K),W,T,A(S,float)*A([x,1,1]),**k)
            if x<0:v=v
            J[n]=tuple(H([root])[0]);w=np.zeros((len(V),len(BN)));a=ss(.10,.42,t);w[:,2]=1-a;w[:,i_]=a;EX.append(dict(k='ear',i=i_,V=V,Q=Q,W=w,t=t,u=u,v=v,inn=inn))
        def tri(c,d,ln,w,th,yaw=18,dish=.020,tp=(.70,.22)):# 선 귀: 밑이 넓은 도톰한 세모
            c=A(c);d=A(d,float);d/=np.linalg.norm(d);K=[c-d*.095,c+d*ln*.30,c+d*ln*.66,c+d*ln];V,Q,t,u,v=sweep([hc+k*A([x,1,1]) for k in K],[w*.86,w*1.0,w*tp[0],w*tp[1]],[th,th*1.02,th*.66,th*.24],A([np.cos(np.radians(yaw)),0,-np.sin(np.radians(yaw))*x]),m=24,n=16,dish=dish)
            J[n]=tuple(hc+c*A([x,1,1]));o_=hc+c*A([x,1,1])+A([0,0,-.020]);u_=d*A([x,1,1]);b['_n'] in('siam','persian','rblue') or PR.append(('head',lambda P,a=o_-u_*.075,e=o_-u_*(.004 if b['kind']=='dog' else .022),w=w,th=th:rcone(P,a,e,w*1.02,w*.50),oh,.060));W=np.zeros((len(V),len(BN)));a=ss(.12,.55,t);W[:,2]=1-a;W[:,i_]=a;fr=v>=-1e-6;EX.append(dict(k='ear',i=i_,V=V,Q=Q,W=W,t=t,u=u,v=np.where(fr,1,-1),inn=True,rt=1))
        if E=='tri':tri((hx*.50,hy*.76,-.030),(.26,1,-.04),.160,.110,.084,30)
        elif E=='jindo':tri((hx*.52,hy*.74,-.028),(.22,1,.02),.170,.112,.088,30)
        elif E=='big':tri((hx*.50,hy*.74,-.030),(.30,1,-.04),.222,.118,.086,28)
        elif E=='pom':tri((hx*.50,hy*.80,-.034),(.30,1,-.04),.104,.084,.056,28)
        elif E=='chi':tri((hx*.64,hy*.60,-.030),(.40,1,-.02),.236,.114,.064,24,.020,(.78,.31))
        elif E=='cat':tri((hx*.52,hy*.74,-.025),(.30,1,-.03),.146,.110,.064)
        elif E=='catbig':tri((hx*.52,hy*.68,-.025),(.42,1,-.03),.196,.116,.062)
        elif E=='catblue':tri((hx*.58,hy*.66,-.025),(.46,1,-.03),.172,.116,.060)
        elif E=='catsmall':tri((hx*.58,hy*.74,-.025),(.44,1,-.03),.106,.090,.050)
        elif E=='drop':put([(.52,.40,-.03),(.90,.46,-.02),(1.11,.10,.010),(1.05,-.46,.030)],[.056,.084,.106,.080],[.034,.044,.048,.040],(-.62,0,1),(.92,.50,-.02))
        elif E=='gold':put([(.62,.42,-.060),(.88,.50,-.048),(1.07,.12,-.022),(1.05,-.46,.004)],[.060,.086,.100,.074],[.040,.050,.052,.042],(-.30,0,1),(.92,.52,-.02))
        elif E=='long':put([(.70,.44,-.04),(.94,.42,-.03),(1.12,-.10,.0),(1.07,-.86,.020)],[.058,.084,.114,.100],[.036,.046,.052,.046],(-.28,0,1),(.92,.42,-.03))
        elif E=='beagle':put([(.66,.42,-.045),(.93,.44,-.034),(1.11,-.06,-.006),(1.06,-.74,.016)],[.056,.086,.112,.092],[.034,.042,.046,.040],(-.32,0,1),(.92,.44,-.03))
        elif E in('malt','shih'):put([(.60,.52,-.05),(.92,.50,-.040),(1.10,-.04,-.012),(1.07,-.80,.012)],[.050,.080,.104,.092],[.034,.046,.054,.050],(-.34,0,1),(.90,.52,-.03))
        elif E=='button':put([(.46,.58,-.045),(.70,.88,-.020),(.92,.80,.050),(1.00,.36,.112)],[.084,.100,.094,.044],[.044,.054,.054,.042],(-.55,-.25,1),(.66,.80,-.03))
        elif E=='fold':put([(.50,.62,-.04),(.57,.83,-.010),(.68,.79,.070),(.73,.50,.120)],[.080,.096,.088,.046],[.028,.033,.032,.026],(1,-.62,.0),(.56,.78,.0))
        elif E=='puff':put([(.60,.46,-.03),(1.00,.50,-.03),(1.24,-.22,-.005),(1.18,-1.08,.015)],[.050,.084,.118,.118],[.040,.062,.080,.086],(-.45,0,1),(.95,.42,-.03),bump=(.006,1.0),n=26,m=24)
        else:put([(.50,.20,-.06),(.66,.20,-.06),(.74,-.04,-.050),(.72,-.24,-.040)],[.030,.040,.050,.040],[.020,.030,.030,.030],(-.06,0,1),(1.1,.30,-.05),n=24)
    # 꼬리: 매끈한 길을 따라 훑은 조각. 뿌리는 엉덩이 속에 묻는다
    T=b['tail'];z0=hz-rx*.80;y0=by+ry*.50
    K,W,Td,dn=dict(
        mid=([(0,.055,-.040),(0,.140,-.075),(0,.225,-.062),(0,.275,-.005)],[.050,.050,.052,.046,.030],None,None),
        curl=([(0,.085,-.042),(0,.185,-.040),(0,.240,.040),(0,.200,.120),(0,.120,.130)],[.050,.062,.076,.080,.072,.056],None,None),
        sickle=([(0,.080,-.050),(0,.185,-.070),(0,.275,-.020),(0,.318,.062),(0,.292,.140)],[.052,.066,.080,.080,.062,.030],None,None),
        brush=([(0,.070,-.055),(0,.170,-.085),(0,.270,-.050),(0,.325,.035),(0,.305,.125)],[.050,.070,.096,.106,.098,.070,.040],None,None),
        bgl=([(0,.060,-.045),(0,.160,-.080),(0,.260,-.070),(0,.345,-.020)],[.044,.042,.042,.038,.022],None,None),
        over=([(0,.085,-.040),(0,.190,-.060),(0,.262,.000),(0,.262,.090),(0,.190,.140)],[.040,.052,.070,.078,.070,.044],None,None),
        fan=([(0,.080,-.045),(0,.190,-.070),(0,.300,-.030),(0,.350,.060),(0,.310,.140)],[.050,.080,.120,.138,.120,.060],None,None),
        feather=([(0,.040,-.070),(0,.115,-.145),(0,.215,-.175),(0,.310,-.140)],[.050,.060,.074,.072,.036],None,[.0,.0,.030,.060,.060,.010]),
        flag=([(0,.030,-.085),(0,.050,-.190),(0,.090,-.290),(0,.150,-.375)],[.050,.050,.048,.044,.026],None,None),
        chi=([(0,.075,-.060),(0,.180,-.100),(0,.275,-.055),(0,.290,.040)],[.034,.033,.032,.028,.018],None,None),
        nub=([(0,.018,-.040),(0,.050,-.066),(0,.088,-.066)],[.050,.048,.044,.038],None,None),
        stub=([(0,.018,-.036),(0,.048,-.066),(0,.084,-.076)],[.050,.056,.056,.044],None,None),
        thin=([(0,.030,-.060),(0,.080,-.140),(0,.150,-.200),(0,.235,-.225)],[.046,.040,.033,.025,.014],None,None),
        puff=([(0,.050,-.030),(0,.100,-.040),(0,.140,-.030)],[.050,.054,.056,.054],None,None),
        pom=([(0,.050,-.028),(0,.095,-.042),(0,.140,-.044)],[.034,.034,.032,.032],None,None),
        cat=([(0,.030,-.070),(0,.105,-.140),(0,.205,-.160),(0,.300,-.125)],[.044,.041,.040,.040,.036],None,None),
        catlong=([(0,.035,-.080),(0,.120,-.155),(0,.240,-.170),(0,.345,-.120)],[.040,.037,.036,.036,.032],None,None),
        whip=([(0,.040,-.080),(0,.140,-.155),(0,.270,-.165),(0,.390,-.105)],[.040,.034,.030,.027,.020],None,None),
        catfat=([(0,.030,-.070),(0,.100,-.135),(0,.190,-.155),(0,.270,-.120)],[.054,.054,.055,.055,.048],None,None),
        plume=([(0,.050,-.060),(0,.130,-.115),(0,.225,-.140),(0,.315,-.140),(0,.385,-.115)],[.066,.098,.132,.146,.122,.050],None,None))[T]
    o=A([0,y0,z0]);W=[W[0]*.30,W[0]*1.10]+list(W[1:]);K=[o+A([0,-.030,.080])]+[o]+[o+A(p) for p in K];V,Q,t,u,v=sweep(K,W,Td or W,(1,0,0),m=20,n=34 if len(K)>5 or T in('plume','puff') else 26,down=dn,tip=1.6 if W[-1]<.03 else 1.)
    us=np.linspace(0,1,200);Cs=spl(K,us)[0];t0=us[np.linalg.norm(Cs-o,axis=1).argmin()];tt=np.clip((t-t0)/(1-t0),0,1)*3;pt=[spl(K,np.array([t0+(1-t0)*f]))[0][0] for f in(0,1/3,2/3,1)]
    J['t1'],J['t2'],J['t3'],J['_te']=[tuple(p) for p in pt];w=np.zeros((len(V),len(BN)));a_,c_,e_=ss(.0,.35,tt),ss(.45,1.55,tt),ss(1.45,2.55,tt);w[:,0]=1-a_;w[:,5]=a_*(1-c_);w[:,6]=a_*c_*(1-e_);w[:,7]=a_*c_*e_;EX.append(dict(k='tail',V=V,Q=Q,W=w,t=tt))
    e0,e1=spl(K,np.array([t0+(1-t0)*.13]))[0][0],spl(K,np.array([t0+(1-t0)*.02]))[0][0];w0=W[2];PR.append(('mound',lambda P:rcone(P,e1+A([0,-.045,.050]),e0,w0*1.55,w0*.82),lambda P:{0:1-ss(e1[2]+.06,e1[2]-.03,P[:,2])*.62,5:ss(e1[2]+.06,e1[2]-.03,P[:,2])*.62},.095 if T=='plume' else .055))   # 꼬리 뿌리를 감싸는 살
    def wt(V):
        w=np.zeros((len(V),len(BN)));t=tor(V);w[:,0]=t[0];w[:,1]=t[1];return w
    one_=lambda n,m:np.tile(np.eye(len(BN))[BI[n]],(m,1))
    if T=='pom':V,Q=pom(pt[3]+A([0,.060,.004]),(.110,.108,.110),.0,13);J['_te']=tuple(pt[3]+A([0,.10,0]));EX.append(dict(k='tail',V=V,Q=Q,W=one_('t3',len(V)),t=np.full(len(V),3.)))
    if T=='puff':V,Q=pom(pt[3]+A([0,-.012,.022]),(.128,.124,.132),.0,15);EX.append(dict(k='tail',V=V,Q=Q,W=one_('t3',len(V)),t=np.full(len(V),3.)))   # 등에 얹힌 솜 꼬리
    if b['fluff']=='poodle':
        for f in('F','H'):
            for s,x in(('L',1),('R',-1)):V,Q=pom((x*lx,pw*1.20,J[f+s+'u'][2]+.010),(.106,.094,.114),.0,12,a=14,b=22);EX.append(dict(k='cuff',V=V,Q=Q,W=one_(f+s+'p',len(V))))   # 발목 방울
    if b['_n']=='shih':# 사과머리: 정수리 털을 묶어 올린 솔 + 분홍 고무줄(혀와 같은 색 표식)
        c=hc+A([0,hy*.905,.020]);
        for j in range(10):# 분수처럼 벌어지는 털 다발
            a=j*2.39996 if j else 0;l=(1.0,.92,.66,.98,.62,1.0,.70,.90,.64,.96)[j];o=1. if j else .0;d_=A([np.sin(a),0,np.cos(a)])*o;up=1.55-.60*l if j else 1.42;S_=(np.cos(a),0,-np.sin(a)) if j else (1,0,0)
            V,Q,t,u,v=sweep([c+A([0,y*up,0])+d_*r for r,y in((.004,-.040),(.012*l,.024),(.040*l,.074),(.074*l,.076),(.104*l,.040))],[.026,.024,.032,.026,.006],[.020,.020,.024,.020,.006],S_,m=12,n=12);EX.append(dict(k='cuff',V=V,Q=Q,W=one_('head',len(V)),wh=1))
        a=np.linspace(0,2*np.pi,24,endpoint=False);e_=np.linspace(0,2*np.pi,10,endpoint=False);V=A([[(.040+.013*np.cos(z))*np.cos(y),.026+.014*np.sin(z),(.040+.013*np.cos(z))*np.sin(y)] for y in a for z in e_])+c;I=np.arange(240).reshape(24,10);Q=np.stack([I,np.roll(I,-1,1),np.roll(np.roll(I,-1,0),-1,1),np.roll(I,-1,0)],-1).reshape(-1,4)
        if (mnorm(V,Q)*(V-c-A([0,.026,0]))).sum()<0:Q=Q[:,::-1]
        EX.append(dict(k='cuff',V=V,Q=Q,W=one_('head',len(V)),pk=1))
    b['_ex']=EX;b['_pt']=pt;b['_by']=by
    return J,PR,hc

def field(P,PR):
    """부드럽게 합친 거리. 다리·꼬리·머리는 몸과, 귀는 머리와"""
    d=None
    for n,f,w,k in PR:
        e=f(P);d=e if d is None else smin(d,e,k)
    return d
def grad(P,PR,e=.004):
    G=np.zeros_like(P)
    for i in range(3):
        o=np.zeros(3);o[i]=e;G[:,i]=field(P+o,PR)-field(P-o,PR)
    return G/np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9)
def axis(lo,hi,h,f=None):
    """축 눈금: f=(가운데, 반너비, 배율)이면 그 둘레만 촘촘하게"""
    x=[lo]
    while x[-1]<hi:x.append(x[-1]+h*(1-(1-f[2])*float(1-ss(f[1],f[1]+.06,abs(x[-1]-f[0]))) if f else 1))
    return A(x)
def nets(PR,lo,hi,h,fine=(None,)*3):
    """표면 그물"""
    ax=[axis(lo[i],hi[i],h,fine[i]) for i in range(3)];n=A([len(a) for a in ax])
    X=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);F=np.concatenate([field(X[i:i+60000],PR) for i in range(0,len(X),60000)]).reshape(n)
    S=F<0;nc=n-1;acc=np.zeros((*nc,3));cnt=np.zeros(nc)
    I=np.stack(np.meshgrid(*[np.arange(m) for m in nc],indexing='ij'),-1)
    C=[(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]
    g=lambda c,Z:Z[c[0]:c[0]+nc[0],c[1]:c[1]+nc[1],c[2]:c[2]+nc[2]]
    for a in C:
        for x in range(3):
            if a[x]:continue
            c=list(a);c[x]=1;fa,fb=g(a,F),g(c,F);m=(fa<0)!=(fb<0);t=np.where(m,fa/np.where(m,fa-fb,1),0)
            p=np.broadcast_to(A(a,float),(*nc,3)).copy();p[...,x]+=t;acc+=p*m[...,None];cnt+=m
    M=cnt>0;id_=np.full(nc,-1);id_[M]=np.arange(M.sum());V=I[M]+acc[M]/cnt[M][:,None];V=np.stack([np.interp(V[:,i],np.arange(n[i]),ax[i]) for i in range(3)],1)
    Q=[]
    for x in range(3):
        y,z=(x+1)%3,(x+2)%3;sl=[slice(None)]*3;s2=[slice(None)]*3;sl[x]=slice(0,-1);s2[x]=slice(1,None)
        a,b=S[tuple(sl)],S[tuple(s2)];W=np.argwhere(a!=b);fl=a[tuple(W.T)]
        ok=(W[:,y]>0)&(W[:,z]>0)&(W[:,y]<nc[y])&(W[:,z]<nc[z]);W,fl=W[ok],fl[ok]
        def at(dy,dz):
            q=W.copy();q[:,y]-=dy;q[:,z]-=dz;return id_[tuple(q.T)]
        q=np.stack([at(1,1),at(0,1),at(0,0),at(1,0)],1);q[~fl]=q[~fl][:,::-1];Q.append(q)
    return V,np.concatenate(Q)
def relax(V,Q,PR,it=6):
    n=len(V);E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]);E=np.unique(np.sort(E,1),axis=0)
    for k in range(it):
        S=np.zeros_like(V);c=np.zeros(n)
        for a,b in((0,1),(1,0)):np.add.at(S,E[:,a],V[E[:,b]]);np.add.at(c,E[:,a],1)
        L=S/c[:,None]-V;N=grad(V,PR);L-=N*(L*N).sum(1,keepdims=True);V=V+L*.5
        for _ in range(2):V=V-grad(V,PR)*np.clip(field(V,PR),-.02,.02)[:,None]*.9
    V[:,1]=np.maximum(V[:,1],0);return V

def puffs(b,PR,J,hc):
    """긴 털·다듬은 털: 혹 대신 크고 매끈한 덩어리 + 아래로 갈래지는 자락"""
    F=b['fluff'];out=list(PR);by=b['_by'];X,Y,Z=hc;fz,hz=b['fz'],b['hz'];rx,ry=b['br'];n_=b['_n']
    if not F:return PR
    near=lambda P:weights(P,PR,raw=True);CH=lambda P:{1:np.ones(len(P))}
    def add(f,k,w=near):out.append(('puff',f,w,k))
    big=lambda c,r,k=.05,R=None:add(lambda P,c=A(c,float),r=r:ell(P,c,r,R),k)
    if F=='poodle':big((0,by+.010,fz-.010),(rx*1.22,ry*1.22,rx*1.20),.06)
    if F=='bichon':
        bc=A([0,by+.004,(fz+hz)/2]);bs=A([rx*.98,ry*.98,(fz-hz)/2+rx*.92]);add(lambda P:cloud(P,bc,bs,26,.092,.060,None,5),.035)
        for f in(fz,hz):
            for x in(1,-1):add(lambda P,x=x,f=f:rcone(P,(x*b['lx'],b['leg']*.95,f),(x*b['lx'],.098,f+.012),.092,.106),.035)       # 아래로 퍼지는 기둥 다리
    if F=='gold':
        add(lambda P:ell(P,(0,by+.030,fz+.058),(.180,.168,.150)),.028,CH)
        big((0,by+.085,fz+.010),(.168,.150,.165),.08)   # 목둘레 갈기 자리
        for x in(1,-1):add(lambda P,x=x:rcone(P,(x*(b['lx']-.006),b['leg']*1.02,hz-.030),(x*(b['lx']-.002),b['leg']*.62,hz-.092),.112,.036),.040);add(lambda P,x=x:rcone(P,(x*b['lx'],b['leg']*.95,fz-.020),(x*b['lx'],b['leg']*.52,fz-.070),.076,.030),.035)
    if F=='pom':# 공처럼 부푼 몸 + 얼굴을 받치는 갈기
        big((0,by+.012,(fz+hz)/2),(rx*1.20,ry*1.18,(fz-hz)/2+rx*1.0),.05);big((0,by+.085,fz-.020),(.208,.185,.185),.07);add(lambda P:ell(P,(0,by+.040,fz+.050),(.196,.190,.160)),.040,CH);big((0,Y-.062,Z-.105),(.262,.218,.165),.06)
    if F=='ruff':add(lambda P:cape(P,(0,by+.050,fz+.020),(.176,.190,.166),9,by-.080,by+.10,.058),.020,CH)
    if F=='long':
        big((0,by+.030,hz-.010),(.180,.160,.165),.05)
        big((0,by+.012,(fz+hz)/2-.01),(rx*1.04,ry*1.08,(fz-hz)/2+rx*.94),.05)
        add(lambda P:ell(P,(0,by+.030,fz+.058),(.222,.190,.186)),.024,CH);big((0,by+.105,fz-.010),(.222,.150,.195),.09)                                                     # 가슴 솜털: 둥글고 통통한 덩어리 하나(면은 매끈하게, 물결은 색 경계로만)
        for x in(1,-1):big((x*.138,Y-.050,Z-.014),(.148,.150,.165),.07)
    return out
def cape(P,c,r,n,yf,yb,am,k=.022,R=None):
    """긴 털 자락: 매끈한 덩어리의 아랫단만 톱니로 끊는다(면에는 골을 파지 않는다 — 심플하게). 단 높이는 앞 yf, 뒤 yb"""
    c=A(c,float);q=P-c;q=q if R is None else q@R;ph=np.arctan2(np.abs(q[:,0])/r[0],q[:,2]/r[2]);x=ph*n/(2*np.pi);t=np.abs((x%1)-.5)*2;t=1-np.sqrt((1-t)**2+.02)+.02;f=.5+.5*np.cos(ph)
    hem=yb+(yf-yb)*f-am*t;return -smin(-ell(q,(0,0,0),r),-(hem-P[:,1])*.85,k)
def fan(P,hc,hr,n,am,sd):
    """볼 털: 정면에서 볼 아래 옆으로 부채처럼 갈래진다"""
    q=P-hc;a=np.degrees(np.arctan2(q[:,1]/hr[1],np.abs(q[:,0])/hr[0]));u=np.clip((a+72)/70,0,1);x=u*n;L=A([.35,.85,1,.75,.6])[np.minimum(x.astype(int),4)];k=np.abs(np.sin(np.pi*np.clip(x,0,n)))**.7*L*((a>-72)&(a<-2))*ss(-.20,-.05,q[:,2])
    s=1+am*k*ss(.20,.55,np.hypot(q[:,0]/hr[0],q[:,1]/hr[1]));return ell(q/np.c_[s,1+(s-1)*.25,np.ones(len(s))],(0,-hr[1]*.10,-.030),(hr[0]*1.0,hr[1]*.90,hr[2]*.80))*.8
def weights(P,PR,raw=False,k=.022):
    W=np.zeros((len(P),len(BN)));Ds=[f(P) for n,f,w,kk in PR];m=np.min(Ds,0)
    for (n,f,w,kk),d in zip(PR,Ds):
        a=np.exp(-np.maximum(d-m,0)/k);a[d-m>.14]=0
        if a.max()<1e-4:continue
        for i,x in w(P).items():W[:,i]+=a*x
    W/=W.sum(1,keepdims=True)
    return {i:W[:,i] for i in range(len(BN)) if W[:,i].max()>0} if raw else W

def marks(b,P,N,W,hc,J,PR,seam=-.2,tt=None):
    """무늬 값(양수 = 안쪽, 단위 = 거리): 흰1 주둥이·가슴·배·발 / 흰2 크게(이마 줄·가슴·다리) / 짙은(귀·얼굴 가운데·발·꼬리) / 얼룩"""
    q=P-hc;hr=A(b['head']);r=np.linalg.norm(q,axis=1);ax=np.abs(P[:,0]);H=W[:,2]+W[:,3]+W[:,4];by=b['_by'];w,h,l,my,mz=b['muz'];dog=b['kind']=='dog'
    front=np.where(q[:,2]>0,0,-9.*np.abs(q[:,2]));ear=W[:,3]+W[:,4];tt=np.zeros(len(P)) if tt is None else tt;seam=np.full(len(P),float(seam));tail=W[:,5]+W[:,6]+W[:,7];bd=1-np.clip(H*1.6,0,1);T=lambda *f:np.max(f,0)
    E2=lambda cx,cy,rx,ry:(1-np.hypot((q[:,0]-cx)/rx,(q[:,1]-cy)/ry))*min(rx,ry)
    El=lambda cx,cy,rx,ry:(1-np.hypot((ax-cx)/rx,(q[:,1]-cy)/ry))*min(rx,ry)
    hm=np.where(H>.5,0,-(.5-H)*.5);off=np.where(H<=.5,0,-(H-.5)*.5);ne=-ear*.4
    legm=np.max([W[:,i] for i in range(8,20)],0)*0+W[:,8:20].sum(1)
    paw=lambda y:np.minimum(y-P[:,1],(legm-.30)*.4)
    chest=(1-np.hypot(P[:,0]/.112,np.where(P[:,1]>by+.01,(P[:,1]-(by+.01))/.17,(P[:,1]-(by+.01))/.125)))*.11-np.maximum(b['fz']+.05-P[:,2],0)*1.2
    chest=np.minimum(np.minimum(chest,(bd-.05)*.3),(.80-legm)*.20)
    belly=np.minimum(np.minimum(by-b['br'][1]*.50-P[:,1],(.42-legm)*.16),np.minimum(.14-ax,(P[:,2]-b['hz']-.09)*.4))+off
    tip=np.minimum((tt-2.25)*.10,(tail-.3)*.6)
    muzE=np.minimum(E2(0,my-.012,w*1.20,h*1.22),.2)+front+ne+hm if dog else np.minimum(T(El(w*.46,my-.004,w*.80,h*1.10),E2(0,my-.045,w*1.15,h*.85)),.2)+front+ne+hm
    W1=T(muzE,chest,belly,paw(b['paw']*.62));k=b['_n']
    cheekW=np.minimum(T(El(hr[0]*.50,-hr[1]*.46,hr[0]*.46,hr[1]*.42),E2(0,my,w*1.25,h*1.35)),.2)+front+ne+hm
    blaze=np.minimum(.045-np.abs(q[:,0])*1.0+np.maximum(-q[:,1]-.02,0)*.75,hr[1]*1.02-q[:,1])+np.where(q[:,2]>0,0,-.3)+ne+hm
    under=T(cheekW,np.where(H<.98,1,0)*-.2)
    if k=='chi':# 사용자 사진: 흰 주둥이가 눈 안쪽을 지나 눈썹 위로 휘어 오르고, 볼 아래와 가슴까지 희다. 이마의 황갈색은 미간으로 뾰족하게 내려온다
        W1=T(np.minimum(T(E2(0,my-.006,w*1.45,h*1.45),El(.080,-.020,.036,.066),El(.112,.034,.048,.026),El(.092,-.112,.108,.076)),.2)+front+ne+hm,chest+.026,belly+.01,paw(b['paw']*1.0))
    if k=='shiba':W1=T(cheekW,chest+.02,belly,paw(b['leg']*.42),np.minimum(np.minimum((tt-1.2)*.08,(N[:,2]*.75+N[:,1]*-.45+.10)*.06),(tail-.3)*.6))
    if k=='jindo':W1=T(muzE-.010,chest+.004,-.2+0*ax,np.minimum(np.minimum((tt-1.4)*.045,(N[:,2]*.75+N[:,1]*-.45+.10)*.040),(tail-.3)*.6))
    if k=='corgi':W1=T(blaze,muzE+.012,chest+.080,np.minimum(np.minimum(b['hz']-b['br'][0]*.80-P[:,2],by+.010-P[:,1]),(bd-.3)*.4)+off,belly+.02,paw(b['leg']*.95),np.minimum(.085-np.abs(P[:,2]-(b['fz']+.045))*.9,(bd-.3)*.3)+off)
    if k=='poodle':W1=muzE+.006
    if k=='pom':W1=T(muzE+.008,chest+.030,belly+.02,np.minimum(np.minimum((tt-1.5)*.05,(N[:,2]*-.7+N[:,1]*-.4+.05)*.05),(tail-.3)*.6))
    if k=='beagle':# 흰 주둥이와 미간 줄, 흰 목·가슴·배·다리, 꼬리 끝
        bz=np.minimum(.031-np.abs(q[:,0])+np.maximum(-q[:,1]-.0,0)*.75,hr[1]*.88-q[:,1])+np.where(q[:,2]>0,0,-.3)+ne+hm
        W1=T(np.minimum(bz,.2),muzE+.014,chest+.060,belly+.03,paw(b['leg']*.74),np.minimum(.060-np.abs(P[:,2]-(b['fz']+.05))*.9,(bd-.3)*.3)+off,np.minimum((tt-1.7)*.09,(tail-.3)*.6))
    if k=='shih':# 이마로 올라가며 넓어지는 흰 줄, 흰 수염·목·다리, 꼬리 끝
        bz=np.minimum(np.minimum(.030-np.abs(q[:,0])+np.maximum(q[:,1]-.02,0)*.30+np.maximum(-q[:,1]-.02,0)*.75,.2),.2)+np.where(q[:,2]>-.03,0,-9.*np.abs(q[:,2]+.03))+ne+hm
        W1=T(bz,muzE+.020,chest+.060,belly+.03,paw(b['leg']*.95),np.minimum(.075-np.abs(P[:,2]-(b['fz']+.02))*.9,(bd-.3)*.3)+off,np.minimum((tt-1.5)*.08,(tail-.3)*.6))
    if k=='persian':W1=T(np.minimum(E2(0,my-.006,w*1.40,h*1.30),.2)+front+ne+hm,paw(b['leg']*.45))
    if k=='husky':
        W1=T(cheekW+.012,np.minimum(El(.092,.064,.056,.058),.2)+front+ne+hm,chest+.035,belly+.02,paw(b['leg']*.80),np.minimum((tt-1.9)*.09,(tail-.3)*.6))
    if k=='golden':# 얼굴은 온통 금빛, 가슴·배·다리 뒤·꼬리 밑 긴 털만 옅다
        lg=np.where(P[:,2]>(b['fz']+b['hz'])/2,b['fz'],b['hz']);back=np.minimum(np.minimum((lg-.062-P[:,2])*.9,(legm-.25)*.4),b['leg']*1.05-P[:,1])
        W1=T(chest+.040,belly+.02,back,np.minimum((-N[:,1]-.25)*.10,(tail-.3)*.6))
    W2=T(blaze+.004,cheekW*.9,chest+.045,belly+.035,paw(b['leg']*.86),tip)
    if k=='kshort':# 턱시도: 눈은 검은 탈 안에, 미간으로 뾰족하게 올라가는 흰 주둥이 + 턱받이 + 양말
        tux=np.minimum(np.minimum(.006-np.abs(q[:,0])+np.maximum(.075-q[:,1],0)*.62,.080-q[:,1]),.2)+front+ne+hm
        W2=T(tux,muzE+.012,chest+.030,belly+.01,paw(b['leg']*.50),tip)
    DK=T(seam,paw(b['leg']*.62),np.minimum((tt-.75)*.09,(tail-.1)*.6))
    if k=='poodle':DK=T(seam,paw(b['leg']*.62),np.minimum((tt-.75)*.09,(tail-.1)*.6))
    if k in('bichon','malt','pom','shih'):DK=seam
    if k=='beagle':DK=T(-.2+0*ax,np.minimum(np.minimum(np.minimum(P[:,1]-(by-.010),(b['fz']-.005-P[:,2])*.6),(bd-.3)*.4)+off,(.45-legm)*.2),np.minimum((tail-.3)*.6,(1.75-tt)*.09))   # 등의 검은 안장
    if k=='poodle':DK=T(seam,np.minimum((tail-.3)*.6,(tt-2.7)*.3))
    if k=='fold':DK=seam
    if k=='jindo':DK=seam
    if k=='chi':DK=T(-.2+0*ax,np.minimum(np.minimum(P[:,1]-(by+.045),(N[:,1]+.1)*.12),(bd-.3)*.4),np.minimum((N[:,1]*.6-N[:,2]*.8-.1)*.06,(tail-.3)*.6))   # 등과 꼬리 위쪽은 짙다
    if k=='siam':DK=T(DK,np.minimum(E2(0,-.055,.150,.135),.2)+front+ne+hm)
    if k in('mix','dachs','golden','husky'):DK=T(seam,np.minimum((tt-2.0)*.09,(tail-.3)*.6)*(k!='mix')-.2*(k=='mix'),paw(b['paw']*.95) if k=='mix' else -.2+0*ax)
    if k=='husky':DK=T(seam,np.minimum(.050-np.abs(q[:,0])*.55+(q[:,1]-.05)*.35,.2)*1.+front+ne+hm)
    if k=='mix':DK=T(DK,.112-np.linalg.norm(P-(hc+A([.138,.004,.205])),axis=1))
    if k=='golden':DK=seam
    if k=='dachs':
        W1=T(np.minimum(E2(0,my-.02,w*1.15,h*1.0),.2)+front+ne+hm,chest-.022,paw(b['leg']*.62))
    if k=='mix':W1=T(np.minimum(muzE,(q[:,1]+hr[1]*.60)*.8),np.minimum(np.minimum(.004-np.abs(q[:,0])+np.maximum(.10-q[:,1],0)*.24,.10-q[:,1]),.2)+front+ne+hm,tip,chest,belly,-.2+0*ax)
    S3=lambda c,rr:rr-np.linalg.norm(P-A(c),axis=1)
    SP=T(S3(hc+A([.19,.13,.10]),.185)+ne*0,S3((-.10,by+.12,b['hz']+.04),.150),S3((.13,by+.02,.0),.115),np.minimum((tt-1.2)*.08,(tail-.3)*.6),(W[:,4]-.35)*.1)
    if k=='chi':SP=-.2+0*SP
    if k=='beagle':SP=seam   # 귀는 머리보다 조금 짙다
    if k=='jindo':SP=T(paw(b['leg']*.45),-.2+0*ax)
    if k=='persian':SP=np.minimum(E2(0,-.040,.158,.120),.2)-.004+front+ne+hm;DK=T(seam,np.minimum((tt-.95)*.034,(tail-.2)*.6),paw(b['leg']*.62))
    SP2=T(S3(hc+A([-.20,.10,.02]),.175),S3((.10,by+.14,b['hz']+.02),.120),S3((-.13,by+.03,b['fz']-.12),.095))
    return np.stack([W1,W2,DK,SP],1),SP2,tt,tail,H

def build(name,h=None):
    h=h or (.0200 if name in('golden','persian','husky','bichon','malt','pom','shih') else .0228)   # 얇은 귀·털끝이 있는 품종은 조금 촘촘하게
    b=BREED[name];b['_n']=name;J,PR,hc=model(b);PQ=puffs(b,PR,J,hc);EX=b['_ex']
    FN=((0.,.13,.66),(hc[1]-.05,.12,.66),(hc[2]+.27,.10,.66)) if name in HEAD else (None,)*3;V,Q=nets(PQ,A([-.75,-.0601,-.95]),A([.75,1.5,.85]),h,FN);V=relax(V,Q,PQ);N=grad(V,PQ)
    # 떨어진 조각 버리기
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    e=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]]]);_,lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2));keep=lb==np.bincount(lb).argmax();mp=np.cumsum(keep)-1;Q=mp[Q[keep[Q[:,0]]]];V,N=V[keep],N[keep]
    flo=V[:,1]<1e-4;N[flo]=(0,-1,0)
    W=weights(V,PQ);Wm=W.copy();Wm[:,0]+=Wm[:,5:8].sum(1);Wm[:,5:8]=0;F,SP2,tt,tail,H=marks(b,V,N,Wm,hc,J,PR)   # 꼬리 뿌리 살은 무늬로는 몸
    E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);cn=np.bincount(E.ravel(),minlength=len(V))[:,None]
    F=np.clip(np.c_[F,SP2],-.2,.2)
    for _ in range(22):# 뼈 가중치: 앞다리 뿌리는 이웃과 넉넉히 고르게 → 앞발을 들 때 겨드랑이가 톱니처럼 뜯기지 않는다
        Z=np.zeros_like(W);np.add.at(Z,E[:,0],W[E[:,1]]);np.add.at(Z,E[:,1],W[E[:,0]]);q_=(np.minimum(1,W[:,1]*6)*np.minimum(1,(W[:,8]+W[:,11])*6)*.55+(.35 if _<3 else 0))[:,None];q_=np.minimum(q_,.6);W=W*(1-q_)+Z/cn*q_
    for _ in range(8):
        Z=np.zeros_like(F);np.add.at(Z,E[:,0],F[E[:,1]]);np.add.at(Z,E[:,1],F[E[:,0]]);F=F*.4+Z/cn*.6
    F,SP2=F[:,:4],F[:,4]
    if name in('shiba','dachs','jindo','chi'):# 눈썹 점은 다듬기에 지워지지 않게 나중에
        q=V-hc;bx,by_,rx,ry=(.088,.062,.034,.026) if name=='shiba' else (.084,.064,.028,.022) if name in('jindo','chi') else (.090,.074,.030,.024);F[:,3 if name in('jindo','chi') else 0]=np.maximum(F[:,0],np.where(q[:,2]>0,(1-np.hypot((np.abs(q[:,0])-bx)/rx,(q[:,1]-by_)/ry))*ry,-.2))
    G=np.zeros((len(V),4));G[:,0]=-.3;G[:,1]=SP2;G[:,2]=-1
    P0=[V]
    for e in EX:# 조각 붙이기
        v,q=e['V'],e['Q'];n=mnorm(v,q);
        if e['k']=='tail':
            m_=ss(.12,.62,e['t'])[:,None];n=n*m_+grad(v,PQ)*(1-m_);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        if e.get('rt'):m_=ss(.16,.42,e['t'])[:,None];n=n*m_+grad(v,PQ)*(1-m_);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        pw_=np.zeros_like(e['W']);tt_=None
        if e['k']=='ear':pw_[:,e['i']]=1
        elif e['k']=='tail':pw_[:,5]=1;tt_=e['t']
        else:pw_=e['W']
        f,sp2,*_=marks(b,v,n,pw_,hc,J,PR,.2 if e['k']=='ear' else -.2,tt_);f=np.clip(f,-.2,.2);g=np.zeros((len(v),4));g[:,0]=-.3;g[:,1]=np.clip(sp2,-.2,.2);g[:,2]=e['t'] if tt_ is not None else -.5
        if e['k']=='cuff':f[:]=-.2
        if name=='jindo' and e['k']=='ear':f[:,2]=np.clip((e['t']-.55)*.10,-.2,.2)   # 귀 끝으로 갈수록 누렇다
        if e.get('wh'):f[:]=-.2;f[:,0]=.2;g[:,2]=-1
        if e.get('pk'):g[:,0]=.16;g[:,2]=1
        if e.get('inn'):g[:,0]=np.where(e['v']>0,np.minimum(.056-np.abs(e['u'])*.095,np.minimum(e['t']-.20,.86-e['t'])*.16),-.3)
        k=len(V);V=np.r_[V,v];N=np.r_[N,n];Q=np.r_[Q,q+k];W=np.r_[W,e['W']];F=np.r_[F,f];G=np.r_[G,g];e['n']=(k,k+len(v))
    # 그늘: 몸은 조각까지, 조각은 몸까지 함께 본다(가까운 겉면 점으로 잰다)
    from scipy.spatial import cKDTree as KD
    nb=len(P0[0]);ao=np.ones(len(V));TL=np.ones(len(V)-nb,bool)
    for e in EX:
        if e['k']=='tail':TL[e['n'][0]-nb:e['n'][1]-nb]=False
    PV,PN=V[nb:][TL],N[nb:][TL];tr_=KD(PV)
    for d,w in((.03,.42),(.07,.36),(.14,.30)):
        X=V+N*d;f=np.full(len(V),9.);f[:nb]=field(X[:nb],PQ);f[nb:]=np.maximum(field(X[nb:],PQ),0)
        dd,ii=tr_.query(X[:nb],distance_upper_bound=d*1.2);ok=np.isfinite(dd);sg=np.where(ok,((X[:nb]-PV[np.minimum(ii,len(PV)-1)])*PN[np.minimum(ii,len(PV)-1)]).sum(1),9);f[:nb]=np.where(ok,np.minimum(f[:nb],np.maximum(np.where(sg<0,0,dd),0)),f[:nb])
        ao-=w*np.clip(1-f/d,0,1)
    for e in EX:
        if e['k']=='tail':a,b_=e['n'];ao[a:b_]=np.maximum(ao[a:b_],.80)
    if name in('bichon','malt'):ao=.55+.45*np.clip(ao,0,1)   # 흰 털의 접힌 그늘이 때처럼 보이지 않게
    G[:,3]=np.clip(ao,0,1)
    # 코: 따로 붙이는 작은 덩어리(색 섞임 없음)
    w,hh,l,my,mz=b['muz'];nr=A(b['nose']);S=A([0,hc[1]+my+hh*(.46 if b['kind']=='dog' else .52),hc[2]+.6]);
    for _ in range(80):S=S-A([0,0,1])*float(field(S[None],PQ)[0])*.8
    bn,bq=ball(0,1);sh=bn.copy();sh[:,0]*=1+.18*sh[:,1];nv=S+A([0,0,-nr[2]*.25])+sh*nr;nn=bn/nr;nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    k=len(V);V=np.r_[V,nv];N=np.r_[N,nn];Q=np.r_[Q,bq+k];w2=np.zeros((len(nv),len(BN)));w2[:,2]=1;W=np.r_[W,w2];F=np.r_[F,np.full((len(nv),4),-.3)];g=np.full((len(nv),4),-.3);g[:,0]=9;g[:,2]=-1;g[:,3]=1;G=np.r_[G,g]
    J['tng']=J['head']
    if b['kind']=='dog':# 혀: 입 안에서 나와 아랫입술에 얹혀 늘어진다. 입을 다물면 뼈 크기 0
        gd=name=='golden';ym=S[1]-(.094 if gd else .090);z1=S[2]+.05;pz=lambda y:(lambda q:[q.__setitem__(slice(None),q-A([0,0,1])*float(field(q[None],PQ)[0])*.7) for _ in range(60)] and q[2])(A([0,y,z1]))
        ylip=ym-.034 if gd else ym-.030;zl=pz(ylip);zi=min(pz(ym),zl)-.022;w_=.028 if gd else min(.024,b['nose'][0]*.62);R0=A([0,ym,zi]);L_=.046 if gd else .036
        K=[R0,A([0,(ym+ylip)/2+.012,(zi+zl)/2+.004]),A([0,ylip+.008,zl+.006]),A([0,ylip-L_*.45,max(pz(ylip-L_*.45),zl-.012)+.010]),A([0,ylip-L_,max(pz(ylip-L_),zl-.022)+.007])]
        v,q_,t_,u_,v_=sweep(K,[w_*.80,w_*1.0,w_*1.06,w_*1.08,w_*.80],[.008,.009,.009,.009,.007],(1,0,0),m=18,n=18);n_=mnorm(v,q_);J['tng']=tuple(R0)
        k=len(V);V=np.r_[V,v];N=np.r_[N,n_];Q=np.r_[Q,q_+k];w2=np.zeros((len(v),len(BN)));w2[:,BI['tng']]=1;W=np.r_[W,w2];F=np.r_[F,np.full((len(v),4),-.3)];g=np.full((len(v),4),-.3);g[:,0]=.16;g[:,2]=t_;g[:,3]=1;G=np.r_[G,g]
    # 앉을 때만 나오는 둥근 허벅지: 서 있을 때는 몸속에 접혀 있다(뼈 hqL·hqR). 무늬는 옆구리 것을 이어받는다
    lr_=b['lr'];sq=.5*(b['br'][0]+.14);HQ=A(b.get('hq',(sq*.62,sq*1.06,sq*1.30)))*(A([1,1,1]) if b['leg']>.2 else A([.92,.80,.95]));by=b['_by']
    for i,x in((BI['hqL'],1),(BI['hqR'],-1)):
        bn,bq=ball(0,1,16,24);q=bn*HQ;c=A([x*b['lx'],by+.02,b['hz']+.02]);v=c+q;n=mnorm(q,bq)
        if (n*q).sum()<0:bq=bq[:,::-1];n=-n
        w=np.zeros((len(v),len(BN)));w[:,i]=1;pw_=np.zeros_like(w);pw_[:,0]=1;m=v.copy();m[:,1]=by+.03+q[:,1]*.35;m[:,0]=x*np.maximum(np.abs(v[:,0]),b['br'][0]*.95)
        f,sp2,*_=marks(b,m,n,pw_,hc,J,PR)
        if name in('chi','beagle'):f[:,2]=-.2   # 허벅지에는 등의 짙은 털이 내려오지 않는다
        g=np.full((len(v),4),-.3);g[:,1]=np.clip(sp2,-.2,.2);g[:,2]=-.5;g[:,3]=.72+.28*ss(-.9,.1,n[:,1])
        k=len(V);V=np.r_[V,v];N=np.r_[N,n];Q=np.r_[Q,bq+k];W=np.r_[W,w];F=np.r_[F,np.clip(f,-.2,.2)];G=np.r_[G,g];J[BN[i]]=tuple(c)
        cu=b['fluff']=='poodle';fr=A([lr_*1.28,lr_*1.28,lr_*1.45] if cu else [lr_*1.10,lr_*.80,lr_*1.50]);bn,bq=ball(0,1,14,20);q=bn*fr;q[:,1]=np.where(bn[:,1]<0,q[:,1]*.72,q[:,1]);q[:,1]+=fr[1]*.72;n=mnorm(q,bq)
        if (n*bn).sum()<0:bq=bq[:,::-1];n=-n
        n=n*A([1,.32,1]);n/=np.linalg.norm(n,axis=1,keepdims=True)
        w=np.zeros((len(q),len(BN)));w[:,i+2]=1;pw_=np.zeros_like(w);pw_[:,BI['H'+('L' if x>0 else 'R')+'p']]=1;c=A([x*b['lx'],0,b['hz']]);v=q+c;m=v.copy();m[:,1]=q[:,1]+np.clip(-bn[:,2],0,1)*.05
        f,sp2,*_=marks(b,m,n,pw_,hc,J,PR);f=np.clip(f,-.2,.2)
        if cu:f[:]=-.2
        g=np.full((len(v),4),-.3);g[:,1]=-.2;g[:,2]=-1;g[:,3]=.70+.30*ss(-.8,.2,n[:,1]);k=len(V);V=np.r_[V,v];N=np.r_[N,n];Q=np.r_[Q,bq+k];W=np.r_[W,w];F=np.r_[F,f];G=np.r_[G,g];J[BN[i+2]]=tuple(c)
    # 바닥 맞춤용 겉점: 뼈마다 26방향 끝점
    _i=np.arange(90)+.5;_h=1-2*_i/90;_r=np.sqrt(1-_h*_h);dirs=np.c_[_r*np.cos(_i*2.39996),_h,_r*np.sin(_i*2.39996)];HU={}
    top=W.argmax(1)
    for i in(0,1,2,3,4):
        I=np.flatnonzero(top==i)
        if len(I):HU[i]=[[round(float(x),4) for x in V[j]] for j in sorted(set(I[(V[I]@dirs.T).argmax(0)]))]
    o=np.argsort(-W,1)[:,:4];wv=np.take_along_axis(W,o,1);wv/=wv.sum(1,keepdims=True);wq=np.round(wv*255).astype(int);wq[:,0]+=255-wq.sum(1)
    # 사각형을 짧은 대각선으로 가른다
    a=np.linalg.norm(V[Q[:,0]]-V[Q[:,2]],axis=1)<np.linalg.norm(V[Q[:,1]]-V[Q[:,3]],axis=1);TR=np.where(a[:,None],Q[:,[0,1,2,0,2,3]],Q[:,[1,2,3,1,3,0]]).reshape(-1,3)
    f=np.cross(V[TR[:,1]]-V[TR[:,0]],V[TR[:,2]]-V[TR[:,0]]);TR=TR[np.linalg.norm(f,axis=1)>1e-9];f=np.cross(V[TR[:,1]]-V[TR[:,0]],V[TR[:,2]]-V[TR[:,0]]);s=(f*(N[TR].sum(1))).sum(1);print(name,'점',len(V),'사각형',len(Q),'삼각형',len(TR),'뒤집힘 %.4f'%(s<0).mean(),'키 %.3f'%V[:,1].max())
    e64=lambda x,t:base64.b64encode(np.ascontiguousarray(x.astype(t)).tobytes()).decode()
    ey=b['eye'];K_=anat(b)
    return dict(kind=b['kind'],scale=b['scale'],n=len(V),J={k:[round(float(x),4) for x in v] for k,v in J.items()},hull=HU,eye=ey,muz=b['muz'],head=b['head'],leg=b['leg'],paw=b['paw'],nose=[float(x) for x in S],mt=round(float(S[2]-dict(golden=.075).get(name,.055)) if name in HEAD else float(K_['T'][2]+hc[2]+K_['hp']*.42),4),br=b['br'],lr=b['lr'],tail=b['tail'],hq=[round(float(x),4) for x in HQ],sit=b.get('sit',{}),
      p=e64(np.round((V+1)*16383),'<u2'),q=e64(np.round(N*127),'i1'),f=e64(np.round(np.clip(F,-.25,.25)*508),'i1'),g=e64(np.round(np.c_[np.clip(G[:,0],-.25,.25)*508,np.clip(G[:,1],-.25,.25)*508,np.clip(G[:,2],-1,3)*40,G[:,3]*127])*np.where((G[:,:1]>5)&(np.arange(4)==0),0,1)+np.where((G[:,:1]>5)&(np.arange(4)==0),127,0),'i1'),
      i=e64(o,'u1'),w=e64(wq,'u1'),t=e64(TR,'<u2'))
if __name__=='__main__':
    L=sys.argv[1:] or list(BREED);fn=D+'/pets2.json';O=json.load(open(fn)) if os.path.exists(fn) else {}
    for n in L:O[n]=build(n)
    O={k:O[k] for k in BREED if k in O};json.dump(O,open(fn,'w'),separators=(',',':'));print(os.path.getsize(fn)//1024,'KB')
