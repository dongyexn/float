import numpy as np,sys
from PIL import Image
from tee import B,BF
o=np.load('/tmp/tee.npy',allow_pickle=True).item();S=460;ims=[]
def ras(V,F,col,N,im,zb,ry,ce,h):
    c,s=np.cos(ry),np.sin(ry);R=np.array([[c,0,-s],[0,1,0],[s,0,c]]);P=(V-ce)@R.T;n=N@R.T;x=(P[:,0]/h*.5+.5)*S;y=(.5-P[:,1]/h*.5)*S;sh=np.clip(.45+.35*n[:,1]+.35*n[:,2]-.12*n[:,0],.1,1)
    for f in F:
        X,Y=x[f],y[f];x0,x1=int(max(0,X.min())),int(min(S-1,X.max()+1));y0,y1=int(max(0,Y.min())),int(min(S-1,Y.max()+1))
        if x1<x0 or y1<y0:continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));de=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(de)<1e-9:continue
        a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/de;b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/de;c_=1-a-b;m=(a>=0)&(b>=0)&(c_>=0);z=a*P[f[0],2]+b*P[f[1],2]+c_*P[f[2],2];m&=z>zb[gy,gx];g=a*sh[f[0]]+b*sh[f[1]]+c_*sh[f[2]];zb[gy[m],gx[m]]=z[m];im[gy[m],gx[m]]=g[m][:,None]*col
bn=np.zeros_like(B);fn=np.cross(B[BF[:,1]]-B[BF[:,0]],B[BF[:,2]]-B[BF[:,0]])
for j in range(3):np.add.at(bn,BF[:,j],fn)
bn/=np.linalg.norm(bn,axis=1)[:,None]+1e-12
for k,q in o.items():
    for ry in(0,.7,1.57,3.14):
        im=np.full((S,S,3),225.);zb=np.full((S,S),-9.);T=np.concatenate([q['Q'][:,[0,1,2]],q['Q'][:,[0,2,3]]]);ras(B,BF,np.array([240,200,175.]),bn,im,zb,-ry,np.array([0,.43,.095]),.17);ras(q['X'],T,np.array([150,185,240.]),q['N'],im,zb,-ry,np.array([0,.43,.095]),.17);ims.append(im)
Image.fromarray(np.uint8(np.clip(np.vstack([np.hstack(ims[i:i+4]) for i in range(0,len(ims),4)]),0,255))).save('/tmp/teepv.png')
