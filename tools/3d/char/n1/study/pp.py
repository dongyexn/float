"""쁘띠 플래닛식 인체 연구 모델 — 화면에서 잰 비율·골격 원리만 따른 독자 메시(특정 캐릭터 복제 아님). 거리장 → 마칭 큐브 → 다듬기"""
import numpy as np,json
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator as PC
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def ell(P,c,r):q=(P-np.array(c))/np.array(r);l=np.linalg.norm(q,axis=-1);g=np.linalg.norm(q/np.array(r),axis=-1);return l*(l-1)/np.maximum(g,1e-6)
def cap(P,a,b,ra,rb):a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def loft(P,T):
    T=np.array(T,float);T=T[np.argsort(T[:,0])];y=np.clip(P[...,1],T[0,0],T[-1,0]);rx,rz,cz=[PC(T[:,0],T[:,i])(y) for i in(1,2,3)]
    x=P[...,0]/rx;z=(P[...,2]-cz)/rz;l=np.sqrt(x*x+z*z)+1e-9;g=np.sqrt((x/rx)**2+(z/rz)**2)+1e-9;d=l*(l-1)/g;return np.maximum(d,np.maximum(T[0,0]-P[...,1],P[...,1]-T[-1,0]))
def limb(X,a):
    """관절에 혹이 생기지 않게 휘어진 관 하나로"""
    a=np.array(a,float);t=np.linspace(0,1,13)[:,None];b=2*a[1]-.5*(a[0]+a[2]);c=(1-t)**2*a[0]+2*t*(1-t)*b+t*t*a[2];d=None
    for i in range(12):q=cap(X,c[i,:3],c[i+1,:3],c[i,3],c[i+1,3]);d=q if d is None else np.minimum(d,q)
    return d
def body(P,m):
    """m: 치수 묶음. 어깨→팔, 골반→다리를 부드럽게 녹인 한 덩어리"""
    X=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1);d=loft(X,m['torso']);k=m['k']
    a=m['arm'];arm=limb(X,a);d=smin(d,arm,k*1.1)
    w=np.array(a[2][:3]);e=np.array(a[1][:3]);u=(w-e)/np.linalg.norm(w-e);h=m['hand'];pc=w+u*h*.55;v=np.array([0,0,1.])
    hd=cap(X,w+u*h*.22,w+u*h*.62,h*.34,h*.42);o=np.array([-1.,0,0])
    for i,s in enumerate((-.33,-.11,.11,.33)):q=w+u*h*.72+v*s*h*1.02;e2=q+u*h*(.40-.25*abs(s))+o*h*.10;hd=smin(hd,cap(X,q,e2,h*.165,h*.155),h*.06);hd=smin(hd,cap(X,e2,e2+u*h*.05+o*h*.20,h*.155,h*.14),h*.04)
    hd=smin(hd,cap(X,w+u*h*.30+v*h*.28,w+u*h*.72+v*h*.66,h*.20,h*.165),h*.10);d=smin(d,hd,.016)
    l=m['leg'];leg=limb(X,l);d=smin(d,leg,k)
    f=m['foot'];ft=smin(ell(X,[l[2][0]*1.04,f[0]*.62,l[2][2]+f[2]*.36],[f[1]*.98,f[0]*.66,f[2]*.60]),ell(X,[l[2][0],f[0]*.62,l[2][2]-f[2]*.08],[f[1]*.80,f[0]*.72,f[1]*.9]),.03);ft=np.maximum(ft,-X[...,1]);return smin(d,ft,.02)
def head(P,h):
    """머리: 둥근 뒤통수 + 앞으로 평평한 얼굴 + 작은 턱. h=(가운데 y, 가운데 z, 크기)"""
    y,z,s=h;X=np.stack([np.abs(P[...,0]),P[...,1]-y,P[...,2]-z],-1)/s
    d=ell(X,[0,.10,-.06],[.500,.425,.475]);d=smin(d,ell(X,[0,-.12,.05],[.445,.300,.400]),.12);d=smin(d,ell(X,[0,-.350,.245],[.150,.092,.140]),.20)
    d=smin(d,ell(X,[.205,-.215,.20],[.195,.160,.19]),.12)        # 볼살
    ear=ell(X,[.480,-.10,-.02],[.050,.112,.066]);d=smin(d,ear,.03);d=smin(d,ell(X,[0,-.105,.443],[.012,.014,.022]),.04);return d*s
