"""포니테일(pony)·반묶음 번(half) — 사용자가 준 5면 시안 두 장(2026-12-31). python3 pony.py <pony|half> [n1game.json] [나갈 파일]
 트윈테일(twin/twin.py)과 같은 짜임이다: 자리는 모두 시안 화소(ref.py가 게임 화면 900칸으로 옮긴 것)로 적고, 앞·옆(뒤·옆)을 함께 풀어 3D 자리를 얻는다. 좌표는 '게임에 나온 뒤' 자리이고 저장할 때 거꾸로 푼다.
 구조: 두피 바탕 → 당긴 머리(뒤 가운데 묶음점으로 모인다) → 앞머리 → 옆머리 → (반묶음) 긴 뒷머리 → 끈 → 꼬리/번. 두 머리는 앞머리·두상을 함께 쓴다"""
import sys,os,json,base64,cv2
D0=os.path.dirname(os.path.abspath(__file__));KD=sys.argv[1];HALF=KD=='half';SRC=sys.argv[2] if len(sys.argv)>2 else D0+'/../../../n1game.json';OUT=sys.argv[3] if len(sys.argv)>3 else SRC;os.environ['HSRC']=SRC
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
# 옆에서 본 두상: 시안 옆 그림의 겉선(꼬리는 빼고 손으로 딴 점)을 가운데 단면(x=0)에 그대로 맞춘다
_o=np.array([(112,100),(145,80),(185,62),(240,45),(300,36),(360,32),(420,32),(480,38),(540,50),(590,70),(630,90),(675,130),(712,184),(730,222),(740,270),(744,320),(742,370),(736,410),(722,455),(700,500),(670,540),(630,575),(590,598)],float)
_p=X3(450,_o[:,0],_o[:,1],'side')-HO;_th=np.degrees(np.arctan2(_p[:,1],_p[:,2]));_th=np.where(_th<-90,_th+360,_th);_rt=np.linalg.norm(_p,axis=1);_tg=np.arange(_th.min(),_th.max(),3.);_rt=g1(PC(_th,_rt)(_tg),1.2,mode='nearest');_d=np.stack([0*_tg,np.sin(np.radians(_tg)),np.cos(np.radians(_tg))],1);_fk=_rt/HS(_d);print('옆 단면 맞춤',[(int(x),round(float(y),3)) for x,y in zip(_tg[::5],_fk[::5])])
_t=np.degrees(np.arctan2(DD[...,1],DD[...,2]));_t=np.where(_t<-90,_t+360,_t);_w=np.exp(-(DD[...,0]/.62)**2)*ss(36,50,_t)*ss(224,204,_t);HS.T=HS.T*(1+(np.interp(_t,_tg,_fk)-1)*_w);HS=Hl(np.maximum(HS.T,RS+.015))
HS0=HS
# 앞머리: 옆 그림의 이마 앞 윤곽 + 앞 그림의 폭
_f=np.array([(46,222),(60,186),(80,146),(100,115),(120,96),(150,74),(200,51),(250,41),(300,38),(350,46),(400,62),(440,78),(520,100)],float);_p=X3(450,_f[:,1],_f[:,0],'side')      # (높이, 옆 가로)
_w=np.array([(50,60),(60,110),(78,170),(100,212),(150,258),(200,284),(250,297),(300,303),(350,304),(400,300),(450,292),(520,280)],float);_q=X3(450+_w[:,1],380,_w[:,0])
_y=np.linspace(_p[-1,1],_p[0,1]+.012,60);zf=PC(np.r_[_p[::-1,1],_p[0,1]+.03],np.r_[_p[::-1,2],_p[0,2]-.12])(_y);xw=PC(_q[::-1,1],_q[::-1,0],extrapolate=True)(_y)
class HB(Hull):pass
_h=Hull(_y,zf,np.full(60,.42),np.maximum(xw,.02),n=2.0);HF=Hl(np.maximum(np.where(aa<100,_h.T,RS+.05),RS+.022));HF.T=np.where((E_>62)|(aa>95),np.maximum(HF.T,HS.T-.004),HF.T);HF.T=G2(HF.T,(3,3),mode=('nearest','wrap'))
_a=np.radians(np.array([180,176,172,164,156,148,140,132,124,116,108,100,92.]));_l=np.array([360,364,368,371,371,368,356,344,332,320,309,303,300.])-2      # 시안 옆 그림에서 잰 이마·정수리 겉선(가운데 (400,330)). 앞머리 부피도 이 선을 그대로 따른다 — 낮으면 뿌리 앞이 눌려 꺼진다(2026-12-31 사용자)
_p=X3(450,400+_l*np.cos(_a),330-_l*np.sin(_a),'side')-HO;_ft=np.degrees(np.arctan2(_p[:,1],_p[:,2]));_fr=np.linalg.norm(_p,axis=1);_tt=np.degrees(np.arctan2(DD[...,1],DD[...,2]));_wy=np.exp(-(DD[...,0]/.5)**2)*(np.abs(_tt)<95)
for _T in(HF,HS):
    for _ in range(3):_fa=np.arange(_ft.min(),88,2.5);_d=np.stack([0*_fa,np.sin(np.radians(_fa)),np.cos(np.radians(_fa))],1);_T.T=_T.T*(1+(np.interp(_tt,_fa,PC(_ft,_fr)(_fa)/_T(_d))-1)*_wy*(ss(_ft.min()-3,_ft.min()+9,_tt) if _T is HF else ss(24,40,_tt)*ss(92,82,_tt)))
_k=ss(30,56,E_);HF.T=HF.T*(1-_k)+HS.T*_k      # 정수리 쪽은 앞머리·옆머리·당긴 머리가 모두 같은 면에 있다(머리띠 같은 턱이 안 생기게)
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
# ---- 묶음점(뒤 가운데)
TC=X3(450,675,133,'side')[0];TD=un(TC-HO);RG=.080;RHO=RG/float(HS(TD[None])[0]);S0=HO+TD*float(HS(TD[None])[0]);print('묶음점 높이차',float(np.linalg.norm(TC-HO)-np.linalg.norm(S0-HO)),'한 단위 화소',PXU);tx=un(np.cross(np.array([0,1.,0]),TD));ty=np.cross(TD,tx)
def pol(d):v=np.asarray(d,float);return np.arctan2(v@ty,v@tx)%(2*np.pi),np.arccos(np.clip(v@TD,-1,1))      # 묶음점에서 본 각도(90 앞 · 180 옆 · 270 아래), 거리
def unp(ps,ph):ps,ph=np.asarray(ps,float)[...,None],np.asarray(ph,float)[...,None];return TD*np.cos(ph)+(tx*np.cos(ps)+ty*np.sin(ps))*np.sin(ph)
def Sd(P,h=None):d=pick('side',P,h or HS);d[:,0]=np.abs(d[:,0]);return list(d)
Bk=lambda P,h=None:[np.array([abs(d[0]),d[1],d[2]]) for d in pick('back',P,h or HS)]
LOW=lambda d:R(d)+.006
FT=[dirv(np.array(0.),np.array(33.)),dirv(np.array(12.),np.array(34.)),dirv(np.array(25.),np.array(38.))]+list(pick('front',[(555,100),(612,124)],HS))
NAPE=Sd([(345,444),(372,446),(393,455),(408,474),(425,502),(431,510),(431,527),(426,551),(444,553),(442,573),(438,589),(456,590),(451,607),(462,609),(459,619)],LOW)+Bk([(330,640),(352,643),(376,646),(406,648),(432,649),(450,649)],LOW)
if HALF:LP=FT+Sd([(238,140),(250,185),(262,240),(278,310),(292,375),(306,420),(322,446)]);nS=len(LP)
else:
    LP=FT+Sd([(238,140),(250,185),(260,240),(275,310),(288,375),(302,415),(318,440)]);nS=len(LP)
    LP+=NAPE
