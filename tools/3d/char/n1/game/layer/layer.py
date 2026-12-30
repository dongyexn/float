"""레이어드 가르마(5판: 앞머리는 한 장 sheet, 윗머리 뿌리는 한 면 shell). python3 layer.py [n1game.json] [나갈 파일] — 'layer' 하나만 바꾼다.
 선: 시안 스케치(sketch.py)의 골을 따라 딴 것. 숫자는 base.refimg(1000칸)의 화소 앵커이고 그 사이는 골을 따라간다(wire).
 가닥: 댄디컷과 같은 꽃잎 틀 petal()과 값 묶음(아랫단 kw·옆 ku·뒤 kb·윗단 kt), 마무리(finish·cull)와 결 그림도 댄디컷·시스루단발 것 그대로."""
import sys,os,json,base64
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;os.environ['HSRC']=SRC
from sketch import *
from petal import petal as _pt,Mesh,finish,bez,lock
def g2r(k,P):
    P=np.asarray(P,float).reshape(-1,2);x,y=P[:,0],P[:,1]
    if k=='top':t=CAM['top'];return np.stack([(x-500)/t['s']+t['u0'],(y-50-t['v1'])/t['s']+t['v0']],-1)
    return np.stack([(x-50-CAM['sx'])/S_+78 if k=='side' else (x-500)/S_+(491 if k=='front' else 490),(y-640)/S_+655],-1)
def sm(L,tip,n=5):
    """가장자리 한 줄을 고르게 나눠 한 곡선으로(손·골에서 딴 점의 떨림이 접힘으로 남지 않게)"""
    P=np.asarray(list(L)+[tip],float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];P=P[np.r_[True,np.diff(l)>1e-5]];l=np.unique(l) if len(P)==len(l) else np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    q=un(np.stack([np.interp(np.linspace(0,l[-1],40),l,P[:,i]) for i in range(3)],1));return bez(q,n,14)[:-1]
def HB(d):
    """우리 두상은 이마가 시안보다 앞으로 나와 있다. 시안 겉선만 맞추면 앞머리 두께가 절반이라, 이마 앞을 그만큼 앞으로 띄운다(겉선 맞춤 때는 끈다)"""
    a,e=azel(d);return H(d)+(0 if os.environ.get('FITONLY') and not os.environ.get('BUMP') else .028)*np.exp(-np.where(e>4,(e-4)/30,(e-4)/52)**2)*np.clip(np.cos(np.radians(np.clip(np.abs(a),0,90))),0,1)**1.6
RK=dict(윗0=1,윗1=2,옆2=3,옆3=4,뒤3=1,뒤2=2,뒤1=3,뒤0=0)
def shell(k,px=None,w0=.10,w1=.42):
    """가르마 쪽은 가닥마다 따로 솟지 않고 한 면(HB)에서 함께 나온다. 내려오면서 층이 벌어진다"""
    def f(P,q):
        t=np.linspace(0,1,len(P))[:,None];v=P-HO;r=np.linalg.norm(v,axis=-1);d=v/r[...,None];w=ss(w0,w1,t);P=HO+d*((HB(d)+.0026*k-(.0045+.0026*k)*np.abs(2*q-1)**5)*(1-w)+r*w)[...,None];return P if px is None else px(P,q)
    return f
