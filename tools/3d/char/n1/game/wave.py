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
_k=ss(38,62,_e);_T=_T*(1-_k)+(_S+.006)*_k;_T[-3:]=_T[-3:].mean(1,keepdims=True)      # 정수리는 고르게 둥글린다(댄디컷 Hull과 같은 방식)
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
def lock(name,L,Rr,tr,nt,q,off=0.,bulge=.012,n1=17,n2=24,nc=9,th=.42,cr=((.5,.003),),rise=.10,dip=.004,front=0,bl=.30,flat=1.,bw=.40,js=1.5):
    """L, Rr: 위쪽 두 가장자리 (방위, u). tr: 아래 중심선 (x, y, z, 폭) — 첫 점이 위쪽 끝과 이어진다. nt: 아래에서 겉이 보는 방향."""
    s=np.linspace(-1,1,nc);s=np.sign(s)*(np.abs(s)*.75+.25*np.sin(np.abs(s)*np.pi/2));S=(s+1)/2;pr=1-np.abs(s)**2.3
    A,_=spl(L,n1,(1/75.,1));B,_=spl(Rr,n1,(1/75.,1));T=np.linspace(0,1,n1)[:,None]
    a=A[:,None,0]*(1-S)+B[:,None,0]*S;u=A[:,None,1]*(1-S)+B[:,None,1]*S;h=off*ss(0,.15,T)+bulge*pr[None]*ss(0,.2,T)
    for s0,g in cr:h=h-g*np.exp(-((S-s0)/.07)**2)[None]*ss(.05,.25,T)
    if front:a=a-np.sign(a.mean())*1.6*(1-ss(0,.12,T))*ss(hl[1]-.01,hl[1]-.07,u)      # 가르마에서 좌우가 살짝 겹쳐 틈이 없게
    if front:h=h-.034*(1-np.sin(np.pi/2*np.clip(T/.14,0,1))**.8)*ss(E(33),E(12),u)
    h=h-dip*(1-np.sin(np.pi/2*np.clip(T/rise,0,1)));X=clear(pos(a,u,h));Y=clear(pos(a,u,h-.022*ss(.3,1,T)-.003),.002)
    W=np.zeros((n1,1))
    if tr is not None:
        t,_=spl(tr,n2,(1,1,1));tt=np.linspace(0,1,n2);c=t[:,:3].copy();wd=np.maximum(t[:,3],0);tp=np.sqrt(np.clip(1-(np.clip(tt-.93,0,1)/.07)**2,0,1));c=c+(g1(c,1.2,axis=0,mode='nearest')-c)
        tg=un(np.gradient(g1(c,2.,axis=0,mode='nearest'),axis=0));k=ss(0,bl,tt)[:,None]
        e0=un(X[-1,-1]-X[-1,0]);n0=un(np.cross(e0,un(X[-1]-X[-2]).mean(0)));n0=n0*np.sign(n0@(X[-1].mean(0)-Y[-1].mean(0)));nn=un(n0*(1-k)+un(np.array(nt,float))*k);nn=un(nn-(nn*tg).sum(1,keepdims=True)*tg);ee=np.cross(tg,nn);ee=ee*np.sign((ee[:4]@e0).sum())
        w0=np.linalg.norm(X[-1,-1]-X[-1,0]);wd=wd*tp*(1+(w0/wd[0]-1)*(1-ss(0,bw,tt)));tk=wd*th*flat;Z=c[:,None]+ee[:,None]*(s[None,:,None]*wd[:,None,None]/2);ot=np.sqrt(np.clip(1-s**2,0,1))
        X2=Z+nn[:,None]*(ot[None]*tk[:,None]*.5)[...,None];Y2=Z-nn[:,None]*((ot[None]*.8+.0)*tk[:,None]*.5+.001)[...,None]
        # 이음: 위쪽 끝 단면의 모양을 흘려 보내며 바꾼다
        dX=X[-1]-X[-1].mean(0);dY=Y[-1]-X[-1].mean(0);sc=(wd/w0)[:,None,None];kb=ss(0,bl,tt)[:,None,None];c1=c+(X[-1].mean(0)-c[0])*(1-ss(0,bl,tt))[:,None]
        X2=(c1[:,None]+dX[None]*sc)*(1-kb)+(X2+(c1-c)[:,None])*kb;Y2=(c1[:,None]+dY[None]*sc)*(1-kb)+(Y2+(c1-c)[:,None])*kb
        X=np.concatenate([X,X2[1:]]);Y=np.concatenate([Y,Y2[1:]]);wj=np.exp(-((np.arange(len(X))-n1)/max(4.,js*1.6))**4)[:,None,None]
        ct=X.mean(1,keepdims=True);X=X+(g1(X,js,axis=0,mode='nearest')-X)*wj;Y=Y+(g1(Y,js,axis=0,mode='nearest')-Y)*wj
        X[:n1+4]=clear(X[:n1+4],.008)
    if front:
        for Z_ in(X,Y):g_=np.exp(-((Z_[...,1]-float(Yp(392)))**2+(Z_[...,2]-float(Zp(524)))**2)/.07**2)*(Z_[...,1]<float(Yp(330)));Z_[...,0]+=.014*np.sign(Z_[...,0])*g_      # 귀 위를 지나는 자리는 들어 준다
    SF[name]=X.copy()
    nr=len(X);O=nr*nc;k=grid(nr,nc);V=np.concatenate([X.reshape(-1,3),Y.reshape(-1,3)]);I=np.arange(O).reshape(nr,nc)
    qd=np.concatenate([k,grid(nr,nc,O)[:,::-1],np.stack([I[:-1,0],I[:-1,0]+O,I[1:,0]+O,I[1:,0]],1),np.stack([I[:-1,-1],I[1:,-1],I[1:,-1]+O,I[:-1,-1]+O],1)])
    n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]]);dr=(X-Y).reshape(-1,3)[k].mean(1)
    if (n*dr).sum()<0:qd=qd[:,::-1]
    N=vn(V,tri(qd));up=np.arange(nr)<n1
    X0=pos(a,u,0*h);Nh=vn(X0.reshape(-1,3),tri(grid(n1,nc)));m=n1*nc;Nh=Nh*np.sign((Nh*N[:m]).sum(1))[:,None];kb=(.55*np.exp(-(np.minimum(S,1-S)/.16)**2)[None]*ss(1.,.82,T)).ravel()[:,None];N[:m]=un(N[:m]*(1-kb)+Nh*kb)
    tv=np.linspace(0,1,nr)[:,None];uv=np.stack([np.broadcast_to(.5+(S-.5)[None]*(.35+.6*ss(0,.2,tv)),(nr,nc)),np.broadcast_to(.30+.70*tv,(nr,nc))],-1).reshape(-1,2);sw=(np.clip((.98-X[...,1])/.5,0,1)**1.2*255).ravel() if not front else (np.clip((1.02-X[...,1])/.35,0,1)*255).ravel()
    M.append(dict(name=name,P=V,N=N,U=np.concatenate([uv,uv]),S=np.r_[sw,sw],A=np.r_[np.ones(O),np.full(O,.66)],Q=np.full(2*O,q),I=tri(qd)))
