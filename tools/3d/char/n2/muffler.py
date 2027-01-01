"""털목도리(2027-01-01, 펫과 커플): 목을 한 바퀴 두르고 왼쪽 앞으로 한 자락이 늘어진다. 끝에 흰 줄 셋과 술. 겉옷마다 그 겉면을 재서 얹는다.
   결과: n1game.json tie['털목도리|겉옷/감은|줄|술']. 실행: python3 muffler.py (beads.py와 같은 때)"""
import beads as B
from beads import *
from skirt import lump
def muff(o):
    P,N,W=cov(o);T=cKDTree(P);ZC_=.098
    def av(p,k=40):d,j=T.query(p,k);w=1/(d+.012)**2;w/=w.sum(-1)[...,None];return (W[j]*w[...,None]).sum(-2)
    m=120;a=np.arange(m)/m*2*np.pi;A=np.arctan2(P[:,0],P[:,2]-ZC_);Rr=np.hypot(P[:,0],P[:,2]-ZC_);r=[]
    for h in a:
        d=np.abs((A-h+np.pi)%(2*np.pi)-np.pi);k=(d<.20)&(P[:,1]>.588)&(P[:,1]<.66);r.append(np.percentile(Rr[k],55) if k.sum()>3 else np.nan)
    r=np.array(r);r=np.where(np.isnan(r),np.nanmedian(r),r);F=np.fft.rfft(r);F[4:]=0;r=np.clip(np.fft.irfft(F,m),.066,.100)
    f=(1+np.cos(a))/2;y=.6120-.0200*f;X=np.stack([np.sin(a)*(r+.016),y,ZC_+np.cos(a)*(r+.014+.014*f)],1);al=[];st=[];fr=[]
    t=un(np.roll(X,-1,0)-np.roll(X,1,0));out_=un(np.stack([np.sin(a),0*a,np.cos(a)],1));up=un(np.cross(t,out_));up=up*np.sign(up[:,1:2]);w=av(X)
    for _ in range(20):w=(np.roll(w,1,0)+2*w+np.roll(w,-1,0))/4
    n=30;b=np.arange(n)/n*2*np.pi;R=[];K=[]
    for i in range(m):
        # 접혀 감긴 결: 둘레를 따라 비스듬히 도는 얕은 골 셋
        g=np.cos(3*b+a[i]*2+.6*np.sin(a[i]*3));q=1+.055*g;p=X[i]+np.outer(np.cos(b)*.0345*q,out_[i])+np.outer(np.sin(b)*.0400*q,up[i]);l=lump(p);R.append(p+np.outer(np.cos(b),out_[i])*((l-.5)*.0022)[:,None]);K.append(.80+.20*np.clip((g+1)*.62,0,1))
    V=np.vstack(R);Q=[[i*n+j,((i+1)%m)*n+j,((i+1)%m)*n+(j+1)%n,i*n+(j+1)%n] for i in range(m) for j in range(n)];q=Q[7]
    if np.cross(V[q[2]]-V[q[0]],V[q[3]]-V[q[1]])@(V[q[0]]-X[0])<0:Q=[z[::-1] for z in Q]
    XT=cKDTree(X);al.append((V,Q,np.repeat(w,n,0),np.concatenate(K),lambda p:p-X[XT.query(p)[1]]))
    # 늘어진 자락
    x0=.0440
    def fz(x,y,rd=.011):
        k=(np.hypot(P[:,0]-x,P[:,1]-y)<rd)&(P[:,2]>ZC_)
        return np.percentile(P[k,2],85) if k.any() else np.nan
    ys=np.linspace(.6000,.4240,34);zs=np.array([[fz(x0+u*.032,yy) for u in(-1,0,1)] for yy in ys])
    for c in range(3):z=zs[:,c];k=np.isnan(z);z[k]=np.interp(ys[k][::-1],ys[~k][::-1],z[~k][::-1]) if (~k).any() else .18
    from scipy.ndimage import gaussian_filter1d as G1
    zs=np.maximum(G1(zs,2.,axis=0,mode='nearest'),zs-.001)
    wc=av(np.stack([0*ys+x0*.5,ys,zs[:,1]],1),60)
    for _ in range(12):wc[1:-1]=wc[1:-1]/2+(wc[:-2]+wc[2:])/4
    def slab(i0,i1,of,th,hw0,cap=True,k0=1.):
        R=[];K=[];M=26;e=np.arange(M)/M*2*np.pi;I_=np.linspace(i0,i1,max(3,int((i1-i0)*1.6)))
        for i in I_:
            yy=np.interp(i,range(34),ys);hw=hw0*(.80+.20*min(1,(i/10)));z_=[np.interp(i,range(34),zs[:,c]) for c in range(3)];c_,s_=np.cos(e),np.sin(e);rr=(np.abs(c_)**4+np.abs(s_)**4)**(-.25);u=c_*rr;zz=np.interp(u,[-1,0,1],z_);lift=.0160*np.exp(-(i/4.)**2);p=np.stack([x0+u*hw,0*u+yy,zz+of+lift+th*(1+s_*rr)/2*(1+.10*np.cos(u*7.))],1);R.append(p);K.append(k0*(.90+.10*np.clip(lump(p),0,1)))
        V_,Q_,kk,ff=loft(R,np.array(K));jw=np.array([[np.interp(i,range(34),wc[:,b_]) for b_ in range(wc.shape[1])] for i in I_]);cw=np.repeat(jw,M,0);V_=np.array(V_)
        if len(V_)>len(cw):cw=np.vstack([cw,av(V_[len(cw):])])
        return V_,Q_,cw,kk,ff
    al.append(slab(0,33,.0030,.0180,.0350))
    for i in(23.5,26.3,29.1):st.append(slab(i,i+1.35,.0018,.0206,.0358))
    yb=ys[-1];zb=zs[-1,1]+.0115
    for u in np.linspace(-.88,.88,8):
        Y=np.array([[x0+u*.0325+.0015*np.sin(u*9)*k,yb+.004-.0290*k,zb-.0015*k] for k in np.linspace(0,1,6)]);R=[]
        for k_,p in enumerate(Y):e=np.arange(8)/8*2*np.pi;rr=.0044*(1 if k_<5 else .55);R.append(p+np.stack([np.cos(e)*rr,0*e,np.sin(e)*rr],1))
        V_,Q_,kk,ff=loft(R,np.ones((6,8)));fr.append((np.array(V_),Q_,np.repeat(wc[-1:],len(V_),0),kk,ff))
    return al,st,fr
if __name__=='__main__':
    B.J=J=json.load(open(GJ));R={}
    for o in('','오버','니트','장삼','가사','가운','바시티','데님','블레이저','숏패딩'):
        for n_,L in zip(('감은','줄','술'),muff(o)):R['털목도리'+('|'+o if o else '')+'/'+n_],n,q=join(L);print(o or '윗옷',n_,n,q)
    G=json.load(open(GJ));G['tie'].update(R);json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