def petal(M,H,name,L,Rr,tip,ov=(0,0),**k):
    """ov: 이웃 밑에 깔리는 쪽 가장자리(왼·오른)를 그만큼 더 넓혀 틈을 없앤다. 겉에 드러난 가장자리는 스케치 선 그대로"""
    if name[:-1] in RK or name in RK:k['px']=shell(RK.get(name,RK.get(name[:-1])),k.get('px'),*((.06,.32) if name.startswith('윗0') else (.14,.60) if name[0]=='뒤' else (.10,.42)));k.update(root=0.,sk=0.)
    a,b=np.array(sm(L,tip)),np.array(sm(Rr,tip));t=np.linspace(0,1,len(a)+1)[:-1];g=(ss(0,.12,t)*ss(1,.62,t))[:,None];x=un(a-b);P=_pt(M,HB if H is globals()['H'] else H,name,list(un(a+x*g*ov[0])),list(un(b-x*g*ov[1])),tip,**k)
    n=len(P);t=np.r_[np.linspace(0,1,n),np.linspace(1,0,n)[1:]];V=M.V[-1].reshape(len(t),-1,3);sh='shell' in getattr(k.get('px'),'__qualname__','');V[:]=V[:,:1]+(V-V[:,:1])*((1-.85*ss(.72,1,t))*(ss(.16,.42,t) if sh else 1))[:,None,None];V[:,1:]-=0 if sh else un(V[:,1:]-HO)*(.014*(1-ss(.12,.34,t)))[:,None,None];return P      # 끝은 얇고 뾰족하게(안으로 만 턱이 끝에서 꺾여 보이지 않게)
WL=[]      # 딴 선(그림마다) — overlay.py가 겹쳐 그린다
def ln(k,P,w=True):
    q=wire(k,P) if w and len(P)>1 else np.asarray(P,float);WL.append((k,q));return pk(k,g2r(k,q))
F=lambda *P:ln('front',P);S=lambda *P:ln('side',P);B=lambda *P:ln('back',P)
f=lambda *P:ln('front',P,0);s_=lambda *P:ln('side',P,0);b_=lambda *P:ln('back',P,0)      # 골이 없는 자리는 그대로
HS=lambda d:R(d)+.034      # 구렛나루가 놓이는 면(살갗 바로 위)
gs=lambda *P:list(pick('side',g2r('side',P)));gk=lambda *P:list(pick('side',g2r('side',P),HS))      # 게임 옆 화면 자리 그대로(우리 귀 앞에 맞춘다)
mx=lambda L:[np.asarray(d)*[-1,1,1] for d in L]
RT=lambda e,s=1:[un(np.array([0.*s,np.sin(np.radians(e)),np.cos(np.radians(e))]))]
_fe=lambda y:float(azel(pick('front',g2r('front',[(500,y)]))[0])[1]);rf=lambda y,m=1:RT(_fe(y),m)
G1L,G1R,G2_,G3,G4,G5,G6,G7=_fe(208),_fe(208),51,67.3,89.5,100,110,117
M=Mesh()
# ---- 값 묶음: hair/dandy/dandy.py의 kw·ku·kb·kt
kw=dict(layer=1,low=.30,wrap=.016,root=.030,off=-.016,bulge=.016,edge=.016,nr=22,nc=8)
ku=dict(layer=2,off=.002,bulge=.016,edge=.013,nr=34,nc=11,low=.20,flare=.002,sk=.010,root=.006,grow=.022,wrap=.022,et=(.02,.30))
kb=dict(ku,off=.003,bulge=.022,edge=.022,wrap=.028,grow=.020,flare=.006,nr=30,nc=11)
kt=dict(layer=3,off=.004,bulge=.016,edge=.013,nr=34,nc=11,wrap=.022,grow=.016,low=.20,sk=.010,root=.006,et=(.02,.30))
ka=dict(layer=1,off=-.010,bulge=.012,edge=.017,nr=28,nc=11,wrap=.036,grow=.012,et=(.05,.45),low=.0,sk=.004,root=.008)
# ---- 두피 바탕(지난 판과 같은 이마선·귀 둘레·목덜미 톱니)
def cap(nr=20,n=121):
        hs=Hull(RS+.012);f_=np.array([[float(q) for q in azel(d)] for d in pick('front',[(491,398),(520,394),(552,392)],hs)])
        HL=np.vstack([[[0,f_[0,1]],[9,f_[1,1]],[16,f_[2,1]+1.]],[[26,18],[38,8],[48,-2],[56,-11],[61,-17],[65,-20],[71,-19],[78,-18],[83,-22],[86,-34],[88,-43],[91,-49.5],[94,-52],[110,-56],[126,-63.5],[134,-62.5],[144,-73],[154,-69.5],[168,-78],[180,-73.5]]])
        az=np.linspace(-180,180,n*2-1);e0=np.interp(np.abs(az),HL[:,0],HL[:,1]);t=np.linspace(0,1,nr)**1.1;P=[];bk=ss(100,135,np.abs(az))
        for t_ in t:
            e=89.5+(e0-89.5)*t_;d=dirv(az,e);th=.009+bk*(.026*ss(1.01,.80,t_)+.004);rc=np.maximum(np.minimum(R(d)+th,H(d)-.050),R(d)+.008);c_=np.exp(-(az/9.)**2)*ss(1.,.80,t_);P.append(HO+d*(rc*(1-c_)+np.maximum(HB(d)-.020,rc)*c_)[:,None])      # 가르마 밑 이마선 안쪽은 앞머리 바로 밑까지 올라온다
        P=np.stack(P,0);e=P[-1];P=np.concatenate([P,(HO+un(e-HO)*(R(un(e-HO))-.006)[:,None])[None]],0)
        M.grid(P,np.full(P.shape[:2]+(2,),.86),np.full(P.shape[:2],.9),'밑머리',np.zeros(P.shape[:2]),0)
