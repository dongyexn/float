"""긴웨이브. python3 wave.py [n1game.json] [out] — 'wave' 하나만 바꾼다.
 사용자가 준 참고 그림(앞·옆·뒤)의 스케치를 그대로 따라간다. 숫자는 모두 그림의 픽셀 좌표다(그림 1024칸, 정수리 y=103).
 두상 둘레는 outline.json(스케치 외곽), 다발은 중심선(x, y, 폭)과 깊이. 우리 두상이 더 넓고 깊어서 축마다 배율이 다르다(KX, KY, KZ)."""
import json,base64,sys,os,numpy as np,trimesh,igl
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial import cKDTree
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC
D=json.load(open(SRC));u=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy();b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
V_=json.loads(os.environ.get('RG','{}'));C=np.array([0,1.10,.05])
ss=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1));un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def dirv(a,e):a,e=np.radians(a),np.radians(e);return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
azel=lambda d:(np.degrees(np.arctan2(d[...,0],d[...,2])),np.degrees(np.arcsin(np.clip(d[...,1],-1,1))))
R=lambda l,p:('r',l,p)      # 옆기울기(왼-/오른+), 앞(0)→정수리(90)→뒤(180)
def pt(q):
    if q[0]=='r':l,p=np.radians(q[1]),np.radians(q[2]);return np.array([np.sin(l),np.cos(l)*np.sin(p),np.cos(l)*np.cos(p)])
    return dirv(*q)
# ---- 두상 겉면
hd=D['head'];hc=np.array(hd['c']);HR=u(hd['r'],'<i2').reshape(hd['nv'],hd['nu'])/32768
def hgt(P):
    o=np.array([0,.80,.10]);v=P-o;l=np.linalg.norm(v,axis=-1)+1e-9;w=(1-(v[...,2]*.893-v[...,1]*.45)/l)/2;q=o+v*(1-.065*w*np.minimum(1,l/.25))[...,None]-hc;l=np.linalg.norm(q,axis=-1)
    fu=(np.arctan2(q[...,0],q[...,2])/(2*np.pi)%1)*hd['nu'];fv=np.arccos((q[...,1]/l).clip(-1,1))/np.pi*(hd['nv']-1);i=np.floor(fu).astype(int);j=np.floor(fv).astype(int).clip(0,hd['nv']-2);f=fu-i;g=fv-j;i1=(i+1)%hd['nu'];i=i%hd['nu']
    return l-((HR[j,i]*(1-f)+HR[j,i1]*f)*(1-g)+(HR[j+1,i]*(1-f)+HR[j+1,i1]*f)*g)
def skin(d):
    r=np.full(d.shape[:-1],.36)
    for _ in range(12):r=r-hgt(C+d*r[...,None])
    return r
# ---- 헤어라인(방위 → 높이각)
HL=np.array([[0,7.5],[12,7.5],[24,7],[36,5],[48,-1],[58,-8],[64,-14],[180,-80]],float)
at=PC(HL[:,0],HL[:,1]);A_=np.linspace(0,62,700);LD=cKDTree(np.concatenate([dirv(A_,at(A_)),dirv(-A_,at(A_))]))
def hd_(d):
    a,e=azel(d);q=np.degrees(2*np.arcsin(np.clip(LD.query(d.reshape(-1,3))[0]/2,0,1))).reshape(a.shape);return np.where(e>at(np.abs(a)),q,-q)
# ---- 댄디컷에서 옆·뒤를 그대로 가져온다. 부피도 댄디컷 겉면을 고르게 편 것에 앞을 더 세운다
DN=next(h for h in D['hairs'] if h['id'].startswith('long'));G=dict(P=u(DN['p'],'<i2').reshape(-1,3)/16384,N=u(DN['n'],'i1').reshape(-1,3)/127.,U=u(DN['uv'],'<u2').reshape(-1,2)/65535,S=u(DN['sw'],'u1').astype(float),K=u(DN['k'],'u1').astype(int),A=(u(DN['ao'],'u1').astype(float) if DN.get('ao') else np.full(len(u(DN['k'],'u1')),250.)),Q=(u(DN['inn'],'u1').astype(float) if DN.get('inn') else np.zeros(len(u(DN['k'],'u1')))),I=u(DN['i'],'<u2').reshape(-1,3).astype(int))
n_=7000;i_=np.arange(n_)+.5;y_=1-2*i_/n_;FB=np.stack([np.cos(np.pi*(1+5**.5)*i_)*np.sqrt(1-y_*y_),y_,np.sin(np.pi*(1+5**.5)*i_)*np.sqrt(1-y_*y_)],1);FT=cKDTree(FB)
def outer(P,I,d):
    t=trimesh.Trimesh(P,I,process=False);o=np.full(len(d),-1.)
    for k in range(3):
        loc,ir,_=t.ray.intersects_location(np.repeat(C[None],len(d),0),un(d+np.array([[0,0,0],[1,.3,.2],[-.8,.5,-.4]])[k]*.0009),multiple_hits=True);np.maximum.at(o,ir,np.linalg.norm(loc-C,axis=1))
    return o
e0=outer(G['P'],G['I'],FB);sk0=skin(FB);e0=np.where(e0>0,e0,sk0+.03)-sk0
def env(d):
    q,ix=FT.query(d.reshape(-1,3),k=90);w=np.exp(-(q/.085)**2);return ((e0[ix]*w).sum(1)/w.sum(1)).reshape(d.shape[:-1])


KX,KY,KZ=408.,408.,360.6
Yp=lambda p:1.506-(np.minimum(p,505)-101.)/408-(np.maximum(p,505)-505.)/KY      # 턱(505)까지는 얼굴 높이에, 아래는 몸 길이에 맞춘다
Xp=lambda p:(np.asarray(p,float)-512)/KX;Zp=lambda p:.495-(np.asarray(p,float)-360)/KZ
OL=json.load(open(D0+'/../hair/wave/outline.json'));_y=Yp(OL['py'])[::-1]
from scipy.ndimage import gaussian_filter1d as g1
WW=list(g1(np.array(OL['w'])/KX,1.))
ZC=-.02      # 단면 가운데
PK,VG=float(V_.get('pk',.040)),float(V_.get('vg',.016))
WF=PC(np.r_[-1,.80,_y,1.507],np.r_[WW[-1],WW[-1],np.array(WW)[::-1],0]);_p=lambda v:PC(np.r_[-1,.80,_y,1.507],np.r_[v[-1],v[-1],np.array(v)[::-1],0]);ZF=_p(g1(Zp(OL['zf'])-ZC,1.));ZB=_p(g1(ZC-Zp(OL['zb']),1.))
C0=np.array([0,1.10,ZC])
def surf(d):      # 방향 d(가운데 C0) → 겉면까지 거리
    lo=np.zeros(d.shape[:-1]);hi=lo+.8
    for _ in range(34):
        m=(lo+hi)/2;y=1.10+d[...,1]*m;w=np.maximum(WF(np.clip(y,0,1.507)),1e-4);zz=np.where(d[...,2]>0,ZF(np.clip(y,0,1.507)),ZB(np.clip(y,0,1.507)));zz=np.maximum(zz,1e-4)
        v=(np.abs(d[...,0]*m/w)**2.15+np.abs(d[...,2]*m/zz)**2.15)*(y<1.507)+9.*(y>=1.507);lo=np.where(v<1,m,lo);hi=np.where(v<1,hi,m)
    return lo
