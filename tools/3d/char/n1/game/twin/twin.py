"""트윈테일(사용자가 준 빨간 머리 4면 시안, 2026-12-30). python3 twin.py [n1game.json] [나갈 파일] — 'twin' 하나만 바꾼다.
 자리는 모두 시안 화소(ref.py가 게임 화면 900칸으로 옮긴 것)로 적고, 앞·옆 두 그림을 함께 써서 3D 자리로 푼다. 좌표는 '게임에 나온 뒤' 자리이고 저장할 때 거꾸로 푼다(seethru/warp.py).
 구조: 두피 바탕 → 당긴 머리(가르마·머리끝 선에서 묶음점으로 모이는 가닥, 이음 없이 맞댄 한 겹) → 앞머리 일곱 → 옆머리 띠(가르마에서 귀 앞으로) → 묶음 고리 → 꼬리(한 다발로 나와 끝에서만 갈라진다)"""
import sys,os,json,base64,cv2
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;os.environ['HSRC']=SRC
sys.path[:0]=[D0,D0+'/..',D0+'/../seethru']
from petal import *
import warp,opt,igl
from pj import Pj
from ref import VW
from scipy.ndimage import gaussian_filter as G2,map_coordinates as mc
W_=json.load(open(D0+'/cam.json'));PJ={k:Pj(W_[k],v,900,hh=.42,f=(0,.66)) for k,v in VW.items()};PXU=float(np.linalg.norm(PJ['front'].L[0]))      # 한 단위 = 몇 화소
def X3(uf,us,v,k='front'):
    """앞 그림의 가로 uf, 옆 그림의 가로 us, 높이 v(앞 그림) → 3D"""
    a,b=PJ['front'],PJ['side'];M=np.stack([a.L[0],b.L[0],(a if k=='front' else b).L[1]]);t=np.array([a.t[0],b.t[0],(a if k=='front' else b).t[1]]);return np.linalg.solve(M,np.stack(np.broadcast_arrays(np.asarray(uf,float),us,v),-1).reshape(-1,3).T-t[:,None]).T
def pick(k,P,h):
    uv=np.asarray(P,float).reshape(-1,2);p=PJ[k];Li=np.linalg.inv(p.L);c=p(HO[None])[0,2];lo=np.full(len(uv),c);hi=lo+650;ry=lambda d:(np.c_[uv,d]-p.t)@Li.T
    for _ in range(34):
        m=(lo+hi)/2;q=ry(m)-HO;ok=np.linalg.norm(q,axis=1)<h(un(q));lo=np.where(ok,m,lo);hi=np.where(ok,hi,m)
    return un(ry(lo)-HO)
# ---- 부피
A_,E_=np.meshgrid(np.linspace(-180,180,361),np.linspace(-85,90,351));DD=dirv(A_,E_);RS=R(DD.reshape(-1,3)).reshape(A_.shape)
class Hl:
    def __init__(s,T):T=G2(T,(3,3),mode=('nearest','wrap'));T=(T+T[:,::-1])/2;T[-6:]=T[-6:].mean(1)[:,None];s.T=T
    def __call__(s,d):a,e=azel(d);return mc(s.T,[((e+85)*2).ravel(),(a+180).ravel()],order=1,mode='nearest').reshape(a.shape)
smin=lambda a,b,k:-k*np.logaddexp(-a/k,-b/k);smax=lambda a,b,k:k*np.logaddexp(a/k,b/k)
# 당긴 머리: 살에 바짝 붙되 정수리는 다른 머리와 같은 높이(1.467)
aa=np.abs(A_);HS=Hl(RS+.027+.010*ss(60,130,aa)*ss(-10,25,E_)+.049*ss(18,80,E_)+.020*np.exp(-np.abs((aa-90)/52)**2.4)*ss(4,24,E_)*ss(84,58,E_));top_=HO[1]+float(HS(np.array([[0,1.,0]]))[0]);print('당긴 머리 정수리',round(top_,3))
HS.T=HS.T*(1+(1.467-HO[1])/(top_-HO[1])-1)*ss(30,85,E_)+HS.T*(1-ss(30,85,E_))
# 옆에서 본 두상: 시안 옆 그림의 겉선을 읽어 가운데 단면(x=0)을 그대로 맞춘다. 정수리 앞이 꺼지고 뒤통수 위가 나오면 달걀꼴로 보인다(2026-12-31 사용자)
import ref as RF
_m=RF.hair(RF.img('side'));_th=np.arange(48,206,3.);_d=np.stack([0*_th,np.sin(np.radians(_th)),np.cos(np.radians(_th))],1);_r=np.linspace(.28,.52,481);_uv=PJ['side']((HO+_d[:,None]*_r[None,:,None]).reshape(-1,3))[:,:2];_in=cv2.remap(_m.astype(np.float32),_uv[:,0].astype(np.float32),_uv[:,1].astype(np.float32),cv2.INTER_LINEAR).reshape(len(_th),-1)>.5
_rt=np.array([_r[np.nonzero(q)[0].max()] for q in _in]);_us=PJ['side'](HO+_d*_rt[:,None])[:,0];_rt=g1(_rt-.018*ss(292,268,_us),1.6,mode='nearest');_fk=_rt/HS(_d);print('옆 단면 맞춤(각도, 배율)',[(int(a),round(float(b),3)) for a,b in zip(_th[::4],_fk[::4])])
_t=np.degrees(np.arctan2(DD[...,1],DD[...,2]));_t=np.where(_t<-90,_t+360,_t);_w=np.exp(-(DD[...,0]/.62)**2)*ss(36,50,_t)*ss(222,200,_t);HS.T=HS.T*(1+(np.interp(_t,_th,_fk)-1)*_w);HS.T=np.maximum(HS.T,RS+.015);HS=Hl(HS.T)
PG=.011*np.exp(-np.abs(DD[...,0]*HS.T/.022)**1.5)*np.maximum(ss(.30,.55,DD[...,1]),(DD[...,2]<0)*ss(-.62,-.35,DD[...,1]))      # 가운데 가르마 골
HS0=Hl(HS.T);HS.T=HS.T-PG
# 앞머리: 옆 그림의 이마 앞 윤곽 + 앞 그림의 폭
_f=np.array([(60,215),(66,190),(78,158),(96,130),(120,106),(150,84),(200,57),(250,43),(300,38),(350,45),(400,60),(440,74),(520,100)],float);_p=X3(450,_f[:,1],_f[:,0],'side')      # (높이, 옆 가로)
_w=np.array([(50,60),(60,110),(78,170),(100,212),(150,258),(200,284),(250,297),(300,303),(350,304),(400,300),(450,292),(520,280)],float);_q=X3(450+_w[:,1],380,_w[:,0])
_y=np.linspace(_p[-1,1],_p[0,1]+.012,60);zf=PC(np.r_[_p[::-1,1],_p[0,1]+.03],np.r_[_p[::-1,2],_p[0,2]-.12])(_y);xw=PC(_q[::-1,1],_q[::-1,0],extrapolate=True)(_y)
class HB(Hull):pass
_h=Hull(_y,zf,np.full(60,.42),np.maximum(xw,.02),n=2.0);HF=Hl(np.maximum(np.where(aa<100,_h.T,RS+.05),RS+.022));HF.T=np.where((E_>62)|(aa>95),np.maximum(HF.T,HS.T-.004),HF.T);HF.T=G2(HF.T,(3,3),mode=('nearest','wrap'))
M=Mesh();MIR=np.array([-1.,1,1])
def both(P,uv,ao,name,sw,ly):
    for m,t in((1,'L'),(-1,'R')):M.grid(P*[m,1,1],uv,ao,name+t,sw,ly)
