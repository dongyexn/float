"""마린 세일러(2027-01-01, 펫 마린복과 커플룩). 티 몸판에 얹는 조각: 등은 네모이고 앞은 V로 모이는 큰 깃 한 장, 깃의 두 줄, 매듭 스카프, 소매단과 줄, 밑단 띠와 줄.
   깃 위의 자리는 (x, φ)로 잰다: 그 x의 세로 단면에서 가슴 가운데를 중심으로 앞 0 → 어깨 위 90° → 등 180°. 그래서 앞·어깨·등이 끊기지 않는다.
   결과: n1game.json one['마린복']. 실행: python3 sailor.py"""
import sys;sys.argv=sys.argv[:1]
from onep import *
CY=.5000
def build(k,cu,tl,tag):
    T=exact(mk(k));TB,TA=armsplit(T,k);R={};D2=np.pi/180
    def phi(x,y,back=0):q,_=TB.at(max(x,1e-3),y,back);return np.arctan2(y-CY,q[2]-ZC)%(2*np.pi) if back else np.arctan2(y-CY,q[2]-ZC)
    L=T.P[T.f[T.neck]];la=np.arctan2(L[:,0],L[:,2]-ZC);lo=np.argsort(la);la,L=la[lo],L[lo]
    # 바깥선: 앞 끝 → 어깨 → 등 모서리 → 등 가운데. d만큼 안쪽으로 들인 선도 같은 식으로
    TIP,SH,YB=(.0130,.5240),(.1120,.5740),.4740;dx,dy=SH[0]-TIP[0],SH[1]-TIP[1];nl=np.hypot(dx,dy);nx,ny=-dy/nl,dx/nl
    def outer(t,d=0.):   # t 0..1(앞) 1..2(어깨 넘어 등 모서리) 2..3(등 가운데)
        xs=SH[0]-d;yb=YB+d
        if t<=1:
            a,b=np.array(TIP)+[nx*d,ny*d],np.array([xs,SH[1]+(ny*d-(nx*d+d)*dy/dx)*0+d*.35]);p=a+(b-a)*t;p[1]-=.0050*np.sin(np.pi*t);return p[0],phi(*p)
        p0,p1=phi(xs,SH[1]+d*.35),phi(xs,yb,1)
        if t<=2:return xs+.0000*t,p0+(p1-p0)*(t-1)
        x=xs*(3-t);return x,phi(x,yb,1)
    # 안쪽 가장자리 둘: E = 깃의 끝(옆·뒤에서는 티의 목단을 덮고 그 위로 올라온다), B = 거기서 BW만큼 바깥
    BW=.0175;H0,H1=.80,2.30
    def lq(h):
        q=np.array([np.interp(h,la,L[:,c]) for c in range(3)]);return q,un(np.array([q[0],0,q[2]-ZC]))
    def ng(h,of):q,o=lq(h);q=q+o*of;return q[0],np.arctan2(q[1]-.004-CY,q[2]-ZC)%(2*np.pi)
    TH=lambda t:H0+(H1-H0)*(t-1) if t<=2 else H1+(np.pi-H1)*(t-2)
    def edge_(V0,V1,of):
        VE=ng(H0,of);yE=CY+np.tan(VE[1])*0;p1=phi(*V1)
        def f(t):
            if t<=1:
                k=float(t);x=V0[0]+(V1[0]-V0[0])*k;y=V0[1]+(V1[1]-V0[1])*k;a=phi(x,y);w=float(sm(.55,1.,k));return x+(VE[0]-x)*w,a+(VE[1]-a)*w
            x,p=ng(TH(t),of);return (0. if t>=3 else x),p
        return f
    eE=edge_((.0006,.5440),(.0400,.6030),.0040);inner=edge_((.0065,.5350),(.0530,.5960),BW)
    def at(x,p,s):
        o=np.array([[s*x,CY,ZC]]);q=cast(TB,o,[[0,np.sin(p),np.cos(p)]])[0]
        if np.isnan(q).any():q=cast(T,o,[[0,np.sin(p),np.cos(p)]])[0]
        return q,un(T.near(q)[1])
    ts=np.r_[np.linspace(0,1,20),np.linspace(1,2,24)[1:],np.linspace(2,3,18)[1:]];n=len(ts);IN=[inner(t) for t in ts];EN=[eE(t) for t in ts];cw=np.clip(np.abs(ts-2)/.16,0,1)[:,None]   # 등 모서리는 각지게 둔다
    def soft(p,k=26):
        p=np.array(p,float)
        for _ in range(k):q=p.copy();q[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4;p=p+(q-p)*cw
        return p
    OT=soft([outer(t) for t in ts]);IN=np.array(IN);EN=np.array(EN)
    for A_ in(IN,EN):
        for _ in range(16):A_[1:-1]=(A_[:-2]+2*A_[1:-1]+A_[2:])/4
    def grid(vs,path,s):
        G=np.zeros((len(vs),n,3));N=np.zeros_like(G)
        for i,t in enumerate(ts):
            o=path(t) if callable(path) else path[i]
            for j,v in enumerate(vs):G[j,i],N[j,i]=at(IN[i][0]+(o[0]-IN[i][0])*v,IN[i][1]+(o[1]-IN[i][1])*v,s)
        return G,N
    vs=np.r_[0,.02,np.linspace(.10,.90,9),.97,1]
    OFF=.0036
    def whole(vs_or_d,stripe=0):
        H=[]
        for s in(1,-1):
            if stripe:
                P_=[soft([outer(t,d) for t in ts]) for d in vs_or_d];G=np.zeros((len(P_),n,3));N=np.zeros_like(G)
                for j,p in enumerate(P_):
                    for i in range(n):G[j,i],N[j,i]=at(*p[i],s)
            else:
                G,N=grid(vs_or_d,OT,s);FR=(0.,.22,.50,.78);g=np.zeros((4,n,3));nn=np.zeros_like(g)
                for i,t in enumerate(ts):
                    h=float(sm(.62,1.08,t));q,o=lq(TH(max(1.,t)));m_=np.array([s,1,1]);up=np.array([0,1.,0])
                    for j,f in enumerate(FR):
                        a,b=(np.zeros(3),np.zeros(3)) if h>=1 else at(*(EN[i]+(IN[i]-EN[i])*f),s)
                        c=(q+o*(.0030+(BW-.0030)*f)+up*(.0085*(1-f**2.2)-.0030*f))*m_;d=un(o*(.15+1.1*f)+up*(1.-.35*f))*m_
                        g[j,i]=a*(1-h)+c*h;nn[j,i]=un(b*(1-h)+d*h)
                G,N=np.concatenate([g,G]),np.concatenate([nn,N])
            H.append((G,N))
        for g,_ in H:
            for _ in range(10):q=g.copy();q[:,1:-1]=(g[:,:-2]+2*g[:,1:-1]+g[:,2:])/4;g+=(q-g)*cw[None]
        G=np.concatenate([H[1][0],H[0][0][:,::-1][:,1:]],1);N=np.concatenate([H[1][1],H[0][1][:,::-1][:,1:]],1)   # 오른쪽 앞 끝 → 등 → 왼쪽 앞 끝
        for _ in range(8):N[:,1:-1]=un(N[:,:-2]+2*N[:,1:-1]+N[:,2:]) 
        for _ in range(4):N[1:-1]=un(N[:-2]+2*N[1:-1]+N[2:])
        for _ in range(2):G[1:-1,1:-1]=(G[1:-1,:-2]+2*G[1:-1,1:-1]+G[1:-1,2:]+G[:-2,1:-1]*.0)/4
        return G,N
    G,N=whole(vs);m=G.shape[1];tt=np.r_[ts,ts[::-1][1:]]
    # 안쪽 가장자리는 티의 목단 바로 밖에 눕는다(목단 위로 접어 올리면 옆목에서 뿔처럼 섰다)
    # 목단을 파고들지 않게: 가까운 티 겉면보다 낮은 자리만 들어 올리고 결을 고른다
    tp=cKDTree(T.P)
    for _ in range(6):
        D_=np.zeros(G.shape[:2])
        for i_ in np.ndindex(D_.shape):
            c=tp.query_ball_point(G[i_],.0085)
            if c:D_[i_]=max(0,((T.P[c]-G[i_])@N[i_]).max()-(.0012 if i_[0]<9 else .0016))
        from scipy.ndimage import gaussian_filter as GF
        G=G+N*np.maximum(D_*.8,GF(D_,(1,2.0)))[...,None]
        q=G.copy();q[1:9,1:-1]=(G[1:9,:-2]+G[1:9,2:]+G[:8,1:-1]+G[2:10,1:-1]+4*G[1:9,1:-1])/8;q[0,1:-1]=(G[0,:-2]+2*G[0,1:-1]+G[0,2:])/4;G=q
    wt=lambda G:[T.wt(x) for x in G.reshape(-1,3)];G0=G.copy();G=G+N*OFF;R['깃'+tag]=out(join([sheet(G,N,wt(G0),.0030)]),T)
    S_=[];CT=(G+N*.0030)[1:-1].reshape(-1,3);tc=cKDTree(CT)
    for d in(.0075,.0145):
        g,nn=whole((d,d+.0004,d+.0016,d+.0028,d+.0032),1);q=g.reshape(-1,3);v_=nn.reshape(-1,3);e,k_=tc.query(q,8);w=1/(e+.002)**2;h_=((((CT[k_]-q[:,None])*v_[:,None]).sum(2)*w).sum(1)/w.sum(1)).reshape(g.shape[:2]+(1,))
        S_.append(sheet(g+nn*(h_+.0002),nn,wt(g),.0012))
    R['깃줄'+tag]=out(join(S_),T)
    # 스카프: 깃 끝을 모아 쥔 매듭과 두 자락
    TL=[];yk=.5340;q0,nq=T.at(1e-4,yk);nq=un(nq*[0,1,1]);w0=T.wt(q0)
    for s in(1,-1):
        g=[];nn=[]
        for v in np.r_[0,.03,np.linspace(.1,.9,11),.97,1]:
            cx=s*(.0040+.0330*v**.9);cy=yk-.0040-.0760*v;hw_=.0095+.0165*v**.8;r=[];e=[]
            for u in np.r_[-1,-.95,np.linspace(-.8,.8,7),.95,1]:
                x=cx+u*hw_;y=cy+(u*s)*-.0060*v-(1-abs(u))*.0100*sm(.80,1,v);q,a=T.at(x,y);f=.0052+(.0012 if s>0 else 0)+.0030*np.cos(u*np.pi*1.5)*(1-.55*v)+.0030*(1-v)**2;r.append(q+a*f);e.append(a)
            g.append(r);nn.append(e)
        g,nn=np.array(g),un(np.array(nn));TL.append(sheet(g,nn,[T.wt(x) for x in g.reshape(-1,3)],.0032))
    kc=q0+nq*.0125;ux=np.array([1.,0,0]);uy=np.cross(nq,ux);K=[]
    for h,q in((-.0110,.74),(-.0050,.97),(.0010,1.),(.0055,.88),(.0086,.60),(.0098,.25)):K.append(np.array([kc+nq*h+ux*np.sign(np.cos(t))*abs(np.cos(t))**.75*.0185*q*(1-.14*np.sin(t))+uy*np.sign(np.sin(t))*abs(np.sin(t))**.75*.0155*q for t in np.arange(28)/28*2*np.pi]))
    TL.append(solid(T,K,[.66,.9,1,1,1,1],w0));R['스카프'+tag]=out(join(TL),T)
    R['소매단'+tag]=out(S['cuffs'](T,cu),T);R['소매줄'+tag]=out(join(sleeve(TA,*tl,.0052)),T)
    R['밑단'+tag]=out(join([belt(TB,.0012,.0170,.0026,hem=1)]),T);R['밑단줄'+tag]=out(join([belt(TB,.0215,.0247,.0016,hem=1)]),T);return R
O={**build('긴팔티',dict(nt=44,w=.0190,out=.0040,tube=(.1790,.0386,.0374)),(.1665,.1692),''),**build('반팔티',dict(nt=44,w=.0165,out=.0040,tube=(.0970,.0386,.0414)),(.0865,.0892),'반')}
J=json.load(open(GJ));J['one']['마린복']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
