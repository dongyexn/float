"""윗옷(반팔·긴팔·민소매·조끼): 몸과 같은 격자 규칙. 소매는 진동 구멍에서 곧은 통으로 나온다."""
import numpy as np,json,os,sys
from body import *
from weights import *
H=os.path.dirname(os.path.abspath(__file__));NK=np.array(json.load(open(H+'/neck.json')))   # 목둘레 고리들(바깥 턱 밑 → 안쪽 끝), 반 바퀴 201점
yt=np.array(YK[4:-1]);b=BODY
TEE=Torso(np.r_[.330,yt],
  np.r_[.1402,b.A(yt)+np.interp(yt,[.37,.46,.55,.63],[.0096,.0094,.0092,.0120])],
  np.r_[.1968,b.F(yt)+np.interp(yt,[.37,.46,.55,.63],[.0098,.0088,.0088,.0110])],
  np.r_[-.0020,b.B(yt)-np.interp(yt,[.37,.46,.55,.63],[.0098,.0088,.0088,.0110])],
  np.r_[2.42,b.N(yt)])
def neck(nh,lv):
    P=NK[lv];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);q=np.stack([np.interp(u,s,P[:,k]) for k in range(3)],1);q[[0,-1],0]=0;return q
HEM=.3540
def geoN(X,Q):
    N=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
    for k in range(4):np.add.at(N,Q[:,k],fn)
    return N
def orientfix(X,N,Q,main):
    fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]]);ok=main[Q].all(1);flip=np.zeros(len(Q),bool);flip[ok]=(fn[ok]*N[Q[ok]].sum(1)).sum(1)<0
    from collections import deque
    em={}
    for i,q in enumerate(Q):
        for k in range(4):a,b_=q[k],q[(k+1)%4];em.setdefault((min(a,b_),max(a,b_)),[]).append((i,a<b_))
    adj=[[] for _ in Q]
    for v in em.values():
        if len(v)==2:adj[v[0][0]].append((v[1][0],v[0][1]==v[1][1]));adj[v[1][0]].append((v[0][0],v[0][1]==v[1][1]))
    seen=ok.copy();dq=deque(np.nonzero(ok)[0])
    while dq:
        i=dq.popleft()
        for j,same in adj[i]:
            if not seen[j]:flip[j]=flip[i]^same;seen[j]=1;dq.append(j)
    Q[flip]=Q[flip][:,::-1]
    return Q
