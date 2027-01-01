"""털목도리(2027-01-01, 펫과 커플): 목을 한 바퀴 두르고 왼쪽 앞으로 두 자락이 늘어진다. 끝에 흰 줄 셋과 술. 겉옷마다 그 겉면을 재서 얹는다.
   결과: n1game.json tie['털목도리|겉옷/감은|줄|술']. 실행: python3 muffler.py (beads.py와 같은 때)"""
import beads as B
from beads import *
from skirt import lump
def ribs(u,n):return np.cos(u*n*np.pi)   # 세로 뜨개 골
def muff(o):
    """두 번 감은 목도리: 안쪽(위) 고리는 목에 붙고 바깥(아래) 고리는 앞이 처진다. 왼쪽에서 두 고리를 위에서 덮어 내려오는 긴 자락, 그 밑에서 나온 짧은 자락.
       골(ribs)은 목도리 길이 방향이라 고리에서는 둘레를 따라, 자락에서는 아래로 흐른다"""
    P,N,W=cov(o);T=cKDTree(P);ZC_=.098
    def av(p,k=40):d,j=T.query(p,k);w=1/(d+.012)**2;w/=w.sum(-1)[...,None];return (W[j]*w[...,None]).sum(-2)
    m=72;a=np.arange(m)/m*2*np.pi;A=np.arctan2(P[:,0],P[:,2]-ZC_);Rr=np.hypot(P[:,0],P[:,2]-ZC_);r=[]
    for h in a:
        d=np.abs((A-h+np.pi)%(2*np.pi)-np.pi);k=(d<.20)&(P[:,1]>.588)&(P[:,1]<.66);r.append(np.percentile(Rr[k],55) if k.sum()>3 else np.nan)
    r=np.array(r);r=np.where(np.isnan(r),np.nanmedian(r),r);F=np.fft.rfft(r);F[4:]=0;r=np.clip(np.fft.irfft(F,m),.066,.098);f=(1+np.cos(a))/2;dr=un(np.stack([np.sin(a),0*a,np.cos(a)],1));al=[];st=[];fr=[];LP=[]
    b=np.r_[np.linspace(-2.05,2.05,31),np.linspace(2.35,2*np.pi-2.35,5)];n=len(b);NR=6
    def loop(ro,y,hr,hv,ph,k0):
        X=np.stack([np.sin(a)*ro,y,ZC_+np.cos(a)*ro],1);w=av(X)
        for _ in range(20):w=(np.roll(w,1,0)+2*w+np.roll(w,-1,0))/4
        V=[];K=[]
        for i in range(m):
            v=b/2.05;front=np.abs(b)<=2.05;q=ribs(v,NR)*front;soft=.05*np.sin(a[i]*3+ph)+.035*np.sin(a[i]*5+2*ph);tw=.22*np.sin(a[i]+ph)   # 살짝 비틀려 감긴다
            c,s_=np.cos(b+tw*.0),np.sin(b);rr=(np.abs(c)**2.6+np.abs(s_)**2.6)**(-1/2.6);x=c*rr*hr*(1+soft);z=s_*rr*hv*(1-soft*.6);x,z=x*np.cos(tw)-z*np.sin(tw)*.6,z*np.cos(tw)+x*np.sin(tw)*.6
            V.append(X[i]+np.outer(x+q*.0013*np.maximum(c,0)**.5*front,dr[i])+np.outer(z+q*.0009*s_,[0,1.,0]));K.append(k0*(.76+.24*np.clip((q+1)*.75,0,1)))
        V=np.vstack(V);Q=[[i*n+j,((i+1)%m)*n+j,((i+1)%m)*n+(j+1)%n,i*n+(j+1)%n] for i in range(m) for j in range(n)];q=Q[n//4]
        if np.cross(V[q[2]]-V[q[0]],V[q[3]]-V[q[1]])@(V[q[0]]-X[0])<0:Q=[z[::-1] for z in Q]
        XT=cKDTree(X);al.append((V,Q,np.repeat(w,n,0),np.concatenate(K),lambda p:p-X[XT.query(p)[1]]));LP.append(V)
    loop(r+.0060+.0040*f,.6330-.0100*f-.0040*np.sin(a),.0200,.0235,.6,.94)
    loop(r+.0190+.0120*f,.6080-.0230*f+.0050*np.sin(a),.0225,.0270,2.1,1.)
    PL=np.vstack(LP)
    def tail(xs,y0,y1,hw0,over,of,nt,k0,sg):
        R0=34;ys=np.linspace(y0,y1,R0);xc=np.interp(ys,[xs[-1][1],xs[1][1],xs[0][1]],[xs[-1][0],xs[1][0],xs[0][0]])
        for _ in range(6):xc[1:-1]=(xc[:-2]+2*xc[1:-1]+xc[2:])/4
        IN=cov('니트')[0];IN=IN[np.abs(IN[:,0])<.09]-[0,0,.004];D=np.vstack([P,IN]+([PL] if over else []))   # 앞이 트인 겉옷은 속옷 겉면까지 센다
        def fz(x,y,rd=.011):
            k=(np.hypot(D[:,0]-x,D[:,1]-y)<rd)&(D[:,2]>ZC_);return np.percentile(D[k,2],92 if over else 85) if k.any() else np.nan
        zs=np.array([[fz(c+u*.030,yy) for u in(-1,0,1)] for c,yy in zip(xc,ys)])
        for c in range(3):z=zs[:,c];k=np.isnan(z);z[k]=np.interp(ys[k][::-1],ys[~k][::-1],z[~k][::-1])
        from scipy.ndimage import gaussian_filter1d as G1
        zs=np.maximum(G1(zs,1.8,axis=0,mode='nearest'),zs-.0015)
        # 고리에서 떨어지는 자리는 천이 걸쳐 내려오므로 안으로 꺾이지 않게 완만히
        if over:
            for _ in range(60):
                zz=zs.copy();zz[1:-1]=np.maximum(zs[1:-1],(zs[:-2]+zs[2:])/2-.0006);zs=np.where(ys[:,None]>.50,zz,zs)
            zs[:5]-=np.array([.030,.016,.007,.002,0])[:,None]
        wc=av(np.stack([xc,ys,zs[:,1]],1),60)
        for _ in range(12):wc[1:-1]=wc[1:-1]/2+(wc[:-2]+wc[2:])/4
        M=44;e=np.arange(M)/M*2*np.pi;I=lambda i,v:np.interp(i,range(R0),v)
        def slab(i0,i1,o_,th,hw1,cnt,kk0,rb=1):
            R=[];K=[];J_=np.linspace(i0,i1,cnt) if rb else i0+(i1-i0)*np.array([0,.05,.5,.95,1])
            for i in J_:
                yy=I(i,ys);hw=hw1*(.74+.26*sm(2,15,i));c_,s_=np.cos(e),np.sin(e);rr=(np.abs(c_)**5+np.abs(s_)**5)**(-.2);u=np.clip(c_*rr,-1,1);zz=np.interp(u,[-1,0,1],[I(i,zs[:,c]) for c in range(3)]);q=ribs(u,5)*(s_>.2)*rb
                R.append(np.stack([I(i,xc)+u*hw,0*u+yy,zz+of+o_+th*(1+s_*rr)/2+q*.0012+.0016*np.sin(i*.55+u*1.2)],1));K.append(kk0*(.76+.24*np.clip((q+1)*.75,0,1) if rb else np.ones(M)))
            V_,Q_,kk,ff=loft(R,np.array(K));jw=np.array([[I(i,wc[:,b_]) for b_ in range(wc.shape[1])] for i in J_]);cw=np.repeat(jw,M,0);V_=np.array(V_)
            if len(V_)>len(cw):cw=np.vstack([cw,av(V_[len(cw):])])
            return V_,Q_,cw,kk,ff
        al.append(slab(0,R0-1,0,.0150,hw0,30,k0));g=(R0-1)/(y0-y1)   # 줄 사이
        for d in(.0480,.0340,.0200):i=R0-1-d*g;st.append(slab(i,i+.0085*g,-.0012,.0192,hw0+.0010,5,1.,0))
        yb=ys[-1];zb=zs[-1,1]+of+.0078
        for j,u in enumerate(np.linspace(-.82,.82,nt)):   # 술: 묶은 머리에서 끝으로 살짝 퍼진다
            R=[];ln=.0300*(1+.10*np.sin(j*2.4+sg));
            for k,w_ in((0,.0030),(.10,.0048),(.24,.0040),(.55,.0054),(.88,.0056),(1.,.0032)):p=np.array([xc[-1]+u*hw0+u*.0030*k,yb+.0035-ln*k,zb-.0020*k]);R.append(p+np.stack([np.cos(e[::4])*w_,0*e[::4],np.sin(e[::4])*w_*.9],1))
            V_,Q_,kk,ff=loft(R,np.ones((6,11)) if len(e[::4])==11 else np.ones((6,len(e[::4]))));fr.append((np.array(V_),Q_,np.repeat(wc[-1:],len(V_),0),kk,ff))
    tail([(.0250,.5900),(.0120,.5400),(-.0020,.4780)],.5900,.4780,.0300,0,.0010,6,.90,1.)
    tail([(.0400,.6420),(.0460,.5700),(.0520,.4300)],.6420,.4300,.0330,1,.0015,6,1.,0.)
    return al,st,fr
if __name__=='__main__':
    B.J=J=json.load(open(GJ));R={}
    for o in('','오버','니트','장삼','가사','가운','바시티','데님','블레이저','숏패딩'):
        for n_,L in zip(('감은','줄','술'),muff(o)):R['털목도리'+('|'+o if o else '')+'/'+n_],n,q=join(L);print(o or '윗옷',n_,n,q)
    G=json.load(open(GJ));G['tie'].update(R);json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
