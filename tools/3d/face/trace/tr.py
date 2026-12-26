"""원본 얼굴 PNG → 매끈한 면(베지어)+그라데이션. 면 나누기 = 물 채우기 뒤 이웃 합치기(면마다 1차식 색), 색 = 겹친 비율로 최소제곱."""
import numpy as np,cv2,heapq,json,sys,os
from PIL import Image
from scipy import ndimage as nd
from skimage.segmentation import watershed
from skimage import measure
SOFT=.75;NS=6;SG=6
O='/mnt/user-data/outputs/facepng/v2/'
def seg(C,M,lam,Mw=None,sig=.8,minpx=14):
    """C 색(H,W,3) float, M 유효. 반환 라벨(0=밖)"""
    H,W=M.shape;G=cv2.GaussianBlur(C,(0,0),sig);g=np.sqrt(sum(cv2.Sobel(G[...,c],cv2.CV_32F,1,0)**2+cv2.Sobel(G[...,c],cv2.CV_32F,0,1)**2 for c in range(3)))
    g=np.round(g/4)*4
    mn=nd.minimum_filter(g,5)==g;mk,_=nd.label(mn&M);L=watershed(g,mk,mask=M)
    n=L.max()+1;yy,xx=np.nonzero(M);l=L[yy,xx];X=np.stack([np.ones(len(xx)),(xx-W/2)/100,(yy-H/2)/100],1);c=C[yy,xx].astype(np.float64)
    if Mw is not None:w=Mw[yy,xx]
    else:w=np.ones(len(xx))
    S=np.zeros((n,3,3));B=np.zeros((n,3,3));Q=np.zeros(n);N=np.zeros(n)
    for i in range(3):
        for j in range(3):
            S[:,i,j]=np.bincount(l,X[:,i]*X[:,j]*w,n);B[:,i,j]=np.bincount(l,X[:,i]*c[:,j]*w,n)
    Q=np.bincount(l,(c**2).sum(1)*w,n);N=np.bincount(l,w,n)
    R=np.diag([1e-6,.3,.3])*1.0
    def sse(S,B,Q,N):
        A=S+R*max(N,1)*.02
        try:p=np.linalg.solve(A,B)
        except Exception:return 1e18
        return max(0,Q-2*(p*B).sum()+(p*(S@p)).sum())
    E=np.array([sse(S[i],B[i],Q[i],N[i]) if N[i] else 0 for i in range(n)])
    adj=[dict() for _ in range(n)]
    for a,b in ((L[:,:-1],L[:,1:]),(L[:-1],L[1:])):
        k=(a!=b)&(a>0)&(b>0);u=np.stack([np.minimum(a[k],b[k]),np.maximum(a[k],b[k])],1)
        if len(u):
            q,ct=np.unique(u,axis=0,return_counts=True)
            for (i,j),t in zip(q,ct):adj[i][j]=adj[i].get(j,0)+t;adj[j][i]=adj[j].get(i,0)+t
    par=list(range(n));ver=[0]*n;H_=[]
    def push(i,j):
        e=sse(S[i]+S[j],B[i]+B[j],Q[i]+Q[j],N[i]+N[j])-E[i]-E[j];t=adj[i][j];heapq.heappush(H_,(e/t,i,j,ver[i],ver[j]))
    for i in range(1,n):
        for j in adj[i]:
            if j>i:push(i,j)
    while H_:
        e,i,j,vi,vj=heapq.heappop(H_)
        if par[i]!=i or par[j]!=j or ver[i]!=vi or ver[j]!=vj:continue
        if e>lam and min(N[i],N[j])>=minpx:continue
        if N[i]<N[j]:i,j=j,i
        S[i]+=S[j];B[i]+=B[j];Q[i]+=Q[j];N[i]+=N[j];E[i]=sse(S[i],B[i],Q[i],N[i]);par[j]=i;ver[i]+=1
        for k,t in adj[j].items():
            if k==i:continue
            adj[k].pop(j,None);adj[i][k]=adj[i].get(k,0)+t;adj[k][i]=adj[i][k]
        adj[i].pop(j,None);adj[j]={}
        for k in adj[i]:push(i,k)
    def f(i):
        while par[i]!=i:i=par[i]
        return i
    m=np.array([f(i) for i in range(n)]);u,inv=np.unique(m[1:],return_inverse=True);mm=np.zeros(n,int);mm[1:]=inv+1
    return mm[L]
# ── 윤곽 → 3차 베지어 (Schneider)
def _bz(P,t):
    t=t[:,None];return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def _fit(p,t0,t1,tol,out,d=0):
    n=len(p)
    if n<3 or np.linalg.norm(p[-1]-p[0])+0<1e-6 and n<4:
        s=np.linalg.norm(p[-1]-p[0])/3;out.append((p[0],p[0]+t0*s,p[-1]+t1*s,p[-1]));return
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];T=l[-1];u=l/T
    for it in range(5):
        b0,b1,b2,b3=(1-u)**3,3*(1-u)**2*u,3*(1-u)*u*u,u**3;A1=t0[None]*b1[:,None];A2=t1[None]*b2[:,None];r=p-(p[0][None]*(b0+b1)[:,None]+p[-1][None]*(b2+b3)[:,None])
        c=np.array([[ (A1*A1).sum(),(A1*A2).sum()],[(A1*A2).sum(),(A2*A2).sum()]]);x=np.array([(A1*r).sum(),(A2*r).sum()]);det=np.linalg.det(c)
        a=np.linalg.solve(c,x) if abs(det)>1e-9 else np.array([T/3,T/3])
        if a[0]<T*.02 or a[1]<T*.02 or a.max()>T*1.5:a=np.array([T/3,T/3])
        P=(p[0],p[0]+t0*a[0],p[-1]+t1*a[1],p[-1]);q=_bz(P,u);e=((q-p)**2).sum(1);k=int(e.argmax())
        if e[k]<tol*tol:out.append(P);return
        if it<4:
            d1=3*((1-u)**2)[:,None]*(P[1]-P[0])+6*((1-u)*u)[:,None]*(P[2]-P[1])+3*(u*u)[:,None]*(P[3]-P[2]);d2=6*(1-u)[:,None]*(P[2]-2*P[1]+P[0])+6*u[:,None]*(P[3]-2*P[2]+P[1])
            nu=((q-p)*d1).sum(1);de=(d1**2).sum(1)+((q-p)*d2).sum(1);u=np.clip(u-np.where(np.abs(de)>1e-9,nu/de,0),0,1);u[0]=0;u[-1]=1;u=np.maximum.accumulate(u)
    k=min(max(k,2),n-3) if n>5 else n//2
    if d>24 or n<5:out.append(P);return
    a,b=max(0,k-8),min(n-1,k+8);v=p[a]-p[b];v=v/(np.linalg.norm(v)+1e-9);_fit(p[:k+1],t0,v,tol,out,d+1);_fit(p[k:],-v,t1,tol,out,d+1)
