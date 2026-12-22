"""윗옷: 몸 격자의 칸·가중치를 그대로 쓰고 겉면만 띄운다 → 어떤 자세에서도 살이 옷을 뚫지 않는다"""
import pickle,json,numpy as np
import body2 as b2
from body2 import O_,Rf,ZC,ss,s5,AD,AX0,NR,NFAN,I0,I1,J0
from scipy.spatial import cKDTree
def drape(y,th,e,yt=.40,fl=.004):
    """단면 반지름: 가슴·배에서 가장 튀어나온 만큼을 유지하며 곧게 떨어진다"""
    ys=np.linspace(0,1,14)[:,None]*(np.maximum(yt-y,0))[None]+y[None];R=Rf(ys,np.broadcast_to(th,ys.shape)).max(0)
    return R+e+fl*ss(.33,.254,y)
YM=np.array([.254,.270,.286,.302,.318,.334])
def top(B,K,e=.0095,eT=(.0100,.0130),rim=True,roll=False,JH=2,yh=.254,neck=0,sleeve=True,TK=1,LT=False):
    X,A,I,rows,cs=B['X'],B['A'],B['I'],B['rows'],B['cs'];JN=B['JN']-neck;S=B['S'];V=[];W=[];T=[];idm={}
    def put(v,p,**k):V.append(np.array(p,float));W.append(A[v]);T.append(dict(dict(v=v,dn=9.,dc=.3,l=-1.,af=0.),**k));return len(V)-1
    per=set(rows[0]);nrm={}
    N=vnorm(X,B['Q'])
    # 목선까지 거리(고리별 누적)
    for j in range(JH,JN+1):
        for i in range(I.shape[1]):
            v=I[j,i]
            if v<0 or v in idm:continue
            p=X[v].copy();th=np.arctan2(p[0],p[2]-ZC);y=p[1]
            if j==JH:y=yh
            a=p+N[v]*np.interp(y,[.40,.455,.485],[e,e*.85,e*.62])
            r=drape(np.array([y]),np.array([th]),e)[0];b=np.array([r*np.sin(th),y,ZC+r*np.cos(th)])
            k=ss(.42,.345,y) if v not in per else ss(.40,.33,y)*.6
            q=a*(1-k)+b*k
            if S[v]:q[0]=0
            idm[v]=put(v,q)
    # 소매
    SR=[[idm.get(v) for v in rows[0]]];Lr=B['L']
    if sleeve:
        for k in range(1,K+1):
            u=k/K;ek=eT[0]+(eT[1]-eT[0])*ss(0,1,u);c=cs[k];r=[]
            for m,v in enumerate(rows[k]):
                d=X[v]-c;l=np.linalg.norm(d);d/=l;n_=np.array([AD[1],-AD[0],0])*-1;o_=d@n_;q=c+d*(l+ek*(.72+.28*o_));r.append(put(v,q,l=Lr[k],af=1.,dc=Lr[K]-Lr[k]))
            SR.append(r)
        for m,i in enumerate(SR[0]):T[i].update(l=0.,af=.5)
    F=[]
    for q,t in zip(B['Q'],B['QT']):
        if t[0]=='t' and JH<=t[1]<JN and all(v in idm for v in q):F.append([idm[v] for v in q])
        if sleeve and t[0]=='a' and t[1]<K:F.append([SR[t[1]][t[2]],SR[t[1]][(t[2]+1)%NR],SR[t[1]+1][(t[2]+1)%NR],SR[t[1]+1][t[2]]])
    # 고르게(겨드랑이 이음만 살짝)
    P=np.array(V);E=edges(F);w=np.zeros(len(P))
    for i,t in enumerate(T):
        v=t['v'];y=X[v][1]
        if v in per:w[i]=.8
        elif t['l']>0:w[i]=max(0,.8-t['l']/.05)
        elif I0-3<=np.where(I==v)[1][0]<=I1+3 and y>.32:w[i]=.55
    sm=np.array([S[t['v']] for t in T])
    for it in range(16):
        Sx=np.zeros_like(P);C=np.zeros(len(P));np.add.at(Sx,E[:,0],P[E[:,1]]);np.add.at(Sx,E[:,1],P[E[:,0]]);np.add.at(C,E[:,0],1);np.add.at(C,E[:,1],1);lam=.5 if it%2==0 else -.52;P=P+lam*w[:,None]*(Sx/C[:,None]-P)*(~sm)[:,None]
    if sleeve:   # 겨드랑이 축을 넘어가면 칸이 뒤집힌다(팔을 들면 밝은 조각으로 보임) → 축 위쪽으로 부드럽게 붙잡는다
        for k in range(1,min(K,NFAN)+1):
            up=cs[k]-O_;up[2]=0;up/=np.linalg.norm(up)
            for i in SR[k]:
                h=(P[i]-O_)@up
                hb=(X[T[i]['v']]-O_)@up
                if k>=K-1 and h<.006:P[i]+=up*(min(.0008+.0022*np.log1p(np.exp((h-.0008)/.0022)),hb-.0012)-h)   # 소매 끝은 살 바깥에
                elif h<.006:P[i]+=up*(.0008+.0022*np.log1p(np.exp((h-.0008)/.0022))-h)
    V=list(P)
    # 목선 거리
    nl=np.array([V[idm[v]] for v in I[JN]]);seg=np.concatenate([nl[:-1]+(nl[1:]-nl[:-1])*t for t in np.linspace(0,1,12)]);tr=cKDTree(seg);d,_=tr.query(np.array(V))
    for i,t in enumerate(T):t['dn']=d[i]
    # 단: 두께 있는 접단
    def lip(ring,ins,back,wrap,FL=False,WB=None):
        o=[]
        for a,b,c in((.0022*TK,.0016,0),(.0050*TK,.0010,1),(.0066*TK,.0110 if WB is None else .0045,2)):
            r=[]
            for m_,i in enumerate(ring):
                v=V[i];q=v+ins(v)*a+back(v)*(b if c==2 else -b*(1 if c==0 else .2));
                r.append(len(V));V.append(q);W.append(WB[m_] if WB is not None and c==2 else W[i]);T.append(dict(T[i]))
            o.append(r)
        L=[ring]+o;n=len(ring)
        for a,b in zip(L,L[1:]):
            for m in range(n if wrap else n-1):F.append(['L']+([a[m],a[(m+1)%n],b[(m+1)%n],b[m]] if FL else [a[m],b[m],b[(m+1)%n],a[(m+1)%n]]))
    hem=[idm[v] for v in I[JH]];z=np.array([0,1.,0])
    def inh(v):d=np.array([-v[0],0,ZC-v[2]]);return d/np.linalg.norm(d)
    if rim:
        lip(hem,inh,lambda v:z,False)
        nr=[idm[v] for v in I[JN]]
        def inn(v):d=np.array([-v[0],.10,.083-v[2]]);return d/np.linalg.norm(d)
        lip(nr[::-1],inn,lambda v:-z*.9,False)
        if sleeve:
            c=cs[K];n=cs[K]-cs[K-1];n/=np.linalg.norm(n)
            def inc(v):d=c-v;d-=n*(d@n);return d/np.linalg.norm(d)
            if roll:   # 걷어 올린 단: 밖으로 접혀 소매를 덮는 띠
                r0=SR[-1];Lz=[r0]
                for a,b in((-.0045,.0020),(-.0085,-.0010),(-.0088,-.0120),(-.0080,-.0225),(-.0050,-.0250),(-.0005,-.0245)):
                    r=[]
                    for i in r0:v=V[i];r.append(len(V));V.append(v+inc(v)*a+n*b);W.append(W[i]);T.append(dict(T[i],dc=.3))
                    Lz.append(r)
                for a,b in zip(Lz,Lz[1:]):
                    for m in range(NR):F.append(['L',b[m],b[(m+1)%NR],a[(m+1)%NR],a[m]][:1]+[a[m],b[m],b[(m+1)%NR],a[(m+1)%NR]])
            Ls=Lr[K]-.0045;kb=max(1,int(np.searchsorted(Lr,Ls)));tb=(Ls-Lr[kb-1])/(Lr[kb]-Lr[kb-1]);WB=[A[a]*(1-tb)+A[b]*tb for a,b in zip(rows[kb-1],rows[kb])]   # 안단은 그 자리 소매와 같이 움직인다
            lip(SR[-1],inc,lambda v:-n,True,True,WB)
        else:   # 민소매 진동: 안으로 말린 단
            r=[idm[v] for v in rows[0]];cc=cs[0]
            def ina(v):d=cc-v;d[0]*=.2;d-=0;return d/np.linalg.norm(d)
            nn=np.array([.968,.25,0]);lip(r,lambda v:ina(v),lambda v:-nn,True,LT)
    # 안쪽 접단 면의 방향을 겉과 맞춘다
    F2=[]
    for f in F:F2.append(f[1:] if f[0]=='L' else f)
    P=np.array(V);W=np.array(W);S2=np.array([S[t['v']] for t in T]);P[S2,0]=0
    return dict(P=P,Q=np.array(F2),A=W,S=S2,T=T,JN=JN,K=K if sleeve else 0,idm=idm)