def leaf(name,L,Rr,tip,q,off=.014,bulge=.020,edge=.016,flare=.002,wrap=.024,grow=1.6,nr=20,nc=9,tilt=0.,cr=((.33,.0035,.06),(.66,.0025,.10)),soft=.45,sw=.0,rise=.16,pos=pos):
    """댄디컷 꽃잎(hair/dandy/petal.py)을 (방위, u) 자리로 옮긴 것: 이웃 밑으로 넓히고(grow), 가운데를 부풀리고, 가장자리를 낮춰 안으로 만다(wrap)."""
    A,_=spl(list(L)+[tip],nr,(1/75.,1));B,_=spl(list(Rr)+[tip],nr,(1/75.,1));t=np.linspace(0,1,nr);tt=np.where(t>.6,.6+.4*(1-(1-(t-.6)/.4)**1.3),t);A,B=[np.stack([np.interp(tt,t,z[:,i]) for i in(0,1)],1) for z in(A,B)]
    gw=grow*ss(0,.12,tt)*ss(1,.55,tt)*np.sign(B[:,0]-A[:,0]+1e-9);A[:,0]-=gw;B[:,0]+=gw
    S=(1-np.cos(np.linspace(0,np.pi,nc)))/2*.5+np.linspace(0,1,nc)*.5;T=tt[:,None];a=A[:,None,0]*(1-S)+B[:,None,0]*S;u=A[:,None,1]*(1-S)+B[:,None,1]*S
    g=lambda p:pos(p[:,0],p[:,1],0*p[:,0]);wf=np.clip(np.linalg.norm(g(A)-g(B),axis=1)/.15,0,1)[:,None];c=1-np.abs(2*S-1)**2.1
    h=off*ss(0,.30,T)*(1-.45*ss(.6,1,T))+bulge*c[None]*wf*ss(0,.45,T)+tilt*(S-.5)[None]*wf*ss(0,.3,T)+flare*ss(.55,1,T)-.012*(1-ss(0,rise,T))
    for s0,gv,wd in cr:x_=S-s0-.05*(tt[:,None]-.5);h=h-gv*np.where(x_<0,np.exp(-(x_/.05)**2),np.exp(-(x_/wd)**2))*ss(.10,.32,T)*ss(1,.80,T)      # 한쪽은 또렷하고 한쪽은 길게 풀리는 골
    ed=np.zeros(nc);ed[[0,-1]]=1;h=h-edge*.35*ed[None]*np.maximum(wf,.35)*ss(0,.12,T);h[-1]-=edge*.3;X=clear(pos(a,u,h))
    ring=lambda x:np.concatenate([x[:,0],x[::-1,-1][1:]]);md=lambda x:np.concatenate([x[:,nc//2],x[::-1,nc//2][1:]]);rh=ring(h);t2=np.r_[tt,tt[::-1][1:]];rw=.35+.65*ss(0,.2,t2);ro=ss(.06,.45,t2)*(1-.35*ss(.7,1,t2));rows=[ring(X)]
    for gg,dp in((.05,.6),(.36,1.)):rows.append(clear(pos(ring(a)*(1-gg)+md(a)*gg,ring(u)*(1-gg)+md(u)*gg,rh-wrap*dp*rw),.004))
    Y=np.stack(rows,1);k=grid(nr,nc);V=X.reshape(-1,3);n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]]);cc=V[k].mean(1)-np.array([0,0,ZC]);cc[:,1]=np.maximum(cc[:,1]-1.1,0)
    if (n*cc).sum()<0:k=k[:,::-1]
    N=vn(V,tri(k));N0=vn(pos(a,u,0*h).reshape(-1,3),tri(grid(nr,nc)));N0=N0*np.sign((N0*N).sum(1))[:,None];kb=(soft*ss(0,.7,(N*N0).sum(1)))[:,None];N=un(N*(1-kb)+N0*kb);Us=lambda s_,t_:np.stack(np.broadcast_arrays(.5+(s_-.5)*(.35+.65*ss(0,.2,t_)),.30+.70*t_),-1).reshape(-1,2)
    M.append(dict(name=name,P=V,N=N,U=Us(S[None],T),S=(sw*ss(.45,1,T)*np.ones((1,nc))*255).ravel(),A=np.ones(len(V)),Q=np.full(len(V),q),I=tri(k)))
    W=Y.reshape(-1,3);kk=grid(len(t2),3);n=np.cross(W[kk[:,2]]-W[kk[:,0]],W[kk[:,3]]-W[kk[:,1]]);oo=W[kk].mean(1)-V.mean(0)
    if (n*oo).sum()<0:kk=kk[:,::-1]
    sd=np.r_[np.zeros(nr),np.ones(nr-1)];M.append(dict(name=name+'턱',P=W,N=vn(W,tri(kk)),U=np.repeat(Us(np.where(sd>.5,.95,.05),t2)[:,None],3,1).reshape(-1,2),S=np.repeat((sw*ss(.45,1,t2)*255)[:,None],3,1).ravel(),A=np.stack([1+0*t2]+[1-(1-v)*ro for v in(.80,.62)],1).ravel(),Q=np.full(len(W),max(0,q-3)),I=tri(kk)))
