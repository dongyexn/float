"""쉐도우 가르마펌(작업 때 이름 레이어드컷, id layer) = 가르마 + 댄디컷. python3 mix.py [n1game.json] [나갈 파일] — 'layer' 하나만 바꾼다.
 바탕·뒷머리·정수리·가르마 골·가닥 틀은 가르마를 만든 bang.py 그대로 돌리고(뒷머리는 원래 댄디컷 다발), 앞·윗 가닥의 자리(LK)만 시안에서 딴 선으로 준다."""
import sys,os,json,subprocess
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;_a=sys.argv;sys.argv=[_a[0]]
os.environ['HSRC']=SRC;sys.path[:0]=[D0+'/../layer',D0+'/../seethru']
import base,warp,numpy as np
from scipy.interpolate import CubicSpline
C=np.array([0,1.10,.05]);DK=[0,1,16,17,18,19]+list(range(24,46))
def g2r(k,P):
    P=np.asarray(P,float).reshape(-1,2);x,y=P[:,0],P[:,1];S=base.S_
    if k=='top':t=base.CAM['top'];return np.stack([(x-500)/t['s']+t['u0'],(y-50-t['v1'])/t['s']+t['v0']],-1)
    return np.stack([(x-50-base.CAM['sx'])/S+78 if k=='side' else (x-500)/S+(491 if k=='front' else 490),(y-640)/S+655],-1)
def A(k,*P):
    """그림 화소 → 저장 자리의 (방위, 높이각)"""
    d=np.array(base.pk(k,g2r(k,P)) if k!='top' else base.pick(k,g2r(k,P)));q=warp.inv(base.HO+d*base.H(d)[:,None])-C;return [(float(a),float(e)) for a,e in zip(np.degrees(np.arctan2(q[:,0],q[:,2])),np.degrees(np.arcsin(q[:,1]/np.linalg.norm(q,axis=1))))]
mr=lambda L:[(-a,e) for a,e in L]      # 오른쪽(그림 왼쪽) 가닥은 왼쪽 자리로 뒤집어 적는다
FX={}      # 앞 그림에서 딴 점: (방위, 높이각) → 화소. 끝에서 front()가 이 화소로 맞춘다
def D2(d,px=None,h=base.H):
    q=warp.inv(base.HO+d*h(d)[:,None])-C;o=[(float(a),float(e)) for a,e in zip(np.degrees(np.arctan2(q[:,0],q[:,2])),np.degrees(np.arcsin(q[:,1]/np.linalg.norm(q,axis=1))))]
    if px is not None:FX.update({(round(a,3),round(e,3)):tuple(map(float,p)) for (a,e),p in zip(o,px)})
    return o
OF_=D0+'/front.json';OF=json.load(open(OF_)) if os.path.exists(OF_) else {}      # 앞 화소마다 미리 옮겨 둘 양: front()가 재서 쌓는다. 가닥 자리를 바꾸면 'FIT=3'으로 다시 돌린다
of=lambda P:[(x+OF.get('%g,%g'%(x,y),(0,0))[0],y+OF.get('%g,%g'%(x,y),(0,0))[1]) for x,y in P]
F=lambda *P:D2(np.array(base.pick('front',g2r('front',of(P)))),P)      # 앞은 앞 카메라에서 바로 꽂는다(네 면을 섞는 보정을 거치면 끝이 50화소까지 밀렸다)
SK=lambda d:base.R(d)+.012
Fs=lambda *P:D2(np.array(base.pick('front',g2r('front',P),SK)),None,SK)      # 살갗에 붙는 구렛나루
Ss=lambda *P:D2(np.array(base.pick('side',g2r('side',P),SK)),None,SK)
def W(x,y,sx):
    """두 그림에서 함께 보이는 끝: 가로는 앞 그림, 앞뒤는 옆 그림, 높이는 앞 그림"""
    T_=(x,y);x,y=of([T_])[0];p=base.PJ['front'].ray([float(x),float(y)],500.);z=base.PJ['side'].ray([float(sx),float(y)],500.)[2];q=base.PJ['front'].ray([float(x),float(y)],0.);t=(z-q[2])/(p[2]-q[2]);v=(q+(p-q)*t-base.HO)[None];return D2(base.un(v),[T_])
