"""팔 든 모양을 자세마다 먼저 빚고(같은 치수의 겉면을 그 자세로), 몸 격자가 거기에 가장 가깝게 붙도록 가중치를 푼다"""
import numpy as np
import nb,prev
from nb import *
T_,Z_=prev.T,prev.Z
PO=[('side.4',Z_(.4),1),('side.8',Z_(.8),1.3),('side1.1',Z_(1.1),1.6),('side1.5',Z_(1.5),2.),('fwd.6',T_(-.6),1),('fwd1.2',T_(-1.2),1.2),('back.8',T_(.8),.8),('diag',Z_(.8,-.8),1),('in',Z_(-.25,-1),.8)]
def field(Q,Tt):
    i=IX['upper_armL'];mv=lambda p,i:prev.rot(Q[i],np.asarray(p,float))+Tt[i];J=mv(AX0,i);H=mv(HC,i);Y=mv([.1115,.5125,0],IX['shoulderL']);pass
    def f(p):
        q=p.copy();q[...,0]=np.abs(q[...,0]);t=torso(q);a=smin(smin(t,rcone(q,[.028,.532,-.002],Y,.034,.0435),.034),rcone(q,J,H,.0445,RW),.044);return a
    return Field(f,(-.05,.24,-.26),(.42,.74,.32),.0032,.0048)
def solve(B,it=30):
    X,A,E,S=B['X'],B['A'].copy(),B['E'],B['S'];n=len(X);y=X[:,1]
    cand=[IX[k] for k in('spine','chest','shoulderL','upper_armL','pitL','delL')];hand=np.zeros(n,bool);hand[B['HND']]=1
    L=B['L'];far=np.zeros(n,bool)
    for k,r in enumerate(B['rows']):
        if k>=len(L)-2:far[r]=1
    leg=A[:,13:19].sum(1)>1e-3
    act=(y>.300)&~hand&~far&~leg&(A[:,3]+A[:,4]<.5)&(X[:,0]>.02);print('active',act.sum())
    deg=np.zeros(n);np.add.at(deg,E[:,0],1);np.add.at(deg,E[:,1],1)
    def lap(V):
        s=np.zeros_like(V);np.add.at(s,E[:,0],V[E[:,1]]);np.add.at(s,E[:,1],V[E[:,0]]);return s/deg.reshape(-1,*[1]*(V.ndim-1))
    def sk(A,qt):J,W=pack4(A);return prev.skin(X,np.zeros_like(X)+[0,1,0],J,W,*qt)[0]
    P=[]
    for nm,q,w in PO:
        s=q*np.array([1,1,-1,-1]);qt=prev.pose_mats(dict(upper_armL=q,upper_armR=s),0);P.append((nm,qt,w,field(*qt)))
    A0=A.copy();ar=np.zeros(n,bool);ar[np.unique(np.concatenate(B['rows'][1:]))]=1;tq=act&~ar&(y<.44)&(A[:,IX['upper_armL']]<.5);mv_=[IX[k] for k in('pitL','delL','upper_armL','shoulderL')];ex=A0[:,mv_].sum(1)*tq;cs_=A0[:,1]+A0[:,2]+1e-9;f1=A0[:,1]/cs_;A0[np.ix_(tq,mv_)]=0;A0[:,1]+=ex*f1;A0[:,2]+=ex*(1-f1)   # 옆구리는 몸통만 따른다
    lb=lap(X)-X   # 쉬는 자세의 결(칸 간격)
    e0=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)
    def target(V,F):
        V=V.copy();ref=V.copy()
        for k in range(26):
            d=lap(V)-V;d[~act]=0;g=F.grad(V);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9
            d-=(d*g).sum(1)[:,None]*g;V=V+.45*d;Y=F.proj(V,2);V=np.where(act[:,None],Y,V);V[S,0]=0
        return V
    for t in range(it):
        r_=[];Js=[]
        for nm,qt,w,F in P:
            V=sk(A,qt);G=target(V,F);g=F.grad(G);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;pj=lambda U:np.concatenate([U*.34,(U*g).sum(1)[:,None]*2.2],1)*w
            if t==it-1:
                e=F(V)*1000;print('\n',nm,'속/밖 mm',e[act].min().round(1),e[act].max().round(1),'윗줄',[float(np.round(e[q_[np.argmax(X[q_]@UPV)]],1)) for q_ in map(np.array,B['rows'][:14])],'밑줄',[float(np.round(e[q_[np.argmin(X[q_]@UPV)]],1)) for q_ in map(np.array,B['rows'][:14])],end='')
            r_.append(pj(G-V));D=[]
            for c in cand:
                h=.06;A1=A*(1-h);A1[:,c]+=h;D.append(pj((sk(A1,qt)-V)/h))
            Js.append(np.stack(D,-1))
        R=np.concatenate(r_,1);Jm=np.concatenate(Js,1)   # n×3P, n×3P×6
        JT=np.einsum('npi,npj->nij',Jm,Jm)+np.eye(len(cand))*4e-4;b=np.einsum('npi,np->ni',Jm,R);dw=np.linalg.solve(JT,b[...,None])[...,0]
        er=np.sqrt((R[act]**2).sum(1).mean()/len(P));print(t,'rms mm',round(er*1000,2),end=' ')
        dw*=.6;dw[~act]=0;m=np.abs(dw).max(1);dw*=np.minimum(1,.25/np.maximum(m,1e-9))[:,None]
        A2=A*(1-dw.sum(1))[:,None];A2[:,cand]+=dw;A2=np.maximum(A2,0);A2/=A2.sum(1)[:,None]
        for _ in range(1):
            Am=lap(A2);k=.16 if t<it-10 else .09;A2=np.where(act[:,None],A2*(1-k)+Am*k,A2)
        bl=np.where(ar,1,ss(.350,.415,y))[:,None];A2=A2*bl+A0*(1-bl);A2=np.where(act[:,None],A2,A0);J,W=pack4(A2);A=np.zeros_like(A2);np.put_along_axis(A,J,W,1)
    print();return A