def over(name,base,ct,wd,q,r=(0,.8),hw=.45,rt=.55,**o):
    """아랫단 다발의 겉면을 그대로 타고 가는 잎. ct: (t, s) 가운데 길, wd: 가장 넓은 반폭(s), r: 다발 길이의 어디부터 어디까지."""
    X=SF[base];X=X.copy();n_=len(X);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X.mean(1),axis=0),axis=1))];l/=l[-1];R=np.linspace(0,1,64);X=np.stack([[np.interp(R,l,X[:,j,c]) for c in range(3)] for j in range(X.shape[1])],0).transpose(2,0,1);X=g1(X,1.2,axis=0,mode='nearest')
    du=np.gradient(X,axis=0);dv=np.gradient(X,axis=1);N=un(np.cross(du,dv));N=N*np.sign((N*(X-np.array([0,1.05,ZC]))).sum(-1).sum());N=un(np.stack([gf2(N[...,c],(1.5,1.)) for c in range(3)],-1));nc_=X.shape[1]
    def ps(a,u,h):
        a=np.asarray(a,float);u=np.asarray(u,float);a,u=np.broadcast_arrays(a,u);h=np.broadcast_to(np.asarray(h,float),a.shape);s=np.clip(a/40,-1,1);co=[(np.clip(u/1.5,0,1)*63).ravel(),((s+1)/2*(nc_-1)).ravel()];g=lambda Z:np.stack([mc(Z[...,c],co,order=1,mode='nearest') for c in range(3)],-1).reshape(a.shape+(3,))
        return g(X)+un(g(N))*h[...,None]
    v=np.linspace(0,1,9);c=np.interp(v,*zip(*ct));w=wd*np.where(v<hw,rt+(1-rt)*np.sin(v/hw*np.pi/2),1-((v-hw)/(1-hw))**2);y=(r[0]+(r[1]-r[0])*v)*1.5
    A=[(40*(c_-w_),y_) for c_,w_,y_ in zip(c,w,y)];B=[(40*(c_+w_),y_) for c_,w_,y_ in zip(c,w,y)];leaf(name,A[:-1],B[:-1],(40*c[-1],y[-1]),q,pos=ps,**dict(dict(off=.007,bulge=.017,wrap=.022,grow=.6,nr=22,rise=.07),**o))
