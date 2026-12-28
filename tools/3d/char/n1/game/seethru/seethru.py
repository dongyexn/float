"""시스루 단발(참고: 사용자가 준 검은 머리 4면 그림, 2026-12-29). python3 seethru.py [n1game.json] [나갈 파일] — 'seethru' 하나만 바꾼다.
 그림은 바람에 날리는 순간이라 가만히 있을 때 모양으로 바꿨다(왼쪽으로 날린 옆머리를 곧게 내리고 좌우를 맞춤). 머리띠는 넣지 않는다.
 구조: 두피 바탕 → 뒷머리 받침 한 장 → 뒷머리 가닥(거의 일자 끝단) → 귀 뒤로 쓸어 넘긴 옆 → 가는 앞머리(사이로 이마가 보임) → 귀 앞으로 떨어지는 가는 한 가닥"""
import sys,os,json,base64
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;os.environ['HSRC']=SRC
from petal import *
from scipy.ndimage import gaussian_filter as _G
# ---- 그림 좌표 → 게임 좌표. 그림은 칸마다 세 배로 키운 화소(sketch.py가 같은 배율로 선을 따서 겹쳐 본다). 정수리 42, 턱 655
K_=.001553;yp=lambda v:1.486-(np.asarray(v,float)-42)*K_
def zp(v):v=np.asarray(v,float);return np.where(v<390,.62-(v-75)*.00179,.055-(v-390)*.00146)      # 우리 두상이 앞뒤로 더 깊다: 귀 뒤(390)를 맞춰 앞뒤 배율을 달리한다
# ---- 부피: 그림의 윤곽선을 그대로 읽은 것(높이, 반폭·앞·뒤)
W_=[(42,0),(47,70),(60,134),(85,185),(120,230),(180,273),(240,304),(300,324),(380,334),(430,331),(480,321),(540,304),(590,286),(630,270),(660,258),(690,246),(720,232)]
B_=[(42,400),(50,480),(62,534),(90,577),(145,632),(210,678),(290,723),(370,750),(420,759),(480,752),(540,734),(595,700),(630,664),(655,628),(690,585),(720,555)]
F_=[(42,390),(50,330),(66,275),(90,230),(125,186),(180,138),(240,105),(310,87),(360,85),(420,97),(480,120),(540,143),(600,170),(660,200),(720,230)]
X_=[(42,0),(47,70),(60,135),(85,186),(120,230),(180,273),(240,303),(300,317),(360,312),(430,296),(480,286),(540,274),(590,256),(630,238),(660,222),(690,204),(720,186)]
_py=np.linspace(42,720,70);Y=yp(_py)[::-1]
def itp(L,f=lambda v:v*K_):L=np.array(L,float);v=PC(L[:,0],f(L[:,1]))(_py);v[1:-1]=g1(v,2.2,mode='nearest')[1:-1];v=np.maximum(v-.010*ss(42,90,_py),0);v[0]=0;return v[::-1]      # 가닥 배가 부푸는 만큼 미리 뺀다
XW,ZB,ZF,X2=itp(W_),itp(B_,lambda v:-zp(v)),itp(F_,lambda v:zp(v)),itp(X_)
H=Hull(Y,ZF,ZB,XW,n=2.12);H2=Hull(Y,ZF,ZB,X2,n=2.12)
_A,_E=np.meshgrid(np.linspace(-180,180,361),np.linspace(-85,90,351));_R=R(dirv(_A.ravel(),_E.ravel())).reshape(_A.shape)
for h_ in(H,H2):
    _m=_R+.030*ss(-25,10,_E)+.010;_k=.010;h_.T=_G(_k*np.logaddexp(h_.T/_k,_m/_k),(4,4),mode=('nearest','wrap'));h_.T[-6:]=h_.T[-6:].mean(1)[:,None]
