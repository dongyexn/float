"""시스루 단발(참고: 사용자가 준 검은 머리 4면 그림, 2026-12-29). python3 seethru.py [n1game.json] [나갈 파일] — 'seethru' 하나만 바꾼다.
 그림은 바람에 날리는 순간이라 가만히 있을 때 모양으로 바꿨다(왼쪽으로 날린 옆머리를 곧게 내리고 좌우를 맞춤). 머리띠는 넣지 않는다.
 구조: 두피 바탕 → 뒷머리 받침 한 장 → 뒷머리 가닥(거의 일자 끝단) → 귀 뒤로 쓸어 넘긴 옆 → 가는 앞머리(사이로 이마가 보임) → 귀 앞으로 떨어지는 가는 한 가닥"""
import sys,os,json,base64
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;os.environ['HSRC']=SRC
from petal import *
from scipy.ndimage import gaussian_filter as _G
# ---- 그림 좌표 → 게임 좌표. 그림은 칸마다 세 배로 키운 화소(sketch.py가 같은 배율로 선을 따서 겹쳐 본다). 정수리 42, 턱 655
import warp
CAM=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/cam.json'));K_=CAM['K'];PH=np.arctan2(.25,4);V0=CAM['front'][1];U0,US,UB=(CAM[k][0] for k in('front','side','back'))      # outline.py가 게임 화면과 맞춘 카메라. 이 파일의 좌표는 모두 '게임에 나온 뒤' 자리다
yp=lambda v,dp=0.:((V0-np.asarray(v,float))*K_+dp*np.sin(PH))/np.cos(PH)
zp=lambda u_:(US-np.asarray(u_,float))*K_
# ---- 부피: 그림의 윤곽선을 그대로 읽은 것(높이, 반폭·앞·뒤)
W_=[(42,0),(47,70),(60,136),(85,186),(120,231),(180,274),(240,304),(300,322),(380,334),(430,331),(480,321),(540,304),(590,286),(630,270),(660,258),(690,246),(720,232)]
B_=[(42,400),(50,480),(62,534),(90,584),(145,631),(210,662),(290,711),(370,744),(420,754),(480,752),(540,734),(595,700),(630,664),(655,628),(690,585),(720,555)]
F_=[(42,390),(50,330),(66,275),(90,224),(125,177),(180,130),(240,102),(310,87),(360,85),(420,97),(480,120),(540,143),(600,170),(660,200),(720,230)]
X_=[(42,0),(47,70),(60,136),(85,189),(120,236),(180,279),(240,306),(300,317),(360,312),(430,296),(480,286),(540,274),(590,256),(630,238),(660,222),(690,204),(720,186)]
_py=np.linspace(42,720,70);Y=yp(_py)[::-1]
def itp(L,f=lambda v:v*K_):L=np.array(L,float);v=PC(L[:,0],f(L[:,1]))(_py);v[1:-1]=g1(v,2.2,mode='nearest')[1:-1];v=np.maximum(v-.010*ss(42,90,_py),0);v[0]=0;return v[::-1]      # 가닥 배가 부푸는 만큼 미리 뺀다
XW,ZB,ZF,X2=itp(W_),itp(B_,lambda v:-zp(v)),itp(F_,lambda v:zp(v)),itp(X_)
H=Hull(Y,ZF,ZB,XW,n=2.12);H2=Hull(Y,ZF,ZB,X2,n=2.12)
_A,_E=np.meshgrid(np.linspace(-180,180,361),np.linspace(-85,90,351));_R=R(dirv(_A.ravel(),_E.ravel())).reshape(_A.shape)
for h_ in(H,H2):
    _m=_R+.030*(1-.65*ss(95,140,np.abs(_A)))*ss(-25,10,_E)+.009;_k=.010;h_.T=_G(_k*np.logaddexp(h_.T/_k,_m/_k),(4,4),mode=('nearest','wrap'));h_.T[-6:]=h_.T[-6:].mean(1)[:,None]
_b=np.clip(np.maximum(ss(72,100,np.abs(_A))*ss(-20,2,_E),ss(80,96,np.abs(_A))*ss(-36,-16,_E))+ss(20,42,_E),0,1);H2.T=_G(H2.T*(1-_b)+H.T*_b,(5,5),mode=('nearest','wrap'));H2.T[-6:]=H.T[-6:]
_oj=os.path.dirname(os.path.abspath(__file__))+'/outline.json'      # 시안 겉선과 견줘 푼 보정(방향마다 배율)
if os.path.exists(_oj):
    _c={k:np.interp(_E[:,0],np.arange(-85,91,1.),v) for k,v in json.load(open(_oj)).items()};_a=np.radians(_A);_w=dict(front=np.maximum(np.cos(_a),0)**2,back=np.maximum(-np.cos(_a),0)**2,side=np.sin(_a)**2);_q=ss(64,84,_E);_mn=np.full(len(_E),float(np.interp(74,_E[:,0],_c['side'])))
    _f=1+sum(_w[k]*_c[k][:,None] for k in _c)*(1-_q)+_mn[:,None]*_q
    for h_ in(H,H2):
        _v=h_.T*_f;_m=_R+.013;_k=.005;_v=_G(_m+_k*np.logaddexp(0,(_v-_m)/_k),(5,5),mode=('nearest','wrap'));_v[-6:]=_v[-6:].mean(1)[:,None];h_.T=_v      # 두피에 가까운 곳은 부드럽게 띄운다(칼같이 자르면 계단이 진다)
    if os.environ.get('GAP'):print('두피와 사이(뒤 가운데)',[(int(e_),round(float((H.T-_R)[int((e_+85)*2),360]),3)) for e_ in range(-40,90,10)])