cap()
def lift(A,a,b):      # 끝 쪽만 A만큼 밖으로(음수면 뿌리 쪽을 안으로 묻는다)
    def f(P,q):t=np.linspace(0,1,len(P))[:,None,None];v=P-HO;return P+un(v)*(A*ss(a,b,t) if A>0 else A*(1-ss(a,b,t)))
    return f
# ---- 아랫단: 구렛나루 → 귀 위 → 뒤
for m,t in((1,'L'),(-1,'R')):
    s=(lambda L:L) if m>0 else mx
    petal(M,H,'밑0'+t,s(RT(50)+gs((250,260),(262,420),(290,530))),s(RT(66)+gs((430,260),(425,420),(395,520))),s(gs((340,585)))[0],**dict(kw,off=-.021,sw=.3))
    petal(M,HS,'귀앞'+t,s(gk((236,420),(240,520),(252,590),(264,630))),s(gk((350,430),(335,540),(315,612),(297,646))),s(gk((279,670)))[0],**dict(kw,off=-.004,bulge=.012,edge=.010,low=.0,sw=.3,px=lift(-.022,.45,.80)))
    petal(M,HS,'구렛'+t,s(gk((288,430),(294,540),(307,622),(320,670))),s(gk((475,440),(470,550),(440,630),(388,682))),s(gk((332,712)))[0],**dict(kw,off=.002,bulge=.014,edge=.010,low=.0,sw=.2,nc=9,px=lift(-.022,.45,.80)))
    petal(M,H,'밑1'+t,s(RT(75)+s_((430,300),(482,430))+S((500,520),(529,559),(559,624))),s(RT(88)+s_((560,300))+S((588,494),(599,565),(594,624))),s(s_((576,654)))[0],ov=(0,.07),**dict(kw,sw=.5))
    petal(M,H,'귀위'+t,s(RT(58)+s_((270,260),(320,370))+S((344,435),(365,488),(412,530),(471,559))),s(RT(76)+s_((420,250),(470,350))+S((482,424),(494,500),(520,535))),s(s_((525,555)))[0],ov=(0,.07),**dict(kw,off=-.024,bulge=.014,low=.0,sw=.5,px=lift(.018,.58,.85)))
D=[RT(95)+s_((588,300))+B((150,447),(171,553),(203,629)),RT(100)+b_((205,330))+B((215,471),(235,565),(271,641)),RT(106)+b_((290,330),(300,450))+B((309,553),(335,629),(338,660)),RT(111)+b_((380,330),(382,450))+B((388,547),(406,641),(421,676)),
 RT(111,-1)+b_((620,330),(622,450))+B((618,553),(594,629),(582,671)),RT(106,-1)+b_((715,330),(712,450))+B((700,565),(665,641)),RT(100,-1)+b_((795,330))+B((782,471),(759,582),(729,641)),RT(95,-1)+mx(s_((588,300)))+B((847,447),(824,553),(794,624))]

