"""바시티 자켓(아우터, 2026-12-27). 티 위에 덧입는 앞 열린 겉옷: 몸판(오버핏·짧은 기장) + 시보리(목·소매·밑단) + 어깨 흰 띠.
   겉면은 옷과 같은 식(body.field)·같은 격자(body.grid). 앞 가운데 줄을 좌우로 벌려 연 뒤, 바깥 겹과 안 겹을 둘레 한 줄(밑단→앞단→목)로 잇는다.
   무게는 티와 같은 식(weights.py)을 자켓 모양에서 다시 풀고, 보조 뼈 움직임은 몸의 것(n2.arm)을 그대로 쓴다. 결과: char/n1game.json의 outer. 실행: python3 jacket.py (무게 다듬기에 torch 필요, 모양이 같으면 smooth_cache.npz에서 읽는다)"""
import numpy as np,json,os,base64,sys
from scipy.spatial import cKDTree
from body import *
from weights import FL,midsym,pack4
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json'
P_=dict(hem=.3330,rib=.3560,open=[(.33,.0400),(.38,.0370),(.50,.0310),(.60,.0270),(.66,.0250)],th=.0052,sl=.0445,cuff=.0405,te=.1815,cl=.0225)
import cloth as C
T0=C.TEE;_y=np.array([.300,.330,.350,.3565,.3610,.3680,.3800,.4000,.4300,.4600,.4900,.5200,.5500,.5750,.5980,.6170,.6320,.6470])
_b=np.interp(_y,[.33,.3565,.3610,.3680,.380,.40,.46,.55,.60,.65],[.0120,.0120,.0165,.0215,.0235,.0235,.0205,.0150,.0110,.0090])
_ba=_b-.008*np.exp(-((_y-.51)/.055)**2)   # 겨드랑이 높이의 옆 품만(앞뒤까지 줄이면 빼 입은 셔츠가 가슴을 뚫는다) 줄여 골을 올린다: 골이 낮으면 소매 밑면이 옆구리에 붙은 채 팔꿈치까지 이어져 팔을 굽힐 때 뒤집힌다
_t=np.clip(_y,.345,.70)
JK=Torso(_y,T0.A(_t)+_ba*.92,T0.F(_t)+_b*.80,T0.B(_t)-_b*.72,np.full(len(_y),2.45))
def geoN(X,Q):
    N=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
    for k in range(4):np.add.at(N,Q[:,k],fn)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
LOOPN=14;PITN=16   # 40이면 띠에 가시가 돋는다
BAND=dict(xt=.1265,y1=.530,e=.034,w=(.0165,.0125,.0065),off=(0.,-.0010,-.0035),
    vis=((0,.20,.42,.60,.74,.86,1.),(.0165,.0162,.0128,.0085,.0050,.0026,.0014)))   # 띠: 어깨 위 자리, 겨드랑이로 꺾이는 높이·부드러움, 반폭(어깨 위·가슴·겨드랑이), 몸판 쪽으로 미는 양