def tang(p,i,s,k=8):
    j=min(len(p)-1,max(0,i+s*k));v=p[j]-p[i];return v/(np.linalg.norm(v)+1e-9)
def curve(c,tol,cor=None):
    """닫힌 윤곽 c(N,2) → 베지어 목록"""
    n=len(c)
    if n<8:return None
    w=4;a=c-np.roll(c,w,0);b=np.roll(c,-w,0)-c;an=np.degrees(np.abs(np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1))))
    v=9 if n>60 else 5;a2=c-np.roll(c,v,0);b2=np.roll(c,-v,0)-c;an2=np.degrees(np.abs(np.arctan2(a2[:,0]*b2[:,1]-a2[:,1]*b2[:,0],(a2*b2).sum(1))));ks=[i for i in range(n) if an[i]>50 and max(an2[(i+d)%n] for d in(-2,-1,0,1,2))>48 and an[i]>=max(an[(i+d)%n] for d in range(-w,w+1))];K=[]
    for i in ks:
        if not K or i-K[-1]>w:K.append(i)
    if len(K)<1:K=[0];sm=True
    else:sm=False
    def G(p,md='nearest'):# 줄지 않는 고르기(두 번 고른 만큼 되돌린다)
        s=min(SG,len(p)/9)
        if s<.8:return p
        q=nd.gaussian_filter1d(p,s,axis=0,mode=md);return 2*q-nd.gaussian_filter1d(q,s,axis=0,mode=md)
    if sm:c=G(c,'wrap')
    out=[]
    for q,i in enumerate(K):
        j=K[(q+1)%len(K)];
        if j<=i:j+=n
        p=c[np.arange(i,j+1)%n]
        if not sm:e0,e1=p[0].copy(),p[-1].copy();p2=G(p);t=np.minimum(np.arange(len(p)),np.arange(len(p))[::-1]);w=np.clip(t/9,0,1)[:,None];p=p*(1-w)+p2*w;p[0]=e0;p[-1]=e1
        if sm:v=c[3%n]-c[-3];v=v/(np.linalg.norm(v)+1e-9);_fit(p,v,-v,tol,out)
        else:_fit(p,tang(p,0,1),tang(p,len(p)-1,-1),tol,out)
    return out
def dstr(bs,ox,oy):
    f=lambda v:('%.1f'%v).rstrip('0').rstrip('.') if '.' in '%.1f'%v else '%.1f'%v
    s='';cur=None
    for B in bs:
        for b in ([B] if isinstance(B,tuple) else B):
            pass
    return s
def contours(m,tol,minlen=10):
    """m 실수 마스크(0..1) → [베지어목록]"""
    P=np.pad(m,3);o=[]
    for c in measure.find_contours(P,.5):
        if len(c)<minlen or np.abs(c[0]-c[-1]).sum()>1e-6:continue
        c=c[:-1,::-1]-3
        # 고르게 다시 찍기(1px)
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[c,c[:1]],axis=0),axis=1))];n=max(8,int(d[-1]));t=np.linspace(0,d[-1],n,endpoint=False);cc=np.r_[c,c[:1]];c=np.stack([np.interp(t,d,cc[:,0]),np.interp(t,d,cc[:,1])],1)
        b=curve(c,tol)
        if b:o.append(b)
    return o
def raster(bz,shape,sig=0,ss=4):
    H,W=shape;m=np.zeros((H*ss,W*ss),np.uint8);pl=[]
    for b in bz:
        t=np.linspace(0,1,9)[:-1];p=np.concatenate([_bz(q,t) for q in b]);pl.append(np.round((p+.0)*ss*16+(ss/2-.5)*16).astype(np.int32))
    if pl:cv2.fillPoly(m,pl,255,cv2.LINE_8,4)
    a=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return cv2.GaussianBlur(a,(0,0),(sig*sig+SOFT*SOFT)**.5) if sig or SOFT else a
def ridge(C,k=13):
    Y=C@np.array([.3,.59,.11],np.float32);e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k));Y=cv2.GaussianBlur(Y,(0,0),.7);return cv2.morphologyEx(Y,cv2.MORPH_CLOSE,e)-Y,Y-cv2.morphologyEx(Y,cv2.MORPH_OPEN,e)