# ---- 뒤 그림에서 읽은 다발: (x, y, 폭) 픽셀. 첫 점 y=400. z: 다발 깊이(옆 그림)를 y별로
BK=dict(      # 8면 그림 BACK 칸의 픽셀
A=[(77,610,12),(78,640,13),(73,665,22),(57,690,32),(51,705,30),(56,721,26),(62,735,25),(58,746,20),(48,748,17),(41,741,11),(38,732,2)],
B=[(92.5,610,19),(93,640,22),(88,665,29),(77,690,33),(73,705,32),(75,722,29),(82,738,23),(85,750,19),(82,758,15),(76,763,9),(70,765,2)],
C=[(115,610,26),(116,640,27),(112,665,33),(105,690,36),(104,705,38),(108,722,38),(119,738,31),(124,752,24),(122,763,18),(113,771,11),(101,770,2)],
Z=[(160,610,64),(162,640,71),(160,670,78),(160,700,83),(161,715,82),(161,730,72),(163,742,57),(165,755,37),(162,765,27),(154,773,14),(144,777,2)],
G=[(206,610,28),(208,640,27),(209,670,33),(215,690,38),(217,705,39),(214,722,35),(205,738,28),(201,750,22),(201,760,19),(206,767,10),(215,770,2)],
H=[(230.5,610,21),(230.5,640,24),(235,665,28),(246,690,34),(250,705,34),(248,722,30),(239,738,25),(234,750,20),(237,760,15),(243,765,8),(247,767,2)],
I=[(247.5,610,13),(246,640,14),(255,670,23),(271,695,29),(275,712,28),(269,730,28),(257,742,24),(249,753,18),(250,763,13),(255,769,7),(260,772,2)])
BK={k:[((x-161)*2+512,(y-484)*2+103,w*2.08) for x,y,w in v] for k,v in BK.items()}
ZR=PC([355,415,455,495,535,575,615,655,675,700],[0,.012,.010,-.012,-.065,-.090,-.060,0,.020,-.010])      # 옆 그림 뒷선
WE=PC([345,355,415,465,515,545,575,615,655,700],np.array([188,188,180,190,240,252,258,256,232,222])/KX)      # 아래로 갈수록 벌어지는 반폭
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
sg=lambda s:[ # s: +1 왼쪽(그림 뒤 왼쪽), 바깥에서 안으로
 top(P(52),[Sp(446,150,s),Sp(466,230,s),Sp(478,290,s),Sp(500,330,s),Sp(552,346,s)],Sp(574,376,s)),
 None,None,None]
