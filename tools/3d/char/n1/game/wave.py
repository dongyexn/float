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
HL=np.array([[0,16.5],[12,16.5],[24,14.5],[36,11],[48,3],[58,-6],[64,-14],[180,-80]],float)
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
def lock(name,L,Rr,tip,q,off=0.,bulge=.018,th=.020,wv=(0.,0.),ph=0.,S=None,fl=0.,fs=.70,nb=0.,fr=1.75,nr=44,nc=9,cr=((.36,.004),(.68,.003)),curl=.035,ct=0.,sw=1.,rise=0.,mir=1):
    """L, Rr: 두 가장자리의 (방위, u) 점들. tip: 끝점. wv: (옆으로 굽이치는 도, 앞뒤 m). rise: 뿌리가 살에서 솟는 구간"""
    def cv(P):P=np.array(list(P)+[tip],float);l=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0])/70,np.diff(P[:,1])))];return PC(l/l[-1],P,axis=0)
    t=np.linspace(0,1,nr);tt=np.where(t>.75,.75+.25*(1-(1-(t-.75)/.25)**1.35),t);a=cv(L)(tt);b_=cv(Rr)(tt);um=(a[:,1]+b_[:,1])/2;dn=np.hypot(np.gradient(um),np.gradient((a[:,0]+b_[:,0])/2)/75)*(1+1.6*ss(1.25,1.45,um));dn=np.r_[0,np.cumsum((dn[1:]+dn[:-1])/2)];tt=np.interp(np.linspace(0,1,nr),dn/dn[-1],tt);a=cv(L)(tt);b_=cv(Rr)(tt);      # 굽이치는 아래쪽에 마디를 더 준다
    s=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.4+np.linspace(0,1,nc)*.6
    A=a[:,None,0]*(1-s)+b_[:,None,0]*s;U=a[:,None,1]*(1-s)+b_[:,None,1]*s;T=tt[:,None]
    w=ss(.95,1.5,U);ph=.22*ph+1.5*np.cos(np.radians(A))+.5*np.sin(np.radians(2*A))      # 굽이 박자는 방위만 따른다 — 층끼리 같이 움직여 서로 뚫지 않는다
    A=A+wv[0]*w*np.sin(2*np.pi*fr*(U-1)+ph);A=A+ct*ss(.72,1,T)**1.5;H=wv[1]*w*np.cos(2*np.pi*fr*(U-1)+ph)
    if S:      # 갈라진 뒤의 굽이: (시작 u, 끝 u, 옆 굽이 m, 끝 갈고리 m, 뒤로 볼록 m, 끝이 뒤로 m)
        us,ue,al,hl,br,hr=S;ta=np.clip((U-us)/(ue-us),0,1);A=A+122*(al*np.sin(2*np.pi*.85*ta)+hl*ss(.66,1,ta)**1.7);H=H+br*np.sin(np.pi*ta)+hr*ss(.62,1,ta)**1.3
    H=H+fl*(ss(fs,.93,T)-.35*ss(.90,1,T))
    W=np.abs(b_[:,0]-a[:,0])*np.cos(np.radians(np.clip(88-88*tt*0-88*np.minimum((a[:,1]+b_[:,1])/2,1),0,75)))+np.abs(b_[:,1]-a[:,1])*60;wf=np.clip(W/22,0,1)[:,None]**.7
    pr=1-np.abs(2*s-1)**2.3;h=off*ss(0,.12,T)+bulge*(1+1.1*ss(1.35,1.7,U))*pr[None]*wf*ss(0,.14,T)+H+curl*ss(.80,1,T)**1.6
    for s0,g in cr:h=h-g*np.exp(-((s-s0)/.06)**2)[None]*ss(.05,.22,T)*ss(1,.75,T)
    if rise:h=h-(V_.get('dip',.050)*ss(E(48),E(26),U)+.007)*(1-np.sin(np.pi/2*np.clip(T/rise,0,1))**.8)
    X=pos(A,U,h);sk=C+0*X;d=un(X-C);lo=skin(d)+.001;rr=np.linalg.norm(X-C,axis=-1);X=np.where((U<=1.02)[...,None]&(rr<lo)[...,None],C+d*lo[...,None],X)
    Y=pos(A,U,h-(.004+th*(.35+.65*pr)[None]*wf*ss(.0,.2,T)*(1-.6*ss(.8,1,T))));
    kt=(ss(S[0],S[0]+.12,um) if S else ss(fs-.12,fs+.08,tt))[:,None,None] if (S or fl) else None
    if kt is not None:      # 다발 단면이 흐름을 따라 돈다
        from scipy.ndimage import gaussian_filter1d as g1
        c=(X.mean(1)+Y.mean(1))/2;c2=g1(c,1.6,axis=0,mode='nearest');kk=kt[:,0]*ss(1,.9,tt)[:,None];c2=c+(c2-c)*kk;tg=un(np.gradient(g1(c2,4.,axis=0,mode='nearest'),axis=0))[:,None];n0=c-np.array([0,0,C[2]]);n0[:,1]=0;n0=un(n0)[:,None];e0=un(np.cross([0,1.,0],n0));n1=un(n0-(n0*tg).sum(-1,keepdims=True)*tg);e1=np.cross(tg,n1);e1=e1*np.sign(((e1*e0).sum(-1)*(tg[...,1]<-.3)).sum())
        def turn(Z):w=Z-c[:,None];x_=(w*e0).sum(-1,keepdims=True);z_=(w*n0).sum(-1,keepdims=True);tp=np.sqrt(np.clip(1-(np.clip(tt-.90,0,1)/.10)**2,0,1))[:,None,None];x_=x_*tp;z_=z_*tp;q=e1*x_+n1*z_;return c2[:,None]+w+(q-w)*kt
        X=turn(X);Y=turn(Y)
    k=grid(nr,nc);V=np.concatenate([X.reshape(-1,3),Y.reshape(-1,3)]);V=V*np.array([mir,1,1])
    q2=grid(nr,nc,nr*nc)[:,::-1];I=np.arange(nr*nc).reshape(nr,nc);O=nr*nc;e1=np.stack([I[:-1,0],I[:-1,0]+O,I[1:,0]+O,I[1:,0]],1);e2=np.stack([I[:-1,-1],I[1:,-1],I[1:,-1]+O,I[:-1,-1]+O],1);qd=np.concatenate([k,q2,e1,e2])
    c=V[k].mean(1)-np.array([0,0,C[2]]);c[:,1]=np.where(c[:,1]>1.1,c[:,1]-1.1,0);n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]])
    if (n*c).sum()<0:qd=qd[:,::-1]
    N=vn(V,tri(qd))
    if nb:X0=pos(A,U,0*h)*np.array([mir,1,1]);Nh=vn(X0.reshape(-1,3),tri(k));Nh=Nh*np.sign((Nh*N[:nr*nc]).sum(1))[:,None];kb=nb*(np.exp(-(np.minimum(s,1-s)/.16)**2)[None]*ss(1.55,1.25,U)).ravel()[:,None];N[:nr*nc]=un(N[:nr*nc]*(1-kb)+Nh*kb)
    uu=np.broadcast_to(.5+(s-.5)[None]*(.35+.6*ss(0,.2,T)),(nr,nc)) ;UV=np.stack([uu,np.broadcast_to(.30+.70*T,(nr,nc))],-1).reshape(-1,2);S=(sw*ss(.75,1.7,U)*255).ravel()
    M.append(dict(name=name,P=V,N=N,U=np.concatenate([UV,UV]),S=np.r_[S,S],A=np.r_[np.ones(O),np.full(O,.62)],Q=np.full(2*O,q),I=tri(qd)))