one=lambda *s:np.ones(s)
def cols(n,gv,e=.022):      # 가로줄 자리: 고른 줄 + 턱마다 두 줄(턱이 또렷하게 꺾이도록)
    b=np.sign(q:=np.linspace(-1,1,n-2*len(gv)))*np.abs(q)**.85;b=b[[0]+[k for k in range(1,len(b)-1)]+[-1]]
    for p in gv:k=np.argsort(np.abs(b[1:-1]-p))[0]+1;b[k]=np.where(abs(b[k]-p)<.07,p+(.09 if b[k]>=p else -.09),b[k])
    return np.sort(np.r_[b,[p-e for p in gv],[p+e for p in gv]])
def saw(x,gv,up=1):      # 얇은 가닥이 비늘처럼 겹친 단면: 턱에서 뚝 떨어지고 다음 턱까지 비스듬히 오른다(-.5~.5). 댄디컷의 겹친 잎과 같은 느낌
    e=np.r_[-1,sorted(gv),1];o=np.zeros_like(x)
    for a,b in zip(e[:-1],e[1:]):m=(x>=a)&(x<=b);o[m]=(x[m]-a)/(b-a)-.5
    return o*up*(len(gv)>0)
# ---- 두피 바탕(시스루단발과 같은 식, 살에 바짝)
hem=[(0,24),(14,24),(28,20),(40,14),(50,6),(58,0),(66,-2),(76,2),(86,6),(95,6),(98,-4),(101,-18),(105,-34),(112,-45),(126,-55),(150,-62),(180,-64)]
def base():
    c=curve(dirv(*np.array(hem,float).T),70);a,e=azel(c);a=np.abs(a);a[0]=0;a[-1]=180;f=np.r_[0,.03,.08,.16,.28,.42,.56,.70,.82,.91,.96,.985,.9995];rows=[]
    for f_ in f:
        d=dirv(a,e+(90-e)*f_);d[0,0]=0;d[-1,0]=0;d=un(d);rows.append(HO+d*np.minimum(R(d)+.0012+.010*ss(0,.22,f_)+.05*ss(.5,.95,f_),np.maximum(np.minimum(HS(d),HF(d))-.012-.012*ss(75,45,a)*ss(20,40,azel(d)[1]),R(d)+.0012))[:,None])
    P=np.stack(rows,1);both(P,np.zeros(P.shape[:2]+(2,))+[.5,.86],one(*P.shape[:2]),'밑머리',0*one(*P.shape[:2]),0)
