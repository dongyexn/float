"""쉐도우펌(shadow, 시안 4면 대조판) — python3 shadow.py [n1game.json] [나갈 파일]. 가르마 없이 눈썹까지 내린 앞머리, 가마에서 나와 S로 휘고 끝이 꼬이는 굵은 컬 다발 세 층, 귀 위는 짧게 붙는 옆머리.
 속머리(구렛나루·목덜미)와 부피는 댄디컷 것. 겉 다발은 모두 lockS() 하나로 짓는다. 좌표는 '게임에 나온 뒤' 자리(seethru/warp.py), 저장할 때 거꾸로 푼다."""
import sys,os,json,base64
HK=os.environ.get('HK','shadow')      # 이 도구로 짓는 다른 머리: HK=pomade → ../pomade/pre.py(부피·이름)와 locks.py(가닥 표)
PM=HK in('pomade','ivy')      # 포마드 가닥 도구를 함께 쓰는 머리
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;os.environ['HSRC']=SRC
sys.path[:0]=[D0,D0+'/..',D0+'/../seethru']
from petal import *
import warp,opt,igl
from scipy.ndimage import gaussian_filter as G2,map_coordinates as mc,distance_transform_edt as edt,maximum_filter as MX,minimum_filter as MN
J=json.load(open(SRC));u_=lambda s,t:np.frombuffer(base64.b64decode(s),t);dn=next(h for h in J['hairs'] if h['id']=='dandy')
Pd=warp.fwd(u_(dn['p'],'<i2').reshape(-1,3)/16384);Id=u_(dn['i'],'<u2').reshape(-1,3).astype(int);Kd=u_(dn['k'],'u1')
A_,E_=np.meshgrid(np.linspace(-180,180,361),np.linspace(-85,90,351));DD=dirv(A_,E_);RS=R(DD.reshape(-1,3)).reshape(A_.shape)
class Hl:
    def __init__(s,T):s.T=T
    def __call__(s,d):a,e=azel(d);return mc(s.T,[((e+85)*2).ravel(),(a+180).ravel()],order=1,mode='nearest').reshape(a.shape)
def rmap(P,I):      # 방향마다 가장 바깥 높이
    w=np.array([(i,j,8-i-j) for i in range(9) for j in range(9-i)])/8.;q=np.einsum('sk,tkc->tsc',w,P[I]).reshape(-1,3)-HO;l=np.linalg.norm(q,axis=1);a,e=azel(q/l[:,None]);m=np.zeros(A_.shape);np.maximum.at(m,(np.round((e+85)*2).astype(int).clip(0,350),np.round(a+180).astype(int)),l);m[:,0]=m[:,-1]=np.maximum(m[:,0],m[:,-1]);return m
def fill(m):b=m<.1;return m[tuple(edt(np.hstack([b,b,b]),return_distances=False,return_indices=True)[:,:,361:722]%np.array([10**6,361])[:,None,None])]
# ---- 시안(ref.png, 사용자가 준 4면 그림 2027-01-01) 화소 → 게임 화면 900칸. 얼굴·귀·턱·구렛나루 끝이 한 배율로 겹친다
from pj import Pj
PX=900;VW=dict(F=dict(cam=[0,.25,4],ry=0),S=dict(cam=[0,.25,4],ry=-np.pi/2),B=dict(cam=[0,.25,4],ry=np.pi));_c=json.load(open(D0+'/cam.json'));PJ={k:Pj(_c[n],VW[k],900,hh=.42,f=(0,.66)) for k,n in(('F','front'),('S','side'),('B','back'))};SC=.812;PXU=float(np.linalg.norm(PJ['F'].L[0]))
def g_(k,P):P=np.asarray(P,float).reshape(-1,2);return np.stack([np.interp(P[:,0],[-203,97,415,507,895,1195],[-152,82,330,409,745,989]) if k=='S' else 450+(P[:,0]-491)*SC,521+(P[:,1]-680)*SC],1)
def X3(uf,us,v):      # 앞 그림 가로, 옆 그림 가로, 높이(모두 시안 화소) → 3D
    uf,us,v=np.broadcast_arrays(np.asarray(uf,float),us,v);a,b=PJ['F'],PJ['S'];M_=np.stack([a.L[0],b.L[0],(a.L[1]+b.L[1])/2]);return np.linalg.solve(M_,np.stack([g_('F',np.c_[uf.ravel(),v.ravel()])[:,0]-a.t[0],g_('S',np.c_[us.ravel(),v.ravel()])[:,0]-b.t[0],521+(v.ravel()-680)*SC-(a.t[1]+b.t[1])/2])).T
def pick(k,P,h=None):
    h=h or H;uv=g_(k,P);p=PJ[k];Li=np.linalg.inv(p.L);c=p(HO[None])[0,2];lo=np.full(len(uv),c);hi=lo+650;ry=lambda d:(np.c_[uv,d]-p.t)@Li.T
    for _ in range(34):
        m=(lo+hi)/2;q=ry(m)-HO;ok=np.linalg.norm(q,axis=1)<h(un(q));lo=np.where(ok,m,lo);hi=np.where(ok,hi,m)
    return un(ry(lo)-HO)
