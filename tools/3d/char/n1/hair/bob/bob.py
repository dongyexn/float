"""단발: ref/r3.png(앞·옆·뒤 각 700 화소)에서 윤곽과 가닥을 땄다.
뒷머리 = 이음 없는 한 덩어리(가마에서 끝단까지, 얕고 넓은 골 + 갈라진 끝단 + 안으로 말린 속벽), 그 위 앞머리 가닥, 맨 위 귀 앞 옆가닥"""
from petal import *
KX,KY,KS=.001432,.00148,.00142
yF=lambda v:.796-(np.asarray(v,float)-475)*KY
yS=lambda v:.796-(np.asarray(v,float)-493.5)*KS
def zS(u,y):
    u=np.asarray(u,float);z=.41-(u-65)*.001478;zl=np.interp(u,[65,388.5,672.5],[.41,.033,-.488]);w=ss(1.40,.80,y);return z*(1-w)+zl*w
TOP=1.456
fs=[(100,150),(60,215),(35,270),(28,310),(34,350),(50,400),(70,480),(100,560),(140,620)]
bs=[(500,90),(590,180),(650,300),(674,410),(676,490),(664,550),(650,600),(626,650),(590,690)]
ws=[(230,58),(170,95),(101,150),(66,210),(41,290),(23,380),(9,450),(1,510),(5,550),(26,600),(66,640),(116,680)]
f=np.array(fs,float);b=np.array(bs,float);w=np.array(ws,float)
Y=np.r_[.50,.545,.58,.61,.65,.70,.76,.82,.88,.95,1.02,1.09,1.16,1.23,1.29,1.34,1.38,1.41,1.43,TOP]
def itp(y,v):
    o=np.argsort(y);return g1(PC(np.asarray(y)[o],np.asarray(v)[o])(np.clip(Y,min(y),max(y))),.7,mode='nearest')
ZF=itp(np.r_[yS(f[:,1]),TOP],np.r_[.41-(f[:,0]-65)*.001478,0]);ZB=itp(np.r_[yS(b[:,1]),TOP],np.r_[(b[:,0]-65)*.001478-.41,0]);XW=itp(np.r_[yF(w[:,1]),TOP],np.r_[(350-w[:,0])*KX,0])
def cap(v,y0):
    i=np.searchsorted(Y,y0);v=v.copy();q=(Y[i:]-Y[i-1])/(TOP-Y[i-1]);v[i:]=np.maximum(v[i:],v[i-1]*np.sqrt(np.clip(1-q**2,0,1))*.96);v[-1]=0;return v