_b=np.clip(np.maximum(ss(72,100,np.abs(_A))*ss(-20,2,_E),ss(80,96,np.abs(_A))*ss(-36,-16,_E))+ss(20,42,_E),0,1);H2.T=_G(H2.T*(1-_b)+H.T*_b,(5,5),mode=('nearest','wrap'));H2.T[-6:]=H.T[-6:]
_d=dirv(_A,_E);_gv=.0055*np.exp(-(_d[...,0]/.030)**2)*ss(-.20,-.10,_d[...,2])*ss(.30,.17,_d[...,2])*(_d[...,1]>0)      # 정수리의 짧은 가르마 홈
H.T=H.T-_gv;H2.T=H2.T-_gv
def onhull(h,fix,axis,sgn):
    p=np.array(fix,float);lo,hi=0.,.75
    for _ in range(30):
        m=(lo+hi)/2;q=p.copy();q[axis]=sgn*m+(HO[axis] if axis==2 else 0);v=q-HO
        if np.linalg.norm(v)<h(un(v)[None])[0]:lo=m
        else:hi=m
    q[axis]=sgn*lo+(HO[axis] if axis==2 else 0);return un(q-HO)
F=lambda *P:[onhull(H2,[(u_-448)*K_,yp(v_),0],2,1) for u_,v_ in P]      # 앞 그림의 점
S=lambda *P:[onhull(H2,[0,yp(v_),zp(u_)],0,1) for u_,v_ in P]      # 옆 그림의 점(+x 쪽)
SH=lambda *P:[onhull(H,[0,yp(v_),zp(u_)],0,1) for u_,v_ in P]
BH=lambda *P:[onhull(H,[-(u_-395)*K_,yp(v_),0],2,-1) for u_,v_ in P]      # 뒤 그림의 점
mx=lambda L:[d*[-1,1,1] for d in L]
CR=[un(np.array([0.,1.,-.05]))]      # 가마
RT=lambda z:[un(np.array([0.,1.,z]))]      # 짧은 가르마: 옆 가닥은 이 줄에서, 앞머리는 그 앞끝에서 나온다
M=Mesh()
# ---- 두피 바탕
hem=[(0,21),(14,21),(28,18),(40,11),(50,5),(58,-3),(64,-12),(72,-13),(82,-10),(92,-10),(100,-16),(108,-28),(120,-34),(150,-37),(180,-38)]
def base():
    c=curve(dirv(*np.array(hem,float).T),70);a,e=azel(c);a=np.abs(a);a[0]=0;a[-1]=180;rows=[];uv=[];ao=[]
    for f_,up,aa in((.0,.0006,.8),(.02,.004,.82),(.06,.009,.85),(.12,.012,.88),(.20,.014,.9),(.30,.015,.9),(.42,.016,.9),(.55,.017,.9),(.68,.017,.9),(.80,.017,.9),(.90,.017,.9),(.9995,.017,.9)):
        d=dirv(a,e+(90-e)*f_);d[0,0]=0;d[-1,0]=0;d=un(d);w=ss(.12,.5,f_);hh=np.minimum(H(d),H2(d))-.026+.012*ss(45,62,e+(90-e)*f_)+.0128*ss(62,78,e+(90-e)*f_);rows.append(HO+d*((R(d)+up)*(1-w)+np.maximum(hh,R(d)+up)*w)[:,None]);uv.append(np.stack([.5+0*a,.9+0*a],-1));ao.append(aa+0*a)
    for m in(1,-1):M.grid(np.stack(rows,1)*[m,1,1],np.stack(uv,1),np.stack(ao,1),'밑머리'+'LR'[m<0],0*np.stack(ao,1),0)
base()
# ---- 뒷머리: 앞 가장자리와 골은 옆·뒤 그림에서 딴 선
FE=[(300,75),(330,170),(358,262),(382,370),(394,460),(397,520),(386,578),(364,630)]      # 귀 뒤 앞선(옆 그림)
G1=[(362,80),(420,225),(458,370),(472,480),(472,560),(463,615)]
L3=[(180,140),(120,265),(105,380),(114,480),(140,570),(165,618)];L2=[(262,112),(205,212),(182,350),(188,460),(214,552),(243,612)];L1=[(352,92),(312,215),(297,370),(301,490),(313,580),(320,622)]
R1=[(432,95),(470,218),(487,372),(483,490),(472,575),(463,620)];R2=[(515,118),(560,240),(578,370),(571,478),(548,565),(520,618)];R3=[(607,150),(652,275),(666,385),(657,480),(634,565),(606,622)]
_x=np.linspace(-70,90,321);_d=np.array([[float(q[0]) for q in azel(d[None])] for d in SH(*FE)]);_o=np.argsort(_d[:,1]);_ya=g1(np.interp(_x,_d[_o,1],_d[_o,0]),10,mode='nearest');A0=lambda e:np.interp(e,_x,_ya)
def elof(az,y):
    lo=np.full(len(az),-80.);hi=np.full(len(az),10.)
    for _ in range(26):
        m=(lo+hi)/2;d=dirv(az,m);p=HO[1]+d[:,1]*H(d);lo=np.where(p<y,m,lo);hi=np.where(p<y,hi,m)
    return (lo+hi)/2