def mid(e0,az,el):return [(a,E(b_)) for a,b_ in zip(az,el)]
b1=lambda s,end:top(P(70),mid(0,[s*52,s*92,s*108],[70,50,24]),end)
b2=lambda s,end:top(P(78),mid(0,[s*88,s*118,s*128],[76,54,26]),end)
b3=lambda s,end:top(P(85),mid(0,[s*128,s*142,s*147],[78,54,26]),end)
bm=[(180,E(89)),(182,E(70)),(181,E(45)),(181,E(20))]
w3=lambda p:(p[0]%360,p[1])
eA=edge('A',1);eB=edge('B',1);eC=edge('C',1);eZ=edge('Z',1);eG=edge('G',1);eH=edge('H',1)
uf=lambda L:[(a-np.sign(a)*13*float(ss(.95,.55,u)*ss(.02,.12,u)),u) for a,u in L]      # 앞머리 밑으로 넓혀 경계에 틈이 없게
lock('뒤A',uf(sg(1)[0]),b1(1,eA),trace('A'),nrm('A'),201,cr=());lock('뒤B',b1(1,eA),b2(1,eB),trace('B'),nrm('B'),202,cr=((.45,.003),));lock('뒤C',b2(1,eB),b3(1,eC),trace('C'),nrm('C'),203,cr=((.4,.003),))
nz=lambda L:[(p[0]%360 if i else 360.,p[1]) for i,p in enumerate(L)]
lock('뒤Z',b3(1,eC),nz(b3(-1,eZ)),trace('Z'),nrm('Z'),204,nc=17,cr=((.30,.006),(.52,.003),(.70,.006)),bulge=.014,th=.30)
lock('뒤G',b3(-1,eZ),b2(-1,eG),trace('G'),nrm('G'),203,cr=((.55,.003),));lock('뒤H',b2(-1,eG),b1(-1,eH),trace('H'),nrm('H'),202,cr=((.5,.003),));lock('뒤I',b1(-1,eH),uf(sg(-1)[0]),trace('I'),nrm('I'),201,cr=())
# 귀 뒤에서 내려오는 안쪽 다발(앞 그림에서 팔 옆으로 보인다)
for s in(1,-1):
    tr=[(s*.41,float(Yp(440)),-.05,.10),(s*.39,float(Yp(485)),-.06,.13),(s*.385,float(Yp(545)),-.11,.15),(s*.38,float(Yp(600)),-.13,.13),(s*.37,float(Yp(640)),-.12,.09),(s*.365,float(Yp(668)),-.12,.02)]
    lock('안쪽%+d'%s,[(s*100,E(20)),(s*102,1.),(s*101,1.20)],[(s*122,E(20)),(s*124,1.),(s*122,1.20)],tr,(s*.4,.1,-.6),120,off=-.030,n1=8,n2=24,nc=7,cr=(),bl=.2)