PT=V_.get('part',7)
y=lambda v:1+1.10-v      # 높이 → u
# ---- 뒷머리: 가르마·정수리에서 내려오는 매끈한 한 덩어리. 이웃 다발은 가장자리를 똑같이 맞대고(얕은 골), 턱 아래에서만 갈라져 갈고리로 말린다
# 가장자리(왼쪽 반, 오른쪽은 거울): 가르마 뿌리 높이각 → 정수리 옆 → 귀 뒤
ED=[[(0,E(50)),(34,E(56)),(64,E(40)),(78,E(18)),(84,y(1.04)),(95,y(.96)),(101,y(.86))],
[(0,E(63)),(50,E(66)),(90,E(48)),(110,E(20)),(118,1.),(120,y(.86))],
[(0,E(74)),(74,E(74)),(112,E(52)),(128,E(22)),(134,1.),(135,y(.86))],
[(0,E(83)),(110,E(79)),(136,E(54)),(147,E(22)),(150,1.),(151,y(.86))],
[(180,E(89)),(164,E(78)),(164,E(54)),(166,E(22)),(167,1.),(167,y(.86))]]
TP=[(111,.18,-.080,-.11,.075,.06),(127,.12,-.085,-.10,.07,.07),(143,.19,-.062,-.080,.065,.06),(161,.11,-.036,-.065,.065,.07)]      # 다발마다 (끝 방위, 끝 높이, 옆 굽이, 갈고리, 볼록, 뒤로)
def low(e,c,yt,w=0.):      # 갈라진 뒤 가장자리: 폭이 줄며 끝으로
    a=e[-1][0];return e+[(a+(c-a)*w*.7,y(.64)),(a+(c-a)*(.02+w),y(.64-(.64-yt)*.40)),(a+(c-a)*(.12+w),y(.64-(.64-yt)*.74)),(a+(c-a)*(.40+w*.6),y(.64-(.64-yt)*.92))]
