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
B_=[(42,400),(50,480),(62,545),(90,598),(145,657),(210,700),(290,737),(370,756),(420,760),(480,752),(540,734),(595,700),(630,664),(655,628),(690,585),(720,555)]
F_=[(42,390),(50,330),(66,275),(90,228),(125,188),(180,131),(240,97),(310,86),(360,91),(420,104),(480,115),(540,140),(600,170),(660,200),(720,230)]
X_=[(42,0),(47,70),(60,135),(85,186),(120,230),(180,273),(240,303),(300,317),(360,312),(430,296),(480,286),(540,274),(590,256),(630,238),(660,222),(690,204),(720,186)]
_py=np.linspace(42,720,70);Y=yp(_py)[::-1]
def itp(L,f=lambda v:v*K_):L=np.array(L,float);v=PC(L[:,0],f(L[:,1]))(_py);v[1:-1]=g1(v,1.0,mode='nearest')[1:-1];v=np.maximum(v-.010*ss(42,90,_py),0);v[0]=0;return v[::-1]      # 가닥 배가 부푸는 만큼 미리 뺀다
XW,ZB,ZF,X2=itp(W_),itp(B_,lambda v:-zp(v)),itp(F_,lambda v:zp(v)),itp(X_)
H=Hull(Y,ZF,ZB,XW,n=2.12);H2=Hull(Y,ZF,ZB,X2,n=2.12)
_A,_E=np.meshgrid(np.linspace(-180,180,361),np.linspace(-60,90,301));_R=R(dirv(_A.ravel(),_E.ravel())).reshape(_A.shape)
for h_ in(H,H2):
    _m=_R+.030*ss(-25,10,_E)+.010;_k=.010;h_.T=_G(_k*np.logaddexp(h_.T/_k,_m/_k),(4,4),mode=('nearest','wrap'));h_.T[-6:]=h_.T[-6:].mean(1)[:,None]
_b=np.clip(ss(72,100,np.abs(_A))*ss(-20,2,_E)+ss(20,42,_E),0,1);H2.T=_G(H2.T*(1-_b)+H.T*_b,(5,5),mode=('nearest','wrap'));H2.T[-6:]=H.T[-6:]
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
CR=[un(np.array([0.,1.,-.06]))]      # 가마
M=Mesh()
# ---- 두피 바탕
hem=[(0,21),(14,21),(28,18),(40,11),(50,5),(58,-3),(64,-12),(72,-13),(82,-10),(92,-10),(100,-16),(108,-28),(120,-34),(150,-37),(180,-38)]
def base():
    c=curve(dirv(*np.array(hem,float).T),70);a,e=azel(c);a=np.abs(a);a[0]=0;a[-1]=180;rows=[];uv=[];ao=[]
    for f_,up,aa in((.0,.0006,.8),(.02,.004,.82),(.06,.009,.85),(.12,.012,.88),(.20,.014,.9),(.30,.015,.9),(.42,.016,.9),(.55,.017,.9),(.68,.017,.9),(.80,.017,.9),(.90,.017,.9),(.9995,.017,.9)):
        d=dirv(a,e+(90-e)*f_);d[0,0]=0;d[-1,0]=0;d=un(d);w=ss(.12,.5,f_);hh=np.minimum(H(d),H2(d))-.026+.012*ss(45,62,e+(90-e)*f_)+.0090*ss(62,78,e+(90-e)*f_);rows.append(HO+d*((R(d)+up)*(1-w)+np.maximum(hh,R(d)+up)*w)[:,None]);uv.append(np.stack([.5+0*a,.9+0*a],-1));ao.append(aa+0*a)
    for m in(1,-1):M.grid(np.stack(rows,1)*[m,1,1],np.stack(uv,1),np.stack(ao,1),'밑머리'+'LR'[m<0],0*np.stack(ao,1),0)
base()
# ---- 뒷머리: 앞 가장자리와 골은 옆·뒤 그림에서 딴 선
FE=[(300,75),(330,170),(358,262),(382,370),(394,460),(401,540),(397,610)]      # 귀 뒤 앞선(옆 그림)
G1=[(362,80),(420,225),(458,370),(472,480),(472,560),(463,615)]
L3=[(180,140),(120,265),(105,380),(114,480),(140,570),(165,618)];L2=[(262,112),(205,212),(182,350),(188,460),(214,552),(243,612)];L1=[(352,92),(312,215),(297,370),(301,490),(313,580),(320,622)]
R1=[(432,95),(470,218),(487,372),(483,490),(472,575),(463,620)];R2=[(515,118),(560,240),(578,370),(571,478),(548,565),(520,618)];R3=[(607,150),(652,275),(666,385),(657,480),(634,565),(606,622)]
_x=np.linspace(-70,90,321);_d=np.array([[float(q[0]) for q in azel(d[None])] for d in SH(*FE)]);_o=np.argsort(_d[:,1]);_ya=g1(np.interp(_x,_d[_o,1],_d[_o,0]),10,mode='nearest');A0=lambda e:np.interp(e,_x,_ya)
def elof(az,y):
    lo=np.full(len(az),-70.);hi=np.full(len(az),10.)
    for _ in range(26):
        m=(lo+hi)/2;d=dirv(az,m);p=HO[1]+d[:,1]*H(d);lo=np.where(p<y,m,lo);hi=np.where(p<y,hi,m)
    return (lo+hi)/2
