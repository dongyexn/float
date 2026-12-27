"""니트 계열(2026-12-27): 라운드 니트·목폴라·맨투맨(후드티도 같은 몸판)·니트 조끼와 덧조각(후드·끈·주머니).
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
def part(P,Q,W,K,flip=None):
    """점·사각형·무게(27)·밝기 → 게임 자료. 면 방향은 flip(점→바깥 방향)으로 맞춘다"""
    P=np.array(P);Q=np.array(Q);fn=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]);c=P[Q].mean(1)
    if flip is not None:b=(fn*flip(c)).sum(1)<0;Q[b]=Q[b][:,::-1];fn[b]*=-1
    N=np.zeros_like(P)
    for k in range(4):np.add.at(N,Q[:,k],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;W=np.array(W);j=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,j,1);w/=w.sum(1)[:,None]
    return dict(p=P16(P),n=N8(N),j=b64(j,'u1'),w=W8(w),i=b64(tri(Q),'<u2'),k=b64(np.round(np.clip(K,0,1)*255),'u1'),g=G8(gaAt(P,N)))
def cast(f,x,y,z1=.32):
    """앞에서 z 방향으로 겉면을 찾는다"""
    z=np.linspace(z1,.10,900);X=np.stack([np.full(900,x),np.full(900,y),z],1);v=f(X);k=np.nonzero(v<0)[0][0];return z[k-1]+(z[k]-z[k-1])*v[k-1]/(v[k-1]-v[k])
def tube(pts,r,wt,n=8,cap=.006,end=1.35,sx=False):
    """끈: 점들을 잇는 둥근 줄, 끝은 도톰한 매듭"""
    P=[];Q=[];K=[];pts=np.array(pts);m=len(pts);T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for i in range(m):
        a=np.cross(T[i],[0,0,1.]) if not sx else np.array([1.,0,0])-T[i]*T[i][0];a/=np.linalg.norm(a)+1e-9;b=np.cross(T[i],a);left=s[-1]-s[i];R=r*(end if left<cap else 1)*(1 if left>.0008 or cap==0 else .35)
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
    앞은 납작하게 접힌 자락 두 장이 가운데를 지나 서로 엇갈려 겹친다(왼쪽이 위, 끝은 목선 솔기로 사라진다. 두 끝을 가운데서 맞대면 소시지 두 개로 보인다 — 사용자 2026-12-27). 뒤 윗면은 후드 입구라 가운데가 오목하다"""
    NV=44;CR=.25;P=[];K=[];C0=np.array([0,0,ZC]);AN=np.r_[np.linspace(-CR,.40,17)[:-1],np.linspace(.40,2*np.pi-.40,79),2*np.pi-np.linspace(.40,-CR,17)[1:]];NU=len(AN);YT=[];YB=[]
    for u in range(NU):
        a=AN[u];lf=u<=NU//2;sd=a if lf else 2*np.pi-a;sa=max(sd,0)*(1 if lf else -1);d=abs(sa)/np.pi;fr=1-float(sm(.30,1.15,sd));e=np.array([np.sin(a),0,np.cos(a)])   # d 0 앞 → 1 뒤
        I=lambda *v:float(PC([0,.12,.30,.50,.68,.84,1.],v)(d))
        ri=I(.066,.066,.063,.060,.058,.056,.055)      # 안쪽 자리(목에서)
        w=I(.0235,.0290,.0370,.0440,.0560,.0680,.0730)      # 안팎 두께
        yt=I(.6080,.6260,.6490,.6590,.6620,.6600,.6590)   # 윗선
        yb=I(.5800,.5840,.5950,.5880,.5300,.4990,.4930)   # 아랫선
        if jk:   # 자켓 위로 꺼낸 후드: 자켓 등판·목 시보리만큼 밖으로
            o_=I(.0040,.0085,.0125,.0140,.0155,.0165,.0165);ri+=o_*.55;w+=o_*.75;yt+=.0020*float(sm(.1,.4,d));yb+=I(.0040,.0060,.0110,.0150,.0140,.0120,.0110)
        # 앞자락: 얇고 납작한 판. 윗선은 가운데를 지나 목선까지 곧게 내려가고, 아랫선(목 솔기)은 이어진 한 줄
        F=lambda *v:float(PC([-CR,-.13,0,.20,.45,.80,1.2],v)(sd));ov=1-float(sm(.10,.55,sd))
        yt+=(F(.5870,.5960,.6045,.6150,.6295,.6450,.6540)-yt)*fr;yb+=((.5815 if lf else .5785)-yb)*(1-float(sm(.0,.60,sd)));w_=w;w+=(.0105*(.28+.72*float(sm(-CR,-.10,sd)))-w)*fr;ri+=(w_-(.0105*fr+w_*(1-fr)))*.80+(max(0,.0105-w) if sd<0 else 0)*.5+(.0072 if lf else .0022)*ov*float(sm(-CR-.08,-.05,sd))+.0012*fr+(.0060*fr if jk else 0)
        for v in range(NV):
            b=2*np.pi*v/NV;co,si=np.cos(b),np.sin(b);bk=float(sm(.45,.80,d));k=2.35-.30*bk+.9*fr;s_=(abs(co)**k+abs(si)**k)**(-1/k);r=ri+w*(.5-.5*co*s_);y=(yt+yb)/2+(yt-yb)/2*si*s_;ou=max(0,-co)
            r-=(.006+.016*sm(.45,.9,d))*max(0,-si)**1.5            # 자루 밑은 등 쪽으로 말려 들어간다
            y-=.0360*bk*np.exp(-((b-np.pi/2+.16)/.40)**2)   # 입구: 목과 테두리 사이가 깊게 팬다
            g=np.exp(-((1-d)*np.pi*.10/.0050)**2)*(ou+.2);r-=.0024*g     # 뒤 가운데 솔기
            q=(y-yb)/(yt-yb);h=np.exp(-((q-.74)/.060)**2)*ou*float(sm(.40,.62,d));r-=.0042*h;r+=.0030*np.exp(-((q-.93)/.085)**2)*ou*bk;y-=.0100*float(sm(.80,1.,d))*max(0,si);r+=.0060*bk*ou*np.exp(-((q-.32)/.22)**2);y-=.0090*bk*ou*max(0,si)   # 아래는 불룩, 뒤 윗모서리는 둥글게. 가로로 늘어진 주름
            un=0 if lf else float(sm(.42,.05,sd));e_=yt-y;ch=max(fr,1-float(sm(1.,1.9,sd)))*ou**.5*float(sm(-CR,-.10,sd));r+=.0022*ch*np.exp(-((e_-.0085)/.0070)**2);st=ch*np.exp(-((e_-.0186)/.0015)**2);r-=.0014*st   # 끈이 지나는 단: 윗선을 따라 도톰하고 아래에 박음질 골
            P.append(C0+e*r+[0,y,0]);K.append((1-.12*g)*(1-.20*h)*(1-.20*bk*np.exp(-((b-2.12)/.10)**2))*(.82+.18*sm(-1,.0,si))*(1-.58*bk*np.exp(-((b-np.pi/2+.16)/.36)**2))*(1-.30*un)*(1-.24*st)*(1-.30*fr*ou**.5*np.exp(-((y-yb-.0022)/.0020)**2)))
    P=np.array(P)
    # 몸에 닿는 밑면은 겉면 밖으로 밀지 않고 몸 속에 묻는다: 겉면에 붙여 두면 두 면이 스쳐 경계가 톱니처럼 거칠다
    G=P.reshape(NU,NV,3)
    for _ in range(2):
        D=(np.roll(G,1,1)+np.roll(G,-1,1))/2-G;D[1:-1]=(D[1:-1]+(G[:-2]+G[2:])/2-G[1:-1])/2;G=G+.35*D
    P=G.reshape(-1,3)
    Q=[[u*NV+v,(u+1)*NV+v,(u+1)*NV+(v+1)%NV,u*NV+(v+1)%NV] for u in range(NU-1) for v in range(NV)]
    for o in(0,(NU-1)*NV):   # 앞 두 끝을 막는다
        for q in range(NV//2-1):Q.append([o+q,o+q+1,o+NV-2-q,o+NV-1-q])
    cen=G.mean(1);W=wt(P,24).reshape(NU,NV,27).mean(1)[:,None]*np.ones((1,NV,1))   # 한 단면은 한 무게로(찌그러지지 않게)
    for _ in range(10):W[1:-1]=(W[:-2]+2*W[1:-1]+W[2:])/4;m=(W[0]+W[-1])/2;W[0]=W[-1]=m
    arm=[5,6,7,8,9,10,11,12,23,24];m=W[...,arm]*.75;W[...,2]+=m.sum(-1);W[...,arm]-=m   # 팔은 덜 따라가되 어깨 위 보조 뼈(25·26)는 그대로 — 팔을 들면 어깨 살과 함께 올라앉는다
    HG[jk]=P.copy();ce=np.repeat(cen,NV,0);tc=cKDTree(P);fl=lambda c:c-ce[tc.query(c)[1]];return part(P,Q,W.reshape(-1,27),K,fl)
def cords(f,wt,hd,NV=44,k=1.):
    """끈: 앞자락 단에 난 작은 구멍에서 나와 가슴으로 늘어진다"""
    L=[];G=hd.reshape(-1,NV,3);NU=len(G);hy=None
    for s,ln in((1,.088),(-1,.078)):
        x0=s*.0240*(1-.30*(k<1));H=G[:NU//2] if s>0 else G[NU//2+1:];u=np.argmin(np.where(H[:,:,2].max(1)>ZC+.05,np.abs(H[:,NV//2,0]-x0),9));q=H[u];yt=q[:,1].max();hy=yt-.0112 if hy is None else hy;m=np.arange(NV)[(q[:,2]>np.median(q[:,2]))];m=m[np.argsort(q[m,1])];o=np.array([np.interp(hy,q[m,1],q[m,k]) for k in(0,1,2)])   # 두 구멍은 같은 높이
        near=hd[np.linalg.norm(hd-o,axis=1)<.008];c0=near-near.mean(0);n=np.linalg.svd(c0)[2][2];n*=np.sign(n[2]) or 1;c=o+n*.0004
        a_=np.cross(n,[0,1.,0]);a_/=np.linalg.norm(a_);b_=np.cross(n,a_);M_=32;TT=np.arange(M_)/M_*2*np.pi
        # 구멍: 매끈한 고리(둥근 단면) 하나와 그 안을 꽉 채운 어두운 면. 어두운 면 가장자리는 고리 속에 묻혀 톱니가 안 보인다
        P_=[];K_=[]
        for t in TT:
            e=a_*np.cos(t)+b_*np.sin(t)
            for q in range(12):f_=2*np.pi*q/12;P_.append(c+e*(.0050+.0015*np.cos(f_))+n*(.0016+.0013*np.sin(f_)));K_.append(.70+.12*np.sin(f_))
        rq=[[u*12+q,((u+1)%M_)*12+q,((u+1)%M_)*12+(q+1)%12,u*12+(q+1)%12] for u in range(M_) for q in range(12)];L.append((P_,rq,K_))
        L.append(([c+(a_*np.cos(t)+b_*np.sin(t))*(.0025+.0024*np.cos(2*np.pi*q/12))+n*(.0014+.0004*np.sin(2*np.pi*q/12)) for t in TT for q in range(12)],rq,[.20]*(12*M_)))
        # 끈: 구멍에서 나와 앞자락과 가슴에 걸쳐 팽팽하게 드리운다. 걸리는 자리들의 볼록한 껍질을 따라가 꺾이지 않는다
        ar=[c+n*(.0040*np.sin(f_)-.0012)-np.array([0,.0036*(1-np.cos(f_)),0]) for f_ in np.linspace(-.5,np.pi/2,9)];s0=ar.pop();ys=np.linspace(s0[1],s0[1]-ln,40);xs=c[0]*(1-(1-k)*(s0[1]-ys)/ln)
        def lobe(x,y):m=(np.abs(hd[:,0]-x)<.006)&(np.abs(hd[:,1]-y)<.0045)&(hd[:,2]>ZC);return hd[m,2].max() if m.any() else -9
        zs=np.array([max(cast(f,x,min(y,.598)),lobe(x,y))+.0034 for x,y in zip(xs,ys)]);zs[0]=s0[2];h=[0]
        while h[-1]<len(ys)-1:   # 앞쪽 껍질
            a0=h[-1];h.append(a0+1+int(np.argmax((zs[a0+1:]-zs[a0])/(ys[a0]-ys[a0+1:]))))
        zz=np.interp(-ys,-ys[h],zs[h])
        for _ in range(12):zz[1:-1]=np.maximum((zz[:-2]+2*zz[1:-1]+zz[2:])/4,zs[1:-1]-.0006)
        L.append(tube(ar+[[x,y,z] for x,y,z in zip(xs,ys,zz)],.0034,wt,n=12,cap=.0095,end=1.35,sx=True))
    P,Q,K=join(L);W=wt(P,10);c=P.mean(0);ax=P*[1,1,1];return part(P,Q,W,K,None) if False else _tubefix(P,Q,W,K,L)
def _tubefix(P,Q,W,K,L):
    # 바깥 방향: 줄의 가운데에서
    ce=[];
    for p,_,_ in L:p=np.array(p).reshape(-1,12,3);ce.append(np.repeat(p.mean(1),12,0))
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
    for k in('니트','반팔니트','맨투맨','폴라','니트조끼'):
        if only and k not in only:continue
        if k=='니트조끼':tt=C.top('긴팔티');tee=full(*[a[tt['trunk']] for a in tt['half_']])
        t=C.top(k,tee);gt=gaAt(t['p'],np.array(t['n']));d=dict(p=P16(t['p']),n=N8(t['n']),i=b64(tri(t['q']),'<u2'),j=b64(t['j'],'u1'),w=W8(t['w']),rp=P16(t['rp']),g=G8(gt))
        for a_ in('dnk','dcf','arms','armf'):d[a_]=b64(np.round(np.clip(t[a_],-3.9,3.9)*8192),'<i2')
        if k!='니트조끼':
            TT=cKDTree(t['p']);ds,q=TT.query(XX,6);inn=((t['p'][q]-XX[:,None])*t['n'][q]).sum(2).mean(1)>0;ed=cKDTree(np.vstack([t['p'][lp]*[s,1,1] for q_,lp in t['loops'].items() if k!='폴라' or q_!='neck' for s in(1,-1)])).query(XX)[0]
            tt_=AX.q(np.abs(XX))[0];lk=t['p'][t['loops']['neck']];pn=np.arctan2(np.abs(XX[:,0]),XX[:,2]-ZC);la=np.arctan2(lk[:,0],lk[:,2]-ZC);op=np.argsort(la);yn=np.interp(pn,la[op],lk[op,1])+(.024 if k=='폴라' else 0);   # 목폴라는 목단 속 살까지 가린다(만세에서 비쳤다)
            te=C.KN[k]['te']
            h=(XX[:,1]<yn)&(ds[:,0]<.045)&inn&(ed>.014)&(XX[:,1]>C.KN[k]['hem']+.012);am=np.isin(o,list(arm));su=AX.side(np.abs(XX));h|=am&(tt_<te-np.where(su<-.012,.003,.012));h&=~((k=='반팔니트')&(tt_>te-np.where(su>-.004,.027,.013))&am);   # 짧은 소매는 단 속 팔을 남긴다(만세에서 잘린 살 끝이 보였다)
            d['h']=base64.b64encode(np.packbits(h.astype('u1'),bitorder='little').tobytes()).decode();print(k,'가린 살',int(h.sum()))
        T[k]=d
        if k in('니트','맨투맨'):
            kn=C.KN[k];fs=field(kn['T'],kn['r'][0],kn['r'][1],0.,False,False,yoke=kn['yoke'],kb=lambda p:.016+.020*sm(-.036,.036,AX.side(p)));wt=surf(t)
            if k=='맨투맨':KP['후드']=hood(fs,wt);KP['후드겉']=hood(fs,wt,1);KP['끈']=cords(fs,wt,HG[0]);KP['끈겉']=cords(fs,wt,HG[1],k=.72);KP['주머니']=pocket(fs,wt)
    json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(base64.b64decode(v['i']))//12 for k,v in KP.items()})
if __name__=='__main__':main(sys.argv[1:] or None)