for n,a,b,t_ in(('밑2L',D[0],D[1],(268,666)),('밑2R',D[7],D[6],(735,666)),('밑3L',D[1],D[2],(338,676)),('밑3R',D[6],D[5],(665,675)),('밑4L',D[2],D[3],(421,697)),('밑4R',D[5],D[4],(588,696))):petal(M,H,n,a,b,b_(t_)[0],**kw)
petal(M,H,'뒤0',RT(104)+b_((420,200),(400,330),(385,450))+B((388,547),(406,641),(450,690)),RT(104,-1)+b_((585,200),(605,330),(600,450))+B((547,565),(529,641),(515,695)),b_((494,719))[0],**dict(kb,off=-.010,bulge=.004,nc=13,grow=.05,low=.12))      # 뒤 가운데는 큰 가닥 하나
# ---- 앞머리: 가르마에서 이마까지 한 장, 끝만 갈라진다(시스루단발의 끝을 자른 앞머리 petal(cut) 틀에 면만 새로 준다)
def leaf(P,n=5):
    """(가로 자리, 화소)로 끝과 갈래를 번갈아 준 것 → 갈래에서 곧게 내려와 끝에서 휘어 만나는 잎 모양 선"""
    o=[]
    for (u0,p0),(u1,p1) in zip(P[:-1],P[1:]):
        a,b=np.array(p0,float),np.array(p1,float);dn=b[1]>a[1];hi,lo=(a,b) if dn else (b,a);c=hi+(lo-hi)*[.22,.62];t=np.arange(n)/n;q=(1-t)[:,None]**2*a+2*(t*(1-t))[:,None]*c+t[:,None]**2*b;o+=[(u0+(u1-u0)*x,tuple(y)) for x,y in zip(t,q)]
    return o+[P[-1]]
def sheet(name,e0,e1,a,b,tips,val,A=.019,In=.020,nc=40,nr=30):
    """a·b: 안쪽·바깥쪽 가장자리(가르마 e0·e1에서 시작), tips: (가로 자리, 화소) 끝단, val: (가로 자리, 깊이, 폭) 갈래에서 위로 이어지는 골"""
    ta,pa=np.array(sm(a[:-1],a[-1])+[a[-1]]),None;tb=np.array(sm(b[:-1],b[-1])+[b[-1]]);U=np.array([q[0] for q in tips]);W=np.array(f(*[q[1] for q in tips]));W[0],W[-1]=ta[-1],tb[-1];cs=np.linspace(0,1,len(ta));v0=np.r_[0,[q[0] for q in val if q[1]>.006],1]
    def px(P,q):
        s_=q[0];t=np.linspace(0,1,len(P));E=np.stack([PC(cs,ta,axis=0)(t),PC(cs,tb,axis=0)(t)]);S1=s_[None,:,None];t_=t[:,None,None]
        ang=np.radians(e0+(e1-e0)*s_);top=np.stack([0*ang,np.sin(ang),np.cos(ang)],1);wb=np.stack([np.interp(s_,U,W[:,i]) for i in range(3)],1);sb=np.stack([g1(np.interp(np.linspace(0,1,201),U,W[:,i]),16,mode='nearest') for i in range(3)],1);sb=np.stack([np.interp(s_,np.linspace(0,1,201),sb[:,i]) for i in range(3)],1);k0=(1-s_)[:,None]*(W[0]-sb[0])+s_[:,None]*(W[-1]-sb[-1]);sb=sb+k0      # 갈래를 뺀 고른 끝선
        D=lambda bt:E[0][:,None]*(1-S1)+E[1][:,None]*S1+top[None]*(1-t_)+bt[None]*t_-((1-S1)*(1-t_)*top[0]+S1*(1-t_)*top[-1]+(1-S1)*t_*bt[0]+S1*t_*bt[-1])
        d=D(sb)+(wb-sb)[None]*ss(.30,1,t)[:,None,None]**1.5;d=un(d)
        i=np.clip(np.searchsorted(v0,s_,side='right')-1,0,len(v0)-2);g=(s_-v0[i])/(v0[i+1]-v0[i]);wd=np.clip((v0[i+1]-v0[i])/.25,.6,1)*np.where(i==len(v0)-2,.45,1);r=HB(d)-.006*ss(.1,.5,t)[:,None]+A*(wd*(1-np.abs(2*g-1)**2.2))[None]*ss(.20,.95,t)[:,None]
        for c,dp,w in val:r=r-dp*np.exp(-((s_[None]-c)/(w*(1.7-.7*ss(.3,.9,t)))[:,None])**2)*ss(.16,.95,t)[:,None]
        r=r-.016*(np.exp(-(s_/.035)**2)+np.exp(-((1-s_)/.05)**2))[None]*ss(.05,.35,t)[:,None]-In*ss(.70,1,t)[:,None]**1.4;return HO+d*np.maximum(r,R(d)+.022)[...,None]
    _pt(M,HB,name,[ta[i] for i in(0,5,10,13)],[tb[i] for i in(0,5,10,13)],None,cut=[(0,0),(1,0)]+[(u,0) for u in U[1:-1]],nr=nr,nc=nc,layer=1,off=0.,bulge=0.,edge=0.,wrap=.034,et=(.05,.45),sk=0.,sw=1.,px=px)