_d=dirv(_A,_E);_gv=.0085*np.exp(-np.abs(_d[...,0]/.032)**1.5)*ss(-.12,-.03,_d[...,2])*ss(.40,.28,_d[...,2])*(_d[...,1]>0)      # 정수리의 짧은 가르마 홈
H.T=H.T-_gv;H2.T=H2.T-_gv
def pick(h,k,P):      # 그림 화소를 지나는 시선이 부피의 겉과 만나는 방향
    o=[]
    for u_,v_ in P:
        lo,hi=0.,.75;f=lambda t:dict(front=np.array([(u_-U0)*K_,yp(v_,t),t]),side=np.array([t,yp(v_,t),zp(u_)]),back=np.array([-(u_-UB)*K_,yp(v_,t),-t]))[k]
        for _ in range(30):
            m=(lo+hi)/2;v=f(m)-HO
            if np.linalg.norm(v)<h(un(v)[None])[0]:lo=m
            else:hi=m
        o.append(un(f(lo)-HO))
    return o
F=lambda *P:pick(H2,'front',P)
S=lambda *P:pick(H2,'side',P)
SH=lambda *P:pick(H,'side',P)
BH=lambda *P:pick(H,'back',P)
def RV(ry,*P):      # 비스듬 그림(judge_b 아랫줄, 706칸)에 사용자가 그은 선 → 머리 겉의 방향. 카메라는 앞 그림과 같고 몸만 ry만큼 돈다
    o=[];c_,s_=np.cos(ry),np.sin(ry)
    for px_,py_ in P:
        u_,v_=1.1773*px_+32.4,1.1773*py_-54.5;f=lambda t:(lambda q:np.array([q[0]*c_-q[2]*s_,q[1],q[0]*s_+q[2]*c_]))(np.array([(u_-U0)*K_,yp(v_,t),t]));lo,hi=0.,.75
        for _ in range(30):
            m=(lo+hi)/2;v=f(m)-HO
            if np.linalg.norm(v)<H2(un(v)[None])[0]:lo=m
            else:hi=m
        o.append(un(f(lo)-HO))
    return o
mx=lambda L:[d*[-1,1,1] for d in L]
CR=[un(np.array([0.,1.,-.05]))]      # 가마
RT=lambda z:[un(np.array([0.,1.,z]))]      # 짧은 가르마: 옆 가닥은 이 줄에서, 앞머리는 그 앞끝에서 나온다
M=Mesh()
# ---- 두피 바탕
hem=[(0,21),(14,21),(28,18),(40,11),(50,5),(58,-3),(64,-12),(72,-13),(82,-10),(92,-10),(100,-16),(108,-28),(120,-34),(150,-37),(180,-38)]
def base():
    c=curve(dirv(*np.array(hem,float).T),70);a,e=azel(c);a=np.abs(a);a[0]=0;a[-1]=180;rows=[];uv=[];ao=[]
    # 뒤쪽 바탕은 살에 붙인다: 가닥 가장자리를 뚫고 나오면 골이 계단처럼 꺾여 보인다
    for f_,up,aa in((.0,.0006,.8),(.02,.004,.82),(.06,.009,.85),(.12,.012,.88),(.20,.014,.9),(.30,.015,.9),(.42,.016,.9),(.55,.017,.9),(.68,.017,.9),(.80,.017,.9),(.90,.017,.9),(.94,.017,.9),(.965,.017,.9),(.985,.017,.9),(.9995,.017,.9)):
        d=dirv(a,e+(90-e)*f_);d[0,0]=0;d[-1,0]=0;d=un(d);w=ss(.12,.5,f_);hh=np.minimum(H(d),H2(d))-.026+.012*ss(45,62,e+(90-e)*f_)+.0108*ss(52,70,e+(90-e)*f_);up_=up+(.003-up)*ss(80,120,a)*(up>.003);rows.append(HO+d*((R(d)+up_)*(1-w)+np.maximum(hh,R(d)+up_)*w)[:,None]);uv.append(np.stack([.5+0*a,.9+0*a],-1));ao.append(aa+0*a)
    for m in(1,-1):M.grid(np.stack(rows,1)*[m,1,1],np.stack(uv,1),np.stack(ao,1),'밑머리'+'LR'[m<0],0*np.stack(ao,1),0)