def clear(P,g=.010):      # 두상보다 안으로 들어가지 않게
    d=un(P-C);r=np.linalg.norm(P-C,axis=-1);return C+d*np.maximum(r,np.where(P[...,1]>.62,skin(d)+g,0))[...,None]
_a,_e=np.meshgrid(np.arange(-180,181,2.),np.arange(-30,91,1.5));_T=surf(dirv(_a,_e))
from scipy.ndimage import gaussian_filter as gf2,map_coordinates as mc
_S=_T.copy()
for _ in range(2):_S=gf2(_S,(3.2,3.2),mode=('nearest','wrap'))
_k=ss(22,56,_e);_T=_T*(1-_k)+(_S+.006)*_k;_T[-3:]=_T[-3:].mean(1,keepdims=True)      # 정수리는 고르게 둥글린다(댄디컷 Hull과 같은 방식)
_R=_T.copy()
for _ in range(3):_R=gf2(_R,(7.5,4.),mode=('nearest','wrap'))
_w=ss(-14,16,_e)*ss(125,70,np.abs(_a));_T=_T*(1-_w)+_R*_w      # 옆에서 본 이마 위 모서리를 둥글린다
# 가르마 양옆이 둥글게 솟고 가운데는 깊게 패인다(2026-12-30 사용자가 준 참고 그림의 짜임: 커튼처럼 넘어가는 두 덩어리)
_dv=dirv(_a,_e);_lt=np.degrees(np.arcsin(np.clip(_dv[...,0],-1,1)));_fw=ss(20,34,_e)*ss(80,54,np.degrees(np.arctan2(_dv[...,1],_dv[...,2])));_T=_T+PK*np.exp(-np.abs((np.abs(_lt)-15)/11.)**2.2)*_fw-VG*np.exp(-np.abs(_lt/4.2)**1.6)*_fw
def surf(d):a,e=azel(d);return mc(_T,[((np.clip(e,-30,90)+30)/1.5).ravel(),((a+180)/2).ravel()],order=1,mode='nearest').reshape(a.shape)
E=lambda e:(88-e)/88
def pos(a,u,h):
    a=np.asarray(a,float);u=np.asarray(u,float);h=np.asarray(h,float);h=h+.014*np.exp(-((np.abs(a)-90)/20)**2-((u-1.02)/.16)**2)*(h>-.012);d=dirv(a,88-88*np.minimum(u,1));P=C0+d*(surf(d)+h-.018)[...,None]
    y=1.10-(u-1);sa,ca=np.sin(np.radians(a)),np.cos(np.radians(a));w=WF(np.clip(y,0,1.5));z=np.where(ca>0,ZF(np.clip(y,0,1.5)),ZB(np.clip(y,0,1.5)));q=(np.abs(sa/w)**2.15+np.abs(ca/z)**2.15)**(-1/2.15)+h-.018;Q=np.stack([sa*q,y,ZC+ca*q],-1);return np.where((u>1)[...,None],Q,P)
def ang(P):      # 겉면 점 → (방위, u)
    v=np.asarray(P,float)-C0;a=np.degrees(np.arctan2(v[0],v[2]));return (a,E(np.degrees(np.arctan2(v[1],np.hypot(v[0],v[2]))))) if v[1]>0 else (a,1-v[1])
def Fp(px,py):x,y=float(Xp(px)),float(Yp(py));w=float(WF(y));t=np.clip(abs(x/w),0,.999);return ang((x,y,ZC+float(ZF(y))*(1-t**2.15)**(1/2.15)))      # 앞 그림의 점
def Bp(px,py):x,y=-float(Xp(px)),float(Yp(py));w=float(WF(y));t=np.clip(abs(x/w),0,.999);return ang((x,y,ZC-float(ZB(y))*(1-t**2.15)**(1/2.15)))      # 뒤 그림의 점
def Sp(px,py,s=1):z,y=float(Zp(px)),float(Yp(py));zz=z-ZC;w=float(ZF(y) if zz>0 else ZB(y));t=np.clip(abs(zz/w),0,.999);return ang((s*float(WF(y))*(1-t**2.15)**(1/2.15),y,z))      # 옆 그림의 점(s: 왼쪽 +)
def vn(P,I):
    n=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
    for k in range(3):np.add.at(n,I[:,k],f)
    return un(n)
def grid(n,m,o=0):I=np.arange(n*m).reshape(n,m)+o;return np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
tri=lambda q:np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def spl(P,n,w=(1,1,1)):P=np.asarray(P,float);l=np.r_[0,np.cumsum(np.sqrt(((np.diff(P[:,:len(w)],axis=0)*w)**2).sum(1)))];return PC(l/l[-1],P,axis=0)(np.linspace(0,1,n)),l[-1]
M=[]
SF={}
LS=1.27;Y0=float(Yp(400))      # 아래 길이 배율
def wavy(Z,k=1.):      # 크고 부드러운 웨이브 하나를 머리 전체에 준다(가닥마다 따로 구부리면 엉켜 보인다). 귀 밑에서 들어갔다가 어깨에서 크게 나오고 끝은 다시 안으로
    x,y,z=Z[...,0],Z[...,1],Z[...,2]-ZC;q=np.clip((float(Yp(320))-y)/1.05,0,1.1);az=np.arctan2(x,z);r=np.hypot(x,z);m=ss(0,.40,q)*(.82+.40*q)*k;m2=ss(.10,.56,q)*(.85+.45*q)*k;p=q*1.62+.035*np.sin(3*az)
    r=r*(1+.122*m*np.sin(2*np.pi*(p+.34)));az=az+.165*m2*np.tanh(x/.16)*np.sin(2*np.pi*(p+.12));return np.stack([r*np.sin(az),y,ZC+r*np.cos(az)],-1)
