import numpy as np,trimesh
from petal import *
z=np.load('/tmp/dandy.npz');nm=z['names'];K=z['K'];F=z['F'];ok=~np.array([n.startswith('밑머리') for n in nm])[K[F[:,0]]];T=trimesh.Trimesh(z['V'],F[ok],process=False)
A,E=np.meshgrid(np.arange(-180,180,6),np.arange(84,0,-6));d=dirv(A.ravel(),E.ravel());hit=T.ray.intersects_any(np.repeat(HO[None],len(d),0),d).reshape(A.shape)
print('     '+''.join('%4d'%a if i%2==0 else '    ' for i,a in enumerate(range(-180,180,6)))[:240])
for i,e in enumerate(range(84,0,-6)):print('%3d  '%e+''.join('   .' if h else '   #' for h in hit[i]))