base()
# ---- 뒷머리: 앞 가장자리와 골은 옆·뒤 그림에서 딴 선
FE=[(292,75),(318,150),(341,240),(356,289),(367,330),(377,370),(382,405),(386,434),(399,456),(422,474),(435,494),(443,525),(442,568),(431,610)]      # 뒷머리 앞선. 귀 위까지는 시안 그대로, 귀에서는 귓바퀴를 바로 뒤에서 감싼다(사용자: 귀를 드러내되 귀 바로 뒤까지) — 귀는 x 364~446, y 455~584
G1=[(362,80),(436,225),(488,370),(512,480),(512,560),(496,615)]
L3=[(180,140),(120,265),(105,380),(114,480),(134,570),(152,618)];L2=[(262,112),(205,212),(182,350),(188,460),(211,552),(234,612)];L1=[(352,92),(312,215),(297,370),(301,490),(313,580),(320,622)]
R1=[(432,95),(470,218),(487,372),(483,490),(472,575),(463,620)];R2=[(515,118),(560,240),(578,370),(571,478),(551,565),(531,618)];R3=[(607,150),(652,275),(666,385),(657,480),(640,565),(620,622)]
_x=np.linspace(-70,90,321);_d=np.array([[float(q[0]) for q in azel(d[None])] for d in SH(*FE)]);_o=np.argsort(_d[:,1]);_ya=g1(np.interp(_x,_d[_o,1],_d[_o,0]),10,mode='nearest');A0=lambda e:np.interp(e,_x,_ya)
def elof(az,y):
    lo=np.full(len(az),-80.);hi=np.full(len(az),10.)
    for _ in range(26):
        m=(lo+hi)/2;d=dirv(az,m);p=HO[1]+d[:,1]*H(d);lo=np.where(p<y,m,lo);hi=np.where(p<y,hi,m)
    return (lo+hi)/2
def back(nr=26,n=81):      # 받침 한 장: 가닥 사이로 속이 비지 않게. 끝은 가닥보다 짧다
    s1=np.linspace(0,1,n);a_=90+s1*180;eh=elof(np.where(a_>180,a_-360,a_),yp(640)-.003*np.abs(np.sin(np.radians(a_)*6.5)));t=np.linspace(0,1,nr)**.85;rows=[];uv=[];ao=[];fr=np.minimum(s1,1-s1)*180
    def row(e,dp,v,aa,q=1.):
        a0=A0(e)+10;az=a0+(360-2*a0)*s1;d=dirv(az,e);rows.append(HO+d*np.maximum(H(d)-dp-.010*np.exp(-fr/4.)*q,R(d)+.002)[:,None]);uv.append(np.stack([.5+0*a_,np.full(n,v)],-1));ao.append(aa+0*a_)
    for t_ in t:row(89.8+(eh-89.8)*t_,.004*ss(0,.1,t_)+.018*ss(.10,.45,t_),t_*.84,1.,ss(.1,.5,t_))
    T=t[None]*np.ones((n,1));M.grid(np.stack(rows,1),np.stack(uv,1),np.stack(ao,1),'뒷머리',ss(.45,1,T)**1.4*.8,1)
back()
PX=.0028      # 그림 한 화소 ≈ 이만큼의 각도(끝단 갈래 길이)
CT=lambda *q:[(a_,b_*PX) for a_,b_ in q]
kt=dict(rd=1.3,tr=(89,76),zs=.0,z0=-.0006,layer=1,low=.0,uvw=.80,bulge=.017,edge=.017,nr=36,nc=11,wrap=.032,root=.0,grow=.006,el=(38,2),sk=0.,wr=.35,tk=.45,mt=1,top=.55)
def TE(*q):      # 갈래: (자리, 파임) — 갈래마다 볼록하게 내려왔다가 다음 갈래 앞에서 파인다
    o=[(0,0)];x0=0.
    for x_,g_ in q+((1,0),):
        w_=x_-x0
        if g_ or x_==1:o+=[(x0+w_*.30,2.5 if x0 else 1.5),(x0+w_*.68,-.22*g_ if g_ else 1.5)]
        o+=[(x_,-g_)] if x_<1 else [(1,0)]
        if x_<1:o+=[(x_+.022,-.35*g_)]
        x0=x_+.022
    return CT(*o)
TW=CT((0,-1),(.07,6),(.16,10),(.26,10),(.40,5),(.55,-2),(.66,-9),(.695,0),(.76,3),(.86,-1),(1,-9));TF=CT((0,2),(.03,6),(.08,5),(.18,0),(.32,-7),(.45,-15),(.485,-5),(.55,-3),(.68,-7),(.84,-13),(1,-19));TX=CT((0,-1),(.07,6),(.16,10),(.26,9),(.40,4),(.55,-3),(.66,-10),(.695,-1),(.76,2),(.86,-2),(1,-10))
RND=lambda h,lo=0:CT(*[(s_,lo+h*float(np.sqrt(max(0,1-(2*s_-1)**2)))) for s_ in(0,.04,.12,.24,.38,.5,.62,.76,.88,.96,1)])
def strand(name,A,B,ta,tb,cut=TW,off=0.,**k):      # A: 긴 쪽 골, B: 짧은 쪽 골(점 수 같게), ta·tb: 끝단 양 모서리
    rib=k.pop('rib',((.5,.0026,.10),));ra,rb=k.pop('rt',(CR,CR))
    petal(M,H,name,ra+list(A)+[ta],rb+list(B)+[tb],None,off=off,**{**dict(kt,cut=cut,rib=rib),**k})