def root(a,u):      # 가르마 앞끝(이마에 닿는 V)에서 떨어진 거리 → 0(살에 붙음)~1(제 높이). 겉면~살 두께도 함께
    d=un(pos(a,u,0*np.asarray(a,float))-C);q=np.arccos(np.clip(d@un(pos(np.array([0.]),np.array([hl_u]),np.array([0.]))[0]-C),-1,1))*.45;X0=pos(a,u,0*np.asarray(a,float));return np.sin(np.pi/2*np.clip(q/.150,0,1))**1.0,np.linalg.norm(X0-C,axis=-1)-skin(d)
hl_u=float(Fp(512,240)[1])
def lock(name,L,Rr,tr,nt,q,off=0.,bulge=.017,n1=18,n2=42,nc=9,cr=((.35,.0035,.05),(.66,.003,.08)),rise=.10,dip=.008,front=0,bl=.30,bw=.40,js=2.5,edge=.009,grow=2.4,tk=.036,tip=.55,wg=1.14,side=0,rim=0):
    """뿌리에서 끝까지 이어지는 가닥 하나. L, Rr: 위쪽 두 가장자리 (방위, u). tr: 아래 중심선 (x, y, z, 폭) — 첫 점이 위쪽 끝과 이어진다. nt: 아래에서 겉이 보는 방향.
    단면은 댄디컷 잎과 같다: 가운데가 통통하고(bulge) 가장자리는 낮아(edge) 이웃 밑으로 들어간다(grow). 골(cr)과 두께(tk)는 끝까지 그대로 이어지고 끝은 잎처럼 뾰족해진다."""
    s=np.linspace(-1,1,nc);s=np.sign(s)*(np.abs(s)*.7+.3*np.sin(np.abs(s)*np.pi/2));S=(s+1)/2;pr=1-np.abs(s)**2.2;ed=np.abs(s)**6
    gv=sum([g*np.where(S<c_,np.exp(-((S-c_)/.05)**2),np.exp(-((S-c_)/w_)**2)) for c_,g,w_ in cr],0*S)
    T=np.linspace(0,1,n1)[:,None]**(1.55 if rim else 1.)      # 롤이 있는 가닥은 굽이가 급한 뿌리 쪽을 촘촘히
    def side_(P_):      # 가장자리 곡선: 점마다 꺾이지 않게 고르게 편다
        z,_=spl(P_,240,(1/75.,1));y=g1(z,7.,axis=0,mode='nearest');w_=np.clip(np.minimum(np.arange(240),np.arange(240)[::-1])/18.,0,1)[:,None];z=z+(y-z)*w_;return np.stack([np.interp(T[:,0]*239,np.arange(240),z[:,i]) for i in(0,1)],1)
    A=side_(L);B=side_(Rr);gw=grow*ss(0,.15,T[:,0])*np.sign(B[:,0]-A[:,0]+1e-9);A[:,0]-=gw*(rim>=0);B[:,0]+=gw*(rim<=0)
    if abs(A[0,1]-B[0,1])>.02:      # 가르마 곁에서는 경계가 옆으로 누우므로 높이 쪽으로 겹친다(정수리의 검은 틈)
        gu=.022*(1-ss(.12,.55,T[:,0]))*np.sign(B[0,1]-A[0,1]);A[:,1]=np.maximum(A[:,1]-gu*(rim>=0),.006);B[:,1]=np.maximum(B[:,1]+gu*(rim<=0),.006)
    a=A[:,None,0]*(1-S)+B[:,None,0]*S;u=A[:,None,1]*(1-S)+B[:,None,1]*S;h=off*ss(0,.15,T)+(bulge*pr-edge*ed-gv)[None]*ss(0,.28,T)
    if rim:h=h+(.012*np.exp(-((s*rim-.62)/.34)**2)+edge*ed*(s*rim>0))[None]*ss(.06,.28,T)*ss(1.,.75,T)      # 이마 쪽 가장자리는 도톰하게 말린 롤
    if front:h=h-.030*(1-np.sin(np.pi/2*np.clip(T/.20,0,1)))*ss(E(33),E(12),u)
    if rim:rk,lf_=root(a,u);h0=h;h=(h+lf_)*rk+.0055-lf_      # 뿌리는 이마에 붙어서 시작해 둥글게 솟는다
    h=h-dip*(1-np.sin(np.pi/2*np.clip(T/rise,0,1)))*(rk if rim else 1.);X=clear(pos(a,u,h),.0035 if rim else .010);Y=clear(pos(a,u,h-.022*ss(.3,1,T)-.003-.020*front*ss(0,.12,T)*ss(.6,.2,T)*(rk if rim else 1.)),.002)
    W=np.zeros((n1,1))
    if tr is not None:
        tr=[(x_,y_ if y_>Y0 else Y0-(Y0-y_)*LS,z_,w_) for x_,y_,z_,w_ in tr];t,_=spl(tr,n2,(1,1,1));tt=np.linspace(0,1,n2);c=t[:,:3].copy();wd=np.maximum(t[:,3],0);tp=1-np.clip((tt-tip)/(1-tip),0,1)**2.2;c=c+(g1(c,1.2,axis=0,mode='nearest')-c)
        tg=un(np.gradient(g1(c,2.,axis=0,mode='nearest'),axis=0));k=ss(0,bl,tt)[:,None]
        e0=un(X[-1,-1]-X[-1,0]);n0=un(np.cross(e0,un(X[-1]-X[-2]).mean(0)));n0=n0*np.sign(n0@(X[-1].mean(0)-Y[-1].mean(0)));nn=un(n0*(1-k)+un(np.array(nt,float))*k);nn=un(nn-(nn*tg).sum(1,keepdims=True)*tg);ee=np.cross(tg,nn);ee=ee*np.sign((ee[:4]@e0).sum())
        w0=np.linalg.norm(X[-1,-1]-X[-1,0]);wd=wd*wg;wd=wd*tp*(1+(w0/wd[0]-1)*(1-ss(0,bw,tt)));tk_=np.minimum(tk,wd*.55);Z=c[:,None]+ee[:,None]*(s[None,:,None]*wd[:,None,None]/2);ot=np.sqrt(np.clip(1-s**2,0,1))
        X2=Z+nn[:,None]*((ot[None]*.5-gv[None]/tk)*tk_[:,None])[...,None];Y2=Z-nn[:,None]*(ot[None]*.4*tk_[:,None]+.001)[...,None]
        # 이음: 위쪽 끝 단면의 모양을 흘려 보내며 바꾼다
        dX=X[-1]-X[-1].mean(0);dY=Y[-1]-X[-1].mean(0);sc=(wd/w0)[:,None,None];kb=ss(0,bl,tt)[:,None,None];c1=c+(X[-1].mean(0)-c[0])*(1-ss(0,bl,tt))[:,None]
        X2=(c1[:,None]+dX[None]*sc)*(1-kb)+(X2+(c1-c)[:,None])*kb;Y2=(c1[:,None]+dY[None]*sc)*(1-kb)+(Y2+(c1-c)[:,None])*kb
        X=np.concatenate([X,X2[1:]]);Y=np.concatenate([Y,Y2[1:]]);wj=np.exp(-((np.arange(len(X))-n1)/max(4.,js*1.6))**4)[:,None,None]
        ct=X.mean(1,keepdims=True);sm=lambda Z_:(lambda a_:a_+g1(Z_-a_,js,axis=0,mode='nearest'))(g1(Z_,js,axis=0,mode='nearest'));X=X+(sm(X)-X)*wj;Y=Y+(sm(Y)-Y)*wj
        X[:n1+4]=clear(X[:n1+4],.008)
    if front:
        sd_=np.sign(X[n1//2,nc//2,0])
        for Z_ in(X,Y):Z_[:n1,:,0]=sd_*np.maximum(sd_*Z_[:n1,:,0],np.minimum(T*.08,.0045))      # 뿌리 줄은 가르마 한가운데에 딱 붙여 좌우가 같은 점에서 만난다
    if front or side:
        for Z_ in(X,Y):g_=np.exp(-((Z_[...,1]-float(Yp(392)))**2+(Z_[...,2]-float(Zp(524)))**2)/.085**2)*ss(float(Yp(325)),float(Yp(350)),Z_[...,1]);Z_[...,0]+=.031*np.sign(Z_[...,0])*g_      # 귀 위를 지나는 자리는 들어 준다
    if tr is not None:
        Xw,Yw=wavy(X),wavy(Y);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Xw.mean(1),axis=0),axis=1))];L_=sl[-1];dn=np.linspace(0,L_,360);w1=(ss(sl[n1-1]-.34,sl[n1-1]-.06,dn)*ss(L_,L_-.16,dn))[:,None]
        def fl(Z_):      # 물결을 길이 기준의 한 줄 곡선으로 편다(이음새·굽이의 모서리 없앰)
            q_=np.stack([np.interp(dn,sl,v_) for v_ in Z_.reshape(len(Z_),-1).T],1);q_=q_+(g1(q_,.070/(L_/359),axis=0,mode='nearest')-q_)*w1;return np.stack([np.interp(sl,dn,v_) for v_ in q_.T],1).reshape(Z_.shape)
        X=clear(fl(Xw),.012);Y=clear(fl(Yw),.003)
    if rim:      # 이마 쪽 가장자리를 둥글게 말아 넣는다: 겉면 끝에서 반 바퀴 돌아 안쪽 면으로 이어지는 한 장
        j=0 if rim<0 else -1;j2=2 if rim<0 else -3;Eg=X[:,j];tg=un(g1(np.gradient(Eg,axis=0),1.2,axis=0,mode='nearest'));e_=Eg-X[:,j2];e_=un(e_-(e_*tg).sum(1,keepdims=True)*tg);e_=un(g1(e_,1.6,axis=0,mode='nearest'));e_=un(e_-(e_*tg).sum(1,keepdims=True)*tg);nn=np.cross(tg,e_);nn=nn*np.sign((nn*(X-Y)[:,nc//2]).sum())
        wd_=np.linalg.norm(X[:,-1]-X[:,0],axis=1);tl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Eg,axis=0),axis=1))];ro=np.minimum(.0125*ss(.01,.15,tl)+.0006,wd_*.16)[:,None]
        # 앞에서 보이는 말린 면의 폭을 고르게: 안쪽 다리는 면이 옆을 봐서 두께가 그대로 드러난다. 화면에 비친 폭을 재서 그만큼 롤을 줄인다
        t2=un(np.c_[tg[:,:2],0*tg[:,0]]);p2=np.c_[t2[:,1],-t2[:,0],0*t2[:,0]];p2=p2*np.sign((p2*e_).sum(1)+1e-9)[:,None];q_=np.radians(np.linspace(20,165,12))
        wp=np.max([((e_*np.sin(b_)-nn*(1-np.cos(b_)))*p2).sum(1) for b_ in q_],0)*ro[:,0];wt=float(V_.get('rw',.0058))*ss(.0,.10,tl)+.0006;kr=np.clip(wt/np.maximum(wp,1e-5),.25,1.);up_=ss(.72,.84,Eg[:,1]);kr=1-(1-g1(kr,1.2,mode='nearest'))*up_;ro=ro*kr[:,None]
        Rm=[Eg+e_*ro*np.sin(q_)-nn*ro*(1-np.cos(q_)) for q_ in np.radians([30,62,95,130,165])]
        Rm=np.stack(Rm,1);Rm[:n1+4]=clear(Rm[:n1+4],.0015);Rm[:n1,:,0]=sd_*np.maximum(sd_*Rm[:n1,:,0],np.minimum(T*.08,.0045)*.6);nk=Rm.shape[1];pd=lambda Z_,v_:np.concatenate([v_[:,::-1],Z_],1) if rim<0 else np.concatenate([Z_,v_],1);Yk=np.repeat(Rm[:,-1:],nk,1);Y[:,j]=Rm[:,-1];j1=1 if rim<0 else -2;Y[:,j1]=.5*(Y[:,j1]+Rm[:,-1]*.5+Y[:,j2]*.5);X=pd(X,Rm);Y=pd(Y,Yk);ek=lambda Z_:pd(Z_,np.repeat(Z_[:,[j]],nk,1));a=ek(a);u=ek(u);S=ek(S[None])[0];nc=nc+nk
    nr=len(X);O=nr*nc;k=grid(nr,nc);V=np.concatenate([X.reshape(-1,3),Y.reshape(-1,3)]);I=np.arange(O).reshape(nr,nc)
    cy=np.unique(np.r_[np.arange(0,nc,2),nc-1]);Iy=I[:,cy]+O;ky=np.stack([Iy[:-1,:-1],Iy[1:,:-1],Iy[1:,1:],Iy[:-1,1:]],-1).reshape(-1,4)      # 안쪽 면은 세로줄을 반만
    qd=np.concatenate([k,ky[:,::-1],np.stack([I[:-1,0],I[:-1,0]+O,I[1:,0]+O,I[1:,0]],1),np.stack([I[:-1,-1],I[1:,-1],I[1:,-1]+O,I[:-1,-1]+O],1)])
    n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]]);dr=(X-Y).reshape(-1,3)[k].mean(1)
    if (n*dr).sum()<0:qd=qd[:,::-1]
    N=vn(V,tri(qd));up=np.arange(nr)<n1
    X0=pos(a,u,0*a);Nh=vn(X0.reshape(-1,3),tri(grid(n1,nc)));m=n1*nc;Nh=Nh*np.sign((Nh*N[:m]).sum(1))[:,None];kb=(.55*np.exp(-(np.minimum(S,1-S)/.16)**2)[None]*ss(1.,.82,T)).ravel()[:,None];kb=kb*(ek(np.ones((1,nc-nk)))*pd(np.ones((1,nc-nk)),np.zeros((1,nk)))*np.ones((n1,1))).reshape(-1,1) if rim else kb;N[:m]=un(N[:m]*(1-kb)+Nh*kb)
    r0=np.abs(V[:,0])<.0006;r0[nc:O]=0;r0[O+nc:]=0;N[r0]=un(N[r0]*np.array([.5,1,1]))      # 가르마 줄: 좌우 밝기가 칼로 자른 듯 갈리지 않게
    if rim:      # 말린 가장자리의 밑면이 자리마다 다른 폭의 까만 띠로 보였다(2026-12-30 사용자: 굵기가 일정치 않다): 앞에서 오는 빛을 고르게 받게 바닥값을 둔다
        vw=un(np.array([0,.38,1.]));fl_=np.full(2*O,.70);c_=np.arange(nc);rm_=(c_<nk) if rim<0 else (c_>=nc-nk);fl_[:O]=np.where(np.tile(rm_,nr),.70,.72);dt=N@vw;N=un(N+vw*(np.maximum(fl_-dt,0)*1.35*ss(.86,1.16,V[:,1]))[:,None])
    tv=np.linspace(0,1,nr)[:,None];uv=np.stack([np.broadcast_to(.5+(S-.5)[None]*(.35+.6*ss(0,.2,tv)),(nr,nc)),np.broadcast_to(.30+.70*tv,(nr,nc))],-1).reshape(-1,2);
    if rim:uv[:,0]=.5+(uv[:,0]-.5)*(1-.62*np.exp(-((np.arange(nr)/nr)/.38)**4)[:,None]*np.ones((1,nc))).ravel()      # 그림의 가장자리 그늘도 아치에서는 덜어 낸다
    sw=(np.clip((.98-X[...,1])/.5,0,1)**1.2*255).ravel() if not front else (np.clip((1.02-X[...,1])/.35,0,1)*255).ravel()
    M.append(dict(name=name,P=V,N=N,U=np.concatenate([uv,uv]),S=np.r_[sw,sw],A=np.r_[np.ones(O),np.repeat(np.where(np.arange(nr)<n1,.94,.70),nc)],Q=np.full(2*O,q),I=tri(qd)))