# ---- 앞: 앞 그림(x,y)과 옆 그림(z)에서 읽은 가장자리와 가닥
pt=lambda L,f=Fp:[f(*p) for p in L]
hl=Fp(514,240)
OR=[hl]+pt([(524,212),(545,190),(572,181),(598,196),(614,235),(624,275),(634,325)])+[Sp(428,365),Sp(455,418)]      # 이마 오른쪽 열린 선
MR=[P(50)]+pt([(560,152),(610,190),(645,250),(668,320)])+[Sp(445,370),Sp(480,410)]
BR=lambda s:[P(58)]+[Sp(465,146,s),Sp(481,200,s),Sp(490,265,s),Sp(494,315,s),Sp(506,362,s)]
OLf=[hl]+pt([(508,214),(500,192),(485,181),(467,203),(455,238),(443,275),(431,312)])
ML=[P(50)]+pt([(485,150),(450,178),(428,225),(412,275),(402,318)])
T=lambda L:[(float(Xp(x)),float(Yp(y)),z,w/KX) for x,y,z,w in L]
def fr(name,L,R_,tr,nt,q,**o):lock(name,L,R_,tr,nt,q,**dict(dict(front=1,n1=21,n2=20,rise=.12,bulge=.014,off=.012,js=3.),**o))
# 왼쪽(그림 오른쪽): 가는 것·넓은 것
fr('앞가는+',OR,MR,T([(679,412,.20,28),(696,431,.15,20),(719,453,.05,19),(741,475,-.04,18),(747,495,-.09,14),(736,521,-.07,2)]),(.35,.75,.5),244,off=.019,cr=(),flat=.9)
fr('앞넓은+',MR,BR(1)+[Sp(532,402,1)],T([(700,392,.07,50),(722,407,.0,38),(751,427,-.08,32),(772,447,-.17,38),(777,467,-.235,40),(770,487,-.25,30),(752,505,-.19,3)]),(.45,.75,.35),240,off=.019,cr=((.34,.003),(.68,.003)),nc=11)
# 오른쪽(그림 왼쪽)
fr('앞가는-',ML,OLf,T([(414,318,.575,24),(404,352,.56,19),(394,385,.54,19),(384,415,.51,20),(366,440,.46,20),(346,460,.41,17),(331,480,.36,4)]),(-.45,.1,.9),244,off=.012,cr=(),flat=.8)
fr('앞넓은-',BR(-1)+[Sp(520,372,-1)],ML+[Fp(394,345)],T([(355,362,.27,76),(343,392,.29,70),(324,434,.32,72),(307,465,.34,62),(299,489,.32,40),(302,509,.28,4)]),(-.8,.15,.55),240,n2=22,js=4.,bw=.8,cr=((.3,.005),(.64,.005)),nc=11)
# ---- 윗단: 댄디컷처럼 가르마·정수리에서 퍼지는 잎 다발. 끝나는 높이와 뜬 높이를 서로 다르게
R_=lambda *L:[(a,E(b_) if b_>2 else b_) for a,b_ in L]
def upper(s,k):
    m=lambda *L:[(s*a,u) for a,u in R_(*L)]
    leaf('뒤위나%+d'%s,m((0,82),(122,74),(146,50),(149,22),(150,1.05)),m((180,88.5),(163,74),(168,48),(166,20),(163,1.08)),(s*155,1.42+.05*k),221,wrap=.042,off=.012,tilt=.004*s)
    leaf('뒤위가%+d'%s,m((0,72),(84,72),(120,50),(130,22),(134,1.05)),m((0,84),(118,77),(143,54),(149,22),(149,1.10)),(s*139,1.60-.09*k),224,off=.020,bulge=.022,wrap=.048)
    over('옆위나%+d'%s,'뒤B' if s>0 else '뒤H',[(0,-.1*s),(.5,.0),(1,.25*s)],.95,222,r=(.02,.60+.05*k))
    over('옆위가%+d'%s,'뒤A' if s>0 else '뒤I',[(0,.1*s),(.5,.05*s),(1,.35*s)],.95,226,r=(.02,.56-.05*k),off=.012)
upper(1,0);upper(-1,1)
over('뒤위큰','뒤Z',[(0,0),(.4,.03),(1,.12)],.90,228,rt=.9,r=(.0,.68),off=.018,bulge=.022,nc=11,wrap=.034,cr=((.30,.004,.05),(.62,.0035,.09)))
over('앞위나+','앞넓은+',[(0,.35),(.5,.42),(1,.2)],.62,246,r=(.0,.66),off=.004)
over('앞위가+','앞넓은+',[(0,-.35),(.5,-.38),(1,-.05)],.66,248,r=(.0,.80),off=.010)
over('앞위나-','앞넓은-',[(0,-.35),(.5,-.45),(1,-.35)],.62,246,r=(.0,.70),off=.004)
over('앞위가-','앞넓은-',[(0,.35),(.5,.34),(1,.0)],.66,248,r=(.0,.86),off=.010)
def patch(name,A,U,h,q,sh):
    nr,nc=A.shape;U=np.broadcast_to(U,A.shape);h=np.broadcast_to(h,A.shape);X=clear(pos(A,U,h),.0008);V=X.reshape(-1,3);k=grid(nr,nc);n=np.cross(V[k[:,2]]-V[k[:,0]],V[k[:,3]]-V[k[:,1]]);k=k[:,::-1] if (n*(V[k].mean(1)-C)).sum()<0 else k
    M.append(dict(name=name,P=V,N=vn(V,tri(k)),U=np.stack([.5+0*A,.3+.6*np.linspace(0,1,nr)[:,None]+0*A],-1).reshape(-1,2),S=np.zeros(len(V)),A=np.broadcast_to(sh,A.shape).ravel().copy(),Q=np.full(len(V),q),I=tri(k)))