def back(nr=26,n=81):      # 받침 한 장: 가닥 사이로 속이 비지 않게. 끝은 가닥보다 짧다
    s1=np.linspace(0,1,n);a_=90+s1*180;eh=elof(np.where(a_>180,a_-360,a_),yp(629)-.003*np.abs(np.sin(np.radians(a_)*6.5)));t=np.linspace(0,1,nr)**.85;rows=[];uv=[];ao=[];fr=np.minimum(s1,1-s1)*180
    def row(e,dp,v,aa,q=1.):
        a0=A0(e)+5;az=a0+(360-2*a0)*s1;d=dirv(az,e);rows.append(HO+d*np.maximum(H(d)-dp-.010*np.exp(-fr/4.)*q,R(d)+.004)[:,None]);uv.append(np.stack([.5+0*a_,np.full(n,v)],-1));ao.append(aa+0*a_)
    for t_ in t:row(89.8+(eh-89.8)*t_,.004*ss(0,.1,t_)+.018*ss(.10,.45,t_),t_*.84,1.,ss(.1,.5,t_))
    T=t[None]*np.ones((n,1));M.grid(np.stack(rows,1),np.stack(uv,1),np.stack(ao,1),'뒷머리',ss(.45,1,T)**1.4*.8,1)
back()
PX=.0028      # 그림 한 화소 ≈ 이만큼의 각도(끝단 갈래 길이)
CT=lambda *q:[(a_,b_*PX) for a_,b_ in q]
kt=dict(zs=.0,z0=-.0006,layer=1,low=.0,bulge=.014,edge=.017,nr=46,nc=13,wrap=.032,root=.0,grow=.006,el=(38,2),sk=0.,wr=.35,tk=.45,mt=1,top=.55)
def TE(*q):      # 갈래: (자리, 파임) — 갈래마다 볼록하게 내려왔다가 다음 갈래 앞에서 파인다
    o=[(0,0)];x0=0.
    for x_,g_ in q+((1,0),):
        w_=x_-x0
        if g_ or x_==1:o+=[(x0+w_*.30,2.5 if x0 else 1.5),(x0+w_*.68,-.22*g_ if g_ else 1.5)]
        o+=[(x_,-g_)] if x_<1 else [(1,0)]
        if x_<1:o+=[(x_+.022,-.35*g_)]
        x0=x_+.022
    return CT(*o)
TW=CT((0,0),(.10,4),(.30,5),(.50,-1),(.655,-15),(.68,-5),(.80,-3),(.92,-6),(1,0));TX=CT((0,0),(.08,3),(.17,0),(.245,-10),(.27,2),(.42,7),(.62,3),(.80,-8),(1,0))
def strand(name,A,B,ta,tb,cut=TW,off=0.,**k):      # A: 긴 쪽 골, B: 짧은 쪽 골(점 수 같게), ta·tb: 끝단 양 모서리
    rib=k.pop('rib',((.5,.0026,.10),));ra,rb=k.pop('rt',(CR,CR))
    petal(M,H,name,ra+list(A)+[ta],rb+list(B)+[tb],None,off=off,**{**dict(kt,cut=cut,rib=rib),**k})