S=lambda *P:A('side',*P);T=lambda *P:A('top',*P);B=lambda *P:[(a%360,e) for a,e in A('back',*P)]
WR=lambda x,y,sx:mr(W(1000-(1000-x),y,sx));FR=lambda *P:mr(F(*P));TR=lambda *P:mr(T(*P));BR=lambda *P:[((-a)%360,e) for a,e in A('back',*P)]
def r(y):return [(-3,F((500,y))[0][1])]      # 가르마 위 뿌리(앞)
def q(e):return [(-3,e)] if e<=90 else [(183,180-e)]      # 가르마 위 뿌리(각도, 90을 넘으면 뒤)
bg=dict(wrap=.035,bulge=.009,edge=.011,grow=.06,ly=.80,flare=.003,tap=.10,dep=.003,ds=.45);tp=dict(wrap=.05,bulge=.014,edge=.010,grow=.045,nr=28,nc=11,hb=1,dep=.006,zi=.0012);bk=dict(wrap=.05,bulge=.017,edge=.014,grow=.035,nr=30,nc=11,hb=1,dep=.007,zi=.0012,off=.003)
Z=lambda *P:S(*[(x/1.9+20,y/1.9+60) for x,y in P])      # 옆 시안을 1.9배로 키운 그림에서 딴 화소
# 옆·윗가닥은 본편 가르마의 자리와 두께 그대로(사용자: 옆모습은 가르마와 같은 느낌·쉐잎)
def FK(sg,K,sub=4,back=0):
    """좌우 한 장짜리 앞머리의 아래 테두리. K = [(종류,(앞 화소))…] 안쪽→바깥쪽, n 갈라진 틈 / t 끝 / m 그 사이. 위는 한 덩어리로 두고 끝에서만 갈라진다"""
    P=[p for _,p in K];Q=np.array(P if back else of(P),float);n=len(P);v=np.array([dict(n=0.,t=1.,m=-1.)[k] for k,_ in K]);i=np.nonzero(v>=0)[0];v=np.interp(range(n),i,v[i]);x=np.linspace(0,n-1,(n-1)*sub+1);q=np.stack([np.interp(x,range(n),Q[:,j]) for j in(0,1)],1)
    for i0,i1 in zip(i[:-1],i[1:]):      # 끝과 틈에서만 뾰족하고 그 사이는 곡선(직선으로 이으면 꺾여 보인다)
        if i1-i0>1:c_=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(Q[i0:i1+1],axis=0),axis=1)))];z=(x>=i0)&(x<=i1);q[z]=CubicSpline(c_,Q[i0:i1+1],bc_type='natural')(np.interp(x[z],range(i0,i1+1),c_))
    e=back(*map(tuple,q)) if callable(back) else (B if sg>0 else BR)(*map(tuple,q)) if back else [(sg*a,b) for a,b in D2(np.array(base.pick('front',g2r('front',q))))];w=np.r_[0,np.cumsum(np.maximum(np.abs(np.diff(np.interp(x,range(n),[p[0] for p in P]))),1.5))]
    return dict(fk=e,fl=[float(z) for z in np.interp(x,range(n),v)],fs=[float(z) for z in w/w[-1]],nc=len(x),nr=30,lk=next((j for j,k in enumerate(K) if k[0]=='n'),0)*sub if K[0][0]=='t' and not back else 0,fp=[] if back else [(j*sub,p[0],p[1]) for j,p in enumerate(P)],q=180,wrap=.035,bulge=.012,edge=.004,grow=.05,off=.002,zi=.0015,dep=.003,ly=.55,ds=.40)
def SP(*P,h=base.H):
    """옆 화면 화소 → 자리. 시안 화소에 우리 얼굴·귀가 앞에 있는 만큼(귀 둘레 -85, 이마 -25, 뒤통수 0)을 이미 뺀 값을 적는다"""
    uv=np.array(P,float);p=base.PJ['side'];c=p(base.HO[None])[0,2];lo=np.full(len(uv),c);hi=lo+700
    for _ in range(32):
        m=(lo+hi)/2;v=p.ray(uv,m)-base.HO;ok=np.linalg.norm(v,axis=1)<h(base.un(v));lo=np.where(ok,m,lo);hi=np.where(ok,hi,m)
    return D2(base.un(p.ray(uv,lo)-base.HO),None,h)
SPs=lambda *P:SP(*P,h=SK)
# 옆모습: 시안처럼 뒤로 휘는 가닥이 층층이. 두 쪽이 같다
sE=('윗넷',q(72)+SP((430,110),(505,215),(560,310),(625,390),(668,418)),q(88)+SP((570,80),(650,190),(690,310),(692,385)),SP((712,434))[0],dict(tp,q=218,off=.002,flare=.010,wrap=.05))
sC=('윗셋',q(56)+SP((290,150),(345,270),(398,355),(450,404),(495,422)),q(76)+SP((450,100),(505,215),(532,310),(528,385)),SP((552,436))[0],dict(tp,q=212,off=.003,flare=.007,wrap=.05))
sD=('귀위',SP((205,255),(240,360),(275,440),(303,500),(338,540),(388,560)),SP((360,250),(392,370),(408,450),(424,512)),SP((458,556))[0],dict(q=150,hb=0,off=.002,dip=.02,ds=0.,dep=.010,bulge=.013,edge=.010,flare=.012,grow=.05,wrap=.05,nr=28,nc=11))
def lo_(sg):return ('앞여섯',SP((120,330),(140,430),(168,520)),SP((330,360),(420,450),(446,540)),(0,0),dict(FK(sg,[('t',(170,572)),('t',(228,602)),('m',(250,594)),('t',(290,602)),('t',(340,606)),('t',(385,614)),('m',(418,613)),('t',(446,592))],4,SP),q=130,off=-.001,dip=.03,ds=0.,dep=.010,nr=28))
def sb(sg):return ('귀앞',SPs((262,470),(260,540),(256,600)),SPs((384,470),(384,540),(378,590)),(0,0),dict(FK(sg,[('m',(256,620)),('t',(263,648)),('n',(286,628)),('t',(297,690)),('m',(334,650)),('t',(376,598))],6,SPs),q=100,hb=3,sink=.05,fd=.002,off=-.011,zi=0.,bulge=.003,edge=.003,wrap=.007,grow=0.,sw=0.,nr=26))
# 위에 놓인 것부터. 뒤 다발이 앞 다발을 기와처럼 덮는다
L_=[('뒤하나',q(94)+B((435,118),(365,182),(329,282),(329,376),(365,471),(406,518)),q(117)+B((465,130),(432,220),(418,300),(409,359),(421,447),(445,520)),B((452,542))[0],dict(bk,q=230)),
 ('뒤둘',q(80)+Z((860,60),(1030,250),(1190,470))+B((203,430),(228,478),(265,516)),q(109)+B((430,120),(362,195),(330,285),(319,350),(310,418),(306,494)),B((305,541))[0],dict(bk,q=226)),]+[sE,sC,('윗둘',r(158)+F((575,138),(650,160),(708,195),(760,240),(798,298),(826,352))+SP((222,378),(252,405)),[(-3,71),(24,73),(48,65),(62,47),(67,30),(67,14)],SP((292,420))[0],dict(tp,q=206,off=.004,hb=0,flare=.004,nr=30)),
 ('윗하나',r(238)+F((540,229),(580,244),(625,268),(660,298),(700,345),(735,395),(764,432),(777,466)),q(43)+F((600,165),(690,215),(750,285),(788,360),(801,425),(797,466)),F((775,507))[0],dict(tp,q=202,off=.004,hb=0,nr=30)),
 sD,
 ('앞',r(326)+F((504,336),(533,376),(545,420),(545,470),(538,525),(527,571)),r(222)+F((650,262),(740,370),(785,470),(812,550),(808,604)),(0,0),FK(1,[('t',(527,571)),('m',(557,541)),('m',(576,490)),('n',(584,414)),('m',(600,476)),('m',(609,532)),('m',(621,560)),('t',(640,576)),('m',(664,535)),('n',(675,478)),('m',(688,522)),('t',(708,577)),('m',(722,560)),('n',(731,547)),('m',(752,580)),('m',(778,598)),('t',(808,604))])),
 lo_(1),sb(1)]
