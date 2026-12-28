from c5 import *
BK=[66,68,70,72,76,78,80,82,84]
def pad37(m):# 가일컷: 앞머리 속 받침이 뒤 가닥 위로 솟지 않게
    m=dict(m,P=m['P'].copy());v=np.nonzero(m['K']==37)[0];Q=m['P'][v]-C;r=np.linalg.norm(Q,axis=1);d=Q/r[:,None];a,e=azel(d);A=np.abs(a)
    b=rad(m,BK,d);bv=np.nonzero(np.isin(m['K'],BK))[0];Db=m['P'][bv]-C;rb=np.linalg.norm(Db,axis=1);ds,ix=cKDTree(un(Db)).query(d,k=6);b=np.where(b>0,b,rb[ix].min(1))
    g=ss(82.,98.,A);n=np.minimum(r,b-.009);n=r+(n-r)*g;m['P'][v]=C+d*np.maximum(n,np.minimum(r,skin(d)+.0004))[:,None];print('37 내림',(r-n>1e-4).sum(),(r-n).max());return m
