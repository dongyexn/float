"""흐름면 헤어: 머리 결(흐름면)을 먼저 정하고, 그 면을 나눠 다발을 뽑는다.
흐름면 G(s,t) = 두상 방향 + 띄움. s = 나란한 결 번호(앞→뒤), t = 뿌리→끝. 이웃 다발은 같은 결을 나눠 가지므로 틈·어긋남이 없다."""
import sys,os,json,base64,numpy as np
sys.path[:0]=['/home/claude/new','/home/claude/work']
from scipy.interpolate import PchipInterpolator as PC,CubicSpline as CS
from scipy.ndimage import map_coordinates as mc
import hd
from body2 import ss
NA,NE=361,181
_c='/tmp/hsurf2_%s_%s.npy'%(hd.LOW,hd.RATIO)
def dirv(a,e):a,e=np.radians(a),np.radians(e);return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
if not os.path.exists(_c):
    # surf는 볼·턱에서 점을 옆으로도 옮기므로, 옮겨진 자리의 실제 방향으로 다시 잰다
    n=60000;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);t=np.pi*(1+5**.5)*i;d=np.stack([np.sin(ph)*np.cos(t),np.cos(ph),np.sin(ph)*np.sin(t)],1);v=hd.surf(d)-hd.HO;l=np.linalg.norm(v,axis=1)
    from scipy.spatial import cKDTree as KT
    A,E=np.meshgrid(np.linspace(-180,180,NA),np.linspace(-90,90,NE));D_,I_=KT(v/l[:,None]).query(dirv(A,E).reshape(-1,3),8);w=1/(D_**2+1e-6);np.save(_c,((w*l[I_]).sum(1)/w.sum(1)).reshape(NE,NA))
_R=np.load(_c)
def R(d):   # 방향별 두피 반지름(얼굴 굴곡 포함)
    a=np.degrees(np.arctan2(d[...,0],d[...,2]));e=np.degrees(np.arcsin(np.clip(d[...,1],-1,1)));return mc(_R,[(e+90).ravel(),(a+180).ravel()],order=1,mode='nearest').reshape(a.shape)
nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
class Flow:
    """keys: [(s,[(방위,고도,띄움),...]),...]"""
    def __init__(f,keys,n=80,smooth=1):
        f.s=np.array([k[0] for k in keys],float);C=[]
        for _,k in keys:
            k=np.array(k,float);v=dirv(k[:,0],k[:,1]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))];u/=u[-1];t=np.linspace(0,1,n)
            q=nrm(CS(u,v,axis=0)(t));l=PC(u,k[:,2])(t);w=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];w/=w[-1]
            C.append(np.c_[np.stack([np.interp(t,w,q[:,i]) for i in range(3)],1),np.interp(t,w,l)])
        f.C=np.array(C);f.n=n
        f.I=PC(f.s,f.C,axis=0) if smooth==0 else (CS if len(keys)>2 else PC)(f.s,f.C,axis=0,**({'bc_type':'natural'} if len(keys)>2 else {}));g=np.linspace(f.s[0]-.15,f.s[-1]+.15,161);f.g=g;f.T=f.I(g)      # (s,t,4)
    def __call__(f,s,t):
        s,t=np.broadcast_arrays(s,t);x=(s-f.g[0])/(f.g[1]-f.g[0]);y=np.clip(t,0,1)*(f.n-1);o=np.stack([mc(f.T[...,i],[x.ravel(),y.ravel()],order=1,mode='nearest') for i in range(4)],-1).reshape(s.shape+(4,))
        return nrm(o[...,:3]),o[...,3]
SK=.040   # 가장자리 턱의 최대 깊이
LK=[];PT=[];QL=float(os.environ.get('QL',1))
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf,zoom
def zoom3(d,own):
    q=np.stack([zoom(np.r_['-1',d,own[...,None]][...,i],(3,2),order=1,mode='nearest') for i in range(4)],-1)[:, 1:-1].reshape(-1,4);q[:,:3]=nrm(q[:,:3]);return q
def under(d,r):
    o=r.copy()
    if not PT:return o
    A=np.concatenate(PT);t=cKDTree(A[:,:3]);D,I=t.query(d.reshape(-1,3),24,distance_upper_bound=.022);R_=np.append(A[:,3],-1);return np.maximum(o,R_[I].max(1).reshape(r.shape))