def snap(C,M,r=2,it=3):
    """경계의 섞인 화소를 가까운 고른 쪽 색으로(면 나누기용)"""
    C=C.copy();H,W=M.shape
    for _ in range(it):
        g=np.zeros((H,W),np.float32)
        for c in range(3):g+=(nd.maximum_filter(C[...,c],3)-nd.minimum_filter(C[...,c],3))
        g=np.where(M,g,1e6);best=g.copy();bi=np.zeros((H,W,2),int);yy,xx=np.mgrid[:H,:W]
        by,bx=yy.copy(),xx.copy()
        for dy in range(-r,r+1):
            for dx in range(-r,r+1):
                if dx*dx+dy*dy>r*r+.5 or(dx==0 and dy==0):continue
                sy=np.clip(yy+dy,0,H-1);sx=np.clip(xx+dx,0,W-1);v=g[sy,sx]+3+2*(dx*dx+dy*dy)**.5
                k=v<best;best[k]=v[k];by[k]=sy[k];bx[k]=sx[k]
        C=C[by,bx]
    return C
def sm(m,s):return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def cbs(c):return (c**2).sum(-1)**.5
def layers(C,A,L,tol=.55,sil=None,tag=None):
    T_=tag or {}
    """라벨 → 그리는 순서의 층 목록. 각 층 {bz, sig, clip, m(보이는 비율용 덮음)}"""
    H,W=A.shape;n=L.max();M=L>0;ids=[i for i in range(1,n+1) if (L==i).any()]
    # 면마다 1차식
    pr={}
    for i in ids:
        y,x=np.nonzero(L==i);X=np.stack([np.ones(len(x)),x/100,y/100],1);pr[i]=np.linalg.solve(X.T@X+np.diag([1e-3,.5,.5])*max(1,len(x)*.002),X.T@C[y,x])
    g=np.zeros((H,W),np.float32)
    for c in range(3):g+=cv2.Sobel(C[...,c],cv2.CV_32F,1,0,scale=.125)**2+cv2.Sobel(C[...,c],cv2.CV_32F,0,1,scale=.125)**2
    g=np.sqrt(g)
    # 이웃 사이 경계의 번짐
    soft={}
    for a,b,oy,ox in ((L[:,:-1],L[:,1:],0,1),(L[:-1],L[1:],1,0)):
        k=(a!=b)&(a>0)&(b>0);y,x=np.nonzero(k);la,lb=a[k],b[k]
        for i,j in np.unique(np.stack([np.minimum(la,lb),np.maximum(la,lb)],1),axis=0):
            q=((la==i)&(lb==j))|((la==j)&(lb==i));yy,xx=y[q],x[q];X=np.stack([np.ones(len(xx)),xx/100,yy/100],1);st=cbs(X@pr[i]-X@pr[j])
            gg=np.maximum(g[yy,xx],g[np.minimum(yy+oy,H-1),np.minimum(xx+ox,W-1)])
            s=np.median(st)/max(np.median(gg),.3)/2.507;v=soft.setdefault((i,j),[0,0,0]);v[0]+=len(xx);v[1]+=len(xx)*min(s,14);v[2]+=len(xx)*np.median(st)
    sf={k:(max(v[1]/v[0],6 if v[2]/v[0]<13 else 3 if v[2]/v[0]<20 else 0),v[2]/v[0],v[0]) for k,v in soft.items()}
    fill={i:nd.binary_fill_holes(L==i) for i in ids};ar={i:int(fill[i].sum()) for i in ids};own={i:int((L==i).sum()) for i in ids}
    order=sorted(ids,key=lambda i:((tag or {}).get(i,0),-ar[i]));rk={i:t for t,i in enumerate(order)};out=[]
    later=M.copy()
    for t,i in enumerate(order):
        mi=L==i;later=later&~mi;# later = 이 뒤에 그릴 면들
        nb=[(k[0] if k[1]==i else k[1],v) for k,v in sf.items() if i in k]
        es=[(j,v) for j,v in nb if rk[j]<t];same=np.isin(L,[j for j in ids if T_.get(j,0)==T_.get(i,0)])
        sw=sum(v[2]*v[1] for j,v in es) or 1;s=sum(v[0]*v[2]*v[1] for j,v in es)/sw if es else 0
        # 부드러운 이웃만 따로
        softn=[j for j,v in es if v[0]>2.2 and T_.get(j,0)==T_.get(i,0)];sig=0
        if softn:
            z=[(v[0],v[2]*v[1]) for j,v in es if j in softn];sig=sum(a*b for a,b in z)/max(1e-6,sum(b for a,b in z))
            hard=sum(v[2] for j,v in es if j not in softn);sig=float(min(12,max(1.6,sig)))
        base=mi|(later&nd.binary_dilation(mi,iterations=3))|(later&same&nd.binary_dilation(mi,iterations=13));base=nd.binary_fill_holes(base)&(mi|later)
        if t==0 or T_.get(order[t-1],0)!=T_.get(i,0):base=base|(later&same)
        clip=None
        if sig:
            sn=np.isin(L,softn);r=int(np.ceil(sig*2.2));ext=nd.binary_dilation(mi,structure=nd.generate_binary_structure(2,1),iterations=r)&~sn&~mi
            cl=mi|later&nd.binary_dilation(mi,iterations=3)|(sn&nd.binary_dilation(mi,iterations=r+1))
            shp=base|ext
            if (nd.binary_dilation(base,iterations=r)&~cl).any():clip=cl
            base=shp
        out.append(dict(tag=(tag or {}).get(i,0),i=i,mask=base,sig=round(sig,1),clip=clip,own=own[i]))
    return out,pr
def build(C,A,L,tol=.55,edge=.9):
    lay,pr=layers(C,A,L,tol);H,W=A.shape;Asm=sm(A,.6)
    for q in lay:
        m=sm(q['mask'],edge)
        # 바깥 윤곽은 원본의 투명도 .5 자리에
        q['bz']=contours(np.minimum(m,1),tol);
        if q['clip'] is not None:q['cbz']=contours(sm(q['clip'],edge),tol)
        q['cov']=raster(q['bz'],(H,W),q['sig'])
        if q['clip'] is not None:q['cov']=q['cov']*raster(q['cbz'],(H,W))
    return [q for q in lay if q['bz']],pr