LP=np.array(LP);LP[0,0]=0
if not HALF:LP[-1,0]=0
_a,_b=pol(LP);print('둘레 각도',np.degrees(_a).round(0).astype(int).tolist())
for i in range(1,len(_a)):_a[i]=max(_a[i],_a[i-1]+.004)
LP=unp(_a,_b);LQ=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LP,axis=0),axis=1))];loop=lambda x:un(np.stack([PC(LQ,LP[:,i])(x) for i in range(3)],-1))
WB=[(330,96),(345,190),(352,265),(352,352),(395,455),(431,508),(430,556)] if not HALF else [(312,88),(320,172),(334,275),(343,360)]      # 다발 경계(시안 옆 그림)
_wp=[float(np.interp(p,_a,LQ)) for p in pol(np.array(Sd(WB)))[0]];CB=[0.]+_wp+([float(LQ[-1]-(LQ[-1]-_wp[-1])*k) for k in(.50,)] if not HALF else [])+[LQ[-1]];print('다발 경계',np.round(CB,2))
# 다발은 곧장 가지 않고 아래로 휘어 돌아 올라간다: 가장 아래 선을 시안에서 읽어 모두가 조금씩 나눠 따른다
_e=np.array(Sd([(345,441),(400,440),(450,432),(500,420),(560,402),(620,372),(655,345),(684,300),(700,250),(706,212)]));_e[-3:,0]=[.21,.14,.075];_e=un(_e);_ep,_eh=pol(_e);_eo=np.argsort(_eh);_ta=np.clip((_eh[0]-_eh)/(_eh[0]-RHO),0,1);_ep=_ep-_ep[0];_c=np.linalg.lstsq(np.stack([_ta-_ta**3,_ta**2-_ta**3],1),_ep-_ep[_eo[0]]*_ta**3,rcond=None)[0];SAG=lambda t:_c[0]*(t-t**3)+_c[1]*(t**2-t**3)+_ep[_eo[0]]*t**3;print('휘는 각도',np.degrees(SAG(np.linspace(0,1,8))).round(0).tolist())
PF0=pick('front',[(450,72)],HF)[0];EPF=float(azel(PF0)[1]);print('앞머리 뿌리 높이각',round(EPF,1))
def slick(nr=25,nc0=11):
    for j in range(len(CB)-1):
        t=np.linspace(0,1,nr)**1.25;nc=nc0;s=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.55+np.linspace(0,1,nc)*.45;hj=CB[j+1]>LQ[nS-1]+.02 and not HALF
        if hj:      # 시안 테두리의 꺾이는 점마다 줄을 세운다
            v_=LQ[(LQ>CB[j]+1e-6)&(LQ<CB[j+1]-1e-6)];v_=np.r_[CB[j],v_,CB[j+1]];s=np.concatenate([np.linspace(a,b,1+max(1,int(np.ceil((b-a)/.05))))[:-1] for a,b in zip(v_[:-1],v_[1:])]+[[v_[-1]]]);s=(s-CB[j])/(CB[j+1]-CB[j]);nc=len(s)
        x=2*s-1;l=CB[j]+(CB[j+1]-CB[j])*s
        if j==0:x=s*1.
        if j==len(CB)-2 and not HALF:x=s-1.      # 가운데에 걸친 다발은 반쪽씩
        ps,pb=pol(loop(l));hm=ss(LQ[nS-1]-.01,LQ[nS-1]+.03,l)*(not HALF);T=t[:,None];ph=pb[None]+(RHO*.80-pb[None])*T;ta=np.clip((pb[None]-ph)/(pb[None]-RHO),0,1);w0=np.clip(np.sin(ps-np.pi/2),0,1);w0=w0*(1 if not HALF else 1/max(float(np.sin(pol(LP[-1:])[0][0]-np.pi/2)),.3))
        pp=ps[None]+(SAG(ta)*w0[None]*ss(-.35,1,l/LQ[-1])[None] if HALF else .26*np.sin(np.pi*ta**.85)*w0[None]);d=unp(pp,ph);d[...,0]=np.maximum(d[...,0],0)
        if j==0:d[:,0,0]=0
        if j==len(CB)-2 and not HALF:d[:,-1,0]=0
        d=un(d);w=np.linalg.norm(np.diff(d,axis=1),axis=2).sum(1)*.41*(2 if (j==0 or (j==len(CB)-2 and not HALF)) else 1);a0=ss(.02,.45,T)*(1-hm)[None]+ss(-.1,.3,T)*hm[None];am=np.clip(w/.13,0,1)[:,None]*a0;a1=np.clip(ph/.75,.12,1)*a0
        c=1-np.abs(x)[None]**2.2;cr=1-.85*ss(26,50,azel(d)[1])*ss(RHO*1.6,RHO*3,np.linalg.norm(d-TD,axis=2));r=HS(d)+cr*am*(.015 if HALF else .0095-.003*hm[None])*c-cr*(.009 if HALF else .006)*a1-.0016*am*sum(np.exp(-((x-k)/.12)**2) for k in(-.34,.34))[None]
        if HALF:r=r+.016*(.35+.65*cr)*ss(0,.55,l/LQ[-1])[None]*ss(1,.80,ta)*ss(.06,.30,T)      # 반묶음은 긴 뒷머리 위에 얹힌다
        r=r-.016*(1-hm)[None]*ss(EPF-4,EPF-9,azel(d)[1])*ss(.45,.30,np.abs(d[...,0]))*(d[...,2]>0)      # 앞머리 뿌리 밑으로 들어간다
        nr_=np.linalg.norm(d-TD,axis=2);r=r+.005*np.exp(-((nr_-RHO*1.35)/.09)**2)-.026*ss(RHO*1.06,RHO*.82,nr_)
        sd=PJ['side'](HO+d*r[...,None]);bz_=np.interp(sd[...,1],HZ[:,2],HZ[:,1]);bz_=bz_ if HALF else np.maximum(bz_,np.interp(sd[...,1],HZ2[:,2],HZ2[:,1],left=0));r=r-(.022 if HALF else .022+.018*ss(330,400,sd[...,1]))*ss(6,-16,sd[...,0]-bz_)*ss(500,470,sd[...,1])*ss(50,38,azel(d)[1])      # 옆머리에 가려지는 자리는 낮춘다
        if hj:e_=(ph[0][None]-ph);r=r-hm[None]*np.maximum(r-R(d)-.015,0)*ss(.34,.04,e_);k=hm[None]*(1-np.sqrt(np.clip(1-(1-np.clip(e_/.035,0,1))**2,0,1)));r=r-(r-R(d)-.005)*k
        P=HO+d*np.maximum(r,R(d)+.005)[...,None];sx=(x+1)/2;uv=np.stack([.5+(sx-.5)[None]*(.10+.80*np.minimum(1,am*1.3)),np.broadcast_to(.20+.55*T,ph.shape)],-1);both(P,uv,one(nr,nc),'당김%02d'%j,0*one(nr,nc),1)
        if HALF and j==len(CB)-2:      # 맨 아래 다발의 밑 가장자리: 뒷머리로 둥글게 내려앉는 턱
            ee,de=P[:,-1],d[:,-1];tg=un(np.gradient(ee,axis=0));ou=un(np.cross(tg,de));ou=ou*np.sign((ou*(P[:,-1]-P[:,-3])).sum(1))[:,None];re=np.linalg.norm(ee-HO,axis=1);W_=[]
            for a in np.linspace(0,1,6):an=a*np.pi/2;W_.append(HO+un(ee+ou*(.016*np.sin(an)-.004*a)-HO)*(re-(re-HS(de)+.012)*(1-np.cos(an)))[:,None])
            Pw=np.stack(W_,1);both(Pw,np.stack([np.broadcast_to(np.linspace(.90,.97,6),Pw.shape[:2]),np.broadcast_to(.20+.55*T,Pw.shape[:2])],-1),one(*Pw.shape[:2]),'당김%02d밑'%j,0*one(*Pw.shape[:2]),1)
# 옆머리의 앞(HA)·뒤(HZ) 가장자리: (앞 그림 가로, 옆 그림 가로, 높이)
if HALF:
    HA=np.array([(452,192,71),(490,191,75),(530,190,87),(588,189,118),(640,188,170),(672,190,230),(690,198,290),(698,207,350),(696,215,410),(690,219,460),(687,220,510),(679,219,560),(664,220,610),(640,226,663)],float)
    HZ=np.array([(454,197,69),(505,226,67),(560,258,74),(612,285,92),(660,306,124),(708,322,180),(740,332,250),(754,340,320),(757,345,385),(747,348,440),(739,347,500),(724,335,555),(706,314,606),(672,284,650),(655,272,663)],float)
