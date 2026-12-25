"""단발: ref/r3.png(앞·옆·뒤 각 700 화소)에서 윤곽과 가닥을 땄다.
뒷머리 = 이음 없는 한 덩어리(가마에서 끝단까지, 얕고 넓은 골 + 갈라진 끝단 + 안으로 말린 속벽), 그 위 앞머리 가닥, 맨 위 귀 앞 옆가닥"""
from petal import *
KX,KY,KS=.001432,.00148,.00142
yF=lambda v:.796-(np.asarray(v,float)-475)*KY
yS=lambda v:.796-(np.asarray(v,float)-493.5)*KS
def zS(u,y):
    u=np.asarray(u,float);z=.41-(u-65)*.001478;zl=np.interp(u,[65,388.5,672.5],[.41,.033,-.488]);w=ss(1.40,.80,y);return z*(1-w)+zl*w
TOP=1.452
fs=[(168,84),(104,114),(54,152),(18,206),(0,262),(-4,310),(6,350),(28,400),(58,480),(95,560),(140,620)]
bs=[(512,86),(604,172),(660,292),(686,400),(692,470),(692,540),(690,600),(688,650),(686,690)]
ws=[(248,46),(186,74),(136,108),(96,150),(66,210),(41,290),(26,380),(17,450),(13,510),(14,550),(18,600),(24,640),(32,680)]
f=np.array(fs,float);b=np.array(bs,float);w=np.array(ws,float)
Y=np.r_[.48,.51,.535,.56,.585,.61,.64,.67,.705,.74,.78,.82,.88,.95,1.02,1.09,1.16,1.23,1.29,1.34,1.38,1.41,1.43,TOP]
def itp(y,v):
    o=np.argsort(y);return g1(PC(np.asarray(y)[o],np.asarray(v)[o])(np.clip(Y,min(y),max(y))),.7,mode='nearest')
ZF=itp(np.r_[yS(f[:,1]),TOP],np.r_[.41-(f[:,0]-65)*.001478,0]);ZB=itp(np.r_[yS(b[:,1]),TOP],np.r_[(b[:,0]-65)*.001478-.41,0]);XW=itp(np.r_[yF(w[:,1]),TOP],np.r_[(350-w[:,0])*KX,0])
def cap(v,y0):
    i=np.searchsorted(Y,y0);v=v.copy();q=(Y[i:]-Y[i-1])/(TOP-Y[i-1]);v[i:]=np.maximum(v[i:],v[i-1]*np.sqrt(np.clip(1-q**2,0,1))*.96);v[-1]=0;return v
KC=1-.42*np.clip((.92-Y)/.38,0,1.12)**2.4                              # 아래는 부피째 안으로 둥글게 말린다
ZF,ZB,XW=cap(ZF,1.29)*KC,cap(ZB,1.29)*(1-1.22*(1-KC)),cap(XW,1.29)*(1-.88*(1-KC));H=Hull(Y,ZF,ZB,XW,n=2.12)
_A,_E=np.meshgrid(np.linspace(-180,180,361),np.linspace(-60,90,301));_R=R(dirv(_A.ravel(),_E.ravel())).reshape(_A.shape);print('부피-두피 최소',(H.T-_R)[60:].min(1)[::24].round(3))
from scipy.ndimage import gaussian_filter as _G
_m=_R+.026*ss(-25,10,_E)+.012;_k=.012;H.T=_G(_k*np.logaddexp(H.T/_k,_m/_k),(5,5),mode=('nearest','wrap'));H.T[-6:]=H.T[-6:].mean(1)[:,None]
# 옆면 부피: 옆머리와 앞머리가 같이 얹히는 면. 관자놀이까지는 전체 부피와 같고, 그 아래는 볼 쪽으로 붙으며 한 번에 흐르는 완만한 활
_y2=[.48,.535,.56,.585,.61,.64,.67,.705,.74,.78,.82,.88,.95,1.02,1.09,1.16];_x2=[.290,.325,.339,.352,.365,.377,.388,.399,.408,.418,.425,.432,.436,.435,.429,.413]
XW2=np.where(Y<1.2,PC(_y2,_x2)(np.minimum(Y,1.16)),XW);ZF2=ZF/KC*(1-.10*(1-KC));H2=Hull(Y,ZF2,ZB,XW2,n=2.12)
_k=.010;H2.T=_k*np.logaddexp(H2.T/_k,(_R+.020*ss(-25,10,_E)+.008)/_k)
_b=np.clip(ss(72,100,np.abs(_A))*ss(-4,14,_E)+ss(22,42,_E),0,1);H2.T=_G(H2.T*(1-_b)+H.T*_b,(6,6),mode=('nearest','wrap'));H2.T[-6:]=H.T[-6:]
HB=lambda d:np.minimum(H(d),H2(d))
HA=[H]
def onhull(fix,axis,sgn):
    p=np.array(fix,float);lo,hi=0.,.62
    for _ in range(30):
        m=(lo+hi)/2;q=p.copy();q[axis]=sgn*m+(HO[axis] if axis==2 else 0);v=q-HO;l=np.linalg.norm(v)
        if l<HA[0](un(v)[None])[0]:lo=m
        else:hi=m
    q=p.copy();q[axis]=sgn*lo+(HO[axis] if axis==2 else 0);return un(q-HO)