def solve(C,A,lay,pr,skin=None):
    """겹친 비율로 정지점 색을 한꺼번에 푼다"""
    H,W=A.shape;vis=np.ones((H,W),np.float32)
    for q in reversed(lay):q['w']=q['cov']*vis;vis=vis*(1-q['cov'])
    M=(A>.5);ys,xs=np.nonzero(M);rng=np.random.RandomState(0);
    if len(ys)>90000:s=rng.choice(len(ys),90000,False);ys,xs=ys[s],xs[s]
    cols=[];K=0
    for q in lay:
        w=q['w'];y,x=np.nonzero(w>.3)
        if len(y)<3:y,x=np.nonzero(q['cov']>.3)
        if len(y)<3:y,x=np.array([0,1]),np.array([0,1])
        # 방향 = 1차식 기울기의 주축
        G=pr[q['i']][1:]  # 2x3
        u,sv,vt=np.linalg.svd(G);d=u[:,0];p=x*d[0]+y*d[1];p0,p1=np.percentile(p,[.5,99.5]);rngc=sv[0]*(p1-p0)/100
        ns=1 if (len(y)<40 or p1-p0<4) else 2 if len(y)<260 else 3 if len(y)<1500 else 5
        c=np.array([x.mean(),y.mean()]);pc=c@d;q['g']=(c+d*(p0-pc),c+d*(p1-pc));q['d']=d;q['p']=(p0,p1);q['ns']=ns;q['k']=K;K+=ns
    F=np.zeros((len(ys),K),np.float32)
    for q in lay:
        w=q['w'][ys,xs]
        if q['ns']==1:F[:,q['k']]=w;continue
        t=np.clip((xs*q['d'][0]+ys*q['d'][1]-q['p'][0])/(q['p'][1]-q['p'][0]),0,1)*(q['ns']-1);a=np.minimum(t.astype(int),q['ns']-2);f=t-a;r=np.arange(len(ys));F[r,q['k']+a]+=w*(1-f);F[r,q['k']+a+1]+=w*f
    # 정규화: 1차식 값 쪽으로 약하게
    prior=np.zeros((K,3));reg=np.zeros(K)
    for q in lay:
        P=pr[q['i']]
        for s in range(q['ns']):
            t=s/(q['ns']-1) if q['ns']>1 else .5;pt=q['g'][0]*(1-t)+q['g'][1]*t;prior[q['k']+s]=np.array([1,pt[0]/100,pt[1]/100])@P
    prior=np.clip(prior,0,255);N=F.T@F+np.eye(K)*6;b=F.T@C[ys,xs]+6*prior;c=np.linalg.solve(N,b)
    for _ in range(3):
        bad=(c<0)|(c>255);c=np.clip(c,0,255)
        if not bad.any():break
    for q in lay:q['c']=c[q['k']:q['k']+q['ns']]
    return lay
def comp(lay,shape):
    H,W=shape;out=np.zeros((H,W,3),np.float32);yy,xx=np.mgrid[:H,:W]
    for q in lay:
        if q['ns']==1:v=np.broadcast_to(q['c'][0],(H,W,3))
        else:
            t=np.clip((xx*q['d'][0]+yy*q['d'][1]-q['p'][0])/(q['p'][1]-q['p'][0]),0,1);s=np.linspace(0,1,q['ns']);v=np.stack([np.interp(t,s,q['c'][:,k]) for k in range(3)],-1)
        w=q['cov'][...,None];out=out*(1-w)+v*w
    return out
n1=lambda v:('%.1f'%v).rstrip('0').rstrip('.').replace('-0.','-.').replace('0.','.') if abs(v)<1 and round(v,1) else ('%.1f'%v).rstrip('0').rstrip('.')
def dpath(bz,ox,oy):
    """반 화소 단위 정수(그릴 때 scale .5)"""
    s='';R=lambda v:int(round(v*2))
    for b in bz:
        p0=b[0][0];x,y=R(p0[0]+ox+.5),R(p0[1]+oy+.5);s+='M%d %dc'%(x,y);f=1
        for q in b:
            for p in q[1:]:
                for z in (R(p[0]+ox+.5)-x,R(p[1]+oy+.5)-y):t=str(z);s+=('' if f or t[0]=='-' else ' ')+t;f=0
            x=R(q[3][0]+ox+.5);y=R(q[3][1]+oy+.5)
        s+='z'
    return s
hx=lambda c:'#%02x%02x%02x'%tuple(int(round(v)) for v in np.clip(c,0,255))
def data(lay,ox,oy):
    """층 → [길, 번짐, 자름길|0, 색들, x1,y1,x2,y2]"""
    o=[]
    for q in lay:
        e=[dpath(q['bz'],ox,oy),q['sig'],dpath(q['cbz'],ox,oy) if q['clip'] is not None else 0,''.join(hx(c)[1:] for c in q['c'])]
        if q['ns']>1:e+=[int(round(float(v)*2)) for v in (q['g'][0][0]+ox,q['g'][0][1]+oy,q['g'][1][0]+ox,q['g'][1][1]+oy)]
        if q.get('op',1)<1:e.append({'o':q['op']})
        o.append(e)
    return o
