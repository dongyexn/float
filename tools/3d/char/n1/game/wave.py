"""긴웨이브. python3 wave.py [n1game.json] [out] — 'wave' 하나만 바꾼다.
 가르마에서 양옆으로 넘긴 앞머리 + 허리까지 S자로 굽이치는 다발. 두피와 뒤 받침은 긴생머리 것을 쓴다.
 자리는 (방위, u): u 0~1은 정수리→귀 높이(두상 겉면), 1 넘으면 아래로 내려간 길이(m). 겹침 순서는 off(겉에서 뜬 높이)로 정한다."""
import json,base64,sys,os,numpy as np,trimesh,igl
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial import cKDTree
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC
D=json.load(open(SRC));u=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy();b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
V_=json.loads(os.environ.get('RG','{}'));C=np.array([0,1.10,.05])
ss=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1));un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def dirv(a,e):a,e=np.radians(a),np.radians(e);return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
azel=lambda d:(np.degrees(np.arctan2(d[...,0],d[...,2])),np.degrees(np.arcsin(np.clip(d[...,1],-1,1))))
R=lambda l,p:('r',l,p)      # 옆기울기(왼-/오른+), 앞(0)→정수리(90)→뒤(180)
def pt(q):
    if q[0]=='r':l,p=np.radians(q[1]),np.radians(q[2]);return np.array([np.sin(l),np.cos(l)*np.sin(p),np.cos(l)*np.cos(p)])
    return dirv(*q)
# ---- 두상 겉면
hd=D['head'];hc=np.array(hd['c']);HR=u(hd['r'],'<i2').reshape(hd['nv'],hd['nu'])/32768
def hgt(P):
    o=np.array([0,.80,.10]);v=P-o;l=np.linalg.norm(v,axis=-1)+1e-9;w=(1-(v[...,2]*.893-v[...,1]*.45)/l)/2;q=o+v*(1-.065*w*np.minimum(1,l/.25))[...,None]-hc;l=np.linalg.norm(q,axis=-1)
    fu=(np.arctan2(q[...,0],q[...,2])/(2*np.pi)%1)*hd['nu'];fv=np.arccos((q[...,1]/l).clip(-1,1))/np.pi*(hd['nv']-1);i=np.floor(fu).astype(int);j=np.floor(fv).astype(int).clip(0,hd['nv']-2);f=fu-i;g=fv-j;i1=(i+1)%hd['nu'];i=i%hd['nu']
    return l-((HR[j,i]*(1-f)+HR[j,i1]*f)*(1-g)+(HR[j+1,i]*(1-f)+HR[j+1,i1]*f)*g)
def skin(d):
    r=np.full(d.shape[:-1],.36)
    for _ in range(12):r=r-hgt(C+d*r[...,None])
    return r
# ---- 헤어라인(방위 → 높이각)
HL=np.array([[0,15.5],[12,16],[24,14.5],[36,11],[48,3],[58,-6],[64,-14],[180,-80]],float)
at=PC(HL[:,0],HL[:,1]);A_=np.linspace(0,62,700);LD=cKDTree(np.concatenate([dirv(A_,at(A_)),dirv(-A_,at(A_))]))
def hd_(d):
    a,e=azel(d);q=np.degrees(2*np.arcsin(np.clip(LD.query(d.reshape(-1,3))[0]/2,0,1))).reshape(a.shape);return np.where(e>at(np.abs(a)),q,-q)
# ---- 댄디컷에서 옆·뒤를 그대로 가져온다. 부피도 댄디컷 겉면을 고르게 편 것에 앞을 더 세운다
DN=next(h for h in D['hairs'] if h['id'].startswith('long'));G=dict(P=u(DN['p'],'<i2').reshape(-1,3)/16384,N=u(DN['n'],'i1').reshape(-1,3)/127.,U=u(DN['uv'],'<u2').reshape(-1,2)/65535,S=u(DN['sw'],'u1').astype(float),K=u(DN['k'],'u1').astype(int),A=(u(DN['ao'],'u1').astype(float) if DN.get('ao') else np.full(len(u(DN['k'],'u1')),250.)),Q=(u(DN['inn'],'u1').astype(float) if DN.get('inn') else np.zeros(len(u(DN['k'],'u1')))),I=u(DN['i'],'<u2').reshape(-1,3).astype(int))
n_=7000;i_=np.arange(n_)+.5;y_=1-2*i_/n_;FB=np.stack([np.cos(np.pi*(1+5**.5)*i_)*np.sqrt(1-y_*y_),y_,np.sin(np.pi*(1+5**.5)*i_)*np.sqrt(1-y_*y_)],1);FT=cKDTree(FB)
def outer(P,I,d):
    t=trimesh.Trimesh(P,I,process=False);o=np.full(len(d),-1.)
    for k in range(3):
        loc,ir,_=t.ray.intersects_location(np.repeat(C[None],len(d),0),un(d+np.array([[0,0,0],[1,.3,.2],[-.8,.5,-.4]])[k]*.0009),multiple_hits=True);np.maximum.at(o,ir,np.linalg.norm(loc-C,axis=1))
    return o
