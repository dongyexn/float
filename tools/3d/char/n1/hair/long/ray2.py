import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex import rtcore_scene as rs
z=np.load('/tmp/long0.npz',allow_pickle=True);V=z['V'];Q=z['Q'];T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);nq=len(Q);sc=rs.EmbreeScene();TriangleMesh(sc,V[T].astype('f'))
for y in(.68,.665,.65,.64,.63,.62,.61,.60,.59):
    last=None
    for zz in np.arange(.05,.30,.0015):
        h=int(sc.run(np.array([[2.,y,zz]],'f'),np.array([[-1.,0,0]],'f'))[0]);nm=None
        if h>=0:
            q=Q[h%nq];n=np.cross(V[T[h][1]]-V[T[h][0]],V[T[h][2]]-V[T[h][0]]);nm=(str(z['names'][z['K'][q[0]]]),'앞면' if n[0]>0 else '뒷면',np.round(z['N'][q].mean(0),1).tolist(),round(float(z['GR'][q].mean()),2),round(float(V[q][:,0].mean()),3))
        k=nm and nm[:2]
        if k!=last:print(y,round(zz,3),nm);last=k