for sg in(1,-1):
    for k,(c,yt,al,hl,br,hr) in enumerate(TP):
        yt=yt+(.02 if sg<0 else 0)*(1 if k%2 else -1);lock('뒤%+d%d'%(sg,k),low(ED[k],c,yt,[0,.02,.06,.16][k]),low(ED[k+1],c,yt,[0,.02,.06,.16][k]),(c,y(yt)),200+k,off=0.,bulge=.013,th=.042,S=(y(.72),y(yt),al,hl,br,hr),curl=0.,nr=40,nc=9,cr=((.5,.004),) if k%2 else (),nb=.55,rise=.10,mir=sg)
e=ED[4];m_=[(360-a,u) for a,u in e];lock('뒤가운데',low([(a-(3.5 if i else 0),u) for i,(a,u) in enumerate(e)],176,.16,.28),low([(180,E(89))]+[(a+3.5,u) for a,u in m_[1:]],176,.16,.28),(176,y(.16)),205,off=.009,bulge=.013,th=.042,S=(y(.60),y(.16),-.026,-.045,.05,.07),curl=0.,nr=40,nc=11,cr=((.5,.004),),nb=.55,rise=.10)
lock('뒤덧',[(172,E(20)),(171,1.),(170,y(.80)),(172,y(.62))],[(180,E(20)),(186,1.),(187,y(.80)),(181,y(.62))],(170,y(.44)),212,off=.020,bulge=.013,th=.02,S=(y(.80),y(.44),-.030,.030,.02,.03),curl=0.,nr=26,nc=7,cr=(),nb=.4)
# ---- 앞머리: 가르마에서 솟아 얼굴 옆을 덮고 귀 앞을 지나 턱 높이에서 바깥·뒤로 휜다. 안쪽 가는 것 + 바깥 넓은 것
def front(s,dy=0.,da=0.):
    z=lambda L:[(0 if i==0 else a+da*(i>1),u) for i,(a,u) in enumerate(L)]
    A1=z([(0,E(30)),(6,E(39)),(13,E(35)),(19,E(15)),(25,y(1.03)),(32,y(.89)),(41,y(.79)),(51,y(.70))]);A2=z([(0,E(40)),(12,E(50)),(27,E(41)),(36,E(15)),(41,y(1.03)),(46,y(.89)),(53,y(.79)),(63,y(.70))]);A3=z([(0,E(56)),(30,E(61)),(62,E(47)),(82,E(18)),(87,y(1.03)),(83,y(.91)),(82,y(.80)),(88,y(.70))])
    lock('앞가는%+d'%s,A1,A2,(70,y(.54+dy)),244,off=.030,bulge=.018,th=.020,fl=.10,curl=0.,nr=42,nc=9,cr=((.5,.004),),rise=.12,nb=.3,mir=s)
    lock('앞넓은%+d'%s,A2,A3,(92,y(.56+dy)),240,off=.018,bulge=.018,th=.026,fl=.15,curl=0.,nr=42,nc=11,cr=((.36,.005),(.70,.003)),rise=.12,nb=.3,mir=s)
