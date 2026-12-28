"""새 모델 기준 보정: 새 머리의 실제 면 방향을 겉면을 따라 번지게 한다(자리마다 번지는 폭이 다름). 옛 면 방향은 쓰지 않는다."""
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
from load import vn
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));M=np.array([-1,1,1.])
def cot(X,T):
    N=len(X);I=[];J=[];V=[];A=np.zeros(N)
    for i in range(3):
        a,b,c=T[:,i],T[:,(i+1)%3],T[:,(i+2)%3];u,v=X[b]-X[a],X[c]-X[a];cr=np.linalg.norm(np.cross(u,v),axis=1);w=np.clip((u*v).sum(1)/np.maximum(cr,1e-12),.02,8)/2;I+=[b,c];J+=[c,b];V+=[w,w];np.add.at(A,a,cr/6)
    return sp.coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(N,N)).tocsr(),A
def spread(X,T,n,r):
    W,A=cot(X,T);W=W.tocoo();w=W.data*r[W.row]*r[W.col]/2;K=sp.coo_matrix((w,(W.row,W.col)),shape=W.shape).tocsr();K=sp.diags(np.asarray(K.sum(1)).ravel())-K
    sv=sl.factorized((sp.diags(A)+K/2).tocsc())
    for _ in range(2):n=np.stack([sv(A*n[:,c]) for c in range(3)],1)
    return n/np.linalg.norm(n,axis=1)[:,None]
NOSE=np.array([0,.75097656,.50628662])
def head(X,T,mi,wide=.10,nose=.018,keep=1.):
    n=vn(X,T);x,y,z=X.T
    f=ss(-.05,.45,n[:,2])*ss(1.25,1.0,y)*ss(.05,.22,z)          # 얼굴 앞면
    f=np.maximum(f,.95*ss(1.0,.80,y)*ss(-.22,.05,z)*ss(-.985,-.80,n[:,1]))   # 턱 옆·아래 가장자리까지 이어 번지게
    d=np.linalg.norm((X-NOSE)*[1,1.1,1],axis=1);k=ss(.035,.13,d) # 코 둘레는 좁게
    r=.006+f*(nose+(wide-nose)*k);o=spread(X,T,n,r);o=(o+o[mi]*M)/2;return o/np.linalg.norm(o,axis=1)[:,None],n
if __name__=='__main__':
    h=np.load('head_final.npz');X=np.load('k2.npz')['p'];T,mi=h['T'],h['mi'];e=np.load('k2.npz')['e'];F=['k2.npz']
    for nm,a in(('n1',(.05,.014)),('n2',(.09,.020)),('n3',(.14,.026))):
        o,n=head(X,T,mi,*a);g=np.degrees(np.arccos(np.clip((o*n).sum(1),-1,1)));print(nm,'비튼 각도 평균 %.1f 90%% %.1f 최대 %.1f'%(g.mean(),np.percentile(g,90),g.max()));np.savez(nm+'.npz',p=X,n=o,i=T,e=e);F.append(nm+'.npz')
    import shot,asyncio
    C=[dict(p=[.0,.85,3],t=[0,.9,0]),dict(p=[1.9,.95,2.3],t=[0,.9,0]),dict(p=[.9,.75,2.2],t=[0,.74,.35],f=12),dict(p=[-.9,.75,2.2],t=[0,.74,.35],f=12),dict(p=[3,.8,.2],t=[0,.80,.30],f=10)]
    asyncio.run(shot.main('n.png',F,C,(('skin',0),('zebra',0))))