F_=lambda *P:[onhull([(u-350)*KX,yF(v),0],2,1) for u,v in P]
S_=lambda *P:[onhull([0,yS(v),zS(u,yS(v))],0,1) for u,v in P]
mx=lambda L:[d*[-1,1,1] for d in L]
CR=lambda a:[un(np.array([.004*np.sin(np.radians(a)),1.,.004*np.cos(np.radians(a))-.004]))]     # 가마 한 점
M=Mesh()
# ---- 두피 바탕(가닥 사이로 살이 안 보이게)
hem=[(0,27),(14,27),(28,25),(40,22),(52,17),(60,11),(66,3),(74,-8),(84,-11),(89,-14),(94,-20),(100,-27),(106,-30),(118,-32),(150,-33),(180,-33)]
def base():
    P=dirv(*np.array(hem,float).T);P[0,0]=0;P[-1,0]=0;c=curve(P,70);a,e=azel(c);a=np.abs(a);a[-1]=180;rows=[];uv=[];ao=[]
    for f_,up,aa in((.012,-.004,.6),(0,.003,.7),(.03,.010,.8),(.10,.014,.85),(.16,.015,.9),(.23,.016,.9),(.30,.016,.9),(.38,.017,.9),(.46,.017,.9),(.55,.018,.9),(.65,.018,.9),(.75,.018,.9),(.82,.018,.9),(.88,.018,.9),(.94,.018,.9),(.9995,.018,.9)):
        d=dirv(a,e+(90-e)*f_);d[0,0]=0;d[-1,0]=0;d=un(d);w=ss(.10,.45,f_);rows.append(HO+d*((R(d)+up)*(1-w)+(HB(d)-.024+.019*ss(42,62,e+(90-e)*f_)+.0052*ss(38,56,e+(90-e)*f_)*ss(62,48,a))*w)[:,None]);uv.append(np.stack([.5+0*a,.9+0*a],-1));ao.append(aa+0*a)
    for m in(1,-1):M.grid(np.stack(rows,1)*[m,1,1],np.stack(uv,1),np.stack(ao,1),'밑머리'+'LR'[m<0],0*np.stack(ao,1),0)
base()
# ---- 뒷머리 한 덩어리
# 앞 가장자리(귀 뒤): 옆 그림에서 딴 선 → 앙각별 방위
ed=np.array([[float(q[0]) for q in azel(d[None])] for d in S_((262,110),(290,200),(322,320),(352,380),(384,420),(432,452),(438,500),(426,560),(398,640))]);o=np.argsort(ed[:,1]);_e=PC(np.r_[ed[o,1],90],np.r_[ed[o,0],ed[o,0][-1]])
_x=np.linspace(-70,90,321);_y=g1(np.interp(_x,[-70,-25,-12,6,30,90],[94,96,95,85,77,71]),12,mode='nearest')
A0=lambda e:np.interp(e,_x,_y)                                          # 완만한 앞선: 귀 모양을 따라 굽이치면 그 물결이 뒤쪽 결까지 번진다
BL=[-158,-131];BR=[128,156]                                  # 가닥이 갈라지는 방위(좌우 조금 다르게)
def elof(az,y,cu=0.):                                                         # 부피 위에서 높이 y가 되는 앙각
    lo=np.full(len(az),-62.);hi=np.full(len(az),10.)
    for _ in range(26):
        m=(lo+hi)/2;d=dirv(az,m);p=HO[1]+d[:,1]*(H(d)-cu);lo=np.where(p<y,m,lo);hi=np.where(p<y,hi,m)
    return (lo+hi)/2
