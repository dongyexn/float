import numpy as np
from scipy.spatial import cKDTree
def subdiv(tr,lim=.012):
    out=[];own=[];o=np.arange(len(tr));t=tr
    while len(t):
        e=np.stack([np.linalg.norm(t[:,(i+1)%3]-t[:,i],axis=1) for i in range(3)],1);b=e.max(1)>lim;out.append(t[~b]);own.append(o[~b]);t=t[b];o=o[b]
        if not len(t):break
        i=e[b].argmax(1);r=np.arange(len(t));a,c,d=t[r,i],t[r,(i+1)%3],t[r,(i+2)%3];mm=(a+c)/2;t=np.r_[np.stack([a,mm,d],1),np.stack([mm,c,d],1)];o=np.r_[o,o]
    return np.concatenate(out),np.concatenate(own)
def cpt(p,a,b,c):
    ab,ac,ap=b-a,c-a,p-a;d1=(ab*ap).sum(-1);d2=(ac*ap).sum(-1);bp=p-b;d3=(ab*bp).sum(-1);d4=(ac*bp).sum(-1);cp=p-c;d5=(ab*cp).sum(-1);d6=(ac*cp).sum(-1);va=d3*d6-d5*d4;vb=d5*d2-d1*d6;vc=d1*d4-d3*d2;s=va+vb+vc;s=np.where(abs(s)<1e-30,1e-30,s);v=vb/s;w=vc/s;R=a+v[...,None]*ab+w[...,None]*ac;ins=(v>=0)&(w>=0)&(v+w<=1);best=np.where(ins,((R-p)**2).sum(-1),9.)
    for x,y in((a,b),(b,c),(c,a)):
        e=y-x;t=np.clip(((p-x)*e).sum(-1)/np.maximum((e*e).sum(-1),1e-20),0,1);r=x+t[...,None]*e;d=((r-p)**2).sum(-1);u=d<best;best=np.where(u,d,best);R=np.where(u[...,None],r,R)
    return R,best
class Surf:
    def __init__(s,P,T,lim=.012):s.t,s.o=subdiv(P[T],lim);s.k=cKDTree(s.t.mean(1))
    def proj(s,x,own=False):
        _,k=s.k.query(x,k=14);t=s.t[k];R,d=cpt(x[:,None],t[:,:,0],t[:,:,1],t[:,:,2]);j=d.argmin(1);r=np.arange(len(x));return (R[r,j],s.o[k[r,j]]) if own else R[r,j]