base()
# ---- 묶음점
TC=X3(738,507,232)[0];TD=un(TC-HO);RG=.042      # 고리 반지름
S0=HO+TD*float(HS(TD[None])[0]);print('묶음점 높이차',float(np.linalg.norm(TC-HO)-np.linalg.norm(S0-HO)),'방향',TD);RHO=RG/float(HS(TD[None])[0]);tx=un(np.cross(np.array([0,1.,0]),TD));ty=np.cross(TD,tx)
def pol(d):v=np.asarray(d,float);return np.arctan2(v@ty,v@tx),np.arccos(np.clip(v@TD,-1,1))
def unp(ps,ph):ps,ph=np.asarray(ps,float)[...,None],np.asarray(ph,float)[...,None];return TD*np.cos(ph)+(tx*np.cos(ps)+ty*np.sin(ps))*np.sin(ph)
# 당긴 머리의 둘레: 가르마(앞→정수리→목덜미) → 머리끝 선(목덜미→귀 뒤→귀 위) → 옆머리 띠 밑으로 올라가 닫힌다
Bk=lambda *P:pick('back',P,HS);Sd=lambda *P:pick('side',P,HS)*MIR if False else np.abs(pick('side',P,HS))*[1,1,1]*np.where(np.arange(3)==0,1,np.sign(pick('side',P,HS)))
PT=[dirv(np.array(0. if e<=90 else 180.),np.array(e if e<=90 else 180.-e)) for e in(48,56,64,72,80,88,96,104,112,120,128,138,148,158,168,178,188,198,208,218,228,238,246,252)]
EG=[(402,482),(404,508),(403,535),(399,558),(396,576),(394,590),(394,602),(398,607),(409,608.5),(410,620),(409,630),(413,634),(423,635.5),(424,643),(426,650),(431,654)]      # 귀 뒤 앞 가장자리: 시안 옆 그림에서 읽은 테두리 그대로 — 매끈하게 내려와 아래 모서리에서 작은 계단이 세 번(2026-12-31 사용자: "시안처럼")
NP=[np.array([abs(d[0]),d[1],d[2]]) for d in pick('back',[(450,635),(442,637),(432,642),(420,644.5),(406,644),(394,643),(386,641.5),(382,645),(376,647)],lambda d:R(d)+.006)]+[np.array([abs(d[0]),d[1],d[2]]) for d in pick('side',EG[::-1],lambda d:R(d)+.006)]      # 목덜미(가운데 M자 홈, 작은 틈 하나) → 귀 뒤. 묶음점에서 본 각도가 한 방향으로만 가야 한다(되돌아가면 면이 접힌다)
_a,_b=pol(np.array(NP));_a=np.unwrap(_a)
for _i in range(len(_a)-2,-1,-1):_a[_i]=max(_a[_i],_a[_i+1]+.004)      # 되돌아가는 점을 편다(접히면 밝은 줄이 생긴다)
NP=[q if i else NP[0] for i,q in enumerate(unp(_a,_b))]
SE=[np.array([abs(d[0]),d[1],d[2]]) for d in pick('side',[(398,462),(372,443),(345,440),(318,446),(290,440),(268,380),(252,300),(243,220),(238,150),(236,100)],HS)]
LP=np.array(PT+NP+SE);nPT,nNP=len(PT),len(NP);q=np.linalg.norm(np.diff(np.vstack([LP,LP[:1]]),axis=0),axis=1);LQ=np.r_[0,np.cumsum(q)];LL_=np.vstack([LP,LP[:1]])
_ps=np.degrees(np.unwrap(pol(LP)[0]));print('둘레 각도 되돌이',[(i,round(float(b),1)) for i,b in enumerate(np.diff(_ps)) if b>0]);loop=lambda x:un(np.stack([PC(LQ,LL_[:,i])(x) for i in range(3)],-1))
at=lambda i,f=0.:LQ[i]+(LQ[i+1]-LQ[i])*f
# 다발 경계(둘레의 자리): 가르마에서 여섯, 목덜미·귀 뒤에서 넷, 앞(띠에 가려지는 쪽)에서 둘
CB=[at(0),at(3,.3),at(6,.5),at(9,.4),at(12,.3),at(14,.8),at(17,.4),at(nPT-2),at(nPT+7),at(nPT+9+8),at(nPT+nNP),at(nPT+nNP+3,.5),LQ[-1]]
HA=np.array([(450,193,70),(520,190,84),(588,189,118),(640,188,170),(676,190,230),(694,194,290),(700,200,350),(699,205,410),(694,209,470),(688,212,530),(680,212,590),(664,206,648),(634,194,704)],float)      # 앞 가장자리 (앞 그림 가로, 옆 그림 가로, 높이)
HZ=np.array([(450,272,44),(560,285,62),(640,300,102),(700,311,160),(738,319,220),(759,325,290),(768,330,360),(769,334,430),(763,332,490),(751,322,550),(732,305,610),(707,281,655),(686,262,682)],float)      # 뒤 가장자리
def slick(nr=23,nc0=9):
    for j in range(len(CB)-1):
        hj=CB[j+1]>LQ[nPT]-.02 and CB[j]<LQ[nPT+nNP];nc=nc0;t=np.linspace(0,1,nr)**1.35
        s=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.55+np.linspace(0,1,nc)*.45
        if hj:      # 시안 테두리의 꺾이는 점마다 줄을 세운다
            v_=LQ[:-1][(LQ[:-1]>CB[j]+1e-6)&(LQ[:-1]<CB[j+1]-1e-6)];v_=np.r_[CB[j],v_,CB[j+1]];s=np.concatenate([np.linspace(a,b,1+max(1,int(np.ceil((b-a)/.05))))[:-1] for a,b in zip(v_[:-1],v_[1:])]+[[v_[-1]]]);s=(s-CB[j])/(CB[j+1]-CB[j]);nc=len(s)
        x=2*s-1;l=CB[j]+(CB[j+1]-CB[j])*s;b=loop(l);b[l<=LQ[nPT]+1e-9,0]=0;b=un(b);ps,pb=pol(b);ps=np.unwrap(ps)
        hm=ss(LQ[nPT-1]+.02,LQ[nPT]+.06,l)*(1-ss(LQ[nPT+nNP+3],LQ[nPT+nNP+5],l))      # 머리끝 선 쪽이면 1
        pb=pb+(0 if hj else 1)*hm*.012*(1-np.abs(x)**2.2)      # 끝단은 다발마다 둥글게 나온다
        ph=pb[None]+(RHO*.80-pb[None])*t[:,None];pp=np.broadcast_to(ps[None],ph.shape);d=unp(pp,ph);d[...,0]=np.maximum(d[...,0],0);d=un(d)
        w=np.linalg.norm(np.diff(d,axis=1),axis=2).sum(1)*.41;T=t[:,None];a0=ss(.05,.60,T)*(1-hm)[None]+ss(-.1,.3,T)*hm[None];am=np.clip(w/.15,0,1)[:,None]*a0;a1=np.clip(ph/.75,.12,1)*a0
        c=1-np.abs(x)[None]**2.2;r=HS(d)+am*.013*c-.008*a1-.0018*am*sum(np.exp(-((s-k)/.06)**2) for k in(.34,.67))[None]
        nr_=np.linalg.norm(d-TD,axis=2);r=r+.005*np.exp(-((nr_-RHO*1.5)/.09)**2)-.022*ss(RHO*1.10,RHO*.80,nr_)      # 고리 앞에서 살짝 솟고 고리 속으로 들어간다
        sd=PJ['side'](HO+d*r[...,None]);r=r-.024*ss(-4,-26,sd[...,0]-np.interp(sd[...,1],HZ[:,2],HZ[:,1]))      # 옆머리 띠에 가려지는 자리는 낮춘다(띠를 뚫고 비친다)
        e_=(ph[0][None]-ph);r=r-hj*hm[None]*np.maximum(r-R(d)-.015,0)*ss(.34,.04,e_);k=hm[None]*(1-np.sqrt(np.clip(1-(1-np.clip(e_/(.035 if hj else .060),0,1))**2,0,1)));r=r-(r-R(d)-.005)*k      # 머리끝 선은 살로 둥글게 내려앉는다
        P=HO+d*np.maximum(r,R(d)+.005)[...,None];v=.16+.70*(1-T)*0+.70*T
        uv=np.stack([.5+(s-.5)[None]*(.10+.80*np.minimum(1,am*1.3)),np.broadcast_to(.20+.55*T,ph.shape)],-1);both(P,uv,one(nr,nc),'당김%02d'%j,0*one(nr,nc),1)
