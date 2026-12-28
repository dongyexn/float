import json,base64,numpy as np
from collections import Counter,defaultdict
f=lambda s,t:np.frombuffer(base64.b64decode(s),t)
q=json.load(open('/tmp/w/r0/n609.json'));h=q['head']
P=f(h['p'],'<i2').reshape(-1,3)/16384;N=f(h['n'],'<i2').reshape(-1,3)/16384;I=f(h['i'],'<u2').reshape(-1,3).astype(int);NE=2*32*72;NBH=len(P)-NE
J=f(h['j'],'u1').reshape(-1,4);W=f(h['w'],'u1').reshape(-1,4)
def weld(P,I,tol=2e-5):
    k=np.round(P/tol).astype(np.int64);u,ix,iv=np.unique(k,axis=0,return_index=True,return_inverse=True);return P[ix],iv.ravel()[I],iv.ravel(),ix
def vn(P,F):
    a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]];n=np.zeros_like(P)
    for i in range(3):
        p,q,r=P[F[:,i]],P[F[:,(i+1)%3]],P[F[:,(i+2)%3]];u,v=q-p,r-p;c=np.cross(u,v);s=np.linalg.norm(c,axis=1);an=np.arctan2(s,(u*v).sum(1));np.add.at(n,F[:,i],c/(s[:,None]+1e-15)*an[:,None])
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-15)
