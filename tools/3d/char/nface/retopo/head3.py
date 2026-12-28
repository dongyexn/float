import sys;sys.argv=['x','32']
from retopo import *
M=np.array([-1,1,1.])
def ps(x):return (proj(x)+proj(x*M)*M)/2      # 좌우 평균한 겉면
kt=cKDTree(X*M);_,mi=kt.query(X);assert (mi[mi]==np.arange(N)).all()
sy=lambda X:(X+X[mi]*M)/2
X=ps(sy(X));X=sy(X);assert mi[PIN]==PIN;X[PIN]=nose
def trs(Q,X):# 대각선도 좌우 거울
    T=[]
    for q in Q:
        if X[q,0].mean()>=0:T+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    T=np.array(T);R=mi[T][:,::-1];return np.r_[T,R]
Tr=trs(Q2,X);assert len(Tr)==2*len(Q2)
L=lap(X);nn=vn(X,Tr);d=np.linalg.norm(X-nose,axis=1)
def K(lam):
    sv=sl.factorized((sp.diags(lam)+L.T@L).tocsc());return lambda r:np.stack([sv(lam*r[:,c]) for c in range(3)],1)
f1=K(.25-.20*np.exp(-(d/.16)**2));Y=f1(X)
for _ in range(7):Y=Y+f1(X-Y)
f2=K(np.full(N,.03)+.45*np.exp(-(d/.03)**2))
prof=lambda Z:np.interp(np.linspace(.70,.80,41),Z[:,1],Z[:,2])
c=np.where((abs(X[:,0])<1e-6)&(X[:,2]>.3)&(X[:,1]>.62)&(X[:,1]<.95))[0];c=c[np.argsort(X[c,1])]
yy=np.linspace(.70,.80,201);ref=ps(np.c_[np.zeros(201),yy,np.full(201,.52)])
def report(Y,t):
    v=np.linalg.norm(ps(Y)-Y,axis=1);zz=np.interp(yy,Y[c,1],Y[c,2]);pr=Pw[S].reshape(-1,3);pr=pr[(abs(pr[:,0])<.004)&(pr[:,2]>.4)];print(t,'최대 %.5f 평균 %.6f'%(v.max(),v.mean()),'코끝 z %.5f (전 %.5f)'%(Y[:,2].max(),nose[2]),'코끝 y %.4f (전 %.4f)'%(Y[Y[:,2].argmax(),1],nose[1]))
report(Y,'8회')
for k in range(24):
    Y=Y+f2(X-Y)
    if k in(3,11,23):report(sy(X+((Y-X)*nn).sum(1)[:,None]*nn),k+9)
Y=sy(X+((Y-X)*nn).sum(1)[:,None]*nn);np.savez('head_final.npz',X=Y,Q=Q2,T=Tr,mi=mi);print('좌우 차이',abs(Y-Y[mi]*M).max())
np.savez('hv.npz',p=Y,n=vn(Y,Tr),i=Tr,e=ed)
