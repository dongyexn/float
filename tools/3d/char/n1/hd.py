"""새 머리: 매끈한 두개골(헤어 받침) + 통통한 볼 + 작은 턱. 가운데에서 쏜 광선으로 정육면체-구 사각 격자"""
import numpy as np
from body2 import ss,smin
CH=np.array([0,.585,0.]);HS=1.05
HO=np.array([0,.99,0.])
def ell(p,c,r,n=2.):
    d=(p-np.array(c))/np.array(r);k=(np.abs(d)**n).sum(-1)**(1/n);return (k-1)*min(r)
def head_f(p):
    p=(p-CH)/HS+CH
    cr=ell(p,[0,1.030,.002],[.354,.318,.349],2.08)
    ck=ell(p,[0,.812,.046],[.315,.192,.280],2.1)
    ch=ell(p,[0,.704,.120],[.158,.096,.170],2.05)
    f=smin(smin(cr,ck,.18),ch,.13)
    return f
def nose(P):
    d=np.linalg.norm((P-np.array([0,.832,.352]))/[.026,.021,.05],axis=-1);return .016*np.exp(-d**2)
def ray(d,o=HO,f=head_f):
    lo=np.zeros(len(d));hi=np.full(len(d),.8)
    for _ in range(40):
        m=(lo+hi)/2;v=f(o+d*m[:,None]);lo=np.where(v<0,m,lo);hi=np.where(v<0,hi,m)
    return (lo+hi)/2
def cubesphere(n):
    t=np.tan(np.linspace(-1,1,n+1)*np.pi/4);V={};P=[];Q=[]
    def vid(v):
        k=tuple(np.round(v,6));
        if k not in V:V[k]=len(P);P.append(v)
        return V[k]
    for ax in range(3):
        for s in(1,-1):
            g=np.zeros((n+1,n+1),int)
            for i in range(n+1):
                for j in range(n+1):
                    v=np.zeros(3);v[ax]=s;v[(ax+1)%3]=t[i];v[(ax+2)%3]=t[j]*s;g[i,j]=vid(v)
            for i in range(n):
                for j in range(n):Q.append([g[i,j],g[i+1,j],g[i+1,j+1],g[i,j+1]])
    P=np.array(P);return P/np.linalg.norm(P,axis=1)[:,None],np.array(Q)
def head(n=22):
    d,Q=cubesphere(n);d=d*[1,1,1];P=HO+d*ray(d)[:,None];P[:,2]+=nose(P)*(d[:,2]>0);return P,Q
def ear(n=7):
    d,Q=cubesphere(n);P=d*[.029,.076,.053]
    # 바깥면을 오목하게, 귓바퀴 테만 도톰하게
    r=np.hypot(d[:,1],d[:,2]);out=d[:,0]>0;P[:,0]-=np.where(out,.020*np.clip(1-(r/.72)**2,0,1)**1.2,0);P[:,1]*=1+.10*(d[:,1]>0)*d[:,1];P[:,2]*=1-.18*np.clip(-d[:,1],0,1)
    a=np.deg2rad(-24);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);b=np.deg2rad(-12);Rz=np.array([[np.cos(b),-np.sin(b),0],[np.sin(b),np.cos(b),0],[0,0,1]]);P=P@R.T@Rz.T
    c=np.array([0,.832,.022]);x=ray(np.array([[1,(c-HO)[1]/.33,(c-HO)[2]/.33]])/np.linalg.norm([1,(c-HO)[1]/.33,(c-HO)[2]/.33]))[0]
    hit=HO+np.array([1,(c-HO)[1]/.33,(c-HO)[2]/.33])/np.linalg.norm([1,(c-HO)[1]/.33,(c-HO)[2]/.33])*x;P=P+hit+[.020,0,0]
    return np.concatenate([P,P*[-1,1,1]]),np.concatenate([Q,(Q+len(P))[:,::-1]])
