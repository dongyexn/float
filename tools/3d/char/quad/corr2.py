import numpy as np,pickle
import body2 as b2
from prev import Z
from corr import defo
UPV=np.array([.7806,.625,0])
def herm(p0,m0,p1,m1,t):
    t=t[:,None];return (2*t**3-3*t**2+1)*p0+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*p1+(t**3-t**2)*m1
def need(B,A,a,K1=12,show=False):
    X=B['X'];P=defo(X,A,dict(upper_armL=Z(a)));R=[];sc=[]
    for k in range(K1+1):
        r=np.array(B['rows'][k]);s=X[r]@UPV;t=r[np.argmax(s)];u=r[np.argmin(s)];R.append((t,u))
    ang=np.arctan2(-.7806,.625)+a;ad=np.array([np.cos(ang),np.sin(ang),0]);o=[]
    for e,(m0,i0) in enumerate([(None,0),(np.array([.12,1.,0]),0)]):
        q=np.array([P[x[e]] for x in R]);
        if e==0:m0=np.array([1.,-.32,0])
        m0=m0/np.linalg.norm(m0);d=np.linalg.norm(q[K1]-q[0]);
        H=herm(q[0],m0*d*(1.1 if e==0 else 1.0),q[K1],ad*d*1.0,np.linspace(0,1,200))
        D=[]
        for k in range(K1+1):   # 가장 가까운 목표점까지(법선 쪽만)
            j=np.argmin(((H-q[k])**2).sum(1));D.append(H[j]-q[k])
        o.append((q,np.array(D)))
    return R,o,P
if __name__=='__main__':
    B=pickle.load(open('B.pkl','rb'));A=B['A'].copy();A[:,2]+=A[:,23];A[:,23]=0
    for a in(.5,.9,1.3):
        R,o,P=need(B,A,a);print(a)
        for k in range(12):print(k,(o[0][0][k]*1000).round(0)[:2],(o[0][1][k]*1000).round(1)[:2],'|',(o[1][0][k]*1000).round(0)[:2],(o[1][1][k]*1000).round(1)[:2])