else:
    HA=np.array([(452,192,71),(500,193,76),(560,197,90),(620,207,122),(668,221,168),(697,230,220),(709,233,290),(708,239,360),(702,243,415),(695,246,471)],float)
    HZ=np.array([(454,197,69),(505,230,65),(562,268,70),(616,300,87),(666,326,122),(712,347,180),(742,352,250),(753,349,315),(750,336,378),(733,302,436),(697,248,473)],float)
    HA2=np.array([(716,270,300),(712,270,360),(704,271,410),(696,272,460),(689,276,515),(677,277,565),(664,273,612),(650,267,656)],float)
    HZ2=np.array([(740,322,300),(747,339,360),(745,347,420),(737,346,470),(724,341,520),(708,329,570),(686,305,617),(652,268,657)],float)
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
    v=PJ['front'](HO+d*HF(d)[...,None])[...,1];rt=.003*ss(.06,0,T);ev=ss(e0,e1,v);fl=ss(.45,.95,T)*cut;q_=np.sqrt(np.clip(1-np.abs(x)[None]**7,0,1));c=1-np.abs(x)[None]**3.2
    tk=(th*np.clip(w/.040,.16,1)*(1-.45*ss(.60,1,t)))[:,None]*ss(.10,.55,T)*np.minimum(1,ev*1.6)+.0050;B_=bg*np.clip(w/.07,.25,1)[:,None]*ev*(1-.45*fl)
    sd=PJ['side'](HO+np.abs(d)*np.sign(d*[0,1,1]+[1,0,0])*HF(d)[...,None]);rt=rt+.024*ss(270,170,v)*(ss(6,32,sd[...,0]-np.interp(sd[...,1],HA[:,2],HA[:,1])) if HALF else ss(24,52,sd[...,0]-np.interp(sd[...,1],HA[:,2],HA[:,1])));ug=ss(95,190,v);r=HF(d)-rt+off*ev-B_*.75+.0032*ug*(c-1)*np.clip(w/.05,.3,1)[:,None]*(1-ev);ro=r+B_*c-.40*tk*(1-q_);ro=ro+.0085*ev*np.clip(w/.05,.1,1)[:,None]*saw(x,gv,up)[None];ro=np.maximum(ro,R(d)+.010);ri=np.maximum(ro-tk*q_*.98,R(d)+.004);ro=np.maximum(ro,ri+.0004*q_)
    uv=np.stack([.5+(s-.5)[None]*(.12+.88*np.maximum(ev,.5*ug)),np.broadcast_to(T,ro.shape)],-1);sw=ss(.45,1,T)**1.4*one(1,nc)*.8
    M.grid(HO+d*ro[...,None],uv,one(*ro.shape),name,sw,3);i0=int(np.searchsorted(t,.16));M.grid((HO+d*ri[...,None])[i0:],np.stack([.5+(uv[...,0]-.5)*.8,uv[...,1]],-1)[i0:],np.full(ro.shape,.85)[i0:],name+'_턱',sw[i0:],3)      # 뿌리 쪽 속면은 없다(겉으로 검게 비친다)
    o,i=(HO+d[-1]*z_[-1][:,None] for z_ in(ro,ri));M.grid(np.stack([o,o*.5+i*.5,i]),np.stack([np.tile(.5+(s-.5)*.6,(3,1)),one(3,nc)],-1),one(3,nc),name+'끝_턱',one(3,nc)*.8,3)
def curve_t(P,t):l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=np.linspace(0,1,240);q=un(PC(l/l[-1],P,axis=0)(f));q=np.concatenate([q[:1],g1(q,4,axis=0,mode='nearest')[1:-1],q[-1:]]);return un(np.stack([np.interp(t,f,q[:,i]) for i in range(3)],1))
# 앞머리 열 가닥: 갈라진 틈(뿌리→틈 끝)과 가닥 끝을 시안 앞 그림에서 그대로 읽었다. 좌우가 조금 다르다
G=dict(a=[(431,100),(418,130),(404,200),(393,280),(394,357)],b=[(457,100),(462,130),(475,200),(486,262),(490,320)],c=[(414,100),(390,130),(367,196),(347,245),(336,275)],d=[(471,100),(486,130),(516,196),(532,250),(535,287)],e=[(355,130),(306,215),(279,285),(268,343)],f=[(537,130),(570,205),(590,275),(596,338)],g=[(318,128),(258,205),(230,290),(224,411)],h=[(575,130),(622,205),(643,290),(645,382)],i=[(612,130),(664,205),(685,290),(680,410)],L=[(252,130),(212,205),(184,290),(178,370)],R=[(648,130),(688,205),(716,290),(722,370)])
if not HALF:G.update(L=[(234,130),(192,205),(166,290),(162,370)],R=[(666,130),(708,205),(734,290),(738,370)])      # 바깥 가닥은 옆머리 앞 가장자리 밑으로 넉넉히 들어간다(끝선이 겹치면 톱니가 진다)
def lk(n,A,B,ra,rb,tip,off,**k):      # A·B 틈 이름, ra·rb 틈에서 끝까지의 가장자리
    bang('앞'+n,(G[A],[*ra,(tip[0]-2.5,tip[1])]),(G[B],[*rb,(tip[0]+2.5,tip[1])]),off,**{**dict(th=.022,e0=195,e1=320),**k})