fe,g_1,g_0=SH(*FE[:-3])+[un(np.array([(a_-448)*K_,yp(y_),zp(b_)])-HO) for a_,b_,y_ in((742,384,574),(718,370,634))],SH(*G1),SH(G1[0],(394,155),(424,240),(448,325),*G1[3:]);l3,l2,l1,r1,r2,r3=(BH(*q) for q in(L3,L2,L1,R1,R2,R3))
strand('뒤3L',l2,l1,BH((252,664))[0],BH((322,626))[0]);strand('뒤3R',r2,r1,BH((520,662))[0],BH((462,626))[0],TX)
strand('뒤0',l1,r1,BH((321,632))[0],BH((462,630))[0],CT((0,0),(.21,26),(.245,12),(.48,33),(.73,13),(.765,27),(1,0)),nc=15,off=.001)
strand('뒤2L',l3,l2,BH((172,674))[0],BH((247,628))[0],TX);strand('뒤2R',r3,r2,BH((611,672))[0],BH((522,630))[0],TX)
strand('뒤1L',g_1,l3,SH((445,687))[0],BH((171,634))[0]);strand('뒤1R',mx(g_1),r3,mx(SH((446,685)))[0],BH((611,636))[0],TX)
E0=CT((0,2),(.16,-2),(.45,-6),(.80,-4),(1,0))
FT=un(np.array([(683-448)*K_,yp(694),zp(352)])-HO)
strand('뒤0L',fe,g_0,FT,SH((452,652))[0],E0,off=.001,el=(24,-10),tk=.85,rt=(RT(-.02),CR));strand('뒤0R',mx(fe),mx(g_0),mx([FT])[0],mx(SH((452,654)))[0],E0,off=.001,el=(24,-10),tk=.85,rt=(RT(-.02),CR))
# 귀 뒤 안쪽에서 층층이 내려오는 가닥(앞에서 보면 뒷머리 속을 채운다)
for m,t in((1,'L'),(-1,'R')):
    s=(lambda L:L) if m>0 else mx
    for k_,(x0,x1,y0,y1,of) in enumerate(((404,452,686,668,-.030),(446,496,670,660,-.052),(490,544,662,652,-.060))):
        sh=lambda x,y:SH((x+14,400),(x+12,480),(x+4,560),(x-8,620),(x-18,y));petal(M,H,'뒤속%d'%k_+t,s(sh(x0,y0)),s(sh(x1,y1)),None,**dict(kt,off=of,el=None,top=0.,cut=CT((0,-7),(.18,-1),(.42,3),(.74,-1),(1,-8)),nr=30,nc=11,wrap=.040,bulge=.036,edge=.03,rib=(),z0=0.))
# ---- 귀 뒤로 쓸어 넘긴 옆(옆 그림의 결 네 줄). 왼쪽은 앞가닥 밑에서 나오고 오른쪽은 정수리에서 바로 내려온다
kw=dict(layer=2,low=.0,bulge=.015,edge=.020,nr=36,nc=9,wrap=.022,root=.0,grow=.012,el=(26,2),zs=.0,z0=-.0006,sk=0.,wr=.35,tk=.8,top=.55)
UN=[(282,82),(212,140),(188,200),(188,255)]
LL=[UN+[(212,325),(258,382),(310,418),(360,440),(412,449)],UN[:3]+[(202,250),(236,312),(280,362),(330,402),(378,426),(424,438)],[(290,82),(228,140),(216,195),(238,262),(282,325),(330,372),(376,403),(416,420),(440,428)],[(305,82),(272,140),(276,200),(305,265),(345,325),(385,368),(418,393),(440,405),(455,412)]]
LR=[[(272,82),(190,140),(152,200),(148,262),(172,325),(232,384),(300,420),(358,440),(412,449)],[(282,82),(222,140),(196,200),(200,255),(230,312),(278,362),(330,402),(378,426),(424,438)],[(294,82),(252,140),(240,195),(256,262),(294,325),(338,372),(380,403),(416,420),(440,428)],[(308,82),(284,140),(286,200),(312,265),(350,325),(388,368),(420,393),(440,405),(455,412)]]
Lc=[(340,80),(355,130),(385,190),(410,250),(434,310),(446,350),(452,380),(456,400),(458,415)]
LO=[(300,464),(345,466),(385,458),(415,456)]
for m,t,LN in((1,'L',LL),(-1,'R',LR)):
    s=(lambda L:L) if m>0 else mx
    petal(M,H2,'옆쓸5'+t,s(RT(0.01)+S(*LN[3])),s(RT(-0.02)+S(*Lc)),s(S((462,410)))[0],**dict(kw,off=-.007,z0=-.0006,bulge=.004,rib=()))
    petal(M,H2,'옆쓸4'+t,s(RT(0.026)+S(*LN[2])),s(RT(0.01)+S(*LN[3])),s(S((462,424)))[0],**dict(kw,off=-.004,z0=-.0006,bulge=.008))
    petal(M,H2,'옆쓸3'+t,s(RT(0.04)+S(*LN[1])),s(RT(0.026)+S(*LN[2])),s(S((462,440)))[0],**dict(kw,off=-.002,z0=-.0006))
    petal(M,H2,'옆쓸2'+t,s(RT(0.052)+S(*LN[0])),s(RT(0.04)+S(*LN[1])),s(S((460,449)))[0],**dict(kw,off=.0,z0=-.0006))
    fe_=F((438,85),(460,150),(490,238),(548,288),(600,335),(645,382)) if m>0 else F((424,85),(388,150),(324,243),(282,300),(250,360),(234,420))
    petal(M,H2,'옆쓸1'+t,RT(.075)+fe_+s(S((250,452),*LO)),s(RT(.052)+S(*LN[0])),s(S((455,457)))[0],**dict(kw,off=.002,nc=13,rib=((.45,.0022,.10),)))