# ---- 뒤 그림에서 읽은 다발: (x, y, 폭) 픽셀. 첫 점 y=400. z: 다발 깊이(옆 그림)를 y별로
BK=dict(      # 8면 그림 BACK 칸의 픽셀
A=[(77,610,12),(78,640,13),(73,665,22),(57,690,32),(51,705,30),(56,721,26),(62,735,25),(58,746,20),(48,748,17),(41,741,11),(38,732,2)],
B=[(92.5,610,19),(93,640,22),(88,665,29),(77,690,33),(73,705,32),(75,722,29),(82,738,23),(85,750,19),(82,758,15),(76,763,9),(70,765,2)],
C=[(123,610,30),(123,640,32),(119,665,39),(113,690,45),(111,705,47),(114,722,45),(121,738,37),(124,752,28),(122,763,20),(113,771,12),(101,770,2)],
Z=[(161,610,46),(162,640,49),(161,670,53),(161,700,57),(162,715,57),(163,730,51),(165,742,43),(165,755,33),(162,765,24),(154,773,13),(144,777,2)],
G=[(199,610,30),(201,640,32),(203,670,39),(208,690,44),(210,705,46),(208,722,42),(202,738,34),(200,750,27),(201,760,20),(206,767,11),(215,770,2)],
H=[(230.5,610,21),(230.5,640,24),(235,665,28),(246,690,34),(250,705,34),(248,722,30),(239,738,25),(234,750,20),(237,760,15),(243,765,8),(247,767,2)],
I=[(247.5,610,13),(246,640,14),(255,670,23),(271,695,29),(275,712,28),(269,730,28),(257,742,24),(249,753,18),(250,763,13),(255,769,7),(260,772,2)])
BK={k:[((x-161)*2+512,(y-484)*2+103,w*2.08) for x,y,w in v] for k,v in BK.items()}
def calm(v,k=.12):      # 그림은 흩날리는 순간이라 물결이 크다 → 큰 흐름만 남기고 출렁임은 k배로
    v=np.array(v,float)
    for i in range(1,len(v)):v[i,1]=max(v[i,1],v[i-1,1]+9)      # 끝이 위로 말려 올라가지 않게
    v[:,2]=np.interp(v[:,1],v[:,1],v[:,2]);f_=np.polyval(np.polyfit(v[:,1],v[:,0],2,w=np.r_[3,np.ones(len(v)-1)]),v[:,1]);x=f_+(v[:,0]-f_)*k;x+=(v[0,0]-x[0])*(1-ss(v[0,1],v[0,1]+90,v[:,1]));return [(a_,b_,c_) for a_,b_,c_ in zip(x,v[:,1],v[:,2])]