# ---- 부피: 시안 앞·옆 겉선(튕긴 끝은 뺀 몸통). 귀 밑은 댄디컷 부피로 잇는다
H0=fill(rmap(Pd,Id[Kd[Id[:,0]]>1]));H0=G2(H0,(12,8),mode=('nearest','wrap'));H0=(H0+H0[:,::-1])/2
_f=np.array([(70,125),(80,178),(100,232),(130,282),(170,326),(220,364),(260,384),(300,398),(350,410),(430,414),(500,406),(550,394),(620,362),(700,330)],float)      # (높이, 반폭)
_sf=np.array([(80,345),(100,290),(130,228),(160,176),(200,128),(250,92),(300,72),(350,60),(400,55),(450,62),(500,76),(560,98),(700,110)],float);_sb=np.array([(74,620),(85,665),(100,700),(140,760),(200,812),(260,850),(330,879),(400,893),(470,894),(540,884),(600,860),(660,822),(720,764)],float)      # (높이, 옆 가로)
_v=np.linspace(72,700,60);_x=X3(491+PC(_f[:,0],_f[:,1],extrapolate=True)(_v),400,_v);_zf=X3(491,PC(_sf[:,0],_sf[:,1],extrapolate=True)(_v),_v);_zb=X3(491,PC(_sb[:,0],_sb[:,1],extrapolate=True)(_v),_v);_yt=X3(491,400,62.)[0,1]
_h=Hull(np.r_[_x[:,1],_yt],np.r_[_zf[:,2],.02],np.r_[-_zb[:,2],.02],np.r_[_x[:,0],.02],n=2.05).T;_w=ss(-34,-14,E_);_h=_h*_w+H0*(1-_w)
_h=H0-.010-.014*ss(8,30,E_)*ss(78,62,E_)*ss(100,60,np.abs(A_))-.012*ss(-20,5,E_)*ss(75,50,E_)*ss(100,140,np.abs(A_));_d0=DD*_h[...,None];      # 2027-01-01 사용자: "두상이 사과스럽다, 댄디컷하고 비슷하게" → 부피는 댄디컷 겉면 그대로, 정수리 골 없음
H=Hl(np.maximum(G2(_h,(3,3),mode=('nearest','wrap')),RS+.02));LOW=Hl(RS+.007)
GR=None      # 댄디컷에서 형태 그대로 옮겨 심을 가닥 번호(k). 뿌리는 GW(가마 방향)로 모은다
INB=None      # (낮은 각, 높은 각): 뒤·옆 속머리를 이 사이에서 서서히 낮춘다(짧게 붙는 머리에서 속머리가 비치지 않게)
META=dict(id='shadow',name='쉐도우펌',f=0);L0=os.path.join(D0,'..',HK)
if os.path.exists(L0+'/pre.py'):exec(open(L0+'/pre.py').read())
if HK=='ivy' and os.path.isdir('/tmp/sp'):json.dump({k:(PJ[k](HO[None])[0,:2]).tolist() for k in 'FS'},open('/tmp/sp/ho.json','w'))
HT=np.zeros(A_.shape)      # 높이 지도: 새 가닥은 언제나 지금까지 놓인 것 위에 얹는다(서로 뚫지 않는다)
# 속머리: 댄디컷 밑머리 그대로(겉 다발에 비치지 않게 조금 낮춘다)
sel=Kd[Id[:,0]]<2;gi=np.unique(Id[sel]);mp=np.full(len(Pd),-1);mp[gi]=np.arange(len(gi));vb=Pd[gi]-HO;lb=np.linalg.norm(vb,axis=1);db=vb/lb[:,None];eb=azel(db)[1];ab=np.abs(azel(db)[0]);cap=H(db)-.034;_cw=np.where((eb>12)|((ab<70)&(eb>-4)),1.,ss(*INB,eb) if INB else 0.);lb=lb+(np.minimum(lb,np.maximum(cap,R(db)+.006+(.014*ss(50,85,ab) if INB else 0.)))-lb)*_cw;Vb=HO+db*lb[:,None];Ib=mp[Id[sel]]
_,wv=np.unique(np.round(Vb*2e4).astype(np.int64),axis=0,return_inverse=True);wv=wv.ravel();nb=np.zeros((wv.max()+1,3));fb=np.cross(Vb[Ib[:,1]]-Vb[Ib[:,0]],Vb[Ib[:,2]]-Vb[Ib[:,0]]);[np.add.at(nb,wv[Ib[:,j]],fb) for j in range(3)]
Nd=un(u_(dn['n'],'i1').reshape(-1,3)/127.)[gi];nb=un(nb)[wv];nb*=np.sign((nb*Nd).sum(1)+1e-9)[:,None]
nVb=len(Vb)
if GR:      # 옮겨 심기: 모양·결·음영은 댄디컷 것, 자리만 부피 비율로 맞추고 높은 곳의 뿌리를 새 가마로 돌린다
    gs=np.isin(Kd[Id[:,0]],GR);gj=np.unique(Id[gs]);mg=np.full(len(Pd),-1);mg[gj]=np.arange(len(gj));vg=Pd[gj]-HO;lg=np.linalg.norm(vg,axis=1);dg=vg/lg[:,None];eg=azel(dg)[1]
    up_=np.array([0,1.,0]);ax_=np.cross(up_,GW);an_=np.arcsin(np.linalg.norm(ax_));ax_=un(ax_);rot=lambda v,t:v*np.cos(t)[:,None]+np.cross(ax_,v)*np.sin(t)[:,None]+ax_*(v@ax_)[:,None]*(1-np.cos(t))[:,None];tg_=an_*ss(28,82,eg);d2=un(rot(dg,tg_))
    Vg=HO+d2*(lg*np.maximum(H(d2)/Hl(H0)(dg),.9))[:,None];Ng=rot(un(u_(dn['n'],'i1').reshape(-1,3)/127.)[gj],tg_);Ug=u_(dn['uv'],'<u2').reshape(-1,2)[gj]/65535.;Og=u_(dn['ao'],'u1')[gj]/250.
    Ib=np.r_[Ib,mg[Id[gs]]+nVb];Vb=np.r_[Vb,Vg];nb=np.r_[nb,Ng]