AH=[0]
def back(nr=28):
    A0=lambda e:globals()['A0'](e)+7*ss(40,5,e);ah=float(A0(-40.));B=np.array([ah]+BR+[360+q for q in BL]+[360-ah]);col=[];lob=[];q_=[]
    for i in range(len(B)-1):                                           # 가닥마다 세로줄: 가장자리에 촘촘히
        n=17 if i==len(BR) else 13;s=np.linspace(0,1,n);s=.5-.5*np.cos(np.pi*s)*.55-.5*(1-2*s)*.45;s=(s-s[0])/(s[-1]-s[0]);I=slice(0,n if i==len(B)-2 else n-1);col.append((B[i]+(B[i+1]-B[i])*s)[I]);lob.append(np.full(n,i)[I]);q_.append(s[I])
    a=np.concatenate(col);lob=np.concatenate(lob);q=np.concatenate(q_);Bi=B[1:-1]
    x=a[:,None]-Bi[None];j=np.abs(x).argmin(1);dx=np.radians(x[np.arange(len(a)),j])*.40;sg=np.where(Bi[j]<180,1,-1)                     # 가까운 갈래까지 거리(m)
    # 끝단: 가닥마다 뒤 가운데 쪽 모서리가 조금 길고, 갈래에서 파인다
    tip=np.where(a<180,q,1-q);mid=lob==len(BR);bd=(q==0)&(lob>0);sd_=(a<180)&(lob>0)
    yh=.582-.010*ss(100,180,np.minimum(a,360-a))
    # 옆 가닥: 뒤 가운데 쪽 모서리만 뾰족하게 길고, 이어지는 가닥은 살짝 위에서 시작한다. 가운데는 아래로 볼록
    yh0=yh;yh=yh+np.where(mid,.014*np.abs(2*q-1)**2.2-.014,.003*(1-tip)**2-.005*tip**1.6);yh=np.where(bd,.582-.010*ss(100,180,np.minimum(a,360-a))-.005,yh);_g=np.linspace(a[0],a[-1],1600);yh=np.interp(a,_g,g1(np.interp(_g,a,yh+.017*np.exp(-(dx/.014)**2)),6,mode='nearest'))      # 갈래는 짧은 V로 매끈하게
    _t=np.array([102,124,149,187,206,235,257.]);yh=yh0+.036+0.030*ss(0,14,np.abs(a[:,None]-_t[None]).min(1))+.014*ss(26,0,np.minimum(a-ah,360-ah-a))                 # 밑층은 가닥 끝보다 짧고 갈래 없이 매끈하다
    cu=.012+0*a;eh=elof(np.where(a>180,a-360,a),yh,cu);t=np.linspace(0,1,nr);t=t**.82
    lh=dx*-sg                                                            # +: 뒤 가운데 쪽 가닥(위에 얹힘), -: 앞쪽 가닥(밑)
    rows=[];uvs=[];aos=[];dd=[]
    fr=np.minimum(a-ah,360-ah-a)                                          # 앞 가장자리에서
    s1=(a-ah)/(360-2*ah);AH[0]=ah
    def azf(e):                                                          # 높이마다 세로줄의 방위(앞선 곡선은 앞쪽 줄만 따라간다)
        a0=A0(e);return a+(a0+(360-2*a0)*s1-a)*(1-ss(0,85,fr))-np.where(a<180,1,-1)*0
    for k_,t_ in enumerate(t):
        e=89.8+(eh-89.8)*t_;az=azf(e)
        d=dirv(az,e);dep=.003+.021*ss(.22,.85,t_);g=np.where(lh<0,np.exp(-(np.abs(lh)/(.018+.014*ss(.7,1,t_)))**1.5)*(.9-.35*ss(.8,1,t_)),np.exp(-(np.abs(lh)/.040)**1.3)*(1-.4*ss(.8,1,t_)));g=g*0;r=H(d)-.004*ss(0,.1,t_)-.020*ss(.12,.45,t_)
        r=r-.020*np.exp(-fr/3.2)*ss(.1,.5,t_)-.014*ss(9,0,fr)*ss(.55,.25,t_)*ss(0,.03,t_)                             # 앞 가장자리는 둥글게 눕는다
        r=r-cu*ss(.70,1.0,t_)**1.8-.002*ss(.35,.05,t_)*ss(40,15,fr)
        rows.append(HO+d*r[:,None]);dd.append((d,r));uvs.append(np.stack([.5+0*a,np.full(len(a),t_*.84)],-1));aos.append(1-.22*g*ss(.2,.9,t_))
    # 말려 들어가는 끝단과 속벽
    d,r=dd[-1];df=H(d)-r                                               # 겉 끝이 부피에서 들어간 만큼 속벽도 같이 들어간다
    for k_,(up,inn,aa) in enumerate(((.5,.010,.82),(1.5,.022,.76),(4,.032,.7),(8,.039,.67),(13,.045,.65),(19,.051,.64),(26,.057,.63),(34,.063,.62))):
        d2=dirv(azf(eh+up)+np.where(a<180,1,-1)*np.minimum(up*.4,5)*np.exp(-fr/6.),eh+up);r2=np.maximum(H(d2)-df*max(.35,1-up/40)-inn*.8,R(d2)+.004);rows.append(HO+d2*r2[:,None]);uvs.append(np.stack([.5+0*a,np.full(len(a),.97)],-1));aos.append(np.full(len(a),aa))
    P=np.stack(rows,1);T=np.r_[t,np.ones(8)][None]*np.ones((len(a),1));U=np.stack(uvs,1)
    U[...,0]=(.5+np.where(lob%2,.5-q,q-.5)*.86)[:,None]
    M.grid(P,U,np.stack(aos,1),'뒷머리',ss(.45,1,T)**1.4*.8,1)
    # 앞 가장자리 두께(겉 → 속)
    for side in(0,-1):
        o_=P[side,2:nr];i_=[];n_=len(o_)
        for q0 in o_:
            v=q0-HO;l=np.linalg.norm(v);dn=v/l;az,e=azel(dn[None]);dn2=dirv(az+(5. if side==0 else -5.),e)[0];i_.append([HO+un(dn*(1-g)+dn2*g)*max(l-dp,float(R(dn[None])[0])+.003) for g,dp in((0,0),(.10,.012),(.5,.026),(1.,.034))])
        i_=np.array(i_);M.grid(i_,np.stack([np.full((n_,4),.03),np.repeat(t[2:nr,None],4,1)],-1),np.repeat(np.array([[.95,.82,.72,.66]]),n_,0),'뒷머리끝'+'LR'[side]+'_턱',np.repeat(ss(.45,1,t[2:nr,None])**1.4*.8,4,1),1)