WD=dict(A=(23,28,27),B=(24,31,31),C=(31,40,41),Z=(46,51,51),G=(31,40,41),H=(24,31,31),I=(23,28,27))      # 폭: 시작 → 배 → 아래(그림 뒤 칸 픽셀). 급히 가늘어졌다 부풀지 않게
BK={k:calm([(x,y,float(np.interp(y,[355,470,560],WD[k]))*2.08) for x,y,w in v]) for k,v in BK.items()}
ZR=PC([355,415,455,495,535,575,615,655,675,700],[0,.010,.008,0,-.014,-.028,-.034,-.028,-.020,-.010])      # 옆 그림 뒷선
WE=PC([345,355,415,465,515,545,575,615,655,700],np.array([188,188,187,192,201,209,215,217,212,204])/KX)      # 아래로 갈수록 벌어지는 반폭
def ell(x,py):      # 뒷머리는 높이마다 타원 하나를 두른다 → 비스듬히 봐도 이웃 다발이 맞닿는다
    w=float(WE(py));Z=float(ZB(min(1.45,max(.80,float(Yp(py))))))-float(ZR(py));q=min(abs(x)/w,.97);c=(1-q**2.15)**(1/2.15);return ZC-Z*c,un(np.array([np.sign(x)*q**1.15/w,0,-max(c,.05)**1.15/Z]))