ZF,ZB,XW=cap(ZF,1.29),cap(ZB,1.29),cap(XW,1.29);H=Hull(Y,ZF,ZB,XW,n=2.12)
_A,_E=np.meshgrid(np.linspace(-180,180,361),np.linspace(-60,90,301));_R=R(dirv(_A.ravel(),_E.ravel())).reshape(_A.shape);print('부피-두피 최소',(H.T-_R)[60:].min(1)[::24].round(3))
from scipy.ndimage import gaussian_filter as _G
_m=_R+.026*ss(-25,10,_E)+.012;_k=.012;H.T=_G(_k*np.logaddexp(H.T/_k,_m/_k),(5,5),mode=('nearest','wrap'));H.T[-6:]=H.T[-6:].mean(1)[:,None]
def onhull(fix,axis,sgn):
    p=np.array(fix,float);lo,hi=0.,.62
    for _ in range(30):
        m=(lo+hi)/2;q=p.copy();q[axis]=sgn*m+(HO[axis] if axis==2 else 0);v=q-HO;l=np.linalg.norm(v)
        if l<H(un(v)[None])[0]:lo=m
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
        d=dirv(a,e+(90-e)*f_);d[0,0]=0;d[-1,0]=0;d=un(d);w=ss(.10,.45,f_);rows.append(HO+d*((R(d)+up)*(1-w)+(H(d)-.024+.019*ss(42,62,e+(90-e)*f_)+.0052*ss(38,56,e+(90-e)*f_)*ss(62,48,a))*w)[:,None]);uv.append(np.stack([.5+0*a,.9+0*a],-1));ao.append(aa+0*a)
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
def back(nr=42):
    ah=float(A0(-40.));B=np.array([ah]+BR+[360+q for q in BL]+[360-ah]);col=[];lob=[];q_=[]
    for i in range(len(B)-1):                                           # 가닥마다 세로줄: 가장자리에 촘촘히
        n=17 if i==len(BR) else 15;s=np.linspace(0,1,n);s=.5-.5*np.cos(np.pi*s)*.55-.5*(1-2*s)*.45;s=(s-s[0])/(s[-1]-s[0]);I=slice(0,n if i==len(B)-2 else n-1);col.append((B[i]+(B[i+1]-B[i])*s)[I]);lob.append(np.full(n,i)[I]);q_.append(s[I])
    a=np.concatenate(col);lob=np.concatenate(lob);q=np.concatenate(q_);Bi=B[1:-1]
    x=a[:,None]-Bi[None];j=np.abs(x).argmin(1);dx=np.radians(x[np.arange(len(a)),j])*.40;sg=np.where(Bi[j]<180,1,-1)                     # 가까운 갈래까지 거리(m)
    # 끝단: 가닥마다 뒤 가운데 쪽 모서리가 조금 길고, 갈래에서 파인다
    tip=np.where(a<180,q,1-q);mid=lob==len(BR);bd=(q==0)&(lob>0);sd_=(a<180)&(lob>0)
    yh=.582-.010*ss(100,180,np.minimum(a,360-a))
    # 옆 가닥: 뒤 가운데 쪽 모서리만 뾰족하게 길고, 이어지는 가닥은 살짝 위에서 시작한다. 가운데는 아래로 볼록
    yh=yh+np.where(mid,.014*np.abs(2*q-1)**2.2-.014,.003*(1-tip)**2-.005*tip**1.6);yh=np.where(bd,.582-.010*ss(100,180,np.minimum(a,360-a))-.005,yh);_g=np.linspace(a[0],a[-1],1600);yh=np.interp(a,_g,g1(np.interp(_g,a,yh+.017*np.exp(-(dx/.014)**2)),6,mode='nearest'))      # 갈래는 짧은 V로 매끈하게
    yh=yh+.014*ss(26,0,np.minimum(a-ah,360-ah-a))
    cu=.052-.006*ss(130,165,np.minimum(a,360-a));eh=elof(np.where(a>180,a-360,a),yh,cu);t=np.linspace(0,1,nr);t=t**.82
    lh=dx*-sg                                                            # +: 뒤 가운데 쪽 가닥(위에 얹힘), -: 앞쪽 가닥(밑)
    rows=[];uvs=[];aos=[];dd=[]
    fr=np.minimum(a-ah,360-ah-a)                                          # 앞 가장자리에서
    s1=(a-ah)/(360-2*ah)
    def azf(e):                                                          # 높이마다 세로줄의 방위(앞선 곡선은 앞쪽 줄만 따라간다)
        a0=A0(e);return a+(a0+(360-2*a0)*s1-a)*(1-ss(0,85,fr))-np.where(a<180,1,-1)*15*ss(-22,-52,e)*(1-ss(0,42,fr))
    for k_,t_ in enumerate(t):
        e=89.8+(eh-89.8)*t_;az=azf(e)
        d=dirv(az,e);dep=.003+.021*ss(.22,.85,t_);g=np.where(lh<0,np.exp(-(np.abs(lh)/(.018+.014*ss(.7,1,t_)))**1.5)*(.9-.35*ss(.8,1,t_)),np.exp(-(np.abs(lh)/.040)**1.3)*(1-.4*ss(.8,1,t_)));r=H(d)-dep*g*ss(.06,.3,t_)+.010*(1-np.abs(2*q-1)**2.2)*ss(.2,.75,t_)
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
# ---- 앞머리
kw=dict(layer=2,low=.0,off=-.003,bulge=.016,edge=.016,nr=24,nc=8,wrap=.022,root=.003,grow=.020,el=(64,34),sk=0.,wr=.35)
C0=CR(0)
def mid(u,v):return [un(np.array([0,yS(v),.41-(u-65)*.001478])-HO)]          # 가운데 줄 위 한 점
PF=mid(286,60)                                                             # 앞머리가 나오는 자리(가르마 앞 끝)
PB=mid(322,56)                                                             # 뿌리는 옆가닥 밑으로 더 들어가 숨는다
X=lambda x:[(350+(x-350)*.42,115),(350+(x-350)*.68,165),(x,235)]             # 가르마 끝에서 부챗살로 곧게 퍼진다
petal(M,H,'앞2',PB+F_(*X(212),(196,290)),PB+F_(*X(255),(228,285)),F_((184,345))[0],**dict(kw,off=-.008))
petal(M,H,'앞6',PB+F_(*X(452),(478,295)),PB+F_(*X(500),(518,295)),F_((507,350))[0],**dict(kw,off=-.008))
petal(M,H,'앞1',mx(PB+S_((262,100),(272,200),(268,300),(262,370))),PB+F_(*X(217),(170,335)),mx(S_((250,436)))[0],**dict(kw,nc=10))
petal(M,H,'앞7',PB+F_(*X(488),(522,328)),PB+S_((262,100),(272,200),(268,300),(262,370)),S_((250,436))[0],**dict(kw,nc=10))
petal(M,H,'앞1나',PB+F_(*X(128),(98,325)),PB+F_(*X(190),(158,325)),F_((104,386))[0],**dict(kw,off=.001))
petal(M,H,'앞7나',PB+F_(*X(512),(540,330)),PB+F_(*X(578),(604,325)),F_((588,390))[0],**dict(kw,off=.001))
petal(M,H,'앞3',PB+F_(*X(247),(262,312)),PB+F_(*X(300),(303,325)),F_((308,374))[0],**kw)
petal(M,H,'앞5',PB+F_(*X(398),(425,325)),PB+F_(*X(446),(460,312)),F_((463,372))[0],**kw)
petal(M,H,'앞4',PB+F_(*X(290),(312,345),(338,374)),PB+F_(*X(402),(411,345),(401,372)),F_((371,383))[0],**dict(kw,off=.001,nc=9))
# ---- 귀 앞 옆가닥(양쪽): 가운데 가르마에서 만나 귀 앞으로 내려온다
ks=dict(layer=3,bulge=.012,edge=.018,nr=36,nc=9,wrap=.022,root=.0,grow=.0,et=(.17,.50),wr=1.,sk=.013)
for m,t in((1,'L'),(-1,'R')):
    s=(lambda L:L) if m>0 else mx
    petal(M,H,'옆속'+t,s(mid(300,60)+S_((262,110),(290,210),(306,340),(306,450),(286,560))),s(C0+S_((326,110),(366,210),(388,320),(376,425),(334,560))),s(S_((272,634)))[0],**dict(ks,off=-.010,tk=.95))
    petal(M,H,'옆겉'+t,s(PF+S_((228,110),(218,200),(225,330),(232,450),(224,555))),s(C0+S_((310,110),(338,210),(360,330),(360,430),(318,555))),s(S_((206,642)))[0],**dict(ks,off=.007,nc=12,tk=.95))
z=finish(M,H,crown=(CR(0)[0],.50,.16));np.savez('/tmp/bob.npz',**z);print('점',len(z['V']),'사각형',len(z['Q']),np.isnan(z['V']).sum())