back()
# ---- 뒷머리 겉 가닥: 위는 모두 한 면, 아래로 가며 갈라져 뾰족하게 말린다(댄디컷 뒷머리처럼)
def strand(name,b0,b1,at,yt,ys=.85,curl=0.,pw=.58,off=.0,front=0,**k):
    """b0·b1: 두 가장자리 방위(0~360, 뒤=180), at·yt: 끝의 방위·높이, ys: 좁아지기 시작하는 높이, front: 1이면 b0, -1이면 b1이 귀 뒤 앞선을 따른다"""
    w=lambda a:a-360 if a>180 else a;D=lambda a,e:dirv(np.array([w(a)]),np.array([float(e)]))[0]
    ey=lambda a,y,c=0.:float(elof(np.array([w(a)]),y,c)[0])
    U=np.r_[0,.12,.25,.38,.5,.62,.73,.83,.91,.97]                          # 좁아지기 시작~끝. 폭은 (1-u)^.62 로 볼록하게
    def edge(b,sg,fr):
        ys_=[(y,0.) for y in(.93,)]+[(ys+(yt-ys)*u,1-(1-u)**pw) for u in U];cc=np.zeros(len(ys_)+1)
        for it in range(4):                                              # 말림 때문에 줄어드는 만큼을 되풀어 맞춘다
            L=[D((A0(e) if sg>0 else 360-A0(e)) if fr else b,e) for e in(72,55,38,20,6)]
            for (y,m),c in zip(ys_,cc):
                e=ey(b,y,c);bb=(A0(e)-9*ss(.78,yt,y) if sg>0 else 360-A0(e)+9*ss(.78,yt,y)) if fr else b
                a=bb+(at-bb)*m;L.append(D(a,ey(a,y,c)))
            Z=np.array(C0+L+[D(at,ey(at,yt,curl))]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Z,axis=0),axis=1))];f=l/l[-1];f=np.where(f>.6,.6+.4*(1-(1-(f-.6)/.4)**(1/1.25)),f);cc=curl*ss(.68,1,f[6:])**1.6
        return L
    petal(M,H,name,C0+edge(b0,1,front==1),C0+edge(b1,-1,front==-1),D(at,ey(at,yt,curl)),off=off,curl=curl,**{**kt,**k})