def model(P,yy,xx):return np.stack([np.ones(yy.shape),xx/100,yy/100],-1)@P
def fmask(C,A,L,pr,i,r=4,sc=None):
    """면 i 의 실수 마스크: 경계 화소는 두 면 색 사이의 비율로"""
    H,W=L.shape;q=L==i;ys,xs=np.nonzero(q);y0,y1,x0,x1=max(0,ys.min()-r-1),min(H,ys.max()+r+2),max(0,xs.min()-r-1),min(W,xs.max()+r+2)
    s=(slice(y0,y1),slice(x0,x1));q=q[s];l=L[s];c=C[s];a=A[s];yy,xx=np.mgrid[y0:y1,x0:x1];f=q.astype(np.float32);d_in=cv2.distanceTransform(q.astype(np.uint8),cv2.DIST_L2,5);d_out,(iy,ix)=nd.distance_transform_edt(~q,return_indices=True);_,(oy,ox)=nd.distance_transform_edt(q,return_indices=True)
    bin_=q&(d_in<=2.6);bout=~q&(d_out<=2.6);oth=np.where(q,l[oy,ox],l);mi=model(pr[i],yy,xx);st=[]
    for j in np.unique(oth[bin_|bout]):
        k=(bin_|bout)&(oth==j)
        if j==0:f[k]=np.clip(a[k],0,1);continue
        mj=model(pr[j],yy[k],xx[k]);d=mi[k]-mj;n=(d*d).sum(-1)
        v=((c[k]-mj)*d).sum(-1)/np.maximum(n,1);ok=n>18**2;v=np.where(ok,np.clip(v,0,1),f[k]);f[k]=v;st.append((np.sqrt(n).mean(),k.sum()))
    lab_=l>0
    if sc is not None:# 바깥 테 가까이에서 테 색에 더 가까운 화소는 밑에 깔린 실루엣에 맡긴다
        d=sc-mi;n=(d*d).sum(-1);t=np.clip(((c-mi)*d).sum(-1)/np.maximum(n,1),0,1);de=cv2.distanceTransform((l>0).astype(np.uint8),cv2.DIST_L2,5);k=(de>0)&(de<9)&(n>16**2)&(f>0);E=((de>0)&(de<1.6)).astype(np.float32);w=sm(np.where(k,t,0),7)/np.maximum(sm(E,7),1e-3)*1.05;w=np.maximum(w,.9);f=np.minimum(f,np.where((de>0)&(de<11)&(w>0),np.clip(de-w,0,1),1))
    o=np.zeros((H,W),np.float32);o[s]=f;w=sum(b for _,b in st);return o,(sum(a*b for a,b in st)/w if w else 99)
def build(C,A,L,tol=.85,tag=None,edge=None):
    lay,pr=layers(C,A,L,tol,tag=tag);H,W=A.shape;K=[]
    for q in lay:
        f,step=fmask(C,A,L,pr,q['i'],sc=(edge or {}).get(q['tag']));mi=L==q['i'];ext=q['mask']&~mi
        # 뒤에 그릴 면 밑으로 들어가는 쪽은 넉넉히
        m=np.maximum(f,ext.astype(np.float32));s=.7 if step>40 else 1.3 if step>22 else 2.6
        if mi.any() and C[mi].mean()>205 and (mi&(cv2.dilate((A<.5).astype(np.uint8),np.ones((5,5)))>0)).sum()>25 and mi.sum()>900:s=3.2
        q['bz']=contours(sm(m,s),tol)
        if q['clip'] is not None:q['cbz']=contours(sm(q['clip'],1.),tol)
        if not q['bz']:continue
        q['cov']=raster(q['bz'],(H,W),q['sig'])
        if q['clip'] is not None:q['cov']=q['cov']*raster(q['cbz'],(H,W))
        K.append(q)
    return K,pr
def solve(C,A,lay,pr,reg=8,maxn=110000):
    H,W=A.shape;vis=np.ones((H,W),np.float32)
    for q in reversed(lay):q['w']=q['cov']*vis;vis=vis*(1-q['cov'])
    top=np.zeros((H,W),np.float32)
    for q in lay:top=np.maximum(top,q['w'])
    ys,xs=np.nonzero(A>.6);rng=np.random.RandomState(0)
    if len(ys)>maxn:s=rng.choice(len(ys),maxn,False);ys,xs=ys[s],xs[s]
    pw=np.where(top[ys,xs]>.97,1,.12);K=0
    for q in lay:
        w=q['w'];y,x=np.nonzero(w>.6)
        if len(y)<3:y,x=np.nonzero(w>.2)
        if len(y)<3:y,x=np.nonzero(q['cov']>.2)
        if len(y)<3:y,x=np.array([0,1]),np.array([0,1])
        G=pr[q['i']][1:];u,sv,vt=np.linalg.svd(G);d=u[:,0];p=x*d[0]+y*d[1];p0,p1=np.percentile(p,[1.5,98.5]);dc=sv[0]*(p1-p0)/100
        ns=1 if (len(y)<60 or p1-p0<4 or dc<2.5) else 2 if len(y)<300 else 3 if len(y)<1500 else NS
        c=np.array([x.mean(),y.mean()]);pc=c@d;q.update(g=(c+d*(p0-pc),c+d*(p1-pc)),d=d,p=(p0,p1),ns=ns,k=K);K+=ns
    F=np.zeros((len(ys),K),np.float32);prior=np.zeros((K,3));rg=np.zeros((K,K))
    for q in lay:
        w=q['w'][ys,xs];k=q['k'];P=pr[q['i']]
        for s in range(q['ns']):
            t=s/(q['ns']-1) if q['ns']>1 else .5;pt=q['g'][0]*(1-t)+q['g'][1]*t;prior[k+s]=np.array([1,pt[0]/100,pt[1]/100])@P
        if q['ns']==1:F[:,k]=w;continue
        t=np.clip((xs*q['d'][0]+ys*q['d'][1]-q['p'][0])/(q['p'][1]-q['p'][0]),0,1)*(q['ns']-1);a=np.minimum(t.astype(int),q['ns']-2);f=t-a;r=np.arange(len(ys));F[r,k+a]+=w*(1-f);F[r,k+a+1]+=w*f
        for s in range(1,q['ns']-1):
            v=np.zeros(K);v[k+s-1]=1;v[k+s]=-2;v[k+s+1]=1;rg+=np.outer(v,v)*w.sum()*.01
    prior=np.clip(prior,0,255);Fw=F*pw[:,None];N=Fw.T@F+np.eye(K)*reg+rg;b=Fw.T@C[ys,xs]+reg*prior;c=np.clip(np.linalg.solve(N,b),0,255)
    for q in lay:q['c']=c[q['k']:q['k']+q['ns']]
    return lay