sheet('앞판L',_fe(278),G1L+4,rf(278)+f((513,290),(524,324),(535,363),(542,400),(547,452),(543,528),(528,573)),RT(G1L+4)+f((640,245),(745,335))+gs((262,400),(302,500),(308,594)),
 leaf([(0,(528,573)),(.16,(581,438)),(.27,(612,565)),(.33,(630,532)),(.40,(645,567)),(.50,(671,480)),(.63,(708,568)),(.70,(727,546)),(.86,(785,599)),(1,(822,576))]),
 [(.16,.022,.035),(.33,.010,.03),(.50,.020,.04),(.70,.014,.045)])
sheet('앞판R',_fe(278),G1R+4,rf(278,-1)+f((490,290),(476,324),(465,360),(455,400),(439,452),(436,515),(447,590)),RT(G1R+4,-1)+f((370,205),(280,275))+mx(gs((262,400),(302,500),(308,594))),
 leaf([(0,(447,590)),(.15,(399,512)),(.31,(339,568)),(.39,(330,524)),(.62,(262,585)),(.72,(238,573)),(.86,(200,601)),(1,(170,580))]),
 [(.15,.018,.04),(.39,.020,.04),(.72,.012,.05)])
c1L=F((518,231),(570,240),(647,294),(735,376),(776,447));c1R=F((453,189),(400,206),(329,265),(253,353),(218,418),(206,465))
# ---- 윗단: 가르마에서 차례로 나온다
T=lambda *P:(WL.append(('top',np.array(P,float))),list(pick('top',g2r('top',P))))[1]
b2L=T((590,475),(720,495));b2R=T((400,490),(290,535))      # 위에서 본 골
petal(M,H,'윗0L',RT(G1L)+c1L,RT(44)+f((600,190),(690,240),(760,320),(796,410),(792,465)),f((777,506))[0],ov=(0, 0.05),**dict(kt,off=.008,low=.04,wrap=.012))
petal(M,H,'윗0R',RT(G1R,-1)+c1R,RT(44,-1)+f((430,160),(340,185),(255,260),(200,345),(186,420),(188,460)),f((200,493))[0],ov=(0, 0.05),**dict(kt,off=.008,low=.04,wrap=.012))
t3f=S((400,300),(420,340),(465,394),(506,421));t3b=S((353,88),(406,135),(447,224),(482,318),(512,376))
t4f=s_((400,95),(470,175))+S((529,259),(565,318),(618,388),(671,424));t4b=S((509,82),(565,141),(612,218),(647,306),(676,371),(700,405))
t2f=s_((190,140))+S((242,228),(290,350),(325,405))
petal(M,H,'윗1L',RT(44)+t2f,RT(G2_)+b2L+t3f[:-7]+s_((396,335),(382,385)),s_((352,422))[0],ov=(0,.05),**dict(kt,off=.001))
petal(M,H,'윗1R',RT(44,-1)+mx(t2f),RT(G2_,-1)+b2R+mx(t3f[:-7]+s_((396,335),(382,385))),mx(s_((352,422)))[0],ov=(0,.05),**dict(kt,off=.001))
petal(M,H,'옆2L',RT(G2_)+b2L+t3f,RT(G3)+t3b,s_((551,425))[0],ov=(0,.09),**dict(kt,off=.002));petal(M,H,'옆2R',RT(G2_,-1)+b2R+mx(t3f),RT(G3,-1)+mx(t3b),mx(s_((551,425)))[0],ov=(0,.09),**dict(kt,off=.002))
petal(M,H,'옆3L',RT(G3)+t4f,RT(G4)+t4b,s_((713,428))[0],**ku|dict(off=.001));petal(M,H,'옆3R',RT(G3,-1)+mx(t4f),RT(G4,-1)+mx(t4b),mx(s_((713,428)))[0],**ku|dict(off=.001))
petal(M,H,'뒤3L',RT(G4)+s_((490,110),(530,200),(585,300),(660,392)),RT(G5)+b_((400,95),(320,145),(275,230),(250,330),(238,410)),b_((210,449))[0],ov=(0,.05),**dict(kb,off=-.006,bulge=.014))
petal(M,H,'뒤3R',RT(G4,-1)+mx(s_((490,110),(530,200),(585,300),(660,392))),RT(G5,-1)+b_((620,105),(700,165),(748,260),(762,365),(772,415)),b_((790,450))[0],ov=(0,.05),**dict(kb,off=-.006,bulge=.014))
petal(M,H,'뒤2L',RT(G5-5)+B((412,91),(318,141),(253,206),(212,294),(206,382),(229,465),(265,512)),RT(G6)+b_((430,120),(355,200),(312,290))+B((300,353),(299,418),(306,494)),b_((304,540))[0],ov=(0, 0.05),**dict(kb,off=.004))
petal(M,H,'뒤2R',RT(G5-5,-1)+B((647,118),(729,188),(782,282),(800,376),(759,476)),RT(G6,-1)+b_((570,120),(645,200),(690,290))+B((700,365),(703,435),(702,482)),b_((705,514))[0],ov=(0, 0.05),**dict(kb,off=.004))
petal(M,H,'뒤1L',RT(G6-4)+B((435,118),(365,182),(329,282),(329,376),(365,471),(406,518)),RT(G7)+b_((465,130),(432,220))+B((418,300),(409,359),(421,447),(445,520)),b_((452,540))[0],**dict(kb,off=.007))
petal(M,H,'뒤1R',RT(G6-4,-1)+B((559,100),(624,176),(665,271),(662,365),(629,447)),RT(G7,-1)+b_((530,130),(562,200))+B((582,259),(597,341),(588,435),(580,480)),b_((575,499))[0],**dict(kb,off=.007))
def flick(n,C,v,w=.044,h=.036):
    """옆 위의 뻗친 끝: 시스루단발 lock() 한 가닥. 뿌리는 결 속에 묻히고 끝에서만 밖으로 휘어 나온다"""
    d=np.array(sm(C[:-1],C[-1],3)+[C[-1]]);t=np.linspace(0,1,len(d));q=np.linspace(0,1,24);d=un(np.stack([np.interp(q,t,d[:,i]) for i in range(3)],1));P=HO+d*(HB(d)-h*(1.35-.85*ss(.08,.75,q)))[:,None]+np.asarray(v,float)*(ss(.58,1.05,q)**1.5)[:,None];P[:,1]+=.022*ss(.78,1.02,q);k=np.clip(1-np.clip((q-.55)/.45,0,1)**1.7,.015,1);lock(M,n,P,un(P-HO),w*k*(.6+.4*ss(0,.3,q)),h*k**.8,layer=4)