petal(M,H2,'옆쓸구렛L',S((262,380),(276,440),(288,482),(297,498)),S((345,400),(348,440),(338,482),(328,498)),None,**dict(kw,off=-.007,nr=28,nc=11,grow=.0,el=None,top=0.,cut=CT((0,-11),(.16,-3),(.5,6),(.84,-3),(1,-11))))
petal(M,H2,'옆쓸구렛R',F((262,335),(243,390),(233,436),(228,470),(221,491)),F((196,350),(188,410),(191,455),(200,482),(210,496)),None,**dict(kw,off=-.001,nr=28,nc=11,grow=.0,el=None,top=0.,cut=CT((0,-9),(.2,-1),(.5,4),(.8,-1),(1,-9))))
# ---- 앞머리: 폭이 고르고 끝은 가위로 자른 면(앞 그림의 선). 옆에서 봐도 도톰하다
ka=dict(layer=3,low=.0,bulge=.044,edge=.046,nr=42,nc=13,wrap=.030,root=.0,grow=.008,el=(30,8),zs=.0,z0=-.0006,sk=0.,wr=.35,tk=.25,curl=.018,top=.55,rib=())
def bang(name,L,Rr,cut,off,**k):
    up=lambda q:(q[0],q[1]-7*float(ss(280,430,q[1])));L,Rr=[up(q) for q in L],[up(q) for q in Rr];petal(M,H2,name,RT(.085)+F(*L),RT(.085)+F(*Rr),None,**{**ka,'off':off,'cut':CT(*cut),**k})