C0=CR(0)
kt=dict(zs=.0005,z0=-.0045,layer=1,low=.0,bulge=.020,edge=.020,nr=28,nc=8,wrap=.024,root=.0,grow=.007,el=(46,2),sk=0.,wr=.35,tk=1.)
for n_,b0,b1,at,yt in(('a',107,131,117,.592),('b',126,150,138,.588),('c',153,178,166,.568),('d',186,210,198,.570),('e',204,228,217,.586),('f',232,256,246,.594)):strand('뒤사'+n_,b0,b1,at,yt,off=-.020,bulge=.004,nc=5,nr=22)      # 갈래 사이로 비치는 속가닥
# 위쪽에선 이웃과 경계를 맞댄다(겹치면 서로 파고들어 톱니가 생긴다)
strand('뒤1L',A0(0),117,102,.574,front=1);strand('뒤1R',246,360-A0(0),257,.578,front=-1)
strand('뒤2L',117,138,124,.566,ys=.82);strand('뒤2R',216,246,235,.556,ys=.88)
strand('뒤3L',138,165,149,.556,ys=.88);strand('뒤3R',198,216,206,.570,ys=.80)
strand('뒤0',165,198,187,.550,nc=11)
HA[0]=H2
# ---- 앞머리
kw=dict(layer=2,low=.0,off=-.003,bulge=.022,edge=.022,nr=21,nc=8,wrap=.022,root=.003,grow=.018,el=(56,28),zs=.0007,sk=0.,wr=.35,curl=.024,tk=1.,cv=.12)
def mid(u,v):return [un(np.array([0,yS(v),.41-(u-65)*.001478])-HO)]          # 가운데 줄 위 한 점
PF=mid(306,57)                                                             # 앞머리가 나오는 자리(가르마 앞 끝)
PB=CR(0)                                                             # 뿌리는 옆가닥 밑으로 더 들어가 숨는다
X=lambda x:[(350+(x-350)*.42,115),(350+(x-350)*.68,165),(x,235)]             # 가르마 끝에서 부챗살로 곧게 퍼진다
# 이마 높이(FY0)에서의 각도를 가마까지 그대로 잇는다: 정면 좌표로만 놓으면 위에서 볼 때 가운데로 몰렸다가 이마에서만 벌어진다(긴생머리 15판과 같은 방법)
FY0=1.16
def fan(L):
    c=curve(L,61);y=(HO+c*H2(c)[:,None])[:,1];h=np.hypot(c[:,0],c[:,2]);p=HO+c*H2(c)[:,None];a=np.arctan2(c[:,0],c[:,2]);i=int(np.argmin(np.abs(y-FY0)))
    if abs(np.degrees(a[i]))>62:return L      # 옆머리 밑으로 들어가는 바깥 선은 그대로
    w=ss(FY0-.05,FY0+.06,y);w[:3]=1;a=a*(1-w)+a[i]*w;print('각도 %.0f'%np.degrees(a[i]),end=' ')
    return [q_ for q_ in np.stack([h*np.sin(a),c[:,1],h*np.cos(a)],1)]