e0=outer(G['P'],G['I'],FB);sk0=skin(FB);e0=np.where(e0>0,e0,sk0+.03)-sk0
def env(d):
    q,ix=FT.query(d.reshape(-1,3),k=90);w=np.exp(-(q/.085)**2);return ((e0[ix]*w).sum(1)/w.sum(1)).reshape(d.shape[:-1])

HM=lambda d:skin(d)+env(d)*V_.get('vol',1.)+.002
def vn(P,I):
    n=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
    for k in range(3):np.add.at(n,I[:,k],f)
    return un(n)
def grid(n,m,o=0):I=np.arange(n*m).reshape(n,m)+o;q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);return q
tri=lambda q:np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
PF=PC([-.1,0,.2,.4,.6,.8,1.,1.2],[1,1,1.0,.97,.98,1.04,1.10,1.12]);E=lambda e:(88-e)/88
AZ=np.arange(-200,201,4.);_d=dirv(AZ,0*AZ);_r=HM(_d);R0=PC(AZ,_r)
def pos(a,u,h):
    a=(a+180)%360-180;d=dirv(a,88-88*np.minimum(u,1));r=HM(d);P=C+d*(r+h)[...,None];y=1.10-(u-1);R=R0(a)*PF(np.clip(u-1,0,1.2))+h;Q=np.stack([np.sin(np.radians(a))*R,y,C[2]+np.cos(np.radians(a))*R],-1);k=(u>1)[...,None];return np.where(k,Q,P)
