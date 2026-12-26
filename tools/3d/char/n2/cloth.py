"""윗옷(반팔·긴팔·민소매·조끼): 몸과 같은 격자 규칙. 소매는 진동 구멍에서 곧은 통으로 나온다."""
import numpy as np,json,os,sys
from body import *
from weights import *
H=os.path.dirname(os.path.abspath(__file__))
yt=np.array(YK[4:-1]);b=BODY
TEE=Torso(np.r_[.330,yt],
  np.r_[.1402,b.A(yt)+np.interp(yt,[.37,.46,.55,.63],[.0096,.0094,.0092,.0120])],
  np.r_[.1968,b.F(yt)+np.interp(yt,[.37,.46,.55,.63],[.0098,.0088,.0088,.0110])],
  np.r_[-.0020,b.B(yt)-np.interp(yt,[.37,.46,.55,.63],[.0098,.0088,.0088,.0110])],
  np.r_[2.42,b.N(yt)])
# 목둘레(2026-12-26 다시 짬): 시보리는 옷 겉면 위의 고리 O에서 살 겉면 바로 밖의 고리 T까지 이어지는 도톰한 띠. 예전 고리(neck.json)는 옆·뒤가 목 살 속에 묻혀 앞만 V자로 보였다
_SK=field(BODY,AR0,AR1,0.,True,True,neck=True);PHN=np.linspace(0,np.pi,201);_RR=np.linspace(.03,.17,1200)
def rad(f,y,ph):   # 높이 y, 방향 ph에서 겉면까지의 거리(목 축에서)
    P=np.stack([np.sin(ph)[:,None]*_RR,np.repeat(np.asarray(y)[:,None],len(_RR),1),ZC+np.cos(ph)[:,None]*_RR],-1);v=f(P.reshape(-1,3)).reshape(len(ph),-1);o=np.zeros(len(ph))
    for k in range(len(ph)):
        i=np.nonzero((v[k,:-1]<0)&(v[k,1:]>=0))[0];i=i[_RR[i]<.125]
        if len(i):i=i[-1];o[k]=_RR[i]+(_RR[1]-_RR[0])*v[k,i]/(v[k,i]-v[k,i+1])
        else:o[k]=.125
    return o
def ncurve(f,yF,yS,yB,p=2.,gap=0.):   # 앞에서 보아 둥근 U: 옆 끝(x=xS)으로 갈수록 가파르게 오른다
    y=np.where(PHN<np.pi/2,yF+(yS-yF)*np.sin(PHN)**2,yB+(yS-yB)*np.sin(PHN)**2)
    for _ in range(14 if p else 0):   # p=0: 옆 어깨에서 뾰족하지 않은 완만한 곡선(조끼)
        r=rad(f,y,PHN)+gap;x=r*np.sin(PHN);xS=x[100];u=np.clip(x/xS,0,1);w=1-(1-u**p)**(1/p);y1=np.where(PHN<=np.pi/2,yF+(yS-yF)*w,yB+(yS-yB)*w);y=y*.5+y1*.5
        for _ in range(3):y[1:-1]=(y[:-2]+2*y[1:-1]+y[2:])/4
    r=rad(f,y,PHN)+gap
    for _ in range(3):r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4
    return np.stack([r*np.sin(PHN),y,ZC+r*np.cos(PHN)],1)
NKP={'tee':((.6020,.6285,.6170),(.6155,.6425,.6345),.0024),'tank':((.5880,.6240,.6090),(.5985,.6345,.6205),.0020)}
_NKC={}
def nkrings(kind,f):
    if kind in _NKC:return _NKC[kind]
    a,b,h=NKP[kind];O=ncurve(f,*a);T=ncurve(_SK,*b,gap=.0030);d=T-O;tg=np.gradient(O,axis=0);tg[0,1:]=0;tg[-1,1:]=0;n=np.cross(d,tg);n/=np.linalg.norm(n,axis=1)[:,None];n*=np.sign((n*np.stack([np.sin(PHN),0*PHN+.5,np.cos(PHN)],1)).sum(1))[:,None]
    L=[O]+[O+d*s_+n*h*q for s_,q in((.04,.62),(.16,1.),(.50,1.15),(.84,1.),(.98,.35))]
    e=np.stack([np.sin(PHN),0*PHN,np.cos(PHN)],1);L+=[T-e*.0030-[0,.0004,0],T-e*.0065-[0,.0045,0],T-e*.0080-[0,.0110,0]];L=np.array(L);L[:,[0,-1],0]=0;_NKC[kind]=L;return L
def neck(nh,lv,kind,f):
    P=nkrings(kind,f)[lv];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);q=np.stack([np.interp(u,s,P[:,k]) for k in range(3)],1);q[[0,-1],0]=0;return q