HT[:]=rmap(Vb,Ib)
IDM=np.full(A_.shape,-1);LN=[]      # 방향마다 맨 위에 보이는 가닥 → 겹침·빈 곳 재기(report)
M=Mesh();W=un(X3(491,440,95)[0]-HO);W[0]=0;W=un(W);one=lambda *s:np.ones(s)
def curveP(P,nr,lin=0):      # 점들을 지나는 매끈한 곡선
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=np.linspace(0,1,300);from_=__import__('scipy.interpolate',fromlist=['x']).CubicSpline;lc=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(P,axis=0),axis=1)))];q=from_(lc/lc[-1],P,axis=0,bc_type='natural')(f);q_=g1(np.concatenate([2*q[:1]-q[30:0:-1],q,2*q[-1:]-q[-2:-32:-1]]),8,axis=0)[30:-30];w_=np.minimum(1,np.minimum(f,1-f)*12)[:,None];q=q*(1-w_)+q_*w_;l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,1,nr);t=t if lin else np.where(t>.55,.55+.45*np.clip(np.sin((t-.55)/.45*np.pi/2),0,1)**.9,t);t[-1]=1;return np.stack([np.interp(t*l[-1],l,q[:,i]) for i in range(3)],1),t
def lock(nm,view,pts,w,tier=2,dz=0.,fl=0.,sg=1,gv=(),h=None,root=.16,tp=1.3,w0=.55,th=.016,bg=.0085,gap=.003,nr=26,nc=9,tw=.35,sw=1.,cov=0.,tuck=0.,low=0,under=0,rt=None,roll=0.,turn=235.,dome=None,rb=0.,lim=0,fw=0.,rd=0.,cm=0,bt=1.,cl=0.):
    """view 그림(F 앞·S 옆·B 뒤)에서 딴 중심선 pts(시안 화소, 뿌리→끝), w 폭(화소). fl 끝이 면 밖으로 튕기는 높이, cov 뿌리 쪽을 이만큼 눌러 윗가닥 밑에 숨긴다, sg=-1이면 좌우를 뒤집는다"""
    h=h or H;nr=nr+(8 if tier==1 else 0)+(8 if roll else 0);w0=w0 if tier!=2 or w0!=.55 else .16;D=pick(view,pts,h) if view!='D' else np.asarray(pts,float)

    if view=='S':D[:,0]=np.abs(D[:,0])
    if rt is not None:D=np.vstack([un(X3(491+rt[1],rt[0],66.)-HO),D])      # 뿌리는 가운데 가르마에서
    nb=len(D)
    if roll:      # 끝을 제 면 위에서 안으로 동그랗게 말아 넣는다(양털 컬). roll = 마는 반지름(시안 화소), +면 위쪽·-면 아래쪽이 아니라 마지막 두 마디가 돌던 쪽 그대로
        e_=D[-1];t_=un(D[-1]-D[-2]);t_=un(t_-e_*(t_@e_));p_=un(D[-2]-D[-3]);b_=np.cross(e_,t_);b_*=np.sign((t_-p_)@b_)*np.sign(roll);R_=abs(roll)*SC/PXU/.44;X=[]
        for a_ in np.arange(40,turn+1,39.):k_=1-.50*(a_/turn);q=np.radians(a_);X.append(un(e_+R_*(b_*(1-np.cos(q)*k_-(1-k_)*.35)+t_*np.sin(q)*k_)))
        D=np.vstack([D,X])
    D=D*[sg,1,1];c,l=curveP(D,nr,dome is not None);c=un(c);tg=un(np.gradient(c,axis=0));b=un(np.cross(tg,c));T=l[:,None]
    wr=w*1.14*SC/PXU/.42;wd=.5*wr*(w0+(1-w0)*ss(0,.34,l))*np.clip(1-np.clip((l-(.42 if not roll else .60))/(.58 if not roll else .40),0,1)**tp,.004,1)**bt      # bt<1: 끝이 바늘이 아니라 손가락처럼 둥글다
    x=np.linspace(-1,1,nc-2);x=np.r_[-1,-.965,x[1:-1],.965,1]
    if gv:x=np.sort(np.r_[[q for q in x if min(abs(q-g) for g in gv)>.07],[g-.03 for g in gv],[g+.03 for g in gv]]);nc=len(x)
    if cm:      # 빗결: 간격이 고르지 않은 얕은 골 cm개. 골마다 세로줄 셋만 더한다
        rg_=np.random.default_rng(len(LN)*7+cm);vc=np.linspace(-.82,.82,cm)+rg_.uniform(-.09,.09,cm);vd=rg_.uniform(.6,1.25,cm);x=np.sort(np.r_[[q for q in x if min(abs(q-v) for v in vc)>.055 or abs(q)>.96],vc-.045,vc,vc+.045]);x=x[np.r_[True,np.diff(x)>.004]];nc=len(x)
    # 안쪽 가장자리는 휘는 반지름을 넘지 못한다(넘으면 면이 접혀 칼집이 난다)
    ds_=np.maximum(np.linalg.norm(np.gradient(c,axis=0),axis=1),1e-6);kp=g1((np.gradient(tg,axis=0)*b).sum(1)/ds_,1.,mode='nearest');lm=lambda s_:np.minimum(g1(MN(np.minimum(np.tan(wd),.92/np.maximum(s_*kp,1e-3)),5),1.8,mode='nearest'),np.tan(wd)) if roll or lim or dome is not None else np.tan(wd)
    d=un(c[:,None]+b[:,None]*np.where(x[None]>0,x[None]*lm(1)[:,None],x[None]*lm(-1)[:,None])[...,None]);wn=np.clip(wd/np.radians(6.5),.05,1)[:,None]
    cv=g1((np.gradient(tg,axis=0)*b).sum(1),2.,mode='nearest');cv=cv/(np.abs(cv).max()+1e-9)      # +: b 쪽으로 돈다 → 안쪽이 눌리고 바깥이 선다
    lo=mc(np.where(HT>0,HT,0),[((azel(d)[1]+85)*2).ravel(),(azel(d)[0]+180).ravel()],order=0,mode='nearest').reshape(d.shape[:2]);mk=ss(.2,.8,g1((lo>0).astype(float),1.2,axis=0,mode='nearest'))
    r=h(d)-cov*ss(.45,.12,T)+dz*ss(0,.3,T)+fl*1.6*ss(.45,1,T)**1.35-tuck*ss(.60,1,T)**1.6+(.012*ss(.55,.85,T)-.010*ss(.90,1,T) if roll else 0)+bg*wn*(1-np.abs(x)[None]**2.6-.6)*(rb+(1-rb)*ss(.0,root*1.6,T))-tw*.018*wn*x[None]*cv[:,None]*ss(.1,.4,T)
    if gv:
        e=np.r_[-1,sorted(gv),1];o=np.zeros(nc)
        for a_,b_ in zip(e[:-1],e[1:]):m=(x>=a_-1e-9)&(x<=b_+1e-9);o[m]=(x[m]-a_)/(b_-a_)-.5
        r=r+.0065*o[None]*wn*ss(.15,.45,T)*ss(1,.9,T)
    if cm:r=r-.0024*sum(q*np.clip(1-np.abs(x-v)/.046,0,1) for v,q in zip(vc,vd))[None]*wn*ss(.03,.16,T)*ss(1,.82,T)
    if dome is not None:r=r+dome[2]*np.clip(1-(np.arccos(np.clip(d@(dome[0]*[sg,1,1]),-1,1))/dome[1])**2,-.6,1)      # 뭉치 하나가 둥글게 부푼다
    up=ss(0,root,T) if tier<3 else 1.-under
    ng=np.maximum(lo+gap-r,0)*(lo>0);ng=MX(ng,(3,5));ng=g1(g1(ng,2.2,axis=0,mode='nearest'),1.6,axis=1,mode='nearest');r=r+np.minimum(ng,.08)*up
    if fw:r=r+fw*ss(.0,.34,T)*ss(.92,.5,T)      # 앞으로 내민다(넘긴 앞머리의 부피)
    if cl:r=r+cl*(ss(.12,.60,T)*(1-.94*ss(.56,1,T)))      # 컬: 솟았다가 끝이 둥글게 말려 내려온다
    if rd:r=r-rd*(1-np.sin(np.clip(T/.07,0,1)*np.pi/2))      # 뿌리를 둥글게 말아 가르마 골로 떨어뜨린다
    elif tier<3:r=r-.007*ss(.34,.08,T)      # 뿌리는 윗판 밑에서 서서히 올라온다
    sn=np.zeros(nc);sn[[0,-1]]=1;lg=np.where(lo>0,lo-.004,r-.010);lg=g1(MN(lg,(5,1)),1.6,axis=0,mode='nearest');fr_=1-ss(.62,.9,T)*(fl>.012)-(ss(.16,.34,T)*ss(.96,.74,T)*.42 if cl else 0);snap=sn[None]*mk*(1. if lim else up)*fr_;r=r*(1-snap)+np.minimum(r,lg)*snap      # 튕긴 끝은 아래 면에서 떨어져 나온다
    r[:,1:-1]=np.maximum(r,np.where(lo>0,lo+.0012,0)*up)[:,1:-1];r=np.maximum(r,R(d)+(.010 if h is H else .004))
    tk=th*(.30+.70*np.maximum(ss(.05,.4,T),rb))*(1-.55*ss(.62,1,T)*(bt==1.))*np.clip(wn*1.5,.12,1);tk=tk*np.sqrt(np.clip(1-np.clip((T-.86)/.14,0,1)**2,0,1)) if bt<1 else tk;ri=np.maximum(r-tk*np.sqrt(np.clip(1-np.abs(x)[None]**2.6,0,1))*.9-tk*.1,R(d)+.003);ri[:,[0,-1]]=r[:,[0,-1]]
    P=(HO+d*r[...,None]).reshape(-1,3);I_=np.arange(nr*nc).reshape(nr,nc);q_=np.stack([I_[:-1,:-1],I_[1:,:-1],I_[1:,1:],I_[:-1,1:]],-1).reshape(-1,4);m_=rmap(P,np.r_[q_[:,[0,1,2]],q_[:,[0,2,3]]]);IDM[(m_>0)&(m_>=HT)]=len(LN);LN.append((nm,float((np.cos(np.radians(E_))*(m_>0)).sum())));HT[:]=np.maximum(HT,m_)
    s=(x+1)/2;uv=np.stack([.5+(s-.5)[None]*(.12+.84*(ss(.10,.40,l) if tier==1 else ss(.0,.3,l))[:,None]),np.broadcast_to(.10+.88*T,r.shape)],-1);sy=sw*one(*r.shape)
    M.grid(HO+d*r[...,None],uv,one(*r.shape),nm,sy,tier);i0=int(np.searchsorted(l,.18)) if (tier==1 and not lim) or (PM and tier==2) else int(np.searchsorted(l,.30)) if bt<1 and cov else 0;cs=np.unique([0,nc//4,nc//2,nc-1-nc//4,nc-1]);M.grid((HO+d*ri[...,None])[i0:,cs],np.stack([.5+(s-.5)[None]*.7*one(nr,1),uv[...,1]],-1)[i0:,cs],np.full(r.shape,.8)[i0:,cs],nm+'_턱',sy[i0:,cs],tier)
def cap(nm='윗판',n=121,m=34):      # 정수리를 덮는 매끈한 한 면. 가닥은 여기서 갈라져 나온다
    a=np.linspace(-180,180,n);ps=np.radians(a);hm=np.interp(np.abs(a),[0,30,60,90,130,180],[7,6,4,2,-6,-12])      # 밑단 높이각
    o=np.array([0,1.,0]);f=np.linspace(0,1,m)[:,None];e=90-(90-hm[None])*f;d=dirv(np.broadcast_to(a[None],e.shape),e);r=H(d)-.0035-.055*ss(.74,1,f)**1.5;P=HO+d*r[...,None];M.grid(P,np.stack([.5+.0*e,.30+.25*f*one(1,n)],-1),one(*e.shape),nm,one(*e.shape),1)
    I_=np.arange(n*m).reshape(m,n);q_=np.stack([I_[:-1,:-1],I_[1:,:-1],I_[1:,1:],I_[:-1,1:]],-1).reshape(-1,4);HT[:]=np.maximum(HT,rmap(P.reshape(-1,3),np.r_[q_[:,[0,1,2]],q_[:,[0,2,3]]]))
def pair(nm,*a,**k):
    for sg in(1,-1):lock(nm+'LR'[sg<0],*a,sg=sg,**k)
def puff(nm,az,el,s,hand=1,tier=2,rot=0.,hi=.020,w=.96,dz=-.010,cut=0,**k):
    """양털 컬 뭉치 하나: 위에서 내려와 옆으로 돌아 안으로 말리는 쉼표. az·el 자리(도), s 반지름(도), hand 도는 쪽, rot 기울기(도)"""
    o=dirv(np.array(float(az)),np.array(float(el)));f=un(o*(W@o)-W);a=np.radians(rot);b=np.cross(o,f);f,b=f*np.cos(a)+b*np.sin(a),b*np.cos(a)-f*np.sin(a);R_=np.tan(np.radians(s));X=np.array([(-1.15,.12),(-.72,-.36),(-.12,-.56),(.40,-.38),(.54,.08),(.30,.42),(-.06,.40)][:8-cut-1])
    lock(nm,'D',[un(o+R_*(u*f+v*hand*b)) for u,v in X],w*np.radians(s)*.42*PXU/SC/1.14,tier,dome=(o,np.radians(s)*1.15,hi),**{**dict(dz=dz,bg=.014,th=.016,tp=3.4,w0=.75,root=.22,gv=(.0,),nr=26,sw=.4,cov=.010,tuck=.008),**k})
def whorl(nm,az,len_=46.,w=150,hand=1,wave=9.,**k):
    """가마에서 az 쪽으로 물결치며 내려오는 윗머리 한 가닥. len_ 내려오는 각(도)"""
    e_=dirv(np.array(float(az)),np.array(0.));e_=un(e_-W*(e_@W));s_=np.cross(W,e_)*hand;X=[un(W*np.cos(t)+np.sin(t)*(e_*np.cos(v)+s_*np.sin(v))) for t,v in((np.radians(len_*q),np.radians(wave*p*(1.6 if q<.3 else 1))) for q,p in((.12,2.2),(.38,.9),(.64,-.9),(.86,-.7),(1.,.5)))]
    lock(nm,'D',X,w,1,**k)
def strand(nm,az,el,w,wave=6.,ph=0.,cyc=1.1,q0=.06,**k):
    """가마에서 (az, el)까지 이어지는 긴 가닥 하나. wave 옆으로 물결치는 폭(도), ph 물결 시작(0~1), cyc 물결 수"""
    t_=dirv(np.array(float(az)),np.array(float(el)));L=np.arccos(np.clip(W@t_,-1,1));e_=un(t_-W*(W@t_));s_=np.cross(W,e_);n=max(5,int(np.degrees(L)/13));q=np.linspace(q0,1,n);o=np.sin(2*np.pi*(cyc*q+ph));v_=(q-q[0])/(1-q[0]);o=(o-o[0]*(1-v_)-o[-1]*v_);o=(o-o.mean()*np.sin(np.pi*v_)*1.3)*np.radians(wave)      # 뿌리와 끝은 적은 자리에 그대로(물결이 끝을 옆으로 밀면 몰리고 벌어진다)
    
    X=[un(un(W*np.cos(L*a)+e_*np.sin(L*a))+s_*np.tan(b)) for a,b in zip(q,o)];lock(nm,'D',X,w,**k)
TN={}
def tuft(nm,P,w,th=.010,nr=26,nc=9,ref=(1,0,0),w0=.55,t0=.40):      # 정수리에서 떠서 솟는 가는 컬: P = (앞 가로, 옆 가로, 높이)
    P=np.array(P,float);c,l=curveP(X3(P[:,0],P[:,1],P[:,2]),nr);tg=un(np.gradient(c,axis=0));b=un(np.cross(tg,un(np.array(ref))));n=un(np.cross(b,tg));n*=np.sign(n[:,1].sum());TN[nm+'_위관']=np.repeat(n,nc,0);TN[nm+'_밑관']=-np.repeat(n,nc,0);wd=.5*w*SC/PXU*(w0+(1-w0)*ss(0,.35,l))*np.clip(1-np.clip((l-t0)/(1-t0),0,1)**1.7,.01,1);x=np.linspace(-1,1,nc);q=np.sqrt(np.clip(1-np.abs(x)**2.4,0,1))
    k=(th*np.clip(wd/wd.max(),.1,1))[:,None];o=c[:,None]+b[:,None]*(x[None]*wd[:,None])[...,None];uv=np.stack(np.broadcast_arrays((.5+.45*x)[None],(.10+.85*l)[:,None]),-1)
    M.grid(o+n[:,None]*(k*q[None]*.6)[...,None],uv,one(nr,nc),nm+'_위관',0*one(nr,nc),1);M.grid(o-n[:,None]*(k*q[None]*.6)[...,None],uv,np.full((nr,nc),.8),nm+'_밑관',0*one(nr,nc),1)
exec(open(L0+'/locks.py').read())
def report():
    c=np.cos(np.radians(E_));print('보이는 비율(%):',' '.join('%s %d'%(n,100*(c*(IDM==i)).sum()/max(a,1e-6)) for i,(n,a) in enumerate(LN)))
    lim=np.interp(np.abs(A_),[0,40,62,75,95,112,125,180],[-4,-4,0,2,8,-12,-24,-28]);b=(E_>lim)&(E_<45)&(IDM<0);print('빈 곳 %.1f%%'%(100*(c*b).sum()/(c*((E_>lim)&(E_<45))).sum()),'방위별',{int(a):int(100*(c*b)[:,(A_[0]>=a)&(A_[0]<a+20)].sum()/(c*((E_>lim)&(E_<45)))[:,(A_[0]>=a)&(A_[0]<a+20)].sum()) for a in range(-180,180,20)})
    cv2_=__import__('cv2');q=np.zeros((*IDM.shape,3),'u1');rg=np.random.default_rng(3);C_=rg.integers(70,255,(len(LN)+1,3));q[IDM>=0]=C_[IDM[IDM>=0]];cv2_.imwrite('/tmp/sp/id.png',cv2_.resize(q[::-1],None,fx=4,fy=3,interpolation=0))
if os.environ.get('REP'):report();print('폭 1px =',round(float(np.degrees(1.14*SC/PXU/.42)),3),'도')
if os.environ.get('REP')=='2':sys.exit()
# ---- 마무리
V=np.concatenate(M.V);Q=np.concatenate(M.Q);K=np.concatenate(M.K);UV=np.concatenate(M.UV);SW=np.concatenate(M.SW);nm=np.array(M.names);tk=np.array(['_턱' in n for n in nm])[K]
Q=Q[~np.array([HK=='ivy' and n.startswith('밑') and '_턱' in n for n in nm])[K[Q[:,0]]]]      # 속판의 아랫면은 보일 일이 없고, 눌리면 윗면 위로 삐져나와 검은 조각이 된다
if PM:      # 가마 둘레: 뿌리가 한 점에 쌓여 혹과 구덩이가 생긴다 → 겹친 순서는 두고 높이 차이만 줄인다
    def calm(X):v=X-HO;l=np.linalg.norm(v,axis=1);d=v/l[:,None];k=1-.80*ss(30,6,np.degrees(np.arccos(np.clip(d@un(WP),-1,1))));r0=H(d)+.006;return np.where((l>r0-.06)[:,None],HO+d*(r0+(l-r0)*k)[:,None],X)
    V=calm(V);Vb=calm(Vb)
    if os.path.exists(L0+'/fit.json'):      # 겉선 맞추기(fit.py): 가닥을 다 지은 뒤 머리 두께만 늘이고 줄여 앞·옆 겉선을 시안에 맞춘다. 부피를 먼저 바꾸면 가닥 길까지 일그러진다
        _fj=json.load(open(L0+'/fit.json'));_t=np.arange(-60,241,3.);_rf=lambda k,a:np.interp(a,_t,_fj[k]);_fo=np.minimum(np.abs(A_),180-np.abs(A_));_w=ss(20,65,_fo)
        _mt=np.where(A_>0,_rf('F',E_),_rf('F',180-E_))*_w+np.where(np.abs(A_)>90,_rf('S',E_),_rf('S',180-E_))*(1-_w);_mt=_mt+(.25*_rf('F',90.)+.75*_rf('S',90.)-_mt)*ss(58,88,E_);_mt=G2(_mt,(8,12),mode=('nearest','wrap'))
        _top=G2(fill(HT),(6,6),mode=('nearest','wrap'));_rs=R(DD);_kk=G2(np.clip((_top*_mt-_rs)/np.maximum(_top-_rs,.02),.35,2.2),(4,4),mode=('nearest','wrap'));_kk=1+(_kk-1)*ss(-62,-45,E_)
        def press(X):v=X-HO;l=np.linalg.norm(v,axis=1);d=v/l[:,None];b=R(d);k=mc(_kk,[(azel(d)[1]+85)*2,azel(d)[0]+180],order=1,mode='nearest');return HO+d*(b+(l-b)*np.where(l>b,k,1))[:,None]
        V=press(V);Vb=press(Vb)
for k in range(len(nm)):
    I=np.nonzero(K[Q[:,0]]==k)[0];q=Q[I];n=np.cross(V[q[:,2]]-V[q[:,0]],V[q[:,3]]-V[q[:,1]]);o=(V[q].mean(1)-HO)*(-1 if '_턱' in nm[k] else 1) if '관' not in nm[k] else TN[nm[k]][q[:,0]-np.nonzero(K==k)[0][0]]
    if (un(n)*un(o)).sum()<0:Q[I]=q[:,::-1]
fn=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);N=np.zeros_like(V);[np.add.at(N,Q[:,j],fn) for j in range(4)];N=un(N)
d=un(V-HO);e=.03;a=un(np.cross(d,[0,1.,.013]));b=np.cross(d,a);f=lambda x:un(x)*H(un(x))[:,None];hn=un(np.cross(f(d+a*e)-f(d-a*e),f(d+b*e)-f(d-b*e)));hn*=np.sign((hn*d).sum(1))[:,None]
aw=np.arccos(np.clip(d@W,-1,1))+np.where(np.array(['관' in n for n in nm])[K],9.,0);tv=(UV[:,1]-.10)/.88;k=np.where(tk,0,SOFT*ss(0,.6,(N*hn).sum(1)));k=np.where(tk,0,np.maximum(k,(ss(.34,.12,aw) if not PM else ss(.13,.03,aw))))[:,None];k=np.maximum(k,np.array([n=='윗판' for n in nm])[K][:,None]*.9);N1=un(hn*k+N*(1-k));y=N1[:,1];N1=un(np.stack([N1[:,0],np.where(y<-.05,-.05+(y+.05)*.5,y),N1[:,2]],1))
T_=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);Hh,hq,_=hd.head(12);Va=np.concatenate([V,Vb,Hh]);Fa=np.concatenate([T_,Ib+len(V),hq[:,[0,1,2]]+len(V)+len(Vb),hq[:,[0,2,3]]+len(V)+len(Vb)])
AO=np.asarray(igl.ambient_occlusion(Va,Fa.astype(np.int64),np.r_[V+N*.005,Vb+nb*.005],np.r_[N,nb],300)).ravel();Ab=AO[len(V):];AO=AO[:len(V)];E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)])
for _ in range(2):
    s_=np.zeros(len(V));c_=np.zeros(len(V));np.add.at(s_,E[:,0],AO[E[:,1]]);np.add.at(s_,E[:,1],AO[E[:,0]]);np.add.at(c_,E[:,0],1);np.add.at(c_,E[:,1],1);AO=.6*AO+.4*s_/np.maximum(c_,1)
