import pickle,numpy as np,nb,sys
from prev import *
import prev
C=pickle.load(open('C.pkl','rb'));B=pickle.load(open('B.pkl','rb'))
for nm,x in(('tee',C['tee']),('body',dict(P=B['X'],Q=B['Q'],A=B['A']))):
    P=x['P'];Q=np.asarray(x['Q']);E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);J,W=nb.pack4(x['A'])
    l0=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)
    for a in(.8,1.5):
        q,t=pose_mats(dict(upper_armL=Z(a),upper_armR=Z(-a)),0);V=skin(P,P,J,W,q,t)[0];l=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1);k=np.argsort(-l)[:7]
        for i in k:
            print(nm,a,'len',l[i].round(4),'rest',l0[i].round(4),[(P[v].round(3).tolist(),[(nb.BN[J[v,m]],W[v,m].round(2)) for m in range(4) if W[v,m]>.02]) for v in E[i]] if i==k[0] else '')