flick('윗뻗L',s_((430,110),(468,170),(495,225),(508,262)),(.085,.0,0));flick('윗뻗R',mx(s_((430,110),(466,165),(490,212),(502,245))),(-.088,.006,0))
if __name__=='__main__':
    if os.environ.get('WL'):import pickle;pickle.dump(WL,open(os.environ['WL'],'wb'))
    if os.environ.get('FITONLY'):np.savez(os.environ['FITONLY'],V=np.concatenate(M.V),Q=np.concatenate(M.Q),K=np.concatenate(M.K),names=np.array(M.names));sys.exit()
    z=finish(M,H);import opt,warp
    v=z['V']-HO;rr=np.linalg.norm(v,axis=1);d=v/rr[:,None];ax=np.abs(z['V'][:,0]);k=(1-ss(.004,.012,np.abs(rr-HB(d))))*ss(.42,.20,ax)*ss(.0,.2,d[:,1])      # 가르마 둘레는 한 면이니 법선과 그늘도 한 면 것으로
    def nh(d,e=.02):
        a=un(np.cross(d,[0.,0,1])+1e-9);b=np.cross(d,a);p=lambda q:HO+un(q)*HB(un(q))[:,None];return un(np.cross(p(d+a*e)-p(d-a*e),p(d+b*e)-p(d-b*e)))
    n1=nh(d);n1=n1*np.sign((n1*d).sum(1))[:,None];z['N']=un(z['N']*(1-k[:,None])+n1*k[:,None]);z['AO']=z['AO']*(1-k)+(.36+.42*np.exp(-(ax/.035)**1.4))*k
    z=opt.cull(z,fine=True)
    nm=[str(n) for n in z['names']];is_=lambda g:np.array([g(n) for n in nm])[z['K']];tk=is_(lambda n:n.endswith('_턱'));n_=z['N'];y=n_[:,1];n_=un(np.stack([n_[:,0],np.where(y<-.05,-.05+(y+.05)*.3,y),n_[:,2]],1))
    fk=is_(lambda n:n.startswith('윗뻗'));fp=fk|is_(lambda n:n.startswith('앞판'));yy=n_[:,1];n_=np.where(fp[:,None],un(np.stack([n_[:,0],np.where(yy<.30,.30+(yy-.30)*.38,yy),n_[:,2]],1)),n_)      # 앞머리 아랫부분이 띠처럼 갑자기 어두워지지 않게
    a=1-.40*np.clip((z['AO']-.35)/.6,0,1);a=np.where(tk,np.maximum(a,.80),a);a=np.where(is_(lambda n:n=='밑머리'),np.maximum(a*.92,.70),a)
    a=np.where(fk,np.maximum(a,.90),a)
    b=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();J=json.load(open(SRC));B0=next(h for h in J['hairs'] if h['id']=='dandy');V=z['V'];Vi=warp.inv(V)
    h=dict(B0);h.pop('lk',None);h.update(ec=1,f=0,id='layer',name='레이어드컷',inn='',p=b(np.round(Vi*16384).astype('<i2')),n=b(np.round(n_*127).astype('i1')),i=b(z['F'].astype('<u2')),uv=b(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(z['SW'],0,1)*255)),k=b(z['K'].astype('u1')),ao=b(np.uint8(np.clip(a,0,1)*250)),lk=[])
    json.dump(h,open(os.environ.get('HOUT','/tmp/w/layer_h.json'),'w'));print('점',len(V),'삼각형',len(z['F']))
    if OUT!='/dev/null':J['hairs']=[x for x in J['hairs'] if x['id']!='layer']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