slick()
# ---- 앞머리: 가르마 앞끝에서 퍼지는 일곱 가닥. 위는 한 면이고 이마 중간부터 골이 생긴다(시스루단발의 bang과 같은 짜임)
PF=pick('front',[(450,72)],HF)[0]
fr=lambda *P:list(pick('front',P,HF))
def edge(shared,rest=()):      # 이웃이 함께 쓰는 위쪽(shared)은 한 번만 고르고, 갈라진 뒤(rest)만 따로 잇는다
    a=bez([PF]+fr(*shared),5,16);b=a+fr(*rest) if rest else a;return np.asarray(b)
def bang(name,A,B,off=0.,th=.050,nr=26,nc=15,e0=165,e1=290,cut=1.,gv=(),bg=.015,up=1):
    """A·B: 왼·오른 가장자리(앞 그림 화소, 위→끝)"""
    t=np.linspace(0,1,nr);t=np.where(t>.8,.8+.2*np.sin((t-.8)/.2*np.pi/2),t)
    a,b=[curve_t(edge(*L),t) for L in(A,B)];x_=a-b;x_[0]=x_[1];x_=un(x_);g=(.007*ss(1,.5,t)+.010*ss(.45,.05,t))[:,None]*ss(0,.06,t)[:,None];a,b=un(a+x_*g),un(b-x_*g)
    x=cols(nc,gv);s=(x+1)/2;d=un(a[:,None]*(1-s)[None,:,None]+b[:,None]*s[None,:,None]);w=np.linalg.norm(a-b,axis=1)*.45;T=t[:,None]
    v=PJ['front'](HO+d*HF(d)[...,None])[...,1];rt=.014*ss(.16,0,T);ev=ss(e0,e1,v);fl=ss(.45,.95,T)*cut;q_=np.sqrt(np.clip(1-np.abs(x)[None]**7,0,1));c=1-np.abs(x)[None]**3.2
    tk=(th*np.clip(w/.040,.16,1)*(1-.45*ss(.60,1,t)))[:,None]*ss(.10,.55,T)*np.minimum(1,ev*1.6)+.0050;B_=bg*np.clip(w/.07,.25,1)[:,None]*ev*(1-.45*fl)
    sd=PJ['side'](HO+np.abs(d)*np.sign(d*[0,1,1]+[1,0,0])*HF(d)[...,None]);rt=rt+.024*ss(270,170,v)*ss(6,32,sd[...,0]-np.interp(sd[...,1],HA[:,2],HA[:,1]));ug=ss(95,190,v);r=HF(d)-rt+off*ev-B_*.75+.0055*ug*(c-1)*np.clip(w/.05,.3,1)[:,None]*(1-ev);ro=r+B_*c-.40*tk*(1-q_);ro=ro+.0085*ev*np.clip(w/.05,.1,1)[:,None]*saw(x,gv,up)[None];ro=np.maximum(ro,R(d)+.010);ri=np.maximum(ro-tk*q_*.98,R(d)+.004);ro=np.maximum(ro,ri+.0004*q_)
    uv=np.stack([.5+(s-.5)[None]*(.12+.88*np.maximum(ev,.5*ug)),np.broadcast_to(T,ro.shape)],-1);sw=ss(.45,1,T)**1.4*one(1,nc)*.8
    M.grid(HO+d*ro[...,None],uv,one(*ro.shape),name,sw,3);M.grid(HO+d*ri[...,None],np.stack([.5+(uv[...,0]-.5)*.8,uv[...,1]],-1),np.full(ro.shape,.85),name+'_턱',sw,3)
    o,i=(HO+d[-1]*z_[-1][:,None] for z_ in(ro,ri));M.grid(np.stack([o,o*.5+i*.5,i]),np.stack([np.tile(.5+(s-.5)*.6,(3,1)),one(3,nc)],-1),one(3,nc),name+'끝_턱',one(3,nc)*.8,3)