def mesh(f,lo,hi,h=.0065,it=2):
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);V=np.empty(G.shape[:3],np.float32)
    for i in range(0,len(ax[0]),16):V[i:i+16]=f(G[i:i+16])
    v,F,_,_=marching_cubes(V,0);v=v*h+np.array(lo);e=1e-3;n=np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)],1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    if (np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]])*n[F[:,0]]).sum()<0:F=F[:,::-1]
    return v,F,n
def ray(f,c,D,r1):
    """가운데 c에서 방향 D로 겉면까지 거리(별 모양)"""
    lo=np.zeros(len(D));hi=np.full(len(D),r1)
    for _ in range(26):m=(lo+hi)/2;s=f(c+D*m[:,None])<0;lo=np.where(s,m,lo);hi=np.where(s,hi,m)
    return lo
import fast_simplification as FS,base64 as _b
def pk(v,F,n=None,t=None):
    if t and len(F)>t:
        v,F=FS.simplify(v.astype(np.float32),F.astype(np.int32),target_reduction=1-t/len(F));fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);n=np.zeros_like(v)
        for i in range(3):np.add.at(n,F[:,i],fn)
        n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    e=lambda a,t:_b.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode();o=dict(p=e(np.round(v*16384),'<i2'));
    if F is not None:o['i']=e(F,'<u4')
    if n is not None:o['n']=e(np.round(n*127),'i1')
    return o
def make(name,b,h,neck,out,old):
    m=b;yc=h[0];fh=lambda P:head(P,h);fb=lambda P:body(P,m);nk=fb
    f=lambda P:smin(fb(P),fh(P),neck[5])
    top=h[0]+h[2]*.6;v,F,n=mesh(f,(-.62,-.01,-.62),(.62,top,.62),.0075)
    # 옷: 같은 몸 거리장을 부풀려 자른다(시험용 단색 옷)
    A=np.array(m['arm'],float);u=A[2,:3]-A[0,:3];Lq=np.linalg.norm(u);u/=Lq;g=m['g']
    def tee(P):
        X=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1);lo=np.clip((m['torso'][6][0]-P[...,1])/(m['torso'][6][0]-m['hem']),0,1);s=(X-A[0,:3])@u-Lq*.40;d=smin(loft(X,m['torso'])-.012*lo*g,np.maximum(limb(X,m['arm'])-.020*g*np.clip((X-A[0,:3])@u/Lq,0,1),s),m['k']*1.2)-(.011-.006*np.clip((P[...,1]-m['torso'][6][0])/(m['collar']-m['torso'][6][0]),0,1))*g
        cl=P[...,1]-(m['collar']-.12*(P[...,2]-neck[0][2]));d=np.maximum(d,np.maximum(cl,m['hem']-.014*g-P[...,1]));return d
    def sho(P):
        X=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1);lo=np.clip((m['hem']-P[...,1])/(m['hem']-m['short']),0,1);d=smin(loft(X,m['torso']),limb(X,m['leg'])-.012*g*lo,m['k']*1.8)-.009*g;return np.maximum(np.maximum(d,m['short']-P[...,1]),P[...,1]-m['hem']-.004)
    def shoe(P):
        X=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1);l=m['leg'][2];f_=m['foot'];d=smin(smin(ell(X,[l[0]*1.05,f_[0]*.62,l[2]+f_[2]*.36],[f_[1]*1.02,f_[0]*.72,f_[2]*.62]),ell(X,[l[0],f_[0]*.62,l[2]-f_[2]*.06],[f_[1]*.86,f_[0]*.80,f_[1]]),.03),limb(X,m['leg']),.02)-.008*g;return np.maximum(np.maximum(d,-X[...,1]),P[...,1]-m['shoe'])
    cl={}
    for kk,q,lo,hi in(('tee',tee,(-.5,m['hem']-.02,-.2),(.5,m['collar']+.03,.2)),('sho',sho,(-.35,m['short']-.02,-.2),(.35,m['hem']+.05,.2)),('shoe',shoe,(-.3,-.01,-.25),(.3,m['shoe']+.02,.35))):
        a_,b_,c_=mesh(q,lo,hi,.0055);cl[kk]=pk(a_,b_,c_,14000)
    # 우리 얼굴·머리카락을 이 두상에 옮겨 씌운다(가운데에서 본 방향은 그대로, 겉면에서 뜬 높이는 크기 비율로)
    c0=np.array([0,.95,.090]);c1=np.array([0,h[0]+h[2]*m.get('fc',-.03),h[1]]);res={}
    for k in('hair','face'):
        P=old[k];D=P-c0;r=np.linalg.norm(D,axis=1);D=D/r[:,None];r0=old['R'](D);D2=D.copy()
        if k=='face' or True:D2[:,1]=D2[:,1]+m.get('up',0.)*0
        r1=ray(lambda Q:np.minimum(1e9,headNoEar(Q,h)),c1,D2,h[2]);sc=h[2]/.82;res[k]=c1+D2*(r1+(r-r0)*sc+(.0012 if k=='face' else .004*sc))[:,None]
    out[name]=dict(**pk(v,F,n,42000),**cl,hair=pk(res['hair'],None)['p'],face=pk(res['face'],None)['p']);print(name,len(v),len(F),'키',round(res['hair'][:,1].max(),3))