_L=lambda q:bez(CR+q,3,9)[1:]
# 뒷머리 앞선: 위는 한 곡선, 귀 둘레는 딴 점을 따라간다
fe=list(un(g1(curve(bez(RT(.24)+SH(*FE[1:6]),3,9)+SH(*FE[6:]),60),1.6,axis=0,mode='nearest')))[4::4];g_1=bez(RT(.06)+SH(*G1[1:-1],(503,615)),3,9)[1:];g_0=list(curve(RT(.06)+g_1,60))[4::4];l3,l2,l1,r1,r2,r3=(_L(BH(*q)) for q in(L3,L2,L1,R1,R2,R3))
strand('뒤3L',l2,l1,BH((250,662))[0],BH((325,644))[0]);strand('뒤3R',r2,r1,BH((517,660))[0],BH((458,644))[0],TX)
strand('뒤0',l1,r1,BH((324,640))[0],BH((459,640))[0],CT((0,-4),(.07,6),(.17,17),(.235,11),(.265,16),(.38,27),(.48,35),(.60,26),(.72,15),(.75,10),(.81,16),(.93,5),(1,-4)),nc=15,off=.001)
strand('뒤2L',l3,l2,BH((166,664))[0],BH((249,647))[0],TX);strand('뒤2R',r3,r2,BH((608,663))[0],BH((518,647))[0],TX)
strand('뒤1L',g_1,l3,SH((490,682))[0],BH((167,655))[0],TF,rt=(RT(.06),CR));strand('뒤1R',mx(g_1),r3,mx(SH((490,680)))[0],BH((607,653))[0],TF,rt=(RT(.06),CR))
E0=CT((0,2),(.16,-2),(.45,-6),(.80,-4),(1,0))
FT=SH((414,700))[0]
strand('뒤0L',fe,g_0,FT,SH((488,662))[0],E0,off=.001,el=(24,-10),tk=.85,rt=(RT(.24),RT(.06)));strand('뒤0R',mx(fe),mx(g_0),mx([FT])[0],mx(SH((488,664)))[0],E0,off=.001,el=(24,-10),tk=.85,rt=(RT(.24),RT(.06)))
# 귀 뒤 안쪽에서 층층이 내려오는 가닥(앞에서 보면 뒷머리 속을 채운다)
for m,t in((1,'L'),(-1,'R')):
    for k_,(x_,z_,y_,rx,rz) in enumerate(((243,.002,668,14,.040),(218,-.035,670,24,.050),(188,-.085,662,14,.045),(163,-.120,670,23,.044),(134,-.160,658,13,.040),(110,-.195,664,20,.036))):
        X=lambda u:m*u*K_;tube(M,'뒤관%d'%k_+t,[(X(x_*1.06+8),yp(470 if k_ else 405),z_-.02),(X(x_*1.07+6),yp(540),z_-.015),(X(x_*1.05+3),yp(610),z_-.005),(X(x_-5),yp(y_),z_+.02)],rx*K_,rz)
# ---- 귀 뒤로 쓸어 넘긴 옆(옆 그림의 결 네 줄). 왼쪽은 앞가닥 밑에서 나오고 오른쪽은 정수리에서 바로 내려온다
kw=dict(rd=1.3,tr=(64,44),g0=.7,layer=2,low=.0,uvw=.84,bulge=.015,edge=.020,nr=28,nc=9,wrap=.022,root=.0,grow=.012,el=(26,2),zs=.0,z0=-.0006,sk=0.,wr=.35,tk=.8,top=.55)
UN=[(282,82),(212,140),(188,200),(188,255)]
LL=[[(290,82),(244,140),(226,200),(220,260),(234,325),(268,384),(314,420),(360,440),(412,449),(468,447)],[(296,82),(256,140),(240,200),(238,260),(256,318),(292,366),(334,402),(378,426),(424,438),(478,436)],[(300,82),(268,140),(258,200),(264,262),(296,325),(336,372),(378,403),(416,420),(440,428),(488,426)],[(308,82),(284,140),(284,200),(308,265),(346,325),(385,368),(418,393),(440,405),(455,412),(498,412)]]
LR=[[(290,82),(238,140),(214,200),(206,260),(220,325),(258,384),(308,420),(360,440),(412,449),(468,447)],[(296,82),(254,140),(236,200),(234,260),(252,318),(290,366),(334,402),(378,426),(424,438),(478,436)],[(300,82),(268,140),(258,200),(264,262),(296,325),(338,372),(380,403),(416,420),(440,428),(488,426)],[(308,82),(284,140),(286,200),(312,265),(350,325),(388,368),(420,393),(440,405),(455,412),(498,412)]]
Lc=[(345,80),(370,130),(408,190),(440,250),(470,310),(490,355),(500,385),(506,405),(510,418)]
LO=[(300,464),(345,465),(385,457),(420,452),(456,451)]
# 앞머리 부챗살: 가르마 앞끝에서 이마 갈라지는 자리까지 큰원으로 — 이웃 가닥(옆머리·앞판 포함)이 같은 선을 나눠 갖는다
FAN=[]
for x_,y_ in((314,240),(364,240),(413,240),(446,240),(498,246)):
    a_=un(np.array([(x_-448)*K_*.22,1.,.325]));b_=F((x_,y_))[0];FAN.append([un(a_*(1-t_)+b_*t_) for t_ in(0,.18,.36,.54,.72,.87,1.)])