lk('왼넷','L','g',[(181,410)],[(216,428)],(205,446),-.012,th=.018,cut=.4);lk('오넷','i','R',[(686,428)],[(716,415)],(696,446),-.012,th=.018,cut=.4)
lk('왼셋','g','e',[(229,421)],[(262,366),(249,398)],(234,429),-.007,gv=(-.1,),up=-1);lk('오셋','h','i',[(653,402)],[(677,418)],(671,428),-.008)
lk('왼둘','e','c',[(271,372),(277,392)],[(318,316),(303,350),(293,385)],(285,406),-.004,gv=(.1,),up=-1);lk('오둘','f','h',[(604,358),(616,382)],[(643,396)],(632,415),-.005,gv=(.1,))
lk('왼하나','c','a',[(343,308),(358,346),(376,382)],[(397,376)],(394,401),-.001,gv=(-.2,),up=-1);lk('오하나','d','f',[(546,316),(563,350),(580,380)],[(595,370)],(591,396),-.002,gv=(.15,))
lk('오영','b','d',[(497,346),(512,378)],[(539,330),(541,370)],(537,406),.001,gv=(.2,))
lk('가운데','a','b',[(414,383),(445,405)],[(488,366),(484,400)],(475,422),.005,nc=17)
# ---- 옆머리. 앞·뒤 가장자리(앞 그림 가로, 옆 그림 가로, 높이)와 가닥마다 (왼 자리, 오른 자리, 끝 자리, 길이)
def strand(nm,HA,HZ,seg,ts=1.,q0=.42,nr=36,nc=11,up=True,low=0.,op=.45,bu0=.016):
    cu=lambda L:(lambda P:PC(np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]/np.linalg.norm(np.diff(P,axis=0),axis=1).sum(),P,axis=0))(X3(*L.T));a,b=cu(HA),cu(HZ);f0=np.linspace(0,1,200)
    A_,B_=[g1(c(f0),3,axis=0,mode='nearest') for c in(a,b)];A_[-1],B_[-1]=a(1.),b(1.)
    for n,(s0,s1,tp,L_) in enumerate(seg):
        t=np.linspace(0,1,nr);t=np.where(t>.75,.75+.25*(1-(1-(t-.75)/.25)**1.4),t);t=t*L_;A,B=[np.stack([np.interp(t,f0,c[:,i]) for i in range(3)],1) for c in(A_,B_)];da,db=A-HO,B-HO;ra,rb=np.linalg.norm(da,axis=1),np.linalg.norm(db,axis=1);vv=PJ['front']((A+B)/2)[:,1]
        t0=ts if len(seg)>1 else .45;f=np.clip((t-t0)/(L_-t0),0,1);z=(1-np.cos(np.linspace(0,np.pi,nc)))/2;x=2*z-1;lo=s0+(tp-s0)*f**1.5;hi=s1+(tp-s1)*f**(1.5 if len(seg)>1 else 2.3);lo=lo-(.022*(1-f) if n>0 else 0);s=lo[:,None]*(1-z)+hi[:,None]*z      # 갈라지기 전에는 이웃 밑으로 살짝 겹친다(줄 수가 달라 실틈이 난다)
        d=un(un(da)[:,None]*(1-s)[...,None]+un(db)[:,None]*s[...,None]);r=ra[:,None]*(1-s)+rb[:,None]*s;T=(t/L_)[:,None];w=np.linalg.norm(np.diff(HO+d*r[...,None],axis=1),axis=2).sum(1)[:,None];gq=(ss(ts-q0,ts,t) if len(seg)>1 else 0*t)[:,None];c=1-np.abs(2*s-1)**2.4;cx=1-np.abs(x)[None]**2.2;e_=azel(d)[1]
        wa=np.linalg.norm(A-B,axis=1)[:,None];bu=bu0*(ss(.24,.58,T) if up else ss(.02,.25,T))*np.clip(wa/.12,.2,1);tw=(1-gq)+gq*np.clip(w/.06,0,1)
        if up:e2=ss(-14,22,e_);hh=HS0(d)+.0025+.028*ss(46,18,e_);hh=hh+(smax(HF(d)+.0015,hh,.004)-hh)*ss(.95,.25,s);r=np.maximum(r+.006*ss(-40,-5,e_),R(d)+.014);r=r*(1-e2)+hh*e2
        else:e2=0*r;r=np.maximum(r-low*ss(.30,.0,T),R(d)+.010)
        ro=r+tw*bu*(c*(1-gq)+cx*gq)-.010*np.abs(2*s-1)**6*(1-gq)*(1-e2*np.where(s>.5,1,.9*ss(0,40,e_)))-.010*tw*gq*np.abs(x)[None]**5
        if up:ro=ro-(np.maximum(ro-HS0(d)+.004,0)*(s>.5)*np.abs(2*s-1)**12)*e2*(1-gq);ro=ro-.004*e2*(s>.5)*np.abs(2*s-1)**6
        th=(.028*ss(.05,.4,T)*(1-op*ss(.70,1,T))+.002)*np.clip(w/.07,.10,1);ro=ro-(.0012*(z<.12)[None]*(1-gq) if n>0 else 0);ri=ro-th*np.sqrt(np.clip(1-np.abs(x)[None]**2.6,0,1))-(.004*(1-gq) if len(seg)>1 else 0);ri=np.maximum(ri,R(d)+.004);ro=np.maximum(ro,ri+.0004);d=d.copy();d[...,0]=np.maximum(d[...,0]*(ss(-.001,.03,T) if up else 1),0);d=un(d)
        uv=np.stack([.5+((s-.5)*(1-gq)*.9+x[None]*.47*gq),np.broadcast_to(.10+.90*T,s.shape)],-1);sw=ss(.42,1,T)**1.4*one(1,nc);both(HO+d*ro[...,None],uv,one(*s.shape),nm+str(n),sw,4);i0=int(np.searchsorted(t,.16)) if up else 0;both((HO+d*ri[...,None])[i0:],np.stack([.5+(uv[...,0]-.5)*.8,uv[...,1]],-1)[i0:],np.full(s.shape,.85)[i0:],nm+str(n)+'_턱',sw[i0:],4)
if HALF:
    strand('옆띠',HA,HZ,[(0.,.28,.0,.905),(.28,.74,.20,1.),(.74,1.,.80,.985)],ts=.82,q0=.22)
else:
    strand('옆밑',HA2,HZ2,[(0.,1.,.5,1.)],up=False,low=.012);strand('옆띠',HA,HZ,[(0.,1.,.0,1.)])
slick()
# ---- 반묶음의 긴 뒷머리: 가닥 경계를 뒤 그림에서, 깊이를 옆 그림의 앞·뒤 겉선에서 읽는다. 어느 높이든 단면은 앞 가장자리에서 뒤 가운데까지 둥근 한 겹
def rear(nr=40,nc=11):
    tb=lambda L:(lambda q:PC(q[:,1],q[:,0],extrapolate=True))(np.array(L,float))
    FU=tb([(372,200),(374,400),(384,440),(398,480),(410,530),(425,570),(443,612),(470,670),(497,725),(513,775),(516,820),(514,860),(505,895),(498,960)]);BU=tb([(712,196),(728,250),(742,310),(748,370),(747,430),(743,500),(743,560),(750,620),(766,680),(781,740),(786,790),(776,850),(750,890),(712,922),(690,960)]);WU=tb([(240,190),(272,250),(300,320),(310,380),(308,430),(302,480),(299,540),(304,600),(323,670),(348,740),(354,800),(345,850),(325,888),(300,960)])
    E=[[(450,188),(450,300),(450,500),(450,700),(450,850)],[(388,182),(376,240),(373,330),(376,450),(378,550),(372,650),(362,740),(362,800),(369,845),(375,864)],[(326,236),(306,300),(297,370),(298,450),(302,550),(295,650),(278,740),(274,800),(281,845),(288,864)],[(262,292),(248,350),(241,420),(241,480),(243,550),(235,640),(212,740),(206,800),(213,842),(222,862)],[(212,336),(198,390),(190,440),(189,500),(188,570),(172,660),(152,715),(143,745)],[(170,372),(162,430),(162,480),(163,540),(155,600),(130,670),(103,740),(97,800),(110,850),(133,876)]]
    TPS=[(450,941),(391,934),(305,929),(242,916),(156,889)]
    def sf(fi,v):      # 뒤 그림 자리 → 3D와 바깥 방향
        p=2.25;f=np.cos(fi)**(2/p);g=np.sin(fi)**(2/p);ub=450-f*WU(v);F,B=FU(v),BU(v);P=X3((900-ub).ravel(),(F+(B-F)*g).ravel(),v.ravel(),'side').reshape(ub.shape+(3,));n=un(np.stack([f**(p-1)/WU(v)*300,0*f,-(g**(p-1))/(B-F)*300],-1))
        d=un(P-HO);h=HO+d*(HS(d)-.007)[...,None];k=ss(590,330,v)[...,None];return P*(1-k)+h*k,un(n*(1-k)+d*k)
    for j,tp in enumerate(TPS):
        nc=11 if j<4 else 13
        cv=[]
        for L,sg in((E[j],1),(E[j+1],-1)):
            L=np.array(L+[] if not(j==0 and sg==1) else L,float);nt=len(L);q=np.vstack([L,[tp[0]+(4 if sg==1 else -4)*(j>0),tp[1]]]) if not(j==0 and sg==1) else np.vstack([L,[450,tp[1]]])
            if j==4 and sg==1:q=np.vstack([L,[(127,800),(135,850)],[tp[0]+2,tp[1]]])
            if j==4 and sg==1:q[:len(L)-1,0]+=5      # 이웃과 살짝 겹쳐 실틈이 없게
            l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];cv.append((q,l,PC(q[:,1],q[:,0])))
        t=np.linspace(0,1,nr);t=np.where(t>.72,.72+.28*(1-(1-(t-.72)/.28)**1.35),t);va,vb=[c[0][0,1]+(c[0][-1,1]-c[0][0,1])*t for c in cv];ua,ub=cv[0][2](va),cv[1][2](vb);z=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.6+np.linspace(0,1,nc)*.4;x=2*z-1
        if j==0:x=z*1.      # 가운데는 반쪽
        gv=((-.5,),(.25,),(-.2,),(.3,),())[j] if j else ();fa,fb=[np.arccos(np.clip((450-u)/WU(v),0,1)**(2.25/2)) for u,v in((ua,va),(ub,vb))];fb=fb*(0 if j==4 else 1);fa=fa*(1-ss(800,889,va)) if j==4 else fa;U=fa[:,None]*(1-z)+fb[:,None]*z;VV=va[:,None]*(1-z)+vb[:,None]*z;P,n=sf(np.clip(U,1e-4,np.pi/2-1e-4*(j>0)),VV);w=np.abs(ua-ub)[:,None]*(2 if j==0 else 1)/PXU;T=t[:,None];k=ss(.10,.45,T);am=np.clip(w/.10,.05,1);bu=k*am*(.020*(1-np.abs(x)[None]**2.4)-.013+.004*(saw(x,gv)[None] if gv else 0)*(1-np.abs(x)[None]**8))
        if j==0:bu=bu-k*am*.004*np.exp(-((x-.45)/.10)**2)[None]
        Po=P+n*bu[...,None];th=(.034*ss(.25,.55,T)+.004)*np.clip(w/.09,.10,1)*(1-.5*ss(.75,1,T));Pi=Po-n*(th*np.sqrt(np.clip(1-np.abs(x)[None]**3,0,1))+.0003)[...,None]
        uv=np.stack([.5+.47*x[None]*np.clip(k*1.4,.1,1),np.broadcast_to(.10+.90*T,U.shape)],-1);sw=ss(.35,1,T)**1.3*one(1,nc);both(Po,uv,one(*U.shape),'뒷%d'%j,sw,2);both(Pi,np.stack([.5+(uv[...,0]-.5)*.8,uv[...,1]],-1),np.full(U.shape,.85),'뒷%d_턱'%j,sw,2)
