"""시스루 단발(참고: 사용자가 준 검은 머리 4면 그림, 2026-12-29). python3 seethru.py [n1game.json] [나갈 파일] — 'seethru' 하나만 바꾼다.
 그림은 바람에 날리는 순간이라 가만히 있을 때 모양으로 바꿨다(왼쪽으로 날린 옆머리를 곧게 내리고 좌우를 맞춤). 머리띠는 넣지 않는다.
 구조: 두피 바탕 → 뒷머리 받침 한 장 → 뒷머리 가닥(거의 일자 끝단) → 귀 뒤로 쓸어 넘긴 옆 → 가는 앞머리(사이로 이마가 보임) → 귀 앞으로 떨어지는 가는 한 가닥"""
import sys,os,json,base64
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;os.environ['HSRC']=SRC
from petal import *
from scipy.ndimage import gaussian_filter as _G
# ---- 부피(높이 → 옆·앞·뒤)
T_=np.array([ # y, 옆, 앞, 뒤, 옆2(앞·옆머리가 얹히는 면)
[.44,.425,.36,.355,.330],[.50,.452,.40,.400,.352],[.56,.476,.44,.437,.375],[.62,.493,.46,.464,.398],[.70,.507,.49,.488,.422],[.78,.514,.52,.499,.440],[.86,.514,.54,.500,.452],[.94,.511,.558,.496,.462],
[1.02,.503,.578,.486,.466],[1.10,.489,.588,.468,.462],[1.18,.464,.580,.440,.446],[1.26,.427,.556,.398,.420],[1.33,.379,.513,.348,.379],[1.39,.318,.446,.288,.318],[1.44,.235,.345,.205,.235],[1.47,.150,.235,.120,.150],[1.487,0,0,0,0]])
Y,XW,ZF,ZB,X2=T_.T;_f=np.linspace(.44,1.487,60)
def den(v):p=PC(Y,v)(_f);p[-1]=0;return p
_y=_f;H=Hull(_y,den(ZF),den(ZB),den(XW),n=2.12);H2=Hull(_y,den(ZF),den(ZB),den(X2),n=2.12)
_A,_E=np.meshgrid(np.linspace(-180,180,361),np.linspace(-60,90,301));_R=R(dirv(_A.ravel(),_E.ravel())).reshape(_A.shape)
for h_ in(H,H2):
    _m=_R+.030*ss(-25,10,_E)+.010;_k=.010;h_.T=_G(_k*np.logaddexp(h_.T/_k,_m/_k),(4,4),mode=('nearest','wrap'));h_.T[-6:]=h_.T[-6:].mean(1)[:,None]
_b=np.clip(ss(72,100,np.abs(_A))*ss(-10,10,_E)+ss(20,42,_E),0,1);H2.T=_G(H2.T*(1-_b)+H.T*_b,(5,5),mode=('nearest','wrap'));H2.T[-6:]=H.T[-6:]
def onhull(h,fix,axis,sgn):
    p=np.array(fix,float);lo,hi=0.,.75
    for _ in range(30):
        m=(lo+hi)/2;q=p.copy();q[axis]=sgn*m+(HO[axis] if axis==2 else 0);v=q-HO
        if np.linalg.norm(v)<h(un(v)[None])[0]:lo=m
        else:hi=m
    q[axis]=sgn*lo+(HO[axis] if axis==2 else 0);return un(q-HO)
F=lambda *P:[onhull(H2,[x,y,0],2,1) for x,y in P]      # 정면 (x, y)
S=lambda *P:[onhull(H2,[0,y,z],0,1) for z,y in P]      # 옆면 (z, y), +x 쪽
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
# ---- 뒷머리
_x=np.linspace(-70,90,321);_ya=g1(np.interp(_x,[-70,-50,-30,-12,6,25,50,90],[88,90,94,94,90,80,68,62]),12,mode='nearest');A0=lambda e:np.interp(e,_x,_ya)      # 앞 가장자리(귀 뒤)
def elof(az,y,cu=0.):
    lo=np.full(len(az),-66.);hi=np.full(len(az),10.)
    for _ in range(26):
        m=(lo+hi)/2;d=dirv(az,m);p=HO[1]+d[:,1]*(H(d)-cu);lo=np.where(p<y,m,lo);hi=np.where(p<y,hi,m)
    return (lo+hi)/2