def bandloops(f,m):
    """어깨 띠의 세 고리(몸판 쪽 끝·가운데·소매 쪽 끝). 진동선 = 면 x=c(y)가 자켓 겉면과 만나는 닫힌 선.
    c는 어깨 끝에서 곧게 내려와 겨드랑이 골(P0)을 정확히 지난다 — 골을 비켜 가면 띠가 겨드랑이에서 끊기거나 소매 밑으로 번진다"""
    import weights as WT
    B=BAND;xp,yp=WT.crease(f).P0;g=lambda y:(B['y1']-y)+np.hypot(B['y1']-y,B['e']);k=(xp-B['xt'])/g(yp);c=lambda y:B['xt']+k*g(y)
    th=np.linspace(0,2*np.pi,721)[:-1];r=np.linspace(.01,.16,1500);y0,z0=(yp+.615)/2,HC[2];L=[]
    for a in th:   # a=0 위, π 겨드랑이
        y=y0+np.cos(a)*r;z=z0+np.sin(a)*r;v=f(np.stack([c(y),y,z],1));q=np.nonzero((v[:-1]<0)&(v[1:]>=0))[0];q=q[0] if len(q) else 0;t=r[q]+(r[1]-r[0])*v[q]/(v[q]-v[q+1]);L.append([c(y0+np.cos(a)*t),y0+np.cos(a)*t,z0+np.sin(a)*t])
    L=np.array(L);sm_=lambda A,n:[A:=(np.roll(A,1,0)+2*A+np.roll(A,-1,0))/4 for _ in range(n)][-1];L=sm_(L,20);L=proj(f,L,2)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([L,L[:1]]),axis=0),axis=1))];s0=s[np.argmin(np.abs(th-np.deg2rad(135)))]   # 격자 구멍의 첫 모서리(앞 아래)
    # 구멍 둘레 번호는 앞 아래 → 뒤 아래 → 뒤 위 → 앞 위로 돈다
    u=(s0+np.arange(m)*s[-1]/m)%s[-1];LL=np.vstack([L,L[:1]]);tt=np.r_[th,2*np.pi];P=np.stack([np.interp(u,s,LL[:,q]) for q in range(3)],1);a=np.interp(u,s,tt);v=np.abs((a+np.pi)%(2*np.pi)-np.pi)/np.pi
    w=np.interp(v,[0,.22,.55,.85,1.],np.array(B['w'])[[0,0,1,2,2]]);o=np.interp(v,[0,.55,.88,1.],np.array(B['off'])[[0,1,2,2]]);w,o=sm_(w,3),sm_(o,3)
    tg=np.roll(P,-1,0)-np.roll(P,1,0);tg/=np.linalg.norm(tg,axis=1)[:,None];n=grad(f,P);n/=np.linalg.norm(n,axis=1)[:,None];e=np.cross(tg,n);e/=np.linalg.norm(e,axis=1)[:,None];e*=np.sign(e[:,0].mean()) if abs(e[:,0].mean())>.1 else 1
    def shift(d):   # 겉면을 따라 d만큼(+ 소매)
        q=P.copy();N=8
        for _ in range(N):
            nn=grad(f,q);nn/=np.linalg.norm(nn,axis=1)[:,None];ee=e-nn*(e*nn).sum(1)[:,None];ee/=np.linalg.norm(ee,axis=1)[:,None];q=proj(f,q+ee*(d/N)[:,None],2)
        return proj(f,sm_(q,1),2)
    print('진동 고리: 겨드랑이 골',np.round([xp,yp],4),'맨 밑',L[360].round(4),'맨 위',L[0].round(4));return [shift(o-w),shift(o),shift(o+w)],w,np.interp(v,*B['vis'])
