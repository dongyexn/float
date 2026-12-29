# 직사각형에 맞춰 짠 버블 글자 → 메시(이진). 위·아래가 반듯하고, 글자끼리 빈자리를 메운다
import sys,json;sys.path.insert(0,'/tmp/w');sys.argv=sys.argv[:1]
import numpy as np,bub
from skimage.measure import marching_cubes
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter
arc=bub.arc
G=dict(
F=(dict(s=[[(.02,1.0,.36),(.02,.5,.35),(.05,.03,.41)],[(.02,1.0,.36),(.62,1.03,.33)],[(.0,.36,.28),(.54,.35,.27)]],k=.05,h=[]),0,0,1),
L=(dict(s=[[(.0,1.01,.35),(.0,.5,.33),(.02,.0,.36)],[(.02,.0,.36),(.76,-.04,.32)]],k=.10,h=[]),1.05,0,3),
O=(dict(s=[arc(.0,.73,.25,.29,.36)],k=.05,h=[(.0,.74,.058,.135,0)]),1.93,0,0),
A=(dict(s=[[(-.40,.0,.36),(-.30,.5,.31),(-.17,.98,.38)],[(.40,.0,.36),(.30,.5,.31),(.17,.98,.38)],[(-.17,.98,.38),(.17,.98,.38)],[(-.25,.36,.22),(.25,.36,.22)]],k=.09,h=[(.0,.68,.062,.105,0)]),2.88,0,3),
T=(dict(s=[[(-.47,1.02,.34),(.0,1.03,.32),(.47,1.02,.34)],[(.0,1.0,.34),(.0,.5,.36),(.0,.05,.44)]],k=.10,h=[]),3.99,0,1))
S=.0105;OUT={}
def shape(g,X,Y):
    d=None
    for p in g['s']:q=bub.stroke(X,Y,p);d=q if d is None else bub.smin(d,q,g['k'])
    for h in g['h']:d=np.maximum(d,-bub.el(X,Y,*h))
    return d.astype(float)
def mc(F,x,y,z):v,f,_,_=marching_cubes(F.astype(np.float32),0,spacing=(x[1]-x[0],y[1]-y[0],z[1]-z[0]));return v+np.array([x[0],y[0],z[0]]),f[:,::-1]
def put(n,v,f,x,y):
    from scipy.sparse import coo_matrix as cm,diags
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);W=cm((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2).tocsr();W.data[:]=1;W=diags(1/np.maximum(np.asarray(W.sum(1)).ravel(),1))@W
    for _ in range(14):v=v+.50*(W@v-v);v=v-.52*(W@v-v)  # 잔 톱니 다듬기(크기는 그대로)
    v=v+np.array([x,y,0]);t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (v[f[:,0]]*t).sum()<0:f=f[:,::-1]
    OUT[n]=dict(p=np.round(v,4).ravel().tolist(),i=f.ravel().tolist())
al=None
for ch,(g,ox,oy,z) in G.items():
    x=np.arange(-1.05,1.35,S);y=np.arange(-.60,1.60,S);X,Y=np.meshgrid(x,y,indexing='ij');d=shape(g,X,Y);M=d<0;I=-np.ones(M.shape,int);n=M.sum();I[M]=np.arange(n);r,c,v=[np.arange(n)],[np.arange(n)],[np.full(n,4.)]
    for ax,s in((0,1),(0,-1),(1,1),(1,-1)):J=np.roll(I,s,ax);k=M&(J>=0);r.append(I[k]);c.append(J[k]);v.append(np.full(k.sum(),-1.))
    u=np.zeros(M.shape);u[M]=spsolve(coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c)))).tocsc(),np.full(n,S*S));u=gaussian_filter(u,1.3);u=np.where(d<-.004,u,np.minimum(u,-d*.10));hz=.40;hh=u/u.max()*hz*hz
    Z=np.arange(-.26,hz+.05,S);zz=np.where(Z<0,Z*2.0,Z);F=(zz[None,None]**2-hh[:,:,None])/(2*np.sqrt(np.maximum(hh,2e-3)))[:,:,None];v_,f_=mc(F,x,y,Z);v_=v_+np.array([0,z*.42*.105,z*.42]);put(ch,v_,f_,ox,oy)
# 받침(외곽) 판: 다섯 글자를 한 덩어리로 묶는다
x=np.arange(-1.6,6.1,S*1.3);y=np.arange(-1.7,2.7,S*1.3);X,Y=np.meshgrid(x,y,indexing='ij')
al=np.min([shape(g,X-ox,Y-oy) for g,ox,oy,z in G.values()],0)
from scipy.ndimage import distance_transform_edt as edt
s_=S*1.3;big=edt(al>0)*s_-edt(al<=0)*s_;R=.55;D1=big-R;ero=R-edt(D1<=0)*s_
for n,lw in(('P1',.095),('P2',.095)):
    a=np.minimum(ero,al)-lw;a=gaussian_filter(a,4.0);z=np.arange(-.62,-.05,.025);q=np.abs(z+.36)-.22;r=.05;D=np.hypot(np.maximum(a[:,:,None]+r,0),np.maximum(q+r,0))+np.minimum(np.maximum(a[:,:,None]+r,q+r),0)-r;v_,f_=mc(D,x,y,z);put(n,v_,f_,0,0)
json.dump(OUT,open('/tmp/w/gm/logo.json','w'));print({k:len(v['p'])//3 for k,v in OUT.items()},(al<0).mean())
b=al<0;xs=np.where(b.any(1))[0];ys=np.where(b.any(0))[0];sub=b[xs[0]:xs[-1]+1,ys[0]:ys[-1]+1];print('직사각형을 채운 비율',round(float(sub.mean()),3),'가로세로',round(sub.shape[0]/sub.shape[1],2))