def curve_t(P,t):l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=np.linspace(0,1,240);q=un(PC(l/l[-1],P,axis=0)(f));q=np.concatenate([q[:1],g1(q,4,axis=0,mode='nearest')[1:-1],q[-1:]]);return un(np.stack([np.interp(t,f,q[:,i]) for i in range(3)],1))
C1=[(405,130),(391,215),(388,290),(392,345)];C2=[(372,130),(352,200),(343,262)];C3=[(322,130),(290,200),(272,270),(266,328)];O1=[(252,130),(212,205),(184,290),(178,370)]
D1=[(480,130),(492,215),(496,290),(496,345)];D2=[(520,130),(540,205),(548,272)];D3=[(572,130),(606,205),(622,275),(628,328)];O2=[(648,130),(688,205),(716,290),(722,370)]
D3o,C3o=[(572,130),(598,205),(608,262),(620,318)],[(322,130),(296,200),(284,262),(274,318)]      # 바깥 가닥은 이웃 밑으로 들어간다 — 옆에서 살이 비치지 않게
bang('앞바깥L',(D3o,[(645,372),(668,406),(688,432)]),(O2,[(721,410),(712,446)]),-.011,th=.020,cut=.4,gv=(.15,));bang('앞바깥R',(O1,[(179,410),(188,446)]),(C3o,[(252,366),(230,402),(210,432)]),-.011,th=.020,cut=.4,gv=(-.15,),up=-1)
bang('앞둘L',(D2,[(560,318),(576,362),(588,400)]),(D3,[(628,365),(624,400)]),-.003,th=.022,gv=(.12,));bang('앞둘R',(C3,[(267,365),(271,400)]),(C2,[(328,315),(315,362),(306,400)]),-.003,th=.022,gv=(-.12,),up=-1)
bang('앞셋L',(D1,[(499,375),(501,400)]),(D2,[(545,325),(537,370),(523,400)]),.0,th=.022);bang('앞셋R',(C2,[(348,322),(360,370),(377,400)]),(C1,[(394,375),(393,401)]),.0,th=.022)
bang('앞가운데',(C1,[(401,378),(407,402)]),(D1,[(493,378),(488,402)]),.004,th=.022,gv=(.30,))
# ---- 옆머리 띠: 가르마에서 귀 앞으로 떨어지는 넓은 한 가닥. 끝에서만 둘로 갈라진다
def hime(nr=36,nc=11):
    cu=lambda L:(lambda P:PC(np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]/np.linalg.norm(np.diff(P,axis=0),axis=1).sum(),P,axis=0))(X3(*L.T));a,b=cu(HA),cu(HZ);t=np.linspace(0,1,nr)
    A,B=[g1(c(np.linspace(0,1,200)),4,axis=0,mode='nearest')[np.round(t*199).astype(int)] for c in(a,b)];SP=.68
    def mid(s):      # 두 가장자리 사이의 겉: 방향과 거리를 함께 잇는다
        da,db=A-HO,B-HO;ra,rb=np.linalg.norm(da,axis=1),np.linalg.norm(db,axis=1);d=un(un(da)[:,None]*(1-s)[...,None]+un(db)[:,None]*s[...,None]);return d,ra[:,None]*(1-s)+rb[:,None]*s
    vv=PJ['front']((A+B)/2)[:,1];ts=float(np.interp(618,vv,t));gq=ss(505,625,vv)[:,None]      # 시안: 높이 625에서 갈라지고 결은 500 아래에서야 생긴다
    for nm,s0,s1,tip in(('앞',0.,SP,.0),('뒤',SP,1.,1.)):
        f=np.clip((t-ts)/(1-ts),0,1);z=(1-np.cos(np.linspace(0,np.pi,nc)))/2;x=2*z-1
        lo,hi=s0+0*t,s1+0*t
        if nm=='앞':hi=s1+(0.-s1)*f**1.45
        else:lo=s0+(1.-s0)*f**1.25
        s=lo[:,None]*(1-z)+hi[:,None]*z;d,r=mid(s);T=t[:,None];w=np.linalg.norm(np.diff(HO+d*r[...,None],axis=1),axis=2).sum(1)[:,None]
        S=(s-0)/1.;c=1-np.abs(2*S-1)**2.4;gv=gq;cx=1-np.abs(x)[None]**2.2;e_=azel(d)[1];up=ss(-6,14,e_)
        e2=ss(-14,22,e_);hh=HS0(d)+.008+.018*ss(62,34,e_);hh=hh+(smax(HF(d)+.004,hh,.006)-hh)*ss(.95,.25,S);r=np.maximum(r+.010*ss(-40,-5,e_),R(d)+.014);r=r*(1-e2)+hh*e2;wa=np.linalg.norm(A-B,axis=1)[:,None];bu=.016*ss(.02,.25,T)*np.clip(wa/.12,.2,1);tw=(1-gv)+gv*np.clip(w/.06,0,1)
        ro=r+tw*bu*(c*(1-gv)+cx*gv)-.010*np.abs(2*S-1)**6*(1-gv)*(1-e2*(S>.5))-.010*tw*gv*np.abs(x)[None]**5
        ro=ro-(np.maximum(ro-HS0(d)+.004,0)*(S>.5)*np.abs(2*S-1)**12)*e2*(1-gv);ro=ro-.008*(1-ss(0,.05,T))      # 뒤 가장자리는 도톰한 턱으로 당긴 머리에 얹힌다      # 가르마에서는 골 속으로
        th=(.030*ss(.05,.4,T)*(1-.55*ss(.80,1,T))+.002)*np.clip(w/.07,.10,1);ri=ro-th*np.sqrt(np.clip(1-np.abs(x)[None]**2.6,0,1));ri=np.maximum(ri,R(d)+.004);ro=np.maximum(ro,ri+.0004)
        d=d.copy();d[...,0]=d[...,0]*ss(-.001,.03,T)+0;d=un(d)
        uv=np.stack([.5+((S-.5)*(1-gv)*.9+x[None]*.47*gv),np.broadcast_to(.10+.90*T,s.shape)],-1);sw=ss(.42,1,T)**1.4*one(1,nc)
        both(HO+d*ro[...,None],uv,one(*s.shape),'옆띠'+nm,sw,4);both(HO+d*ri[...,None],np.stack([.5+(uv[...,0]-.5)*.8,uv[...,1]],-1),np.full(s.shape,.85),'옆띠'+nm+'_턱',sw,4)