def build():
    p=P_;nh=40;hs=14;ht=14;te=p['te'];ra=lambda t:0*t+p['sl'];kf=lambda q:.010+.030*sm(-.036,.036,AX.side(q))
    f=field(JK,p['sl'],p['sl'],0.,False,False,yoke=(.0500,.0580),kb=kf)
    ya,yb=.466,.600;low=np.array([p['hem'],.3388,.3446,.3504,p['rib'],.3600,.3655,.3725]);j1=6
    ys=np.r_[low,np.linspace(.3725,ya,j1+1)[1:-1],np.linspace(ya,yb,ht+1)];j0=len(low)+j1-1
    # 목: 솔기 고리 O(옷 겉면) → 시보리 윗선 T(티 목 시보리 바깥)
    O=C.ncurve(f,.5895,.6300,.6180);sk=C._SK;T=C.ncurve(sk,.6085,.6480,.6360,gap=.0126)
    def ev(L):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);q=np.stack([np.interp(u,s,L[:,k]) for k in range(3)],1);q[[0,-1],0]=0;return q
    O,T=ev(O),ev(T)
    ts=np.r_[.040,.047,np.linspace(.060,.148,8),.1560,.1592,.1625,.1690,.1755,te]
    BL,BW_,BV=bandloops(f,2*(hs+ht));M,G,rows,dr=grid(f,JK,nh,hs,ys,None,ts,ra,[O],j0=j0,upn=6,ht=ht,loop=BL[0])
    for r,l in zip(rows[1:3],BL[1:]):
        for i,q in zip(r,l):M.V[i]=q.copy()
    # 띠 조각: 진동에 두른 두 줄. 가장자리 세 고리를 붙박아 띠 끝이 늘 격자 줄과 겹치게 한다(팔을 들어도 톱니가 안 진다)
    nlow=6
    fix=set(G[-1])|set(rows[-1])|{i for r in rows[:3] for i in r}|{i for r in rows[-7:] for i in r}
    for r in range(nlow):
        fix|=set(G[r])
    PH=np.deg2rad(-45)-np.arange(len(dr))*2*np.pi/len(dr)
    relax(M,f,fix)
    # 소매: 시보리 위로 살짝 부푼다
    def rs(t):return p['sl']+np.interp(t,[.06,.10,.135,.150,.1560,.1592,.1625,.20],[0,-.0010,.0012,.0008,-.0030,p['cuff']-p['sl']+.0004,p['cuff']-p['sl'],p['cuff']-p['sl']])
    for a,r in enumerate(rows[1:]):
        if a<2:continue
        P=np.array([M.V[i] for i in r]);t,_=AX.q(P);k=sm(.055,.090,t)*sm(.010,.034,JK.d(P))
        for q,i in enumerate(r):
            v=M.V[i];c=AX.at(t[q]);d=v-c;l=np.linalg.norm(d);M.V[i]=c+d/l*(l*(1-k[q])+rs(t[q])*k[q])
    for r,t in zip(rows[-7:],ts[-7:]):
        q=AX.ring(t,PH,rs(t)+0*PH)
        for k,i in enumerate(r):M.V[i]=q[k]
    # 목 시보리 줄
    d=T-O;tg=np.gradient(O,axis=0);tg[[0,-1],1:]=0;n=np.cross(d,tg);n/=np.linalg.norm(n,axis=1)[:,None];ph=np.linspace(0,np.pi,nh+1);out=np.stack([np.sin(ph),0*ph+.4,np.cos(ph)],1);n*=np.sign((n*out).sum(1))[:,None];CR=[]
    for s,h in((.03,.0030),(.12,.0042),(.34,.0046),(.58,.0040),(.80,.0024),(1.,0.)):
        CR.append([M.add(q,'k') for q in O+d*s+n*h])
    rw=[list(r) for r in G]+CR
    for A,B in zip(rw[len(G)-1:],rw[len(G):]):
        for i in range(nh):M.Q.append([A[i],A[i+1],B[i+1],B[i]])
    NR=len(rw);hol=lambda j,i:j0<j<j0+ht and i0<i<i0+hs;i0=nh//2-hs//2
    # 앞을 연다: 앞쪽 줄을 겉면을 따라 옆으로 모은다
    kc=i0-1;py,po=np.array(p['open']).T
    for j in range(NR):
        L=np.array([M.V[rw[j][i]] for i in range(kc+1)]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];x0=np.interp(L[0,1],py,po);so=np.interp(x0,L[:,0],s);u=s/s[-1];u=so+(s[-1]-so)*u
        for i in range(kc+1):M.V[rw[j][i]]=np.array([np.interp(u[i],s,L[:,k]) for k in range(3)])
    used=sorted({i for q in M.Q for i in q});mp={k:i for i,k in enumerate(used)};X=np.array([M.V[i] for i in used]);Q=np.array([[mp[i] for i in q] for q in M.Q]);tag=[M.tag[i] for i in used];rw=[[mp.get(i,-1) for i in r] for r in rw];rows=[[mp[i] for i in r] for r in rows]
    # 방향: 겉이 밖
    N=grad(f,X);Q=C.orientfix(X,N,Q,np.array([t[:1] in('t','a','h') for t in tag]));mid=np.zeros(len(X),bool);mid[[r[-1] for r in rw]]=1
    def nrm(X,Q):
        g=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
        for k in range(4):np.add.at(g,Q[:,k],fn)
        g[np.abs(X[:,0])<1e-6,0]=0;return g/(np.linalg.norm(g,axis=1)[:,None]+1e-12)
    No=nrm(X,Q);Qo=Q.copy();X=list(X);Q=Q.tolist();n0=len(X)
    # 접힌 단: 둘레 한 줄(뒤 가운데 밑단 → 앞 → 뒤 가운데 목) 바깥 → 안
    path=[rw[0][i] for i in range(nh,-1,-1)]+[rw[j][0] for j in range(1,NR)]+[rw[NR-1][i] for i in range(1,nh+1)]
    PX=np.array([X[i] for i in path]);tg=np.gradient(PX,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];PN=No[path];e=np.cross(tg,PN);e/=np.linalg.norm(e,axis=1)[:,None]
    c=np.array([.10,.46,ZC]);e*=np.sign((e*(PX-np.array([[.07,.46,ZC]]))).sum(1))[:,None]
    for a in(0,-1):PN[a,0]=0;e[a,0]=0
    src=list(range(n0));inner=[0.]*n0;th=p['th'];S=[path]
    for de,dn,nn_ in((.0014,.0010,0),(.0014,th-.0014,0),(0.,th,1.)):
        r=[]
        for k,i in enumerate(path):X.append(PX[k]+e[k]*de-PN[k]*dn);src.append(i);inner.append(nn_);r.append(len(X)-1)
        S.append(r)
    for A,B in zip(S,S[1:]):
        for k in range(len(path)-1):Q.append([A[k],A[k+1],B[k+1],B[k]])
    # 안 겹: 앞단 안쪽 여섯 줄, 밑단·목 안쪽
    inn={i:S[-1][k] for k,i in enumerate(path)}
    def iv(j,i):
        v=rw[j][i]
        if v not in inn:X.append(np.array(X[v])-No[v]*th);src.append(v);inner.append(1.);inn[v]=len(X)-1
        return inn[v]
    for j in range(NR-1):
        for i in range(nh):
            if (i<6 or j<7 or j>=NR-4) and not any(rw[a][b]<0 for a,b in((j,i),(j,i+1),(j+1,i),(j+1,i+1))) and not(j0<=j<j0+ht and i0<=i<i0+hs):Q.append([iv(j,i),iv(j,i+1),iv(j+1,i+1),iv(j+1,i)])
    # 소매 끝
    pr=rows[-1]
    for t,rr in((te+.0014,-.0012),(te+.0014,-.0044),(te-.0008,-.0056),(te-.022,-.0050)):
        q=AX.ring(t,PH,p['cuff']+rr+0*PH);r=[]
        for k in range(len(pr)):X.append(q[k]);src.append(rows[-1][k]);inner.append(.0 if t>te else 1.);r.append(len(X)-1)
        for k in range(len(pr)):Q.append([pr[k],pr[(k+1)%len(pr)],r[(k+1)%len(pr)],r[k]])
        pr=r
    X=np.array(X);Q=np.array(Q);src=np.array(src);inner=np.array(inner);NN=np.vstack([No,np.zeros((len(X)-n0,3))]);Q=C.orientfix(X,NN,Q,np.arange(len(X))<n0);N=nrm(X,Q)
    # 칠할 자리
    t,rr=AX.q(X);arm=np.zeros(len(X),bool);arm[[i for r in rows[1:] for i in r]]=1;arm=arm[src]
    dc=np.where(arm,te-t,.2);dc[n0:]=np.where(arm[n0:],np.minimum(dc[n0:],np.maximum(te-t[n0:],0)),.2)
    b_w=BW_;hv=X[rows[1]];D=np.min(np.linalg.norm(X[:,None]-hv[None],axis=2),axis=1);Ds=np.where(arm,D,-D)   # 진동선에서 잰 거리(+ 소매)
    cv=np.full(len(X),-.05);zz=len(G)-1
    for j in range(NR):
        for i in range(nh+1):
            v=rw[j][i]
            if v>=0:
                b=rw[zz][i];cv[v]=(1 if j>zz else -1)*np.linalg.norm(X[v]-X[b]) if abs(j-zz)<5 else -.05
    cv=cv[src]
    cs=(X-AX.at(t));up=AX.up(t);ang=np.stack([cs[:,2],(cs*up).sum(1)],1);ang/=np.linalg.norm(ang,axis=1)[:,None]+1e-9
    return dict(BL=BL,bw=BW_,bv=BV,Qo=Qo,X=X,N=N,Q=Q,src=src,inner=inner,arm=arm,dc=dc,Ds=Ds,cv=cv,ang=ang,rw=rw,rows=rows,n0=n0,G=len(G),f=f,j0=j0)