def trace(k):
    o=[];h=None
    for x,y,w in BK[k]:
        X_=-float(Xp(x))
        if y<=560:h=(X_,ell(X_,y)[1])
        z,_=ell(h[0],y);n=h[1];n=un(n*np.array([.42,1,1])+np.array([0,0,-.35])) if k in 'AI' and y>470 else n;o.append((X_,float(Yp(y)),z,w/KX*min(1.75,1/max(.3,-n[2])) if y<=560 else w/KX*(1+(min(1.75,1/max(.3,-n[2]))-1)*max(0,1-(y-560)/90))))
    return o
def nrm(k):
    x,y,w=[v for v in BK[k] if v[1]<=560][-1];n=ell(-float(Xp(x)),y)[1];return tuple(n*np.array([.42 if k in 'AI' else 1,1,1])+np.array([0,.05,-.35 if k in 'AI' else 0]))
def edge(k,s):x,y,w=BK[k][0];return Bp(x+s*w/2,y)
# 위쪽 경계: 가르마 뿌리(높이각) → 옆 그림에서 읽은 골 → y=400에서의 경계
def top(root,mid,end):return [root]+mid+[end]
P=lambda e:(0,E(e))
# 가르마에서 둥글게 넘어가는 아치 셋(2026-12-30 사용자가 정면 그림 위에 그린 선, game/arch.py로 읽음). 가르마에 붙었다가 바로 솟아 둥글게 넘어간다 — 가르마에서 곧장 뻗으면 뾰족한 봉우리가 된다
AR=[(1.1,.868),(2.3,.834),(3.8,.805),(6.1,.784),(10.,.775),(14.,.787),(17.3,.819),(19.2,.869),(20.7,.926),(22.8,.985)]      # 이마가 열린 선
B1=[(.9,.704),(3.1,.668),(7.,.655),(12.8,.671),(16.1,.712),(19.2,.762),(22.4,.808),(26.6,.882),(30.6,.955)]      # 앞하나 | 앞둘
B2=[(1.1,.579),(3.8,.559),(10.2,.550),(18.,.556),(26.,.576),(32.5,.613),(38.,.662),(43.,.72),(50.,.80),(59.,.90),(67.,1.0)]      # 앞둘 | 뒤 옆머리
R1,R2=(0.,.745),(0.,.614);BK_=lambda s:[R2]+[(s*a_,u_) for a_,u_ in B2]
sg=lambda s:[BK_(s)+[Sp(494,360,s),Sp(502,398,s)],None,None,None]      # 뒤 옆머리의 앞 가장자리는 앞둘 가닥 밑으로 같은 선을 따라간다
def mid(e0,az,el):return [(a,E(b_)) for a,b_ in zip(az,el)]
b1=lambda s,end:top(P(69),mid(0,[s*52,s*92,s*108],[70,50,24]),end)
b2=lambda s,end:top(P(81),mid(0,[s*96,s*124,s*133],[75,54,26]),end)
b3=lambda s,end:top(P(87.7),mid(0,[s*140,s*150,s*155],[79,54,26]),end)
bm=[(180,E(89)),(182,E(70)),(181,E(45)),(181,E(20))]
w3=lambda p:(p[0]%360,p[1])
eA=edge('A',1);eB=edge('B',1);eC=edge('C',1);eZ=edge('Z',1);eG=edge('G',1);eH=edge('H',1)
def ear(s):      # 귀 뒤 옆머리: 옆에서 봤을 때 위 폭을 그대로 이어받아 천천히 좁아지고, 물결은 아주 완만하다
    return [(s*x,float(Yp(y)),z,w) for x,y,z,w in[(.436,395,-.110,.40),(.428,440,-.128,.36),(.424,485,-.147,.32),(.423,530,-.163,.275),(.424,575,-.176,.215),(.426,618,-.184,.135),(.420,655,-.194,.02)]],(s*.92,.05,-.39)
dn_=lambda a,k=.042:k*float(ss(0,2.5,abs(a))*ss(52,26,abs(a)))      # 아치 꼭대기는 경계가 가로로 눕는다: 아래 가닥을 세로로도 위 가닥 밑까지 넓힌다
uf=lambda L:[(a-np.sign(a)*min(13*float(ss(.95,.55,u)*ss(.02,.12,u)),.45*abs(a)),u+dn_(a)) for a,u in L]      # 앞머리 밑으로 넓혀 경계에 틈이 없게
nz=lambda L:[(p[0]%360 if i else 360.,p[1]) for i,p in enumerate(L)]
lock('뒤A',uf(sg(1)[0]),b1(1,eA),*ear(1),201,off=.001,side=1);lock('뒤B',b1(1,eA),b2(1,eB),trace('B'),nrm('B'),203,off=.006);lock('뒤C',b2(1,eB),b3(1,eC),trace('C'),nrm('C'),202,off=.002)
lock('뒤Z',b3(1,eC),nz(b3(-1,eZ)),trace('Z'),nrm('Z'),204,off=.006)
lock('뒤G',b3(-1,eZ),b2(-1,eG),trace('G'),nrm('G'),202,off=.002);lock('뒤H',b2(-1,eG),b1(-1,eH),trace('H'),nrm('H'),203,off=.006);lock('뒤I',b1(-1,eH),uf(sg(-1)[0]),*ear(-1),201,off=.001,side=1)
# 귀 뒤에서 내려오는 안쪽 다발(앞 그림에서 팔 옆으로 보인다)
for s in(1,-1):
    tr=[(s*.37,float(Yp(440)),-.09,.10),(s*.37,float(Yp(485)),-.10,.13),(s*.37,float(Yp(545)),-.12,.15),(s*.37,float(Yp(600)),-.13,.13),(s*.37,float(Yp(640)),-.12,.09),(s*.365,float(Yp(668)),-.12,.02)]
    lock('안쪽%+d'%s,[(s*100,E(20)),(s*102,1.),(s*101,1.20)],[(s*122,E(20)),(s*124,1.),(s*122,1.20)],tr,(s*.4,.1,-.6),120,off=-.030,n1=8,n2=36,nc=7,cr=(),bl=.2,bulge=.010,edge=0.,dip=.004)