AO=np.minimum(AO,.74);wC=ss(.30,.12,aw) if not PM else ss(.11,.03,aw);AO=AO*(1-wC)+.33*wC;UV=np.stack([UV[:,0]*(1-wC)+.5*wC,UV[:,1]*(1-wC)+.3*wC],1)
z=opt.cull(dict(V=V,Q=Q,N=N1,UV=UV,AO=AO,SW=SW,K=K,names=nm),extra=(Vb,Ib),fine=True,must=np.array([n=='윗판' for n in nm])[K[Q[:,0]]]&(V[Q][:,:,1].min(1)>1.36)|(np.array([n.startswith('안') for n in nm])[K[Q[:,0]]]&(UV[Q][:,:,1].max(1)<.42))|(np.array([HK=='ivy' and n[:1] in '위앞' or n.startswith('밑앞') for n in nm])[K[Q[:,0]]]));tk=np.array(['_턱' in n for n in nm])[z['K']]
o=1-.24*np.clip((z['AO']-.30)/.6,0,1);o=np.where(np.array(['관' in n for n in nm])[z['K']],np.maximum(o,.86),np.where(tk,o*.90,o))
if HK=='ivy':      # 들린 앞머리의 안쪽 면도 바깥 면과 같은 머리카락으로 보이게: 면 방향은 바깥쪽, 그늘은 얕게
    _fi=np.array([n.startswith('앞') and '_턱' in n for n in nm])[z['K']];z['N'][_fi]=un(un(z['V'][_fi]-HO)+[0,.35,0]);o[_fi]=np.maximum(o[_fi],.80)
    _fi=np.array([n.startswith('앞') and '_턱' not in n for n in nm])[z['K']];z['N'][_fi]=un(z['N'][_fi]*.55+un(un(z['V'][_fi]-HO)+[0,.25,0])*.45);o[_fi]=np.maximum(o[_fi],.86)      # 컬 사이 가파른 벽이 검은 줄로 보이지 않게