def back(nr=26,n=81):      # 받침 한 장: 가닥 사이로 속이 비지 않게. 끝은 가닥보다 짧다
    s1=np.linspace(0,1,n);a_=90+s1*180;eh=elof(np.where(a_>180,a_-360,a_),yp(628)-.006*np.abs(np.sin(np.radians(a_)*6.5)));t=np.linspace(0,1,nr)**.85;rows=[];uv=[];ao=[];fr=np.minimum(s1,1-s1)*180
    def row(e,dp,v,aa,q=1.):
        a0=A0(e)+5;az=a0+(360-2*a0)*s1;d=dirv(az,e);rows.append(HO+d*np.maximum(H(d)-dp-.010*np.exp(-fr/4.)*q,R(d)+.004)[:,None]);uv.append(np.stack([.5+0*a_,np.full(n,v)],-1));ao.append(aa+0*a_)
    for t_ in t:row(89.8+(eh-89.8)*t_,.004*ss(0,.1,t_)+.018*ss(.10,.45,t_),t_*.84,1.,ss(.1,.5,t_))
    for up,inn,aa in((1,.010,.8),(4,.026,.7),(10,.040,.66),(18,.050,.64),(28,.058,.62),(38,.062,.62)):row(eh+up,.018+inn,.97,aa)
    T=np.r_[t,np.ones(6)][None]*np.ones((n,1));M.grid(np.stack(rows,1),np.stack(uv,1),np.stack(ao,1),'뒷머리',ss(.45,1,T)**1.4*.8,1)
back()
kt=dict(zs=.0,z0=-.0004,layer=1,low=.0,bulge=.015,edge=.017,nr=34,nc=13,wrap=.024,root=.0,grow=.006,el=(36,0),sk=0.,wr=.35,tk=.8,mt=1,rib=((.34,.0022,.07),(.68,.0018,.07)))
def strand(name,A,B,notch,tip,off=0.,bow=.30,**k):
    """A: 길게 내려오는 쪽 골, B: 반대쪽 골(위→아래, 점 수 같게). notch: B 쪽 끝단 모서리, tip: A 쪽 뾰족한 끝. 끝단은 notch→tip을 잇는 반듯한(살짝 볼록한) 선"""
    a=un(np.asarray(A[-1]));nt=np.asarray(notch);tp=np.asarray(tip);u_=np.array([.0,.30,.58,.80,.93])
    lo=[un(nt*(1-q)+tp*q-np.array([0,1.,0])*np.sin(np.pi*q)*np.linalg.norm(nt-tp)*bow*.3) for q in u_];up=[un(a*(1-q)+tp*q) for q in(.18,.45,.68,.86,.96)]
    petal(M,H,name,CR+list(A)+up,CR+list(B)+lo,tip,off=off,**{**kt,**k})