def headNoEar(P,h):
    y,z,s=h;X=np.stack([np.abs(P[...,0]),P[...,1]-y,P[...,2]-z],-1)/s
    d=ell(X,[0,.10,-.06],[.500,.425,.475]);d=smin(d,ell(X,[0,-.12,.05],[.445,.300,.400]),.12);d=smin(d,ell(X,[0,-.350,.245],[.150,.092,.140]),.20);return smin(d,ell(X,[.205,-.215,.20],[.195,.160,.19]),.12)*s
def spec(H,w=1.,r=1.):
    """목 밑까지 높이 H인 몸. 화면에서 잰 비율: 다리 .44, 어깨 너비 ≈ 머리의 .6"""
    k=H/.95;wx=w*k
    return dict(k=.035*k*r,torso=[(.49*k,.030*wx,.030*k*r,0),(.515*k,.066*wx,.056*k*r,0),(.575*k,.102*wx,.080*k*r,-.002*k),(.66*k,.092*wx,.074*k*r,.004*k),(.76*k,.094*wx,.074*k*r,.006*k),(.845*k,.104*wx,.072*k*r,-.002*k),(.895*k,.092*wx,.060*k*r,-.008*k),(.925*k,.060*wx,.050*k*r,-.010*k),(.955*k,.044*wx,.044*k*r,-.008*k)],
     arm=[(.112*wx,.862*k,-.006*k,.036*k*r),(.182*wx,.715*k,-.012*k,.030*k*r),(.236*wx,.575*k,.012*k,.0245*k*r)],hand=.098*k*r,
     leg=[(.056*wx,.545*k,0,.058*k*r),(.064*wx,.315*k,.004*k,.044*k*r),(.068*wx,.085*k,-.008*k,.034*k*r)],foot=(.074*k*r,.050*k*r,.150*k*r),collar=.915*k,hem=.565*k,short=.35*k,shoe=.105*k*r,g=k)
if __name__=='__main__':
    now=json.load(open('now.json'));K=1/.27;g=lambda i:np.array(now[i]['p']).reshape(-1,3)*K
    n1=json.load(open('/tmp/v0.json'));import base64;B=n1['body'];Pm=np.frombuffer(base64.b64decode(B['p']),'<i2').reshape(-1,3)/16384;ids=slice(B['nb'],B['nb']+4058);H0=g(3)[ids]
    from scipy.spatial import cKDTree
    D0=H0-[0,.95,.090];R0=np.linalg.norm(D0,axis=1);tr=cKDTree(D0/R0[:,None])
    def R(D):d,i=tr.query(D,k=6);w=1/(d+1e-3)**2;return (R0[i]*w).sum(1)/w.sum(1)
    old=dict(hair=g(0),face=g(1),R=R);print('지금 머리',H0.min(0).round(3),H0.max(0).round(3),'키',g(0)[:,1].max().round(3))
    out={}
    def go(name,H,s,w,r,nr,dn,zz=.012):
        # H: 어깨 위 목 밑 높이, s: 머리 크기, nr: 목 반지름, dn: 턱 밑 여유(작을수록 턱이 옷깃에 붙는다)
        m=spec(H,w,r);k=H/.95;chin=H+dn;y=chin+s*.445;m['collar']=H*.958;T=m['torso'];T[-1]=(H*.985,nr*1.10,nr*1.04,-.012*k);T[-2]=(H*.955,nr*1.42,nr*1.16,-.012*k);T.append((chin+.16*s,nr*1.02,nr,-.035*s))
        make(name,m,(y,zz*k,s),((0,H*.95,-.012*k),(0,y-.05*s,-.05*s),nr,nr*1.10,.03*k,.055*s),out,old)
    go('study',.955,.43,1.10,1.04,.054,-.004)
    go('keep',.585,.80,1.75,1.55,.092,-.004)
    go('mid',.735,.62,1.38,1.28,.074,-.004)
    json.dump(out,open('pp.json','w'))