if PM:o=np.maximum(o,1-.24*ss(50,25,azel(un(z['V']-HO))[1]))
ob=(1-.40*np.clip((Ab-.30)/.6,0,1))*.92;ob[nVb:]=Og if GR else 0
v_=un(z['V']-HO);z['SW']=ss(42,-18,azel(v_)[1])**1.3*(1-.72*ss(58,82,np.abs(azel(v_)[0])))*.9      # 흔들림은 높이 하나로(겹친 가닥끼리 세기가 다르면 흔들릴 때 서로 뚫는다)
if PM:z['SW']=z['SW']*np.where(np.array([n[0] in '안옆' for n in nm])[z['K']],0,1)      # 살에 붙은 옆머리는 흔들리지 않는다(밑머리와 따로 논다)
if PM:print('옆머리 흔들림 최대',float(z['SW'][np.array([n[0] in '안옆' for n in nm])[z['K']]].max()))
if PM:      # 옆 넘김: 가는 동안 색·결 그림·면 방향을 밑머리에 맞춰 경계 없이 녹인다
    from scipy.spatial import cKDTree
    q_=np.nonzero(np.array([n.startswith('안') for n in nm])[z['K']])[0];vq_=un(z['V'][q_]-HO);ud_=un(Vb[:nVb]-HO);op_=np.nonzero(np.linalg.norm(Vb[:nVb]-HO,axis=1)>mc(HT,[(azel(ud_)[1]+85)*2,azel(ud_)[0]+180],order=1,mode='nearest')-.005)[0];j_=op_[cKDTree(ud_[op_]).query(vq_,k=40)[1]];az_=np.abs(azel(un(z['V'][q_]-HO))[0]);bd_=np.concatenate([a.reshape(-1,3) for a,_ in BL]);w_=(np.concatenate([b.reshape(-1) for _,b in BL])[cKDTree(bd_).query(vq_)[1]]*ss(52,64,az_))[:,None]
    o[q_]=o[q_]*(1-w_[:,0])+np.maximum(ob[:nVb][j_].mean(1),.66)*w_[:,0];nq=un(nb[:nVb][j_].mean(1));dq=un(z['V'][q_]-HO);cq=ss(.88,.98,(nq*dq).sum(1))[:,None];nq=un(nq*cq+dq*(1-cq));z['N'][q_]=un(z['N'][q_]*(1-.9*w_)+nq*.9*w_)      # 귀 둘레처럼 말려 들어간 밑머리의 면 방향은 빌리지 않는다(검은 얼룩)
    z['UV'][q_]=z['UV'][q_]*(1-w_)+np.array([.5,.80])*w_
