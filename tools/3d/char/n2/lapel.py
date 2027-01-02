"""라펠이 달린 깃을 한 장으로 짓는다(2027-01-02 사용자: 윗깃과 아랫깃이 안 이어진다, 셔츠 깃이 겉옷 깃보다 앞으로 나온다).
 접힌 선(roll line)이 여민 자리 VB에서 V를 따라 올라가 목 뒤를 돌아 반대쪽 VB까지 한 줄이고, 거기서 바깥으로 편 한 장이 라펠이자 윗깃이다. 노치는 바깥 선을 파낸 자리, 이음선은 그 자리의 옅은 그늘.
 roll(): 깃 한 장 · wrap(): 겹쳐 여민 앞판(두께가 있는 한 겹) · necktie(): 매듭에서 바로 나오는 넥타이"""
import sys;sys.argv=sys.argv[:1]
from onep import *
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf
def roll(T,TB,V,VB,wl,wc,yn,cut=.018,gap=.0045,start=.002,rise=(.006,.013),lift=.0078,front=.0045,th=.0045,top=1,ov=.0012,ytop=.600,seam=.80,edge=.0010,inn=0.):
    """wl: 라펠 폭(높이→폭), wc: 윗깃 폭(목둘레 각→폭), yn: 노치가 시작하는 접힌 선의 높이(None이면 노치 없음), rise: 목 옆·뒤에서 솟는 높이"""
    R4=T.P[T.f[T.NR[4]]];ne=lambda a:S['interp_ring'](R4,(0,.105),(a+np.pi)%(2*np.pi)-np.pi,0);P=[];TH=[]
    for y in np.linspace(VB,ytop,34) if VB else []:P.append(TB.at(V(y),y)[0]);TH.append(0.)
    x1=P[-1][0] if P else 0.;tt=np.linspace(.02,np.pi,200);X=np.array([ne(t) for t in tt]);i0=np.argmax(X[:,0]>x1+.006) if P else 0
    for t in np.linspace(tt[i0],np.pi,46):q,_=T.near(ne(t)+np.array([np.sin(t),0,np.cos(t)])*start);P.append(q);TH.append(t)
    P,TH=np.array(P),np.array(TH);nf=len(TH)-46
    for _ in range(6):P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=lambda s,A:np.stack([np.interp(s,l,A[:,k]) for k in range(3)],-1)
    sn=np.interp(yn,P[:nf,1],l[:nf]) if yn else None;s=np.linspace(0,l[-1],58);
    if yn:s=np.unique(np.r_[s[abs(s-sn)>.0075],sn+np.linspace(-.007,.007,15)])
    Q=f(s,P);t_=np.interp(s,l,TH);N=np.array([T.near(q)[1] for q in Q]);tg=un(np.gradient(Q,axis=0));tg[-1]=[-1,0,0]
    for _ in range(4):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=un(N);D=np.cross(tg,N);D=D*np.sign((D*(Q-[0,0,.097])*[1,0,1]).sum(1))[:,None];D[0]=D[1];D=un(np.stack([gf(D[:,k],3.2,mode='nearest') for k in range(3)],1));D[-1]=un(D[-1]*[0,1,1])
    isc=sm(ytop-.012,ytop+.010,np.where(t_>0,9,Q[:,1]))   # 0 라펠 → 1 윗깃
    w=np.array([float(wl(y)) if (sn is not None and a<sn) else float(wc(max(t,.3))) for y,t,a in zip(Q[:,1],t_,s)]) if VB else np.array([float(wc(t)) for t in t_])
    if yn:w=np.where(s<sn,w-cut*np.clip(1-(sn-s)/gap*1.,0,1),w-cut*np.clip(1-(s-sn)/(gap*1.15),0,1))
    vs=np.r_[0,.05,.11,.18,.27,np.linspace(.38,.95,8),1.];G=[];NN=[]
    for q0,d,n0,wi,c,t,y in zip(Q,D,N,w,isc,t_,Q[:,1]):
        x,n=T.near(q0);X=[x];Y=[n];L_=0
        while L_<wi:
            g=un(d-n*(d@n)+[0,-.10*c,0]);z,n=T.near(x+g*.0011);L_+=np.linalg.norm(z-x);x=z;X.append(x);Y.append(n)
            if len(X)>90:break
        a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];X,Y=np.array(X),np.array(Y);rs=rise[0]+(rise[1]-rise[0])*sm(.9,2.3,t);r0=q0+n0*front*(1-c)+np.array([0,rs,0])*c-un(np.array([q0[0],0,q0[2]-.098]))*inn*c;gg=[];nn=[]
        bt=ov*sm(VB+.045,VB,y)*(1 if top>0 else 0) if VB else 0
        for v in vs:
            q=np.array([np.interp(v*wi,a,X[:,k]) for k in range(3)]);m=un(np.array([np.interp(v*wi,a,Y[:,k]) for k in range(3)]));k=sm(.34,0,v);h=lift*(1-.90*v**1.6)*(.55+.45*min(1,wi/.03))+edge
            q=(q+m*h)*(1-k)+(r0+n0*edge)*k+m*.0030*np.sin(np.pi*min(1,v/.40))*(v<.40)*c;gg.append(q);nn.append(un(m*(1-k*c)+np.array([0,1.,0])*k*c))
        G.append(gg);NN.append(nn)
    G,NN=np.array(G),np.array(NN)
    for _ in range(2):
        H=(G[:-2]+2*G[1:-1]+G[2:])/4;m=np.ones(len(s)-2)[:,None,None]
        if yn:m=(1-.9*np.exp(-((s[1:-1]-sn)/.010)**2))[:,None,None]
        G[1:-1]=G[1:-1]*(1-m)+H*m;NN[1:-1]=(NN[:-2]+2*NN[1:-1]+NN[2:])/4
    NN=un(NN);f_=lambda A:np.concatenate([A,(A[:-1]*[-1,1,1])[::-1]]);A,B=f_(G),f_(NN);o=np.zeros(len(A))
    if VB:
        y_=Q[:,1];b=sm(VB+.050,VB+.004,np.where(t_>0,9,y_))*ov;o[:len(s)]=b*(top>0);o[len(s)-1:]=np.maximum(o[len(s)-1:],(b*(top<0))[::-1])
    A=A+B*o[:,None,None];P_,Q_,W,K=sheet(A,B,[T.wt(x) for x in A.reshape(-1,3)],th);K=np.array(K).reshape(len(A),-1)
    if yn:
        e=1-(1-seam)*np.exp(-((s-sn)/.0011)**2);K=K*np.r_[e,e[:-1][::-1]][:,None]
    return P_,Q_,W,list(K.ravel())