# ---- 앞: 앞 그림(x,y)과 옆 그림(z)에서 읽은 가장자리와 가닥
pt=lambda L,f=Fp:[f(*p) for p in L]
hl=(0.,Fp(512,240)[1])
OR=[hl]+[(a_*1.04,u_) for a_,u_ in AR]+pt([(632,314)])      # 이마 오른쪽 열린 선(왼쪽보다 조금 넓게 연다)
MR=[R1]+[(a_*1.04,u_) for a_,u_ in B1]+pt([(643,277),(660,318)])
BR=lambda s:BK_(s)+[Sp(494,315,s),Sp(506,362,s)]
OLf=[hl]+[(-a_*.80,u_) for a_,u_ in AR]+pt([(416,312)])
ML=[R1]+[(-a_*.86,u_) for a_,u_ in B1]+pt([(406,275),(389,318)])
T=lambda L:[(float(Xp(x)),float(Yp(y)),z,w/KX) for x,y,z,w in L]
def fr(name,L,R_,tr,nt,q,**o):lock(name,L,R_,tr,nt,q,**dict(dict(front=1,n1=19,n2=41,nc=9,off=.012,grow=1.2,js=5.,tip=.55,wg=1.),**o))
fr('앞하나+',OR,MR,T([(646,322,.51,44),(661,362,.45,47),(672,403,.39,48),(680,445,.34,46),(685,489,.305,41),(688,532,.28,31),(689,573,.265,18),(689,597,.26,3)]),(.78,.1,.62),244,off=.022,rim=-1,nc=9,n1=30)
un_=lambda L:[(a,u+dn_(a,.020)*float(ss(26,15,abs(a)))) for a,u in L]
fr('앞둘+',un_(MR)+[Fp(668,346)],BR(1)+[Sp(520,372,1)],T([(664,362,.235,60),(678,402,.205,64),(689,446,.175,63),(696,492,.145,58),(700,538,.12,48),(702,582,.10,32),(702,618,.09,14),(701,634,.085,3)]),(.88,.12,.45),240,off=.019,bw=.8)
fr('앞하나-',ML,OLf,T([(400,320,.53,43),(383,360,.465,46),(371,402,.405,47),(362,444,.355,45),(356,488,.315,40),(352,531,.29,31),(350,572,.275,18),(350,596,.27,3)]),(-.78,.1,.62),244,off=.022,rim=1,nc=9,n1=30)
fr('앞둘-',BR(-1)+[Sp(520,372,-1)],un_(ML)+[Fp(381,345)],T([(360,362,.24,60),(346,402,.21,64),(335,446,.18,63),(328,492,.15,58),(324,538,.125,48),(322,582,.105,32),(322,618,.095,14),(323,634,.09,3)]),(-.88,.12,.45),240,off=.019,bw=.8)
def patch(name,A,U,h,q,sh):
    nr,nc=A.shape;U=np.broadcast_to(U,A.shape);h=np.broadcast_to(h,A.shape);X=clear(pos(A,U,h),.0008);V=X.reshape(-1,3);k=grid(nr,nc);n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]]);k=k[:,::-1] if (n*(V[k].mean(1)-C)).sum()<0 else k
    M.append(dict(name=name,P=V,N=vn(V,tri(k)),U=np.stack([.5+0*A,.3+.6*np.linspace(0,1,nr)[:,None]+0*A],-1).reshape(-1,2),S=np.zeros(len(V)),A=np.broadcast_to(sh,A.shape).ravel().copy(),Q=np.full(len(V),q),I=tri(k)))
g_=np.linspace(0,1,12)[:,None];w_=np.linspace(-180,180,49)[None];dr_=np.where(np.abs(w_)<16,50,np.where(np.abs(w_)<62,34,np.where(np.abs(w_)<98,64,72)))*g_;patch('윗받침',w_+0*g_,E(89.5-dr_),np.where(np.abs(w_)<12,-.016,-.026+.007*ss(52,34,dr_)+.010*ss(26,12,dr_)-.016*ss(50,80,dr_)),55,.94)
g_=np.linspace(0,1,5)[:,None];w_=np.linspace(-180,180,25)[None];patch('뚜껑',w_+0*g_,E(90-7*g_),.012-.026*g_**2,190,.97)
el=np.linspace(31,84,26)[:,None];ox=np.linspace(-1,1,5)[None];d_=un(dirv(0*el[:,0],el[:,0])[:,None]+np.array([1.,0,0])*np.radians(3.6*(.42+.58*ss(47,36,el)))[...,None]*ox[...,None]);a_,e_=azel(d_);rk_,lf_=root(a_,E(e_));hs=-.0075+.003*ox**2-.034*ss(E(33),E(12),E(e_));patch('가르마골',a_,E(e_),np.minimum(hs,(hs+lf_)*rk_+.0055*(1-rk_)-lf_)-.002*ss(44,36,el)+.0065*np.exp(-((el-37)/3.)**2)-.0016*ss(40,46,el),236,1-.22*(1-np.abs(ox))+0*el)
g_=np.linspace(0,1,9)[:,None];w_=np.linspace(103,257,29)[None];patch('목덜미',w_+0*g_,1+.01+.38*g_,-.050-.02*g_,60,.82)
def teeth(name,sg_,TT,q,nv=10):      # 가일컷 안쪽 머리와 같은 톱니 헤어라인: 한 쪽에 한 장. TT: (안쪽 방위, 바깥 방위, 뾰족한 끝, 골 높이, 골 깊이)
    a0=[];e0=[];w0=[];gd=[]
    for x,y,lo,up,g in TT:
        w=(np.r_[0,.05,.11,.19,.30,.43,.56,.68,.78,.86,.92,.965]);a0+=list(x+(y-x)*w);lo2=TT[min(TT.index((x,y,lo,up,g))+1,len(TT)-1)][2];e0+=list((lo+(up-lo)*np.sin(np.pi/2*np.clip(w/.72,0,1))**1.15)*(1-ss(.70,1.03,w))+lo2*ss(.70,1.03,w));w0+=list(w);gd+=[g]*len(w)      # 뾰족한 끝에서 천천히 올라갔다가 다음 끝으로 둥글게 내려온다
    a0,e0,w0,gd=map(np.array,(a0,e0,w0,gd));v=np.r_[0,.02,.05,np.linspace(.10,1,nv-3)][:,None];b0=at(np.abs(a0))+e0;te=np.maximum(b0+22,50-np.abs(a0)*.62)
    aw=sg_*(a0[None]*(1+1.0*v)+3.*v*ss(0,8,a0)[None]);el_=b0[None]*(1-v)+te[None]*v;X0=pos(aw,E(el_),0*v);lf=np.linalg.norm(X0-C,axis=-1)-skin(un(X0-C));pf=(1-np.abs(2*w0-1)**2.4)[None]*gd[None]*ss(.01,.18,v)*(1-.4*ss(.4,1,v))
    tl_=lf*(.90-.50*ss(15,1,a0)[None])*np.sin(np.pi/2*v)**1.15+pf;tl_=np.minimum(tl_,np.maximum((lf-.030)*root(aw,E(el_))[0]-.001,0))      # 앞머리 뿌리보다 늘 낮게
    patch(name,aw,E(el_),-lf+tl_+.0008,q,1-.30*ss(.15,.9,v)-.10*(1-ss(0,.12,w0))[None]*ss(.03,.2,v))
