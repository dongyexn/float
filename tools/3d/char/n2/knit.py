"""니트 계열(2026-12-27): 라운드 니트·목폴라·맨투맨(후드티도 같은 몸판)·니트 조끼와 덧조각(꽈배기·후드·끈·주머니).
   몸판은 cloth.top(KN 표). 결과: n1game.json n2.tops 에 네 벌, n2.knit 에 덧조각. 실행: python3 knit.py [옷 이름…] (무게 다듬기에 torch, 모양이 같으면 smooth_cache.npz)"""
import numpy as np,json,base64,sys,os
from scipy.spatial import cKDTree
from body import *;from weights import *;import cloth as C
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json'
b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode();P16=lambda a:b64(np.round(np.asarray(a).ravel()*16384),'<i2');N8=lambda a:b64(np.round(np.asarray(a).ravel()*127),'i1');W8=lambda a:b64(np.round(np.asarray(a).ravel()*255),'u1');G8=lambda a:b64(np.round(np.clip(a,0,1)*255),'u1');tri=lambda Q:np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).reshape(-1)
def surf(t):
    """옷 겉면: 가장 가까운 점의 무게를 섞어 준다"""
    k=t['armf']*0==0;T=cKDTree(t['p']);F=np.zeros((len(t['p']),27));np.add.at(F,(np.arange(len(F))[:,None],t['j']),t['w'])
    def wt(p,n=6):
        d,i=T.query(p,n);w=1/(d+.002)**2;w/=w.sum(-1)[...,None];return (F[i]*w[...,None]).sum(-2)
    return wt
def part(P,Q,W,K,flip=None,st=None):
    """점·사각형·무게(27)·밝기 → 게임 자료. 면 방향은 flip(점→바깥 방향)으로 맞춘다"""
    P=np.array(P);Q=np.array(Q);fn=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]);c=P[Q].mean(1)
    if flip is not None:b=(fn*flip(c)).sum(1)<0;Q[b]=Q[b][:,::-1];fn[b]*=-1
    N=np.zeros_like(P)
    for k in range(4):np.add.at(N,Q[:,k],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;W=np.array(W);j=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,j,1);w/=w.sum(1)[:,None]
    return dict(**({} if st is None else dict(st=b64(np.round(np.asarray(st).ravel()*256),'<i2'))),p=P16(P),n=N8(N),j=b64(j,'u1'),w=W8(w),i=b64(tri(Q),'<u2'),k=b64(np.round(np.clip(K,0,1)*255),'u1'),g=G8(gaAt(P,N)))
def cast(f,x,y,z1=.32):
    """앞에서 z 방향으로 겉면을 찾는다"""
    z=np.linspace(z1,.10,900);X=np.stack([np.full(900,x),np.full(900,y),z],1);v=f(X);k=np.nonzero(v<0)[0][0];return z[k-1]+(z[k]-z[k-1])*v[k-1]/(v[k-1]-v[k])