# 넘김머리의 앞 가장자리(사용자가 그은 선): 앞머리 밑에서 세로로 나와 둥글게 휘며 귀 위로 넘어간다
_u=lambda i,j,w:[un(p*(1-w)+q*w) for p,q in zip(FAN[i],FAN[j])][:4]      # 뿌리는 앞머리 밑으로 조금 들어간다
EL=bez(_u(4,3,.25)+RV(-.6,(209,180),(207,208),(212,236),(227,264),(247,292),(277,320),(309,348),(350,376)),7,18)
ER=bez(_u(0,1,.25)+RV(.7,(459,251),(454,279),(437,307),(417,335),(394,363),(362,391),(318,415),(282,428)),7,18)
SEAM=bez(RT(.33)+S((222,140),(193,200),(185,260),(187,320),(196,385)),3)      # 앞옆 가닥이 나오는 금: 앞판과 옆머리가 이 선을 나눠 갖는다
for m,t,LN in((1,'L',LL),(-1,'R',LR)):
    s=(lambda L:L) if m>0 else mx;ln=[bez(RT(z_)+S(*q[1:]),4,12) for z_,q in zip((.31,.29,.27,.25),LN)]
    # 층: 앞 다발이 바로 뒤 다발을 덮는다(기와처럼). 뒤로 갈수록 한 겹씩 낮고, 끝은 모두 귀 뒤 머리 밑으로 들어간다. 구렛나루는 이 모두의 밑
    ks=dict(kw,z0=-.0006,bulge=.021,edge=.030,grow=.010)
    petal(M,H2,'옆쓸5'+t,s(ln[3]),s(bez(RT(.22)+S(*Lc[1:]))),s(S((515,412)))[0],**dict(ks,off=-.013,bulge=.008,rib=()))
    petal(M,H2,'옆쓸4'+t,s(ln[2]),s(ln[3]),s(S((515,424)))[0],**dict(ks,off=-.009,bulge=.014))
    petal(M,H2,'옆쓸3'+t,s(ln[1]),s(ln[2]),s(S((515,438)))[0],**dict(ks,off=-.005))
    petal(M,H2,'옆쓸2'+t,s(ln[0]),s(ln[1]),s(S((530,444)))[0],**dict(ks,off=-.001))
    if m>0:      # 이마 왼쪽 앞판도 두 겹: 이마 쪽 다발이 바깥 다발을 덮는다. 바깥 다발은 앞가닥 밑으로 들어간다
        a_,b_=curve(EL,18),curve(SEAM,18);q1,q2=(list(un(a_*(1-w_)+b_*w_)) for w_ in(.36,.70));kp=dict(ks,nc=11,rib=(),tr=(80,62))
        petal(M,H2,'옆앞판3L',q2,SEAM,S((203,400))[0],**dict(kp,off=-.004))
        petal(M,H2,'옆앞판2L',q1,q2,S((203,402))[0],**dict(kp,off=.000))
        petal(M,H2,'옆앞판L',EL,q1,S((203,404))[0],**dict(kp,off=.004,nr=38))
    A_=SEAM+S((216,424),(252,452),*LO) if m>0 else ER+s(S(*LO[1:]));md=list(un(curve(A_,18)*.5+curve(s(ln[0]),18)*.5))      # 앞 다발은 두 겹
    petal(M,H2,'옆쓸1'+t,md,s(ln[0]),s(S((530,447)))[0],**dict(ks,off=.003,nc=11,rib=((.5,.0024,.09),)))
    petal(M,H2,'옆쓸0'+t,A_,md,s(S((530,450)))[0],**dict(ks,off=.008,nc=13,nr=38,rib=((.33,.0026,.07),(.66,.0026,.07))))
# 구렛나루: 닫힌 한 가닥(lock). 얇은 판(petal)으로 만들면 끝에서 안쪽 턱이 갈고리처럼 삐져나온다
for m,t in((1,'L'),(-1,'R')):
    d=np.array(bez(S((319,368),(325,420),(330,470),(335,518),(340,562)),3,34))*[m,1,1];f=np.linspace(0,1,34);w=.044*(1-f**2.1)**.85*(.86+.14*ss(0,.3,f))+.0012;h=.0125*(1-f**3.)**.8+.0010
    C=HO+d*(R(d)+.0045+h*.55)[:,None];lock(M,'앞옆구렛'+t,C,d,w,h)