teeth('이마왼',1,[(0,7,-1.6,1.4,.004),(7,16.5,-1.8,2.0,.006),(16.5,28,-2.0,2.4,.007),(28,40,-2.0,1.8,.007),(40,53,-1.6,1.0,.005)],212)
teeth('이마오',-1,[(0,6,-1.6,1.4,.004),(6,15,-1.8,1.8,.006),(15,27,-2.0,2.4,.007),(27,39,-2.0,1.8,.007),(39,53,-1.6,1.0,.005)],212)
# ---- 두피
kz=np.isin(G['K'],[0,1]);kI=G['I'][kz[G['I'][:,0]]]
zd=un(G['P']-C);za,ze=azel(zd);z=(G['K']<2);tl=lambda a:at(np.abs(a))+2.6*ss(56,51,np.abs(a));low=z&(np.abs(za)<62)&(ze<tl(za));qv=dirv(za[low],tl(za[low]))      # 두피는 톱니 뒤로 물린다
G['P'][low]=C+qv*(skin(qv)+.0008)[:,None]
z=(G['K']<2)&(zd[:,1]>-.9);qv=un(G['P'][z]-C);G['P'][z]=C+qv*np.minimum(np.linalg.norm(G['P'][z]-C,axis=1),skin(qv)+.001+.004*ss(0,10,hd_(qv)))[:,None]
uk,iv=np.unique(kI,return_inverse=True);k0=len(M)
X=[dict(P=m['P'],N=m['N'],U=m['U'],S=m['S'],K=np.full(len(m['P']),i),A=m['A'],Q=m['Q'],I=m['I']) for i,m in enumerate(M)]
X.append(dict(P=G['P'][uk],N=G['N'][uk],U=G['U'][uk],S=G['S'][uk],K=G['K'][uk]+k0,A=np.maximum(G['A'][uk]/250,.9),Q=np.zeros(len(uk)),I=iv.reshape(-1,3)))
J={k:np.concatenate([m[k] for m in X]) for k in('P','N','U','S','K','A','Q')};o=np.cumsum([0]+[len(m['P']) for m in X]);J['I']=np.concatenate([m['I']+k for m,k in zip(X,o)])
f=np.cross(J['P'][J['I'][:,1]]-J['P'][J['I'][:,0]],J['P'][J['I'][:,2]]-J['P'][J['I'][:,0]]);J['I']=J['I'][np.linalg.norm(f,axis=1)>1e-9]
# 안 보이는 속면 빼기
def seen(P,I,nv=500):
    t=trimesh.Trimesh(P,I,process=False);i=np.arange(nv)+.5;y=1-2*i/nv;f=np.pi*(1+5**.5)*i;W=np.stack([np.cos(f)*np.sqrt(1-y*y),y,np.sin(f)*np.sqrt(1-y*y)],1);W=W[W[:,1]>-.75];c=P[I].mean(1);n=t.face_normals;ok=np.zeros(len(I),bool)
    for w in W:
        k=np.nonzero(~ok&((n@w)>.02))[0]
        if len(k):ok[k[~t.ray.intersects_any(c[k]+n[k]*2e-4+w*2e-4,np.repeat(w[None],len(k),0))]]=True
    return ok
ok=seen(J['P'],J['I']);qb=J['Q'][J['I'][:,0]];ok|=qb==212;ok|=(qb==55)&(J['P'][J['I']].mean(1)[:,1]>1.30);v=np.zeros(len(J['P']),bool);v[J['I'][ok]]=True
g=v[J['I']].any(1);v[J['I'][g]]=True;
for _ in range(3):g=v[J['I']].any(1)&np.isin(J['Q'][J['I'][:,0]],[201,240])&(J['P'][J['I']].mean(1)[:,1]>1.2);v[J['I'][g]]=True      # 모자에 눌리면 앞둘·뒤 옆머리 경계가 벌어진다: 겹침을 세 줄 더 남긴다
keep=v[J['I']].any(1)|(J['K'][J['I'][:,0]]>=k0);print('삼각형',len(J['I']),'→',keep.sum())
AO=np.asarray(igl.ambient_occlusion(J['P'],J['I'].astype(np.int64),J['P']+un(J['N'])*.005,un(J['N']),240)).ravel()
ed=np.concatenate([J['I'][:,[0,1]],J['I'][:,[1,2]],J['I'][:,[2,0]]])
for _ in range(3):
    yy=np.zeros(len(AO));c=np.zeros(len(AO));np.add.at(yy,ed[:,0],AO[ed[:,1]]);np.add.at(yy,ed[:,1],AO[ed[:,0]]);np.add.at(c,ed[:,0],1);np.add.at(c,ed[:,1],1);AO=.6*AO+.4*yy/np.maximum(c,1)
AO=AO-np.maximum(AO-.62,0)*(np.isin(J['Q'],[244,240]))*ss(.80,1.05,J['P'][:,1])      # 이마 쪽 롤 안쪽이 검은 테로 보이지 않게
J['A']=J['A']*(1-.40*np.clip((AO-.40)/.6,0,1))*250;J['I']=J['I'][keep];v=np.unique(J['I']);mp=np.full(len(J['P']),-1);mp[v]=np.arange(len(v));J={k:(mp[J[k]] if k=='I' else J[k][v]) for k in J}
for k in 'ASQK':J[k]=np.round(J[k]).clip(0,255).astype('u1')
P=J['P'];print('점',len(P),P.min(0).round(3),P.max(0).round(3));assert len(P)<65536
DD=next(x for x in D['hairs'] if x['id'].startswith('dandy'));h=dict(DN);h.update(**{k:DD[k] for k in('tex','fy','col','ro','kc','ts') if k in DD});h.update(p=b(np.round(P*16384).astype('<i2')),n=b(np.round(un(J['N'])*127).astype('i1')),i=b(J['I'].astype('<u2')),uv=b(np.round(J['U'].clip(0,1)*65535).astype('<u2')),sw=b(J['S']),k=b(J['K']),inn=b(J['Q']),ao=b(J['A']),id='wave',name='긴웨이브',tp=[.05,.36],ec=1)
D['hairs']=[x for x in D['hairs'] if x['id']!='wave']+[h];s=json.dumps(D,separators=(',',':'),ensure_ascii=False);open(OUT,'w').write(s);print(OUT,len(s))
