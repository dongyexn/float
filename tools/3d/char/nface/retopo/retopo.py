import sys
from load import *
from scipy.spatial import cKDTree
import scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.interpolate import RectBivariateSpline as RB
n1=int(sys.argv[1]) if len(sys.argv)>1 else 28
g=np.load('g0.npz');V,T=g['V'],g['T'];m=len(T)//2
Q=[]
for a,b in zip(T[:m],T[m:]):
    sh=set(a)&set(b);assert len(sh)==2;o=[x for x in a if x not in sh][0];p=[x for x in b if x not in sh][0];i=list(a).index(o);Q.append([o,a[(i+1)%3],p,a[(i+2)%3]])
Q=np.array(Q);vq=defaultdict(list)
for i,q in enumerate(Q):[vq[x].append(i) for x in q]
cor=[v for v in vq if len(vq[v])==3];assert len(cor)==8
n0=26
def face(c,qi):
    q=list(Q[qi]);i=q.index(c);A=np.full((n0+1,n0+1),-1);B=np.full((n0,n0),-1);q=q[i:]+q[:i];A[0,0],A[0,1],A[1,1],A[1,0]=q;B[0,0]=qi
    def across(qi,a,b):return [t for t in vq[a] if t in vq[b] and t!=qi][0]
    for r in range(n0):
        if r:
            t=across(B[r-1,0],A[r,0],A[r,1]);q=list(Q[t]);i=q.index(A[r,0]);s=1 if q[(i+1)%4]==A[r,1] else -1;A[r+1,0]=q[(i-s)%4];A[r+1,1]=q[(i+2)%4];B[r,0]=t
        for k in range(1,n0):
            t=across(B[r,k-1],A[r,k],A[r+1,k]);q=list(Q[t]);i=q.index(A[r,k]);s=1 if q[(i+1)%4]==A[r+1,k] else -1;A[r,k+1]=q[(i-s)%4];A[r+1,k+1]=q[(i+2)%4];B[r,k]=t
    return A,B
Fs=[];seen=set()
for c in cor:
    for qi in vq[c]:
        if qi in seen:continue
        A,B=face(c,qi);seen|=set(B.ravel());Fs.append(A)