YB=.545
def back(nr=26,n=81):      # 받침 한 장: 가닥 사이로 속이 비지 않게. 끝은 가닥보다 짧다
    s1=np.linspace(0,1,n);a_=90+s1*180;yh=YB+.030-.014*np.abs(np.sin(np.radians(a_)*6.5+.4))**.8+.008*np.cos(np.radians(a_)*3.1);eh=elof(np.where(a_>180,a_-360,a_),yh);t=np.linspace(0,1,nr)**.85;rows=[];uv=[];ao=[]
    fr=np.minimum(s1,1-s1)*180
    for t_ in t:
        e=89.8+(eh-89.8)*t_;a0=A0(e)+5;az=a0+(360-2*a0)*s1;d=dirv(az,e);r=H(d)-.004*ss(0,.1,t_)-.024*ss(.10,.45,t_)-.012*np.exp(-fr/4.)*ss(.1,.5,t_);rows.append(HO+d*np.maximum(r,R(d)+.004)[:,None]);uv.append(np.stack([.5+0*a_,np.full(n,t_*.84)],-1));ao.append(1-0*a_)
    e=eh
    for up,inn,aa in((1,.012,.8),(4,.030,.7),(10,.044,.66),(18,.054,.64),(28,.062,.62),(38,.066,.62)):
        e2=eh+up;a0=A0(e2)+5;az=a0+(360-2*a0)*s1;d=dirv(az,e2);rows.append(HO+d*np.maximum(H(d)-.024-inn,R(d)+.004)[:,None]);uv.append(np.stack([.5+0*a_,np.full(n,.97)],-1));ao.append(aa+0*a_)
    P=np.stack(rows,1);T=np.r_[t,np.ones(6)][None]*np.ones((n,1));M.grid(P,np.stack(uv,1),np.stack(ao,1),'뒷머리',ss(.45,1,T)**1.4*.8,1)
back()
kt=dict(zs=.0001,z0=-.0012,layer=1,low=.0,bulge=.017,edge=.020,nr=30,nc=10,wrap=.026,root=.0,grow=.007,el=(40,-4),sk=0.,wr=.35,tk=.75)
def strand(name,b0,b1,at,yt,ys=.72,pw=.24,curl=.006,off=0.,front=0,sl=1,**k):
    """b0·b1: 두 가장자리 방위(뒤=180), at·yt: 뾰족한 끝의 방위·높이, ys: 좁아지기 시작하는 높이, pw: 작을수록 일자 끝"""
    w=lambda a:a-360 if a>180 else a;D=lambda a,e:dirv(np.array([w(a)]),np.array([float(e)]))[0];ey=lambda a,y,c=0.:float(elof(np.array([w(a)]),y,c)[0]);U=np.r_[0,.2,.4,.58,.72,.83,.91,.965]
    def edge(b,sg,fr):
        far=abs(at-b)>abs(b1-b0)/2;ys_,pw_=(ys+.060,.62) if far and sl else (ys,pw)      # 끝단은 비스듬히: 한쪽 모서리만 뾰족하게 길다
        L=[D((A0(e) if sg>0 else 360-A0(e)) if fr else b,e) for e in(72,55,38,20,4,-10)]
        for y,m in [(.86,0.)]+[(ys_+(yt-ys_)*u_,1-(1-u_)**pw_) for u_ in U]:
            bb=(A0(ey(b,y)) if sg>0 else 360-A0(ey(b,y))) if fr else b;a=bb+(at-bb)*m;L.append(D(a,ey(a,y)))
        return L
    petal(M,H,name,CR+edge(b0,1,front==1),CR+edge(b1,-1,front==-1),D(at,ey(at,yt,curl)),off=off,curl=curl,**{**kt,**k})
