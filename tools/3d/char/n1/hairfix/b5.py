from util import *
from scipy.interpolate import PchipInterpolator as PC
HLg=np.array([[0,13.5],[12,14],[22,13.5],[32,11],[42,6.5],[52,.5],[59.5,-4],[64,-12],[180,-80]],float)
HLw=np.array([[0,7.5],[12,7.5],[24,7],[36,5],[48,-1],[58,-8],[64,-14],[180,-80]],float)
CF={'sideb':(range(0,26),[26],HLg,(-84,108)),'wave':([0,6,9,10,11,12,13,15],[17,18],HLw,(-66,66)),'garma':(range(36,88),[0,1],HLg,(-60,60)),'guile':(range(0,23),[24,25],HLg,(4,30))}
def hits(m,Ks,d):
    lo,hi,s=first(m,d,np.isin(m['K'][m['I'][:,0]],list(Ks)));return np.where(lo<8,lo-s,np.nan),np.where(hi>0,hi-s,np.nan),s
def fill(r):
    import warnings;warnings.simplefilter('ignore')
    for _ in range(80):
        z=np.isnan(r)
        if not z.any():break
        p=np.pad(r,1,constant_values=np.nan);r=np.where(z,np.nanmean(np.stack([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]),0),r)
    return r
def lin2(m,Ks,In,HL,az,na=81,ne=40,top=62,gap=.002,e0=1.,vy=-.18,edge=0.,rs=6.,r0=5.,r1=15.,ao=(.8,.5),bq=None):
    at=PC(HL[:,0],HL[:,1]);A=np.linspace(*az,na);b=np.maximum(at(np.abs(A)),-12)+e0 if bq is None else bq;V=(np.linspace(0,1,ne)**1.15)[:,None];E=b[None]+(top-b[None])*V;d=dirv(np.broadcast_to(A,(ne,na)),E);dd=d.reshape(-1,3)
    c,_,s=hits(m,Ks,dd);i_,_,_=hits(m,In,dd);S=s.reshape(ne,na);c=c.reshape(ne,na);i_=i_.reshape(ne,na);c0=c.copy()
    cf=minimum_filter(fill(c),(3,3),mode='nearest');cf=gaussian_filter(cf,(1.,1.2),mode='nearest');cf=np.minimum(cf,np.where(np.isnan(c0),9,c0))-gap
    i0=np.isnan(i_);iv=np.where(i0,9.,i_)
    et=np.array([E[~i0[:,k],k].max() if (~i0[:,k]).sum()>2 else np.nan for k in range(na)]);h_=~np.isnan(et);x=E-b[None]
    # 눈높이나 위에서 보이는 안쪽 머리까지만 남기고, 아래에서 올려다볼 때만 보이는 곳부터 메운다
    k_=~np.isin(m['K'][m['I'][:,0]],list(Ks));T_=m['I'][k_];cc=m['P'][T_].mean(1);nn_=un(fn(m['P'],T_));tw=world(m);vs_=np.zeros(len(T_),bool)
    for w in sph(500):
        if w[1]<vy or w[1]>.4 or w[2]<-.1:continue
        j=np.nonzero(~vs_&((nn_@w)>.03))[0];vs_[j[~tw.ray.intersects_any(cc[j]+nn_[j]*2.5e-4+w*2e-4,np.repeat(w[None],len(j),0))]]=True
    av,ev=azel(un(cc[vs_]-C));et=np.array([np.percentile(ev[(abs(av-z)<2.)&(ev<40)],92) if ((abs(av-z)<2.)&(ev<40)).sum()>3 else np.nan for z in A]);h_=~np.isnan(et);et=np.where(h_,np.maximum(et,b+2),et)
    if h_.any():# 안쪽 머리가 있는 방위: 그 위 끝부터 차오른다
        q=np.interp(A,A[h_],et[h_]);q=median_filter(q,11,mode='nearest');q=gaussian_filter(q,2.5,mode='nearest');w=gaussian_filter(h_.astype(float),2.,mode='nearest')[None]
        if bq is None:return lin2(m,Ks,In,HL,az,na,ne,top,gap,e0,vy,edge,rs,r0,r1,ao,bq=np.maximum(b,b*(1-w[0])+(q-4.5)*w[0]))
        x2=E-q[None]+edge;t=ss(r0,r1,x)*(1-w)+ss(0,rs,x2)*w
    else:t=ss(r0,r1,x)
    lo=np.minimum(np.where(i0,.0012,i_-.002),.02);lo=gaussian_filter(fill(np.where(i0,np.nan,lo)) if (~i0).any() else lo,(1.,1.),mode='nearest');lo=np.where(x<2,np.minimum(lo,.0006),lo)
    # 앞쪽(살에 붙은 곳)은 안쪽 머리 밑, 뒤로 갈수록 가닥 바로 밑까지 차오른다
    r=np.maximum(lo+(np.maximum(cf,lo)-lo)*t,.0004);P=(C+d*(S+r)[...,None]).reshape(-1,3)
    I=np.arange(ne*na).reshape(ne,na);q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);T=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);f=fn(P,T);T=T[:,::-1] if (f*(P[T].mean(1)-C)).sum()<0 else T;f=fn(P,T);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T[:,k],f)
    U=np.stack([np.broadcast_to(.5+.4*np.sin(A/9.)[None],(ne,na)),.35+.4*V*np.ones((1,na))],-1).reshape(-1,2);return dict(P=P,N=un(un(N)*.6+dd*.4),I=T,U=U,S=np.zeros(len(P)),A=(250*(ao[0]+(ao[1]-ao[0])*t)).ravel())
