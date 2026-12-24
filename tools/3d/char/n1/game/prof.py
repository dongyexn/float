import json,numpy as np
O=json.load(open('/tmp/prof.json'))
import trimesh
def pr(g,xs,ys,sg=1):
    m=trimesh.Trimesh(np.array(g['p']).reshape(-1,3),np.array(g['i']).reshape(-1,3),process=False);r=[]
    for y in ys:
        L=[]
        for x in xs:
            h,_,_=m.ray.intersects_location([[x,y,.094+sg*.5]],[[0,0,-sg]],multiple_hits=True);L.append(sg*(h[:,2]-.094).__mul__(1).max() if 0 else (max(sg*(h[:,2]-.094)) if len(h) else np.nan))
        r.append(L)
    return np.array(r)
import sys
ys=np.arange(.36,.10,-.02);xs=(0,.012,.03,.06,.09)
M=trimesh.Trimesh(np.array(O['body']['b']['p']).reshape(-1,3),np.array(O['body']['b']['i']).reshape(-1,3),process=False)
print('몸 앞');print(np.c_[ys,pr(O['body']['b'],xs,ys)].round(3));print('몸 뒤');print(np.c_[ys,pr(O['body']['b'],xs,ys,-1)].round(3))
for k in O:
    if any(t in k for t in sys.argv[1:]):print(k,'옛');print(np.c_[ys-.03,pr(O[k]['a'],np.array(xs)*1.4,ys-.03)].round(3));print(k,'새');print(np.c_[ys,pr(O[k]['b'],xs,ys)].round(3))