front(-1,.02,-2);front(1)
def patch(name,A,U,h,q,sh):
    nr,nc=A.shape;U=np.broadcast_to(U,A.shape);h=np.broadcast_to(h,A.shape);X=pos(A,U,h);d=un(X-C);X=C+d*np.maximum(np.linalg.norm(X-C,axis=-1),skin(d)+.0008)[...,None];V=X.reshape(-1,3);k=grid(nr,nc);n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]]);k=k[:,::-1] if (n*(V[k].mean(1)-C)).sum()<0 else k
    M.append(dict(name=name,P=V,N=vn(V,tri(k)),U=np.stack([.5+0*A,.3+.6*np.linspace(0,1,nr)[:,None]+0*A],-1).reshape(-1,2),S=np.zeros(len(V)),A=np.broadcast_to(sh,A.shape).ravel().copy(),Q=np.full(len(V),q),I=tri(k)))
g_=np.linspace(0,1,9)[:,None];w_=np.linspace(-180,180,37)[None];patch('뚜껑',w_+0*g_,E(90-13*g_),.014-.016*g_**2,190,1-.1*g_)
g_=np.linspace(0,1,18)[:,None];w_=np.linspace(-50,50,101)[None];eh=at(np.abs(w_));aw=w_*(1+.35*g_);te=np.maximum(eh+16,56-np.abs(w_)*.75);el_=eh*(1-g_)+te*g_
lift=np.linalg.norm(pos(aw,E(el_),0*g_)-C,axis=-1)-skin(dirv(aw,el_));rib=np.abs(np.sin(np.pi*np.abs(w_)/9.5))**.7*(np.abs(w_)<48)
patch('이마뿌리',aw,E(el_),-lift*(1-.95*np.sin(np.pi/2*g_)**1.1)+.0010+.020*rib*ss(0,.25,g_)*ss(1.1,.5,g_),210,1-.30*(1-rib)*ss(0,.2,g_)-.15*ss(.4,1,g_))
g_=np.linspace(0,1,10)[:,None];w_=np.linspace(-180,180,41)[None];patch('윗받침',w_+0*g_,E(89.5-np.where(np.abs(w_)<60,34,66)*g_),-.011,55,.88)
g_=np.linspace(0,1,8)[:,None];w_=np.linspace(118,242,25)[None];patch('목덜미',w_+0*g_,1+.05+.50*g_,-.050,60,.80)
# ---- 두피와 받침
kz=np.isin(G['K'],[0,1,2]);kI=G['I'][kz[G['I'][:,0]]];cc=G['P'][kI].mean(1);ca=np.degrees(np.arctan2(np.abs(cc[:,0]),cc[:,2]-C[2]));kI=kI[~((G['K'][kI[:,0]]==2)&((ca<112)|(cc[:,1]<np.where(ca>135,.60,.84))))]      # 귀는 내놓는다
zd=un(G['P']-C);za,ze=azel(zd);z=(G['K']<2);low=z&(np.abs(za)<62)&(ze<at(np.abs(za)));qv=dirv(za[low],at(np.abs(za[low])));G['P'][low]=C+qv*(skin(qv)+.0008)[:,None]
z=(G['K']<2)&(zd[:,1]>-.3);qv=un(G['P'][z]-C);G['P'][z]=C+qv*np.minimum(np.linalg.norm(G['P'][z]-C,axis=1),skin(qv)+.001+.012*ss(0,10,hd_(qv)))[:,None]
uk,iv=np.unique(kI,return_inverse=True);k0=len(M)
X=[dict(P=m['P'],N=m['N'],U=m['U'],S=m['S'],K=np.full(len(m['P']),i),A=m['A'],Q=m['Q'],I=m['I']) for i,m in enumerate(M)]
X.append(dict(P=G['P'][uk],N=G['N'][uk],U=G['U'][uk],S=G['S'][uk],K=G['K'][uk]+k0,A=np.maximum(G['A'][uk]/250,.9),Q=np.zeros(len(uk)),I=iv.reshape(-1,3)))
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
h=dict(DN);h.update(p=b(np.round(P*16384).astype('<i2')),n=b(np.round(un(J['N'])*127).astype('i1')),i=b(J['I'].astype('<u2')),uv=b(np.round(J['U'].clip(0,1)*65535).astype('<u2')),sw=b(J['S']),k=b(J['K']),inn=b(J['Q']),ao=b(J['A']),id='wave',name='긴웨이브',tp=[.17,.40])
D['hairs']=[x for x in D['hairs'] if x['id']!='wave']+[h];s=json.dumps(D,separators=(',',':'),ensure_ascii=False);open(OUT,'w').write(s);print(OUT,len(s))