HEM=.3540
# 오버핏 셔츠(2026-12-26 사용자 사진): 빼 입는 셔츠. 몸판은 가슴에서 밑단까지 곧게 떨어지고 엉덩이를 덮으며 옆 밑단이 둥글게 올라간다. 값은 완성 자리(체형을 입힌 뒤)에서 정하고 btG가 뺄 만큼 더해 둔다
_yo=np.array([.270,.300,.330,.370,.410,.450,.490,.520,.550,.575,.598,.617,.632,.647]);_fw=np.interp(_yo,[.215,.26,.30,.34,.36,.38,.44,.50,.57,.61,.645],[0,.0032,.0080,.0136,.0161,.0183,.0232,.0262,.0266,.0195,.004]);_fd=np.interp(_yo,[.29,.35,.42,.48,.53,.58,.63,.67],[0,.0028,.0082,.0116,.0122,.0095,.0040,0])
_ox=np.interp(_yo,[.270,.45,.50],[.1420,.1370,.1290]);_mix=sm(.585,.500,_yo);_tq=np.clip(_yo,.330,.70)
OVER=Torso(_yo,(_ox+_fw)*_mix+TEE.A(_tq)*(1-_mix),(np.interp(_yo,[.27,.45,.52],[.2030,.2000,.1960])+_fd)*_mix+TEE.F(_tq)*(1-_mix),(np.interp(_yo,[.27,.45,.52],[-.0095,-.0060,-.0020])-_fd)*_mix+TEE.B(_tq)*(1-_mix),np.full(len(_yo),2.42)*_mix+TEE.N(_tq)*(1-_mix))
OHEM=.2850;ocv=lambda x:.0260*np.clip(np.abs(x)/.148,0,1)**2.4   # 밑단: 옆이 이만큼 올라간다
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
    ov=kind[:2]=='오버';TEE=OVER if ov else globals()['TEE'];HEM=OHEM if ov else globals()['HEM']
    slv=ov or kind in('반팔티','긴팔티');vest=kind=='조끼';off=.0135 if vest else 0.;nh=40
    te={'반팔티':.1040,'긴팔티':.1790,'오버반':.1270,'오버긴':.1700}.get(kind,0);r0,r1={'반팔티':(.0386,.0414),'긴팔티':(.0386,.0374),'오버반':(.0420,.0440),'오버긴':(.0465,.0440)}.get(kind,(.05,.05))
    kf=lambda p:.016+.020*sm(-.036,.036,AX.side(p))
    if slv:f=field(TEE,r0,r1+(r1-r0)*(L_ARM/te-1),0.,False,False,yoke=(.0440,.0500) if not ov else (.0450,.0540),kb=kf)
    else:
        def f(p):
            q=p.copy();q[...,0]=np.abs(q[...,0]);return smin(TEE.d(q),capsule(q,np.array([.036,.6000,.0950]),np.array([.116,.5500 if vest else .5480,.0945]),.0430,.0420 if vest else .0375),.050 if vest else .075)-off
    ra=lambda t:r0+(r1-r0)*np.clip(t,0,None)/te if slv else 0*t+.05
    hs,ht=(10,10) if slv else (12,16);j0=(18 if ov else 12) if slv else 11;ya,yb=((.474,.588) if ov else (.492,.580)) if slv else (.482,.606) if not vest else (.474,.606)
    hem=HEM-(.004 if vest else 0);ys=np.r_[np.linspace(hem,ya,j0,endpoint=False),np.linspace(ya,yb,ht+1)];loop=None
    nk='tank' if kind=='민소매' else 'tee';n0=neck(nh,0,nk,f) if not vest else None
    if vest:   # 조끼 목둘레: 티 목보다 한 치 밖
        c=ncurve(f,.5895,.6290,.6120,0);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];u=np.linspace(0,s_[-1],nh+1);n0=np.stack([np.interp(u,s_,c[:,k]) for k in range(3)],1);n0=proj(f,n0,3);n0[[0,-1],0]=0
    if not slv:
        m=2*(hs+ht);ph=np.deg2rad(-52)-np.arange(m)*2*np.pi/m;L=np.stack([0*ph+.12,(.5485+.0520*np.sin(ph) if not vest else .5410+.0670*np.sin(ph)),.0945+(.0500 if not vest else .0560)*np.cos(ph)],1);L[:,1]+=.003*np.cos(2*ph)
        x=np.linspace(.03,.20,600)
        for k in range(m):v=f(np.stack([x,np.full(600,L[k,1]),np.full(600,L[k,2])],1));i=np.nonzero((v[:-1]<0)&(v[1:]>=0))[0];L[k,0]=min(x[i[-1]] if len(i) else .1,(.1290 if vest else .1262)+off)
        L[:,0]=np.minimum(L[:,0],((.1290 if vest else .1262)+off)*(1-sm(.545,.615,L[:,1]))+((.1130 if vest else .106)+off*.35)*sm(.545,.615,L[:,1]))   # 어깨 끝은 팔 뿌리에서 끊는다
        for _ in range(12):L=(np.roll(L,1,0)+2*L+np.roll(L,-1,0))/4
        L=proj(f,L,4);loop=L
    ts=np.linspace(.040,te,{'반팔티':6,'긴팔티':13,'오버반':7,'오버긴':12}.get(kind,0)) if slv else []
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
        e=V(G[-1]);gn=grad(f,e);gn/=np.linalg.norm(gn,axis=1)[:,None];gn[[0,-1],0]=0;tn=.0070;up_=np.array([0,1.,0])-gn*gn[:,1:2];up_/=np.linalg.norm(up_,axis=1)[:,None];up_[[0,-1],0]=0;NR=strip(G[-1],[e+up_*.0022-gn*.0010,e+up_*.0022-gn*(tn-.0016),e-gn*tn,e-gn*tn-up_*.010],'k')
    else:NR=strip(G[-1],[neck(nh,k,nk,f) for k in range(1,9)],'k')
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
    if slv:W,a=weights(X,Q,crease(f),hole,armset,tend=te-.0095,name=dict(반팔티='tee',긴팔티='long',오버반='osh',오버긴='olo')[kind])
    else:
        W,a=weights(X,Q,None);sX,sN,sW=under   # 진동 둘레는 밑에 있는 살(조끼는 티)의 무게를 그대로 받는다 — 팔을 들어도 겨드랑이 살이 옷 밖으로 나오지 않는다
        d=np.min(np.linalg.norm(X[:,None]-X[hole][None],axis=2),axis=1);dd,k=cKDTree(sX).query(X,14);w=1/(dd+.004)**2;w/=w.sum(1)[:,None];V2=(sW[k]*w[...,None]).sum(1);m=(sm(.034,.006,d) if vest else sm(.090,.070,d))[:,None];
        if vest:p23=V2[:,23].copy();V2[:,23]=0;V2+=W*p23[:,None]   # 조끼 진동 밑은 옆구리에 남는다(반사 띠가 끌려 올라가지 않게)
        W=W*(1-m)+V2*m;A_=np.array(sorted(edges(Q)))
        for _ in range(8):S=np.zeros_like(W);c_=np.zeros(len(W));np.add.at(S,A_[:,0],W[A_[:,1]]);np.add.at(S,A_[:,1],W[A_[:,0]]);np.add.at(c_,A_[:,0],1);np.add.at(c_,A_[:,1],1);W+=.5*(S/c_[:,None]-W)
    if kind=='오버반':W[:,6]+=W[:,7]*.65;W[:,7]*=.35   # 팔꿈치 위에서 끝나는 소매라 아래팔에 덜 끌린다
    if ov:   # 엉덩이를 덮는 밑단: 바지와 같은 몫으로 허벅지를 따라간다(앉거나 걸을 때 다리가 뚫지 않게). 반대쪽 다리 몫은 가운데에서 반반
        y_=X[:,1];x_=X[:,0];k_=sm(.392,.362,y_);pel=np.interp(y_,[.232,.25,.27,.29,.31,.33,.35,.37],[0,.06,.20,.39,.56,.74,.92,1.]);cn_=sm(.05,0,x_);pel=np.clip(pel+cn_*.14*sm(.235,.27,y_)*(1-pel)*2,0,1);cr_=.5+.5*sm(0,.030,x_);B_=np.zeros_like(W);B_[:,0]=pel;B_[:,13]=(1-pel)*cr_;B_[:,16]=(1-pel)*(1-cr_);am_=W[:,[6,7,8,23,25]].sum(1)[:,None];k_=k_[:,None]*(1-np.clip(am_*3,0,1));W=W*(1-k_)+B_*k_
    W=midsym(X,W)
    if ov:
        k_=(1-sm(OHEM,OHEM+.085,X[:,1]))*(X[:,1]<.40);X[:,1]+=ocv(X[:,0])*k_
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
        m=np.where(A,sm(-.004,.045,np.minimum(D,9)),0);kS=.258/(Y1-Y0)*1.06;rp[:,1]+=(yP+(dc-cP)*kS-rp[:,1])*m   # 줄 간격은 몸판과 같게(겨드랑이에서 맞춘다)
        for r in CR[1:]:
            for k,v in enumerate(r):rp[mp[v]]=rp[mp[CR[0][k]]]
    E=np.array(sorted(edges(Q)));L=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1);c=edges(Q);q=X[Q];n1=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);n2=np.cross(q[:,3]-q[:,2],q[:,1]-q[:,2])
    print(kind,'반쪽 점',n,'면',len(Q),'변',np.percentile(L*1000,[1,50,99]).round(1),'셋 이상',sum(v>2 for v in c.values()),'뒤집힘',int(((n1*n2).sum(1)<0).sum()),'목 어긋남 mm',np.abs(np.linalg.norm(dl,axis=1)).max().round(4)*1000)
    XX,(NN,PP),QQ,o,sg=mirror(X,[N,rp],Q);J,V_=pack4(W,o,sg)
    return dict(o=o,half_=(X,N,W),trunk=np.array([i not in armset for i in range(n)]),p=XX,n=NN,q=QQ,j=J,w=V_,rp=PP,dnk=dn[o],dcf=dc[o],arms=ar[o],armf=af[o],loops=dict(hem=[mp[i] for i in G[0]],cuff=[mp[i] for i in rows[-1]],neck=[mp[i] for i in G[-1]]),half=n)