g_=np.linspace(0,1,12)[:,None];w_=np.linspace(-180,180,49)[None];dr_=np.where(np.abs(w_)<16,50,np.where(np.abs(w_)<62,34,np.where(np.abs(w_)<98,66,92)))*g_;patch('윗받침',w_+0*g_,E(89.5-dr_),np.where(np.abs(w_)<12,-.014,-.022+.018*ss(52,34,dr_)),55,.94)
g_=np.linspace(0,1,6)[:,None];w_=np.linspace(-180,180,25)[None];patch('뚜껑',w_+0*g_,E(90-14*g_),.017-.026*g_**2,190,.97)
g_=np.linspace(0,1,9)[:,None];w_=np.linspace(103,257,29)[None];patch('목덜미',w_+0*g_,1-.03+.42*g_,-.020-.03*g_,60,.82)
g_=np.linspace(0,1,12)[:,None];w_=np.linspace(-42,42,81)[None];eh=at(np.abs(w_));aw=w_*(1+.9*g_)+2*g_;te=np.maximum(eh+14,50-np.abs(w_)*.62);el_=eh*(1-g_)+te*g_
X0=pos(aw,E(el_),0*g_);lift=np.linalg.norm(X0-C,axis=-1)-skin(un(X0-C));rib=np.abs(np.sin(np.pi*np.abs(w_)/8.4))**.6*(np.abs(w_)<41)
patch('이마뿌리',aw,E(el_),-lift*(1-.93*np.sin(np.pi/2*g_)**1.1)+.0010+.017*rib*ss(0,.22,g_)*ss(1.1,.5,g_),210,1-.32*(1-rib)*ss(0,.2,g_)-.15*ss(.4,1,g_))
# ---- 두피
kz=np.isin(G['K'],[0,1]);kI=G['I'][kz[G['I'][:,0]]]
zd=un(G['P']-C);za,ze=azel(zd);z=(G['K']<2);low=z&(np.abs(za)<62)&(ze<at(np.abs(za)));qv=dirv(za[low],at(np.abs(za[low])));G['P'][low]=C+qv*(skin(qv)+.0008)[:,None]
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
ok=seen(J['P'],J['I']);qb=J['Q'][J['I'][:,0]];ok|=(qb==55)&(J['P'][J['I']].mean(1)[:,1]>1.30);v=np.zeros(len(J['P']),bool);v[J['I'][ok]]=True
g=v[J['I']].any(1);v[J['I'][g]]=True;keep=v[J['I']].any(1)|(J['K'][J['I'][:,0]]>=k0);print('삼각형',len(J['I']),'→',keep.sum())
AO=np.asarray(igl.ambient_occlusion(J['P'],J['I'].astype(np.int64),J['P']+un(J['N'])*.005,un(J['N']),240)).ravel()
ed=np.concatenate([J['I'][:,[0,1]],J['I'][:,[1,2]],J['I'][:,[2,0]]])
for _ in range(3):
    yy=np.zeros(len(AO));c=np.zeros(len(AO));np.add.at(yy,ed[:,0],AO[ed[:,1]]);np.add.at(yy,ed[:,1],AO[ed[:,0]]);np.add.at(c,ed[:,0],1);np.add.at(c,ed[:,1],1);AO=.6*AO+.4*yy/np.maximum(c,1)
J['A']=J['A']*(1-.40*np.clip((AO-.40)/.6,0,1))*250;J['I']=J['I'][keep];v=np.unique(J['I']);mp=np.full(len(J['P']),-1);mp[v]=np.arange(len(v));J={k:(mp[J[k]] if k=='I' else J[k][v]) for k in J}
for k in 'ASQK':J[k]=np.round(J[k]).clip(0,255).astype('u1')
P=J['P'];print('점',len(P),P.min(0).round(3),P.max(0).round(3));assert len(P)<65536
DD=next(x for x in D['hairs'] if x['id'].startswith('dandy'));h=dict(DN);h.update(**{k:DD[k] for k in('tex','fy','col','ro','kc','ts') if k in DD});h.update(p=b(np.round(P*16384).astype('<i2')),n=b(np.round(un(J['N'])*127).astype('i1')),i=b(J['I'].astype('<u2')),uv=b(np.round(J['U'].clip(0,1)*65535).astype('<u2')),sw=b(J['S']),k=b(J['K']),inn=b(J['Q']),ao=b(J['A']),id='wave',name='긴웨이브',tp=[.17,.40])
D['hairs']=[x for x in D['hairs'] if x['id']!='wave']+[h];s=json.dumps(D,separators=(',',':'),ensure_ascii=False);open(OUT,'w').write(s);print(OUT,len(s))
