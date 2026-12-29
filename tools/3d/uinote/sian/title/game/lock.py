# 맞물림 로고: 앞 글자를 먼저 놓고, 뒤 글자에서 '앞 글자 + 같은 폭의 틈'을 도려낸다 → 틈이 어디서나 같다. 높이는 모두 같고 O만 살짝 떠오른다
import json,sys;import numpy as np
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
from skimage.measure import marching_cubes
from scipy.sparse import coo_matrix,diags
S=.006;x=np.arange(-1.1,6.2,S);y=np.arange(-1.2,2.9,S);X0,Y0=np.meshgrid(x,y,indexing='ij')
X=X0+.012*np.sin(Y0*3.1+1)+.007*np.sin(X0*4.3);Y=Y0+.014*np.sin(X0*2.3+.4)  # 손맛
sd=lambda m:np.where(m,-edt(m),edt(~m))*S
def box(a,b,c,d,r=0):q,w=np.abs(X-(a+b)/2)-(b-a)/2+r,np.abs(Y-(c+d)/2)-(d-c)/2+r;return np.hypot(np.maximum(q,0),np.maximum(w,0))+np.minimum(np.maximum(q,w),0)-r
def quad(a0,b0,a1,b1,y0,y1):  # 아래 a0~b0, 위 a1~b1
    t=(Y-y0)/(y1-y0);l=a0+(a1-a0)*t;r=b0+(b1-b0)*t;return np.maximum(np.maximum(l-X,X-r),np.maximum(y0-Y,Y-y1))
def sell(cx,cy,rx,ry,p):return ((np.abs((X-cx)/rx)**p+np.abs((Y-cy)/ry)**p)**(1/p)-1)*min(rx,ry)
U=lambda *a:np.minimum.reduce(a);H=1.6;GAP=.062
F=U(quad(.0,.74,.0,.64,0,H),box(0,1.20,1.08,H),box(0,1.08,.50,.96))
L=U(quad(1.20,1.86,1.25,1.82,0,H),box(1.20,2.74,0,.49))
O=np.maximum(sell(2.425,1.165,.545,.605,2.55),-sell(2.425,1.17,.080,.185,2.2))
A=np.maximum(np.maximum(quad(2.80,4.20,3.17,3.83,0,H),-sell(3.50,.88,.078,.150,2.2)),-box(3.405,3.595,-.4,.34,.08))
T=U(box(3.70,5.14,1.06,H),quad(4.20,4.88,4.23,4.83,0,H))
raw=dict(F=F,L=L,O=O,A=A,T=T);order='LOFAT' ;D={}
PR=dict(L=[],O=['L'],F=['L'],A=['L','O'],T=['A'])
def rnd(d,rc,ro):  # 볼록 모서리 rc, 오목 모서리 ro로 둥글린다
    m=d<0;e=sd(m);m=sd(e<-rc)<rc;e=sd(m);m=sd(e<ro)>=-0;m=~(sd(~(e<ro))<ro) if ro else m;return gaussian_filter(sd(m),2.2)
for k in'LOFAT':
    d=raw[k]
    for j in PR[k]:d=np.maximum(d,GAP-D[j])
    m=rnd(d,.135,.05);D[k]=m
out={}
def mesh(n,Fv,z,it=26):
    v,f,_,_=marching_cubes(Fv.astype(np.float32),0,spacing=(ST,ST,z[1]-z[0]));v+=np.array([x[0],y[0],z[0]]);f=f[:,::-1];t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (v[f[:,0]]*t).sum()<0:f=f[:,::-1]
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);W=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2).tocsr();W.data[:]=1;W=diags(1/np.asarray(W.sum(1)).ravel())@W
    for _ in range(it):v=v+.5*(W@v-v);v=v-.52*(W@v-v)
    out[n]=dict(p=np.round(v,4).ravel().tolist(),i=f.ravel().tolist())
q=2;ST=S*q
for k in D:
    d=gaussian_filter(D[k],3.5)[::q,::q];R=.21;t=np.clip(-d/R,0,1);h=.26*np.sqrt(np.maximum(1-(1-t)**2,0))+.07*gaussian_filter(np.clip(-d,0,.4),3)/.3  # 도톰한 가장자리 + 살짝 부푼 앞면
    z=np.arange(-.16,.42,.012);zz=z[None,None];dd=np.where(d<0,d,d)[:,:,None];Fz=np.maximum(zz-np.where(d<0,h,-.0)[:,:,None],np.maximum(d[:,:,None],-zz-.12));Fz=np.where((d[:,:,None]>0),np.maximum(d[:,:,None],zz),Fz);mesh(k,gaussian_filter(Fz,.8),z)
al=np.min([D[k] for k in D],0);fill=sd(~(sd(al>.0)>.0));cl=gaussian_filter(np.where(sd(edt(al>0)*S>.16)>0,-1,1).astype(float),0)
m=(al<=0)|(box(.45,1.45,.0,.62)<0);g=.30;big=edt(~m)*S<g;clo=edt(big)*S>g;base=sd(clo|m)  # 틈·구멍을 메운 한 덩어리
def slab(n,lw,drop,z0,z1):
    b=base-lw;c=b.copy();k=int(drop/S)
    for i in range(0,k+1,2):s=np.full_like(b,9.);s[:,:b.shape[1]-i]=b[:,i:] if i else b;c=np.minimum(c,s)
    c=gaussian_filter(c,3)[::q,::q];z=np.arange(z0-.05,z1+.05,.02);w=np.abs(z-(z0+z1)/2)-(z1-z0)/2;r=.05;a=c[:,:,None]+r;w=w+r;mesh(n,np.hypot(np.maximum(a,0),np.maximum(w,0))+np.minimum(np.maximum(a,w),0)-r,z,6)
slab('S1',.060,.17,-.42,-.06)
json.dump(out,open('lock.json','w'));print({k:len(v['p'])//3 for k,v in out.items()});b=(al<0);xs=np.where(b.any(1))[0];ys=np.where(b.any(0))[0];c=b[xs[0]:xs[-1]+1,ys[0]:ys[-1]+1];print('채움',round(float(c.mean()),3),'비',round(c.shape[0]/c.shape[1],2))