def edges(F):
    s=set()
    for f in F:
        for k in range(4):a,b=f[k],f[(k+1)%4];s.add((min(a,b),max(a,b)))
    return np.array(sorted(s))
def vnorm(X,Q):
    n=np.zeros_like(X);Q=np.asarray(Q);t=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
    for k in range(4):np.add.at(n,Q[:,k],t)
    # 이음선: 거울
    n[np.abs(X[:,0])<1e-6,0]=0;return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def full(C):
    X,Q,A,_=b2.mirror(C['P'],C['Q'],C['A'],C['S']);return X,Q,A
def tris(Q):Q=np.asarray(Q);return np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
def sample(P,T,n=160000,seed=1):
    r=np.random.default_rng(seed);a=P[T[:,0]];u=P[T[:,1]]-a;v=P[T[:,2]]-a;N=np.cross(u,v);s=np.linalg.norm(N,axis=1);k=r.choice(len(T),n,p=s/s.sum());x,y=r.random(n),r.random(n);m=x+y>1;x[m],y[m]=1-x[m],1-y[m];return a[k]+u[k]*x[:,None]+v[k]*y[:,None],N[k]/s[k][:,None],k
def onshell(F,p,e,it=10):
    """몸 겉면에서 e만큼 띄운 자리로"""
    p=p.copy();e=np.broadcast_to(e,len(p))
    for _ in range(it):
        g=F.grad(p);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;p-=g*np.clip(F(p)*-1-e,-.006,.006)[:,None]*-1
    return p