def attrs(X,dn,dc,ar,af,rpy):return dict(dnk=dn,dcf=dc,arms=ar,armf=af)
Y0,Y1=.3485,.643
from scipy.spatial import cKDTree
def top(kind,under=None):
    slv=kind in('반팔티','긴팔티');vest=kind=='조끼';off=.0135 if vest else 0.;nh=40
    te={'반팔티':.1170,'긴팔티':.1790}.get(kind,0);r0,r1={'반팔티':(.0386,.0418),'긴팔티':(.0386,.0374)}.get(kind,(.05,.05))
    kf=lambda p:.016+.020*sm(-.036,.036,AX.side(p))
    if slv:f=field(TEE,r0,r1+(r1-r0)*(L_ARM/te-1),0.,False,False,yoke=(.0440,.0500),kb=kf)
    else:
        def f(p):
            q=p.copy();q[...,0]=np.abs(q[...,0]);return smin(TEE.d(q),capsule(q,np.array([.036,.6000,.0950]),np.array([.116,.5500 if vest else .5480,.0945]),.0430,.0420 if vest else .0415),.050)-off
    ra=lambda t:r0+(r1-r0)*np.clip(t,0,None)/te if slv else 0*t+.05
    hs,ht=(10,10) if slv else (12,16);j0=12 if slv else 11;ya,yb=(.492,.580) if slv else (.482,.606) if not vest else (.474,.606)
    hem=HEM-(.004 if vest else 0);ys=np.r_[np.linspace(hem,ya,j0,endpoint=False),np.linspace(ya,yb,ht+1)];loop=None
    n0=neck(nh,0)
    if vest:   # 조끼 목둘레: 티 목보다 한 치 밖
        g=n0-[0,0,ZC];r=np.hypot(g[:,0],g[:,2]);c=np.cos(np.arctan2(g[:,0],g[:,2]));n0=n0+np.stack([g[:,0]/r*.016,-.010-.034*np.clip(c,0,1)**1.5,g[:,2]/r*.016],1);n0=proj(f,n0,4);n0[[0,-1],0]=0
    if not slv:
        m=2*(hs+ht);ph=np.deg2rad(-52)-np.arange(m)*2*np.pi/m;L=np.stack([0*ph+.12,(.5485+.0520*np.sin(ph) if not vest else .5410+.0670*np.sin(ph)),.0945+(.0500 if not vest else .0560)*np.cos(ph)],1);L[:,1]+=.003*np.cos(2*ph)
        x=np.linspace(.03,.20,600)
        for k in range(m):v=f(np.stack([x,np.full(600,L[k,1]),np.full(600,L[k,2])],1));i=np.nonzero((v[:-1]<0)&(v[1:]>=0))[0];L[k,0]=min(x[i[-1]] if len(i) else .1,(.1335 if vest else .1315)+off)
        L[:,0]=np.minimum(L[:,0],((.1335 if vest else .1315)+off)*(1-sm(.545,.615,L[:,1]))+((.097 if vest else .106)+off*.35)*sm(.545,.615,L[:,1]))   # 어깨 끝은 팔 뿌리에서 끊는다
        for _ in range(12):L=(np.roll(L,1,0)+2*L+np.roll(L,-1,0))/4
        L=proj(f,L,4);loop=L
    ts=np.linspace(.040,te,{'반팔티':7,'긴팔티':13}.get(kind,0)) if slv else []
    M,G,rows,dr=grid(f,TEE,nh,hs,ys,None,ts,ra,[n0],j0=j0,upn=5 if not slv else 6,ht=ht,loop=loop)
    fix=set(G[-1])|set(G[0]) if False else set(G[-1])
    fix|=set(rows[-1]) if slv else set(rows[0])
    for i in G[0]:pass
    # 밑단은 높이만 붙잡는다: 투영 뒤 되돌림
    g0=[M.V[i].copy() for i in G[0]];gd=proj(f,np.array(g0),4);gd[:,1]=hem
    for i,q in zip(G[0],gd):M.V[i]=q
    if slv:
        PH=np.deg2rad(-45)-np.arange(len(dr))*2*np.pi/len(dr);rc0=AX.ring(te,PH,ra(te))
        for k,i in enumerate(rows[-1]):M.V[i]=rc0[k]
    fix|=set(G[0]);want={i:M.V[i].copy() for i in G[-1]}
    relax(M,f,fix)
    # 목둘레 앞 네 줄을 턱 밑 고리에 부드럽게 맞춘다
    pj=proj(f,np.array([want[i] for i in G[-1]]),5);dl=np.array([want[i] for i in G[-1]])-pj
    for a in range(1,5):
        w=sm(5,0,a)
        for k,i in enumerate(G[-1-a]):M.V[i]=M.V[i]+dl[k]*w
    # 접힌 단
    def strip(prev,ringsP,tag):
        out=[prev]
        for P in ringsP:
            r=[M.add(q,tag) for q in P];cl=len(prev)
            for k in range(cl if tag=='c' else cl-1):M.Q.append([prev[k],prev[(k+1)%cl],r[(k+1)%cl],r[k]])
            prev=r;out.append(r)
        return out
    V=lambda r:np.array([M.V[i] for i in r]);th=.006 if not vest else .0105
    h=V(G[0]);gn=grad(f,h);gn[:,1]=0;gn/=np.linalg.norm(gn,axis=1)[:,None];gn[[0,-1],0]=0;HR_=strip(G[0],[h-gn*.0012-[0,.0016,0],h-gn*(th-.0012)-[0,.0016,0],h-gn*th+[0,.0008,0],h-gn*th+[0,.013,0]],'b')
    if slv:
        rc=lambda t,d:AX.ring(t,PH,ra(te)-d);CR=strip(rows[-1],[rc(te+.0016,.0012),rc(te+.0016,.0050),rc(te-.0006,.0064),rc(te-.014,.0064)],'c')
    else:
        e=V(rows[0]);c0=e.mean(0);gn=grad(f,e);gn/=np.linalg.norm(gn,axis=1)[:,None];inr=np.roll(e,-1,0)-np.roll(e,1,0);inr=np.cross(inr,gn);inr/=np.linalg.norm(inr,axis=1)[:,None];inr*=np.sign(((c0-e)*inr).sum(1))[:,None]
        CR=strip(rows[0],[e+inr*.0016-gn*.0012,e+inr*.0016-gn*(th-.0014),e-gn*th,e-inr*.010-gn*th],'c')
    if vest:
        e=V(G[-1]);gn=grad(f,e);gn/=np.linalg.norm(gn,axis=1)[:,None];gn[[0,-1],0]=0;NR=strip(G[-1],[e+[0,.0016,0]-gn*.0012,e+[0,.0016,0]-gn*(th-.0014),e-gn*th,e-gn*th-[0,.010,0]],'k')
    else:NR=strip(G[-1],[neck(nh,k) for k in range(1,len(NK))],'k')
    used=sorted({i for q in M.Q for i in q});mp={k:i for i,k in enumerate(used)};X=np.array([M.V[i] for i in used]);Q=np.array([[mp[i] for i in q] for q in M.Q]);tag=[M.tag[i] for i in used]
    N=grad(f,X);gl=np.linalg.norm(N,axis=1);N/=gl[:,None]+1e-12
    # 방향: 겉은 식의 기울기, 접힌 단은 이웃에서 이어받는다
    main=np.array([t[0] in 'thna' for t in tag]);Q=orientfix(X,N,np.array(Q),main)
    # 면 방향: 접힌 단 둘레는 모양에서
    gN=geoN(X,Q);mid=X[:,0]<1e-5;gN[mid,0]=0;gN/=np.linalg.norm(gN,axis=1)[:,None]+1e-12;ed={mp[i] for r in(G[0],G[-1],rows[-1]) for i in r}
    near=np.array([(not main[i]) or i in ed or tag[i]=='n' for i in range(len(X))])
    for a in range(1,4):near|=np.isin(np.arange(len(X)),[mp[i] for i in G[-1-a]])
    N=np.where(near[:,None],gN,N)
    # 무게
    armset={i for i,t in enumerate(tag) if t[0]=='a' or(t=='c' and slv)};hole=[mp[i] for i in rows[0]]
    if slv:W,a=weights(X,Q,crease(f),hole,armset,tend=te-.0095,name=dict(반팔티='tee',긴팔티='long')[kind])
    else:
        W,a=weights(X,Q,None);sX,sN,sW=under   # 진동 둘레는 밑에 있는 살(조끼는 티)의 무게를 그대로 받는다 — 팔을 들어도 겨드랑이 살이 옷 밖으로 나오지 않는다
        d=np.min(np.linalg.norm(X[:,None]-X[hole][None],axis=2),axis=1);dd,k=cKDTree(sX).query(X,14);w=1/(dd+.004)**2;w/=w.sum(1)[:,None];V2=(sW[k]*w[...,None]).sum(1);m=(sm(.034,.006,d) if vest else sm(.090,.070,d))[:,None];
        if vest:p23=V2[:,23].copy();V2[:,23]=0;V2+=W*p23[:,None]   # 조끼 진동 밑은 옆구리에 남는다(반사 띠가 끌려 올라가지 않게)
        W=W*(1-m)+V2*m;A_=np.array(sorted(edges(Q)))
        for _ in range(8):S=np.zeros_like(W);c_=np.zeros(len(W));np.add.at(S,A_[:,0],W[A_[:,1]]);np.add.at(S,A_[:,1],W[A_[:,0]]);np.add.at(c_,A_[:,0],1);np.add.at(c_,A_[:,1],1);W+=.5*(S/c_[:,None]-W)
    W=midsym(X,W)
    # 접힌 단은 겉 고리의 무게를 그대로
    for R in(HR_,CR,NR):
        for r in R[1:]:
            for k,i in enumerate(r):W[mp[i]]=W[mp[R[0][k]]]
    # 칠 자리
    n=len(X);t,rr_=AX.q(X);y,x,z=X[:,1],X[:,0],X[:,2];dn=np.full(n,.05);
    lv=np.zeros(n)
    for v in G[-1]:dn[mp[v]]=.0185
    for a_ in range(1,5):
        for v in G[-1-a_]:dn[mp[v]]=.0185+.012*a_
    for r in NR[1:]:
        for v in r:dn[mp[v]]=.010
    dc=np.full(n,.2);ar=np.full(n,1.5);af=np.zeros(n);pit=np.array(pitpt(TEE,ra)[:2]);nA=np.array([.050,.640]);dv=(pit-nA)/np.linalg.norm(pit-nA);ln=(x-nA[0])*-dv[1]+(y-nA[1])*dv[0]   # 목 → 겨드랑이 선(+ 팔 쪽)
    ln=np.abs(ln)*np.sign(ln)
    if slv:
        A=np.array([i in armset for i in range(n)]);dc=te-t;dc[~A]=np.maximum(dc[~A],.03)
        for r in CR[1:]:
            for v in r:dc[mp[v]]=0.
        # 래글런: 목에서 겨드랑이까지 한 선. 겨드랑이 밑은 소매 구멍 둘레
        D=np.full(n,9.);hv=X[hole]
        for i in range(n):D[i]=np.min(np.linalg.norm(hv-X[i],axis=1))
        q=X.copy();cr=(TEE.d(q)-(rr_-(r0+(r1-r0)*np.clip(t,0,None)/te)))*.62;cr=np.where(A&(D>.02),np.maximum(cr,D),cr)   # 팔통과 몸통이 만나는 골(+ 팔 쪽)
        w=sm(pit[1]-.012,pit[1]+.055,y);rg=ln*w+(cr+.007)*(1-w);rg=np.where(A&(D>.025),np.maximum(rg,.02),rg);af=.5+8*np.clip(rg,-.06,.06);ar=2+np.clip(rg,-.5,.5)
    else:
        P=X[[mp[i] for i in rows[0]]];ar=2-np.min(np.linalg.norm(X[:,None]-P[None],axis=2),axis=1)
        for r in CR[1:]:
            for v in r:ar[mp[v]]=2.
    rp=np.stack([x*1.14,.256+(y-Y0)/(Y1-Y0)*.258,z],1)
    if slv:   # 줄무늬: 소매는 팔을 가로지르고 진동에서 몸판 줄과 이어진다
        yS=.256+(.594-Y0)/(Y1-Y0)*.258;yP=.256+(pit[1]-Y0)/(Y1-Y0)*.258;cS=te-AX.q(np.array([[.128,.594,.0945]]))[0][0]-.012;cP=te-AX.q(np.array([[pit[0],pit[1],.0945]]))[0][0]-.020
        m=np.where(A,sm(-.004,.045,np.minimum(D,9)),0);rp[:,1]+=(yS+(dc-cS)*(yS-yP)/(cS-cP)-rp[:,1])*m
        for r in CR[1:]:
            for k,v in enumerate(r):rp[mp[v]]=rp[mp[CR[0][k]]]
    E=np.array(sorted(edges(Q)));L=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1);c=edges(Q);q=X[Q];n1=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);n2=np.cross(q[:,3]-q[:,2],q[:,1]-q[:,2])
    print(kind,'반쪽 점',n,'면',len(Q),'변',np.percentile(L*1000,[1,50,99]).round(1),'셋 이상',sum(v>2 for v in c.values()),'뒤집힘',int(((n1*n2).sum(1)<0).sum()),'목 어긋남 mm',np.abs(np.linalg.norm(dl,axis=1)).max().round(4)*1000)
    XX,(NN,PP),QQ,o,sg=mirror(X,[N,rp],Q);J,V_=pack4(W,o,sg)
    return dict(o=o,half_=(X,N,W),trunk=np.array([i not in armset for i in range(n)]),p=XX,n=NN,q=QQ,j=J,w=V_,rp=PP,dnk=dn[o],dcf=dc[o],arms=ar[o],armf=af[o],loops=dict(hem=[mp[i] for i in G[0]],cuff=[mp[i] for i in rows[-1]],neck=[mp[i] for i in G[-1]]),half=n)