M=[]
def lock(name,L,Rr,tip,q,off=0.,bulge=.018,th=.020,wv=(10.,.030),ph=0.,fr=1.75,nr=44,nc=9,cr=((.36,.004),(.68,.003)),curl=.035,ct=0.,sw=1.,rise=0.,mir=1):
    """L, Rr: 두 가장자리의 (방위, u) 점들. tip: 끝점. wv: (옆으로 굽이치는 도, 앞뒤 m). rise: 뿌리가 살에서 솟는 구간"""
    def cv(P):P=np.array(list(P)+[tip],float);l=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0])/70,np.diff(P[:,1])))];return PC(l/l[-1],P,axis=0)
    t=np.linspace(0,1,nr);tt=np.where(t>.75,.75+.25*(1-(1-(t-.75)/.25)**1.35),t);a=cv(L)(tt);b_=cv(Rr)(tt);s=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.4+np.linspace(0,1,nc)*.6
    A=a[:,None,0]*(1-s)+b_[:,None,0]*s;U=a[:,None,1]*(1-s)+b_[:,None,1]*s;T=tt[:,None]
    w=ss(.95,1.5,U);ph=.22*ph+1.5*np.cos(np.radians(A))+.5*np.sin(np.radians(2*A))      # 굽이 박자는 방위만 따른다 — 층끼리 같이 움직여 서로 뚫지 않는다
    A=A+wv[0]*w*np.sin(2*np.pi*fr*(U-1)+ph);A=A+ct*ss(.72,1,T)**1.5;H=wv[1]*w*np.cos(2*np.pi*fr*(U-1)+ph)
    W=np.abs(b_[:,0]-a[:,0])*np.cos(np.radians(np.clip(88-88*tt*0-88*np.minimum((a[:,1]+b_[:,1])/2,1),0,75)))+np.abs(b_[:,1]-a[:,1])*60;wf=np.clip(W/22,0,1)[:,None]**.7
    pr=1-np.abs(2*s-1)**2.3;h=off*ss(0,.12,T)+bulge*pr[None]*wf*ss(0,.14,T)+H+curl*ss(.80,1,T)**1.6
    for s0,g in cr:h=h-g*np.exp(-((s-s0)/.06)**2)[None]*ss(.05,.22,T)*ss(1,.75,T)
    if rise:h=h-(V_.get('dip',.050)*ss(E(48),E(26),U)+.013)*(1-np.sin(np.pi/2*np.clip(T/rise,0,1))**.8)
    X=pos(A,U,h);sk=C+0*X;d=un(X-C);lo=skin(d)+.001;rr=np.linalg.norm(X-C,axis=-1);X=np.where((U<=1.02)[...,None]&(rr<lo)[...,None],C+d*lo[...,None],X)
    Y=pos(A,U,h-(.004+th*(.35+.65*pr)[None]*wf*ss(.0,.2,T)*(1-.6*ss(.8,1,T))));k=grid(nr,nc);V=np.concatenate([X.reshape(-1,3),Y.reshape(-1,3)]);V=V*np.array([mir,1,1])
    q2=grid(nr,nc,nr*nc)[:,::-1];I=np.arange(nr*nc).reshape(nr,nc);O=nr*nc;e1=np.stack([I[:-1,0],I[:-1,0]+O,I[1:,0]+O,I[1:,0]],1);e2=np.stack([I[:-1,-1],I[1:,-1],I[1:,-1]+O,I[:-1,-1]+O],1);qd=np.concatenate([k,q2,e1,e2])
    c=V[k].mean(1)-np.array([0,0,C[2]]);c[:,1]=np.where(c[:,1]>1.1,c[:,1]-1.1,0);n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]])
    if (n*c).sum()<0:qd=qd[:,::-1]
    N=vn(V,tri(qd));uu=np.broadcast_to(.5+(s-.5)[None]*(.35+.6*ss(0,.2,T)),(nr,nc)) ;UV=np.stack([uu,np.broadcast_to(.30+.70*T,(nr,nc))],-1).reshape(-1,2);S=(sw*ss(.75,1.7,U)*255).ravel()
    M.append(dict(name=name,P=V,N=N,U=np.concatenate([UV,UV]),S=np.r_[S,S],A=np.r_[np.ones(O),np.full(O,.62)],Q=np.full(2*O,q),I=tri(qd)))
PT=V_.get('part',7)
y=lambda v:1+1.10-v      # 높이 → u
B2=lambda **k:dict(dict(nr=46,nc=9),**k)
# ---- 뒤: 정수리에서 퍼져 내려오는 큰 다발. 아래층 여섯(허리까지) + 위층 셋(조금 짧게)
BK=[(-180,36,.03,0.),(-146,38,.09,.5),(146,38,.06,-.4),(-112,38,.05,.9),(112,38,.08,-.9),(-82,30,.14,1.3),(82,30,.12,-1.3)]
for k,(a,w,e,p) in enumerate(BK):
    c=a+(6 if k%2 else -5);lock('뒤%d'%k,[(a-w*.55,E(89)),(a-w*.56,E(40)),(a-w*.56,1),(a-w*.55,y(.70)),(a-w*.50,y(.45)),(a-w*.42,y(e+.14))],[(a+w*.55,E(89)),(a+w*.56,E(40)),(a+w*.56,1),(a+w*.55,y(.70)),(a+w*.50,y(.45)),(a+w*.42,y(e+.14))],(c,y(e)),200-k,**B2(off=0. if k else .003,ph=p,bulge=.017,ct=(5 if k%2 else -5)))
