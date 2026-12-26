"""8판 엔진: 또렷한 경계만 벡터 길로 자르고, 면 안의 색은 성긴 색 그물(그라데이션 메시)로 채운다."""
import tr
from tr import *
import base64
import strokes
tr.SOFT=0;BL=[.62]
KS=3.4
def grad(C,s=.8):
    G=cv2.GaussianBlur(C,(0,0),s) if s else C
    return np.sqrt(sum(cv2.Sobel(G[...,c],cv2.CV_32F,1,0,scale=.125)**2+cv2.Sobel(G[...,c],cv2.CV_32F,0,1,scale=.125)**2 for c in range(3)))
def segE(C,M,thr=15,minpx=24,sig=.8):
    """경계의 색 차이가 thr 보다 작은 이웃끼리 합친다"""
    g=grad(C,sig);gq=np.round(g*8)/8;mk,_=nd.label((nd.minimum_filter(gq,3)==gq)&M);L=watershed(gq,mk,mask=M);n=L.max()+1;N=np.bincount(L.ravel(),minlength=n).astype(float);N[0]=0
    adj=[dict() for _ in range(n)];G=cv2.GaussianBlur(C,(0,0),sig);P=np.pad(G,((1,2),(1,2),(0,0)),mode='edge');v=lambda s,t:cbs(P[s]-P[t])*1.15;jump={1:v((slice(1,-2),slice(3,None)),(slice(1,-2),slice(0,-3)))[:,:-1],0:v((slice(3,None),slice(1,-2)),(slice(0,-3),slice(1,-2)))[:-1]}
    for a,b,ax in ((L[:,:-1],L[:,1:],1),(L[:-1],L[1:],0)):
        k=(a!=b)&(a>0)&(b>0);i=np.minimum(a[k],b[k]).astype(np.int64);j=np.maximum(a[k],b[k]);e=jump[ax][k];u,inv=np.unique(i*n+j,return_inverse=True)
        for q,(s,c) in zip(u,zip(np.bincount(inv,e),np.bincount(inv))):
            i_,j_=int(q//n),int(q%n);o=adj[i_].get(j_,(0,0));v=(o[0]+s,o[1]+c);adj[i_][j_]=v;adj[j_][i_]=v
    par=list(range(n));H=[]
    push=lambda i,j:heapq.heappush(H,(adj[i][j][0]/adj[i][j][1],i,j,adj[i][j][1]))
    for i in range(1,n):
        for j in adj[i]:
            if j>i:push(i,j)
    while H:
        e,i,j,c=heapq.heappop(H)
        if par[i]!=i or par[j]!=j or j not in adj[i] or adj[i][j][1]!=c:continue
        m=min(N[i],N[j]);t=thr*(1 if m>=400 else 1.6 if m>=minpx else 1e9)
        if e>t:continue
        if N[i]<N[j]:i,j=j,i
        N[i]+=N[j];par[j]=i
        for k,v in adj[j].items():
            if k==i:continue
            adj[k].pop(j,None);o=adj[i].get(k,(0,0));w=(o[0]+v[0],o[1]+v[1]);adj[i][k]=w;adj[k][i]=w;push(min(i,k),max(i,k))
        adj[i].pop(j,None);adj[j]={}
    def f(i):
        while par[i]!=i:i=par[i]
        return i
    m=np.array([f(i) for i in range(n)]);_,inv=np.unique(m[1:],return_inverse=True);r=np.zeros(n,int);r[1:]=inv+1;return r[L]
def absorb(C,L,M):
    """경계의 번진 띠에서 생긴 조각을 이웃 면에 돌려준다"""
    g=grad(C,.8);n=L.max()+1;N=np.bincount(L.ravel(),minlength=n);G=nd.median(g,L,np.arange(n));di=cv2.distanceTransform((L>0).astype(np.uint8),cv2.DIST_L2,5);bad=(N<260)&(np.nan_to_num(G)*KS>30)|(N<40);bad[0]=False;bh,th=ridge(C,15);rg=np.nan_to_num(nd.median(np.maximum(bh,th),L,np.arange(n)));ob=nd.find_objects(L);dg=np.array([0]+[np.hypot(o[0].stop-o[0].start,o[1].stop-o[1].start) if o else 0 for o in ob]);bad&=~((rg>14)&(dg>24)&(N>=30))
    if not bad.any() or not (~bad[1:]&(N[1:]>0)).any():return L
    mk=np.where(bad[L],0,L);sn=snap(C,M,2,1);R=watershed(np.round(grad(sn,.6)*4)/4,mk,mask=M);R=np.where(R==0,L,R);u,inv=np.unique(R,return_inverse=True);inv=inv.reshape(R.shape);return inv if u[0]==0 else inv+1
def split(L,Z,mn=60,fr=.08):
    """부위 경계를 넘는 면을 가른다. 얇은 자투리와 흰자·눈동자 사이는 가르지 않고 많은 쪽을 따른다"""
    N=np.zeros_like(L);tag={};k=0;ob=nd.find_objects(L)
    for i,o in enumerate(ob,1):
        if o is None:continue
        q=L[o]==i;n=int(q.sum())
        if not n:continue
        z=np.where(q,Z[o],-1);c=np.bincount(z[q],minlength=10)
        if c[2] and c[3]:a,b=(2,3) if c[2]>=c[3] else (3,2);z[z==b]=a;c[a]+=c[b];c[b]=0
        od=np.argsort(-c);m=od[0]
        for t in od[1:]:
            if not c[t]:continue
            w=z==t;th=cv2.distanceTransform(np.pad(w.astype(np.uint8),1),cv2.DIST_L2,3).max()
            if not(c[t]>=mn and c[t]>fr*n and th>4):z[w]=m
        for t in np.unique(z[q]):k+=1;N[o][z==t]=k;tag[k]=int(t)
    return N,tag
def box(q,p,sh):
    y,x=np.nonzero(q);return (slice(max(0,y.min()-p),min(sh[0],y.max()+p+1)),slice(max(0,x.min()-p),min(sh[1],x.max()+p+1)))
def field(C,w,s=5):
    """가중 번짐으로 채운 색"""
    o=None
    for k in (s,s*3,s*9,s*30):
        d=max(1,int(k/3));W=cv2.resize(w,(max(1,w.shape[1]//d),max(1,w.shape[0]//d)),interpolation=cv2.INTER_AREA) if d>1 else w;V=cv2.resize(C*w[...,None],(W.shape[1],W.shape[0]),interpolation=cv2.INTER_AREA) if d>1 else C*w[...,None]
        W2=cv2.GaussianBlur(W,(0,0),k/d);V2=cv2.GaussianBlur(V,(0,0),k/d)
        if d>1:W2=cv2.resize(W2,(w.shape[1],w.shape[0]));V2=cv2.resize(V2,(w.shape[1],w.shape[0]))
        a=np.clip(W2/.02,0,1)[...,None];v=V2/np.maximum(W2,1e-9)[...,None]
        o=v if o is None else o;al=a if k==s else al
        if k!=s:o=o*al+v*(1-al);al=np.maximum(al,a)
    return o
def fuse(C,L,thr=15,rounds=6):
    """이어지는 선·면의 조각을 합친다: 맞닿은 곳에서 두 면의 속색이 거의 같으면 한 면"""
    for rd in range(rounds):
        n=L.max()+1;ob=nd.find_objects(L);F={}
        def fl(i):
            if i not in F:
                o=ob[i-1];s=(slice(max(0,o[0].start-3),min(L.shape[0],o[0].stop+3)),slice(max(0,o[1].start-3),min(L.shape[1],o[1].stop+3)));q=L[s]==i;di=cv2.distanceTransform(np.pad(q.astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];F[i]=(s,field(C[s],(np.clip(di-.6,.01,2.5)**2*q).astype(np.float32),3))
            return F[i]
        P={}
        for a,b,oy,ox in ((L[:,:-1],L[:,1:],0,1),(L[:-1],L[1:],1,0)):
            y,x=np.nonzero((a!=b)&(a>0)&(b>0));la,lb=a[y,x],b[y,x];k=np.minimum(la,lb).astype(np.int64)*n+np.maximum(la,lb)
            for u in np.unique(k):
                q=k==u;i,j=int(u//n),int(u%n);v=[]
                for t in(i,j):s,f=fl(t);v.append(f[np.clip(y[q]-s[0].start,0,f.shape[0]-1),np.clip(x[q]-s[1].start,0,f.shape[1]-1)])
                P.setdefault((i,j),[]).append(cbs(v[0]-v[1]))
        P={k:float(np.mean(np.concatenate(v))) for k,v in P.items()};best={}
        for (i,j),e in P.items():
            for a,b in((i,j),(j,i)):
                if e<best.get(a,(1e9,0))[0]:best[a]=(e,b)
        m=np.arange(n);c=0
        for a,(e,b) in best.items():
            if e<thr and best[b][1]==a and a<b:m[b]=a;c+=1
        if not c:break
        u,inv=np.unique(m[L],return_inverse=True);L=inv.reshape(L.shape);L=L if u[0]==0 else L+1
    return L
class Grid:
    """상자 안 색 그물. 칸 가운데가 마디(두 방향 1차)"""
    def __init__(g,s,cell,ch=3):
        g.s=s;h,w=s[0].stop-s[0].start,s[1].stop-s[1].start;g.nx=max(1,int(round(w/cell)));g.ny=max(1,int(round(h/cell)));g.h,g.w=h,w;g.v=np.zeros((g.ny,g.nx,ch),np.float32)
    def up(g):
        r=cv2.resize(np.clip(g.v,0,255),(g.w,g.h),interpolation=cv2.INTER_LINEAR);return r.reshape(g.h,g.w,-1)
    def down(g,a):
        r=cv2.resize(a.astype(np.float32),(g.nx,g.ny),interpolation=cv2.INTER_AREA);return r.reshape(g.ny,g.nx,-1)
def cellof(q,n):
    t=n/max(1,(cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3)))>0).sum()/2)*2 # 평균 두께
    return 8 if n>5000 and t>14 else 10 if n>1500 and t>9 else 12 if n>400 else 15
def mkgrid(C,q,m,s,w=None):
    """q 자기 화소, m 덮는 범위"""
    di=cv2.distanceTransform(np.pad(q[s].astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];w=np.clip(di-.6,.03,1.6)*q[s];w=w.astype(np.float32);n=int(q.sum());G=Grid(s,cellof(q[s],n));F=field(C[s],w,4);G.v[:]=G.down(F).reshape(G.v.shape);return G
def comp2(lay,shape,sk=None):
    """또렷하게 겹친 뒤 전체를 BL 만큼 한 번 번지게(엔진과 같다). sk 없으면 투명도로 나눈 색"""
    H,W=shape;o=np.zeros((H,W,4),np.float32)
    for q in lay:
        g=q['G'];s=g.s;w=q['cov'][s][...,None];o[s]=o[s]*(1-w);o[s][...,:3]+=g.up()[...,:3]*w;o[s][...,3:]+=w
    o=cv2.GaussianBlur(o,(0,0),BL[0]);a=o[...,3:]
    return o[...,:3]+np.float32(sk)*(1-a) if sk is not None else o[...,:3]/np.maximum(a,.02)
tr.comp=comp2
def weights(lay,shape):
    v=np.ones(shape,np.float32)
    for q in reversed(lay):s=q['G'].s;q['w']=(q['cov'][s]*v[s]);v[s]*=1-q['cov'][s]
def solve2(C,A,lay,it=10):
    sh=A.shape;U=C*A[...,None]+SK*(1-A[...,None]);weights(lay,sh);M=np.clip((A-.75)/.25,0,1);tp=np.zeros(sh,np.float32)
    for q in lay:s=q['G'].s;tp[s]=np.maximum(tp[s],q['w'])
    M=M*np.where(cv2.erode(tp,np.ones((3,3)))>.97,1,.08).astype(np.float32)
    for q in lay:
        g=q['G'];w=q['w']*M[g.s];q['dw']=g.down(w)
    for t in range(it):
        R=(U-comp2(lay,sh,SK))
        for q in lay:
            g=q['G'];w=q['w']*M[g.s];d=g.down(R[g.s]*w[...,None]);g.v+=np.clip(d/(q['dw']+.012),-60,60)*.8
        for q in lay:g=q['G'];g.v=np.clip(np.clip(g.v,g.v0-12,g.v0+12),0,255)
    return lay
def layers2(C,A,L,tag,g):
    H,W=A.shape;M=L>0;ids=[i for i in np.unique(L) if i];sb={i:box(L==i,34,(H,W)) for i in ids}
    rng=cbs(np.stack([nd.maximum_filter(C[...,c],15)-nd.minimum_filter(C[...,c],15) for c in range(3)],-1));soft={}
    for a,b,oy,ox in ((L[:,:-1],L[:,1:],0,1),(L[:-1],L[1:],1,0)):
        k=(a!=b)&(a>0)&(b>0);y,x=np.nonzero(k);la,lb=a[k],b[k];key=np.minimum(la,lb).astype(np.int64)*(L.max()+1)+np.maximum(la,lb);o=np.argsort(key);ks,st=np.unique(key[o],return_index=True)
        for q,id_ in zip(ks,np.split(o,st[1:])):
            yy,xx=y[id_],x[id_];gg=np.maximum(g[yy,xx],g[yy+oy,xx+ox]);p=(int(q//(L.max()+1)),int(q%(L.max()+1)))
            i,j=p;fi,fj=(L==i),(L==j) if 0 else (None,None);r=rng[yy,xx];sg=np.median(np.sqrt(np.maximum(0,(r/np.maximum(gg,.4)/2.507)**2-.7)));v=soft.setdefault(p,[0,0]);v[0]+=len(yy);v[1]+=len(yy)*sg
    sf={k:(v[1]/v[0],v[0]) for k,v in soft.items()}
    ar={i:int(nd.binary_fill_holes(L[sb[i]]==i).sum()) for i in ids};order=sorted(ids,key=lambda i:(tag.get(i,0),-ar[i]));rk={i:t for t,i in enumerate(order)};later=M.copy();out=[];mc={i:np.median(C[L==i],0) for i in ids}
    for t,i in enumerate(order):
        s=sb[i];mi=L==i;later&=~mi;m_,l_=mi[s],later[s];same=np.isin(L[s],[j for j in ids if tag.get(j,0)==tag.get(i,0)]);nb=[((k[0] if k[1]==i else k[1]),v) for k,v in sf.items() if i in k];es=[(j,v) for j,v in nb if rk[j]<t]
        softn=[j for j,v in es if v[0]>1.9 and tag.get(j,0)==tag.get(i,0)];sig=0
        if softn:n=sum(v[1] for j,v in es if j in softn);sig=float(min(8,(sum(v[0]*v[1] for j,v in es if j in softn)/n)))
        sig=min(sig,.4*float(np.percentile(cv2.distanceTransform(np.pad(m_.astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1][m_],90)));sig=0 if sig<2.4 or m_.sum()<900 else sig
        first=t==0 or tag.get(order[t-1],0)!=tag.get(i,0);base=m_|(l_&nd.binary_dilation(m_,iterations=3))|(l_&~same&nd.binary_dilation(m_,iterations=7))|(l_&same&nd.binary_dilation(m_,iterations=12));base=nd.binary_fill_holes(base)&(m_|l_);dn=cv2.distanceTransform(np.pad((m_|l_).astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];lk=np.isin(L[s],[j for j in ids if cbs(mc[j]-mc[i])<75]);base&=m_|lk|(dn>3.5)|nd.binary_dilation(m_,iterations=2);clip=None;B=np.zeros((H,W),bool)
        if sig:
            sn=np.isin(L[s],softn);r=int(np.ceil(sig*2.2));ext=nd.binary_dilation(m_,iterations=r)&~sn&~m_;cl=m_|(base&(m_|l_))|l_&nd.binary_dilation(m_,iterations=3)|(sn&nd.binary_dilation(m_,iterations=r+1))
            if (nd.binary_dilation(base,iterations=r)&~cl).any():clip=np.zeros((H,W),bool);clip[s]=cl
            base=base|ext
        if first:
            B|=(mi|later)&np.isin(L,[j for j in ids if tag.get(j,0)==tag.get(i,0) and cbs(mc[j]-mc[i])<75]);lb_,_=nd.label(B);B=np.isin(lb_,[v for v in np.unique(lb_[mi]) if v])
        if first and clip is not None:clip=clip|B
        B[s]|=base;out.append(dict(tag=tag.get(i,0),i=int(i),mask=B,mi=mi,sig=round(sig,1),clip=clip,own=int(mi.sum())))
    return out
def edgem(C,A,I,L2,F):
    """I(참/거짓) 의 테를 화소 아래까지: 살과 만나면 투명도, 다른 면과 만나면 두 색의 섞인 비율"""
    o=I.astype(np.float32);H,W=I.shape;s=box(I,6,(H,W));I=I[s];L=L2[s];C=C[s];A=A[s];y0,x0=s[0].start,s[1].start;do,(iy,ix)=nd.distance_transform_edt(~I,return_indices=True)
    if I.all():return o
    di,(oy,ox)=nd.distance_transform_edt(I,return_indices=True);y,x=np.nonzero((I&(di<=2.4))|(~I&(do<=2.4)));q=I[y,x];yi=np.where(q,y,iy[y,x]);xi=np.where(q,x,ix[y,x]);yo=np.where(q,oy[y,x],y);xo=np.where(q,ox[y,x],x);v=A[y,x].copy();li,lo=L[yi,xi],L[yo,xo]
    for a,b in set(zip(li.tolist(),lo.tolist())):
        if b==0:continue
        k=(li==a)&(lo==b);p=lambda z:z[1][np.clip(y[k]+y0-z[0][0].start,0,z[1].shape[0]-1),np.clip(x[k]+x0-z[0][1].start,0,z[1].shape[1]-1)];m0,m1=p(F[a]),p(F[b]);d=m0-m1;n=(d*d).sum(-1);v[k]=np.minimum(v[k] if 0 else 1,np.where(n>14**2,np.clip(((C[y[k],x[k]]-m1)*d).sum(-1)/np.maximum(n,1),0,1),q[k]))
    t=o[s];t[y,x]=np.clip(v,0,1);o[s]=t;return o
def fmask2(C,A,L,i,F,g,under=()):
    H,W=L.shape;q=L==i;s=box(q,6,(H,W));q=q[s];l=L[s];c=C[s];a=A[s];f=q.astype(np.float32);di=cv2.distanceTransform(np.pad(q.astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];do,(iy,ix)=nd.distance_transform_edt(~q,return_indices=True);_,(oy,ox)=nd.distance_transform_edt(q,return_indices=True);bd=(q&(di<=2.4))|(~q&(do<=2.4));oth=np.where(q,l[oy,ox],l);mi=F[i][1] if F[i][0]==s else None
    z=F[i];mi=z[1][s[0].start-z[0][0].start:s[0].stop-z[0][0].start,s[1].start-z[0][1].start:s[1].stop-z[0][1].start]
    for j in np.unique(oth[bd]):
        k=bd&(oth==j)
        if j==0 or j in under:f[k]=q[k];continue
        z=F[j];y0,x0=s[0].start-z[0][0].start,s[1].start-z[0][1].start;yy,xx=np.nonzero(k);yy=np.clip(yy+y0,0,z[1].shape[0]-1);xx=np.clip(xx+x0,0,z[1].shape[1]-1);mj=z[1][yy,xx];d=mi[k]-mj;n=(d*d).sum(-1);v=((c[k]-mj)*d).sum(-1)/np.maximum(n,1);f[k]=np.where(n>14**2,np.clip(v,0,1),f[k])
    o=np.zeros((H,W),np.float32);o[s]=f;return o
def cov2(q,sh):
    q['cov']=raster(q['bz'],sh,q['sig'])
    if q['clip'] is not None:q['cov']=q['cov']*raster(q['cbz'],sh)
    if q.get('op',1)<1:q['cov']=q['cov']*q['op']
    return q
def cbox(q,sh):
    c=q['cov']>.004
    if not c.any():return None
    return box(c,1,sh)
def refine2(C,A,lay,T,Z,ok,tol=.5,minpx=24):
    sh=A.shape;U=C*A[...,None]+SK*(1-A[...,None]);d=U-comp2(lay,sh,SK);R=comp2(lay,sh);e=cbs(d)*(A>.5);DE=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5);es=cbs(np.dstack([sm(d[...,c]*np.clip(DE/2.5,.0,1)*ok,1.4) for c in range(3)]))*(A>.5);m=es>T*.42;l,n=nd.label(m,np.ones((3,3)));sz=np.bincount(l.ravel(),np.maximum(0,es.ravel()-T*.8));big=np.isin(l,[i for i in range(1,n+1) if sz[i]>T*minpx*.3])
    if not big.any():return 0
    L=segE(d+128,big,T*1.1,minpx=24,sig=.7);tg={}
    if Z is not None:L,tg=split(L,Z,24,.15)
    GR=grad(C,0);add=0;bi=max(q['i'] for q in lay)+1
    for i in range(1,L.max()+1):
        q=L==i;n=int(q.sum())
        if n<minpx+8:continue
        cm=np.median(C[q],0)
        if n<170 and cm[0]>195 and cm[0]-cm[2]>50 and cm[1]-cm[2]>20 and np.median(DE[q])<6:continue # 바깥 테의 살구 부스러기
        s=box(q,14,sh);qs=q[s];w=es[s]*qs
        if w.sum()<T*minpx*1.1:continue
        P=field(C[s],(w**2).astype(np.float32)+1e-6,4);v=P-R[s];nn=(v*v).sum(-1);nb=nd.binary_dilation(qs,iterations=3);f=np.where(nn>80,np.clip(((C[s]-R[s])*v).sum(-1)/np.maximum(nn,1),0,1),0)*nb*np.clip(DE[s]-.7,0,1);z=np.zeros(sh,np.float32);z[s]=f;b=(f>.3)&(f<.7);sg=float(np.median(np.sqrt(nn[b])/np.maximum(GR[s][b],.4)))/2.507 if b.sum()>12 else 0;ctr=float(np.sqrt(nn[qs]).mean())
        if sg>2.6 and (n<=260 or ctr<13) or sg>2.1 and n<=420:continue # 원본에 없는 경계는 만들지 않는다
        sg=round(min(6,sg),1) if sg>1.9 and n>120 else 0
        bz=contours(sm(z,.5 if sg==0 else 1),tol)
        if not bz:continue
        Q=dict(tag=tg.get(i,0),i=bi+i,sig=sg,clip=None,bz=bz,own=n,mi=q)
        if sg:
            zone=nd.binary_dilation(q,iterations=int(3*sg)+2)&(DE>.8)
            if Z is not None:zone&=Z==tg.get(i,0)
            if (nd.binary_dilation(q,iterations=int(2*sg)+1)&~zone).any():
                Q['clip']=zone;Q['cbz']=contours(sm(zone,.8),tol)
                if not Q['cbz']:continue
        cov2(Q,sh);b=cbox(Q,sh)
        if b is None:continue
        G=Grid(b,cellof(q[b],n));F=np.zeros(sh+(3,),np.float32);F[:]=np.median(C[q],0);F[s]=P;G.v[:]=G.down(F[b]).reshape(G.v.shape);G.v0=G.v.copy();Q['G']=G;lay.append(Q);add+=1
    return add
def size2(q):return len(dpath(q['bz'],0,0))+(len(dpath(q['cbz'],0,0)) if q['clip'] is not None else 0)+q['G'].nx*q['G'].ny*2+30
def prune2(C,A,lay,per):
    U=C*A[...,None]+SK*(1-A[...,None]);M=(A>.5).astype(np.float32);keep=list(lay)
    def cmp(Q,s):
        o=np.zeros((s[0].stop-s[0].start,s[1].stop-s[1].start,3),np.float32);ac=np.zeros(o.shape[:2]+(1,),np.float32)
        for q in Q:
            b=q['G'].s;y0,y1,x0,x1=max(b[0].start,s[0].start),min(b[0].stop,s[0].stop),max(b[1].start,s[1].start),min(b[1].stop,s[1].stop)
            if y0>=y1 or x0>=x1:continue
            w=q['cov'][y0:y1,x0:x1]
            if w.max()<.004:continue
            t=(slice(y0-s[0].start,y1-s[0].start),slice(x0-s[1].start,x1-s[1].start));u=q['G'].up()[y0-b[0].start:y1-b[0].start,x0-b[1].start:x1-b[1].start];w=w[...,None];o[t]=o[t]*(1-w)+u*w;ac[t]=ac[t]*(1-w)+w
        return cv2.GaussianBlur(o+SK*(1-ac),(0,0),BL[0])
    for q in sorted([q for q in lay if q['own']<4000],key=lambda q:q['w'].sum()):
        s=q['G'].s;a=cmp(keep,s);K=[z for z in keep if z is not q];b=cmp(K,s);m=M[s][...,None];gain=float((sm(U[s]-b,.7)**2).sum()-(sm(U[s]-a,.7)**2).sum())/3
        if gain<per*100*size2(q):keep=K
    return keep
def clean(C,A,dp=2.6):
    """바깥 테 두께 2~3 화소의 누끼 색을 안쪽 색으로 바꾸고, 밖은 가까운 안쪽 색으로 채운다"""
    M=A>.5;d=cv2.distanceTransform(np.pad(M.astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];Y=C@np.array([.3,.59,.11],np.float32);rd=(d>=nd.maximum_filter(d,3)-.01)&(d>.9);core=(d>=dp)|rd&(d<dp);core&=M
    if not core.any():return C
    _,(iy,ix)=nd.distance_transform_edt(~core,return_indices=True);k=M&~core&(Y>Y[iy,ix]-8);o=C.copy();o[k]=C[iy[k],ix[k]];b=np.dstack([sm(o[...,c],1.) for c in range(3)]);o[k]=b[k];_,(iy,ix)=nd.distance_transform_edt(~(A>.75) if (A>.75).any() else ~M,return_indices=True);k=(A<=.75)&(A>.5)&(Y>(o@np.array([.3,.59,.11],np.float32))[iy,ix]-8);o[k]=o[iy[k],ix[k]];_,(iy,ix)=nd.distance_transform_edt(~M,return_indices=True);k=~M;o[k]=o[iy[k],ix[k]];return o
SK=np.array([238,221,203],np.float32)
def acov(C0,C,A):
    """테의 주황 찌꺼기는 살로 치고, 안쪽 색이 차지하는 비율만 덮임으로 본다"""
    U=C0*A[...,None]+SK*(1-A[...,None]);d=C-SK;n=(d*d).sum(-1);v=np.clip(((U-SK)*d).sum(-1)/np.maximum(n,1),0,1);di=cv2.distanceTransform(np.pad((A>.5).astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];k=(A>.02)&(di<2.6)&(n>60**2);o=A.copy();o[k]=np.minimum(A[k],v[k]);return o
def err(C,A,lay):d=C*A[...,None]+SK*(1-A[...,None])-comp2(lay,A.shape,SK);h=lambda z:cv2.resize(z,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);e=cbs(h(d))[h(A)>.1];return round(float(e.mean()),2),round(float(np.percentile(e,99)),1)
def fit(G,F,n=4):
    G.v[:]=G.down(F).reshape(G.v.shape)
    for _ in range(n):G.v+=G.down(F-cv2.resize(G.v,(G.w,G.h),interpolation=cv2.INTER_LINEAR).reshape(F.shape)).reshape(G.v.shape)*.8;G.v=np.clip(G.v,0,255)
    return G
def dense(C0,A,cell=2.2,tag=0,i=0):
    """작고 가는 부위(눈썹·쌍꺼풀·떨어진 속눈썹): 윤곽 하나 + 촘촘한 색 그물. 1~2화소 테두리까지 남는다"""
    C=clean(C0,A,1.8);A_=acov(C0,C,A);sh=A.shape;r=np.clip(nd.maximum_filter(sm(A_,.4),3),.3,1);C=C*r[...,None]+SK*(1-r[...,None]);A_=np.clip(A_/r,0,1);bz=contours(sm(A_,.4)*np.where(r<.95,1.12,1),.3)
    if not bz:return []
    q=dict(tag=tag,i=i,sig=0,clip=None,bz=bz,own=9e9,mi=A_>.5);cov2(q,sh);b=cbox(q,sh)
    if b is None:return []
    w=np.clip((A_[b]-.55)/.4,0,1)**2+1e-6;F=C[b].astype(np.float32);k=A_[b]<.9;F[k]=field(C[b],w.astype(np.float32),1.2)[k];q['G']=fit(Grid(b,cell),F);q['dn']=1;return [q]
def cheek2(C,A,cell=2.5):
    """홍조: 투명도까지 가진 촘촘한 그물 한 장"""
    ys,xs=np.nonzero(A>.02);b=(slice(max(0,ys.min()-3),ys.max()+4),slice(max(0,xs.min()-3),xs.max()+4));G=Grid(b,cell,4);P=np.dstack([C[b]*A[b][...,None],A[b]*255]).astype(np.float32);fit(G,P,4);a=G.v[...,3:];a[a<2]=0;c=np.clip(G.v[...,:3]*255/np.maximum(a,2),0,255)
    _,(iy,ix)=nd.distance_transform_edt(a[...,0]<6,return_indices=True);c=np.where(a<6,c[iy,ix],c);G.v=np.dstack([c,a]).astype(np.float32);return [dict(tag=0,i=0,sig=0,clip=None,bz=None,G=G,cov=np.zeros(A.shape,np.float32),own=9e9,soft=1)]
def trace(C,A,lam=0,zone=None,per=1.,tol=.45,minpx=24,sil=False,passes=(12,8),thr=12,rim=False,maxw=3.7,**k):
    C0=C;C=clean(C,A);A=acov(C0,C,A);sh=A.shape;S=strokes.find(C*A[...,None]+SK*(1-A[...,None]),A>.02,rim=rim,maxw=maxw);C9,A9=C,A;C,A,_=strokes.hide(C,A,S);M=A>.5;L=segE(C,M,thr,minpx);L=absorb(C,L,M);L=fuse(C,L,thr);tag={};Z=None;ok=M.astype(np.float32)
    if zone:
        L,tag,Z=zone(L,C,A);ok=(L>0).astype(np.float32)
    # 버린 누끼 조각도 경계 비율을 재는 데는 쓴다
    X,nx=nd.label(M&(L==0));L2=np.where(X>0,X+L.max(),L)
    g=grad(C,.0);F={}
    for i in np.unique(L2):
        if i:
            q=L2==i;s=box(q,8,sh);di=cv2.distanceTransform(np.pad(q[s].astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];F[i]=(s,field(C[s],(np.clip(di-.7,.02,2)**2*q[s]).astype(np.float32),3))
    lay=[]
    for q in layers2(C,A,L,tag,g):
        m=edgem(C,A,(q['mask']|q['mi'])&(L>0),L2,F)
        if q['own']>900: # 색이 다른 작은 혹(누끼 부스러기를 감싼 고리)은 윤곽에서 뺀다
            b_=(m>.4);o_=cv2.morphologyEx(b_.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))>0;lp,np_=nd.label(b_&~o_&nd.binary_dilation(A<.4,iterations=6));fs,ff=F[q['i']]
            for j in range(1,np_+1):
                yy,xx=np.nonzero(lp==j)
                if len(yy)>90 or np.ptp(yy)>13 or np.ptp(xx)>13:continue
                fc=ff[np.clip(yy-fs[0].start,0,ff.shape[0]-1),np.clip(xx-fs[1].start,0,ff.shape[1]-1)];dv=C[yy,xx]-fc
                if np.median(cbs(dv))>34 and np.median(dv@np.array([.3,.59,.11]))>22:m[nd.binary_dilation(lp==j)&~o_]=0
        if q['sig']:m=np.maximum(m,(q['mask']&(L==0)).astype(np.float32))
        q['bz']=contours(sm(m,.45 if q['sig']==0 else 1.2),tol)
        if q['clip'] is not None:q['cbz']=contours(sm(edgem(C,A,q['clip']&(L>0),L2,F),.45),tol) if (q['clip']&(L>0)).any() else []
        if not q['bz'] or (q['clip'] is not None and not q['cbz']):continue
        cov2(q,sh);b=cbox(q,sh)
        if b is None:continue
        q['G']=mkgrid(C,q['mi'],q['mask'],b);q['G'].v0=q['G'].v.copy();lay.append(q)
    st=[]
    for n,q in enumerate(S):
        Q=dict(tag=4 if zone else 0,i=90000+n,sig=0,clip=None,bz=strokes.outline(q),own=9e9);cov2(Q,sh);b=cbox(Q,sh)
        if b is None:continue
        F_=np.zeros(sh+(3,),np.float32);w_=np.zeros(sh,np.float32);xy=np.round(q['p']).astype(int).clip(0,[sh[1]-1,sh[0]-1]);F_[xy[:,1],xy[:,0]]=q['c'];w_[xy[:,1],xy[:,0]]=1;G=Grid(b,16);G.v[:]=G.down(field(F_[b],w_[b],4)).reshape(G.v.shape);G.v0=G.v.copy();Q['G']=G;st.append(Q)
        if zone:ok[Q['cov']>.02]=1
    lay+=st;lay.sort(key=lambda q:(q['tag'],q['i']//90000==1));C,A=C9,np.where(ok>0,A9,A);A1=A*ok;solve2(C,A1,lay)
    for T in passes:
        if refine2(C,A,lay,T,Z,ok):lay.sort(key=lambda q:(q['tag'],q['i']//90000==1));solve2(C,A1,lay,6)
        lay=prune2(C,A1,lay,per);solve2(C,A1,lay,6)
    tl=touch(C*A1[...,None]+SK*(1-A1[...,None]),comp2(lay,sh,SK),A1,Z);
    if zone:
        inn=nd.binary_erosion(A1>.97,iterations=2).astype(np.float32);R_=np.zeros(sh+(3,),np.float32)+SK
        for z_ in sorted(lay+tl,key=lambda q:(q['tag'],q['i']//90000==1)): # 화면과 같은 순서로 쌓아 본다
            b_=z_['G'].s;u_=z_['G'].up();w_=u_[...,3:]/255 if z_.get('fine') else z_['cov'][b_][...,None];R_[b_]=R_[b_]*(1-w_)+u_[...,:3]*w_
        tl+=[dict(z_,i=z_['i']+500,tag=4) for z_ in touch(C*A1[...,None]+SK*(1-A1[...,None]),R_,inn,None,T=TI[0],cell=1.7,big=140)]
    if FORCE[0]:
        for m_,U_,A_f,*tg_ in FORCE[0]:tl+=[dict(z_,i=z_['i']+900,tag=tg_[0] if tg_ and tg_[0] else 4 if zone else 0) for z_ in touch(C9*A9[...,None]+SK*(1-A9[...,None]) if U_ is None else U_,None,A1 if A_f is None else A_f,None,cell=1.6,force=m_)]
    trace.err=err(C,A1,lay)+(len(tl),sum(q['G'].nx*q['G'].ny for q in tl));lay+=tl;lay.sort(key=lambda q:(q['tag'],q['i']//90000==1));return lay,None,L
TI=[20];FORCE=[None]
def touch(U,R,ok,Z=None,T=48,cell=2.,tags=None,big=400,force=None):
    """마지막 손질: 1024 크기에서 아직 티 나는 자리에만 촘촘한 색 그물(가장자리는 부드럽게)을 얹는다"""
    d=U-(R if R is not None else U);e=cbs(np.dstack([sm(d[...,c],2.) for c in range(3)]))*(ok>.35);sh=e.shape;l,n=nd.label(e>T*.55,np.ones((3,3)));o=[]
    if not n and force is None:return o
    mx=nd.maximum(e,l,np.arange(n+1));sz=np.bincount(l.ravel(),np.maximum(0,e-T*.5).ravel(),n+1);keep=(mx>T)&(sz>big);keep[0]=False;m=keep[l]
    if force is not None:m=force&(ok>.3)
    if not m.any():return o
    m=nd.binary_dilation(m,iterations=3);l,n=nd.label(m,np.ones((3,3)));tl=np.arange(sh[0])[:,None]//36*400+np.arange(sh[1])[None]//36;_,l2=np.unique(np.where(m,l.astype(np.int64)*200000+tl,0),return_inverse=True);l=l2.reshape(sh);n=l.max()
    for i in range(1,n+1):
        for t_ in ([0] if Z is None else np.unique(Z[l==i])):
            q=l==i
            if Z is not None:q&=nd.binary_dilation(Z==t_,iterations=1)
            if q.sum()<12:continue
            s=box(q,5,sh);W=np.clip(sm(q[s].astype(np.float32),1.4)*1.25-.12,0,1)*np.clip((ok[s]-.25)/.6,0,1)
            if W.max()<.3:continue
            G=Grid(s,cell,4);P=np.dstack([U[s]*W[...,None],W*255]);G.v[:]=G.down(P)
            for _ in range(2):G.v+=G.down(P-cv2.resize(G.v,(G.w,G.h),interpolation=cv2.INTER_LINEAR).reshape(P.shape))*.6;G.v=np.clip(G.v,0,255)
            a=G.v[...,3:];G.v=np.dstack([np.clip(G.v[...,:3]*255/np.maximum(a,2),0,255)*(a>2),a]).astype(np.float32);o.append(dict(tag=int(t_),i=95000+len(o),sig=0,clip=None,bz=None,G=G,cov=np.zeros(sh,np.float32),own=9e9,soft=1,fine=1))
    return o
def b64(G):
    """마디 색 → 가로 차분 → base64"""
    v=np.clip(np.round(G.v),0,255).astype(np.uint8);d=v.copy();d[:,1:]=v[:,1:]-v[:,:-1];d[1:,0]=v[1:,0]-v[:-1,0];return base64.b64encode(np.moveaxis(d,2,0).tobytes()).decode().rstrip('=')
def data(lay,ox,oy):
    """층 → [길, 번짐, 자름길|0, 색 | {b:[x,y,w,h](반 화소), n:[가로,세로], d:그물, a:1 투명}]"""
    o=[]
    for q in lay:
        G=q['G'];s=G.s;v=G.v
        if G.nx*G.ny==1 and v.shape[2]==3 or (v.shape[2]==3 and np.ptp(v.reshape(-1,3),axis=0).max()<4):c=hx(v.reshape(-1,3).mean(0))[1:]
        else:
            c={'b':[int(round(2*(s[1].start+ox))),int(round(2*(s[0].start+oy))),2*G.w,2*G.h],'n':[G.nx,G.ny],'d':b64(G)}
            if v.shape[2]==4:c['a']=1
            if q.get('fine'):c['p']=1
            if q.get('dn'):c['q']=1 # 휘어도 색이 윤곽을 따라간다
        e=[dpath(q['bz'],ox,oy) if q.get('bz') else '',q['sig'],dpath(q['cbz'],ox,oy) if q['clip'] is not None else 0,c]
        if q.get('op',1)<1:e.append({'o':q['op']})
        o.append(e)
    return o
def soft(C,A,cell=9):
    """번진 홍조: 투명도까지 가진 그물 하나"""
    if not (A>.03).any():return []
    s=box(A>.004,int(cell*1.5),A.shape);G=Grid(s,cell,4);P=np.dstack([C*A[...,None],A*255]).astype(np.float32)[s];G.v[:]=G.down(P)
    for _ in range(12):G.v+=G.down(P-cv2.resize(G.v,(G.w,G.h),interpolation=cv2.INTER_LINEAR))*.9;G.v=np.clip(G.v,0,255)
    a=G.v[...,3:];G.p=G.v.copy();rgb=np.where(a>1.5,G.v[...,:3]*255/np.maximum(a,1),0);w=np.clip(a[...,0]/40,0,1).astype(np.float32)+1e-6;f=field(rgb.astype(np.float32),w,1.5);rgb=np.where(a>24,rgb,f);G.v=np.dstack([np.clip(rgb,0,255),a]).astype(np.float32)
    return [dict(tag=0,i=1,sig=0,clip=None,bz=None,G=G,cov=np.zeros(A.shape,np.float32),own=9e9,soft=1)]
SK=np.array([238,221,203],np.float32)
def csoft(lay,sh):
    o=np.broadcast_to(SK,sh+(3,)).copy()
    for q in lay:
        g=q['G'];s=g.s
        if q.get('soft'):
            v=g.v;pm=np.dstack([v[...,:3]*v[...,3:]/255,v[...,3:]]);u=cv2.resize(pm,(g.w,g.h),interpolation=cv2.INTER_LINEAR);o[s]=o[s]*(1-u[...,3:]/255)+u[...,:3]
        else:w=q['cov'][s][...,None];o[s]=o[s]*(1-w)+g.up()*w
    return o
def softlines(C,A,lay,T=9,rounds=3):
    sh=A.shape;U=C*A[...,None]+SK*(1-A[...,None]);out=[];GR=grad(U,0)
    for rd in range(rounds):
        R=csoft(lay+out,sh);d=U-(R if R is not None else U);e=cbs(np.dstack([sm(d[...,c],.9) for c in range(3)]))*(A>.03);t=T*(1.4 if rd==0 else 1);m=e>t*.45;l,n=nd.label(m);sz=np.bincount(l.ravel(),np.maximum(0,e-t*.8).ravel());big=np.isin(l,[i for i in range(1,n+1) if sz[i]>t*12])
        if not big.any():break
        L=segE(d+128,big,t,minpx=40,sig=1.);k=0
        for i in range(1,L.max()+1):
            q=L==i;n=int(q.sum())
            if n<50 or e[q].max()<t:continue
            s=box(q,16,sh);w=(e[s]*q[s])**2;D=field(d[s],w.astype(np.float32)+1e-6,5);nn=(D*D).sum(-1);nb=nd.binary_dilation(q[s],iterations=5);f=np.where(nn>12,np.clip((d[s]*D).sum(-1)/np.maximum(nn,1),0,1),0)*nb;b=(f>.3)&(f<.7);sg=float(np.median(np.sqrt(nn[b])/np.maximum(GR[s][b],.3)))/2.507 if b.sum()>12 else 1;sg=round(min(7,sg),1) if sg>1.8 else 0;z=np.zeros(sh,np.float32);z[s]=f;bz=contours(sm(z,.6 if sg==0 else 1.2),.5)
            if not bz:continue
            Dm=np.median(D[q[s]],0);Rm=np.median(R[q],0);op=round(float(np.clip(1.7*max(max(v/max(255-r_,20) if v>0 else -v/max(r_,20) for v,r_ in zip(Dm,Rm)),.06),.12,.9)),2);Q=cov2(dict(tag=0,i=900+len(out),sig=sg,clip=None,bz=bz,op=op,own=n,mi=q),sh);b=cbox(Q,sh)
            if b is None:continue
            G=Grid(b,cellof(q[b],n));I=np.zeros(sh+(3,),np.float32);I[:]=np.median(U[q],0);I[s]=np.clip(np.clip(R[s]+D/op,0,255),U[q].min(0)-8,U[q].max(0)+8);G.v[:]=G.down(I[b]).reshape(G.v.shape);Q['G']=G;out.append(Q);k+=1
        if not k:break
        weights(out,sh)
        for q in out:q['dw']=q['G'].down(q['w']**2)
        for _ in range(10):
            R=U-csoft(lay+out,sh)
            for q in out:g=q['G'];g.v=np.clip(g.v+g.down(R[g.s]*q['w'][...,None])/(q['dw']+.02)*.7,0,255)
    e=cbs(np.dstack([sm((U-csoft(lay+out,sh))[...,c],.8) for c in range(3)]))[A>.03];softlines.err=(round(float(e.mean()),2),round(float(np.percentile(e,99)),1));return out

def cheek(C,A,thr=11,dot=None,poly=None):
    """홍조 = 투명도까지 가진 그물(또렷한 빗금·꽃잎은 메우고) + 또렷한 것마다 면 하나"""
    sh=A.shape;U=C*A[...,None]+SK*(1-A[...,None]);M=A>.03;Us=U
    L=segE(U,M,thr,40,1.);L=absorb(U,L,M);L=fuse(U,L,thr);N=np.bincount(L.ravel());N[0]=0
    if poly is not None: # 꽃잎 하나로 이어진 면은 손으로 짚어 준다
        pm=np.zeros(sh,np.uint8);cv2.fillPoly(pm,[np.round(np.asarray(poly)*16).astype(np.int32)],1,cv2.LINE_8,4);L[pm>0]=L.max()+1
    Yg=cv2.GaussianBlur(U@np.array([.1,.6,.3],np.float32),(0,0),.8);bh=cv2.morphologyEx(Yg,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)))-Yg;ln,nl=nd.label((bh>5.5)&M,np.ones((3,3)))
    for i in range(1,nl+1):# 번진 빗금도 한 가닥씩
        q=ln==i;ys,xs=np.nonzero(q)
        ln_=np.hypot(np.ptp(ys),np.ptp(xs))
        if len(ys)<60 or bh[q].max()<9 or ln_<24 or bh[q].max()<15 and ln_**2/len(ys)<7:continue
        if (q&nd.binary_dilation(A<.08,iterations=4)).sum()>.25*len(ys):continue
        o=L[q];top=np.bincount(o).argmax()
        if (L==top).sum()<len(ys)*2.2 and top:continue
        L[q]=L.max()+1
    dq=None
    if dot:yy,xx=np.mgrid[:sh[0],:sh[1]];dq=(np.hypot(xx-dot[0],yy-dot[1])<dot[2])&(cbs(U-SK)>7);L[dq]=L.max()+1;dq=L.max()
    if poly is not None:yy=np.mgrid[:sh[0],:sh[1]][0];ys_=np.nonzero(pm)[0];L[(pm>0)&(yy>ys_.min()+.58*np.ptp(ys_))]=(lambda v:np.bincount(v).argmax())(L[(pm>0)&(yy<ys_.min()+.3*np.ptp(ys_))])
    N=np.bincount(L.ravel());N[0]=0
    # 바탕 = 가장 큰 면과, 그 가장자리로 옅게 번지는 면
    big=int(N.argmax());soft_=np.zeros(L.max()+1,bool);soft_[big]=True;g=grad(U,.8);bv=np.median(U[L==big],0)-SK;outd=nd.binary_dilation(A<.08,iterations=3)
    lm,_=nd.label(M);mb=lm==np.bincount(lm[L==big]).argmax()
    for i in range(1,len(N)):
        if i==big or not N[i]:continue
        q=L==i
        if i==dq:continue
        if not (q&mb).any() and N[i]>60:continue
        rim=q&~nd.binary_erosion(q);
        d_=np.median(U[q],0)-SK;w_=float(d_@bv/max(1,bv@bv))
        if .04<w_<.97 and cbs(d_-w_*bv)<13 and (q&outd).sum()>.1*N[i] and np.median(A[q])<.9 and (nd.binary_dilation(q,iterations=3)&(L==big)).any():soft_[i]=True;continue # 번지는 가장자리 띠
        if np.percentile(g[rim],75)*KS<30 and N[i]>700 and cbs(d_)>30 or N[i]<24 or cbs(np.median(U[q],0)-SK)<9 and np.median(A[q])<.5 and (q&outd).sum()>.1*N[i]:soft_[i]=True
    det=M&~soft_[L];out=[]
    if det.any():
        hole=nd.binary_dilation(det,iterations=4);w=(M&~hole).astype(np.float32)+1e-7;ar=nd.binary_closing(np.pad(M,60),iterations=24)[60:-60,60:-60]&hole
        P=field(np.dstack([C*A[...,None],A*255])[...,:3],w,5);a_=field(np.dstack([A*255]*3),w,5)[...,0]/255
        # 꽃잎·흰 점처럼 홍조 밖으로 나간 곳은 비운다
        dm=cv2.distanceTransform((w<.5).astype(np.uint8),cv2.DIST_L2,5);fa=np.clip(1.25-dm/26,0,1);As=np.where(hole,a_*fa,A).astype(np.float32);Cs=np.where(hole[...,None],P/np.maximum(a_,.01)[...,None],C).clip(0,255).astype(np.float32)
    else:As,Cs=A,C
    lay=soft(Cs,As,5.5 if np.percentile(np.hypot(cv2.Sobel(sm(As,1),cv2.CV_32F,1,0,scale=.125),cv2.Sobel(sm(As,1),cv2.CV_32F,0,1,scale=.125))[(As>.2)&(As<.6)],60)>.045 else 8);F={}
    if det.any():
        L2=np.where(det,L,np.where(M,big,0));B=csoft(lay,sh);ids=[i for i in np.unique(L[det])];F[big]=((slice(0,sh[0]),slice(0,sh[1])),B);F[0]=F[big];L2[L2==0]=big
        for i in ids:
            q=L==i;s=box(q,8,sh);di=cv2.distanceTransform(np.pad(q[s].astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];F[i]=(s,field(U[s],(np.clip(di-.8,.02,2.5)**2*q[s]).astype(np.float32),3))
        ar={i:int(nd.binary_fill_holes(L==i).sum()) for i in ids};ids.sort(key=lambda i:-ar[i])
        for t,i in enumerate(ids):
            q=L==i;lat=np.isin(L,ids[t+1:]);cv_=q|(nd.binary_dilation(q,iterations=3)&lat)|(nd.binary_fill_holes(q)&lat);e=edgem(U,np.ones(sh,np.float32),cv_,L2,F);bz=contours(sm(e,.5),.35)
            if not bz:continue
            am=float(np.median(A[q]))
            if cbs(np.median(U[q],0)-SK)<8 and am<.6:continue
            op=round(float(np.clip(am*1.05,.14,1)),2);op=1 if op>.8 else op;Q=cov2(dict(tag=0,i=900+t,sig=0,clip=None,bz=bz,op=op,own=9e9),sh);b=cbox(Q,sh)
            if b is None:continue
            G=Grid(b,cellof(q[b],int(q.sum())));I=field(U[b],(cv2.distanceTransform(np.pad(q[b].astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1]>1.6).astype(np.float32)*q[b]+q[b]*1e-3+1e-9,3);I=np.clip((I-B[b]*(1-op))/op,0,255) if op<1 else I;I=np.clip(I,U[q].min(0)-3,U[q].max(0)+3);G.v[:]=G.down(I).reshape(G.v.shape);Q['G']=G;out.append(Q)
    out+=softlines(C,A,lay+out,T=13,rounds=1)
    e=cbs(np.dstack([sm((U-csoft(lay+out,sh))[...,c],.8) for c in range(3)]))[A>.03];out+=touch(U,csoft(lay+out,sh),np.clip(A/.1,0,1),T=17);cheek.err=(round(float(e.mean()),2),round(float(np.percentile(e,99)),1));return lay+out