bang('앞1',[(391,85),(358,150),(316,243),(309,300),(310,360),(316,405),(323,431)],[(415,85),(392,150),(366,240),(350,300),(338,360),(334,405),(337,438)],[(0,-3.5),(.14,-.6),(.5,.6),(.86,-.6),(1,-3.5)],-.018,nc=9)
bang('앞2',[(415,85),(392,150),(366,240),(369,300),(375,360),(382,410),(388,444)],[(436,85),(424,150),(412,240),(410,300),(410,360),(411,410),(413,440)],[(0,-3.5),(.14,-.6),(.5,.6),(.86,-.6),(1,-3.5)],-.014,nc=13)
bang('앞3',[(436,85),(424,150),(412,240),(414,300),(422,350),(436,398),(449,428)],[(456,85),(446,150),(441,240),(444,300),(449,355),(456,400),(463,440)],[(0,-3.5),(.14,-.6),(.5,.6),(.86,-.6),(1,-3.5)],-.017,nc=9)
bang('앞4',[(456,85),(446,150),(443,240),(464,300),(500,355),(542,398),(570,418)],[(486,85),(490,150),(496,240),(507,295),(530,345),(558,383),(584,406)],[(0,-3.5),(.14,-.6),(.5,.6),(.86,-.6),(1,-3.5)],-.012,nc=13)
# ---- 귀 앞으로 떨어지는 가닥(그림처럼 한쪽만): 정수리에서 그대로 내려온다. 아래쪽은 앞 그림의 x와 옆 그림의 z를 함께 쓴다
Q3=lambda *P:[un(np.array([(a_-448)*K_,yp(y_),zp(b_)])-HO) for a_,b_,y_ in P]
kl=dict(layer=4,low=.0,bulge=.015,edge=.016,nr=48,nc=11,wrap=.034,root=.0,grow=.008,el=(24,0),zs=.0,z0=-.0006,sk=0.,wr=.35,tk=.3,curl=.0,top=.55,rib=((.38,.0026,.07),(.70,.0020,.06)))
petal(M,H2,'앞옆L',RT(.062)+S((262,82),(180,140),(158,200),(156,260),(160,320),(163,390))+Q3((654,166,460),(656,170,530),(654,174,600),(648,177,680),(634,178,752)),RT(.045)+S((292,82),(232,140),(214,200),(208,260),(208,330),(208,400))+Q3((700,210,465),(700,210,530),(690,205,600),(670,197,680),(644,188,754)),None,**dict(kl,off=.008,tilt=-.022,edge=.014,wrap=.040,tr=(80,56),el=(50,18),grow=.010,rib=((.5,.0024,.09),),cut=CT((0,-5),(.3,1),(.7,1),(1,-6))))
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
wd=np.where(np.array([n[0] in '앞옆' for n in nk])[K[bv]],.0,.0014)*ss(1.26,1.36,yb)*(1-ss(c0[1]-.004,c0[1]-.0005,yb));V[bv]=V[bv]-un(V[bv]-np.array([0,1.0,0]))*wd[:,None]
n_=z['N'];lo_=n_[:,1]<-.28;n_[lo_]=un(np.stack([n_[lo_,0],np.full(lo_.sum(),-.28)*np.linalg.norm(n_[lo_][:,[0,2]],axis=1).clip(.25,1),n_[lo_,2]],1));z['N']=n_      # 밑을 보는 면이 새까만 줄이 되지 않게
import opt;z=opt.cull(z)
# ---- 넣기: 색·그림은 보브컷과 같다
nm=[str(n) for n in z['names']];is_=lambda f:np.array([f(n) for n in nm])[z['K']];tk=is_(lambda n:n.endswith('_턱'))
a=1-.40*np.clip((z['AO']-.35)/.6,0,1);a=np.where(is_(lambda n:n.startswith('밑머리')),a*.92,a);a=np.where(tk,np.maximum(a,.90),a);a=np.where(is_(lambda n:n=='뒷머리'),(1-(1-a)*.55)*.80,a);a=np.where(is_(lambda n:n.startswith('뒤사')),a*.86,a)
a=np.where(tk&is_(lambda n:n[0]=='뒤'),a*(1-.26*np.clip((z['UV'][:,1]-.45)/.35,0,1)),a);a=np.where((z['A']<.95)&is_(lambda n:n=='뒷머리' or n.startswith('뒤') and n.endswith('_턱')),.70,a)
a=np.where(tk&is_(lambda n:n.startswith(('앞','옆쓸'))),np.maximum(a,.96),a)
b=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();J=json.load(open(SRC));B=next(h for h in J['hairs'] if h['id']=='bob')
h=dict(B);h.update(ec=1,id='seethru',name='시스루단발',inn='',p=b(np.round(z['V']*16384).astype('<i2')),n=b(np.round(z['N']*127).astype('i1')),i=b(z['F'].astype('<u2')),uv=b(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(z['SW'],0,1)*255)),k=b(z['K'].astype('u1')),ao=b(np.uint8(np.clip(a,0,1)*250)),lk=[])
J['hairs']=[x for x in J['hairs'] if x['id']!='seethru']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False);V=z['V'];print('점',len(V),'삼각형',len(z['F']),V.min(0).round(3),V.max(0).round(3))
