import json,numpy as np
O=json.load(open('/tmp/prof.json'));ys=np.arange(.33,.05,-.02)
def w(g):
    P=np.array(g['p']).reshape(-1,3);r=[]
    for y in ys:
        q=P[abs(P[:,1]-y)<.012];q=q[abs(q[:,0])<.16];r.append((q[:,0].max(),q[:,2].max()-.094,.094-q[:,2].min()) if len(q) else (np.nan,)*3)
    return np.array(r).round(3)
import sys
for k in O:
    if k.startswith('반바지') and '|2' in k:print(k);print(np.c_[ys.round(2),w(O[k]['b'])].T)
