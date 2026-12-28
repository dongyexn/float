from fix import *
import pickle
from collections import Counter
def rad(m,Ks,d,wide=1):
    t=trimesh.Trimesh(m['P'],m['I'][np.isin(m['K'][m['I'][:,0]],Ks)],process=False);o=np.full(len(d),-1.)
    for j in([0,0,0],[1,.3,.2],[-.8,.5,-.4],[4,0,3],[-4,1,-3],[0,4,2],[1,-4,0]):
        loc,ir,_=t.ray.intersects_location(np.repeat(C[None],len(d),0),un(d+np.array(j)*.0009*wide),multiple_hits=True);np.maximum.at(o,ir,np.linalg.norm(loc-C,axis=1))
    return o
def rim(m,Ks):
    T=m['I'][np.isin(m['K'][m['I'][:,0]],Ks)];e=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in T for i in range(3));return np.unique([a for a,k in e.items() if k==1])
def sink(m,low,up,gap=.003,ext=4.,el=None,az=None):
    m=dict(m,P=m['P'].copy());v=np.nonzero(np.isin(m['K'],low))[0];P=m['P'][v]-C;r=np.linalg.norm(P,axis=1);d=P/r[:,None];x=rad(m,up,d);b=rim(m,up);Q=m['P'][b]-C;rq=np.linalg.norm(Q,axis=1);k=cKDTree(un(Q));ds,ix=k.query(d,k=4);w=1/(ds+1e-4)**2;rr=(rq[ix]*w).sum(1)/w.sum(1);an=np.degrees(ds[:,0])
    hit=x>0;lim=np.where(hit,x,rr)-gap;g=np.where(hit,1.,ss(ext,.8,an));a_,e_=azel(d)
    if el:g=g*ss(el[0],el[1],e_)
    if az:g=g*ss(az[0],az[1],a_)
    s=skin(d);n=np.where(lim<r,r+(lim-r)*g,r);n=np.maximum(n,np.minimum(r,s+.0008));mv=r-n;m['P'][v]=C+d*n[:,None];print('가라앉힘',low,'<',up,'점',(mv>2e-4).sum(),'최대 %.4f'%mv.max());return m