_petal=petal
def petal(M,H,name,L,Rr,tip,**k):return _petal(M,H,name,fan(L),fan(Rr),tip,**k) if name.startswith('앞') else _petal(M,H,name,L,Rr,tip,**k)
petal(M,H2,'앞1',mx(PB+S_((262,100),(272,200),(268,300),(262,370))),PB+F_(*X(217),(170,335)),mx(S_((270,350)))[0],**dict(kw,nc=9,off=-.014,bulge=.003))
petal(M,H2,'앞7',PB+F_(*X(488),(522,328)),PB+S_((262,100),(272,200),(268,300),(262,370)),S_((270,350))[0],**dict(kw,nc=9,off=-.014,bulge=.003))
petal(M,H2,'앞1나',mx(PB+S_((256,100),(264,200),(262,300),(256,350))),PB+F_(*X(184),(160,322)),F_((110,408))[0],**dict(kw,off=-.006,bulge=.018,nc=10))
petal(M,H2,'앞7나',PB+F_(*X(518),(542,322)),PB+S_((256,100),(264,200),(262,300),(256,350)),F_((592,404))[0],**dict(kw,off=-.006,bulge=.018,nc=10))
petal(M,H2,'앞2',PB+F_(*X(166),(140,316)),PB+F_(*X(255),(228,288)),F_((172,362))[0],**dict(kw,off=.001,nc=10))      # 옆쪽 앞머리는 한쪽에 넓은 가닥 둘(2026-12-25 사용자: 가닥 수를 줄여야 예쁘다)
petal(M,H2,'앞6',PB+F_(*X(448),(474,290)),PB+F_(*X(536),(562,316)),F_((534,372))[0],**dict(kw,off=.001,nc=10))
petal(M,H2,'앞3',PB+F_(*X(247),(258,300)),PB+F_(*X(302),(306,318)),F_((294,366))[0],**kw)
petal(M,H2,'앞5',PB+F_(*X(398),(424,318)),PB+F_(*X(448),(462,300)),F_((472,382))[0],**kw)
petal(M,H2,'앞4',PB+F_(*X(290),(310,330)),PB+F_(*X(402),(408,325)),F_((384,387))[0],**dict(kw,off=.001,nc=9))
# ---- 귀 앞 옆가닥(양쪽): 가운데 가르마에서 만나 귀 앞으로 내려온다
ks=dict(layer=3,bulge=.012,edge=.018,nr=28,nc=8,wrap=.022,root=.0,grow=.0,et=(.17,.50),wr=1.,sk=.007)
for m,t in((1,'L'),(-1,'R')):
    s=(lambda L:L) if m>0 else mx
    petal(M,H2,'옆속'+t,s(mid(300,60)+S_((262,110),(290,210),(306,340),(306,450),(286,560))),s(C0+S_((326,110),(366,210),(388,320),(376,425),(334,560))),s(S_((272,634)))[0],**dict(ks,off=-.010,tk=1.))
    petal(M,H2,'옆겉'+t,s(PF+S_((214,110),(202,200),(195,310),(200,430),(212,550))),s(C0+S_((310,110),(338,210),(360,330),(360,430),(318,555))),s(S_((232,640)))[0],**dict(ks,off=.0045,nc=11,tk=1.))
z=finish(M,H,H2=H2,crown=(CR(0)[0],.50,.16));
_V=z['V'];_nm=np.array([str(n) for n in z['names']])[z['K']];_c=(HO+CR(0)[0]*H2(CR(0)[0][None])[0]);_r=np.hypot(_V[:,0]-_c[0],_V[:,2]-_c[2]);_ot=np.array([n[0] in '뒤앞옆' and not n.endswith(('_턱','속L','속R')) for n in _nm]);_ap=(_r<.006)&(_V[:,1]>_c[1]-.02)&_ot;_t=np.array([_c[0],_V[_ap][:,1].max(),_c[2]]);_V[_ap]=_t;print('가마 모음',_ap.sum(),_t)      # 가마 꼭짓점을 한 점으로
# 정수리에서 가닥 가장자리를 이웃 속으로 살짝 묻는다(반대쪽에서 낮게 볼 때 들린 밑면이 검은 선으로 비치지 않게)
from collections import Counter as _C
_K=z['K'];_nk=np.array([str(n) for n in z['names']]);_mn=np.array([n[0] in '뒤앞' and not n.startswith(('뒷','뒤사')) and not n.endswith('_턱') for n in _nk]);_ed=_C();_vk={};_key=lambda i:(int(_K[i]),)+tuple(np.round(_V[i]*2e4).astype(int))
for q in z['Q'][_mn[_K[z['Q'][:,0]]]]:
    k=[_key(i) for i in q]
    for i,kk in zip(q,k):_vk.setdefault(kk,set()).add(i)
    for a_,b_ in zip(k,k[1:]+k[:1]):
        if a_!=b_:_ed[tuple(sorted((a_,b_)))]+=1
_bv=sorted({i for e,c in _ed.items() if c==1 for kk in e for i in _vk[kk]}|set(np.where(np.array([n[0] in '뒤앞' and not n.startswith(('뒷','뒤사')) and n.endswith('_턱') for n in _nk])[_K])[0]));_yb=_V[_bv][:,1]
_wd=np.where(np.array([n[0]=='앞' for n in _nk])[_K[_bv]],.0045,.0010)*ss(1.32,1.38,_yb)*(1-ss(1.4490,1.4525,_yb));_V[_bv]=_V[_bv]-un(_V[_bv]-np.array([0,1.0,0]))*_wd[:,None];print('묻은 가장자리',(_wd>0).sum())
import opt;z=opt.cull(z);np.savez('/tmp/bob.npz',**z);print('점',len(z['V']),'사각형',len(z['Q']),np.isnan(z['V']).sum())