def shirt(B,C):
    """셔츠 덧파츠를 새 겉면 위에 직접 만든다: 깃(받침+접힌 깃잎, 두께 있음) · 앞단 · 단추 — 전부 사각형"""
    F=b2.loadF();S=C['셔츠'];X,Q,A=full(S);tr=cKDTree(X);I=B['I'];h=np.array([S['P'][S['idm'][v]] for v in I[S['JN']]]);th=np.arctan2(h[:,0],h[:,2]-.083);hr=np.hypot(h[:,0],h[:,2]-.083);out={}
    rn=lambda f:np.interp(f,th,hr);yn=lambda f:np.interp(f,th,h[:,1])
    def wts(P):d,i=tr.query(P,4);w=1/(d+1e-4);return (A[i]*(w/w.sum(1)[:,None])[:,:,None]).sum(1)
    def fin(P,Q,kk):
        P=np.array(P);n=len(P);return dict(P=np.concatenate([P,P*[-1,1,1]]),Q=np.concatenate([Q,np.array(Q)[:,::-1]+n]),A=wts(np.concatenate([P,P*[-1,1,1]])),kk=np.concatenate([kk,kk]))
    # ---- 깃
    nu=30;u=np.linspace(0,1,nu+1)**1.15;LF=.047;LB=.036
    L=LB+(LF-LB)*(1-ss(0,.55,u));L=L*(1-.30*np.clip(1-u/.075,0,1)**2)
    sl=np.r_[0,.10,.24,.42,.62,.82,.95,1.];G=[];K=[]
    def pt(ui,Li,s,lift,rin=0,up=0):
        f0=.055+3.0*s;f=f0+(np.pi-f0)*ui;d=np.array([np.sin(f),0,np.cos(f)]);p=np.array([0,yn(f),.083])+d*(rn(f)+s+rin);return p,f
    e0=.0108
    prof=[]
    for t in(-.0005,.006,.0115):prof.append(('st',t))          # 받침 안쪽(위로)
    prof+=[('top',0),('top',1)]
    for s in sl[1:]:prof.append(('lf',s))
    for s in(.985,.80,.50,.2):prof.append(('un',s))
    for k,(ty,t) in enumerate(prof):
        R=[]
        for ui,Li in zip(u,L):
            if ty=='st':p,f=pt(ui,Li,0,0,-.0035-.001*(t/.0115));p[1]+=t+.0005;R.append(p)
            elif ty=='top':p,f=pt(ui,Li,0,0,(-.0025,.0025)[t]);p[1]+=(.0150,.0148)[t];R.append(p)
            else:
                s=t*Li;p,f=pt(ui,Li,s,0);R.append(p)
        R=np.array(R)
        if ty in('lf','un'):
            s=t*L;roll=.0125*np.exp(-(s/.0135)**1.6)
            lift=e0+(.0072 if ty=='lf' else .0038)+roll+(.0006 if ty=='lf' else 0)*np.sin(np.pi*t)
            if t>=.985 and ty=='lf':lift=e0+.0052
            R=onshell(F,R,lift)
        G.append(R);K.append(np.full(nu+1,{'st':.80,'top':.97,'lf':1.,'un':.72}[ty]))
    G=np.array(G);m,n=G.shape[:2];id_=lambda a,b:a*n+b;QQ=[]
    for a in range(m-1):
        for b_ in range(n-1):QQ.append([id_(a,b_),id_(a+1,b_),id_(a+1,b_+1),id_(a,b_+1)])
    # 앞 끝 마감: 윗면과 아랫면을 잇는다
    lf=[k for k,(ty,t) in enumerate(prof) if ty=='lf'];un=[k for k,(ty,t) in enumerate(prof) if ty=='un'][::-1]
    a_=[prof.index(('top',1))]+lf;b_=un
    top_=[id_(k,0) for k in a_];bot=[id_(k,0) for k in b_]
    im=lambda q:[q]
    # 위 8점 ↔ 아래 4점: 가까운 것끼리 잇는다
    P0=G.reshape(-1,3);mt=[min(bot,key=lambda q:np.linalg.norm(P0[q]-P0[t])) for t in top_]
    for x0,x1,y0,y1 in zip(top_,top_[1:],mt,mt[1:]):QQ.append([x0,y0,y1,x1])
    out['파자마_collar']=fin(P0,np.array(QQ),np.concatenate(K))
    # ---- 앞단
    ny=22;yy=np.linspace(.2548,yn(0.)+.0015,ny);xs=[0,.0060,.0098,.0112,.0114];ls=[.0032,.0032,.0028,.0012,-.0006];P=[];K=[]
    shell=lambda x,y:None
    fr=X[(np.abs(X[:,0])<.03)&(X[:,2]>.1)];from scipy.interpolate import LinearNDInterpolator as LN
    zi=LN(fr[:,:2],fr[:,2]);oy=lambda y:np.clip(y,fr[:,1].min()+1e-4,fr[np.abs(fr[:,0])<1e-6][:,1].max()-1e-3)
    zf=lambda x,y:zi(np.c_[np.broadcast_to(x,np.shape(y)),oy(y)])
    for x,l in zip(xs,ls):
        z=zf(max(x,1e-5),yy);dz=np.gradient(z,yy);n_=np.stack([0*z,-dz,np.ones_like(z)],1);n_/=np.linalg.norm(n_,axis=1)[:,None];P.append(np.stack([np.full(ny,x),yy,z],1)+n_*l);K.append(np.full(ny,1. if x<.0105 else .80))
    # 위·아래 끝은 겉면으로 내려 붙인다
    P=np.array(P);QQ=[]
    for a in range(len(xs)-1):
        for b_ in range(ny-1):QQ.append([a*ny+b_,(a+1)*ny+b_,(a+1)*ny+b_+1,a*ny+b_+1])
    out['파자마_placket']=fin(P.reshape(-1,3),np.array(QQ),np.concatenate(K))
    # ---- 단추: 둥근 원판(가운데 살짝 오목)
    P=[];QQ=[];K=[];y0,y1=.2548,yn(0.);NB=20;rp=[(0,.0030),(.0040,.0030),(.0060,.0040),(.0078,.0040),(.0089,.0028),(.0090,.0008),(.0086,-.001)]
    for f in(.17,.49,.81):
        y=y0+(y1-y0)*f;z=float(zf(1e-5,np.array([y]))[0]);dz=float((zf(1e-5,np.array([y+.004]))-zf(1e-5,np.array([y-.004])))[0]/.008);nv=np.array([0,-dz,1]);nv/=np.linalg.norm(nv);t2=np.array([0,nv[2],-nv[1]]);c=np.array([0,y,z])+nv*.0030;base=len(P)
        for r,hh in rp[1:]:
            for k in range(NB):a=2*np.pi*k/NB;P.append(c+np.array([1,0,0])*r*np.cos(a)+t2*r*np.sin(a)+nv*hh);K.append(1. if hh>.002 else .78)
        for a in range(len(rp)-2):
            for k in range(NB):QQ.append([base+a*NB+k,base+(a+1)*NB+k,base+(a+1)*NB+(k+1)%NB,base+a*NB+(k+1)%NB])
        for k in range(0,NB//2-1):  # 가운데 덮개(사각형 띠)
            i=lambda q:base+q%NB
            QQ.append([i(k),i(k+1),i(NB-1-k-1),i(NB-1-k)])
    P=np.array(P);out['단추']=dict(P=P,Q=np.array(QQ),A=wts(P),kk=np.array(K))
    C['셔츠파츠']=out
if __name__=='__main__':
    B=pickle.load(open('B.pkl','rb'));C={}
    C['반팔티']=top(B,10);C['긴팔티']=top(B,16,eT=(.0100,.0100));C['민소매']=top(B,0,sleeve=False,LT=True);C['셔츠']=top(B,11,e=.0108,eT=(.0110,.0150),roll=True)
    C['조끼']=top(B,0,sleeve=False,e=.0200,TK=1.7,LT=True);C['조끼']['JN']=C['민소매']['JN'];shirt(B,C)
    pickle.dump(C,open('C.pkl','wb'));print({k:len(v['P']) for k,v in C.items() if 'P' in v})
