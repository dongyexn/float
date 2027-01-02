"""한복(2027-01-01, 펫 한복과 커플룩). 오버핏 몸판을 허리 위에서 잘라 짧은 저고리로 입고, 그 밑에서 부푸는 긴 치마(skirt.py '한복 치마')나 발목을 묶은 바지를 받친다.
   조각: 깃(목 뒤를 도는 한 줄)·동정·속적삼·섶선·고름·끝동·도련·색동 여섯. 결과: n1game.json one['한복']. 실행: python3 skirt.py; python3 hanbok.py"""
import sys;sys.argv=sys.argv[:1]
from onep import *
from scipy.interpolate import PchipInterpolator as PI
CR=.3860   # 여자 저고리 길이(char.js ONE.crop과 같이 고친다)
FR=[0,.03,.09,.17,.27,.40,.55,.72,.88,.98,1.]
def collar(T,W=.0300,eR=(.0060,.5340),eL=(-.0345,.5030),tail=None):   # tail: 겉깃이 밑단까지 이어질 때 지나는 점들(도복)
    """깃 한 줄: 오른쪽 앞(속) → 목 뒤 → 왼쪽 앞에서 오른 가슴까지. 안쪽 가장자리는 몸판의 목단을 덮고 그 위로 선다"""
    L=T.P[T.f[T.neck]];la=np.arctan2(L[:,0],L[:,2]-ZC);o=np.argsort(la);la,L=la[o],L[o]
    def lq(h):q=np.array([np.interp(h,np.r_[la[-1]-2*np.pi,la,la[0]+2*np.pi],np.r_[L[-1,c],L[:,c],L[0,c]]) for c in range(3)]);return q,un(np.array([q[0],0,q[2]-ZC]))
    H=.86;q0,o0=lq(H);P0=(q0+o0*.0030)[:2];up=np.array([0,1.,0]);C=[]
    def line(a,b,n,sd):   # 앞의 곧은 깃: a(목) → b(끝). 바깥은 sd 쪽 아래
        a,b=np.array(a),np.array(b);d=un(b-a);p=np.array([-d[1],d[0]]);p=p*np.sign(p[0]*sd);r=[]
        for k in np.linspace(0,1,n):
            c=a+(b-a)*k;r.append([T.at(*(c+p*W*f)) for f in FR])
        return r
    R=line([-P0[0],P0[1]],eR,20,-1)[::-1];nL=36
    if tail is None:LF=line(P0,eL,36,1)
    else:
        from scipy.interpolate import CubicSpline
        q=np.array([P0,P0+(np.array(eL)-P0)*.5,eL,*tail]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];nL=72;s_=np.linspace(0,l[-1],nL);cs=CubicSpline(l,q);cc=cs(s_);dd=un(cs(s_,1));pp=np.stack([-dd[:,1],dd[:,0]],1);pp=pp*np.sign(pp[:,:1]);TT=armsplit(T)[0]
        LF=[[(T if c[1]>.47 else TT).at(*(c+p*W*f)) for f in FR] for c,p in zip(cc,pp)]
    for h in np.linspace(-H,-2*np.pi+H,64)[1:-1]:
        q,o=lq((h+np.pi)%(2*np.pi)-np.pi);r=[]
        for f in FR:
            c=q+o*(.0030+(W-.0030)*f)+up*(.0080*(1-f**2.2)-.0020*f);n=un(o*(.15+1.1*f)+up*(1.-.35*f))
            if f>.30:x,nn=T.near(c);w=float(sm(.30,.75,f));c=c*(1-w)+x*w;n=un(n*(1-w)+nn*w)
            r.append((c,n))
        C.append(r)
    A=R+C+LF;G=np.array([[x for x,_ in r] for r in A]).transpose(1,0,2);N=un(np.array([[n for _,n in r] for r in A]).transpose(1,0,2));m=G.shape[1]
    for _ in range(10):N[:,1:-1]=un(N[:,:-2]+2*N[:,1:-1]+N[:,2:])
    # 목과 앞이 만나는 모서리를 둥글리고, 목단보다 낮은 자리는 들어 올린다
    i_=np.arange(m);w=np.maximum(np.exp(-((i_-20)/7.)**2),np.exp(-((i_-(m-nL))/7.)**2))[None,:,None];tp=cKDTree(T.P)
    from scipy.ndimage import gaussian_filter as GF
    for it in range(7):
        for _ in range(7):q=G.copy();q[:,1:-1]=(G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4;G=G+(q-G)*np.maximum(w,.15)
        D_=np.zeros(G.shape[:2])
        for a in np.ndindex(D_.shape):
            c=tp.query_ball_point(G[a],.0080)
            if c:D_[a]=max(0,((T.P[c]-G[a])@N[a]).max()-.0010)
        G=G+N*np.maximum(D_*.8,GF(D_,(1,2.)))[...,None];q=G.copy();q[1:-1]=(G[:-2]+4*G[1:-1]+G[2:])/6;G=q
    lf=(sm(m-nL+2,m-nL+14,i_)*(1 if tail is None else 1-sm(-.455,-.428,-G[5,:,1])))[None,:,None];G=G+N*(.0008+.0040*lf);return G,N,lf   # 왼쪽 깃이 오른쪽 깃 위로
def jeogori():
    T=exact(mk('오버긴'));TB,TA=armsplit(T);TF=full(mk('오버긴'));O={}
    G,N,lf=collar(T);m=G.shape[1];wt=lambda G:[T.wt(x) for x in G.reshape(-1,3)];O['깃']=out(join([sheet(G,N,wt(G),.0030)]),T)
    # 동정: 깃 안쪽 가장자리에 덧댄 흰 단. 깃과 같은 줄에서 뽑아 떠 보이지 않는다
    f=FR;k0,k1=0,m-9;g=[];nn=[]   # 속깃의 동정은 겉깃 밑으로 끝까지 들어간다(일찍 끊으면 턱이 보였다)
    for w in(-.03,-.005,.06,.16,.27,.30):
        i=int(np.clip(np.searchsorted(f,w)-1,0,len(f)-2));t=(w-f[i])/(f[i+1]-f[i]);g.append(G[i]*(1-t)+G[i+1]*t);nn.append(un(N[i]*(1-np.clip(t,0,1))+N[i+1]*np.clip(t,0,1)))
    g,nn=np.array(g)[:,k0:k1],np.array(nn)[:,k0:k1];c_=np.linspace(0,1,8)[None,:,None];g[:,-8:]=g[:1,-8:]+(g[:,-8:]-g[:1,-8:])*np.maximum(.06,1-c_**1.6)   # 겉깃 쪽 끝은 비스듬히 좁아져 사라진다
    O['동정']=out(join([sheet(g+nn*.0032,nn,wt(g),.0013)]),T)
    ys=np.linspace(.6075,.5420,14);g=[];nn=[]
    for y in ys:h=max(.003,.050*(y-.534)/.070);q=[T.at(h*k,min(y,.6035)) for k in np.linspace(-1,1,11)];g.append([x+[0,max(0,y-.6035),0] for x,_ in q]);nn.append([x for _,x in q])
    g,nn=np.array(g),np.array(nn);O['속']=out(join([sheet(g+nn*.0008,nn,wt(g),.0012)]),T)
    sx=lambda y:np.interp(y,[.30,.39,.50],[-.0640,-.0560,-.0400])
    for n,yb in(('섶',CR+.004),('섶남',.2960)):O[n]=out(join([ribbon(TB,[TB.at(sx(y),y)[0] for y in np.linspace(.4960,yb,26)],.0011,.0004,.0012)]),T)
    # 고름: 오른쪽 가슴에서 맨 한 고리와 길이가 다른 두 가닥
    def goreum(x,y,l,w=.0118,TB=TB,up=0.):
        L=[];q0,n0=TB.at(x,y)
        for j,(dx,ln,of) in enumerate(((-.0170,l[0],.0052),(.0130,l[1],.0076))):
            g=[];nn=[]
            for v in np.r_[0,.02,np.linspace(.07,.93,15),.98,1]:
                cx=x+dx*np.sin(min(1,v*1.3)*1.57);cy=y-.002-ln*v;hw=w*(.62+.50*v**.6);r=[];e=[]
                for u in(-1,-.94,-.5,0,.5,.94,1):q,b=TB.at(cx+u*hw,cy);r.append(q+b*(up+of+.0026*np.exp(-(v/.10)**2)+.0009*np.cos(u*3.1)));e.append(b)
                g.append(r);nn.append(e)
            g,nn=np.array(g),un(np.array(nn));L.append(sheet(g,nn,[TB.wt(p) for p in g.reshape(-1,3)],.0026))
        # 고: 입은 사람 왼쪽으로 눕는 한 짝. 가운데가 접혀 오목하다
        g=[];nn=[];d=np.array([np.cos(-.22),np.sin(-.22)]);p_=np.array([-d[1],d[0]])
        for v in np.r_[0,.03,np.linspace(.10,.84,11),.91,.96,.99,1]:
            hw=w*(.40+.62*np.sin(min(1,v/.62)*1.5708)**1.2)*(np.sqrt(max(0,1-((v-.70)/.30)**2)) if v>.70 else 1)+.0003;r=[];e=[]
            for u in(-1,-.94,-.6,-.2,0,.2,.6,.94,1):
                c=np.array([x,y+.001])+d*.0640*v+p_*u*hw;q,b=TB.at(*c);r.append(q+b*(up+.0060+.0072*np.sin(np.pi*min(1,v*.93+.05))**.8-.0032*np.exp(-(u/.22)**2)*(1-v)**.5));e.append(b)
            g.append(r);nn.append(e)
        g,nn=np.array(g),un(np.array(nn));L.append(sheet(g,nn,[T.wt(q0)]*g[...,0].size,.0030))
        L.append(solid(T,[q0+n0*(h+up)+np.stack([np.cos(a)*.0112*k*np.abs(np.cos(a))**-.25*.9,np.sin(a)*.0124*k,0*a],1) for h,k in((.0030,.80),(.0080,1.),(.0125,.92),(.0150,.55))for a in[np.arange(20)/20*2*np.pi+.01]],[.7,1,1,1],T.wt(q0)));return L
    R=vest(T,TB,TF);O['배자']=R['몸'];O['털']=R['털'];O['누빔']=R['누빔'];VT=R['겉'];O['고름배']=out(join(goreum(-.0040,.4620,(.1060,.0860),up=.0135)),T)
    O['고름']=out(join(goreum(-.0340,.4880,(.1040,.0860))),T);O['고름남']=out(join(goreum(-.0340,.4880,(.1180,.0960))),T)
    O['소매']=outs(stripe(T,.0620,.1500,.0012,n=22),T);O['소매위']=outs(stripe(T,.0620,.0755,.0012,n=6),T);O['끝동']=outs(stripe(T,.1490,.1755,.0030,n=9,close=1),T)
    O['도련']=out(join([belt(TB,CR-.0035,CR+.0120,.0024)]),T);O['도련남']=out(join([belt(TB,.0040,.0150,.0022,hem=1)]),T)
    e=np.linspace(.0740,.1490,7)
    for i in range(6):O['색%d'%(i+1)]=outs(stripe(T,e[i],e[i+1],.0022),T)
    return O
def fur(T,X,r,wt,closed=0,k=13,seed=1,N0=None,wd=1.,am=.26):
    """털단: 결이 고르지 않은 둥근 줄"""
    X=np.array(X);n=len(X);rg=np.random.RandomState(seed);e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];t=un(np.gradient(X,axis=0) if not closed else np.roll(X,-1,0)-np.roll(X,1,0));N=np.array([T.near(x)[1] for x in X]) if N0 is None else N0
    for _ in range(8):N=un(np.r_[N[:1],(N[:-2]+2*N[1:-1]+N[2:])/4,N[-1:]] if not closed else np.roll(N,1,0)+2*N+np.roll(N,-1,0))
    b=un(np.cross(t,N));N=un(np.cross(b,t));P=[];K=[]
    for i in range(n):
        c=(.25 if not closed and i in(0,n-1) else .78 if not closed and i in(1,n-2) else 1)
        for j in range(k):
            a=j/k*2*np.pi;q=.5+.5*np.sin(i*2.7+j*1.9)*np.sin(i*1.3-j*2.3);z=r*(.90+am*q)*c;P.append(X[i]+N[i]*(np.cos(a)*z*.92)+b[i]*(np.sin(a)*z*wd));K.append(.84+.16*q)
    Q=[[i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k] for i in range(n if closed else n-1) for j in range(k)];P=np.array(P);f=Q[len(Q)//2];c=X[(len(Q)//2)//k]
    if np.cross(P[f[2]]-P[f[0]],P[f[3]]-P[f[1]])@(P[f[0]]-c)<0:Q=[g[::-1] for g in Q]
    w=np.array([wt(x) for x in X])
    for _ in range(14 if closed else 3):w=(np.roll(w,1,0)+2*w+np.roll(w,-1,0))/4 if closed else np.r_[w[:1],(w[:-2]+2*w[1:-1]+w[2:])/4,w[-1:]]
    return P,Q,[v for v in w for _ in range(k)],K
def vest(T,TB,TF,of=.0052):
    """누비 배자: 저고리 몸통 겉면을 그대로 띄운 소매 없는 겹옷. 앞은 트이고 깃과 동정이 보이게 목을 판다. 가장자리는 모두 털단이 덮는다"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    gx=lambda y:np.interp(y,[.28,.440,.480,.520,.560,.590,.606],[.0065,.0065,.0150,.0270,.0410,.0560,.0700]);P=TB.P;I=TB.I;c=P[I].mean(1)
    # 겉 한 겹만(밑단·목의 접은 속은 뺀다)
    fn=un(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]));fn*=np.sign((fn*TB.N[I].mean(1)).sum(1))[:,None];ax=np.stack([c[:,0]*.45,np.clip(c[:,1],.30,.50),0*c[:,0]+ZC],1);outw=((c-ax)*TB.N[I].mean(1)).sum(1)>0
    L=T.P[T.f[T.neck]];la=np.arctan2(L[:,0],L[:,2]-ZC);o=np.argsort(la);la,L=la[o],L[o];lq=lambda h:np.array([np.interp(h,np.r_[la[-1]-2*np.pi,la,la[0]+2*np.pi],np.r_[L[-1,k],L[:,k],L[0,k]]) for k in range(3)])
    Ln=np.array([lq(h) for h in np.linspace(-np.pi,np.pi,160)]);dn=cKDTree(Ln).query(c)[0];fr=c[:,2]>ZC+.01
    e_=np.linspace(-np.pi,np.pi,129)[:-1];b=np.arctan2(P[:,0],P[:,2]-ZC);he=np.array([P[np.abs((b-q+np.pi)%(2*np.pi)-np.pi)<.09][:,1].min() for q in e_])
    for _ in range(12):he=(np.roll(he,1)+2*he+np.roll(he,-1))/4
    hy=lambda a:np.interp(a,np.r_[e_,np.pi],np.r_[he,he[0]])+.0110
    # 진동 둘레: 어깨 위는 x=XA 단면을 넘고, 아래는 겨드랑이 밑을 둥글게 지난다. 팔 쪽에 걸치면 팔을 들 때 네모로 끌려간다(사용자)
    XA,YM,YB=.1120,.5000,.4480
    def low_(a):return YB+(YM-YB)*np.clip(np.abs(a-np.pi/2)/AW,0,1.3)**2.0
    zf=cast(TB,[[XA,YM,ZC]],[[0,0,1.]])[0][2]-ZC;AW=np.pi/2-np.arctan2(XA,zf)
    a_=np.arctan2(np.abs(c[:,0]),c[:,2]-ZC);arm_=(np.abs(c[:,0])>.080)&np.where(c[:,1]>YM,np.abs(c[:,0])>XA,c[:,1]>low_(a_))
    k=outw&~arm_&(dn>.0245)&~(fr&(np.abs(c[:,0])<gx(c[:,1])))&(c[:,1]>hy(np.arctan2(c[:,0],c[:,2]-ZC)));F=I[k];_,lb=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(P),)*2),False);ct=np.bincount(lb[F[:,0]]);F=F[ct[lb[F[:,0]]]>200]
    u,v=np.unique(F,return_inverse=True);F=v.reshape(-1,3);N=TB.N[u];V=P[u]+N*of;W=TB.W[u] if hasattr(TB,'W') else None;wt=TB.wt
    # 누비: 세로로 난 얕은 골
    K=np.ones(len(V))
    AH=[];SN={};r=.0078
    a0=np.arctan2(gx(.3),.10);a=np.linspace(a0,2*np.pi-a0,150);d=np.stack([np.sin(a),0*a,np.cos(a)],1);y=hy((a+np.pi)%(2*np.pi)-np.pi);X=fillring(cast(TB,np.stack([0*a,y,0*a+ZC],1),d))
    for _ in range(6):X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4
    HX,HN=X+un(d)*of*.9,un(d);E0=__import__('collections').Counter(tuple(sorted(x)) for t_ in F for x in((t_[0],t_[1]),(t_[1],t_[2]),(t_[2],t_[0])));hb=np.unique(np.array([x for x,n_ in E0.items() if n_==1]));hb=hb[V[hb,1]<.345]
    n_=cKDTree(HX).query(V[hb]*[1,1,1])[1];V[hb]=np.where((np.abs(V[hb,0])<.02)[:,None]&(V[hb,2:3]>ZC)&(V[hb,1:2]>HX[n_,1:2]+.012),V[hb],HX[n_])   # 밑단 톱니도 털단 속으로
    # 진동: 몸통과 소매가 갈라지는 둘레
    from collections import Counter
    E=Counter(tuple(sorted(x)) for t_ in F for x in((t_[0],t_[1]),(t_[1],t_[2]),(t_[2],t_[0])));bd=[x for x,n_ in E.items() if n_==1];bp=np.unique(np.array(bd));bp=bp[(np.abs(V[bp,0])>.100)&(V[bp,1]>.40)]
    for sd in(1,-1):
        X=[cast(TB,[[sd*XA,YM,ZC]],[[0,np.sin(p),np.cos(p)]])[0] for p in np.linspace(0,np.pi,44)[1:-1]]
        for a in np.linspace(-np.pi/2-AW,-np.pi/2+AW,34):X.append(cast(TB,[[0,low_(-a),ZC]],[[np.sin(-a)*sd,0,np.cos(a)]])[0])
        X=fillring(np.array(X));X=X+np.array([T.near(x)[1] for x in X])*of*.8;s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[X,X[:1]],axis=0),axis=1))];X=np.stack([np.interp(np.linspace(0,s_[-1],73)[:-1],s_,np.r_[X[:,c_],X[:1,c_]]) for c_ in range(3)],1)
        for _ in range(16):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
        c0=X.mean(0);n0=un((X-c0)+np.array([sd*.02,.004,0]));print('진동',sd,X.min(0).round(3),X.max(0).round(3));AH.append(fur(T,X,r,wt,1,seed=3))
        # 잘린 톱니를 털단 가운데로 모은다: 팔을 들어도 천 조각이 털 밖으로 나오지 않는다
        b_=bp[V[bp,0]*sd>0];w_=np.array([wt(x) for x in X])
        for _ in range(14):w_=(np.roll(w_,1,0)+2*w_+np.roll(w_,-1,0))/4
        n_=cKDTree(X).query(V[b_])[1];V[b_]=X[n_];SN.update({int(a):w_[c] for a,c in zip(b_,n_)})
    W=[SN[k_] if k_ in SN else wt(x) for k_,x in enumerate(P[u])];Q=[[a_,b_,c_,c_] for a_,b_,c_ in F.tolist()];body=dict(S['pack'](V,Q,W,K));body=out(body,T)
    i_=np.array(json.loads(json.dumps(U(body['i'],'<u2').tolist()))).reshape(-1,3);i_=i_[(i_[:,0]!=i_[:,1])&(i_[:,1]!=i_[:,2])&(i_[:,0]!=i_[:,2])];body['i']=b64(i_.ravel(),'<u2')
    VT=Tee(dict(p=V.ravel(),n=N.ravel(),i=F.ravel().tolist(),j=TB.J[u].ravel(),w=TB.W[u].ravel()));VT.g=TB.g[u];VT=exact(VT)
    ST=[]   # 누빔 줄
    for h in np.linspace(.20,np.pi,15):
        for sd in((1,-1) if h<3.1 else(1,)):
            d=np.array([np.sin(h)*sd,0,np.cos(h)]);X=[]
            for y in np.arange(hy(h*sd)+.006,.640,.005):
                x=cast(TB,[[0,min(y,.50),ZC]],[un(d*.13+[0,max(0,y-.50),0])])[0]
                if np.isnan(x).any() or X and np.linalg.norm(x-X[-1])>.011 or cKDTree(Ln).query(x)[0]<.033 or abs(x[0])>.122 and x[1]>.452 or x[2]>ZC+.01 and abs(x[0])<gx(x[1])+.006:break
                X.append(x)
            if len(X)>8:ST.append(ribbon(TB,X,.0009,of+.0007,.0006))
    H=[];r=.0078;lift=lambda X:np.array([T.near(x)[0]+un(T.near(x)[1])*(of*.9) for x in X])
    hh=hy(0);ys=np.linspace(hh+.002,.590,44);f_=[TB.at(gx(y),y)[0] for y in ys];nk=[]
    for h in np.linspace(.98,2*np.pi-.98,46):
        q=lq((h+np.pi)%(2*np.pi)-np.pi);o_=un(np.array([q[0],0,q[2]-ZC]));nk.append(T.near(q+o_*.031+[0,-.004,0])[0])
    X=np.array(f_+nk+[x*[-1,1,1] for x in f_[::-1]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];X=np.stack([np.interp(np.linspace(0,s[-1],200),s,X[:,k]) for k in range(3)],1)
    for _ in range(14):X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4
    H.append(fur(T,lift(X),r,wt,seed=1))
    H.append(fur(T,HX,r,wt,seed=2,N0=HN))
    H+=AH
    return dict(몸=body,누빔=out(join(ST),T),털=out(join(H),T),겉=VT)
RT={};GA=[]
def flat(AX,t,r):a=un(AX.at(t+.004)-AX.at(t-.004));return un(r-(r@a)[:,None]*a)   # 팔 축에 똑바른 고리
def outs(L,T):   # 소매 조각: 팔 몫(g)도 무게와 같은 자리에서
    q=out(join(L),T);P=U(q['p'],'<i2').reshape(-1,3)/16384.;t=cKDTree(np.vstack([a for a,_ in GA]));g=np.concatenate([b for _,b in GA]);q['g']=b64(np.round(np.clip(g[t.query(P)[1]],0,1)*255),'u1');GA.clear();return q
def table(T,t0=.056,t1=.170,nt=39,m=48):
    """소매 겉면의 반지름표(팔 축 × 둘레). 겨드랑이처럼 몸통을 맞힌 자리는 그 둘레의 가운데 값으로 바꾸고 고르게 편다"""
    from body import AX
    from scipy.ndimage import gaussian_filter as GF
    A,B,C=(T.P[T.I[:,k]] for k in range(3));e1,e2=B-A,C-A;u=np.arange(m)/m*2*np.pi;ts=np.linspace(t0,t1,nt);R=np.full((nt,m),np.nan)
    for a_,t in enumerate(ts):
        c=AX.at(t);r=flat(AX,t,AX.ring(np.full(m,t),u,np.full(m,.02))-c)
        for b_,d in enumerate(r):
            h=np.cross(d,e2);a=(e1*h).sum(1);a=np.where(np.abs(a)<1e-12,1e-12,a);q=c-A;x=(q*h).sum(1)/a;k_=np.cross(q,e1);v=(k_@d)/a;w=(e2*k_).sum(1)/a;k=np.nonzero((x>=-1e-4)&(v>=-1e-4)&(x+v<=1+1e-4)&(w>0)&(w<.075))[0]
            if len(k):R[a_,b_]=w[k].max()
    md=np.nanmedian(R[nt//2:],0);md=np.where(np.isnan(md),np.nanmedian(md),md)
    for a_ in range(nt):R[a_]=np.where(np.isnan(R[a_])|(R[a_]>md*1.14),md*1.03,R[a_])
    F=np.fft.rfft(GF(R,(2.2,1.),mode=('nearest','wrap')),axis=1);F[:,2:]*=[.35]+[0]*(F.shape[1]-3);return ts,u,np.fft.irfft(F,m,axis=1)+.0012   # 단면은 둥글게: 몸판 소매의 밑 모서리가 남으면 팔을 들 때 띠가 V로 꺾여 보인다(사용자)
def stripe(T,t0,t1,th,n=7,close=0):
    """소매를 두르는 띠. 배래(소매 밑선)가 둥글게 처진다"""
    from body import AX
    if 'r' not in RT:RT['r']=table(T)
    ts,u,R=RT['r'];m=len(u);L=[];TA=RT.setdefault('a',armsplit(T)[1])
    for s in(1,-1):
        G=[];N=[];B0=[]
        for t in(t0,t0+.0006,*np.linspace(t0,t1,n)[1:-1],t1-.0006,t1):
            c=AX.at(t);r=flat(AX,t,AX.ring(np.full(m,t),u,np.full(m,.02))-c);g=np.array([np.interp(t,ts,R[:,k]) for k in range(m)]);B0.append((c+r*g[:,None])*[s,1,1]);ax=un(AX.at(t+.004)-AX.at(t-.004));dn=np.array([0,-1.,0]);dn=un(dn-ax*(dn@ax));g=g+.0115*np.sin(np.pi*np.clip((t-.055)/(.190-.055),0,1))**1.1*((1+r@dn)/2)
            G.append((c+r*g[:,None])*[s,1,1]);N.append(r*[s,1,1])
        if close:
            c=G[-1].mean(0);b=G[-1]-c;ax=un(AX.at(t1)-AX.at(t1-.01))*[s,1,1]
            for k,d in((.93,.0010),(.86,-.0016),(.79,-.0080),(.74,-.0160),(.60,-.0200),(.30,-.0215),(.02,-.0220)):G.append(c+b*k+ax*d);N.append(N[-1]);B0.append(B0[-1])   # 소매 속은 안감으로 막는다(색동 뒷면과 빈 속이 보였다)
        G,N=np.array(G),np.array(N);W=np.array([[TA.wt(x) for x in q] for q in B0]);tw=[t0,t0+.0006,*np.linspace(t0,t1,n)[1:-1],t1-.0006,t1]+[t1]*(7*close)
        for i,t in enumerate(tw):   # 한 고리는 한 무게로: 윗면과 밑선이 따로 움직이면 팔을 들 때 띠가 꺾인다(사용자)
            dd=float(sm(.050,.070,t));up_=W[i][N[i][:,1]>.25].mean(0);W[i]=W[i]*(1-dd)+up_*dd
        ga=np.array([[float(TA.ga(x)) for x in q] for q in B0])
        for i,t in enumerate(tw):dd=float(sm(.050,.070,t));ga[i]=ga[i]*(1-dd)+ga[i][N[i][:,1]>.25].mean()*dd
        for _ in range(8):W=(np.roll(W,1,1)+2*W+np.roll(W,-1,1))/4;ga=(np.roll(ga,1,1)+2*ga+np.roll(ga,-1,1))/4   # 겨드랑이에서 가장자리가 톱니로 서지 않게
        L.append(sheet(G,N,list(W.reshape(-1,W.shape[-1])),th,1));GA.append((np.array(L[-1][0]),ga.ravel()))   # 무게는 처지기 전 소매 자리에서: 처진 밑선은 몸통에 더 가까워 팔을 들면 늘어난다
    return L
def tape(X,N,w,th,wt):
    """세워 접은 띠(고리): 줄 X를 따라 N 방향으로 너비를 세운다"""
    n=len(X);t=un(np.gradient(X,axis=0));b=un(np.cross(t,N));P=[];K=[]
    for a,c,k in((-1,.0,.8),(-.8,1,1),(.8,1,1),(1,0,.9),(.8,-1,.8),(-.8,-1,.7)):P.append(X+N*w*a+b*th*c);K.append(np.full(n,k))
    P=np.array(P).transpose(1,0,2).reshape(-1,3);Q=[[i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j] for i in range(n-1) for j in range(6)];return P,Q,[wt]*len(P),np.array(K).T.ravel().tolist()
if __name__=='__main__':
    O=jeogori();J=json.load(open(GJ));J['one']['한복']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