UPB=[(-163,34,.30,.3),(162,34,.24,-.2),(-128,34,.28,.8),(129,34,.33,-.7),(-97,30,.34,1.2),(97,30,.30,-1.2)]
for k,(a,w,e,p) in enumerate(UPB):lock('뒤위%d'%k,[(a-w*.5,E(88.5)),(a-w*.52,E(45)),(a-w*.50,1),(a-w*.46,y(.80)),(a-w*.34,y(e+.14))],[(a+w*.5,E(88.5)),(a+w*.52,E(45)),(a+w*.50,1),(a+w*.46,y(.80)),(a+w*.34,y(e+.14))],(a+(5 if k%2 else -5),y(e)),215-k,**B2(off=.021,ph=p,bulge=.018,nr=42,ct=(8 if k%2 else -8)))
# ---- 앞·옆: 가르마에서 솟아 이마 옆을 지나 귀 앞으로 떨어진다. 왼쪽(화면)이 조금 넓다
FR=lambda **k:dict(dict(nr=46,nc=11,rise=.16),**k)
def side(s,P,wd):      # s: 쪽(-1 화면 왼쪽), P: 가르마 방위, wd: 이마를 덮는 정도
    z=lambda L:[(P if i==0 else s*a,u) for i,(a,u) in enumerate(L)]
    lock('옆셋%+d'%s,z([(0,E(62)),(30,E(62)),(62,E(42)),(76,E(15)),(78,y(.95)),(74,y(.70)),(68,y(.45))]),z([(0,E(86)),(90,E(80)),(104,E(48)),(111,E(15)),(110,y(.95)),(106,y(.70)),(94,y(.45))]),(s*78,y(.27)),228,**FR(off=.031,ph=s*.6,wv=(10.,.030),bulge=.015,ct=-4*s))
    lock('앞둘%+d'%s,z([(0,E(44)),(18-wd,E(50)),(44,E(36)),(58,E(10)),(61,y(.95)),(59,y(.72)),(56,y(.50))]),z([(0,E(68)),(40,E(68)),(76,E(46)),(90,E(15)),(92,y(.95)),(88,y(.72)),(78,y(.50))]),(s*62,y(.34)),236,**FR(off=.046,ph=s*1.1,wv=(10.,.030),bulge=.019,curl=.015,ct=8*s))
    lock('앞큰%+d'%s,z([(0,E(17.5)),(12-wd,E(25)),(25-wd*.8,E(18)),(35-wd*.5,E(2)),(41,y(.95)),(46,y(.78)),(48,y(.62))]),z([(0,E(48)),(22,E(53)),(52,E(38)),(68,E(12)),(73,y(.95)),(71,y(.78)),(62,y(.62))]),(s*55,y(.42)),244,**FR(off=.053,ph=s*1.5,wv=(10.,.030),bulge=.021,curl=-.01,cr=((.30,.005),(.60,.006)),ct=3*s))
side(-1,PT,4);side(1,PT,-1)
def patch(name,A,U,h,q,sh):
    nr,nc=A.shape;U=np.broadcast_to(U,A.shape);h=np.broadcast_to(h,A.shape);X=pos(A,U,h);d=un(X-C);X=C+d*np.maximum(np.linalg.norm(X-C,axis=-1),skin(d)+.0008)[...,None];V=X.reshape(-1,3);k=grid(nr,nc);n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]]);k=k[:,::-1] if (n*(V[k].mean(1)-C)).sum()<0 else k
    M.append(dict(name=name,P=V,N=vn(V,tri(k)),U=np.stack([.5+0*A,.3+.6*np.linspace(0,1,nr)[:,None]+0*A],-1).reshape(-1,2),S=np.zeros(len(V)),A=np.broadcast_to(sh,A.shape).ravel().copy(),Q=np.full(len(V),q),I=tri(k)))