def calm(C,L,sg=4.,st=24):
    n=L.max();H,W=L.shape
    if n<2:return L
    G=C.copy();best=np.zeros((H,W),np.float32);bl=L.copy();mc=np.zeros((n+1,3));av=np.zeros((H,W,3),np.float32)
    r=int(sg*3)
    for i in range(1,n+1):
        q=L==i
        if not q.any():continue
        ys,xs=np.nonzero(q);s=(slice(max(0,ys.min()-r),min(H,ys.max()+r+1)),slice(max(0,xs.min()-r),min(W,xs.max()+r+1)));m=sm(q[s],sg);X=np.stack([np.ones(len(xs)),xs/100,ys/100],1);P=np.linalg.solve(X.T@X+np.diag([1e-3,.5,.5])*max(1,len(xs)*.002),X.T@C[ys,xs]);yy,xx=np.mgrid[s];v=model(P,yy,xx)
        # 자기 면에서 멀어도 원본 색과 가까울 때만 후보
        ok=cbs(v-C[s])<st;k=(m>best[s])&ok&(L[s]>0);best[s][k]=m[k];b=bl[s];b[k]=i
    return bl
def split(L,Z,mn=60,fr=.08):
    """부위 경계를 넘는 면을 가른다. 돌려주는 값: 새 라벨, {라벨:부위}"""
    N=np.zeros_like(L);tag={};k=0
    for i in range(1,L.max()+1):
        q=L==i;n=int(q.sum())
        if not n:continue
        z=Z[q];c=np.bincount(z,minlength=10);o=np.argsort(-c);m=o[0];g=z.copy()
        for t in o[1:]:
            if c[t] and not(c[t]>=mn and c[t]>fr*n):g[z==t]=m
        for t in np.unique(g):
            k+=1;v=np.zeros(n,int);w=g==t;a=N[q];a[w]=k;N[q]=a;tag[k]=int(t)
    return N,tag
def refine(C,A,lay,pr,T=20,minpx=30,lam=7000,tol=.8,Z=None,ok=None):
    """남은 오차에서 선·작은 면을 뽑아 위에 얹는다"""
    H,W=A.shape;DE=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5);GR=np.sqrt(sum(cv2.Sobel(C[...,c],cv2.CV_32F,1,0,scale=.125)**2+cv2.Sobel(C[...,c],cv2.CV_32F,0,1,scale=.125)**2 for c in range(3)));R=comp(lay,(H,W));e=cbs(C-R)*(A>.5);es=sm(e*np.minimum(1,A*1.2)*(cv2.erode((A>.5).astype(np.uint8),np.ones((3,3)))*.75+.25),1.0);es=es*(ok if ok is not None else 1);m=es>T*.38;l,n=nd.label(m,np.ones((3,3)));sz=np.bincount(l.ravel(),np.maximum(0,es.ravel()-T*.8));big=np.isin(l,[i for i in range(1,n+1) if sz[i]>T*minpx*.35]);
    if not big.any():return 0
    L=seg(C,big,lam,minpx=30,sig=.7);tg=None
    if Z is not None:L,tg=split(L,Z,30,.15)
    add=0;base=max(q['i'] for q in lay)+1;yy,xx=np.mgrid[:H,:W]
    for i in range(1,L.max()+1):
        q=L==i;sc=float((es*q).sum())
        if q.sum()<minpx or sc<T*minpx:continue
        y,x=np.nonzero(q);w=es[y,x]**1.5;X=np.stack([np.ones(len(x)),x/100,y/100],1);P=np.linalg.solve(X.T@(X*w[:,None])+np.diag([1e-3,1,1])*w.sum()*.02,X.T@(C[y,x]*w[:,None]))
        nb=nd.binary_dilation(q,iterations=3);ys,xs=np.nonzero(nb);s=(slice(max(0,ys.min()-2),ys.max()+3),slice(max(0,xs.min()-2),xs.max()+3))
        mm=model(P,yy[s],xx[s]);d=mm-R[s];nn=(d*d).sum(-1);f=np.where(nn>100,np.clip(((C[s]-R[s])*d).sum(-1)/np.maximum(nn,1),0,1),0)*nb[s]*np.clip(DE[s]-.7,0,1);z=np.zeros((H,W),np.float32);z[s]=f
        bz=contours(sm(z,.5),tol)
        if not bz:continue
        bd=(f>.3)&(f<.7);sg=float(np.median(np.sqrt(nn[bd])/np.maximum(GR[s][bd],.4)))/2.507 if bd.sum()>12 else 0;sg=round(min(7,sg),1) if sg>2 and q.sum()>160 else 0;cl=None;cbz=None;cov=raster(bz,(H,W),sg)
        if sg:
            zone=nd.binary_dilation(q,iterations=int(3*sg)+2)
            if Z is not None:zone&=Z==(tg or {}).get(i,0)
            zone&=DE>.8
            if (nd.binary_dilation(q,iterations=int(2*sg)+1)&~zone).any():cl=zone;cbz=contours(sm(zone,.8),tol);cov=cov*raster(cbz,(H,W)) if cbz else cov
            if cl is not None and not cbz:continue
        pr[base+i]=P;lay.append(dict(tag=(tg or {}).get(i,0),i=base+i,sig=sg,clip=cl,cbz=cbz,bz=bz,cov=cov,own=int(q.sum())));add+=1
    return add
