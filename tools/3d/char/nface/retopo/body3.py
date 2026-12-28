from load import vn
import numpy as np,json,base64
from collections import Counter
from scipy.spatial import cKDTree
import scipy.sparse as sp,scipy.sparse.linalg as sl
z=np.load('body0.npz');V,T=z['p'],z['i'];N=len(V);M=np.array([-1,1,1.])
d,mi=cKDTree(V*M).query(V);assert (mi[mi]==np.arange(N)).all();print('짝',d.max())
# 사각형 짝: 번호가 이어진 두 삼각형
Q=[]
for a,b in zip(T[::2],T[1::2]):
    s=set(a)&set(b)
    assert len(s)==2,(a,b);o=[x for x in a if x not in s][0];p=[x for x in b if x not in s][0];i=list(a).index(o);Q.append([o,a[(i+1)%3],p,a[(i+2)%3]])
Q=np.array(Q);ed=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),axis=1),axis=0)
c=Counter(tuple(sorted(e)) for q in Q for e in((q[0],q[1]),(q[1],q[2]),(q[2],q[3]),(q[3],q[0])));bd=np.unique([x for e,k in c.items() if k==1 for x in e]);print('사각형',len(Q),'열린 끝 점',len(bd))
val=np.bincount(ed.ravel());print('차수',Counter(val))
le=np.linalg.norm(V[ed[:,0]]-V[ed[:,1]],axis=1);print('모서리 길이',np.percentile(le,[1,10,50,90,99]).round(4))
def asp(X):
    q=X[Q];a=np.linalg.norm(q[:,1]-q[:,0],axis=1)+np.linalg.norm(q[:,2]-q[:,3],axis=1);b=np.linalg.norm(q[:,2]-q[:,1],axis=1)+np.linalg.norm(q[:,3]-q[:,0],axis=1);r=np.maximum(a/b,b/a);return np.percentile(r,[50,90,99]).round(2)
print('칸 가로세로비',asp(V))
import retopo_core as C
S=C.Surf(V,T)
A=sp.coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();deg=np.asarray(A.sum(1)).ravel()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
fz=np.ones(N);fz*=ss(.012,.05,V[:,1]);hop=np.zeros(N);hop[bd]=1
for _ in range(4):hop=np.maximum(hop,(A@hop>0)*(hop.max()*0+1)*0+hop)
db=np.linalg.norm(V[:,None,:][:, 0]-V[bd][cKDTree(V[bd]).query(V)[1]],axis=1);fz*=ss(.0,.03,db)
X=V.copy()
for k in range(80):
    w=np.linalg.norm(X[ed[:,0]]-X[ed[:,1]],axis=1)**.8;W=sp.coo_matrix((np.r_[w,w],(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();s=np.asarray(W.sum(1)).ravel()
    X=S.proj(X+(.5*fz)[:,None]*((W@X)/s[:,None]-X));X=(X+X[mi]*M)/2
print('고른 뒤',asp(X))
q0=X[T[:,0]][:,0]
Tr=[]
for q in Q:
    m=X[q,0].mean()
    if m>=-1e-9:Tr+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
Tr=np.array(Tr);Tr=np.r_[Tr,mi[Tr][:,::-1]];print('삼각형',len(Tr),len(T))
E_=1/np.maximum(np.linalg.norm(X[ed[:,0]]-X[ed[:,1]],axis=1),1e-4);W=sp.coo_matrix((np.r_[E_,E_],(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();L=sp.diags(fz)@(sp.diags(1/np.asarray(W.sum(1)).ravel())@W-sp.eye(N))
nn=vn(X,Tr);nn=(nn+nn[mi]*M)/2;nn/=np.linalg.norm(nn,axis=1)[:,None]
def K(l):
    sv=sl.factorized((sp.eye(N)*l+L.T@L).tocsc());return lambda r:np.stack([sv(l*r[:,c]) for c in range(3)],1)
f1=K(.05);Y=f1(X)
for _ in range(5):Y=Y+f1(X-Y)
Y=X+((Y-X)*nn).sum(1)[:,None]*nn*fz[:,None];Y=(Y+Y[mi]*M)/2
v=np.linalg.norm(S.proj(Y)-Y,axis=1);i=v.argsort()[::-1][:5];print('겉면 차이 최대 %.5f 99%% %.5f 평균 %.6f'%(v.max(),np.percentile(v,99),v.mean()),Y[i].round(3).tolist())
print('좌우',abs(Y-Y[mi]*M).max());np.savez('body_final.npz',X=Y,Q=Q,T=Tr,ed=ed);np.savez('bv.npz',p=Y,n=vn(Y,Tr),i=Tr,e=ed);np.savez('body0.npz',p=V,n=vn(V,T),i=T,e=ed)
