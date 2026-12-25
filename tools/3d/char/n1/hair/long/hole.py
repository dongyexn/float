# 구멍 검사: 여러 방향에서 쏴서 겉면의 뒷면이 먼저 보이는 점의 비율(다발별)
import numpy as np,sys
from embreex.mesh_construction import TriangleMesh
from embreex import rtcore_scene as rs
from collections import Counter
z=np.load(sys.argv[1] if len(sys.argv)>1 else '/tmp/long.npz',allow_pickle=True);V=z['V'].astype(float);Q=z['Q'];K=z['K'];N=[str(n) for n in z['names']];T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);sc=rs.EmbreeScene();TriangleMesh(sc,V[T].astype(np.float32));c=Counter();tot=0
for ry in np.arange(0,6.28,.35):
    for up in(.05,.3,.8):
        d=-np.array([np.sin(ry),up,np.cos(ry)]);d/=np.linalg.norm(d);u=np.cross([0,1,0],d);u/=np.linalg.norm(u);v=np.cross(d,u);a,b=np.meshgrid(np.linspace(-.4,.4,300),np.linspace(0,.35,150));o=np.array([0,1.1,0])+a.ravel()[:,None]*u+b.ravel()[:,None]*v-d*2
        h=sc.run(o.astype(np.float32),np.broadcast_to(d,o.shape).astype(np.float32).copy());t=T[h[h>=0]];n=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);bk=((n@d)>0)&(V[t].mean(1)[:,1]>1.15);tot+=len(t)
        for q in K[t[bk][:,0]]:c[N[q]]+=1
print('뒷면 보임',sum(c.values()),'/',tot,c.most_common(8))