fe,g_1=SH(*FE[:-1]),SH(*G1);l3,l2,l1,r1,r2,r3=(BH(*q) for q in(L3,L2,L1,R1,R2,R3))
strand('뒤3L',l2,l1,BH((320,630))[0],BH((247,654))[0]);strand('뒤3R',r2,r1,BH((464,628))[0],BH((526,656))[0])
strand('뒤0',l1,r1,BH((462,630))[0],BH((378,664))[0],bow=.5,nc=15,off=.001)
strand('뒤2L',l3,l2,BH((246,626))[0],BH((172,666))[0]);strand('뒤2R',r3,r2,BH((524,630))[0],BH((612,664))[0])
strand('뒤1L',g_1,l3,BH((178,634))[0],SH((449,680))[0]);strand('뒤1R',mx(g_1),r3,BH((606,634))[0],mx(SH((449,682)))[0])
strand('뒤0L',fe,g_1,SH((456,644))[0],SH((377,686))[0],off=.001,el=(16,-14));strand('뒤0R',mx(fe),mx(g_1),mx(SH((456,646)))[0],mx(SH((377,684)))[0],off=.001,el=(16,-14))
# ---- 귀 뒤로 쓸어 넘긴 옆(옆 그림의 결). 앞 가장자리는 앞 그림의 이마선
kw=dict(layer=2,low=.0,bulge=.012,edge=.014,nr=34,nc=11,wrap=.020,root=.0,grow=.016,el=(24,2),zs=.0,z0=-.0016,sk=0.,wr=.35,tk=.8,rib=((.35,.0016,.08),(.68,.0014,.08)))
La=[(300,80),(225,140),(194,200),(194,270),(212,330),(250,380),(305,418),(355,438),(400,447)];Lb=[(310,82),(245,140),(210,200),(210,255),(236,312),(284,365),(335,402),(380,425),(420,437)];Lc=[(345,80),(378,160),(408,250),(432,330),(446,390),(452,415)]
LO=[(300,464),(345,466),(385,458),(415,456)]
for m,t in((1,'L'),(-1,'R')):
    s=(lambda L:L) if m>0 else mx
    petal(M,H2,'옆쓸3'+t,s(CR+S(*Lb[:-3],(330,418),(378,446),(420,456))),s(CR+S(*Lc)),s(S((458,442)))[0],**dict(kw,off=-.007,z0=-.0036,bulge=.005,nc=17,rib=((.14,.0040,.040),(.30,.0036,.045))))
    petal(M,H2,'옆쓸2'+t,s(CR+S(*La)),s(CR+S(*Lb)),s(S((455,447)))[0],**dict(kw,off=.0,z0=-.0024))
    fe_=F((462,85),(474,150),(490,238),(548,288),(600,335),(645,382)) if m>0 else F((402,85),(374,150),(324,243),(282,300),(250,360),(234,420))
    petal(M,H2,'옆쓸1'+t,CR+fe_+s(S((250,452),*LO)),s(CR+S(*La)),s(S((455,455)))[0],**dict(kw,off=-.002))
petal(M,H2,'옆쓸구렛L',S((262,380),(280,440),(292,478)),S((345,400),(345,440),(334,478)),S((311,503))[0],**dict(kw,off=-.009,nr=28,nc=9,grow=.0,el=None,rib=()))
petal(M,H2,'옆쓸구렛R',CR+F((391,85),(368,150),(316,243),(280,300),(250,360),(231,420),(225,470)),CR+F((372,85),(330,150),(250,243),(210,310),(190,370),(184,430),(194,482)),F((231,509))[0],**dict(kw,off=.006,nc=9,z0=-.0008))
# ---- 앞머리: 폭이 고르다가 끝에서만 모인다(앞 그림의 선)
ka=dict(layer=3,low=.0,bulge=.015,edge=.016,nr=40,nc=11,wrap=.018,root=.0,grow=.008,el=(28,8),zs=.0,z0=.0,sk=0.,wr=.35,tk=.8,curl=.006,rib=((.45,.0022,.10),))
def bang(name,L,Rr,tip,off,**k):
    up=lambda q:(q[0],q[1]-11*float(ss(280,430,q[1])));L,Rr,tip=[up(q) for q in L],[up(q) for q in Rr],up(tip);petal(M,H2,name,CR+F(*L),CR+F(*Rr),F(tip)[0],**{**ka,'off':off,**k})