# ---- 앞머리: 폭이 고르고 끝은 가위로 자른 면(앞 그림의 선). 옆에서 봐도 도톰하다
ka=dict(layer=3,low=.0,bulge=.044,edge=.046,nr=34,nc=11,wrap=.030,root=.0,grow=.008,el=(30,8),zs=.0,z0=-.0006,sk=0.,wr=.35,tk=.25,curl=.018,top=.55,tr=(68,46),g0=1.,rib=())
E_T,E_B=(float(azel(F((400,v_))[0][None])[1][0]) for v_ in(165,262));print('골 시작',E_T,E_B)
# 옆에서 본 앞머리 바깥선: 시안 옆 그림에서 읽은 (y, x) → 올려본각마다 살에서 떨어진 거리. 네 가닥이 모두 이 한 곡선 위에 놓인다
FP=np.array([(132,168),(144,151),(156,137),(168,126),(180,116),(192,108),(204,101),(216,95),(228,90),(240,86),(252,82),(264,79),(276,76.5),(288,75),(300,74),(312,74),(324,74.2),(336,75),(348,76.2),(360,78),(372,80.7),(384,84),(396,88.3),(408,93.5),(420,99.5),(432,107)],float)
_y=(CAM['side'][1]-FP[:,0])*K_/np.cos(PH);_z=(CAM['side'][0]-FP[:,1])*K_;_p=np.stack([_y*0,_y-HO[1],_z-HO[2]],1);_r=np.linalg.norm(_p,axis=1);_e=azel(_p/_r[:,None])[1];_g=g1(_r-R(_p/_r[:,None]),1.2,mode='nearest');_o=np.argsort(_e)
FD=lambda e:np.interp(e,_e[_o],_g[_o])
UPB,UPG=.013,.0075
def bang(name,k,L,Rr,off,th=.056,nr=46,nc=13):
    """속이 찬 앞머리 한 다발(사용자 2026-12-29: 옆에서 보면 쥐 파먹은 것 같다 — 얇은 판을 가위로 자른 모양이라 뒷면과 단면이 보였다).
    위쪽 겉면은 이웃과 같은 면(ka의 el·top·tr)을 쓰고, 바깥선은 시안 옆 그림(FD)을 따른다. 아래로 갈수록 두께 th가 붙고, 끝은 가위로 자른 것처럼 반듯한 면으로 막는다(사용자 2026-12-30)"""
    A_,B_=np.asarray(bez(FAN[k]+F(*L),7,24)),np.asarray(bez(FAN[k+1]+F(*Rr),7,24));l_=np.r_[0,np.cumsum((np.linalg.norm(np.diff(A_,axis=0),axis=1)+np.linalg.norm(np.diff(B_,axis=0),axis=1))/2)]
    t=np.linspace(0,1,nr);t=np.where(t>.8,.8+.2*np.sin((t-.8)/.2*np.pi/2),t)
    a=un(PC(l_,A_,axis=0)(t*l_[-1]));b=un(PC(l_,B_,axis=0)(t*l_[-1]));x_=un(a-b);gw=ka['grow']*ss(1,.55,t)[:,None];a,b=un(a+x_*gw),un(b-x_*gw)
    zc=1-.05*ss(.985,1,t);fl=ss(.45,.95,t)[:,None];s_=(1-np.cos(np.linspace(0,np.pi,nc)))/2;sq=.5+(s_-.5)[None]*zc[:,None]
    d=un(a[:,None]*(1-sq)[...,None]+b[:,None]*sq[...,None]);w=np.linalg.norm(a-b,axis=1);T=t[:,None];e_=azel(d)[1];ev=ss(E_T,E_B,e_)      # 위(띠 앞)에서는 네 가닥이 한 면으로 합쳐지고, 갈라지는 자리 바로 위에서부터 골이 생긴다(시안)
    # 끝으로 갈수록 단면이 납작한 네모에 가까워 자른 선이 곧다
    x=2*s_-1;q=np.sqrt(np.clip(1-np.abs(x)[None]**(2.4+6*fl),0,1));c=1-np.abs(x)[None]**(2.1+3*fl)
    tk=(th*np.clip(w/.085,.55,1)*(1-.30*ss(.70,1,t))*zc)[:,None]*ss(.10,.55,T)*np.minimum(1,ev*1.6)+.0012
    rs=R(d);B=.044*np.clip(w/.16,0,1)[:,None]*ev*(1-.6*fl);g=ss(E_T+14,E_T+3,e_);side=np.where((x<0)==(k==0),x*0+(k in(0,3)),0.)[None]      # 앞머리 바깥쪽 가장자리(옆 다발과 만나는 쪽)
    up=ss(.03,.22,T);ug=ss(.24,.52,T);cu=1-np.abs(x)[None]**2.2;rg=(UPB*up*(1-g*(.55-.75*side))*(.62+.38*cu)-UPG*ug*(1-cu)*(1-.8*side)*np.clip(w/.05,.3,1)[:,None])*(1-ss(E_T+2,E_B-14*side,e_))      # 윗머리 결(2026-12-30 사용자: 정수리부터 다 나눌 필요 없이 필요한 데서부터): 가르마 앞은 한 면으로 두고 중간(ug)부터 골이 서서히 깊어진다. 옆 다발보다 한 겹 위에 놓인다. 같은 높이로 겹치면 만나는 선이 울퉁불퉁하다
    r=rg+(H2(d)-.0006-.0003*k)*(1-g)+(rs+FD(e_)+(off+.014)*ev-.0003*k-B)*g
    ro=r+B*c-.42*tk*(1-q);ri=np.maximum(ro-tk*q*.98,rs+.004);ro=np.maximum(ro,ri+.0004*q)
    uv=np.stack([.5+(s_-.5)[None]*(.12+.88*ev),np.broadcast_to(T,ro.shape)],-1);sw=ss(.45,1,T)**1.4*np.ones((1,nc))
    M.grid(HO+d*ro[...,None],uv,np.ones(ro.shape),name,sw,3);M.grid(HO+d*ri[...,None],np.stack([.5+(uv[...,0]-.5)*.8,uv[...,1]],-1),np.full(ro.shape,.85),name+'_턱',sw,3)
    Po,Pi=(HO+d[-1]*v_[-1][:,None] for v_ in(ro,ri));M.grid(np.stack([Po,Po*.5+Pi*.5,Pi]),np.stack([np.tile(.5+(s_-.5)*.6,(3,1)),np.ones((3,nc))],-1),np.ones((3,nc)),name+'끝_턱',np.ones((3,nc)),3)      # 자른 면