def lock(F,s0,s1,*,clr=.004,L=(0,1),tip=.5,tt=.55,tp=1.9,tq=.8,th=.03,up=0,ov=.08,wv=(0,0,0),lw=(0,0),root=.35,arch=2.4,nt=30,nu=13,grp=0,tilt=0,crease=(),name='',rootfree=0,born=0,bend=0,drift=0,thp=.30,te=.30):
    """tip: 끝이 모이는 자리(0~1), tt: 좁아지기 시작, wv=(옆 물결 크기,횟수,위상), lw=(높이 물결 크기,위상), tilt: 한쪽 모서리 들기"""
    nt=max(10,int(round(nt*QL)));nu=max(5,int(round((nu-1)*QL/2))*2+1);t=1-(1-np.linspace(0,1,nt))**1.35;x=np.clip((t-tt)/(1-tt),0,1);w=np.maximum(1-x**tp,0)**tq;w[-1]=0
    if born:w=w*(1-(1-np.clip(t/born,0,1))**2.2)**.8
    W=s1-s0;a,b=s0-ov*W,s1+ov*W;st=s0+tip*W;c=(1-w)*1.;e0=a*(1-c)+st*c;e1=b*(1-c)+st*c
    u=np.sin(np.linspace(-1,1,nu)*np.pi/2*.92)/np.sin(np.pi/2*.92);S=(e0+e1)[:,None]/2+(e1-e0)[:,None]/2*u
    S=S+(W*(wv[0]*np.sin(2*np.pi*(wv[1]*t+wv[2]))*ss(.08,.6,t)+bend*x**2+drift*t**1.6))[:,None]
    T=(L[0]+(L[1]-L[0])*t)[:,None]+0*S;d,l=F(S,T)
    h=th*np.interp(t,[0,thp,.62,1],[root,1,.82,te]);A=np.maximum(1-np.abs(u)**arch,0)**.62;top=h[:,None]*A*(.35+.65*np.sqrt(np.maximum(w,0)))[:,None]
    for cu,cw,cd in crease:top-=cd*np.exp(-((u-cu)/cw)**2)[None]*(ss(.02,.25,t)*(1-ss(.80,1,t)))[:,None]
    base=l+up+(lw[0]*np.sin(2*np.pi*(t*1.15+lw[1]))*ss(.15,.6,t))[:,None]+tilt*u*ss(.1,.6,t)[:,None]
    r=R(d);own=r+np.maximum(base+top,.004)
    M=under(d,r)                                   # 이미 놓인 다발들의 겉면 높이(둘레 최댓값)
    M=gf(M,(1.6,1.2),mode='nearest');k0=own-M;q=clr+0*k0;soft=.006
    own=M+q+soft*np.log1p(np.exp(np.clip((k0-q)/soft,-30,30)))        # 아래 다발 위에 앉는다(부드러운 최댓값)
    if rootfree:g_=ss(.02,rootfree,t)[:,None];own=(r+np.maximum(base+top*.6,.004)+.0008*(len(PT)%5))*(1-g_)+own*g_
    own=np.maximum(own,r+.004);rim=own.copy()
    for j in(0,-1):   # 가장자리: 아래 면이 가까우면 그 속으로 꽂고, 떠 있으면 제 두께만큼
        fl=ss(.016,.040,base[:,j]+r[:,j]-M[:,j]);e_=np.maximum((M[:,j]-.010)*(1-fl)+(r[:,j]+base[:,j])*fl,own[:,nu//2]-SK);own[:,j]=e_ if not rootfree else e_*g_[:,0]+(own[:,j]-.003)*(1-g_[:,0])
    f_=ss(0,.30,w)[:,None];tg=own[:,nu//2:nu//2+1];own=tg+(own-tg)*f_   # 끝은 한 점으로 얇게
    if born:own=own-(.020*(1-ss(0,born*1.15,t)))[:,None]*(1-.35*A)     # 시작은 아래 다발 속에서 서서히 솟는다
    P=hd.HO+d*own[...,None];uB=u[1:-1][::2];iB=np.arange(1,nu-1)[::2];lowr=np.minimum(own[:,iB]-.006*f_-.0005,np.maximum(r[:,iB]+base[:,iB]-.22*h[:,None]*A[iB],r[:,iB]+.002));Bt=hd.HO+d[:,iB]*lowr[...,None]
    dd=zoom3(d,own)
    PT.append(dd)
    k=len(iB);V=np.concatenate([P,Bt[:,::-1]],1);m=nu+k;idx=np.arange(nt*m).reshape(nt,m);Q=[]
    for i in range(nt-1):
        for j in range(m):Q.append([idx[i,j],idx[i,(j+1)%m],idx[i+1,(j+1)%m],idx[i+1,j]])
    for j in range((m-2)//2):Q.append([idx[0,j+1],idx[0,j],idx[0,m-1-j],idx[0,m-2-j]])     # 뿌리 단면을 막는다
    LK.append(dict(V=V.reshape(-1,3),Q=np.array(Q),t=np.repeat(t[:,None],m,1).ravel(),u=np.tile(np.r_[u,uB[::-1]],nt),bot=np.tile(np.r_[np.zeros(nu),np.ones(k)],nt)>0,grp=grp,name=name,nt=nt,m=m))
def cap(hl,lift=.006,na=96,ne=22):
    na=int(na*(.5+.5*QL))//2*2;ne=int(ne*(.4+.6*QL))
    """두피에 붙는 바탕. hl: 방위→헤어라인 고도"""
    az=np.linspace(-180,180,na,endpoint=False);h=hl(az);V=[];g=np.linspace(0,1,ne)
    for k in g:
        e=h+(90-h)*k;d=dirv(az,e);V.append(hd.HO+d*(R(d)+lift*ss(0,.10,k)+.0035)[:,None])
    V=np.array(V);idx=np.arange(ne*na).reshape(ne,na);Q=[[idx[i,j],idx[i,(j+1)%na],idx[i+1,(j+1)%na],idx[i+1,j]] for i in range(ne-1) for j in range(na)]
    LK.append(dict(V=V.reshape(-1,3),Q=np.array(Q),t=np.repeat(g[:,None],na,1).ravel()*0+.3,u=np.zeros(ne*na),bot=np.zeros(ne*na,bool),grp=-1,name='cap'))
def vnorm(V,Q):
    n=np.zeros_like(V);c=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]])
    for k in range(4):np.add.at(n,Q[:,k],c)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-15)