R_=[('뒤하나',q(94)+BR((559,100),(624,176),(665,271),(662,365),(629,447)),q(117)+BR((530,130),(562,200),(582,259),(597,341),(588,435),(580,480)),BR((575,501))[0],dict(bk,q=230)),
 ('뒤둘',q(80)+Z((860,60),(1030,250),(1190,470))+BR((797,420),(775,462),(742,494)),q(109)+BR((570,120),(638,192),(668,285),(677,350),(692,425),(702,482)),BR((705,516))[0],dict(bk,q=226)),]+[sE,sC,('윗둘',r(160)+FR((440,145),(390,151),(335,180),(270,221),(222,246)),[(-3,71),(24,73),(46,65),(60,50),(67,38)],FR((193,242))[0],dict(tp,q=206,off=.004,hb=0,flare=.012,nr=30)),
 ('윗하나',r(195)+FR((450,194),(410,205),(370,230),(330,265),(290,305),(255,345),(225,390),(210,430),(205,464),(203,490)),[(-3,50),(20,57),(38,51),(50,38)]+FR((187,305),(166,368),(159,420),(164,449)),(0,0),dict(FK(-1,[('t',(203,490)),('m',(190,450)),('n',(182,398)),('m',(172,428)),('t',(164,449))],5),q=202,off=.004,wrap=.03,nr=32)),
 sD,
 ('앞',r(326)+FR((496,336),(465,382),(447,430),(438,480),(438,530),(447,592)),r(184)+FR((350,245),(262,365),(215,460),(189,545),(194,604)),(0,0),FK(-1,[('t',(447,592)),('m',(421,561)),('m',(406,535)),('n',(401,510)),('m',(376,545)),('t',(343,570)),('m',(338,540)),('n',(334,508)),('m',(315,534)),('m',(284,563)),('t',(248,590)),('m',(224,598)),('t',(194,604))])),
 lo_(-1),sb(-1)]
