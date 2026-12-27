"""눈썹을 비슷한 것끼리 이어 늘어놓는다(위치는 빼고 모양·기울기·굵기만)"""
import json,sys
from view import dec
import cv2,numpy as np
P=json.load(open('parts.json'));K=[k for k in P if 'bL' in P[k] and k not in('F21','U22','F21o')];V=[]
for k in K:
    e=P[k]['bL'];a=dec(e)[...,3].astype(np.float32)/255;y,x=np.nonzero(a>.4);cx,cy=x.mean(),y.mean();M=np.float32([[1,0,150-cx],[0,1,70-cy]]);V.append(cv2.GaussianBlur(cv2.warpAffine(a,M,(300,140)),(0,0),5).ravel())
V=np.array(V);D=np.linalg.norm(V[:,None]-V[None],axis=2);n=len(K)
def cost(o):return sum(D[o[i],o[i+1]] for i in range(n-1))
# 여러 시작점에서 가까운 이웃 → 2-opt
best=None
for s in range(n):
    o=[s];r=set(range(n))-{s}
    while r:j=min(r,key=lambda q:D[o[-1],q]);o.append(j);r.remove(j)
    c=cost(o)
    if best is None or c<best[0]:best=(c,o)
o=best[1];imp=True
while imp:
    imp=False
    for i in range(0,n-1):
        for j in range(i+1,n):
            a=D[o[i-1],o[i]] if i else 0;b=D[o[j],o[j+1]] if j<n-1 else 0;c=D[o[i-1],o[j]] if i else 0;d=D[o[i],o[j+1]] if j<n-1 else 0
            if c+d<a+b-1e-6:o[i:j+1]=o[i:j+1][::-1];imp=True
print(json.dumps([K[i] for i in o],separators=(',',':')).replace('"',"'"))