def orient(l):
    n=vnorm(l['V'],l['Q']);s=(n*(l['V']-hd.HO))[~l['bot']].sum()
    if s<0:l['Q']=l['Q'][:,::-1]
def finish(out='h.npz',ao=True):
    import igl
    for l in LK:orient(l)
    V,Q,N,T,U,G,K=[],[],[],[],[],[],[];o=0
    for i,l in enumerate(LK):
        n=vnorm(l['V'],l['Q'])
        if 'nt' in l:   # 끝점·뿌리에서 겹친 점의 면 방향은 바로 앞 줄 것
            I=np.arange(len(n)).reshape(l['nt'],l['m']);n[I[-1]]=nrm(n[I[-2]]*.5+n[I[-2]].mean(0)*.5)
        V.append(l['V']);N.append(n);Q.append(l['Q']+o);T.append(l['t']);U.append(l['u']);G.append(np.full(len(n),l['grp']));K.append(np.full(len(n),i));o+=len(n)
    V,Q,N,T,U,G,K=map(np.concatenate,(V,Q,N,T,U,G,K));F=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);F=F[a>1e-10]
    H,hq,_=hd.head(12);AO=np.zeros(len(V))
    if ao:
        Va=np.concatenate([V,H]);Fa=np.concatenate([F,hq[:,[0,1,2]]+len(V),hq[:,[0,2,3]]+len(V)]);AO=np.asarray(igl.ambient_occlusion(Va,Fa.astype(np.int64),V+N*.004,N,200)).ravel()
        E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);E=E[E[:,0]!=E[:,1]];n=len(V)
        from scipy.sparse import coo_matrix
        A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();hidden=(AO>.985);
        for _ in range(int(os.environ.get('RING',6))):hidden=hidden&~((A@(~hidden).astype(float))>0)
        hidden&=(G>=0)&(T>.2);ok=(AO<.90).astype(float);val=AO*ok
        for _ in range(12):   # 파묻힌 점은 이웃한 보이는 점의 값을 이어받는다
            w=A@ok;m=(ok==0)&(w>0);val[m]=(A@val)[m]/w[m];ok[m]=1
        val[ok==0]=.9;dg=np.asarray(A.sum(1)).ravel()
        for _ in range(3):val=.5*val+.5*(A@val)/np.maximum(dg,1)
        AO=val
    if ao:   # 완전히 파묻힌 면은 버린다
        hid=hidden[F].all(1);print('hidden',hid.sum());F=F[~hid]
    names=np.array([l.get('name') or '' for l in LK]);layer=np.array([l['grp'] for l in LK])
    np.savez(out,names=names,layer=layer,V=V,F=F,Q=Q,N=N,T=T,U=U,G=G,K=K,AO=AO);print('verts',len(V),'tris',len(F),'locks',len(LK));return V,F,Q,N,T,U,G,K,AO

def fold(F,s0=0,s1=1,name=''):
    """흐름면이 뒤집히는 자리(이웃 결이 서로 지나치는 곳)를 찾는다"""
    s=np.linspace(s0,s1,41);t=np.linspace(.03,1,40);S,T=np.meshgrid(s,t,indexing='ij');d,_=F(S,T);a=np.gradient(d,axis=0);b=np.gradient(d,axis=1);j=(np.cross(a,b)*d).sum(-1);w=np.linalg.norm(a,axis=-1)/(s[1]-s[0])
    sg=np.sign(np.median(j));bad=j*sg<=0;print(name,'뒤집힘',int(bad.sum()),'자리 s',np.unique(s[np.nonzero(bad)[0]].round(2))[:12],'t',np.unique(t[np.nonzero(bad)[1]].round(2))[:8],'결 폭',w.min().round(3),w.max().round(3))