LK=[(n,sg,tuple(a),tuple(b),t,o) for sg,Q in((1,L_),(-1,R_)) for n,a,b,t,o in Q]
# 살갗 높이 지도(구렛나루용)
_d=base.dirv(base.A_,base.E_).reshape(-1,3);_q=warp.inv(base.HO+_d*(base.R(_d)+.018)[:,None])-C;_l=np.linalg.norm(_q,axis=1);_m=np.full((121,240),-1.);np.maximum.at(_m,(np.round((np.degrees(np.arcsin(_q[:,1]/_l))+90)/1.5).astype(int),np.round(np.degrees(np.arctan2(_q[:,0],_q[:,2]))/1.5).astype(int)%240),_l)
from scipy.ndimage import distance_transform_edt as _ed
np.save('/tmp/_sk.npy',_m[tuple(_ed(_m<0,return_distances=False,return_indices=True))])
s=open(D0+'/../bang.py').read();i=s.index('LK=[(');j=s.index('UP=[]      #');s=s[:i]+'LK='+repr(LK)+'\n'+s[j:]
def rp(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
# 가르마의 겉 한 장은 빼고 그 자리에 댄디컷 속머리(구렛나루·목덜미까지)와 옆 가닥을 그대로 심는다
rp("# 겉면은 가닥이 덮는 만큼 내리고",'''_d=dict(H['dandy']);_d['inn']=_d['ao'];E=ld(_d);ke=E['K'][E['I'][:,0]];sel=np.isin(ke,DK);E['Q']=np.where(E['K']<2,10,np.where(E['K']<24,90,130)).astype('u1');E['Kd']=E['K'];E['K']=np.where(E['K']<2,44,46+E['K']%2).astype('u1');G['U']=G['U']*0+[.5,.36]
_e=sph(G['P'])[1];_a=np.abs(sph(G['P'])[0]);_lo=(_e<44)[G['I']].all(1);G=cat(sub(G,~(sheet&_lo)&~wing&~back),sub(E,sel));kg=G['K'][G['I'][:,0]];sheet=kg<2;wing=kg<0;back=np.isin(kg,(46,47))
# 겉면은 가닥이 덮는 만큼 내리고''')
rp("tg=tg*(1-b2)+np.minimum(tg,smp(fill(k0),a,e)-.004)*b2;w=np.maximum(w,b2);","")
rp("*(smp(distance_transform_edt(np.concatenate([np.isnan(k0)]*3,1))[:,NA:2*NA],a,e)<1.5)","*0")
rp("G=ld(H['garma']);","DK=%r;G=ld(H['garma']);"%(list(DK),))
rp("for v in(1.,.75,.5,.4)","for v in(.96,.80,.66,.58)")
# 좌우를 따로 짓는다(시안의 앞머리·가르마 선이 좌우로 다르다)
rp('''for n,F,Bk,t,o in LK[::-1]:
    k=len(M)
    for sg in(1,-1):petal(n+('L' if sg>0 else 'R'),F,Bk,t,sg,1,**o)
    UP.append((M[k]['P'],M[k]['I']))''','''UPS={1:[],-1:[]}
for n,sg,F,Bk,t,o in LK:
    k=len(M);UP=[] if o.get('hb')==3 else UPS[sg];petal(n+('L' if sg>0 else 'R'),F,Bk,t,sg,1,**o);UP.append((M[k]['P']*[sg,1,1],M[k]['I'],n[0]))''')
rp("zi=0.,hb=0,","zi=0.,hb=0,ly=.38,tap=0.,fe=1.5,f0=.55,sol=0.,ds=.12,fk=None,fd=.011,dip=0.,fl=0,fs=0,fp=0,sink=0.,");rp("s=(1-np.cos(np.linspace(0,np.pi,nc)))","_m=a+c_;_t=(tap*ss(.62,.95,t))[:,None]*.5;a,c_=un(a*(1-_t)+c_*_t),un(c_*(1-_t)+a*_t);s=(1-np.cos(np.linspace(0,np.pi,nc)))");rp("ue=np.where((side>.5)==(sg>0),.985,.015)","ue=.2+.6*(side if sg>0 else 1-side)");rp("lay=ss(.02,.38,T)","lay=ss(.02,ly,T)");rp("ss(.55,1,T)**1.5","ss(f0,1,T)**fe");rp("rw=.16+.84*ss(.02,.26,ring(np.repeat(T,nc,1)))","rw=(.16+.84*ss(.02,.26,ring(np.repeat(T,nc,1))))*(1-.75*ss(.72,1,ring(np.repeat(T,nc,1))))");rp("-wrap*dp*rw)","-(wrap*rw+sol*flare*ss(f0,1,ring(np.repeat(T,nc,1)))**fe)*dp)");rp("    r=r-E_.get('gv',.009)*GV(d)","    r=r-E_.get('gv',.009)*GV(d)-sink*ss(.66,.44,T)-dip*ss(.30,.04,T)");rp("for uP,uI in UP:","for uP,uI,uN in UP:");rp("dep*ss(.12,.34,T)","(dep*ss(ds,ds+.22,T) if uN=='앞' else .009*ss(.06,.24,T))");rp("curve(list(F)+[tip],nr);c_=curve(list(Bk)+[tip],nr)","curve(list(F)+([] if fk else [tip]),nr);c_=curve(list(Bk)+([] if fk else [tip]),nr)")
rp("d=un(a[:,None]*(1-s)","s=np.array(fs) if fk else s;d=un(a[:,None]*(1-s)")
rp("d[...,0]*=1;","d=un(d+(dirv(*np.array(fk).T)-d[-1])[None]*ss(.22,1,t)[:,None,None]) if fk else d;")
rp("r[-1]-=edge*.3","r=r-(fd*(1-np.array(fl))**1.3*ss(.34,.95,T) if fk else 0);r[-1]-=edge*.3")
rp("rd=ring(d);md=","ring=(lambda x:np.concatenate([x[:,0],x[-1,1:-1],x[::-1,-1]])) if fk else ring;rd=ring(d);mj=np.arange(nc)\n    if lk:tj=np.nonzero(np.array(fl)>.999)[0];nj=np.nonzero(np.array(fl)<.001)[0];mj=np.array([j if j in nj else next((int(round(j+(t_-j)*.7)) for t_ in sorted(tj,key=lambda q_:abs(q_-j)) if not ((nj>min(j,t_))&(nj<max(j,t_))).any()),j) for j in range(nc)])      # 테두리는 제 가닥의 끝 쪽으로 말린다(뿌리 쪽으로 접으면 옆 틈으로 삐져나온다)\n    md=np.concatenate([d[:,5],d[-5,mj[1:-1]],d[::-1,-6]]) if fk else ")
rp("ds=.12,fk=None","ds=.12,lk=0,fk=None")
rp("m=np.array([sg,1,1]);P=(C+d","""lm=np.zeros(r.shape)
    lk=lk if name[0]=='앞' else 0
    if lk:
        bd=np.concatenate([d[:,0],d[-1,1:]]);bw=np.r_[np.ones(nr),.3+.7*ss(0,5,np.abs(np.arange(1,nc)-lk))];bd,bw=[np.concatenate([z_[:-1]*(1-q_)+z_[1:]*q_ for q_ in(0,.25,.5,.75)]) for z_ in(bd,bw)];ds_=np.sqrt(((d[:,:,None]-bd[None,None])**2).sum(-1));dd_=ds_.min(-1);we=np.exp(-((ds_-dd_[...,None])/.012)**2);bw=(we*bw).sum(-1)/we.sum(-1);pf=np.sqrt(np.maximum(1-(1-np.clip(dd_/LR,0,1))**2,0));lm=np.broadcast_to(ss(lk+9,lk-1,np.arange(nc))[None],r.shape)*ss(.22,.55,T);am=(LF*lm+.006*(1-lm)*ss(.40,.75,T));r0_=r-am*.35;r=r0_+am*(1-(1-pf)*bw)      # 갈라진 틈 끝은 깊이 파지 않는다(접힌 자국처럼 보인다)
    m=np.array([sg,1,1]);P=(C+d""")
rp("-(wrap*rw+","-(wrap*rw*(1-ring(lm*(np.arange(nc)<=lk)))+")
rp("    # 아래층 끝은" if 0 else "ue=.2+.6*(side if sg>0 else 1-side);add(R,","""ue=.2+.6*(side if sg>0 else 1-side);M[-1]['lm']=lm.ravel();add(R,""")
rp("4,1),1)\n# 아래층","""4,1),1)
    if lk:      # 뒷면: 앞면과 테두리를 나눠 쓰고 뒤로도 둥글다
        nt=P[-1,lk];ea=P[:,0];ia=min(int(np.argmin(np.linalg.norm(ea-nt,axis=1))),nr-6);rs=int(np.argmax(t>.24));lin=lambda X,n:np.stack([np.interp(np.linspace(0,1,n),np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]/np.linalg.norm(np.diff(X,axis=0),axis=1).sum(),X[:,q_]) for q_ in range(3)],1)
        n1,n2=7,17;ia=max(ia,rs+2);EA=np.r_[lin(ea[rs:ia+1],n1)[:-1],lin(ea[ia:],n2)];EB=np.r_[lin(P[rs:,lk],n1)[:-1],lin(P[-1,lk::-1],n2)];a_,b_=len(EA),9;u_=np.linspace(0,1,b_)[None,:,None];ue_=.03+.94*u_;md_=(EA+EB)/2;nn=un(md_-C);wd=np.linalg.norm(EA-EB,axis=1);v_=np.r_[np.linspace(0,1,n1)[:-1],np.ones(n2)];dp=np.minimum(LB*wd*ss(0,1,v_),.030)
        X=EA[:,None]*(1-ue_)+EB[:,None]*ue_+nn[:,None]*np.r_[-.003*(1-np.linspace(0,1,n1)[:-1]),.0014*ss(.25,.6,np.linspace(0,1,n2))][:,None,None]-nn[:,None]*(dp[:,None]*np.sin(np.pi*u_[...,0])**.75)[...,None]-nn[:,None]*(.005*(1-v_))[:,None,None]*np.sin(np.pi*u_)
        V=X.reshape(-1,3);dd=V-C;l_=np.linalg.norm(dd,axis=1);dd=dd/l_[:,None];V=C+dd*np.maximum(l_,np.minimum(l_,smp(HK,*azel(dd))-.012))[:,None]
        I=np.arange(a_*b_).reshape(a_,b_);qd=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);n=np.cross(V[qd[:,2]]-V[qd[:,0]],V[qd[:,3]]-V[qd[:,1]])
        if (n*(V[qd].mean(1)-np.repeat(md_[:-1],b_-1,0))).sum()<0:qd=qd[:,::-1]
        if sg<0:qd=qd[:,::-1]
        k_=M[-1];n0=len(k_['P']);sB=SWY(azel(dd)[1])*255      # 앞면과 같은 높이 규칙
        lr=np.repeat(ring(lm*(np.arange(nc)<=lk))[:,None],4,1).ravel();k_['I']=k_['I'][(lr[k_['I']]<.5).any(1)];k_['lm']=np.r_[np.zeros(n0),np.ones(a_*b_)];tv=np.repeat(np.r_[np.linspace(.3,.55,n1)[:-1],np.linspace(.55,1,n2)],b_);uv_=np.tile(np.linspace(.15,.85,b_),a_)
        for q_,v in(('P',V*m),('U',np.stack([uv_,.26+.74*tv],1)),('A',np.full(a_*b_,.90)),('S',sB),('I',np.concatenate([qd[:,[0,1,2]],qd[:,[0,2,3]]])+n0),('Q',np.full(a_*b_,20)),('T',tv),('d',dd*m)):k_[q_]=np.concatenate([k_[q_],v])
# 아래층""")
rp("sy=sw*ss(.45,1,T)**1.4*np.ones((1,nc))","""sy=sw*ss(.45,1,T)**1.4*np.ones((1,nc))
    if lk:e0_=float(np.interp(.42,t,el[:,0]));e1_=float(el[-1].min());SWY=lambda x:sw*ss(e0_,e1_,x)**1.3;sy=SWY(el)      # 앞머리 흔들림은 높이로만 정한다: 결을 따라 정하면 틈의 꼭짓점이 혼자 세게 흔들려 접힌다""")
rp("LK=[(","LR,LF,LB=.046,.015,.42      # 두 가닥 단면: 둥글기 반지름(각), 앞으로 부푼 높이, 뒤는 폭의 몇 배\nLK=[(")
rp(";g=GV(m['d']);",";lm_=m.get('lm',np.zeros(len(k)))[:,None];k=k*(1-.45*lm_) if m['kind']==0 else np.maximum(k,.86*lm_);g=GV(m['d']);")
rp("side=np.r_[np.zeros(nr),np.ones(nr-1)]","side=np.r_[np.zeros(nr),s[1:-1],np.ones(nr)] if fk else np.r_[np.zeros(nr),np.ones(nr-1)];tt=np.r_[t,np.ones(nc-2),t[::-1]] if fk else tt")
rp("*ss(5,2.5,do)*ss(.03,.14,T)","*ss(16 if fk or dip else 5,2.5,do)*(1. if dip or fk else ss(.03,.14,T))");rp("-.0025*lz-","-(.0045 if fk else .0025*lz)-");rp("    m=np.array([sg,1,1]);P=","    r=r+1.1*np.minimum(d[...,0],0)*ss(.4,.2,T);m=np.array([sg,1,1]);P=");rp("ub=ss(0,.40,T)","ub=ss(0,ly+.02,T)");rp("HX=HB if hb else HM","HX=(HM,HB,HE,HK)[hb]")
rp("def curve(P,n):",'''_de=dict(H['dandy']);_de['inn']=_de['ao'];_de=ld(_de);HE=blur(fill(rmap(_de['P'],_de['I'][_de['K'][_de['I'][:,0]]<2])),1.)
HK=np.load('/tmp/_sk.npy')
def curve(P,n):''')
rp("G['U']=G['U']*0+[.5,.36]",'''G['U']=G['U']*0+[.5,.36]
# 댄디컷 뒷가닥은 아랫단이 되도록 끝을 내리고, 목덜미 밑선은 시안의 톱니로
_a,_e,_r=sph(E['P']);_k=E['Kd'];_v=E['U'][:,1].copy();_st=(_k>=24)*(9+5*ss(150,80,np.abs(_a)))*ss(.30,1.,_v)**1.3;_e2=_e-_st
_bs=_k<2;_bt=np.array([_e[_bs&(np.abs(np.abs(_a)-q)<5)].min() if (_bs&(np.abs(np.abs(_a)-q)<5)).any() else -60 for q in range(0,181,3)]);_b0=np.interp(np.abs(_a),range(0,181,3),_bt);_tg=np.interp(np.abs(_a),NX,NY);_w=ss(104,120,np.abs(_a))*_bs*ss(-28,-52,_e);_e2=_e2+(_tg-15-_b0)*_w;_e2=_e2-5*ss(18,9,np.abs(_a))*ss(34,8,_e)*(_e>-5)*_bs;_v=E['U'][:,1].copy();E['U'][:,1]=np.where(_v>.78,.78+(_v-.78)*np.where(_k<2,.15,.45),_v)
E['P']=C+dirv(_a,_e2)*(np.where(_k>=24,_r-smp(HM,_a,_e)+smp(HM,_a,_e2),_r-smp(HE,_a,_e)+smp(HE,_a,_e2)+.018*_w))[:,None]''')
_n=A('back',(490,800),(462,842),(424,808),(384,838),(338,800),(300,812),(262,775));_n=sorted((abs(a),e) for a,e in _n);_n=[(a,-59+(e+59)*1.5) for a,e in _n]
rp("DK=[0,","NX,NY=%r;DK=[0,"%(([104]+[x[0] for x in _n],[_n[0][1]+6]+[x[1] for x in _n]),))
rp("smp(blur(fill(gp-HM),1.),a,e);top=","smp(blur(__import__('scipy.ndimage',fromlist=['x']).minimum_filter(fill(gp-HM),5,mode=('nearest','wrap')),1.),a,e);top=");rp("pr-.006-(E_.get('gap',.018)-.006)*ss(1,8,dn)","pr-.015-.001*ss(.06,.17,np.abs(G['P'][:,0]))-.006*ss(1,8,dn)");rp("k=np.maximum(soft*ss(0,.7,(N*hh).sum(1)),rt)[:,None]","k=np.maximum(np.maximum(soft*ss(0,.7,(N*hh).sum(1)),rt),(.92*ss(.80,.42,m['T']) if m['name'][0]=='앞' else .8*ss(.70,.30,m['T']) if m['name'][0]=='윗' else 0))[:,None]");rp("else np.maximum(.3,rt)[:,None]","else np.maximum(.7,rt)[:,None]");rp("bk=np.isin(G['K'],range(36,56))","bk=np.isin(G['K'],range(36,56))&~((G['K']==44)&(np.abs(a)<104)&(e<-8))");rp("in_=(dn>4.5)","in_=(dn>2.2)&(np.abs(G['P'][:,0])>.022)")
rp("np.minimum(r,pr-.006-.006*ss(1,8,dn))","np.minimum(r,pr-.012-.010*ss(1,6,dn))")
rp("gw=grow*ss(0,.10,t)*ss(1,.55,t)","gw=grow*ss(0,.10,t)*ss(1,.70,t)")
rp("print('구레나룻 점'","0 and print('구레나룻 점'")
rp("for m in X:m['U']=np.stack([(X0","for m in ():m['U']=np.stack([(X0")
s=s.replace("D0=os.path.dirname(os.path.abspath(__file__))","D0=%r"%os.path.abspath(D0+'/..'));t='/tmp/_mix.py';open(t,'w').write(s)
B=json.load(open(D0+'/base.json'));B['hairs']+=[h for h in json.load(open(SRC))['hairs'] if h['id']=='dandy'];json.dump(B,open('/tmp/_mb.json','w'));r_=subprocess.run([sys.executable,t,'/tmp/_mb.json','/tmp/_mix.json'],capture_output=True,text=True);print(r_.stdout[-300:],r_.stderr[-900:])
if r_.returncode:sys.exit(1)
h=next(x for x in json.load(open('/tmp/_mix.json'))['hairs'] if x['id']=='garma');J=json.load(open(SRC))
# ---- 부피를 시안 겉선에 맞춘다: 방향마다 부드러운 배율 하나(가닥·결은 그대로, vol.py와 같은 생각)
def trim(h):      # 댄디컷 구렛나루는 뺀다: 시안 모양을 새로 놓는다
    import base64
    u=lambda s,t:np.frombuffer(base64.b64decode(s),t);P=warp.fwd(u(h['p'],'<i2').reshape(-1,3)/16384);I=u(h['i'],'<u2').reshape(-1,3);K=u(h['k'],'u1');p=base.PJ['side'](P*[1,1,1]*np.where(P[:,:1]<0,[-1,1,1],1));z=(K==44)&(p[:,0]<402)&(p[:,1]>505);h['i']=base64.b64encode(I[~z[I].any(1)].astype('<u2').tobytes()).decode()
def sway(h):      # 흔들림은 머리 전체가 높이 하나로: 겹친 가닥끼리 세기가 다르면 흔들릴 때 서로 뚫는다. 속머리(44)와 구렛나루는 그대로(안 흔들림), 안 흔들리는 속머리에 바로 얹힌 옆·뒤 아랫단은 작게
    import base64
    u=lambda s,t:np.frombuffer(base64.b64decode(s),t);v=u(h['p'],'<i2').reshape(-1,3)/16384-C;K=u(h['k'],'u1');e=np.degrees(np.arcsin(v[:,1]/np.linalg.norm(v,axis=1)));f=base.ss(SW0,SW1,e)**1.3*(1-.65*base.ss(62,85,np.abs(np.degrees(np.arctan2(v[:,0],v[:,2]))))*base.ss(14,-8,e));sb=[60+2*j+i for j,q_ in enumerate(LK) if q_[0]=='귀앞' for i in(0,1)];m=(K>=46)&~np.isin(K,sb);S=np.where(m,np.round(f*255),u(h['sw'],'u1'));print('흔들림',{int(k):int(u(h['sw'],'u1')[K==k].max()) for k in(44,46,47)});h['sw']=base64.b64encode(S.astype('u1').tobytes()).decode()
SW0,SW1=42.,-18.
def fit(h,n=8):
    import base64,importlib.util as iu;sp=iu.spec_from_file_location('lay_outline',D0+'/../layer/outline.py');o=iu.module_from_spec(sp);sp.loader.exec_module(o);
    _g=next(x for x in J['hairs'] if x['id']=='garma');_u=lambda s,t:np.frombuffer(base64.b64decode(s),t);_I=_u(_g['i'],'<u2').reshape(-1,3).astype(int);o.tg['side']=o.polar(o.mm(warp.fwd(_u(_g['p'],'<i2').reshape(-1,3)/16384),np.c_[_I,_I[:,2]],'side'),o.cen['side'])      # 옆은 시안이 아니라 본편 가르마의 겉선
    from base import HO,R,ss,un,G2,g1,dirv,A_,E_,mc,azel
    u=lambda s,t:np.frombuffer(base64.b64decode(s),t);b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    P=warp.fwd(u(h['p'],'<i2').reshape(-1,3)/16384);I=u(h['i'],'<u2').reshape(-1,3).astype(int);N=u(h['n'],'i1').reshape(-1,3)/127.;Q=np.c_[I,I[:,2]];P0=P.copy()
    def vn(P):
        m=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);[np.add.at(m,I[:,k],f) for k in range(3)];return un(m)
    from scipy.ndimage import distance_transform_edt as edt,maximum_filter
    wt=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)])/6.
    def d_out(P,sg=2.5):      # 방향마다 가장 바깥 겉면
        q=np.einsum('sk,tkc->tsc',wt,P[I]).reshape(-1,3)-HO;l=np.linalg.norm(q,axis=1);a,e=azel(q/l[:,None]);m=np.full((90,180),-1.);np.maximum.at(m,(np.clip(np.round((e+90)/2).astype(int),0,89),np.round((a+180)/2).astype(int)%180),l);bad=m<0;ix=edt(np.concatenate([bad]*3,1),return_distances=False,return_indices=True);m=np.concatenate([m]*3,1)[tuple(ix)][:,180:360];return G2(maximum_filter(m,3,mode=('nearest','wrap')),(sg,sg),mode=('nearest','wrap'))
    smp=lambda m,a,e:mc(np.concatenate([m,m[:,:1]],1),[np.clip((e+90)/2,0,89),(a+180)/2],order=1,mode='nearest')
    for _ in range(2):      # 정수리: 가르마 가닥과 댄디컷 뒷가닥이 만나는 자리의 턱을 부피째 고른다
        v=P-HO;l=np.linalg.norm(v,axis=1);d=v/l[:,None];a,e=azel(d);x=d[:,0];P=P+d*((smp(d_out(P,4.5),a,e)-smp(d_out(P,1.),a,e))*ss(50,64,e)*ss(.02,.09,np.abs(x)+.25*(d[:,2]<.06)))[:,None]
    for it in range(n+1):
        md={k:o.polar(o.mm(P,Q,k),o.cen[k]) for k in o.VK};md={k:o.from_(v,23) if k!='side' else v for k,v in md.items()};print(it,{k:(round(float(np.nanmean(np.abs(md[k]-o.tg[k])[o.RG[k]])),1),round(float(np.nanmax(np.abs(md[k]-o.tg[k])[o.RG[k]])),1)) for k in o.VK})
        if it==n:break
        q={}
        for k in o.VK:
            r_=np.where(o.RG[k],o.tg[k]/md[k],np.nan);i=np.isfinite(r_);q[k]=np.clip(g1(np.interp(o.TH,o.TH[i],r_[i]),3 if k!='side' else 6),.85,1.15)
        q['side']=np.where(o.TH>90,np.maximum(q['side'],1-.02*0),q['side']);TH=o.TH;d=dirv(A_,E_);el=E_;x,y,z=d[...,0],d[...,1],d[...,2];fb=q['front']*.8+q['back']*.2;fb=(fb+fb[::-1])/2;h_=np.sqrt(x*x+z*z)+1e-9;wx=(x/h_)**2
        f=wx*np.interp(el,TH,fb)+(1-wx)*np.where(z>0,np.interp(180-el,TH,q['side']),np.interp(el,TH,q['side']));f=G2(f,(8,10),mode=('nearest','wrap'));top=ss(48,66,el);fx=np.interp(np.degrees(np.arctan2(y,x)),TH,fb);fz=np.interp(np.degrees(np.arctan2(y,-z)),TH,q['side']);f=f*(1-top)+top*(1+(fx-1)+(fz-1)*.5*(1-(x/np.sqrt(np.maximum(1-0*y,1e-6)))**2)**3)
        v=P-HO;l=np.linalg.norm(v,axis=1);dd=v/l[:,None];a,e=azel(dd);k_=mc(f,[(e+85)*2,a+180],order=1,mode='nearest');hh=l-R(dd);k_=1+(k_-1)*ss(-38,-12,e);rs=R(dd);lo=smp(d_out(P),a,e);g=np.clip((lo*(1+(k_-1))-rs)/np.maximum(lo-rs,.02),.55,1.6);P=HO+dd*(rs+np.maximum(hh,0)*g+np.minimum(hh,0))[:,None]      # 살갗에서 뜬 높이를 비율로: 층 순서가 그대로다
    v=P-HO;l=np.linalg.norm(v,axis=1);d=v/l[:,None];e=azel(d)[1];w=np.where(d[:,2]>0,ss(14,32,e),ss(40,62,e))*np.exp(-(np.abs(P[:,0])/.050)**1.5);kk=u(h['k'],'u1');pf=base.PJ['front'](P);pt=(kk==44)&(P[:,2]>.1)*(np.abs(pf[:,0]-500)<90)&(pf[:,1]>300)&(pf[:,1]<400);w=np.where(pt,0,w);P=P-d*(.026*w)[:,None];ao=u(h['ao'],'u1')*(1-.22*w)*np.where(pt,.72,1.);h['ao']=b(np.round(ao).astype('u1'))      # 가르마: 가운데가 넓게 들어가고 그늘진다
    kk=u(h['k'],'u1');v=P-HO;l=np.linalg.norm(v,axis=1);d=v/l[:,None];v0=P0-HO;up=(np.linalg.norm(v0,axis=1)-R(un(v0)))>.002;P=np.where(((kk==44)&up&(azel(d)[1]<-5))[:,None],HO+d*np.maximum(l,R(d)+.009)[:,None],P)      # 목덜미·구렛나루가 살 밑으로 꺼지지 않게
    sbk=[60+2*j for j,q_ in enumerate(LK) if q_[0]=='귀앞'];ao=u(h['ao'],'u1').copy()
    for k0 in sbk:      # 구렛나루: 살 표면에서 고른 두께로 붙인다(부피 맞춤을 거치면 묻히거나 뜬다)
        for k1 in(k0,k0+1):
            i_=np.nonzero(kk==k1)[0];v=P[i_]-HO;dd=un(v);o_=np.full(len(i_),.011);o_[(np.arange(len(i_))%4>0)&(k1>k0)]=-.004;P[i_]=HO+dd*(R(dd)+o_)[:,None];ao[i_]=np.where(o_>0,226,200)
    h['ao']=b(ao);N=un(N+(vn(P)-vn(P0)))
    for k0 in sbk:i_=np.nonzero((kk==k0)|(kk==k0+1))[0];N[i_]=un(P[i_]-HO)
    h['p']=b(np.round(warp.inv(P)*16384).astype('<i2'))
    kk=u(h['k'],'u1');v=P-HO;e=np.degrees(np.arcsin(v[:,1]/np.linalg.norm(v,axis=1)));w=np.where(kk==44,.42,np.where((kk==46)|(kk==47),.75,0))*ss(5,-25,e)+np.where(kk>=60,.55,0)*ss(22,-12,e);N[:,1]+=w*np.maximum(.10-N[:,1],0);N=un(N)      # 목덜미는 아래를 봐서 검게 죽는다: 빛 받는 방향만 세운다
    h['n']=b(np.round(N*127).astype('i1'))