strand('뒤1L',88,116,95,YB-.046,front=1,ys=.64,pw=.34);strand('뒤1R',244,272,265,YB-.042,front=-1,ys=.64,pw=.34)
strand('뒤2L',116,139,120,YB-.022,ys=.60);strand('뒤2R',220,244,240,YB-.025,ys=.61)
strand('뒤3L',139,163,143,YB-.008,ys=.59);strand('뒤3R',197,220,216,YB-.012,ys=.60)
strand('뒤0',163,197,170,YB-.004,ys=.585,pw=.20,nc=13)
# ---- 귀 뒤로 쓸어 넘긴 옆(좌우)
kw=dict(layer=2,low=.0,bulge=.016,edge=.018,nr=26,nc=9,wrap=.020,root=.0,grow=.012,el=(48,22),zs=.0001,z0=-.0006,sk=0.,wr=.35,tk=.8)
E1=F((.075,1.36),(.135,1.24),(.215,1.14))+S((.425,1.03),(.345,.935),(.24,.868),(.13,.838),(.0,.825));E2=F((.10,1.37),(.21,1.29))+S((.37,1.17),(.28,1.065),(.17,.965),(.05,.905),(-.06,.875));E3=F((.125,1.40),(.25,1.34))+S((.24,1.24),(.165,1.14),(.08,1.04),(-.03,.975));E4=S((.09,1.43),(.07,1.36),(.02,1.25),(-.04,1.12),(-.07,1.05))
for m,t in((1,'L'),(-1,'R')):
    s=(lambda L:L) if m>0 else mx
    petal(M,H2,'옆쓸3'+t,s(CR+E3),s(CR+E4),s(S((-.17,.98)))[0],**dict(kw,off=-.010))
    petal(M,H2,'옆쓸2'+t,s(CR+E2),s(CR+E3),s(S((-.16,.89)))[0],**dict(kw,off=-.006))
    petal(M,H2,'옆쓸1'+t,s(CR+E1),s(CR+E2),s(S((-.15,.835)))[0],**dict(kw,off=-.002))
# ---- 앞머리: 가는 가닥 다섯, 사이로 이마가 보인다
ka=dict(layer=3,low=.0,bulge=.017,edge=.018,nr=28,nc=9,wrap=.020,root=.0,grow=.014,el=(46,20),zs=.0001,z0=.0,sk=0.,wr=.35,tk=1.,curl=.020)
def bang(name,L,Rr,tip,off,**k):petal(M,H2,name,CR+F(*L),CR+F(*Rr),F(tip)[0],**{**ka,'off':off,**k})
bang('앞가',[(-.10,1.37),(-.180,1.25),(-.216,1.16),(-.236,1.06),(-.236,.98)],[(-.066,1.37),(-.125,1.26),(-.168,1.17),(-.196,1.06),(-.204,.98)],(-.214,.880),.000)
bang('앞마',[(.066,1.37),(.112,1.26),(.158,1.17),(.212,1.07),(.250,1.00)],[(.100,1.37),(.180,1.25),(.224,1.16),(.260,1.07),(.284,1.00)],(.306,.920),.000)
bang('앞라',[(.036,1.37),(.050,1.26),(.082,1.17),(.114,1.06),(.138,.99)],[(.066,1.37),(.112,1.26),(.134,1.17),(.156,1.06),(.170,.99)],(.180,.905),.005)
bang('앞다',[(-.014,1.37),(-.040,1.26),(-.030,1.17),(-.012,1.05),(.004,.97)],[(.036,1.37),(.050,1.26),(.036,1.17),(.034,1.05),(.038,.97)],(.034,.872),.004)
bang('앞나',[(-.066,1.37),(-.125,1.26),(-.128,1.17),(-.128,1.05),(-.122,.95)],[(-.014,1.37),(-.040,1.26),(-.052,1.17),(-.060,1.05),(-.066,.95)],(-.092,.856),.010,nc=10)
# ---- 귀 앞으로 떨어지는 가는 가닥
kl=dict(layer=4,low=.0,bulge=.016,edge=.018,nr=36,nc=9,wrap=.022,root=.0,grow=.006,el=(44,16),zs=.0001,z0=.0,sk=0.,wr=.35,tk=.9,curl=.012)
for m,t,dy in((1,'L',0.),(-1,'R',.018)):
    s=(lambda L:L) if m>0 else mx
    petal(M,H2,'앞옆'+t,s(CR+F((.095,1.375),(.185,1.26),(.255,1.14))+S((.43,1.02),(.405,.90),(.395,.78),(.385,.68+dy))),s(CR+F((.115,1.385),(.235,1.28))+S((.41,1.14),(.35,1.02),(.322,.90),(.318,.78),(.325,.68+dy))),s(S((.360,.555+dy)))[0],**dict(kl,off=.013))