def nape_(nr=16):
    """반묶음 뒷머리 안쪽: 포니테일과 같은 귀 뒤·목덜미 헤어라인. 살에 붙은 한 장이고 위는 긴 머리 밑으로 들어간다"""
    L=np.array(Sd([(300,438),(322,443)],LOW)+NAPE);L[-1,0]=0;a,b=pol(L)
    for i in range(1,len(a)):a[i]=max(a[i],a[i-1]+.004)
    L=unp(a,b);q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];s_=np.concatenate([np.linspace(x,y,1+max(1,int(np.ceil((y-x)/.028))))[:-1] for x,y in zip(q[:-1],q[1:])]+[[q[-1]]]);B=un(np.stack([np.interp(s_,q,L[:,i]) for i in range(3)],-1));ps,pb=pol(B);T=np.linspace(0,1,nr)[:,None]**1.3
    ph=pb[None]-T*np.minimum(.80,pb*.62)[None];d=unp(np.broadcast_to(ps[None],ph.shape),ph);d[...,0]=np.maximum(d[...,0],0);d[:,-1,0]=0;d=un(d);e=np.clip((pb[None]-ph)/.045,0,1);gr=.0022*sum(np.exp(-((np.degrees(ps)-g)/2.6)**2) for g in(217,229,240,252,262))[None]*ss(0,.25,T)
    r=np.minimum(R(d)+.004+.014*np.sqrt(np.clip(1-(1-e)**2,0,1))-gr,np.maximum(HS(d)-.018,R(d)+.004));both(HO+d*r[...,None],np.stack([np.broadcast_to(.5+.40*np.sin(np.radians(ps*180/np.pi*15))[None],ph.shape),np.broadcast_to(.75-.45*T,ph.shape)],-1),one(*ph.shape),'뒷밑',0*ph,1)
if HALF:rear();nape_()
# ---- 끈과 꼬리·번. 모자를 쓰면 여기부터 통째로 옮긴다(tl)
RD=[];WID={}
P2=lambda u,v:X3(450,u,v,'side')      # 가운데 면의 자리
def ring_():
    ax=un(P2(712,180)[0]-P2(637,85)[0]);nz=np.array([0,-ax[2],ax[1]]);nz=nz*np.sign(nz@TD);c=P2(675.5,132)[0]+nz*.006;u=np.linspace(0,2*np.pi,45);v=np.linspace(0,2*np.pi,13);sq=lambda c:np.sign(c)*np.abs(c)**.8;X=np.array([1.,0,0]);o=ax*np.cos(u)[:,None]*(.099 if HALF else .0835)+X*np.sin(u)[:,None]*(.088 if HALF else .083);od=un(o);WID['고리_관']=13
    P=c+o[:,None]+od[:,None]*(.0145*sq(np.cos(v)))[None,:,None]+nz*(.0165*sq(np.sin(v)))[None,:,None];M.grid(P,np.stack([np.broadcast_to(.5+.30*np.sin(v)[None],P.shape[:2]),np.full(P.shape[:2],.55)],-1),one(*P.shape[:2]),'고리_관',0*one(*P.shape[:2]),5);return c,nz,ax
RC,RN,RA=ring_()
def frm(c):      # 꼬리는 가운데 면에서 휜다: b = 휘는 바깥쪽, n = 옆
    tg=np.gradient(c,axis=0);tg[:,0]*=0;tg=un(tg);return np.stack([0*tg[:,0],-tg[:,2],tg[:,1]],1),np.tile([1.,0,0],(len(c),1))
def line(L,n=300):
    P=np.concatenate([[RC-RN*.05,RC,RC+RN*.022],X3(450+np.array(L,float)[:,0],np.array(L,float)[:,1],np.array(L,float)[:,2],'side')]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];c=PC(l/l[-1],P,axis=0)(np.linspace(0,1,n));return np.concatenate([c[:1],g1(c,5,axis=0,mode='nearest')[1:-1],c[-1:]])
def tail(name,a0,a1,L,rx,rz,tp,nr=52,no=15,ni=4,sp=(.52,.74),gv=()):
    """한 다발의 단면을 각도 a0~a1(0=바깥 등쪽 90=옆 180=안쪽)로 잘라 낸 조각. 위에서는 이웃과 골을 맞대고 아래에서는 제 길을 따라 갈라진다(트윈테일과 같은 식)"""
    WID[name+'_관']=no+ni+1;t=np.linspace(0,1,nr);t=np.where(t>.75,.75+.25*(1-(1-(t-.75)/.25)**1.5),t);at_=lambda c:np.stack([np.interp(t,np.linspace(0,1,len(c)),c[:,i]) for i in range(3)],1);w=ss(*sp,t)[:,None];C=at_(BC);D=at_(line(UPP+L));b,n=frm(C);b2,n2=frm(D);v_=PJ['side'](C);RZ=np.interp(t,TT,HT)/PXU;RX=np.interp(t,TT,HW)/PXU
    x=cols(no,gv);am=np.radians((a0+a1)/2);ha=np.radians((a1-a0)/2);ph=np.r_[am+ha*x,np.linspace(am+ha,am-ha,ni+2)[1:-1]];ou=np.r_[np.ones(no,bool),np.zeros(ni,bool)];q=ss(.06,.26,t)[:,None];hw=min(ha,1.1);bul=1+q*(.12*hw*(1-np.abs(x)**2.2)-.060)[None];bul=bul+(.13*ss(.04,.18,t))[:,None]*(saw(x,gv)*(1-np.abs(x)**8))[None];rr=np.concatenate([bul,np.repeat(1-.060*q-.45*np.sin(np.pi*np.linspace(0,1,ni+2)[1:-1])[None]**.5*(.25+.75*q),1,1)],1)
    A=C[:,None]+b[:,None]*(np.cos(ph)[None]*rr*RZ[:,None])[...,None]+n[:,None]*(np.sin(ph)[None]*rr*RX[:,None])[...,None]
    pe=np.r_[am+np.radians(105)*x,am+np.radians(105)+np.linspace(0,np.radians(150),ni+2)[1:-1]];k=np.sqrt(np.clip(1-np.clip((t-tp)/(1-tp),0,1)**1.7,0,1))*(1-.25*ss(tp,1,t));k=np.maximum(k,.002);gb=np.r_[1+.20*saw(x,gv)*(1-np.abs(x)**6),np.ones(ni)];B=D[:,None]+(b2[:,None]*(np.cos(pe)*rz*gb)[None,:,None]+n2[:,None]*(np.sin(pe)*rx*gb)[None,:,None])*k[:,None,None]/PXU
    P=A*(1-w[...,None])+B*w[...,None];P=np.concatenate([P,P[:,:1]],1);T=t[:,None]*one(1,P.shape[1]);uu=np.r_[.5+.46*x,np.linspace(.96,.04,ni+2)[1:-1],.04];M.grid(P,np.stack([np.broadcast_to(uu[None],T.shape),.12+.88*T],-1),one(*T.shape),name+'_관',ss(.15,1,T)**1.25,6)
    rd_=un(b[:,None]*np.cos(ph)[None,:,None]/RZ[:,None,None]+n[:,None]*np.sin(ph)[None,:,None]/RX[:,None,None]);rd_=np.concatenate([rd_,rd_[:,:1]],1);RD.append((name+'_관',rd_,np.concatenate([(1-w)*ou[None]*1.,np.zeros((nr,1))],1)))