def prune(C,A,lay,per=2.2):
    """바이트값에 견주어 티가 안 나는 층을 뺀다(뒤에 얹은 것부터)"""
    H,W=A.shape;Am=(A>.5).astype(np.float32);yy,xx=np.mgrid[:H,:W];keep=list(lay)
    def col(q,s):
        if q['ns']==1:return np.broadcast_to(q['c'][0].astype(np.float32),yy[s].shape+(3,))
        t=np.clip((xx[s]*q['d'][0]+yy[s]*q['d'][1]-q['p'][0])/(q['p'][1]-q['p'][0]),0,1);g=np.linspace(0,1,q['ns']);return np.stack([np.interp(t,g,q['c'][:,k]) for k in range(3)],-1).astype(np.float32)
    def cmp(Q,s):
        o=np.zeros(yy[s].shape+(3,),np.float32)
        for q in Q:
            w=q['cov'][s]
            if w.max()<.004:continue
            w=w[...,None];o=o*(1-w)+col(q,s)*w
        return o
    n=0
    for q in sorted([q for q in lay if q.get('own',1e9)<4000],key=lambda q:q['w'].sum()):
        y,x=np.nonzero(q['cov']>.02)
        if len(y)==0:keep=[z for z in keep if z is not q];continue
        s=(slice(y.min(),y.max()+1),slice(x.min(),x.max()+1));a=cmp(keep,s);K=[z for z in keep if z is not q];b=cmp(K,s);m=Am[s][...,None]
        ea=sm((C[s]-a)*m,1.);eb=sm((C[s]-b)*m,1.);gain=float((eb**2).sum()-(ea**2).sum())/3
        if gain<per*1000*len(dpath(q['bz'],0,0))/10:keep=K;n+=1
    return keep
def trace(C,A,lam=3000,passes=(22,17,14),per=1.4,zone=None,tol=.85,minpx=40,sil=False):
    """zone(L,C,A)→(라벨, {라벨:부위}, 부위 그림, 쓸 화소)"""
    M=A>.5;S=snap(C,M,2,2);L=seg(S,M,lam,minpx=minpx,sig=.6);tag=None;Z=None;ok=M.astype(np.float32);L=calm(C,calm(C,L),1.4,60)
    if zone:
        L,tag,Z=zone(L,C,A);ok=(L>0).astype(np.float32)
    edge={};sl=[];lab=L>0
    if sil:# 부위(또는 덩어리)마다 실루엣을 밑에 깐다: 가는 끝·테가 끊기지 않게
        for tg_ in (list(sil) if isinstance(sil,(list,tuple)) else [0]):
            q=np.isin(L,[i for i,t in tag.items() if t==tg_ and (L==i).any() and C[L==i].mean()<105]) if tag else lab
            if q.sum()<50:continue
            q2=q|(nd.binary_dilation(q,iterations=5)&lab) if tg_==1 else q;near=nd.binary_dilation(~lab,iterations=2);m=np.where(nd.binary_dilation(q2,iterations=2)&near,A,q2.astype(np.float32));bz=contours(sm(m,.45),.35,8);de=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5);ed=q&(de<5.5)&(de>1.2)
            if ed.sum()<20:ed=q
            if not bz:continue
            v=C[ed];Y=v@np.array([.3,.59,.11]);c=np.median(v[Y<=np.percentile(Y,45)],0);P=np.zeros((3,3));P[0]=c;edge[tg_]=c;sl.append((tg_,bz,P))
    lay,pr=build(C,A*ok,L,tol,tag,edge)
    for tg_,bz,P in sl:b=max(z['i'] for z in lay)+5000;pr[b]=P;lay.append(dict(tag=tg_-.5,i=b,sig=0,clip=None,bz=bz,cov=raster(bz,A.shape),own=9e9))
    lay.sort(key=lambda q:q['tag'])
    solve(C,A*ok,lay,pr)
    for T in passes:
        a=refine(C,A,lay,pr,T,Z=Z,ok=ok,tol=min(.8,tol))
        if a:
            lay.sort(key=lambda q:q['tag']);solve(C,A*ok,lay,pr)
        lay=prune(C,A*ok,lay,per);solve(C,A*ok,lay,pr)
    return lay,pr,L
def soft(C,A):
    """번짐 폭은 원본과 가장 가까운 것으로 고른다"""
    sk=np.array([238,221,203],np.float32);U=C*A[...,None]+sk*(1-A[...,None]);b=(1e18,None)
    for sg in (2.5,4,6,8.5,12):
        l=soft1(C,A,sg)
        if not l:continue
        cv=1-np.prod([1-q['cov'] for q in l],0);e=float((sm(cbs(comp(l,A.shape)+sk*(1-cv)[...,None]-U),1.2)**2).sum())
        if e<b[0]:b=(e,l)
    return b[1] or []