z=finish(M,H,H2=H2,crown=(CR[0],.42,.12))
# 가마 꼭짓점을 한 점으로 모으고, 정수리에서 가닥 가장자리를 이웃 속으로 살짝 묻는다(들린 밑면이 검은 선으로 비치지 않게)
from collections import Counter as _C
V=z['V'];K=z['K'];nk=np.array([str(n) for n in z['names']]);c0=HO+CR[0]*H2(CR[0][None])[0];ot=np.array([n[0] in '뒤앞옆' and not n.endswith('_턱') and not n.startswith('뒤사') for n in nk])[K];ap=(np.hypot(V[:,0]-c0[0],V[:,2]-c0[2])<.006)&(V[:,1]>c0[1]-.02)&ot;V[ap]=[c0[0],V[ap][:,1].max(),c0[2]]
top=np.array([n[0] in '뒤앞옆' and not n.startswith(('뒷','뒤사')) and not n.endswith('_턱') for n in nk]);ed=_C();vk={};ky=lambda i:(int(K[i]),)+tuple(np.round(V[i]*2e4).astype(int))
for q in z['Q'][top[K[z['Q'][:,0]]]]:
    k=[ky(i) for i in q]
    for i,kk in zip(q,k):vk.setdefault(kk,set()).add(i)
    for a_,b_ in zip(k,k[1:]+k[:1]):
        if a_!=b_:ed[tuple(sorted((a_,b_)))]+=1
bv=sorted({i for e,c in ed.items() if c==1 for kk in e for i in vk[kk]}|set(np.where(np.array([n[0] in '뒤앞옆' and not n.startswith(('뒷','뒤사')) and n.endswith('_턱') for n in nk])[K])[0]));yb=V[bv][:,1]
wd=np.where(np.array([n[0]=='앞' for n in nk])[K[bv]],.0,.0022)*ss(1.26,1.36,yb)*(1-ss(c0[1]-.004,c0[1]-.0005,yb));V[bv]=V[bv]-un(V[bv]-np.array([0,1.0,0]))*wd[:,None]
n_=z['N'];lo_=n_[:,1]<-.28;n_[lo_]=un(np.stack([n_[lo_,0],np.full(lo_.sum(),-.28)*np.linalg.norm(n_[lo_][:,[0,2]],axis=1).clip(.25,1),n_[lo_,2]],1));z['N']=n_      # 밑을 보는 면이 새까만 줄이 되지 않게
import opt;z=opt.cull(z)
# ---- 넣기: 색·그림은 보브컷과 같다
nm=[str(n) for n in z['names']];is_=lambda f:np.array([f(n) for n in nm])[z['K']];tk=is_(lambda n:n.endswith('_턱'))
a=1-.40*np.clip((z['AO']-.35)/.6,0,1);a=np.where(is_(lambda n:n.startswith('밑머리')),a*.92,a);a=np.where(tk,np.maximum(a,.90),a);a=np.where(is_(lambda n:n=='뒷머리'),(1-(1-a)*.55)*.80,a);a=np.where(is_(lambda n:n.startswith('뒤사')),a*.86,a)
a=np.where(tk&is_(lambda n:n[0]=='뒤'),a*(1-.26*np.clip((z['UV'][:,1]-.45)/.35,0,1)),a);a=np.where((z['A']<.95)&is_(lambda n:n=='뒷머리' or n.startswith('뒤') and n.endswith('_턱')),.70,a)
b=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode();J=json.load(open(SRC));B=next(h for h in J['hairs'] if h['id']=='bob')
h=dict(B);h.update(id='seethru',name='시스루단발',inn='',p=b(np.round(z['V']*16384).astype('<i2')),n=b(np.round(z['N']*127).astype('i1')),i=b(z['F'].astype('<u2')),uv=b(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(z['SW'],0,1)*255)),k=b(z['K'].astype('u1')),ao=b(np.uint8(np.clip(a,0,1)*250)),lk=[])
J['hairs']=[x for x in J['hairs'] if x['id']!='seethru']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False);V=z['V'];print('점',len(V),'삼각형',len(z['F']),V.min(0).round(3),V.max(0).round(3))