assert len(Fs)==6 and len(seen)==len(Q)
# 새 머리 겉면 S(머리 덩어리만)
Pw,Fw,iv,ix=weld(P[:NBH],I[(I<NBH).all(1)]);par=np.arange(len(Pw))
def fd(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
for t in Fw:
    a=fd(t[0]);par[fd(t[1])]=a;par[fd(t[2])]=a
rt=np.array([fd(a) for a in range(len(Pw))]);C=Counter(rt[Fw[:,0]]);print('덩어리',C.values());mn=C.most_common(1)[0][0];S=Fw[rt[Fw[:,0]]==mn];NK=Fw[rt[Fw[:,0]]!=mn]
JW,WW=J[ix],W[ix]/255.
# 고른 크기로 쪼갠 뒤 가장 가까운 자리
def subdiv(tr,lim=.012):
    out=[];own=[];o=np.arange(len(tr));t=tr
    while len(t):
        e=np.stack([np.linalg.norm(t[:,(i+1)%3]-t[:,i],axis=1) for i in range(3)],1);b=e.max(1)>lim;out.append(t[~b]);own.append(o[~b]);t=t[b];o=o[b]
        if not len(t):break
        i=e[b].argmax(1);r=np.arange(len(t));a,c,d=t[r,i],t[r,(i+1)%3],t[r,(i+2)%3];mm=(a+c)/2;t=np.r_[np.stack([a,mm,d],1),np.stack([mm,c,d],1)];o=np.r_[o,o]
    return np.concatenate(out),np.concatenate(own)
TS,OW=subdiv(Pw[S]);KT=cKDTree(TS.mean(1))
def cpt(p,a,b,c):
    ab,ac,ap=b-a,c-a,p-a;d1=(ab*ap).sum(-1);d2=(ac*ap).sum(-1);bp=p-b;d3=(ab*bp).sum(-1);d4=(ac*bp).sum(-1);cp=p-c;d5=(ab*cp).sum(-1);d6=(ac*cp).sum(-1);va=d3*d6-d5*d4;vb=d5*d2-d1*d6;vc=d1*d4-d3*d2;s=va+vb+vc;s=np.where(abs(s)<1e-30,1e-30,s);v=vb/s;w=vc/s;R=a+v[...,None]*ab+w[...,None]*ac;ins=(v>=0)&(w>=0)&(v+w<=1);best=np.where(ins,((R-p)**2).sum(-1),9.)
    for x,y in((a,b),(b,c),(c,a)):
        e=y-x;t=np.clip(((p-x)*e).sum(-1)/np.maximum((e*e).sum(-1),1e-20),0,1);r=x+t[...,None]*e;d=((r-p)**2).sum(-1);u=d<best;best=np.where(u,d,best);R=np.where(u[...,None],r,R)
    return R,best
def proj(x,own=False):
    _,k=KT.query(x,k=14);t=TS[k];R,d=cpt(x[:,None],t[:,:,0],t[:,:,1],t[:,:,2]);j=d.argmin(1);r=np.arange(len(x));return (R[r,j],OW[k[r,j]]) if own else R[r,j]
# 격자 다시 나누기 n0→n1
pos=[];q2=[];u0=np.linspace(0,1,n0+1);u1=np.linspace(0,1,n1+1)
for A in Fs:
    X=V[A];Y=np.stack([RB(u0,u0,X[...,c])(u1,u1) for c in range(3)],-1);b=len(pos)*(n1+1)**2;pos.append(Y.reshape(-1,3));id=b+np.arange((n1+1)**2).reshape(n1+1,n1+1);q2.append(np.stack([id[:-1,:-1],id[:-1,1:],id[1:,1:],id[1:,:-1]],-1).reshape(-1,4))
X=np.concatenate(pos);Q2=np.concatenate(q2);KX=cKDTree(X);grp=KX.query_ball_point(X,2e-4);rep=np.array([min(a) for a in grp]);u,inv=np.unique(rep,return_inverse=True);X=X[u];Q2=inv[Q2];print('새 점',len(X),'사각형',len(Q2),'기대',6*n1*n1+2)
# 바깥을 보게
c=np.cross(X[Q2[:,1]]-X[Q2[:,0]],X[Q2[:,3]]-X[Q2[:,0]]);fl=(c*(X[Q2].mean(1)-X.mean(0))).sum(1)<0;Q2[fl]=Q2[fl][:,::-1]
N=len(X);ed=np.unique(np.sort(np.concatenate([Q2[:,[0,1]],Q2[:,[1,2]],Q2[:,[2,3]],Q2[:,[3,0]]]),axis=1),axis=0);mir=cKDTree(X)
def symm(x):# 좌우 대칭 짝
    return x
nose=Pw[S].reshape(-1,3);nose=nose[(abs(nose[:,0])<.02)&(nose[:,1]>.7)&(nose[:,1]<.85)];nose=nose[nose[:,2].argmax()];print('코끝',nose)
CH=np.array([0,.625,.40]);AMP=4.6;PIN=None
def relax(X,it,amp=AMP,r=.060):
    for _ in range(it):
        mid=(X[ed[:,0]]+X[ed[:,1]])/2;d=np.linalg.norm((mid-nose)/[1,1,1],axis=1);le=np.linalg.norm(X[ed[:,0]]-X[ed[:,1]],axis=1);dc=np.linalg.norm((mid-CH)/[1.5,1,1],axis=1);h=1/(1+amp*np.exp(-(d/r)**2)+1.7*np.exp(-(dc/.15)**2));w=1/h**1.6
        A=sp.coo_matrix((np.r_[w,w],(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();s=np.asarray(A.sum(1)).ravel();X=proj(X+.6*((A@X)/s[:,None]-X))
        if PIN is not None:X[PIN]=nose
    return X
def lap(X):
    d=1/np.maximum(np.linalg.norm(X[ed[:,0]]-X[ed[:,1]],axis=1),1e-4);A=sp.coo_matrix((np.r_[d,d],(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();s=np.asarray(A.sum(1)).ravel();return sp.diags(1/s)@A-sp.eye(N)
def tri(Q):return np.r_[Q[:,[0,1,2]],Q[:,[0,2,3]]]
def fair(X,lam):
    L=lap(X);h=np.asarray(abs(L).sum(1)).ravel();S0=X;D=sp.diags(lam);Y=sl.spsolve((D+L.T@L).tocsc(),D@S0);nn=vn(X,tri(Q2));return X+((Y-X)*nn).sum(1)[:,None]*nn
X=relax(proj(X),120);c0=np.where(abs(X[:,0])<.004)[0];PIN=c0[np.linalg.norm(X[c0]-nose,axis=1).argmin()];X=relax(X,160)