def bun(na=48):
    """번: 옆으로 누운 축에 감은 고리. 가운데 굵은 가닥, 양옆 가는 가닥, 옆면에는 말려 들어간 소용돌이"""
    C=P2(743,104)[0];pr=np.array([(0,89),(13,88.5),(25,87),(34,83.5),(40,79),(43.5,75),(47,75),(53,77),(60,76.5),(67,73),(72,67),(75,60),(77,55),(80,54),(85,53),(91,49.5),(95.5,44),(97.5,37),(96,31),(91.5,27),(87,24),(86,21),(89,15.5),(90.5,10),(91,5),(91,0)],float);pr=np.vstack([pr[:0:-1]*[-1,1],pr]);th=np.linspace(0,2*np.pi,na+1);u0=np.arctan2(-RN[1],-RN[2]);a=u0+th;WID['꼬리번_관']=na+1
    q=ss(72,40,pr[:,1])[:,None]*(np.abs(pr[:,[0]])>60);sw_=th/(2*np.pi);sw_=sw_-ss(.80,1.,sw_);sp=1+q*(.75*sw_-.25)[None];rho=pr[:,[1]]*sp;xx=np.repeat(pr[:,[0]],na+1,1)*(1-.05*q*sw_[None]);P=C+np.stack([xx,rho*np.sin(a)[None],rho*np.cos(a)[None]*1.0],-1)/PXU
    e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))];M.grid(P,np.stack([np.broadcast_to((.5+.46*np.interp(np.abs(pr[:,0]),[0,43.5,44,76,77,97],[0,1,-1,1,-1,.6]))[:,None],P.shape[:2]),np.full(P.shape[:2],.5)],-1),one(*P.shape[:2]),'꼬리번_관',0*one(*P.shape[:2]),6)
    v=np.linspace(0,2*np.pi,37);WID['꼬리목_관']=37;k=np.linspace(0,1,7);R_=np.interp(k,[0,.5,1],[.076,.080,.072]);cc=RC-RN*.02+(C-RC)*(k*.72)[:,None]+RN*0;P=cc[:,None]+(RA*np.cos(v)[:,None]+np.array([1.,0,0])*np.sin(v)[:,None])[None]*(R_[:,None]*(1+.03*np.cos(v*7)[None]))[...,None]
    M.grid(P,np.stack([np.broadcast_to(.5+.45*np.sin(v*3.5)[None],P.shape[:2]),np.full(P.shape[:2],.4)],-1),one(*P.shape[:2]),'꼬리목_관',0*one(*P.shape[:2]),6)
if HALF:bun()
else:
    UPP=[(0,722,95),(0,762,103),(0,800,140),(0,824,200),(0,829,270),(0,823,350)]      # 다 함께 가는 길(시안 옆 그림의 위아래 겉선 가운데)
    BC=line(UPP+[(0,814,420),(0,811,500),(0,822,580),(0,832,650),(0,822,715),(0,800,790)]);_s=PJ['side'](BC);_i=lambda u,v:int(np.argmin((_s[:,0]-u)**2+(_s[:,1]-v)**2));K_=[(675,132,54,58),(705,103,56,66),(735,95,66,78),(765,103,75,90),(800,140,77,99),(824,200,75,101),(829,270,72,99),(823,350,70,95),(814,420,71,93),(811,500,84,108),(822,580,98,130),(832,650,95,142),(822,715,80,130)]
    TT=np.array([_i(a,b)/299 for a,b,_,_ in K_]);HT=np.array([k[2] for k in K_],float);HW=np.array([k[3] for k in K_],float);print('꼬리 자리',TT.round(2))
    tail('꼬리등',-38,38,[(0,850,430),(0,856,500),(-2,868,580),(-4,874,650),(-6,862,710),(-8,838,755),(-10,800,803)],62,46,.70,gv=(-.35,.40))
    tail('꼬리옆L',38,92,[(52,828,430),(66,832,500),(82,842,580),(86,846,650),(72,836,705),(52,815,745),(30,772,790)],42,48,.70,gv=(.15,));tail('꼬리옆R',-92,-38,[(-52,828,430),(-66,832,500),(-84,842,580),(-90,846,650),(-80,834,700),(-62,812,735),(-40,778,772)],42,48,.70,gv=(-.15,))
    tail('꼬리안L',92,180,[(48,778,430),(74,768,500),(104,768,580),(116,774,640),(110,772,685),(98,758,715),(86,740,742)],34,42,.68,gv=(-.2,.4));tail('꼬리안R',-180,-92,[(-48,778,430),(-74,768,500),(-102,768,580),(-112,774,640),(-104,772,680),(-94,760,708),(-84,744,730)],34,42,.68,gv=(-.4,.2))
# ---- 마무리: 면 방향·그늘·속면 덜기
V=np.concatenate(M.V);Q=np.concatenate(M.Q);K=np.concatenate(M.K);UV=np.concatenate(M.UV);SW=np.concatenate(M.SW);nm=np.array(M.names);isK=lambda f:np.array([bool(f(str(n))) for n in nm])[K]
# 두상을 둥글게: 다 만든 머리의 겉선을 앞·옆에서 각도마다 재서 시안의 겉선(앞은 거의 정확한 원)에 맞춘다. 방향마다 부드러운 배율 하나를 모든 층에 똑같이 곱하므로 가닥 순서와 모양이 그대로다.
# 두상 부피만 맞추면 그 위에 얹힌 옆머리가 어깨를 다시 세운다(2026-12-31 사용자: "머리 눌린 것", "시안은 두상이 동그랗다")
_h=V[~isK(lambda n:n.startswith(('꼬리','고리','뒷')))];ST=Hl(np.ones_like(HS.T));RF=Hl(np.maximum(HS.T,np.where(np.abs(A_)<100,HF.T,0)))      # RF: 겉층의 기준
def _sc(P):      # 살에서 잰 두께에 곱한다 — 속층이 살 밑으로 들어가지 않는다
    v=P-HO;l=np.linalg.norm(v,axis=-1);d=v/l[...,None];sk=R(d);o=RF(d);k=np.clip((o*ST(d)-sk)/np.maximum(o-sk,.01),.22,2.5);t=l-sk;return HO+d*(sk+np.where(t>.004,.004+(t-.004)*k,t))[...,None]
_so=np.array([(37,290),(40,245),(50,200),(74,150),(92,122),(112,100),(145,80),(185,62),(240,45),(300,36),(360,32),(420,32),(480,38),(540,50),(590,70),(630,90),(675,130),(712,184),(730,222),(740,270),(744,320)],float)-[400,330];_sa=np.degrees(np.arctan2(-_so[:,1],_so[:,0]))%360;_sl=np.linalg.norm(_so,axis=1);_k=_sa<58;_sa=np.r_[np.arange(180,59,-8.),_sa[_k]];_sl=np.r_[[361,368,371,371,368,356,344,332,320,309,303,300,301,303,308,315],_sl[_k]]      # 정수리·이마 쪽은 시안 옆 그림에서 각도마다 직접 잰 반지름
_nb=~isK(lambda n:n.startswith('앞'))[~isK(lambda n:n.startswith(('꼬리','고리','뒷')))];YC=float(HO[1]+(PJ['front'](HO[None])[0,1]-330)/PXU)      # 원의 가운데 높이
def flat(P,k):      # 앞뒤는 기울기 없는 한 겉선(앞과 뒤를 따로 맞추면 서로 부딪친다), 옆은 화면 그대로
    if k=='x':return np.abs(P[:,0])*PXU,(P[:,1]-YC)*PXU
    u=PJ['side'](P)[:,:2]-[400,330];return u[:,0],-u[:,1]