def cable(f,wt,loop):
    """꽈배기(전체): 앞·뒤·어깨·소매를 따라가는 도톰한 줄. 가운데가 굵고 양옆은 가늘다. 목단과 밑단 시보리 밑에서 나와 밑으로 들어간다.
    길은 세로 평면 x=c가 겉면과 만나는 선. loop = 목단이 붙는 자리(반쪽 고리)"""
    P=[];Q=[];K=[];ST=[];WB=[];HB=.3725   # ST: 뜨개코 자리(가로 코 수, 세로 코 수) — 게임 셰이더가 V자 코를 그린다
    lz=loop[:,2]-ZC;fr=loop[lz>0];bk=loop[lz<=0];nx=loop[:,0].max();top=lambda x,front:np.interp(x,*[a[np.argsort((fr if front else bk)[:,0])] for a in((fr if front else bk)[:,0],(fr if front else bk)[:,1])])
    def trace(c):   # 앞 밑단 → 위 → 뒤 밑단
        o=np.array([c,.47,ZC]);A=np.linspace(-2.6,np.pi+2.6,1500);r=np.linspace(.02,.24,700);L=[]
        for a in A:
            p=o+np.stack([0*r,np.sin(a)*r,np.cos(a)*r],1);v=f(p);k=np.nonzero(v>0)[0]
            if len(k) and k[0]>0:q=k[0];L.append(p[q-1]+(p[q]-p[q-1])*v[q-1]/(v[q-1]-v[q]))
        return np.array(L)
    def smo(v,k=5):   # 길을 따라 방향을 부드럽게(밑단 골에서 꺾이지 않게)
        w=np.hanning(k+2)[1:-1];w/=w.sum();q=np.pad(v,((k//2,k//2),(0,0)),'edge');return np.stack([np.convolve(q[:,i],w,'valid') for i in range(3)],1)
    def strand(path,A,hw,L,hi,sg,e0=.0130,e1=.0130,NC=7,PH=(0,np.pi)):   # path: 겉면 위의 길. 두 가닥이 번갈아 위로 온다
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];S=s[-1];L=S/max(1,round(S/L*2))*2;n=int(round(S/L*15)) if A else int(S/.014);u=np.linspace(0,S,n+1);C=np.stack([np.interp(u,s,path[:,k]) for k in range(3)],1)
        T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=grad(f,C);N/=np.linalg.norm(N,axis=1)[:,None];B=np.cross(T,N);B/=np.linalg.norm(B,axis=1)[:,None]
        for ph in PH:
            o=len(P);a=2*np.pi*u/L+ph;off=A*np.sin(a)*sg;D=proj(f,C+B*off[:,None],3);t=np.gradient(D,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=smo(grad(f,D));nn/=np.linalg.norm(nn,axis=1)[:,None];b=np.cross(t,nn);b/=np.linalg.norm(b,axis=1)[:,None];up=.5+.5*np.cos(a);e=np.clip(np.minimum(u/e0,(S-u)/e1),0,1)**.5
            for q in range(NC):
                w=np.pi*q/(NC-1);x=-np.cos(w);v=np.sin(w)**.62;m=proj(f,D+b*(x*hw*(.45+.55*e))[:,None],2);h=-.0020+(hi*(.50+.62*up)*v+.0020*v)*e
                P.extend(m+nn*h[:,None]);WB.append(m*.5+D*.5);K.append(.80+.20*v**.8*(.72+.28*up));ST.append(np.stack([0*u+(3 if A else 1)*q/(NC-1),u/.0088],1))
            for r in range(n):
                for q in range(NC-1):p0=o+q*(n+1)+r;Q.append([p0,p0+1,p0+n+2,p0+n+1])
    def cut(L,c):   # 목둘레 안쪽과 밑단 아래를 잘라 조각으로
        keep=(L[:,1]>(HB+.0065 if c>.07 else HB))&((np.full(len(L),c>=nx-.001))|(L[:,1]<np.where(L[:,2]>ZC,top(c,True),top(c,False))+.0042));d=np.diff(np.r_[0,keep.astype(int),0]);return [L[a:b] for a,b in zip(np.nonzero(d==1)[0],np.nonzero(d==-1)[0]) if b-a>40]
    for c,A,hw,L,h in((0.,.0180,.0205,.1130,.0102),(.0445,0,.0040,.1,.0034),(.0880,.0180,.0205,.1130,.0098)):
        t=trace(max(c,1e-4))
        for seg in cut(t,c):
            if c>.07:seg=proj(f,seg+np.stack([.016*sm(.450,.600,seg[:,1]),0*seg[:,1],0*seg[:,1]],1),4)   # 바깥 줄은 어깨에서 목단을 비켜 벌어진다
            for sx in((1,) if c==0 else (1,-1)):strand(seg*[sx if c else 0,1,1],A,hw,L,h,sx,NC=7 if A else 5,PH=(0,np.pi) if A else (0,))   # A=0은 사이의 가는 세로 골
    te=C.KN['니트']['te']-C.KN['니트']['cl'];tt=np.linspace(.006,te-.0065,70);0   # 소매: 바깥 · 앞 · 뒤 세 줄
    for phi,t0 in((90,.006),(-4,.068),(184,.068)):
        a=proj(f,np.array([AX.ring(x,np.array([np.deg2rad(phi)]),.044)[0] for x in tt[tt>=t0-1e-6]]),5)
        for sx in(1,-1):strand(a*[sx,1,1],*((.0145,.0168,.0980,.0084,sx) if phi==90 else (.0108,.0124,.0720,.0056,-sx)),e0=.022)
    y=np.linspace(.3745,.520,110);x=np.linspace(.05,.24,700);X=np.array([x[np.r_[np.nonzero(f(np.stack([x,0*x+q,0*x+ZC+.002],1))>0)[0],699][0]] for q in y]);m=np.nonzero(X>X[:40].max()+.004)[0];m=(m[0] if len(m) else len(y))-2;print('옆구리 위 끝',y[m-1])   # 옆구리: 겨드랑이까지
    a=np.stack([X,y,0*y+ZC+.002],1)[:m]
    for sx in(1,-1):strand(proj(f,a,3)*[sx,1,1],.0155,.0172,.1000,.0072,sx,e1=.026)
    P=np.array(P);K=np.repeat(np.array([0.]),len(P)) if 0 else np.concatenate(K);return part(P,Q,wt(np.concatenate(WB),10),K,lambda c:grad(f,c),np.concatenate(ST))   # 무게는 길 가운데 쪽 겉면에서(팔을 들어도 가닥이 찌그러지지 않게)
def tube(pts,r,wt,n=8,cap=.006,end=1.35):
    """끈: 점들을 잇는 둥근 줄, 끝은 도톰한 매듭"""
    P=[];Q=[];K=[];pts=np.array(pts);m=len(pts);T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for i in range(m):
        a=np.cross(T[i],[0,0,1.]);a/=np.linalg.norm(a)+1e-9;b=np.cross(T[i],a);left=s[-1]-s[i];R=r*(end if left<cap else 1)*(1 if left>.0008 or cap==0 else .35)
        for q in range(n):th=2*np.pi*q/n;P.append(pts[i]+(a*np.cos(th)+b*np.sin(th))*R);K.append((.80 if left<cap+.001 and left>cap-.002 else 1.)*(.86+.14*np.sin(th+2.2)))
    for i in range(m-1):
        for q in range(n):a_=i*n+q;b_=i*n+(q+1)%n;Q.append([a_,b_,b_+n,a_+n])
    o=(m-1)*n
    for i in range(n//2-1):Q.append([o+i,o+i+1,o+n-2-i,o+n-1-i])
    return P,Q,K
def join(L):
    P=[];Q=[];K=[]
    for p,q,k in L:o=len(P);P+=list(p);K+=list(k);Q+=[[i+o for i in r] for r in q]
    return np.array(P),Q,K
HG={}
def hood(f,wt,jk=0):
    """뒤로 넘긴 후드: 목을 감싸는 도톰한 말림이 등에서 둥근 자루처럼 늘어진다. 단면은 둘레 각(앞 0 → 뒤 π)마다 정한 둥근 고리.
    앞은 왼쪽 자락이 오른쪽 위로 겹치고, 뒤 윗면은 후드 입구라 가운데가 오목하다"""
    NV=34;P=[];K=[];C0=np.array([0,0,ZC]);AN=np.r_[np.linspace(.0,.20,7)[:-1],np.linspace(.20,2*np.pi-.20,85),2*np.pi-np.linspace(.20,.0,7)[1:]]+.0;NU=len(AN);YT=[];YB=[]
    for u in range(NU):
        a=AN[u];sa=a if a<np.pi and u<NU//2 else a-2*np.pi;d=abs(sa)/np.pi;e=np.array([np.sin(a),0,np.cos(a)])   # d 0 앞 → 1 뒤
        I=lambda *v:float(PC([0,.12,.30,.50,.68,.84,1.],v)(d))
        ri=I(.066,.066,.063,.060,.058,.056,.055)      # 안쪽 자리(목에서)
        w=I(.0235,.0290,.0370,.0440,.0560,.0680,.0730)      # 안팎 두께
        yt=I(.6080,.6260,.6490,.6590,.6620,.6600,.6590)   # 윗선
        yb=I(.5800,.5840,.5950,.5880,.5300,.4990,.4930)   # 아랫선
        if jk:   # 자켓 위로 꺼낸 후드: 자켓 등판·목 시보리만큼 밖으로
            o_=I(.0040,.0085,.0125,.0140,.0155,.0165,.0165);ri+=o_*.55;w+=o_*.75;yt+=.0020*float(sm(.1,.4,d));yb+=I(.0040,.0060,.0110,.0150,.0140,.0120,.0110)
        ov=np.exp(-(sa/.16)**2)*(1 if u<NU//2 else -1)   # 앞 겹침: 왼쪽 자락이 위
        ri+=.0022*ov;yt-=.0030*ov;yb-=.0030*ov;tp=max(0,1-abs(sa)/.13)**2;yb+=.0120*tp;yt-=.0050*tp   # 자락 끝 모서리는 둥글게
        for v in range(NV):
            b=2*np.pi*v/NV;co,si=np.cos(b),np.sin(b);bk=float(sm(.45,.80,d));k=2.35-.30*bk;s_=(abs(co)**k+abs(si)**k)**(-1/k);r=ri+w*(.5-.5*co*s_);y=(yt+yb)/2+(yt-yb)/2*si*s_;ou=max(0,-co)
            r-=(.006+.016*sm(.45,.9,d))*max(0,-si)**1.5            # 자루 밑은 등 쪽으로 말려 들어간다
            y-=.0360*bk*np.exp(-((b-np.pi/2+.16)/.40)**2)   # 입구: 목과 테두리 사이가 깊게 팬다
            g=np.exp(-((1-d)*np.pi*.10/.0050)**2)*(ou+.2);r-=.0024*g     # 뒤 가운데 솔기
            q=(y-yb)/(yt-yb);h=np.exp(-((q-.74)/.060)**2)*ou*float(sm(.40,.62,d));r-=.0042*h;r+=.0030*np.exp(-((q-.93)/.085)**2)*ou*bk;y-=.0100*float(sm(.80,1.,d))*max(0,si);r+=.0060*bk*ou*np.exp(-((q-.32)/.22)**2);y-=.0090*bk*ou*max(0,si)   # 아래는 불룩, 뒤 윗모서리는 둥글게. 가로로 늘어진 주름
            un=(1 if u>=NU//2 else 0)*np.exp(-(sa/.10)**2)
            P.append(C0+e*r+[0,y,0]);K.append((1-.12*g)*(1-.20*h)*(1-.20*bk*np.exp(-((b-2.12)/.10)**2))*(.82+.18*sm(-1,.0,si))*(1-.58*bk*np.exp(-((b-np.pi/2+.16)/.36)**2))*(1-.34*un))
    P=np.array(P)
    # 몸에 닿는 밑면은 겉면 밖으로 밀지 않고 몸 속에 묻는다: 겉면에 붙여 두면 두 면이 스쳐 경계가 톱니처럼 거칠다
    G=P.reshape(NU,NV,3)
    for _ in range(3):
        D=(np.roll(G,1,1)+np.roll(G,-1,1))/2-G;D[1:-1]=(D[1:-1]+(G[:-2]+G[2:])/2-G[1:-1])/2;G=G+.35*D
    P=G.reshape(-1,3)
    Q=[[u*NV+v,(u+1)*NV+v,(u+1)*NV+(v+1)%NV,u*NV+(v+1)%NV] for u in range(NU-1) for v in range(NV)]
    for o in(0,(NU-1)*NV):   # 앞 두 끝을 막는다
        for q in range(NV//2-1):Q.append([o+q,o+q+1,o+NV-2-q,o+NV-1-q])
    cen=G.mean(1);W=wt(P,24).reshape(NU,NV,27).mean(1)[:,None]*np.ones((1,NV,1))   # 한 단면은 한 무게로(찌그러지지 않게)
    for _ in range(10):W[1:-1]=(W[:-2]+2*W[1:-1]+W[2:])/4;m=(W[0]+W[-1])/2;W[0]=W[-1]=m
    arm=[5,6,7,8,9,10,11,12,23,24];m=W[...,arm]*.75;W[...,2]+=m.sum(-1);W[...,arm]-=m   # 팔은 덜 따라가되 어깨 위 보조 뼈(25·26)는 그대로 — 팔을 들면 어깨 살과 함께 올라앉는다
    HG[jk]=P.copy();ce=np.repeat(cen,NV,0);tc=cKDTree(P);fl=lambda c:c-ce[tc.query(c)[1]];return part(P,Q,W.reshape(-1,27),K,fl)
def cords(f,wt,hd,k=1.):
    L=[]
    for s,ln in((1,.090),(-1,.080)):   # 끈은 후드 앞자락의 구멍에서 나와 가슴으로 늘어진다
        x0=s*k*.0225;m=(np.abs(hd[:,0]-x0)<.0045)&(hd[:,2]>ZC);yy=hd[m,1];hy=yy.min()*.42+yy.max()*.58;q=hd[m];q=q[np.abs(q[:,1]-hy)<.007];o=q[np.argmax(q[:,2])].copy();o[0]=x0;near=hd[(np.linalg.norm(hd-o,axis=1)<.014)&(hd[:,2]>o[2]-.010)]
        c0=near-near.mean(0);n=np.linalg.svd(c0)[2][2];n*=np.sign(n[2]) or 1;c=o+n*.0010
        a_=np.cross(n,[0,1.,0]);a_/=np.linalg.norm(a_);b_=np.cross(n,a_);L.append(tube([c+(a_*np.cos(t)+b_*np.sin(t))*.0066 for t in np.linspace(0,2*np.pi+.9,18)],.0024,wt,cap=0,end=1))   # 구멍 테
        p=[c-n*.006,c-n*.001,c+n*.0036]
        for t in np.linspace(.10,1,20):
            y=c[1]-ln*t;x=x0+s*k*(.0035*np.sin(t*2.4)+.002*t);z=cast(f,x,min(y,.598))+.0036;w=float(sm(.0,.24,t));p.append([x,y,max(z,(c[2]+n[2]*.0036)*(1-w)+z*w)])
        L.append(tube(p,.0045,wt,cap=.0095,end=1.40))
    P,Q,K=join(L);W=wt(P,10);c=P.mean(0);ax=P*[1,1,1];return part(P,Q,W,K,None) if False else _tubefix(P,Q,W,K,L)
def _tubefix(P,Q,W,K,L):
    # 바깥 방향: 줄의 가운데에서
    ce=[];
    for p,_,_ in L:p=np.array(p).reshape(-1,8,3);ce.append(np.repeat(p.mean(1),8,0))
    ce=np.vstack(ce);t=cKDTree(P);return part(P,Q,W,K,lambda c:c-ce[t.query(c)[1]])
def pocket(f,wt):
    """캥거루 주머니: 옷 앞면을 따라 덧댄 판. 위 폭이 좁고 손 넣는 옆선이 비스듬하다"""
    NX,NY=26,12;P=[];K=[];y0,y1=.3690,.4480;hx=lambda t:.0830-.0300*float(sm(.18,.92,t))
    TS=np.r_[-.03,0,.02,np.linspace(.08,.92,NY-3),.98,1.,1.03];US=np.r_[-1.03,-1,-.985,np.linspace(-.93,.93,NX-3),.985,1,1.03]
    for t in TS:
        tc=np.clip(t,0,1);y=y0+(y1-y0)*tc
        for u in US:
            uc=np.clip(u,-1,1);x=uc*hx(tc);e=min(1-abs(uc),min(tc,1-tc)*.9);out=(u!=uc) or (t!=tc);h=-.0022 if out else .0030+.0034*float(sm(0,.12,e));x+=np.sign(u-uc)*.0052;yy=y+np.sign(t-tc)*.0046;z=cast(f,x,yy);c=np.array([x,yy,z]);n=grad(f,c[None])[0];n/=np.linalg.norm(n);P.append(c+n*h);op=float(sm(.10,.30,tc)*sm(.98,.90,tc));sh=.90 if out else 1-(.07*np.exp(-(e/.05)**2));K.append(sh-.42*op*np.exp(-((1-abs(uc))/.075)**2))
    nx=len(US);Q=[[j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i] for j in range(len(TS)-1) for i in range(nx-1)];P=np.array(P);return part(P,Q,wt(P),K,lambda c:grad(f,c))
def main(only=None):
    G=json.load(open(GJ));f,X,N,Q,I=body();n=len(X);rows=I['rows'];arm={i for r in rows[1:] for i in r}|{i for i,t in enumerate(I['tag']) if t=='d'}
    W,_=weights(X,Q,crease(f),rows[0],arm,legs=True,hand=True,name='body');W=midsym(X,W);XX,_,QQ,o,sg=mirror(X,[N],Q);T=G['n2']['tops'];KP=G['n2'].setdefault('knit',{});tee=None
    full=lambda X,N,W:(np.vstack([X,X*[-1,1,1]]),np.vstack([N,N*[-1,1,1]]),np.vstack([W,W[:,FL]]))
    for k in('니트','맨투맨','폴라','니트조끼'):
        if only and k not in only:continue
        if k=='니트조끼':tt=C.top('긴팔티');tee=full(*[a[tt['trunk']] for a in tt['half_']])
        t=C.top(k,tee);gt=gaAt(t['p'],np.array(t['n']));d=dict(p=P16(t['p']),n=N8(t['n']),i=b64(tri(t['q']),'<u2'),j=b64(t['j'],'u1'),w=W8(t['w']),rp=P16(t['rp']),g=G8(gt))
        for a_ in('dnk','dcf','arms','armf'):d[a_]=b64(np.round(np.clip(t[a_],-3.9,3.9)*8192),'<i2')
        if k!='니트조끼':
            TT=cKDTree(t['p']);ds,q=TT.query(XX,6);inn=((t['p'][q]-XX[:,None])*t['n'][q]).sum(2).mean(1)>0;ed=cKDTree(np.vstack([t['p'][lp]*[s,1,1] for lp in t['loops'].values() for s in(1,-1)])).query(XX)[0]
            tt_=AX.q(np.abs(XX))[0];lk=t['p'][t['loops']['neck']];pn=np.arctan2(np.abs(XX[:,0]),XX[:,2]-ZC);la=np.arctan2(lk[:,0],lk[:,2]-ZC);op=np.argsort(la);yn=np.interp(pn,la[op],lk[op,1]);te=C.KN[k]['te']
            h=(XX[:,1]<yn)&(ds[:,0]<.045)&inn&(ed>.014)&(XX[:,1]>C.KN[k]['hem']+.012);am=np.isin(o,list(arm));su=AX.side(np.abs(XX));h|=am&(tt_<te-np.where(su<-.012,.003,.012));d['h']=base64.b64encode(np.packbits(h.astype('u1'),bitorder='little').tobytes()).decode();print(k,'가린 살',int(h.sum()))
        T[k]=d
        if k in('니트','맨투맨'):
            kn=C.KN[k];fs=field(kn['T'],kn['r'][0],kn['r'][1],0.,False,False,yoke=kn['yoke'],kb=lambda p:.016+.020*sm(-.036,.036,AX.side(p)));wt=surf(t)
            if k=='니트':KP['꽈배기']=cable(fs,wt,t['p'][t['loops']['neck']])
            else:KP['후드']=hood(fs,wt);KP['후드겉']=hood(fs,wt,1);KP['끈']=cords(fs,wt,HG[0]);KP['끈겉']=cords(fs,wt,HG[1],.80);KP['주머니']=pocket(fs,wt)
    json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(base64.b64decode(v['i']))//12 for k,v in KP.items()})
if __name__=='__main__':main(sys.argv[1:] or None)