def front(h):
    """앞모습을 시안에 고정: 가닥 앞 가장자리와 끝을 앞 화면에 비춰 시안 화소까지의 차이를 잰다. 그 차이를 front.json에 쌓아 가닥을 다시 짓는다(다 지은 뒤에 밀면 가장자리가 운다)"""
    import base64
    u=lambda s,t:np.frombuffer(base64.b64decode(s),t);P=warp.fwd(u(h['p'],'<i2').reshape(-1,3)/16384);K=u(h['k'],'u1');pj=base.PJ['front'];o_={}
    for j,(nme,sg,a,b_,t,o) in enumerate(LK):
        v=np.nonzero(K==60+2*j)[0];nc=o.get('nc',9);nr=o.get('nr',24)
        if len(v)!=nr*nc:print('?',nme,len(v),nr*nc);continue
        uv=pj(P[v])[:,:2].reshape(nr,nc,2);gt=lambda p:FX.get((round(sg*p[0],3),round(p[1],3))) or FX.get((round(p[0],3),round(p[1],3)))
        for q_,x_,y_ in o.get('fp',()):o_.setdefault('%g,%g'%(x_,y_),[]).append((np.array((x_,y_))-uv[-1,q_],'갈래'))
        if o.get('fk'):a=a[:-1];b_=[]
        for ed,L in((None,[] if o.get('fk') else [t]),(0,a),(-1,b_[-1:])):      # 뒤 가장자리는 일부러 이웃 밑으로 넓힌 것이라 끝만 잰다
           
            for p in L:
                g=gt(p)
                if not g:continue
                if ed is None:f=uv[-1].mean(0)
                else:e=uv[:,ed];f=np.concatenate([e[:-1]+(e[1:]-e[:-1])*q for q in np.linspace(0,1,8)[:-1,None]]);f=f[np.argmin(((f-g)**2).sum(1))]
                o_.setdefault('%g,%g'%g,[]).append((np.array(g)-f,nme+('끝' if ed is None else '')))
    l=sorted(((float(np.linalg.norm(np.mean([x[0] for x in v],0))),v[0][1],k) for k,v in o_.items()),reverse=True);print('앞 기준점 %d개 평균 %.1f 최대 %.1f'%(len(l),np.mean([x[0] for x in l]),l[0][0]),[(b,int(a),c) for a,b,c in l[:4]])
    for k,v in o_.items():
        c=np.array(OF.get(k,(0,0)))+np.clip(np.mean([x[0] for x in v],0)*.8,-25,25);OF[k]=[round(float(x),1) for x in np.clip(c,-70,70)*(1. if 170<float(k.split(',')[0])<830 else .35)]
    n=int(os.environ.get('FIT','0'))
    if n:json.dump(OF,open(OF_,'w'));os.environ['FIT']=str(n-1);sys.stdout.flush();os.execv(sys.executable,[sys.executable]+[os.path.abspath(__file__)]+_a[1:])
if not os.environ.get('NOFIT'):trim(h);sway(h);fit(h);front(h)
dn=next(x for x in J['hairs'] if x['id']=='dandy');h.update({k:dn[k] for k in('tex','fy','kc','ts','ro','col')});h.update(ec=1,id='layer',name='쉐도우 가르마펌',bang=1)
json.dump(h,open(os.environ.get('HOUT','/tmp/w/layer_h.json'),'w'))
if OUT!='/dev/null':J['hairs']=[x for x in J['hairs'] if x['id']!='layer']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