b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode();P16=lambda a:b64(np.round(np.asarray(a).ravel()*16384),'<i2');N8=lambda a:b64(np.round(np.asarray(a).ravel()*127),'i1');W8=lambda a:b64(np.round(np.asarray(a).ravel()*255),'u1');tri=lambda Q:np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).reshape(-1)
U=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def cloth(t):   # n1game.json에 담긴 옷·몸 읽기
    n=len(U(t['p'],'<i2'))//3;W=np.zeros((n,27));np.add.at(W,(np.arange(n)[:,None],U(t['j'],'u1').reshape(-1,4)),U(t['w'],'u1').reshape(-1,4)/255.);return U(t['p'],'<i2').reshape(-1,3)/16384.,U(t['n'],'i1').reshape(-1,3)/127.,W/W.sum(1)[:,None],U(t['g'],'u1')/255.,(U(t['arms'],'<i2')/8192. if 'arms' in t else None)
def weightsOf(b,J):
    """티와 같은 무게 식을 자켓 모양에서 다시 푼다. 가까운 티 점에서 받아 쓰면 겨드랑이에서 팔 쪽과 옆구리 쪽 무게가 섞여 팔을 들 때 찢긴다"""
    import weights as WT
    q=J['n2']['body'];bx=U(q['p'],'<i2').reshape(-1,3)/16384.;m=bx[:,0]>=-1e-5;WT.GB.update(X=bx[m],N=(U(q['n'],'i1').reshape(-1,3)/127.)[m],g=(U(q['g'],'u1')/255.)[m]);WT.ARMC['C']=np.array(J['n2']['arm'])
    X,N=b['X'],b['N'];n0=b['n0'];arm={i for r in b['rows'][1:] for i in r};W,_=WT.weights(X[:n0],b['Qo'],WT.crease(b['f']),b['rows'][0],arm,tend=P_['te']-.0095,pit=.050,al=.036,name='jacket');g=WT.GA['jacket']
    # 진동 둘레는 위팔·겨드랑이·가슴·어깨 뼈만으로 섞는다(아래팔→위팔, 허리·척추→가슴). 뼈가 다섯을 넘으면 넷으로 줄이는 자리에서 띠가 꺾인다
    dl=np.min(np.linalg.norm(X[:n0][:,None]-X[b['rows'][1]][None],axis=2),axis=1);km=sm(.060,.028,dl);ta=AX.q(X[:n0])[0];av=np.zeros(n0,bool);av[[i for r in b['rows'][3:] for i in r]]=1;km=np.where(av,km*sm(.125,.085,ta),km)   # 소매는 뿌리만: 팔을 내리면 소매 끝도 겨드랑이와 가까워 거리만 보면 시보리가 휜다
    for u_,v_ in((7,6),(0,1),(1,2),(3,2)):q=W[:,u_]*km;W[:,v_]+=q;W[:,u_]-=q
    # 겨드랑이 둘레는 모든 뼈 몫을 이웃끼리 더 편다: 다듬기(smooth.py)는 팔을 옆으로 드는 자세만 봐서, 팔을 앞으로 모으면(꾸벅) 천이 접혀 터진 듯 보인다
    d=np.min(np.linalg.norm(X[:n0][:,None]-X[b['rows'][1]][None],axis=2),axis=1);k_=(sm(.050,.018,d)*sm(.560,.500,X[:n0,1]))[:,None]*.5;E=np.array(sorted(edges(b['Qo'])));c_=np.bincount(E.ravel(),minlength=n0)[:,None]
    for _ in range(PITN):S=np.zeros_like(W);np.add.at(S,E[:,0],W[E[:,1]]);np.add.at(S,E[:,1],W[E[:,0]]);W=W+(S/np.maximum(c_,1)-W)*k_
    # 띠 세 고리는 둘레를 따라 무게를 고르게: 이웃 점의 몫이 급하게 바뀌면 그 마디에서 띠가 꺾여 각져 보인다
    for r in b['rows'][:3]:
        w=W[r].copy()
        for _ in range(LOOPN):w=(np.roll(w,1,0)+2*w+np.roll(w,-1,0))/4
        W[r]=w
    # 소매 시보리는 한 고리가 한 무게로 움직인다
    for r in b['rows'][-6:]:W[r]=W[r]*.3+W[r].mean(0)*.7
    # 엉덩이에 걸친 밑단: 허벅지를 조금 따라간다
    y,x=X[:n0,1],X[:n0,0];k_=sm(.392,.350,y)[:,None];pel=np.interp(y,[.33,.36,.39],[.86,.96,1.]);cr=.5+.5*sm(0,.030,x);B=np.zeros_like(W);B[:,0]=pel;B[:,13]=(1-pel)*cr;B[:,16]=(1-pel)*(1-cr);am=W[:,[6,7,8,23,25]].sum(1)[:,None];k_=k_*(1-np.clip(am*3,0,1));W=W*(1-k_)+B*k_
    # 목 시보리와 그 밑 몇 줄은 티 목과 한 몸으로 움직인다(따로 풀면 팔을 들 때 시보리가 구겨지고 티 목선이 드러난다)
    R_=b['rw'];zz=b['G']-1;tp_=J['n2']['tops']['긴팔티'];TP_,TN_,TW_,_,_=cloth(tp_);m_=(TP_[:,0]>=-1e-5)&(TP_[:,1]>.59);kt=cKDTree(TP_[m_]);kc=np.zeros(n0)
    for j in range(zz-4,len(R_)):
        for v in R_[j]:
            if v>=0:kc[v]=max(kc[v],np.interp(j,[zz-4,zz],[0,1]))
    kc*=sm(.012,.026,dl);d_,j_=kt.query(X[:n0],10);w_=1/(d_+.004)**2;w_/=w_.sum(1)[:,None];C_=(TW_[m_][j_]*w_[:,:,None]).sum(1)
    for j in range(zz,len(R_)):   # 목 둘레를 따라 고르게(같은 자리 위아래 줄은 같은 무게)
        q=[v for v in R_[j] if v>=0]
        if j==zz:
            w=C_[q].copy()
            for _ in range(10):w[1:-1]=(w[:-2]+2*w[1:-1]+w[2:])/4
        if len(q)==len(w):C_[q]=w
    W=W*(1-kc[:,None])+C_*kc[:,None];b['neck']=kc
    lw=W[np.concatenate(b['rows'][:3])];print('띠에서 다섯째 뼈 몫 최대',np.sort(lw,1)[:,-5].max().round(4),'섞인 뼈',np.nonzero(lw.max(0)>.02)[0])
    # 뼈 넷만 남길 때 다섯째 몫을 모두에게서 뺀다: 그냥 자르면 남는 뼈가 바뀌는 점에서 자리가 튀어 띠에 턱이 진다
    W=midsym(X[:n0],W/W.sum(1)[:,None]);W=np.maximum(W-np.sort(W,1)[:,-5][:,None],0);W/=W.sum(1)[:,None]
    W=refine(b,J,W,dl)
    return W[b['src']],g[b['src']]
