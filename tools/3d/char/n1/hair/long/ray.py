import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex import rtcore_scene as rs
z=np.load('/tmp/long0.npz',allow_pickle=True);V=z['V'];Q=z['Q'];T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);nq=len(Q);sc=rs.EmbreeScene();TriangleMesh(sc,V[T].astype('f'))
for y in(.78,.74,.70,.68,.66,.64):
    last=None
    for x in np.arange(.25,.36,.0015):
        o=np.array([[0,.9,4.]],'f');t=np.array([x,y,.24]);d=(t-o[0]);d/=np.linalg.norm(d);h=int(sc.run(o,d[None].astype('f'))[0])
        if h<0:nm=None
        else:
            q=Q[h%nq];n=np.cross(V[T[h][1]]-V[T[h][0]],V[T[h][2]]-V[T[h][0]]);nm=(str(z['names'][z['K'][q[0]]]),'앞면' if n@d<0 else '뒷면',np.round(z['N'][q].mean(0),1).tolist(),round(float(z['A'][q].mean()),2),round(float(V[q][:,2].mean()),2))
        k=nm and nm[:2]
        if k!=last:print(y,round(x,3),nm);last=k