def soft1(C,A,sig=9,lv=(.04,.10,.17,.25,.34,.43,.53,.63,.74,.86)):
    """물감처럼 번진 홍조: 투명도 층을 겹친다"""
    mx=np.percentile(A[A>.03],99) if (A>.03).any() else 0;G=sm(A,2 if sig<6 else 3);lay=[];pr={};cur=0;H,W=A.shape;k=0
    for a,b in zip(lv,lv[1:]+(1.0,)):
        if a>=mx:break
        t=min(b,mx)*.5+a*.5;o=1-(1-t)/(1-cur) if t>cur else 0
        if o<.02:continue
        bz=contours(sm((G>a).astype(np.float32),2),1.6,40)
        if not bz:continue
        k+=1;cur=t;cov=raster(bz,(H,W),sig if a>.1 else sig*1.2)*o;q=dict(tag=0,i=k,sig=float(sig),clip=None,bz=bz,cov=cov,own=9e9,op=round(o,3));lay.append(q);w=(G>a)&(A>.05);w2=w&(A>min(.3,mx*.5));c=np.median(C[w2 if w2.any() else w],0);P=np.zeros((3,3));P[0]=c;pr[k]=P
    if not lay:return []
    vis=np.ones((H,W),np.float32)
    for q in reversed(lay):q['w']=q['cov']*vis;vis=vis*(1-q['cov'])
    # 색이 변하는 방향으로 정지점 넷, 층마다 최소제곱
    ys,xs=np.nonzero(A>.12);w=A[ys,xs];X=np.stack([np.ones(len(xs)),xs/100,ys/100],1);B=np.linalg.solve(X.T@(X*w[:,None])+np.eye(3)*1e-3,X.T@(C[ys,xs]*w[:,None]));u,sv,vt=np.linalg.svd(B[1:]);d=u[:,0];p=xs*d[0]+ys*d[1];p0,p1=np.percentile(p,[2,98]);c0=np.array([xs.mean(),ys.mean()]);pc=c0@d;g=(c0+d*(p0-pc),c0+d*(p1-pc));S=4;K=len(lay)*S
    yy,xx=np.mgrid[:H,:W];t=np.clip((xx*d[0]+yy*d[1]-p0)/max(1,p1-p0),0,1).ravel()*(S-1);a=np.minimum(t.astype(int),S-2);f=t-a;M=(A>.02).ravel();r=np.arange(M.sum());F=np.zeros((M.sum(),K),np.float32);a=a[M];f=f[M]
    for n,q in enumerate(lay):wq=q['w'].ravel()[M];F[r,n*S+a]+=wq*(1-f);F[r,n*S+a+1]+=wq*f
    med=np.median(C[(A>min(.3,mx*.5))],0);pri=np.zeros((K,3))
    for n in range(len(lay)):
        for z in range(S):
            q=(np.abs(t.reshape(H,W)-z)<.6)&(A>min(.3,mx*.5));pri[n*S+z]=np.median(C[q],0) if q.sum()>40 else med
    rg=np.diag(200+.12*(F*F).sum(0));c=np.clip(np.linalg.solve(F.T@F+rg,F.T@((C*A[...,None]).reshape(-1,3)[M])+rg@pri),0,255)
    for n,q in enumerate(lay):q.update(c=c[n*S:n*S+S],ns=S,g=g,d=d,p=(p0,p1))
    return lay
def morph(q):
    from skimage.morphology import skeletonize
    return int(skeletonize(q).sum())
def softlines(C,A,lay,T=7,rounds=2):
    """홍조 위의 빗금·잎·그늘: 살색 위에 얹은 그림으로 견주어 남은 차이를 반투명 면으로 얹는다"""
    H,W=A.shape;sk=np.array([238,221,203],np.float32);U=C*A[...,None]+sk*(1-A[...,None]);out=[];yy,xx=np.mgrid[:H,:W];GR=np.sqrt(sum(cv2.Sobel(U[...,c],cv2.CV_32F,1,0,scale=.125)**2+cv2.Sobel(U[...,c],cv2.CV_32F,0,1,scale=.125)**2 for c in range(3)))
    for rd in range(rounds):
        L_=lay+out;cv=1-np.prod([1-q['cov'] for q in L_],0) if L_ else np.zeros((H,W),np.float32);R=(comp(L_,(H,W)) if L_ else 0)+sk*(1-cv)[...,None];d=np.stack([sm(U[...,k]-R[...,k],1.2) for k in range(3)],-1);e=cbs(d);big=(e>T)&(A>.06);l,n=nd.label(big);sz=np.bincount(l.ravel(),np.maximum(0,e-T*.8).ravel());big=np.isin(l,[i for i in range(1,n+1) if sz[i]>260])
        if not big.any():break
        L=seg(d*2+128,big,2600,minpx=110,sig=1.2);k=0
        for i in range(1,L.max()+1):
            q=L==i
            if q.sum()<110 or e[q].max()<T*1.7:continue
            w=e[q]**2;c=(U[q]*w[:,None]).sum(0)/w.sum();r=(R[q]*w[:,None]).sum(0)/w.sum();op=.8 if e[q].max()>34 else .6;ink=np.clip(r+(c-r)*1.08/op,0,255);v=ink*op+R*(1-op)-R;nn=(v*v).sum(-1);f=np.where(nn>20,np.clip(((U-R)*v).sum(-1)/np.maximum(nn,1),0,1),0)*nd.binary_dilation(q,iterations=4);f=np.maximum(f,q*.51)
            bz=contours(sm(f,1.),.7)
            if not bz:continue
            bd=(sm(f,1.)>.35)&(sm(f,1.)<.65);sg=float(np.median(np.sqrt(nn[bd])/np.maximum(GR[bd],.35)))/2.507 if bd.sum()>12 else 1;sg=round(float(np.clip(sg,0,8)),1);sg=0 if sg<1.4 else sg;pk=float(np.clip(((d[q]*v[q]).sum()/max(1,(v[q]**2).sum())),.3,1.15))
            out.append(dict(tag=0,i=900+len(out),sig=sg,clip=None,bz=bz,op=round(min(.95,op*pk),2),c=ink[None],ns=1,g=None,cov=raster(bz,(H,W),sg)*min(.95,op*pk)));k+=1
        if not k:break
    return out