if os.environ.get('DUMP'):__import__('pickle').dump(dict(V=np.r_[z['V'],Vb],F=np.r_[z['F'],Ib+len(z['V'])],K=np.r_[z['K'],np.where(np.arange(len(Vb))<nVb,-1,-2)],nm=list(nm),o=np.r_[o,ob],N=np.r_[z['N'],nb]),open(os.environ['DUMP'],'wb'))
n0=len(z['V']);P=np.r_[z['V'],Vb];N_=np.r_[z['N'],nb];I=np.r_[z['F'],Ib+n0];U=np.r_[z['UV'],np.r_[np.tile([.5,.80],(nVb,1)),Ug] if GR else np.tile([.5,.80],(len(Vb),1))];S=np.r_[z['SW'],np.zeros(nVb),(ss(42,-18,azel(un(Vg-HO))[1])**1.3*.9 if GR else [])];KK=np.r_[z['K']+2,np.zeros(nVb,int),np.ones(len(Vb)-nVb,int)];o=np.r_[o,ob]
if PM:      # 제품으로 고정한 머리: 전체를 약하게, 옮겨 심은 뒷가닥까지 같은 높이면 같은 세기(다르면 흔들릴 때 서로 뚫는다)
    a_,e_=azel(un(P-HO));sf=ss(42,-18,e_)**1.3*(1-.72*ss(58,82,np.abs(a_)))*.9*.38;on_=np.r_[~np.array([n[0] in '안옆' for n in nm])[z['K']],np.zeros(nVb,bool),np.ones(len(Vb)-nVb,bool)];S=np.where(on_,sf,0.)