# 모서리는 시안 앞 그림에서 읽은 윤곽 그대로, 앞4의 왼쪽은 사용자가 그은 선
bang('앞1',0,[(310,284),(309,332),(310,368),(315,404),(320,443)],[(352,284),(339,332),(335,368),(335,404),(340,446)],-.018)
bang('앞2',1,[(367,284),(370,332),(374,368),(381,404),(392,453)],[(413,300),(411,332),(411,368),(412,404),(415,456)],-.014)
bang('앞3',2,[(415,300),(419,332),(427,368),(437,404),(451,448)],[(445,284),(448,332),(453,368),(459,404),(469,451)],-.017)
bang('앞4',3,[(446,280),(459,310),(480,341),(504,370),(535,400),(573,428)],[(506,280),(520,315),(537,350),(556,378),(573,397),(592,413)],-.012)
# ---- 귀 앞으로 떨어지는 가닥(그림처럼 한쪽만): 정수리에서 그대로 내려온다. 아래쪽은 앞 그림의 x와 옆 그림의 z를 함께 쓴다
def lockL():
    d=np.array(bez(RT(.33)+S((225,140),(206,200),(200,260),(203,320),(213,385)),3,30));y_=HO[1]+d[:,1]*H2(d);k=y_>yp(330);d=d[k];top=HO+d*H2(d)[:,None];q=np.linspace(0,1,len(d))
    # 아래는 앞 그림의 x·옆 그림의 z로 곧게
    lo=np.array([[(u_-U0)*K_,yp(v_,zp(s_)),zp(s_)] for u_,v_,s_ in LK]);P=np.vstack([top,lo]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];from scipy.interpolate import UnivariateSpline as US_
    wt=np.where(np.arange(len(P))<8,60.,1.);wt[-1]=8;t=np.linspace(0,1,44)*l[-1];C=np.stack([US_(l,P[:,i],w=wt,k=4,s=len(P)*.0045**2)(t) for i in range(3)],1)
    f=(t/l[-1]);w=(.004+.034*ss(-.05,.26,f))*(1-.62*ss(.78,1.0,f)**1.8);h=(.003+.021*ss(.10,.55,f))*(1-.80*ss(.74,1.0,f)**2.)
    z_=np.sqrt(1-.97*np.clip((f-.93)/.07,0,1)**2);w*=z_;h*=z_;dn=un(C-HO);n=un(np.stack([dn[:,0],dn[:,1]*ss(.15,.55,dn[:,1]),dn[:,2]*.55],1))
    C=C+n*(h*(-.85+1.05*ss(.06,.48,f)))[:,None];return lock(M,'앞옆L',C,n,w,h)
LK=[(686,400,222),(684,470,231),(678,540,236),(667,610,237),(652,680,234)]      # (앞 그림 x, y, 옆 그림 x)
lockL()
if os.environ.get('FITONLY'):np.savez(os.environ['FITONLY'],V=np.concatenate(M.V),Q=np.concatenate(M.Q),K=np.concatenate(M.K),names=np.array(M.names));sys.exit()
z=finish(M,H,H2=H2,crown=(CR[0],.42,.12))
# 가마 꼭짓점을 한 점으로 모으고, 정수리에서 가닥 가장자리를 이웃 속으로 살짝 묻는다(들린 밑면이 검은 선으로 비치지 않게)
from collections import Counter as _C
V=z['V'];K=z['K'];nk=np.array([str(n) for n in z['names']]);c0=HO+CR[0]*H2(CR[0][None])[0];ot=np.array([n[0] in '뒤앞옆' and not n.endswith('_턱') and not n.startswith('뒤사') for n in nk])[K];ap=(np.hypot(V[:,0]-c0[0],V[:,2]-c0[2])<.006)&(V[:,1]>c0[1]-.02)&ot;pass
top=np.array([n[0] in '뒤앞옆' and not n.startswith(('뒷','뒤사','옆쓸구렛')) and not n.endswith('_턱') for n in nk]);ed=_C();vk={};ky=lambda i:(int(K[i]),)+tuple(np.round(V[i]*2e4).astype(int))
for q in z['Q'][top[K[z['Q'][:,0]]]]:
    k=[ky(i) for i in q]
    for i,kk in zip(q,k):vk.setdefault(kk,set()).add(i)
    for a_,b_ in zip(k,k[1:]+k[:1]):
        if a_!=b_:ed[tuple(sorted((a_,b_)))]+=1