hime()
# ---- 꼬리: 닫힌 가닥 넷이 고리에서 한 다발로 나와 솟았다 떨어지고 끝에서만 갈라진다
m_=lambda L:[(900-u if u<450 else u,s,v) for u,s,v in L]
def line(L,n=300):
    P=np.concatenate([[S0-TD*.07,S0-TD*.02,S0+TD*.014,S0+TD*.030],X3(*np.array(m_(L),float).T)]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];c=PC(l/l[-1],P,axis=0)(np.linspace(0,1,n));return np.concatenate([c[:1],g1(c,8,axis=0,mode='nearest')[1:-1],c[-1:]])
UPP=[(774,512,268),(785,516,312),(789,520,366)]      # 넷이 함께 가는 길. 링에서 솟거나 벌어지지 않고 머리 옆면을 따라 곧장 떨어진다(2026-12-31 사용자가 그려 준 선)
BC=line(UPP+[(113,520,400),(128,528,500),(142,528,600),(129,524,690),(125,522,760),(140,511,825),(174,492,877)])
NK=lambda t:.50+.50*ss(.05,.27,t)      # 묶음 자리의 굵기(1 = 다 내려온 굵기)
def ring_():      # 묶음 끈: 머리 면에 붙은 평면에서 꼬리 목의 실제 둘레를 구해 그대로 감는다 — 머리에도 꼬리에도 뜨는 데가 없다
    ax=TD;P0=HO+TD*(float(HS(TD[None])[0])+.004);t=np.linspace(0,1,300);tg=un(np.gradient(BC,axis=0));bz=np.array([0,0,-1.]);b=un(bz-tg*(tg@bz)[:,None]);n=np.cross(b,tg);n=n*np.sign(n[150,0]);u=np.linspace(0,2*np.pi,41);st=NK(t);cv=[]
    for a in u[:-1]:
        L=BC+(b*np.cos(a)*62+n*np.sin(a)*55)*st[:,None]/PXU;h=(L-P0)@ax;k=np.nonzero(h>0)[0];k=max(int(k[0]) if len(k) else int(np.argmax(h[:90])),1);f=np.clip(h[k-1]/(h[k-1]-h[k]),0,1);cv.append(L[k-1]*(1-f)+L[k]*f)
    cv=g1(np.array(cv),1.2,axis=0,mode='wrap');cv=np.vstack([cv,cv[:1]]);o=cv-cv[:-1].mean(0);o=un(o-ax*(o@ax)[:,None]);v=np.linspace(0,2*np.pi,11);sq=lambda c:np.sign(c)*np.abs(c)**.75
    P=cv[:,None]+o[:,None]*(.0035+.0062*sq(np.cos(v)))[None,:,None]+ax*(.0105*sq(np.sin(v)))[None,:,None];both(P,np.stack([np.broadcast_to(.5+.40*np.sin(v)[None],P.shape[:2]),np.full(P.shape[:2],.55)],-1),one(*P.shape[:2]),'고리_관',0*one(*P.shape[:2]),5)