if os.environ.get('SWT'):      # 흔들림 시험: 게임의 최대 흔들림만큼 밀어 본 모양
    q_=np.array([float(v) for v in os.environ['SWT'].split(',')]);nr_=un(P-HO);di=S[:,None]*q_[None];ra=(di*nr_).sum(1,keepdims=True);P=P+di-nr_*np.minimum(ra,0)*.88      # 안쪽으로는 12%만(게임과 같다)
Pi=warp.inv(P);print('되돌림 오차',np.abs(warp.fwd(Pi)-P).max(),'자리',P.min(0).round(3),P.max(0).round(3),'삼각형',len(I),'점',len(P),'가닥',len(nm)//2)
b_=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();h=dict(next(h for h in J['hairs'] if h['id']=='seethru'))
h.update(lg=0,ec=1,**META,inn='',bb=1,p=b_(np.round(Pi*16384).astype('<i2')),n=b_(np.round(N_*127).astype('i1')),i=b_(I.astype('<u2')),uv=b_(np.round(np.clip(U,0,1)*65535).astype('<u2')),sw=b_(np.uint8(np.clip(S,0,1)*255)),k=b_(KK.astype('u1')),ao=b_(np.uint8(np.clip(o,0,1)*250)),lk=[]);h.pop('lg')
J['hairs']=[x for x in J['hairs'] if x['id']!=META['id']]+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
if os.environ.get('HOUT'):json.dump(h,open(os.environ['HOUT'],'w'))