def sil(k,TG,m):
    x,y=flat(_sc(_h[m]),k);a=np.degrees(np.arctan2(y,x));l=np.hypot(x,y);return np.array([l[np.abs(a-t)<1.6].max() for t in TG])
def fit(n,L):
    for _ in range(n):
        for k,TG,W,m,sg,fd in L:
            f=1+(g1(W/sil(k,TG,m),sg,mode='nearest')-1)*fd(TG);x,y=flat((HO+DD*(RF.T*ST.T)[...,None]).reshape(-1,3),k);a=np.degrees(np.arctan2(y,x)).reshape(A_.shape)
            w=ss(0,.36,np.abs(DD[...,0])) if k=='x' else np.exp(-(DD[...,0]/.42)**2)*((a>(0 if HALF else -66))&(a<180))
            _f=np.clip(f,.96,1.04);ST.T=G2(ST.T*(1+(np.interp(a,TG,_f)-1)*w),(3,3),mode=('nearest','wrap'))
F1=np.arange(-28,91,2.);W1=300+9*np.cos(np.radians(F1))**2;F2=np.arange(6,128,2.)      # 앞머리가 아닌 층은 정수리 앞(128도)까지만 있다
W2=0;F2=np.arange(6,128,2.);W2=PC(_sa[::-1],_sl[::-1])(F2)+1.;_al=np.ones(len(_nb),bool)
if not HALF:      # 포니테일은 뒤통수가 목덜미까지 드러난다: 시안처럼 고르게 줄어드는 선 — 귀 높이 밑에서 급히 들어가면 모서리가 진다(2026-12-31 사용자)
    F2=np.arange(-58,128,2.);_ba=np.array([-60,-54,-48,-42,-36,-30,-24,-18,-12,-6,0,6,12,18,24,34,46]);_bl=np.array([320.5,322,325,329,333.5,338,341.5,344,345.5,346,346,346,345.5,345,343.5]);W2=np.where(F2>40,PC(_sa[::-1],_sl[::-1])(np.maximum(F2,3))+1,0);_m=_sa[::-1]>40;W2=PC(np.r_[_ba[:15],_sa[::-1][_m]],np.r_[_bl,_sl[::-1][_m]+1])(F2)
fit(8,[('x',F1,W1,_al,2.2,lambda t:ss(-28,6,t)),('side',F2,W2,_nb,2.6,lambda t:ss(6,24,t) if HALF else ss(-62,-46,t))]);ST1=ST.T.copy()
F3=np.arange(135,175,2.);W3=PC(_sa[::-1],_sl[::-1])(F3)+1.
print('앞 겉선 차이',(sil('x',F1,_al)-W1)[::5].round(1).tolist(),'옆',(sil('side',F2,_nb)-W2)[::7].round(1).tolist(),'앞머리',(sil('side',F3,~_nb)-W3)[::3].round(1).tolist())
fit(6,[('side',F3,W3,~_nb,1.6,lambda t:ss(178,168,t)*ss(133,143,t))]);print('앞머리(고친 뒤)',(sil('side',F3,~_nb)-W3)[::3].round(1).tolist());_vb=_sc(V);ST.T=ST1      # 앞머리만의 배율
V=np.where(isK(lambda n:n.startswith(('꼬리','고리','뒷')))[:,None],V,np.where(isK(lambda n:n.startswith('앞'))[:,None],_vb,_sc(V)))
if HALF:_b=isK(lambda n:n.startswith('뒷'));_y=PJ['front'](V)[:,1];_w=(ss(660,450,_y)*_b)[:,None];V=V*(1-_w)+_sc(V)*_w      # 긴 뒷머리는 두상에 붙은 윗부분만 함께
V=np.round(V,5);# 옆머리는 앞머리 위에 얹힌다: 두 면이 서로 파고들면 만나는 선이 톱니가 된다(2026-12-31 사용자). 옆머리 점마다 그 밑 앞머리의 높이를 광선으로 재서 그만큼 띄운다
from scipy.ndimage import maximum_filter as MX
def under(D,T3):      # 방향마다 그 밑 면(삼각형 T3)의 가장 먼 거리(없으면 0)
    o=np.zeros(len(D));a0,e1,e2=T3[:,0],T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]
    for i in range(0,len(D),200):
        d_=D[i:i+200,None];p=np.cross(d_,e2[None]);dt=(p*e1[None]).sum(-1);dt=np.where(np.abs(dt)<1e-12,1e-12,dt);tv=-a0[None];u_=(tv*p).sum(-1)/dt;q=np.cross(tv,e1[None]);v_=(d_*q).sum(-1)/dt;t=(e2[None]*q).sum(-1)/dt;o[i:i+200]=np.where((u_>=-1e-4)&(v_>=-1e-4)&(u_+v_<=1.0002)&(t>0),t,0).max(1)
    return o
ix=lambda n:np.nonzero(K==list(nm).index(n))[0]
def tri(ns):q=Q[np.isin(K[Q[:,0]],[list(nm).index(n) for n in ns])];return V[np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])]-HO
def lift(n,below,m,nr,edge=None,cap=1.):      # n을 below 위로 m만큼 띄운다. edge=0이면 그 줄(앞 가장자리)은 밑 면 속으로 둥글게 내려 틈을 덮는다
    I=ix(n);P=V[I]-HO;l=np.linalg.norm(P,axis=1);D=P/l[:,None];a_=un(np.cross(D,[0,1.,.01]));b_2=np.cross(D,a_);T3=tri(below);C_=[under(un(D+a_*x*.010+b_2*y*.010),T3) for x,y in((0,0),(1,0),(-1,0),(0,1),(0,-1))];B_=np.max(C_,0)
    g=lambda k:np.where(B_>0,np.maximum(B_+k-l,0),0).reshape(nr,-1);e=g1(g1(MX(g(m*1.4),(3,3)),1.3,axis=0,mode='nearest'),.7,axis=1,mode='nearest');e=np.maximum(e,g(m))
    if cap<1:e=np.minimum(e,cap)*ss(.06,.30,np.linspace(0,1,nr))[:,None]
    if cap==1.:e=e*ss(-.03,.13,np.linspace(0,1,nr))[:,None]      # 뿌리에서는 띄우지 않는다(조각이 들려 보인다)
    V[I]+=D*e.reshape(-1,1)
    if edge is not None:
        j=I.reshape(nr,-1)[:,edge];d_=D.reshape(nr,-1,3)[:,edge];b_=B_.reshape(nr,-1)[:,edge];r_=np.linalg.norm(V[j]-HO,axis=1);dn=g1(MX(np.where(b_>0,np.maximum(r_-(b_-.009),0),0),3),1.2,mode='nearest')*ss(-.03,.13,np.linspace(0,1,nr));V[j]=HO+d_*np.maximum(r_-dn,R(d_)+.004)[:,None]
    return e
def follow(n,e,nr):      # 속면·끝단도 같이
    if n in list(nm):J_=ix(n);P=V[J_]-HO;m_=len(J_)//e.shape[1];V[J_]+=un(P)*(np.repeat(e[-1:],m_,0) if n.endswith('끝_턱') else e[nr-m_:]).reshape(-1,1)
_od=[('앞왼넷','앞오넷'),('앞왼셋','앞오셋'),('앞왼둘','앞오둘'),('앞왼하나','앞오하나'),('앞오영',),('앞가운데',)];_bl=[]      # 앞머리는 바깥에서 가운데로 갈수록 위
for g_ in _od:
    if _bl:
        for n in g_:e=lift(n,_bl,.0006,26,cap=.0030);follow(n+'_턱',e,26);follow(n+'끝_턱',e,26)
    _bl+=list(g_)