g_=np.linspace(0,1,9)[:,None];w_=np.linspace(-180,180,37)[None];patch('뚜껑',w_+0*g_,E(90-22*g_),.030-.022*g_**2,190,1-.1*g_)
g_=np.linspace(0,1,14)[:,None];w_=np.linspace(-56,56,57)[None];eh=at(np.abs(w_));te=np.maximum(eh+10,46-np.abs(w_-PT)*.62)
lift=np.linalg.norm(pos(w_+0*g_,E(eh*(1-g_)+te*g_),0*g_)-C,axis=-1)-skin(dirv(w_+0*g_,eh*(1-g_)+te*g_))      # 살에서 부피까지
patch('이마뿌리',w_+0*g_,E(eh*(1-g_)+te*g_),-lift*(1-.88*np.sin(np.pi/2*g_)**1.2)+.0012+.003*np.abs(np.sin(np.radians(w_*9)))*ss(0,.3,g_)*ss(1,.6,g_),210,1-.25*ss(.2,1,g_))
# ---- 두피와 받침
kz=np.isin(G['K'],[0,1,2]);kI=G['I'][kz[G['I'][:,0]]]
zd=un(G['P']-C);za,ze=azel(zd);z=(G['K']<2);low=z&(np.abs(za)<62)&(ze<at(np.abs(za)));qv=dirv(za[low],at(np.abs(za[low])));G['P'][low]=C+qv*(skin(qv)+.0008)[:,None]
z=(G['K']<2)&(zd[:,1]>-.3);qv=un(G['P'][z]-C);G['P'][z]=C+qv*np.minimum(np.linalg.norm(G['P'][z]-C,axis=1),skin(qv)+.001+.012*ss(0,10,hd_(qv)))[:,None]
uk,iv=np.unique(kI,return_inverse=True);k0=len(M)
X=[dict(P=m['P'],N=m['N'],U=m['U'],S=m['S'],K=np.full(len(m['P']),i),A=m['A'],Q=m['Q'],I=m['I']) for i,m in enumerate(M)]
X.append(dict(P=G['P'][uk],N=G['N'][uk],U=G['U'][uk],S=G['S'][uk],K=G['K'][uk]+k0,A=G['A'][uk]/250*.8,Q=np.zeros(len(uk)),I=iv.reshape(-1,3)))
J={k:np.concatenate([m[k] for m in X]) for k in('P','N','U','S','K','A','Q')};o=np.cumsum([0]+[len(m['P']) for m in X]);J['I']=np.concatenate([m['I']+k for m,k in zip(X,o)])
f=np.cross(J['P'][J['I'][:,1]]-J['P'][J['I'][:,0]],J['P'][J['I'][:,2]]-J['P'][J['I'][:,0]]);J['I']=J['I'][np.linalg.norm(f,axis=1)>1e-9]
# 안 보이는 속면 빼기
def seen(P,I,nv=500):
    t=trimesh.Trimesh(P,I,process=False);i=np.arange(nv)+.5;y=1-2*i/nv;f=np.pi*(1+5**.5)*i;W=np.stack([np.cos(f)*np.sqrt(1-y*y),y,np.sin(f)*np.sqrt(1-y*y)],1);W=W[W[:,1]>-.75];c=P[I].mean(1);n=t.face_normals;ok=np.zeros(len(I),bool)
    for w in W:
        k=np.nonzero(~ok&((n@w)>.02))[0]
        if len(k):ok[k[~t.ray.intersects_any(c[k]+n[k]*2e-4+w*2e-4,np.repeat(w[None],len(k),0))]]=True
    return ok
ok=seen(J['P'],J['I']);v=np.zeros(len(J['P']),bool);v[J['I'][ok]]=True
g=v[J['I']].any(1);v[J['I'][g]]=True;keep=v[J['I']].any(1)|(J['K'][J['I'][:,0]]>=k0);print('삼각형',len(J['I']),'→',keep.sum())
AO=np.asarray(igl.ambient_occlusion(J['P'],J['I'].astype(np.int64),J['P']+un(J['N'])*.005,un(J['N']),240)).ravel()
ed=np.concatenate([J['I'][:,[0,1]],J['I'][:,[1,2]],J['I'][:,[2,0]]])
for _ in range(3):
    yy=np.zeros(len(AO));c=np.zeros(len(AO));np.add.at(yy,ed[:,0],AO[ed[:,1]]);np.add.at(yy,ed[:,1],AO[ed[:,0]]);np.add.at(c,ed[:,0],1);np.add.at(c,ed[:,1],1);AO=.6*AO+.4*yy/np.maximum(c,1)
J['A']=J['A']*(1-.40*np.clip((AO-.40)/.6,0,1))*250;J['I']=J['I'][keep];v=np.unique(J['I']);mp=np.full(len(J['P']),-1);mp[v]=np.arange(len(v));J={k:(mp[J[k]] if k=='I' else J[k][v]) for k in J}
for k in 'ASQK':J[k]=np.round(J[k]).clip(0,255).astype('u1')
P=J['P'];print('점',len(P),P.min(0).round(3),P.max(0).round(3));assert len(P)<65536
h=dict(DN);h.update(p=b(np.round(P*16384).astype('<i2')),n=b(np.round(un(J['N'])*127).astype('i1')),i=b(J['I'].astype('<u2')),uv=b(np.round(J['U'].clip(0,1)*65535).astype('<u2')),sw=b(J['S']),k=b(J['K']),inn=b(J['Q']),ao=b(J['A']),id='wave',name='긴웨이브')
D['hairs']=[x for x in D['hairs'] if x['id']!='wave']+[h];s=json.dumps(D,separators=(',',':'),ensure_ascii=False);open(OUT,'w').write(s);print(OUT,len(s))
