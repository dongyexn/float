"""팔을 들었을 때의 매끈한 목표 표면(변형 뒤 곡률 최소)을 계산해 보조 뼈(겨드랑이 pit·어깨 위 del) 가중치를 맞춘다"""
import numpy as np,pickle,scipy.sparse as sp,scipy.sparse.linalg as sl
import body2 as b2
from prev import pose_mats,skin,Z,T,rot,AD0
def lap(n,E):
    r=np.r_[E[:,0],E[:,1]];c=np.r_[E[:,1],E[:,0]];A=sp.csr_matrix((np.ones(len(r)),(r,c)),(n,n));d=np.asarray(A.sum(1)).ravel();return sp.eye(n)-sp.diags(1/np.maximum(d,1))@A
def defo(X,A,pose):
    J,W=b2.pack4(A);Q,Tt=pose_mats(pose,0);return skin(X,np.zeros_like(X)+[0,1,0],J,W,Q,Tt)[0]
def fields(B,A,lam=60.):
    X=B['X'];n=len(X);E=B['E'];Lp=lap(n,E);H=(Lp.T@Lp).tocsc()
    rk=np.full(n,-9.);
    for k,r in enumerate(B['rows']):rk[r]=k
    L=B['L'];NF=b2.NFAN
    # 풀어 주는 곳: 팔 고리 1~끝 부채+2, 몸통은 구멍 둘레에서 멀어질수록 붙잡는다
    from scipy.spatial import cKDTree
    d=cKDTree(X[B['rows'][0]]).query(X)[0];hold=np.where(rk>=0,b2.ss(NF-1.,NF+3.,rk),b2.ss(.0,.045,d));hold[B['HND']]=1
    out={}
    for a in(.5,.9,1.3):
        P=defo(X,A,dict(upper_armL=Z(a)));P0=X
        # 쉬는 자세의 곡률은 남긴다: (변형 − 회전만 섞은 쉬는 자세) 대신 변형 뒤 고르기에서 쉬는 자세 고르기로 줄어드는 몫을 뺀다
        Wt=sp.diags(1e-3+hold**2*50);S=sl.splu((Wt+lam*H).tocsc());sm=lambda V:np.stack([S.solve(Wt@V[:,i]) for i in range(3)],1)
        out[a]=(P,sm(P)-P,sm(P0)-P0)
    return out,rk,hold
if __name__=='__main__':
    B=pickle.load(open('B.pkl','rb'));A=B['A'].copy();A[:,2]+=A[:,23];A[:,23]=0
    o,rk,h=fields(B,A)
    for a,(P,D,D0) in o.items():
        print(a)
        for k in range(0,b2.NFAN+3):
            r=np.array(B['rows'][k]);y=P[r];t=r[np.argmax(B['X'][r]@np.array([.78,.625,0]))];u=r[np.argmin(B['X'][r]@np.array([.78,.625,0]))]
            print(k,'top P',P[t].round(3),'D',(D[t]*1000).round(1),'rest',(D0[t]*1000).round(1),'| bot P',P[u].round(3),'D',(D[u]*1000).round(1),'rest',(D0[u]*1000).round(1))