for sd_ in 'LR':
    for i_ in range(3 if HALF else 1):e=lift('옆띠%d%s'%(i_,sd_),_bl,.0022,36,0 if i_==0 else None);follow('옆띠%d_턱%s'%(i_,sd_),e-(.004 if i_==0 else 0),36);print('옆머리 띄움',i_,sd_,round(float(e.max()),4))
_g=lambda T:np.linalg.norm(_sc(HO+DD*T[...,None])-HO,axis=-1);HS.T,HF.T=_g(HS.T),_g(HF.T)
for k,n_ in enumerate(nm):
    I=np.nonzero(K[Q[:,0]]==k)[0];q=Q[I];n=np.cross(V[q[:,2]]-V[q[:,0]],V[q[:,3]]-V[q[:,1]]);c=V[q].mean(1)
    if '_관' in n_:      # 닫힌 관은 줄마다 제 가운데에서 바깥
        w=WID[n_];P=V[K==k].reshape(-1,w,3).mean(1);j=(q[:,0]-np.nonzero(K==k)[0][0])//w;o=c-P[j]
    elif n_.endswith('끝_턱'):o=np.tile([0,-1.,0],(len(q),1))
    elif '_턱' in n_:o=HO-c
    else:o=c-HO
    if (un(n)*un(o)).sum()<0:Q[I]=q[:,::-1]
key=np.round(V*2e5).astype(np.int64)
def vn(grp):
    _,iv=np.unique(np.c_[key,grp],axis=0,return_inverse=True);iv=iv.ravel();fn=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);N=np.zeros((iv.max()+1,3));[np.add.at(N,iv[Q[:,j]],fn) for j in range(4)];return un(N)[iv]
_g=[str(n)[:-1] if str(n)[-1] in 'LR' and str(n).startswith(('당김','옆','뒷')) else str(n) for n in nm];_g=[g.rstrip('밑') if g.startswith('당김') else g for g in _g];GK=np.array([_g.index(g) for g in _g])[K];N=vn(GK);d=un(V-HO);e=.03;a=un(np.cross(d,[0,1.,.013]));b=np.cross(d,a)
def hn(h):f=lambda x:un(x)*h(un(x))[:,None];n=un(np.cross(f(d+a*e)-f(d-a*e),f(d+b*e)-f(d-b*e)));return n*np.sign((n*d).sum(1))[:,None]
pullK,bangK,bandK=isK(lambda n:n.startswith('당김')),isK(lambda n:n.startswith('앞') and '_' not in n),isK(lambda n:n.startswith('옆띠') and '_' not in n)
k=np.where(pullK,.45,np.where(bangK,.70*ss(250,120,PJ['front'](V)[:,1]),np.where(bandK,.35*ss(.9,1.2,V[:,1]),0)))[:,None]*ss(0,.6,(N*hn(HS)).sum(1))[:,None];wC=ss(36,54,azel(d)[1])*(pullK|bangK|bandK);k=np.maximum(k,.96*wC[:,None]*ss(1.2,.75,np.arccos(np.clip(d@TD,-1,1)))[:,None]**0);N1=un(np.where((bangK)[:,None],hn(HF),hn(HS))*k+N*(1-k))
for q_,rd_,wk in RD:I=np.nonzero(K==list(nm).index(q_))[0];w_=wk.ravel()[:,None]*.72;N1[I]=un(N1[I]*(1-w_)+rd_.reshape(-1,3)*w_)
y=N1[:,1];N1=un(np.stack([N1[:,0],np.where(y<-.05,-.05+(y+.05)*.45,y),N1[:,2]],1))      # 밑을 보는 면이 새까매지지 않게
b_k=isK(lambda n:n.startswith('뒷') and '_' not in n and '밑' not in n)*ss(800,560,PJ['front'](V)[:,1])*.75;N1=un(np.stack([N1[:,0],N1[:,1]*(1-b_k)+.10*b_k,N1[:,2]],1))
T_=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);Hh,hq,_=hd.head(12);Va=np.concatenate([V,Hh]);Fa=np.concatenate([T_,hq[:,[0,1,2]]+len(V),hq[:,[0,2,3]]+len(V)]);AO=np.asarray(igl.ambient_occlusion(Va,Fa.astype(np.int64),V+N*.005,N,300)).ravel();E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)])
for _ in range(2):
    s_=np.zeros(len(V));c_=np.zeros(len(V));np.add.at(s_,E[:,0],AO[E[:,1]]);np.add.at(s_,E[:,1],AO[E[:,0]]);np.add.at(c_,E[:,0],1);np.add.at(c_,E[:,1],1);AO=.6*AO+.4*s_/np.maximum(c_,1)
for q_,rd_,wk in RD:I=np.nonzero(K==list(nm).index(q_))[0];o_=wk.ravel()>.5;AO[I[o_]]=np.minimum(AO[I[o_]],.62)      # 골이 까만 금이 되지 않게
wC=wC*ss(RHO*1.3,RHO*2.2,np.arccos(np.clip(d@TD,-1,1)));AO=AO*(1-.85*wC)+.33*.85*wC
z=dict(V=V,Q=Q,F=T_,N=N1,N0=N,UV=UV,AO=AO,A=np.concatenate(M.A),SW=SW,K=K,names=nm,layer=np.array(M.LY))
kq=K[Q[:,0]];must=np.array([str(n).startswith('밑머리') for n in nm])[kq]&((V[Q][:,:,1].min(1)>1.30)|(np.abs(V[Q][:,:,0]).max(1)<.09));must|=np.array([str(n).startswith('뒷밑') for n in nm])[kq];must|=np.array([str(n).startswith(('옆','꼬리','뒷')) for n in nm])[kq]&(UV[Q][:,:,1].max(1)>.955);
tq=np.array([str(n).startswith(('꼬리','고리')) for n in nm])[kq]      # 모자를 쓰면 꼬리만 따로 내려간다: 머리와 꼬리를 서로 없는 것으로 보고 따로 덜어 낸다(함께 덜면 옮긴 뒤 구멍이 난다)
for g_ in(tq,~tq):must[g_]|=opt.cull({**z,'Q':Q[g_]},must=must[g_])['kept']
z=opt.cull(z,must=must);z.pop('kept')
tk=np.array(['_턱' in str(n) for n in nm])[z['K']];et=np.array([str(n).endswith('끝_턱') for n in nm])[z['K']];z['N'][et]=un(z['N'][et]*.45+un(z['V'][et]-HO)*.85)
o=1-.42*np.clip((z['AO']-.30)/.6,0,1);o=np.where(tk&~et,o*.80,o);o=np.where(np.array(['고리' in str(n) for n in nm])[z['K']],o*.20,o)      # 끈은 머리색의 아주 어두운 톤;o=np.where(np.array([str(n).startswith('밑머리') for n in nm])[z['K']],o*.85,o)
P=warp.inv(z['V']);print('되돌림 오차',np.abs(warp.fwd(P)-z['V']).max());print('게임 자리',z['V'].min(0).round(3),z['V'].max(0).round(3),'삼각형',len(z['F']),'점',len(P))
b_=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();J=json.load(open(SRC));h=dict(next(h for h in J['hairs'] if h['id']=='seethru'))
h.update(id=KD,name='반묶음머리' if HALF else '포니테일',lg=int(HALF),ec=1,f=1,inn='',p=b_(np.round(P*16384).astype('<i2')),n=b_(np.round(z['N']*127).astype('i1')),i=b_(z['F'].astype('<u2')),uv=b_(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b_(np.uint8(np.clip(z['SW'],0,1)*255)),k=b_(z['K'].astype('u1')),ao=b_(np.uint8(np.clip(o,0,1)*250)),lk=[],tl=[int(np.nonzero(np.array(['고리' in str(n) for n in nm])[z['K']])[0].min()),int(np.nonzero(np.array(['꼬리' in str(n) for n in nm])[z['K']])[0].min())])      # tl: 묶음 링·꼬리가 시작하는 점 번호. 모자가 누르지 않고 통째로 옮긴다(34-hatfit.js)

J['hairs']=[x for x in J['hairs'] if x['id']!=KD]+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
if os.environ.get('HOUT'):json.dump(h,open(os.environ['HOUT'],'w'))      # 머리 하나만(확인용)
