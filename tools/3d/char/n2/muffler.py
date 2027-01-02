"""털목도리(2027-01-01, 펫과 커플): 목을 한 바퀴 두르고 왼쪽 앞으로 두 자락이 늘어진다. 끝에 흰 줄 셋과 술. 겉옷마다 그 겉면을 재서 얹는다.
   결과: n1game.json tie['털목도리|겉옷/감은|줄|술']. 실행: python3 muffler.py (beads.py와 같은 때)"""
import base64,beads as B
from beads import *
from skirt import lump
def muff(o):
    """한 번 감은 털목도리(2027-01-02 사용자: 디테일이 과하다, 펫 목도리 정도로, 한 번만). 펫 것(pets/n2/wear.js muff)처럼 도톰하고 살짝 울퉁불퉁한 고리 하나, 앞으로 늘어진 자락 하나, 끝에 줄 둘과 술 일곱. 골은 없다"""
    P,N,W=cov(o);T=cKDTree(P);ZC_=.098
    def av(p,k=40):d,j=T.query(p,k);w=1/(d+.012)**2;w/=w.sum(-1)[...,None];return (W[j]*w[...,None]).sum(-2)
    m=72;a=np.arange(m)/m*2*np.pi;A=np.arctan2(P[:,0],P[:,2]-ZC_);Rr=np.hypot(P[:,0],P[:,2]-ZC_);r=[]
    for h in a:
        d=np.abs((A-h+np.pi)%(2*np.pi)-np.pi);k=(d<.20)&(P[:,1]>.588)&(P[:,1]<.66);r.append(np.percentile(Rr[k],55) if k.sum()>3 else np.nan)
    r=np.array(r);r=np.where(np.isnan(r),np.nanmedian(r),r);F=np.fft.rfft(r);F[4:]=0;r=np.clip(np.fft.irfft(F,m),.066,.098);f=(1+np.cos(a))/2;dr=un(np.stack([np.sin(a),0*a,np.cos(a)],1));al=[];st=[];fr=[];LP=[]
    n=34;b=np.arange(n)/n*2*np.pi-np.pi;UV=[[],[]];ro=r+.0095+.0075*f;X=np.stack([np.sin(a)*ro,.6190-.0190*f,ZC_+np.cos(a)*ro],1);w=av(X)
    for _ in range(20):w=(np.roll(w,1,0)+2*w+np.roll(w,-1,0))/4
    # 자연스럽게 늘어진 고리: 앞이 처지고 자락 쪽이 눌려 두툼하며, 비스듬한 부드러운 접힘이 두 줄 흐른다
    def ring(i):
        t=a[i];sg=np.sin(t-.25);fd=np.exp(-((np.angle(np.exp(1j*(b-.35-.55*np.sin(t+.4)))))/.34)**2)*(.55+.45*np.cos(t*1.0-.5));f2=np.exp(-((np.angle(np.exp(1j*(b+.75-.45*np.sin(t-.9)))))/.30)**2)*(.5-.5*np.cos(t*1.0+.6))
        hr=.0262*(1+.07*np.cos(t-.5)+.05*np.sin(2*t+.6));hv=.0325*(1+.08*np.cos(t-.4)+.05*np.sin(3*t));c,z=np.cos(b),np.sin(b);k=1-.17*fd-.14*f2+.05*np.cos(b*3+t*2);dn=-.0045*(c>0)*c*(1-z)*.5*(1+np.cos(t))*.5
        return X[i]+np.outer(c*hr*k*(1+.10*np.maximum(-z,0)),dr[i])+np.outer(z*hv*k+dn+.0030*np.sin(2*t-.7),[0,1.,0])
    V=np.vstack([ring(i) for i in range(m)])
    Q=[[i*n+j,((i+1)%m)*n+j,((i+1)%m)*n+(j+1)%n,i*n+(j+1)%n] for i in range(m) for j in range(n)];q=Q[n//4]
    if np.cross(V[q[2]]-V[q[0]],V[q[3]]-V[q[1]])@(V[q[0]]-X[0])<0:Q=[z[::-1] for z in Q]
    XT=cKDTree(X);al.append((V,Q,np.repeat(w,n,0),np.ones(len(V)),lambda p:p-X[XT.query(p)[1]]));LP.append(V);UV[0].append((V,np.stack([np.tile(b*.0295,m),np.full(m*n,-.9)],1)))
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
        def slab(i0,i1,o_,th,hw1,cnt,kk0,ln=0):
            R=[];K=[];G_=[];J_=np.linspace(i0,i1,cnt) if not ln else i0+(i1-i0)*np.array([0,.05,.5,.95,1])
            for i in J_:
                yy=I(i,ys);hw=hw1*(.84+.16*sm(4,22,i));c_,s_=np.cos(e),np.sin(e);rr=(np.abs(c_)**5+np.abs(s_)**5)**(-.2);u=np.clip(c_*rr,-1,1);zz=np.interp(u,[-1,0,1],[I(i,zs[:,c]) for c in range(3)])
                R.append(np.stack([I(i,xc)+u*hw,0*u+yy-.0050*u*sm(R0*.5,R0,i),zz+of+o_+th*(1+s_*rr)/2+(.0030*np.cos(u*3.3+.5+i*.05)*(1-.35*i/R0)+.0020*np.sin(i*.24+1.))*sm(0,6,i)],1));K.append(kk0*np.ones(M));G_.append(np.stack([u*hw,0*u+yy-.5],1))
            V_,Q_,kk,ff=loft(R,np.array(K));jw=np.array([[I(i,wc[:,b_]) for b_ in range(wc.shape[1])] for i in J_]);cw=np.repeat(jw,M,0);V_=np.array(V_)
            if len(V_)>len(cw):cw=np.vstack([cw,av(V_[len(cw):])])
            UV[ln].append((np.vstack(R),np.vstack(G_)));return V_,Q_,cw,kk,ff
        al.append(slab(0,R0-1,0,.0150,hw0,30,k0));g=(R0-1)/(y0-y1)   # 줄 사이
        for d in(.0360,.0190):i=R0-1-d*g;st.append(slab(i,i+.0090*g,-.0010,.0172,hw0+.0008,5,1.,1))
        yb=ys[-1];zb=zs[-1,1]+of+.0078
        for j,u in enumerate(np.linspace(-.82,.82,nt)):   # 술: 묶은 머리에서 끝으로 살짝 퍼진다
            R=[];ln=.0300*(1+.10*np.sin(j*2.4+sg));
            for k,w_ in((0,.0030),(.10,.0048),(.24,.0040),(.55,.0054),(.88,.0056),(1.,.0032)):p=np.array([xc[-1]+u*hw0+u*.0030*k,yb-.0050*u+.0035-ln*k,zb-.0020*k]);R.append(p+np.stack([np.cos(e[::4])*w_,0*e[::4],np.sin(e[::4])*w_*.9],1))
            V_,Q_,kk,ff=loft(R,np.ones((6,11)) if len(e[::4])==11 else np.ones((6,len(e[::4]))));fr.append((np.array(V_),Q_,np.repeat(wc[-1:],len(V_),0),kk,ff))
    tail([(.0400,.5960),(.0500,.5350),(.0455,.4480)],.5960,.4480,.0330,0,.0005,7,1.,0.)   # 고리 밑에서 나온다
    return al,st,fr,UV
if __name__=='__main__':
    B.J=J=json.load(open(GJ));R={}
    for o in('','오버','니트','장삼','가사','가운','바시티','데님','블레이저','숏패딩'):
        X=muff(o)
        for q_,(n_,L) in enumerate(zip(('감은','줄','술'),X)):
            k_='털목도리'+('|'+o if o else '')+'/'+n_;R[k_],n,q=join(L);print(o or '윗옷',n_,n,q)
            if q_<2:   # 뜨개 코 좌표(가로 자리, 길이 방향 자리. 고리는 길이 방향을 셰이더가 각도로 잰다: -.9)
                A=np.vstack([a for a,_ in X[3][q_]]);B_=np.vstack([b for _,b in X[3][q_]]);P_=np.frombuffer(base64.b64decode(R[k_]['p']),'<i2').reshape(-1,3)/16384.;R[k_]['u']=base64.b64encode(np.round(B_[cKDTree(A).query(P_)[1]]*30000).astype('<i2').tobytes()).decode()
    G=json.load(open(GJ));G['tie'].update(R);json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
