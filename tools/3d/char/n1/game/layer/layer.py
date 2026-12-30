"""레이어드 가르마(3판). python3 layer.py [n1game.json] [나갈 파일] — 'layer' 하나만 바꾼다.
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
    a,e=azel(d);return H(d)+(0 if os.environ.get('FITONLY') and not os.environ.get('BUMP') else .028)*np.exp(-np.where(e>4,(e-4)/30,(e-4)/40)**2)*np.clip(np.cos(np.radians(np.clip(np.abs(a),0,90))),0,1)**1.6
def petal(M,H,name,L,Rr,tip,ov=(0,0),**k):
    """ov: 이웃 밑에 깔리는 쪽 가장자리(왼·오른)를 그만큼 더 넓혀 틈을 없앤다. 겉에 드러난 가장자리는 스케치 선 그대로"""
    a,b=np.array(sm(L,tip)),np.array(sm(Rr,tip));t=np.linspace(0,1,len(a)+1)[:-1];g=(ss(0,.12,t)*ss(1,.62,t))[:,None];x=un(a-b);P=_pt(M,HB if H is globals()['H'] else H,name,list(un(a+x*g*ov[0])),list(un(b-x*g*ov[1])),tip,**k)
    n=len(P);t=np.r_[np.linspace(0,1,n),np.linspace(1,0,n)[1:]];V=M.V[-1].reshape(len(t),-1,3);V[:]=V[:,:1]+(V-V[:,:1])*(1-.85*ss(.72,1,t))[:,None,None];V[:,1:]-=un(V[:,1:]-HO)*(.014*(1-ss(.12,.34,t)))[:,None,None];return P      # 끝은 얇고 뾰족하게(안으로 만 턱이 끝에서 꺾여 보이지 않게)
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
G1L,G1R,G2_,G3,G4,G5,G6,G7=_fe(228),_fe(189),51,67.3,89.5,100,110,117
M=Mesh()
# ---- 값 묶음: hair/dandy/dandy.py의 kw·ku·kb·kt
kw=dict(layer=1,low=.30,wrap=.016,root=.030,off=-.016,bulge=.016,edge=.016,nr=22,nc=8)
ku=dict(layer=2,off=.002,bulge=.016,edge=.013,nr=26,nc=9,low=.20,flare=.002,sk=.010,root=.006,grow=.022,wrap=.022,et=(.02,.30))
kb=dict(ku,off=.003,bulge=.022,edge=.022,wrap=.028,grow=.020,flare=.006,nr=30,nc=11)
kt=dict(layer=3,off=.004,bulge=.016,edge=.013,nr=26,nc=9,wrap=.022,grow=.016,low=.20,sk=.010,root=.006,et=(.02,.30))
ka=dict(layer=1,off=-.010,bulge=.012,edge=.017,nr=28,nc=11,wrap=.036,grow=.012,et=(.05,.45),low=.0,sk=.004,root=.008)
# ---- 두피 바탕(지난 판과 같은 이마선·귀 둘레·목덜미 톱니)
def cap(nr=20,n=121):
        hs=Hull(RS+.012);f_=np.array([[float(q) for q in azel(d)] for d in pick('front',[(491,398),(520,394),(552,392)],hs)])
        HL=np.vstack([[[0,f_[0,1]],[9,f_[1,1]],[16,f_[2,1]+1.]],[[26,18],[38,8],[48,-2],[56,-11],[61,-17],[65,-20],[71,-19],[78,-18],[83,-22],[86,-34],[88,-43],[91,-49.5],[94,-52],[110,-56],[126,-63.5],[134,-62.5],[144,-73],[154,-69.5],[168,-78],[180,-73.5]]])
        az=np.linspace(-180,180,n*2-1);e0=np.interp(np.abs(az),HL[:,0],HL[:,1]);t=np.linspace(0,1,nr)**1.1;P=[];bk=ss(100,135,np.abs(az))
        for t_ in t:
            e=89.5+(e0-89.5)*t_;d=dirv(az,e);th=.009+bk*(.026*ss(1.01,.80,t_)+.004);P.append(HO+d*np.maximum(np.minimum(R(d)+th,H(d)-.050),R(d)+.008)[:,None])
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
def puff(A,In=.022,w0=.10):
    """가닥 하나하나를 둥글게 부풀리고(가운데 +A, 가장자리는 그대로) 끝은 이마 쪽으로 감아 넣는다"""
    def f(P,q):
        t=np.linspace(0,1,len(P))[:,None];v=P-HO;r=np.linalg.norm(v,axis=-1);d=v/r[...,None];w=np.linalg.norm(P[:,0]-P[:,-1],axis=1)[:,None]
        r2=r+A*(1-np.abs(2*q-1)**2.4)*ss(.18,.52,t)*np.clip(w/w0,0,1)**.7-In*ss(.66,1,t)**1.5;return HO+d*np.maximum(r2,R(d)+.022)[...,None]
    return f
# ---- 앞머리: 이마 중간까지 한 면, 끝만 갈라진다
c1L=F((518,231),(570,240),(647,294),(735,376),(776,447));c1R=F((453,189),(400,206),(329,265),(253,353),(218,418),(206,465))
petal(M,H,'앞4L',rf(262)+f((620,300),(690,410))+F((729,556),(776,591)),RT(G1L+4)+f((640,245),(745,335),(812,440),(832,540)),f((808,601))[0],ov=(0,.06),**dict(ka,off=-.010,nc=15,px=puff(.014,.020,.3)))
petal(M,H,'앞3R',rf(270,-1)+f((405,320),(352,420))+F((341,500),(335,515),(282,559),(241,588)),RT(G1R+4,-1)+f((370,205),(280,275),(200,390),(165,520)),f((190,605))[0],ov=(0,.06),**dict(ka,off=-.010,nc=15,px=puff(.014,.020,.3)))
petal(M,H,'앞3L',rf(280)+f((590,315),(655,410))+F((676,476),(697,524),(708,560)),rf(262)+f((630,300),(705,410),(729,520)),f((710,575))[0],**dict(ka,px=puff(.040)))
petal(M,H,'앞2나L',rf(290)+f((572,320),(612,400),(634,480),(638,540)),rf(280)+f((590,315),(655,410))+F((676,476),(671,518),(655,555)),f((645,570))[0],**dict(ka,px=puff(.040)))
petal(M,H,'앞2가L',rf(300)+f((548,335))+F((579,441),(606,500),(612,553)),rf(290)+f((572,320),(614,400),(636,480),(634,535)),f((616,571))[0],**dict(ka,px=puff(.040)))
petal(M,H,'앞1L',rf(330)+F((518,350),(544,435),(547,488),(535,555)),rf(300)+F((550,347),(579,435),(568,506),(540,555)),f((529,572))[0],**dict(ka,off=-.009,px=puff(.040)))
petal(M,H,'앞2R',rf(300,-1)+f((455,325),(420,410))+F((400,506),(385,535),(353,563)),rf(270,-1)+f((405,320),(352,420))+F((341,500),(335,560)),f((341,572))[0],**dict(ka,px=puff(.040)))
petal(M,H,'앞1R',rf(330,-1)+F((488,329),(462,394),(435,476),(434,535),(442,580)),rf(300,-1)+f((455,325),(420,410))+F((400,506),(418,535),(440,580)),f((448,595))[0],**dict(ka,off=-.009,px=puff(.040)))
# ---- 윗단: 가르마에서 차례로 나온다
T=lambda *P:(WL.append(('top',np.array(P,float))),list(pick('top',g2r('top',P))))[1]
b2L=T((590,475),(720,495));b2R=T((400,490),(290,535))      # 위에서 본 골
petal(M,H,'윗0L',RT(G1L)+c1L,RT(44)+f((600,190),(690,240),(760,320),(796,410),(792,465)),f((777,506))[0],ov=(0, 0.05),**dict(kt,off=.013,low=.25))
petal(M,H,'윗0R',RT(G1R,-1)+c1R,RT(47,-1)+f((430,160),(340,185),(255,260),(200,345),(186,420),(188,460)),f((200,493))[0],ov=(0, 0.05),**dict(kt,off=.013,low=.25))
t3f=S((400,300),(420,340),(465,394),(506,421));t3b=S((353,88),(406,135),(447,224),(482,318),(512,376))
t4f=s_((400,95),(470,175))+S((529,259),(565,318),(618,388),(671,424));t4b=S((509,82),(565,141),(612,218),(647,306),(676,371),(700,405))
t2f=s_((190,140))+S((242,228),(290,350),(325,405))
petal(M,H,'윗1L',RT(44)+t2f,RT(G2_)+b2L+t3f[:-7]+s_((396,335),(382,385)),s_((352,422))[0],ov=(0,.05),**dict(kt,off=.001))
petal(M,H,'윗1R',RT(47,-1)+mx(t2f),RT(G2_,-1)+b2R+mx(t3f[:-7]+s_((396,335),(382,385))),mx(s_((352,422)))[0],ov=(0,.05),**dict(kt,off=.001))
petal(M,H,'옆2L',RT(G2_)+b2L+t3f,RT(G3)+t3b,s_((551,425))[0],ov=(0,.09),**dict(kt,off=.002));petal(M,H,'옆2R',RT(G2_,-1)+b2R+mx(t3f),RT(G3,-1)+mx(t3b),mx(s_((551,425)))[0],ov=(0,.09),**dict(kt,off=.002))
petal(M,H,'옆3L',RT(G3)+t4f,RT(G4)+t4b,s_((713,428))[0],**ku|dict(off=.001));petal(M,H,'옆3R',RT(G3,-1)+mx(t4f),RT(G4,-1)+mx(t4b),mx(s_((713,428)))[0],**ku|dict(off=.001))
petal(M,H,'뒤3L',RT(G4)+s_((490,110),(530,200),(585,300),(660,392)),RT(G5)+b_((400,95),(320,145),(275,230),(250,330),(238,410)),b_((210,449))[0],ov=(0,.05),**dict(kb,off=-.006,bulge=.014))
petal(M,H,'뒤3R',RT(G4,-1)+mx(s_((490,110),(530,200),(585,300),(660,392))),RT(G5,-1)+b_((620,105),(700,165),(748,260),(762,365),(772,415)),b_((790,450))[0],ov=(0,.05),**dict(kb,off=-.006,bulge=.014))
petal(M,H,'뒤2L',RT(G5-5)+B((412,91),(318,141),(253,206),(212,294),(206,382),(229,465),(265,512)),RT(G6)+b_((430,120),(355,200),(312,290))+B((300,353),(299,418),(306,494)),b_((304,540))[0],ov=(0, 0.05),**dict(kb,off=.004))
petal(M,H,'뒤2R',RT(G5-5,-1)+B((647,118),(729,188),(782,282),(800,376),(759,476)),RT(G6,-1)+b_((570,120),(645,200),(690,290))+B((700,365),(703,435),(702,482)),b_((705,514))[0],ov=(0, 0.05),**dict(kb,off=.004))
petal(M,H,'뒤1L',RT(G6-4)+B((435,118),(365,182),(329,282),(329,376),(365,471),(406,518)),RT(G7)+b_((465,130),(432,220))+B((418,300),(409,359),(421,447),(445,520)),b_((452,540))[0],**dict(kb,off=.007))
petal(M,H,'뒤1R',RT(G6-4,-1)+B((559,100),(624,176),(665,271),(662,365),(629,447)),RT(G7,-1)+b_((530,130),(562,200))+B((582,259),(597,341),(588,435),(580,480)),b_((575,499))[0],**dict(kb,off=.007))
fl=lambda v:lambda P,s:P+np.asarray(v,float)*(ss(.50,1,np.linspace(0,1,len(P)))**1.2)[:,None,None]      # 옆 위로 살짝 뻗친 끝
kx=dict(kt,off=.004,bulge=.012,edge=.012,wrap=.026,tk=.5)
petal(M,H,'윗뻗L',RT(G3)+s_((390,105),(440,170),(484,240)),RT(G4)+s_((515,90),(538,150),(524,225)),s_((512,292))[0],**dict(kx,px=fl((.046,.004,0))))
petal(M,H,'윗뻗R',RT(G3,-1)+mx(s_((390,105),(440,165),(480,220))),RT(G4,-1)+mx(s_((515,90),(536,145),(520,205))),mx(s_((508,268)))[0],**dict(kx,px=fl((-.048,.008,0))))
if __name__=='__main__':
    if os.environ.get('WL'):import pickle;pickle.dump(WL,open(os.environ['WL'],'wb'))
    if os.environ.get('FITONLY'):np.savez(os.environ['FITONLY'],V=np.concatenate(M.V),Q=np.concatenate(M.Q),K=np.concatenate(M.K),names=np.array(M.names));sys.exit()
    z=finish(M,H);import opt,warp;z=opt.cull(z,fine=True)
    nm=[str(n) for n in z['names']];is_=lambda g:np.array([g(n) for n in nm])[z['K']];tk=is_(lambda n:n.endswith('_턱'));n_=z['N'];y=n_[:,1];n_=un(np.stack([n_[:,0],np.where(y<-.05,-.05+(y+.05)*.3,y),n_[:,2]],1))
    a=1-.40*np.clip((z['AO']-.35)/.6,0,1);a=np.where(tk,np.maximum(a,.80),a);a=np.where(is_(lambda n:n=='밑머리'),np.maximum(a*.92,.70),a)
    b=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();J=json.load(open(SRC));B0=next(h for h in J['hairs'] if h['id']=='dandy');V=z['V'];Vi=warp.inv(V)
    h=dict(B0);h.pop('lk',None);h.update(ec=1,f=0,id='layer',name='레이어드컷',inn='',p=b(np.round(Vi*16384).astype('<i2')),n=b(np.round(n_*127).astype('i1')),i=b(z['F'].astype('<u2')),uv=b(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(z['SW'],0,1)*255)),k=b(z['K'].astype('u1')),ao=b(np.uint8(np.clip(a,0,1)*250)),lk=[])
    json.dump(h,open(os.environ.get('HOUT','/tmp/w/layer_h.json'),'w'));print('점',len(V),'삼각형',len(z['F']))
    if OUT!='/dev/null':J['hairs']=[x for x in J['hairs'] if x['id']!='layer']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