ring_()
RD=[]
def tail(name,a0,a1,L,rx,rz,tp,nr=44,no=15,ni=4,R0=(55,62),sp=(.40,.62),gv=()):
    """한 다발의 단면을 각도 a0~a1(도, 0=뒤 90=바깥 180=앞 270=안쪽)로 잘라 낸 조각. 위(sp 앞)에서는 이웃과 골을 똑같이 맞대고, 아래에서는 제 길 L을 따라 잎 모양으로 갈라진다"""
    t=np.linspace(0,1,nr);t=np.where(t>.75,.75+.25*(1-(1-(t-.75)/.25)**1.5),t);t=np.interp(np.linspace(0,1,nr),np.r_[0,np.cumsum(np.diff(t)*(1+2.2*np.exp(-((t[1:]-.09)/.07)**2)))]/np.sum(np.diff(t)*(1+2.2*np.exp(-((t[1:]-.09)/.07)**2))),t);at_=lambda c:np.stack([np.interp(t,np.linspace(0,1,len(c)),c[:,i]) for i in range(3)],1);w=ss(*sp,t)[:,None];C=at_(BC);D=at_(line(UPP+L))
    def frame(c):tg=un(np.gradient(c,axis=0));bz=np.array([0,0,-1.]);b=un(bz-tg*(tg@bz)[:,None]);n=np.cross(b,tg);return b,n*np.sign(n[nr//2,0])
    b,n=frame(C);b2,n2=frame(C*(1-w)+D*w);st=NK(t)
    x=cols(no,gv);am=np.radians((a0+a1)/2);ha=np.radians((a1-a0)/2);ph=np.r_[am+ha*x,np.linspace(am+ha,am-ha,ni+2)[1:-1]];ou=np.r_[np.ones(no,bool),np.zeros(ni,bool)]
    q=ss(.10,.40,t)[:,None];hw=min(ha,1.1);bul=1+q*(.10*hw*(1-np.abs(x)**2.2)-.050)[None];bul=bul+(.13*ss(.03,.20,t))[:,None]*(saw(x,gv)*(1-np.abs(x)**8))[None];rr=np.concatenate([bul,np.repeat(1-.050*q-.45*np.sin(np.pi*np.linspace(0,1,ni+2)[1:-1])[None]**.5*(.25+.75*q),1,1)],1)      # 골은 고리에서 나와 서서히 깊어진다
    A=C[:,None]+(b[:,None]*(np.cos(ph)[None]*rr*R0[1])[...,None]+n[:,None]*(np.sin(ph)[None]*rr*R0[0])[...,None])*st[:,None,None]/PXU
    pe=np.r_[am+np.radians(105)*x,am+np.radians(105)+np.linspace(0,np.radians(150),ni+2)[1:-1]];k=np.sqrt(np.clip(1-np.clip((t-tp)/(1-tp),0,1)**1.7,0,1))*(1-.25*ss(tp,1,t));k=np.maximum(k,.002)
    gb=np.r_[1+.24*saw(x,gv)*(1-np.abs(x)**6),np.ones(ni)];B=D[:,None]+(b2[:,None]*(np.cos(pe)*rz*gb)[None,:,None]+n2[:,None]*(np.sin(pe)*rx*gb)[None,:,None])*k[:,None,None]/PXU
    P=A*(1-w[...,None])+B*w[...,None];P=np.concatenate([P,P[:,:1]],1);T=t[:,None]*one(1,P.shape[1]);uu=np.r_[.5+.46*x,np.linspace(.96,.04,ni+2)[1:-1],.04]
    both(P,np.stack([np.broadcast_to(uu[None],T.shape),.12+.88*T],-1),one(*T.shape),name+'_관',ss(.20,1,T)**1.25,6)
    rd_=un(b[:,None]*np.cos(ph)[None,:,None]/R0[1]+n[:,None]*np.sin(ph)[None,:,None]/R0[0]);rd_=np.concatenate([rd_,rd_[:,:1]],1);wk=np.concatenate([(1-w)*ou[None]*1.,np.zeros((nr,1))],1);RD.append((rd_,wk))      # 위쪽 겉면의 빛은 한 다발처럼
NT=15+4+1
tail('꼬리앞',78,212,[(112,520,400),(126,522,500),(142,527,600),(128,523,690),(124,520,760),(140,511,825),(174,492,877)],49,56,.72,gv=(-.42,.06,.52))
tail('꼬리안',212,302,[(127,523,400),(144,523,500),(163,523,600),(170,524,680),(175,522,740),(184,514,790),(197,500,833)],35,43,.68,gv=(-.25,.38))
tail('꼬리뒤',302,378,[(116,542,400),(130,544,500),(141,547,600),(130,553,690),(123,554,755),(126,548,815),(143,535,864)],41,45,.70,gv=(-.36,.28))
tail('꼬리밖',18,78,[(102,546,400),(114,547,500),(124,556,590),(107,572,665),(90,584,730),(85,584,785),(99,574,840)],29,33,.68,gv=(-.05,))
# ---- 마무리: 면 방향·그늘·속면 덜기
V=np.concatenate(M.V);Q=np.concatenate(M.Q);K=np.concatenate(M.K);UV=np.concatenate(M.UV);SW=np.concatenate(M.SW);nm=np.array(M.names);isK=lambda f:np.array([bool(f(str(n))) for n in nm])[K]
for k,n_ in enumerate(nm):
    I=np.nonzero(K[Q[:,0]]==k)[0];q=Q[I];n=np.cross(V[q[:,2]]-V[q[:,0]],V[q[:,3]]-V[q[:,1]]);c=V[q].mean(1)
    if '_관' in n_:      # 닫힌 관은 줄마다 제 가운데에서 바깥
        w=10+1 if '고리' in n_ else NT;P=V[K==k].reshape(-1,w,3).mean(1);j=(q[:,0]-np.nonzero(K==k)[0][0])//w;o=c-P[j]
    elif n_.endswith('끝_턱'):o=np.tile([0,-1.,0],(len(q),1))
    elif '_턱' in n_:o=HO-c
    else:o=c-HO
    if (un(n)*un(o)).sum()<0:Q[I]=q[:,::-1]
key=np.round(V*2e5).astype(np.int64)
def vn(grp):
    _,iv=np.unique(np.c_[key,grp],axis=0,return_inverse=True);iv=iv.ravel();fn=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);N=np.zeros((iv.max()+1,3));[np.add.at(N,iv[Q[:,j]],fn) for j in range(4)];return un(N)[iv]
GK=np.array([list(nm).index(str(n).replace('옆띠뒤','옆띠앞')) for n in nm])[K];N=vn(GK);d=un(V-HO);e=.03;a=un(np.cross(d,[0,1.,.013]));b=np.cross(d,a)
def hn(h):f=lambda x:un(x)*h(un(x))[:,None];n=un(np.cross(f(d+a*e)-f(d-a*e),f(d+b*e)-f(d-b*e)));return n*np.sign((n*d).sum(1))[:,None]
pullK,bangK,bandK=isK(lambda n:n.startswith('당김')),isK(lambda n:n.startswith('앞') and '_' not in n),isK(lambda n:n.startswith('옆띠') and '_' not in n)
k=np.where(pullK,.45,np.where(bangK,.70*ss(250,120,PJ['front'](V)[:,1]),np.where(bandK,.35*ss(.9,1.2,V[:,1]),0)))[:,None]*ss(0,.6,(N*hn(HS)).sum(1))[:,None];N1=un(np.where((bangK)[:,None],hn(HF),hn(HS))*k+N*(1-k))
for q_,(rd_,wk) in enumerate(RD):
    for m,t in((1,'L'),(-1,'R')):I=np.nonzero(K==list(nm).index(('꼬리앞','꼬리안','꼬리뒤','꼬리밖')[q_]+'_관'+t))[0];w_=wk.ravel()[:,None]*.72;N1[I]=un(N1[I]*(1-w_)+rd_.reshape(-1,3)*[m,1,1]*w_)
y=N1[:,1];N1=un(np.stack([N1[:,0],np.where(y<-.05,-.05+(y+.05)*.45,y),N1[:,2]],1))      # 밑을 보는 면이 새까매지지 않게
T_=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);Hh,hq,_=hd.head(12);Va=np.concatenate([V,Hh]);Fa=np.concatenate([T_,hq[:,[0,1,2]]+len(V),hq[:,[0,2,3]]+len(V)]);AO=np.asarray(igl.ambient_occlusion(Va,Fa.astype(np.int64),V+N*.005,N,300)).ravel();E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)])
for _ in range(2):
    s_=np.zeros(len(V));c_=np.zeros(len(V));np.add.at(s_,E[:,0],AO[E[:,1]]);np.add.at(s_,E[:,1],AO[E[:,0]]);np.add.at(c_,E[:,0],1);np.add.at(c_,E[:,1],1);AO=.6*AO+.4*s_/np.maximum(c_,1)