def refine(b,J,W,dl):
    """게임 동작 자세에 맞춰 진동 둘레·소매·목의 무게를 다듬는다(posefit.py). 소매 시보리·밑단·앞뒤 가운데는 그대로 둔다. 입력이 같으면 jacket_fit.npz에서 읽는다"""
    import posefit,hashlib;X=b['X'][:b['n0']];t,_=AX.q(X);tee=J['n2']['tops']['긴팔티'];P,N,TW,_,_=cloth(tee);h_=P[:,0]>=-1e-5
    on=(X[:,1]>.385)&(X[:,0]>.030)&((dl<.085)|b['arm'][:b['n0']]|(X[:,1]>.56));on[np.concatenate(b['rows'][-6:])]=False;on[b['neck']>.9]=False
    F=H+'/jacket_fit.npz';key=hashlib.md5(b''.join(np.round(a,5).tobytes() for a in(X,W,on*1.,TW))+open(H+'/posefit.py','rb').read()+open(H+'/poses.npz','rb').read()).hexdigest()
    if os.path.exists(F):
        D=np.load(F)
        if str(D['h'])==key:return D['w'].astype(float)
    w=posefit.fit(X,b['Qo'],W,on,b['rows'][:5],(P[h_],N[h_],TW[h_]));np.savez_compressed(F,h=key,w=w.astype('f4'));return w
