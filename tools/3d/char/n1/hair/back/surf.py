"""머리 겉면 높이표·그늘·밑선(가르마 뒷머리에 두께를 줄 때 쓴다)"""
import sys,numpy as np
sys.path[:0]=['/home/claude/new/dandy','/home/claude/new/hair','/home/claude/new','/home/claude/work']
from petal import dirv,R,HO,un,azel,PC,ss
from scipy.ndimage import gaussian_filter as G,map_coordinates as mc,distance_transform_edt as edt
class Surf:
    """방향 → 겉면 반지름(가장 바깥)"""
    def __init__(s,V,F,sig=4.):
        k=7;b=np.array([(i,j,k-i-j) for i in range(k+1) for j in range(k+1-i)])/k;P=np.einsum('kb,fbc->fkc',b,V[F]).reshape(-1,3)-HO;s.sig=sig;s.M=np.full((181,361),np.nan);s.add(P)
    def add(s,P,mix=1.):
        l=np.linalg.norm(P,axis=1);a,e=azel(P/l[:,None]);i=np.clip(np.round(e+90).astype(int),0,180);j=np.clip(np.round(a+180).astype(int),0,360);M=np.full(s.M.shape,-1.);np.maximum.at(M,(i,j),l);M[:,0]=M[:,-1]=np.maximum(M[:,0],M[:,-1]);o=np.where(np.isnan(s.M),-1,s.M);n=np.where(M>o,np.where(o>0,o+(M-o)*mix,M),o);s.M=np.where(n>0,n,np.nan);bad=np.isnan(s.M);ix=edt(bad,return_distances=False,return_indices=True);s.T=G(s.M[ix[0],ix[1]],s.sig,mode=('nearest','wrap'))
    def __call__(s,d):
        a,e=azel(d);return mc(s.T,[(e+90).ravel(),(a+180).ravel()],order=1,mode='nearest').reshape(a.shape)
def shade(V,F,Vs,Ns,n=300):
    import igl;import hd;Hh,hq,_=hd.head(12);Va=np.concatenate([V,Hh]);Fa=np.concatenate([F,hq[:,[0,1,2]]+len(V),hq[:,[0,2,3]]+len(V)]);return np.asarray(igl.ambient_occlusion(Va,Fa.astype(np.int64),Vs+Ns*.004,Ns,n)).ravel()
def hem(V):
    a,e=azel(un(V-HO));o=np.full(361,np.nan)
    for i in range(361):
        m=np.abs((a-(i-180)+180)%360-180)<3
        if m.any():o[i]=np.percentile(e[m],1)
    return lambda z:np.interp(z,np.arange(-180,181),G(o,4,mode='wrap'))