bv=sorted({i for e,c in ed.items() if c==1 for kk in e for i in vk[kk]}|set(np.where(np.array([n[0] in '뒤앞옆' and not n.startswith(('뒷','뒤사','옆쓸구렛')) and n.endswith('_턱') for n in nk])[K])[0]));yb=V[bv][:,1]
wd=np.where(np.array([n[0] in '앞옆' for n in nk])[K[bv]],.0,.0014)*ss(1.24,1.33,yb)*(1-ss(c0[1]-.004,c0[1]-.0005,yb));V[bv]=V[bv]-un(V[bv]-np.array([0,1.0,0]))*wd[:,None]
n_=z['N'];lo_=n_[:,1]<-.28;n_[lo_]=un(np.stack([n_[lo_,0],np.full(lo_.sum(),-.28)*np.linalg.norm(n_[lo_][:,[0,2]],axis=1).clip(.25,1),n_[lo_,2]],1));z['N']=n_      # 밑을 보는 면이 새까만 줄이 되지 않게
# 가르마 앞끝에서 가닥 가장자리가 접혀 뒷면이 위로 나온 면을 덜어 낸다(바로 밑에 이웃 가닥이 있다) — 정수리의 검은 실금
_c=z['V'][z['Q']];_n=np.cross(_c[:,2]-_c[:,0],_c[:,3]-_c[:,1]);_n1=np.cross(_c[:,1]-_c[:,0],_c[:,2]-_c[:,0]);_n2=np.cross(_c[:,2]-_c[:,0],_c[:,3]-_c[:,0]);_o=_c.mean(1)-HO
fold=np.array([n.startswith(('앞','옆쓸','옆앞')) and not n.endswith('_턱') and '구렛' not in n for n in nk])[K[z['Q'][:,0]]]&(_c[:,:,1].min(1)>1.33)&(((_n*_o).sum(1)<0)|((_n1*_o).sum(1)<-1e-9)|((_n2*_o).sum(1)<-1e-9))
print('접힌 면',int(fold.sum()));z['Q']=z['Q'][~fold]
import opt;_nk=np.array([str(n).startswith('앞') and str(n).endswith('_턱') for n in z['names']]);_bs=np.array([str(n).startswith('밑머리') for n in z['names']])[z['K'][z['Q'][:,0]]]&(z['V'][z['Q'],1].min(1)>1.36);z=opt.cull(z,must=(_nk[z['K'][z['Q'][:,0]]]&(z['UV'][z['Q'],1].min(1)>.22))|_bs);      # 가르마 밑의 두피 바탕도 남긴다(바늘구멍으로 살이 비친다)      # 앞머리 끝 안쪽 면은 남긴다(이 빠져 보임)
_t=np.array([str(n).endswith('끝_턱') for n in z['names']])[z['K']];z['N'][_t]=un(z['N'][_t]*.45+un(z['V'][_t]-HO)*.85)      # 자른 면이 구멍처럼 까맣지 않게 빛을 앞면과 비슷하게 받는다
z['V']=warp.inv(z['V'])      # 저장은 게임이 변형하기 전 자리로
# ---- 넣기: 색·그림은 보브컷과 같다
nm=[str(n) for n in z['names']];is_=lambda f:np.array([f(n) for n in nm])[z['K']];tk=is_(lambda n:n.endswith('_턱'))
a=1-.40*np.clip((z['AO']-.35)/.6,0,1);a=np.where(is_(lambda n:n.startswith('밑머리')),np.where(warp.fwd(z['V'])[:,1]>1.36,1.,a*.92),a);a=np.where(tk,np.maximum(a,.90),a);a=np.where(is_(lambda n:n=='뒷머리'),(1-(1-a)*.55)*.80,a);a=np.where(is_(lambda n:n.startswith('뒤사')),a*.86,a)
a=np.where(tk&is_(lambda n:n[0]=='뒤'),a*(1-.26*np.clip((z['UV'][:,1]-.45)/.35,0,1)),a);a=np.where((z['A']<.95)&is_(lambda n:n=='뒷머리' or n.startswith('뒤') and n.endswith('_턱')),.70,a)
a=np.where(tk&is_(lambda n:n.startswith(('앞','옆쓸','옆앞'))),np.maximum(a,.96),a);a=np.where(is_(lambda n:n.endswith('속_턱')),a*.68,a)      # 안쪽 면이 밝게 비치지 않게
b=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();J=json.load(open(SRC));B=next(h for h in J['hairs'] if h['id']=='bob')
h=dict(B);h.update(ec=1,id='seethru',name='시스루단발',inn='',p=b(np.round(z['V']*16384).astype('<i2')),n=b(np.round(z['N']*127).astype('i1')),i=b(z['F'].astype('<u2')),uv=b(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(z['SW'],0,1)*255)),k=b(z['K'].astype('u1')),ao=b(np.uint8(np.clip(a,0,1)*250)),lk=[])
J['hairs']=[x for x in J['hairs'] if x['id']!='seethru']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False);V=z['V'];print('점',len(V),'삼각형',len(z['F']),V.min(0).round(3),V.max(0).round(3))