def band(T,of=.0012,m=97):
    """속셔츠의 목 띠: 겉옷 몸판의 목단을 안쪽부터 덮는다(겉옷 색이 셔츠 깃 안쪽으로 비치지 않게)"""
    th=np.linspace(-np.pi,np.pi,m);G=[]
    for k in range(7):
        R=T.P[T.f[T.NR[k]]];g=np.array([S['interp_ring'](R,(0,.105),(t+np.pi)%(2*np.pi)-np.pi,0) for t in th])
        for _ in range(3):g[:-1]=(np.roll(g[:-1],1,0)+2*g[:-1]+np.roll(g[:-1],-1,0))/4
        g[-1]=g[0];G.append(g)
    G=np.array(G);a=np.gradient(G,axis=0);b=np.gradient(G,axis=1);N=un(np.cross(a,b));
    if (N[-1]*(G[-1]-[0,0,.105])*[1,0,1]).sum()<0:N=-N
    N=un(N);N[:,0]=N[:,-1]=un(N[:,0]+N[:,-1]);G,N=G[:,:-1],N[:,:-1];return sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],of,1)
def wrap(TB,V,VB,y0,e,o=.0062,side=1,yt=.545):
    """겹쳐 여민 앞판: 한쪽 몸판에서 나와 반대쪽 위로 넘어가는 한 겹. e(y)=끝선. 끝은 두께만큼 둥글게 떨어지고 발치에 그늘이 진다"""
    xe=lambda y:float(e(y)) if y<VB else -V(y)-.0025
    us=np.r_[np.linspace(0,.35,9),np.linspace(.42,.95,13),.985];ys=np.r_[np.linspace(yt,VB,10),np.linspace(VB-.003,.44,14),np.linspace(.432,y0+.004,24),y0+.0015,y0];R=[];K=[];NN=[];X0=lambda y:np.interp(y,[.40,.47,.545],[-.098,-.086,-.050]);SH=((.0034,.0004,.52),(.0062,.0004,.74),(.0105,.0003,.92),(.0150,-.0004,1.))   # 끝선 밑에 지는 그늘
    for y in ys:
        x0=X0(y);b=xe(y);nr=[];f=sm(yt,yt-.075,y);r=[]
        for u in us:q,n=TB.at(side*(x0+(b-x0)*u),y);r.append(q+n*(-.0004+(o+.0004)*sm(0,.62,u)*f));nr.append(n)
        for d,h,k in((.0000,1.,1),(.0013,.86,.96),(.0021,.50,.72),(.0022,.06,.38)):q,n=TB.at(side*(b+d),y);r.append(q+n*(o*h*f-.0006*(1-f)));nr.append(un(n*max(h,.25)+np.array([side*(1-h)*1.2*(y<VB),0,0])))
        for d,h,k in SH:q,n=TB.at(side*(b+d),y);r.append(q+n*(h if y<VB-.004 else -.0008));nr.append(n)
        R.append(r);NN.append(nr);K.append([1]*len(us)+[1,.96,.78,.50]+[k for *_,k in SH])
    for h,d in((.5,-.0012),(-.3,-.0014)):   # 밑단: 몸판 밑단을 감싼다
        L=R[len(ys)-1];B=[TB.at(p[0],y0) for p in L];nc=len(us)+4;R.append([b0+(p-b0)*h*(c<nc)+n*(-.0006)*(c>=nc)+np.array([0,d,0]) for c,(p,(b0,n)) in enumerate(zip(L,B))]);NN.append([un(n*.6+np.array([0,-.8,0])) for _,n in B]);K.append([.85]*len(L))
    G=np.array(R);a,b=G.shape[:2];P=G.reshape(-1,3);Q=[[i*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j] for i in range(a-1) for j in range(b-1)];q=Q[(a//2)*(b-1)+b//2];n=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]])
    if n[2]<0:Q=[z[::-1] for z in Q]
    d=join([(P,Q,[TB.wt(x) for x in P],list(np.array(K).ravel()))]);d['n']=np.array(NN).reshape(-1,3).ravel().tolist();return d
def necktie(T,V,VB,dz=-.0052,low=.0020):
    """코디 창 넥타이의 매듭(ourtie)을 속셔츠에 붙여 앉히고, 날은 매듭 속에서 나와 여민 자리로 들어가는 한 장으로. 매듭과 날 사이가 벌어지지 않게 날의 윗부분을 매듭 두께만큼 띄웠다가 내린다"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as CC
    q=ourtie(T,V,VB);P=U(q['p'],'<i2').reshape(-1,3)/16384.;I=U(q['i'],'<u2').reshape(-1,3);e=np.vstack([I[:,:2],I[:,1:]]);l=CC(coo_matrix((np.ones(len(e)),e.T),shape=(len(P),)*2),directed=False)[1];I=I[l[I[:,0]]!=l[P[:,1].argmin()]]
    P=P+np.array([0,0,1.])*dz;q['p']=b64(np.round(P.ravel()*16384),'<i2');q['i']=b64(I.ravel(),'<u2');G=[];N=[]
    for y in np.linspace(.5720,VB+.0015,24):
        w=min(.0128+.0040*(.5640-y)/.06,V(y)+.0008);o=low+.0068*sm(.535,.566,y);us=(-1,-.94,-.7,-.35,0,.35,.7,.94,1);r=[T.at(u*w,y) for u in us];zc=r[4][0][2]
        G.append([np.array([a[0],a[1],a[2]*.5+zc*.5*(1)-.25*a[0]**2/.05])+np.array([0,0,1.])*o*(1-.30*u*u) for (a,n),u in zip(r,us)]);N.append([n for _,n in r])
    G,N=np.array(G),np.array(N);return q,out(join([sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0022)]),T)
if __name__=='__main__':pass