for q_,(rd_,wk) in enumerate(RD):
    for t in'LR':I=np.nonzero(K==list(nm).index(('꼬리앞','꼬리안','꼬리뒤','꼬리밖')[q_]+'_관'+t))[0];o_=wk.ravel()>.5;AO[I[o_]]=np.minimum(AO[I[o_]],.62)      # 골이 까만 금이 되지 않게
I=isK(lambda n:n.startswith(('꼬리','고리')));t_=np.where(isK(lambda n:n.startswith('고리')),0,(UV[:,1]-.12)/.88);c_=.46+.54*ss(.10,.34,t_);AO[I]=np.minimum(AO[I],c_[I]);w_=(.8*(1-ss(.06,.26,t_))*I)[:,None];N1=un(np.where(w_*(N1[:,1:2]<0)>0,np.stack([N1[:,0],N1[:,1]*(1-w_[:,0]),N1[:,2]],1),N1))      # 묶음 자리 아래쪽에 그늘이 고여 구멍처럼 보이지 않게
z=dict(V=V,Q=Q,F=T_,N=N1,N0=N,UV=UV,AO=AO,A=np.concatenate(M.A),SW=SW,K=K,names=nm,layer=np.array(M.LY))
kq=K[Q[:,0]];must=np.array([str(n).startswith('밑머리') for n in nm])[kq]&((V[Q][:,:,1].min(1)>1.30)|(np.abs(V[Q][:,:,0]).max(1)<.09));must|=np.array([str(n).startswith(('옆띠','꼬리')) for n in nm])[kq]&(UV[Q][:,:,1].max(1)>.955);
tq=np.array([str(n).startswith(('꼬리','고리')) for n in nm])[kq]      # 모자를 쓰면 꼬리만 따로 내려간다: 머리와 꼬리를 서로 없는 것으로 보고 따로 덜어 낸다(함께 덜면 옮긴 뒤 구멍이 난다)
for g_ in(tq,~tq):must[g_]|=opt.cull({**z,'Q':Q[g_]},must=must[g_])['kept']
z=opt.cull(z,must=must);z.pop('kept')
tk=np.array(['_턱' in str(n) for n in nm])[z['K']];et=np.array([str(n).endswith('끝_턱') for n in nm])[z['K']];z['N'][et]=un(z['N'][et]*.45+un(z['V'][et]-HO)*.85)
o=1-.42*np.clip((z['AO']-.30)/.6,0,1);o=np.where(tk&~et,o*.80,o);o=np.where(np.array(['고리' in str(n) for n in nm])[z['K']],o*.92,o);o=np.where(np.array([str(n).startswith('밑머리') for n in nm])[z['K']],o*.85,o)
P=warp.inv(z['V']);print('되돌림 오차',np.abs(warp.fwd(P)-z['V']).max());print('게임 자리',z['V'].min(0).round(3),z['V'].max(0).round(3),'삼각형',len(z['F']),'점',len(P))
b_=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();J=json.load(open(SRC));h=dict(next(h for h in J['hairs'] if h['id']=='seethru'))
h.update(id='twin',name='트윈테일',ec=1,f=1,inn='',p=b_(np.round(P*16384).astype('<i2')),n=b_(np.round(z['N']*127).astype('i1')),i=b_(z['F'].astype('<u2')),uv=b_(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b_(np.uint8(np.clip(z['SW'],0,1)*255)),k=b_(z['K'].astype('u1')),ao=b_(np.uint8(np.clip(o,0,1)*250)),lk=[],tl=[int(np.nonzero(np.array(['고리' in str(n) for n in nm])[z['K']])[0].min()),int(np.nonzero(np.array(['꼬리' in str(n) for n in nm])[z['K']])[0].min())])      # tl: 묶음 링·꼬리가 시작하는 점 번호. 모자가 누르지 않고 통째로 옮긴다(34-hatfit.js)

J['hairs']=[x for x in J['hairs'] if x['id']!='twin']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
if os.environ.get('HOUT'):json.dump(h,open(os.environ['HOUT'],'w'))      # 머리 하나만(확인용)
