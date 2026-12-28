from load import vn
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
z=np.load('head_final.npz');X0,Q,T,mi=z['X'],z['Q'],z['T'],z['mi'];N=len(X0);M=np.array([-1,1,1.])
ed=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),axis=1),axis=0);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
nose=np.array([0,.75097656,.50628662]);n0=vn(X0,T)
def L_(X):
    d=1/np.maximum(np.linalg.norm(X[ed[:,0]]-X[ed[:,1]],axis=1),1e-4);A=sp.coo_matrix((np.r_[d,d],(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();s=np.asarray(A.sum(1)).ravel();h=1/(s/4);h/=np.median(h);return sp.diags(1/h**.5)@(sp.diags(1/s)@A-sp.eye(N))
x,y,zz=X0.T;d=np.linalg.norm(X0-nose,axis=1);face=ss(.10,.45,n0[:,2])*ss(1.18,1.0,y)*ss(.10,.22,zz)     # 푸는 자리: 얼굴 앞면
import sys
def solve(lo,mid,ns=.075):
    lam=lo+(1-face)*1.;lam=lam+.6*np.exp(-(d/ns)**2)                                                  # 코는 그대로
    lam=lam+mid*np.exp(-(x/.012)**2)*face                                                                 # 가운데 옆선
    L=L_(X0);A=(sp.diags(lam)+L.T@L).tocsc();sv=sl.factorized(A);Y=np.stack([sv(lam*X0[:,c]) for c in range(3)],1)
    Y=X0+((Y-X0)*n0).sum(1)[:,None]*n0;return (Y+Y[mi]*M)/2
for nm,a in(('h1',(.0025,.05)),('h2',(.0006,.03)),('h3',(.0002,.02))):
    Y=solve(*a);v=((Y-X0)*n0).sum(1);c=np.where((abs(x)<1e-6)&(zz>.25)&(y>.60)&(y<1.0))[0];c=c[np.argsort(y[c])];print(nm,'최대 밖 %.4f 안 %.4f'%(v.max(),v.min()),'옆선 z 변화',[(round(y[k],2),round(Y[k,2]-X0[k,2],4)) for k in c[::4]],'코끝',(Y[d.argmin()]-X0[d.argmin()]).round(4));np.savez(nm+'.npz',p=Y,n=vn(Y,T),i=T,e=ed)
# 볼→입 경계를 둥글게: 넓은 폭으로 번지게(코와 가운데 옆선은 거의 그대로)
def round_(X,s,cen,ns,it=1):
    A=sp.coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();le=np.linalg.norm(X[ed[:,0]]-X[ed[:,1]],axis=1);w=1/np.maximum(le,1e-3);area=np.zeros(N);np.add.at(area,ed[:,0],le**2);np.add.at(area,ed[:,1],le**2);area/=4
    W=sp.coo_matrix((np.r_[w,w]*0+np.r_[le/le,le/le],(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(N,N)).tocsr();Lp=W-sp.diags(np.asarray(W.sum(1)).ravel());Mi=sp.diags(1/area)
    n=vn(X,T);reg=ss(.05,.40,n[:,2])*ss(.60,.66,X[:,1])*ss(.98,.88,X[:,1])*(1-np.exp(-(d/ns)**2))*(1-(1-cen)*np.exp(-(x/.03)**2))
    B=Mi@Lp;S_=sp.eye(N)-s*s/2*sp.diags(reg)@B;sv=sl.splu(S_.tocsc());Y=X
    for _ in range(it):Y=np.stack([sv.solve(Y[:,c]) for c in range(3)],1)
    Y=X+((Y-X)*n).sum(1)[:,None]*n;return (Y+Y[mi]*M)/2
H=solve(.0025,.05)
for nm,a in(('k1',(.022,.35,.055)),('k2',(.034,.35,.060)),('k3',(.046,.5,.065))):
    Y=round_(H,*a);Y=Y+(0);L=L_(Y);v=((Y-X0)*n0).sum(1);print(nm,'밖 %.4f 안 %.4f'%(v.max(),v.min()),'코끝',(Y[d.argmin()]-X0[d.argmin()]).round(4));np.savez(nm+'.npz',p=Y,n=vn(Y,T),i=T,e=ed)
