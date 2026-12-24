"""겨드랑이 다듬기: 팔을 든 자세에서 면을 고르게 펴고, 그 자리와 면 방향을 쉬는 자세로 되돌려 저장한다(쉬는 자세에선 접혀 안 보이는 곳)"""
import numpy as np,nb,prev,solve
from nb import *
PS=[('a',prev.Z(.75),.6),('b',prev.Z(1.1),1.),('c',prev.Z(1.5),1.),('d',prev.Z(.95,-.45),.5)]
_P=None;LM=.0085   # 쉬는 자세에서 틈이 벌어지지 않을 만큼만 옮긴다
def poses():
    global _P
    if _P is None:
        _P=[]
        for n,q,w in PS:qt=prev.pose_mats(dict(upper_armL=q,upper_armR=q*np.array([1,1,-1,-1])),0);_P.append((qt,w,solve.field(*qt)))
    return _P
def dq(A,qt):
    J,W=pack4(A);Q,Tt=qt;q=Q[J];t=Tt[J];sg=np.sign((q*q[:,:1]).sum(-1,keepdims=True));sg[sg==0]=1;q=q*sg;d=.5*prev.qm(np.concatenate([np.zeros(t.shape[:-1]+(1,)),t],-1),q);w=W[:,:,None];r=(q*w).sum(1);du=(d*w).sum(1);l=np.linalg.norm(r,axis=1,keepdims=True);r/=l;du/=l
    return r,2*(r[:,:1]*du[:,1:]-du[:,:1]*r[:,1:]+np.cross(r[:,1:],du[:,1:]))
def quadn(P,Q):
    n=np.zeros_like(P);t=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]])
    for k in range(4):np.add.at(n,Q[:,k],t)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def mask(P,sc=1.):
    d=np.sqrt((((P-O_)/(np.array([.060,.050,.062])*sc))**2).sum(1));return np.clip(ss(1.45,.60,d),0,1)
def fix(P,Q,A,S,e=0.,nl=0,hem=None,it=40):
    """e: 살에서 띄울 거리, nl: 맨 끝 nl개는 소매 안단(24개씩 3줄), hem: 소매 끝 고리"""
    P=np.asarray(P,float);Q=np.asarray(Q);n=len(P);base=n-nl;m=mask(P);m[S]=0;act=m>1e-3;act[base:]=False;E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);E=E[(E<base).all(1)]
    deg=np.zeros(n);np.add.at(deg,E[:,0],1);np.add.at(deg,E[:,1],1);deg=np.maximum(deg,1)
    fr=np.zeros(n,bool)
    if hem is not None:fr[hem]=True
    PN=np.zeros_like(P);NN=np.zeros_like(P);wt=0;N0=quadn(P,Q);out=[]
    for qt,w,F in poses():
        r,t=dq(A,qt);V=prev.rot(r,P)+t;V0=V.copy();nu=lambda v:v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
        for k in range(it):
            L=np.zeros_like(V);np.add.at(L,E[:,0],V[E[:,1]]);np.add.at(L,E[:,1],V[E[:,0]]);d=L/deg[:,None]-V
            if hem is not None:   # 끝단은 단 방향으로만 고르게
                h=np.array(hem);d[h]=(V[np.roll(h,1)]+V[np.roll(h,-1)])/2-V[h]
            g=nu(F.grad(V));d-=(d*g).sum(1)[:,None]*g*.75;V[act]+=(.5*m[:,None]*d)[act]
            f=F(V)+e;V[act]+=(np.clip(f,-.004,.004)[:,None]*-1*-g*m[:,None]*.6)[act]*-1
        if nl:   # 안단은 끝단에서 다시 만든다
            h=np.array(hem);c=V[h].mean(0);ax_=np.cross(V[h[6]]-V[h[18]],V[h[0]]-V[h[12]]);ax_/=np.linalg.norm(ax_);ax_*=np.sign(ax_[0]);iv=c-V[h];iv-=ax_*(iv@ax_)[:,None];iv=nu(iv)
            for j,(a,b) in enumerate(((.0022,-.0016),(.0050,-.0004),(.0062,.0045))):V[base+j*24:base+(j+1)*24]=V[h]+iv*a-ax_*b
        N=quadn(V,Q)+np.array([.06,.36,0]);N/=np.linalg.norm(N,axis=1)[:,None]   # 겨드랑이 밑면이 새까맣게 뭉치지 않게 면 방향을 조금 위로 연다
        ri=r*np.array([1,-1,-1,-1]);PN+=w*prev.rot(ri,V-t);NN+=w*prev.rot(ri,N);wt+=w;out.append(V)
    PN/=wt;dv=PN-P;dl=np.linalg.norm(dv,axis=1)[:,None]+1e-9;PN=P+dv/dl*LM*np.tanh(dl/LM);m2=m.copy();mm=np.zeros(n)
    if nl:mh=m[np.array(hem)];m2[base:]=np.tile(mh,3)
    P2=P*(1-m2[:,None])+PN*m2[:,None];N1=quadn(P2,Q);NN/=np.linalg.norm(NN,axis=1)[:,None]+1e-9;NB=N1*(1-m2[:,None])+NN*m2[:,None];NB/=np.linalg.norm(NB,axis=1)[:,None]+1e-9
    mv=np.linalg.norm(P2-P,axis=1);print('pit: act',act.sum(),'옮김 mm 최대',(mv.max()*1000).round(1),'평균',(mv[act].mean()*1000).round(1));return P2,NB,m2