def snaps(b,W,g,ys,r=.0072):
    """앞단 똑딱단추(입은 사람 왼쪽)"""
    X,N=b['X'],b['N'];n0=b['n0'];t=cKDTree(X[:n0]);py,po=np.array(P_['open']).T;V=[];Q=[];WW=[];G=[];K=[];NA=14
    for y in ys:
        x=np.interp(y,py,po)+.0100;d,k=t.query(np.array([[x,y,.22]])*[1,1,1],1);f=b['near'];q,n=f(np.array([x,y]))
        u=np.cross([0,1.,0],n);u/=np.linalg.norm(u);v=np.cross(n,u);w=t.query(q)[1];o=len(V)
        pr=[(1.05,-.05,.60),(1.05,.16,.86),(.90,.34,1.),(.62,.47,1.),(.25,.52,1.)]
        for a,h,kk in pr:
            for i in range(NA):s=i/NA*2*np.pi;V.append(q+(u*np.cos(s)+v*np.sin(s))*r*a+n*r*h);WW.append(W[w]);G.append(g[w]);K.append(kk)
        for j in range(len(pr)-1):
            for i in range(NA):a,c=o+j*NA+i,o+j*NA+(i+1)%NA;Q.append([a,c,c+NA,a+NA])
        l=o+(len(pr)-1)*NA
        for i in range(NA//2-1):Q.append([l+i,l+i+1,l+NA-2-i,l+NA-1-i])
    return np.array(V),np.array(Q),np.array(WW),np.array(G),np.array(K)
def p4(W):i=np.argsort(-W,1)[:,:4];v=np.take_along_axis(W,i,1);return i,v/v.sum(1)[:,None]
def main():
    b=build();X,N,Q=b['X'],b['N'],b['Q'];q=X[Q];n1=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);n2=np.cross(q[:,3]-q[:,2],q[:,1]-q[:,2]);print('반쪽',len(X),len(Q),'뒤집힘',int(((n1*n2).sum(1)<0).sum()),X[Q[(n1*n2).sum(1)<0]].mean(1).round(3).tolist())
    J=json.load(open(GJ));TP=J['n2']['tops'];W,g=weightsOf(b,J)
    rw_=b['rows'];m_=len(rw_[0]);a1=np.zeros(b['n0']);a2=np.full(b['n0'],.012);o0=X[:b['n0']];lo=[cKDTree(o0[r]) for r in(rw_[0],rw_[2])];armv=b['arm'][:b['n0']]
    dI,kI=lo[0].query(o0);dO,kO=lo[1].query(o0);a1=np.where(armv,1+dO/b['bw'][kO],-1-dI/b['bw'][kI])*.1;ro=np.minimum(b['bv']/b['bw'],.985)*.1;a2=np.where(armv,ro[kO],ro[kI])   # 띠 자리는 조각 반폭으로 나눈 비율로 담는다: 길이로 담으면 폭이 변하는 겨드랑이 쪽에서 두 삼각형이 다르게 보간돼 가장자리가 물결친다
    for r,q in zip(rw_[:3],(-1,0,1)):a1[r]=q*.1;a2[r]=ro
    a1=np.clip(a1,-.15,.15)[b['src']];a2=a2[b['src']]
    lv=np.full(len(X),-.05);rows=b['rw'];zz=b['G']-1;cf=np.full(b['n0'],-1.)
    for j,s in zip(range(zz-4,len(rows)),[-1,-.8,-.5,-.25,0,.03,.12,.34,.58,.80,1.]):
        for v in rows[j]:
            if v>=0:cf[v]=s
    cf=cf[b['src']];py,po=np.array(P_['open']).T;fe=X[:,0]-np.interp(X[:,1],py,po);fe=np.where((X[:,2]>ZC)&~b['arm'],np.clip(fe,-.01,.3),.3)
    XX,(NN,),QQ,o,sg=mirror(X,[N],Q);J4,V4=pack4(W,o,sg);ja=np.stack([a1,a2,cf*.05,np.minimum(b['dc'],.2)],1)[o];jb=np.stack([b['ang'][:,0]*.5,b['ang'][:,1]*.5,fe,b['inner']],1)[o]
    if os.environ.get('JKDBG'):np.savez(os.environ['JKDBG'],o=o,sg=sg,rows=np.array(b['rows'][:3]))
    # 단추 자리: 겉면(바깥 겹) 앞쪽에서 x,y로 찾는다
    fr=np.nonzero((X[:b['n0'],2]>ZC+.02))[0];ft=cKDTree(X[fr][:,:2])
    def near(xy):d,k=ft.query(xy,8);w=1/(d+1e-4)**2;w/=w.sum();z=(X[fr[k],2]*w).sum();n=(N[fr[k]]*w[:,None]).sum(0);return np.array([*xy,z+.0002]),n/np.linalg.norm(n)
    b['near']=near;SV,SQ,SW,SG,SK=snaps(b,W,g,[.5700,.5120,.4540,.3960,.3440]);from weights import vnorm;SN=vnorm(SV,SQ);sj,sw=p4(SW)
    # 가릴 것: 자켓에 덮이고 가장자리(앞 트임·목·밑단·소매 끝)에서 mg 넘게 들어간 곳. 이너마다 다르다. 속옷부터 셔츠 깃·조끼까지 여기 목록에 없는 이너는 자켓을 뚫는다
    n0=b['n0'];half=X[:n0];ct=cKDTree(half);R=b['rw'];tp=np.array([X[v] for v in R[-1]]);fp=np.arctan2(tp[:,0],tp[:,2]-ZC);so=np.argsort(fp)
    def hide(P,mg,mn=None,sl=0.,hm=.022,hand=False):
        A=np.abs(P);mn=mn or mg;ph=np.arctan2(A[:,0],P[:,2]-ZC);t,r=AX.q(A);arm=(r<.056)&(t>.045);op=np.interp(P[:,1],py,po)
        cv=(ct.query(A)[0]<.060)&(P[:,1]>P_['hem']+hm)&~((P[:,2]>ZC)&(A[:,0]<op+mg*(1-.6*sm(.420,.380,P[:,1]))));cv&=~((r<.080)&(t>.100)&hand);cv&=P[:,1]<np.interp(ph,fp[so],tp[so,1])-mn
        return np.where(arm,t<P_['te']-sl,cv)
    pk=lambda h:base64.b64encode(np.packbits(h.astype('u1'),bitorder='little').tobytes()).decode();hd={};PT=lambda q:U(q['p'],'<i2').reshape(-1,3)/16384.
    def put(k,q,*a,**w):h=hide(PT(q),*a,**w);hd[k]=pk(h);print('가린',k,int(h.sum()),'/',len(h))
    put('body',J['n2']['body'],.030,.010,sl=.012,hand=True)
    for k in('반팔티','긴팔티','민소매'):put(k,TP[k],.024,.006)
    for k in('오버반','오버긴'):put(k,TP[k],.016,.006,hm=-.003)   # 자락이 다리에 밀려 흔들려도 시보리를 덮지 않게 밑단 바로 아래까지 가린다
    put('조끼',TP['조끼'],.012,-.004,hm=-.003)
    for k in('니트','맨투맨','폴라'):   # 도톰한 이너: 밑단 시보리도 자켓 밑단 속에 든다
        if k in TP:put(k,TP[k],.020,.006,hm=.004)
    if '니트조끼' in TP:put('니트조끼',TP['니트조끼'],.016,-.004,hm=.004)
    for k in('꽈배기','주머니','끈'):
        if k in J['n2'].get('knit',{}):put('니트_'+k,J['n2']['knit'][k],.006,.0)
        if k=='꽈배기':q_=PT(J['n2']['knit'][k]);hd['니트_'+k]=pk(hide(q_,.006,.0)|(np.abs(q_[:,0])>.0485))   # 가운데 줄만 앞섶 사이로 보인다. 나머지 굵은 줄은 목 시보리를 뚫는다
    for k,q in J['shirt2'].items():
        for a_ in('앞단','단추','소매단'):put(k+'/'+a_,q[a_],.010,.006)
    # 무게는 16비트: 255단계로 반올림하면 팔을 든 자세에서 점이 .0008쯤 어긋나 가는 띠가 물결친다
    J['outer']={'바시티':dict(p=P16(XX),n=N8(NN),i=b64(tri(QQ),'<u2'),j=b64(J4,'u1'),w=b64(np.round(V4*65535),'<u2'),g=b64(np.round(np.clip(g[o],0,1)*255),'u1'),ja=P16(ja),jb=P16(jb),snap=dict(p=P16(SV),n=N8(SN),i=b64(tri(SQ),'<u2'),j=b64(sj,'u1'),w=W8(sw),g=b64(np.round(np.clip(SG,0,1)*255),'u1'),k=b64(np.round(SK*255),'u1')),hide=hd)}
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print('점',len(XX),'사각형',len(QQ)+len(SQ),'크기',len(json.dumps(J['outer'])))
if __name__=='__main__':main()