bang('앞1',[(391,85),(358,150),(316,243),(309,300),(310,360),(319,412),(325,432)],[(415,85),(392,150),(366,240),(350,300),(338,360),(334,405),(333,428)],(330,439),.002)
bang('앞2',[(415,85),(392,150),(366,240),(369,300),(375,360),(384,412),(390,440)],[(436,85),(424,150),(412,240),(410,300),(410,360),(412,412),(412,442)],(401,446),.007)
bang('앞3',[(436,85),(424,150),(412,240),(414,300),(422,350),(438,398),(452,430)],[(456,85),(446,150),(441,240),(444,300),(449,355),(456,400),(461,428)],(460,439),.004)
bang('앞4',[(456,85),(446,150),(443,240),(464,300),(500,355),(545,398),(572,414)],[(486,85),(490,150),(496,240),(507,295),(530,345),(560,385),(580,408)],(584,417),.008)
# ---- 귀 앞으로 떨어지는 가닥(그림처럼 한쪽만). 아래쪽은 앞 그림의 x와 옆 그림의 z를 함께 쓴다
Q3=lambda *P:[un(np.array([(a_-448)*K_,yp(y_),zp(b_)])-HO) for a_,b_,y_ in P]
kl=dict(layer=4,low=.0,bulge=.014,edge=.016,nr=46,nc=11,wrap=.020,root=.0,grow=.006,el=(32,-6),zs=.0,z0=-.0034,sk=0.,wr=.35,tk=.8,curl=.0,rib=((.5,.0024,.10),))
petal(M,H2,'앞옆L',CR+S((275,82),(205,140),(184,190),(170,255),(174,320),(188,390))+Q3((652,190,460),(652,196,530),(646,200,590),(626,204,642)),CR+S((283,82),(210,140),(194,190),(206,255),(224,330),(240,400))+Q3((702,238,465),(698,240,530),(680,234,595),(646,222,648)),Q3((608,210,674))[0],**dict(kl,off=.010))
z=finish(M,H,H2=H2,crown=(CR[0],.42,.12))
# 가마 꼭짓점을 한 점으로 모으고, 정수리에서 가닥 가장자리를 이웃 속으로 살짝 묻는다(들린 밑면이 검은 선으로 비치지 않게)
from collections import Counter as _C
V=z['V'];K=z['K'];nk=np.array([str(n) for n in z['names']]);c0=HO+CR[0]*H2(CR[0][None])[0];ot=np.array([n[0] in '뒤앞옆' and not n.endswith('_턱') and not n.startswith('뒤사') for n in nk])[K];ap=(np.hypot(V[:,0]-c0[0],V[:,2]-c0[2])<.006)&(V[:,1]>c0[1]-.02)&ot;V[ap]=[c0[0],V[ap][:,1].max(),c0[2]]
top=np.array([n[0] in '뒤앞옆' and not n.startswith(('뒷','뒤사','옆쓸구렛L')) and not n.endswith('_턱') for n in nk]);ed=_C();vk={};ky=lambda i:(int(K[i]),)+tuple(np.round(V[i]*2e4).astype(int))
for q in z['Q'][top[K[z['Q'][:,0]]]]:
    k=[ky(i) for i in q]
    for i,kk in zip(q,k):vk.setdefault(kk,set()).add(i)
    for a_,b_ in zip(k,k[1:]+k[:1]):
        if a_!=b_:ed[tuple(sorted((a_,b_)))]+=1
bv=sorted({i for e,c in ed.items() if c==1 for kk in e for i in vk[kk]}|set(np.where(np.array([n[0] in '뒤앞옆' and not n.startswith(('뒷','뒤사','옆쓸구렛L')) and n.endswith('_턱') for n in nk])[K])[0]));yb=V[bv][:,1]
wd=np.where(np.array([n[0] in '앞옆' for n in nk])[K[bv]],.0,.0012)*ss(1.26,1.36,yb)*(1-ss(c0[1]-.004,c0[1]-.0005,yb));V[bv]=V[bv]-un(V[bv]-np.array([0,1.0,0]))*wd[:,None]
n_=z['N'];lo_=n_[:,1]<-.28;n_[lo_]=un(np.stack([n_[lo_,0],np.full(lo_.sum(),-.28)*np.linalg.norm(n_[lo_][:,[0,2]],axis=1).clip(.25,1),n_[lo_,2]],1));z['N']=n_      # 밑을 보는 면이 새까만 줄이 되지 않게
import opt;z=opt.cull(z)
# ---- 넣기: 색·그림은 보브컷과 같다
nm=[str(n) for n in z['names']];is_=lambda f:np.array([f(n) for n in nm])[z['K']];tk=is_(lambda n:n.endswith('_턱'))
a=1-.40*np.clip((z['AO']-.35)/.6,0,1);a=np.where(is_(lambda n:n.startswith('밑머리')),a*.92,a);a=np.where(tk,np.maximum(a,.90),a);a=np.where(is_(lambda n:n=='뒷머리'),(1-(1-a)*.55)*.80,a);a=np.where(is_(lambda n:n.startswith('뒤사')),a*.86,a)
a=np.where(tk&is_(lambda n:n[0]=='뒤'),a*(1-.26*np.clip((z['UV'][:,1]-.45)/.35,0,1)),a);a=np.where((z['A']<.95)&is_(lambda n:n=='뒷머리' or n.startswith('뒤') and n.endswith('_턱')),.70,a)
a=np.where(tk&is_(lambda n:n.startswith(('앞옆','옆쓸')))&(z['V'][:,1]>.92),np.maximum(a,.97),a)
b=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();J=json.load(open(SRC));B=next(h for h in J['hairs'] if h['id']=='bob')
h=dict(B);h.update(id='seethru',name='시스루단발',inn='',p=b(np.round(z['V']*16384).astype('<i2')),n=b(np.round(z['N']*127).astype('i1')),i=b(z['F'].astype('<u2')),uv=b(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(z['SW'],0,1)*255)),k=b(z['K'].astype('u1')),ao=b(np.uint8(np.clip(a,0,1)*250)),lk=[])
J['hairs']=[x for x in J['hairs'] if x['id']!='seethru']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False);V=z['V'];print('점',len(V),'삼각형',len(z['F']),V.min(0).round(3),V.max(0).round(3))
