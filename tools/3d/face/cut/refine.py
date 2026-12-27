"""눈 다듬기 2차(2026-12-27 사용자가 짚은 흠): 겹(retouch.layers)을 받아 흰자 모양·음영, 눈동자 윤곽·테두리·빛점, 속눈썹 앞꼬리, 쌍꺼풀 줄을 고르게 한다.
   그림은 원본에서 오린 겹을 그대로 쓰고, 생성 그림의 얼룩·갈라짐·각진 윤곽만 없앤다. X0,Y0은 자른 자리"""
import cv2,numpy as np
Y0,Y1,X0,X1=200,1200,120,1960
YY,XX=np.mgrid[Y0:Y1,X0:X1].astype(np.float32);LU=np.array((.3,.59,.11),np.float32);H_,W_=YY.shape
el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));g1=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
u8=lambda a:a.astype(np.uint8);dil=lambda m,r:cv2.dilate(u8(m),el(r))>0;ero=lambda m,r:cv2.erode(u8(m),el(r))>0
comp=lambda m:cv2.connectedComponentsWithStats(u8(m),connectivity=8)
def aa(d,s=1.1):return np.clip(d/s+.5,0,1)                     # 거리(안쪽 +) → 부드러운 가장자리
def smooth(m,s):return np.clip((g1(m,s)-.5)*s*1.9+.5,0,1)
def fill(c,w,s):
    """w가 1인 곳의 색을 나머지로 번지게"""
    w=w.astype(np.float32);q=cv2.resize(c*w[...,None],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);v=cv2.resize(w,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);o=np.zeros_like(c);left=np.ones(w.shape,np.float32)
    for S in(s,s*3,s*9):
        G=g1(v,S/4);C=g1(q,S/4)/np.maximum(G,1e-5)[...,None];a=np.clip(cv2.resize(G,(W_,H_))/.03,0,1)*left;o+=cv2.resize(C,(W_,H_))*a[...,None];left-=a
    m=c[w>.5];return o+(m.mean(0) if len(m) else np.zeros(3))*left[...,None]
PATK={'M18','F15','F23','F36','F27'};KEEPIN=set();NORING={'M01','M02','M04','M30'}
def shape(im,e,lid=None):
    """눈동자 윤곽: 가운데에서 잰 반지름을 고르게. (자리, 0~1 아닌 거리)"""
    cx,cy=(e[0]+e[2])/2,(e[1]+e[3])/2;a,b=(e[2]-e[0])/2,(e[3]-e[1])/2;T=np.arange(720)*np.pi/360;R=np.arange(0,1.25,.004);v=cv2.remap(im.astype(np.float32),(cx-X0+np.outer(np.cos(T),R*a)).astype(np.float32),(cy-Y0+np.outer(np.sin(T),R*b)).astype(np.float32),1)>.5
    r=np.array([R[np.nonzero(q)[0].max()] if q.any() else 1. for q in v]);up=np.sin(T)<.35;hid=up&(r<.93)
    if lid is not None and (lid>0).any():px=cx-X0+np.cos(T)*r*a;py=cy-Y0+np.sin(T)*r*b;ly=lid[0][np.clip(px,0,W_-1).astype(int)]-Y0;hid=py<ly+20
    hid=cv2.dilate(u8(np.tile(hid,3))[None],np.ones((1,9)))[0][720:1440]>0;r=np.where(hid,np.nan,r);k=np.nonzero(~np.isnan(r))[0];r=np.interp(np.arange(720),np.r_[k-720,k,k+720],np.tile(r[k],3));u=cv2.distanceTransform(u8(np.tile(hid,3))[None].repeat(3,0),cv2.DIST_L2,3)[1][720:1440];u=np.clip(u/110,0,1);u=u*u*(3-2*u);r=np.where(hid,r+np.maximum(1.0-r,0)*u,r)
    F=np.fft.rfft(r);F[5:]=0;lo=np.fft.irfft(F,720)
    if np.abs(lo-r).max()<.045:q=lo
    else:w=np.r_[r[-60:],r,r[:60]];q=cv2.GaussianBlur(w[None].astype(np.float32),(0,0),13)[0][60:-60]
    X=(XX-cx)/a;Y=(YY-cy)/b;h=np.hypot(X,Y);an=(np.degrees(np.arctan2(Y,X))*2)%720;rr=np.interp(an,np.arange(721),np.r_[q,q[:1]]).astype(np.float32);return (rr-h)*np.hypot(XX-cx,YY-cy)/np.maximum(h,1e-3)   # 안쪽 +, 대략 px
def ellipse(m):
    """덩어리 → 넓이가 같은 타원 (cx,cy,긴,짧은,각)"""
    y,x=np.nonzero(m);cx,cy=x.mean(),y.mean();C=np.cov(np.vstack([x,y]));w,v=np.linalg.eigh(C);a,b=np.sqrt(np.maximum(w[::-1],1));s=np.sqrt(len(x)/(np.pi*a*b));a,b=a*s,b*s;q=np.sqrt(a*b)
    if a/b>1.75:a,b=q*1.32,q/1.32
    return cx+X0,cy+Y0,a,b,np.arctan2(v[1,1],v[0,1])
def oval(cx,cy,a,b,t):
    c,s=np.cos(t),np.sin(t);x=(XX-cx)*c+(YY-cy)*s;y=-(XX-cx)*s+(YY-cy)*c;h=np.hypot(x/a,y/b);return aa((1-h)*min(a,b),1.6)
def iris(D,k,e,opt):
    f=D['f'].astype(np.float32);vis=D['iris'];d=shape(vis,e,D['lid']) if not (opt.get('ell') or opt.get('rd')) else shape(((XX-(e[0]+e[2])/2)/((e[2]-e[0])/2))**2+((YY-(e[1]+e[3])/2)/((e[3]-e[1])/2))**2<1,e);full=d>0;L=f@LU;sat=f.max(2)-f.min(2);W=e[2]-e[0]
    in_=ero(vis,3)&full;pat=k in PATK
    hi=in_&(L>(opt.get('hL',196) if not pat else 225))&(sat<(74 if not pat else 40));hi=cv2.morphologyEx(u8(hi),cv2.MORPH_CLOSE,el(5))>0
    if k in KEEPIN:hi&=~(np.hypot((XX-(e[0]+e[2])/2)/W,(YY-(e[1]+e[3])/2)/W)<opt.get('star',.26))
    n,l,st,ce=comp(hi);S=[]
    for q in range(1,n):
        if st[q,4]>W*W*.0011:
            m=l==q;mm=ero(cv2.morphologyEx(u8(m),cv2.MORPH_CLOSE,el(9))>0,0);S.append((st[q,4],ellipse(mm),float(np.percentile(f[m].min(1),60)),float(ce[q][1])+Y0))
    S.sort(key=lambda t:-t[0]*(2.2 if t[3]<(e[1]+e[3])/2 else 1));S=[(q[0],q[1]) for i,q in enumerate(S) if i==0 or (q[2]>opt.get('wh',222) and q[0]<S[0][0]*.45)][:opt.get('nh',3)]
    if pat:S=[]
    # 바탕색: 테두리·빛점·작은 얼룩을 빼고 번지게
    c=f.copy()
    if not pat:
        rg=opt.get('rg',11);cl=vis&(d>rg)&ero(vis,4)&~dil(hi,10)
        if k not in KEEPIN:
            q=u8(np.clip(fill(f,cl,6),0,255));x,y,w,h=[int(v) for v in(e[0]-X0,e[1]-Y0,W,e[3]-e[1])];s=q[max(0,y):y+h,x:x+w];sm=cv2.resize(cv2.medianBlur(cv2.resize(s,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),41),(s.shape[1],s.shape[0]));df=np.zeros((H_,W_),bool);df[max(0,y):y+h,x:x+w]=np.abs(s.astype(np.float32)@LU-sm.astype(np.float32)@LU)>opt.get('sp',13)
            df=cv2.morphologyEx(u8(df),cv2.MORPH_OPEN,el(1))>0;n,l,st,_=comp(df&vis)
            for q in range(1,n):
                if st[q,4]<W*W*opt.get('sa',.006):cl&=~dil(l==q,6)
        for (a0,b0,a1,b1) in opt.get('wipe',()):cl&=~((((XX-(a0+a1)/2)/((a1-a0)/2))**2+((YY-(b0+b1)/2)/((b1-b0)/2))**2)<1)
        c=fill(f,cl,5);keep=smooth(cl,2)[...,None];c=f*keep+c*(1-keep)
        # 색은 밝기 차례에 맞춘 한 줄로(초록·보라 얼룩 없음)
        if k not in KEEPIN:
            lum=c@LU;v=lum[vis];o=np.argsort(v);cc=c[vis][o];T=np.array([np.median(q,0) for q in np.array_split(cc,20)],np.float32);T=cv2.GaussianBlur(T,(1,7),1.6);tl=np.maximum.accumulate(T@LU+np.arange(20)*1e-2);c=np.stack([np.interp(lum,tl,T[:,i]) for i in range(3)],2).astype(np.float32)
            c=g1(c,1.6)
        for P in opt.get('spots',()):S.append((0,P))
        if opt.get('raw'):return c,d,full
        if opt.get('dn'):       # 뭉개진 무늬는 다른 원본의 깨끗한 무늬로(밝기 폭은 제 것)
            dn=np.load('donor.npz')[opt['dn']].astype(np.float32);n=dn.shape[0];gx=((XX-(e[0]+e[2])/2)/W/1.1+.5)*n;gy=((YY-(e[1]+e[3])/2)/(e[3]-e[1])/1.1+.5)*n;src=cv2.remap(dn,gx.astype(np.float32),gy.astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
            q=c[vis];ql=np.sort(q@LU);z=np.sort((src[vis])@LU);lo=q[(q@LU)<=np.percentile(ql,20)].mean(0);up=q[(q@LU)>=np.percentile(ql,88)].mean(0);t=np.clip((src@LU-z[int(len(z)*.12)])/max(6,z[int(len(z)*.93)]-z[int(len(z)*.12)]),-.15,1.15)[...,None];up=np.maximum(up,lo+42);c=(lo+(up-lo)*t).astype(np.float32)
        if opt.get('sym'):      # 눈동자 무늬를 한쪽 절반으로 맞춘다
            cx_=(e[0]+e[2])/2;w=np.clip((XX-cx_)/12*(1 if opt['sym']=='L' else -1)+.5,0,1)[...,None];c=c*(1-w)+cv2.remap(c.astype(np.float32),(2*cx_-XX-X0),(YY-Y0),1,borderMode=cv2.BORDER_REPLICATE)*w
        if k=='F34':c=flower(c,e)
        if k=='F39':w_=e[2]-e[0];x=np.abs(XX-(e[0]+e[2])/2)/(w_*.16);y=np.abs(YY-(e[1]+e[3])/2)/(w_*.21);v=aa((1-(x**.62+y**.62)**(1/.62))*w_*.1,1.5)[...,None];c=c*(1-v)+np.array((255,248,214),np.float32)*v
        if k not in NORING:
            ed=vis&(d<9)&(d>1);v=L[ed];dk=f[ed][v<=np.percentile(v,35)].mean(0) if ed.sum()>50 else np.array((40,24,20.));dk=np.minimum(dk,(74,50,44));w0=opt.get('rw',9.5);a=aa(w0-d,2.4)[...,None];soft=(np.clip(1-(d-w0)/16,0,1)**2*.35)[...,None]*(d>w0)[...,None];c=c*(1-soft)+dk*soft;c=c*(1-a)+dk*a
        if 'S' in opt:S=[(0,q) for q in opt['S']]
        D['S']=[]
        for _,(x,y,a,b,t) in S:
            # 테두리·눈꺼풀에 물리지 않게 안쪽으로
            for _i in range(24):
                th=np.linspace(0,2*np.pi,24);px=x+a*np.cos(th)*np.cos(t)-b*np.sin(th)*np.sin(t);py=y+a*np.cos(th)*np.sin(t)+b*np.sin(th)*np.cos(t);dd=d[np.clip((py-Y0).astype(int),0,H_-1),np.clip((px-X0).astype(int),0,W_-1)]
                i=dd.argmin()
                if dd[i]>=opt.get('hm',12):break
                x-=np.cos(np.arctan2(py[i]-y,px[i]-x))*2;y-=np.sin(np.arctan2(py[i]-y,px[i]-x))*2
            if (D['lid']>0).any():       # 눈꺼풀에 잘리지 않게
                h=np.hypot(a*np.sin(t),b*np.cos(t));ly=max(float(D['lid'][0][int(np.clip(x+q-X0,0,W_-1))]) for q in(-a*.6,0,a*.6));y=max(y,min(ly+h+5,(e[1]+e[3])/2+(e[3]-e[1])*.3))
            D['S'].append((x,y,a,b,t));m=oval(x,y,a,b,t)[...,None];c=c*(1-m)+np.array((255,253,250),np.float32)*m
    return c,d,full
def flower(c,e):
    w=e[2]-e[0];cx,cy=(e[0]+e[2])/2,(e[1]+e[3])/2+10;R0=w*.138;m=np.zeros((H_,W_),np.float32)
    for i in range(5):t=np.pi*2*i/5-np.pi/2;m=np.maximum(m,oval(cx+np.cos(t)*R0,cy+np.sin(t)*R0,R0*.86,R0*.74,t))
    m=np.maximum(m,oval(cx,cy,R0*.6,R0*.6,0));sh=np.clip(g1(m,7)-m,0,1)[...,None]*.45;c=c*(1-sh);v=oval(cx,cy,R0*.4,R0*.4,0)[...,None];C=np.array((244,248,160),np.float32)*(1-v)+np.array((196,204,96),np.float32)*v;return c*(1-m[...,None])+C*m[...,None]
def crease(D,k,opt):
    """쌍꺼풀 줄: 가운데 줄을 매끈한 곡선 하나로, 양 끝은 가늘게"""
    cr=D['cr'];o=np.zeros_like(cr);n,l,st,_=comp(dil(cr>.25,4))
    if n<2:return o
    q=1+np.argmax(st[1:,2]);m=(l==q)*cr;w=m.sum(0);xs=np.nonzero(w>.6)[0]
    if len(xs)<40:return o
    yc=(m*np.arange(H_)[:,None]).sum(0)[xs]/w[xs];c=np.polyfit(xs,yc,3,w=np.sqrt(w[xs]));r=np.abs(np.polyval(c,xs)-yc);g=r<max(3,np.median(r)*3);c=np.polyfit(xs[g],yc[g],3,w=np.sqrt(w[xs][g]));t=float(np.clip(np.percentile(w[xs],70),6,11));x0,x1=xs.min(),xs.max();X=np.arange(W_,dtype=np.float32);u=np.clip((X-x0)/(x1-x0),0,1);th=t*np.sin(np.pi*u)**.55
    y=np.polyval(c,np.clip(X,x0,x1));dy=np.polyval(np.polyder(c),np.clip(X,x0,x1));dist=np.abs(YY-Y0-y[None])/np.sqrt(1+dy[None]**2);return (aa(th[None]/2-dist,1.3)*((X>=x0)&(X<=x1))[None]*(th[None]>.4)).astype(np.float32)
def bez(P,n=60):
    t=np.linspace(0,1,n)[:,None];P=[np.asarray(p,float) for p in P];return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def poly(pts):
    m=np.zeros((H_,W_),np.uint8);cv2.fillPoly(m,[np.round((np.asarray(pts)-(X0,Y0))*16).astype(np.int32)],255,cv2.LINE_AA,4);return m.astype(np.float32)/255
def tip(ai,e,k,opt):
    """속눈썹 앞꼬리(코 쪽): 갈라지거나 이 빠진 끝을 한 번에 빠지는 끝으로"""
    if opt.get('tip')==0:return ai,None
    M=ai>.5;n,l,st,_=comp(M);cx=(e[0]+e[2])/2;cy=(e[1]+e[3])/2;col=int(cx-X0);r=np.nonzero(M[:int(cy-Y0)+20,col])[0]
    if not len(r):return ai,None
    m=l==l[r[0],col];x0=int(opt.get('x0',e[2]-(e[2]-e[0])*.10)-X0)
    def run(x):
        y=np.nonzero(m[:,x])[0];a=y[0];b=y[np.nonzero(np.diff(y)>1)[0][0]] if (np.diff(y)>1).any() else y[-1];return a,b
    xs=np.arange(x0-34,x0+1);A=np.array([run(x) for x in xs],float);pt,pb=np.polyfit(xs,A[:,0],1),np.polyfit(xs,A[:,1],1);a=np.array((x0,np.polyval(pt,x0)));b=np.array((x0,np.polyval(pb,x0)))
    R=m.copy();R[:,:x0]=0;n,l,_,_=comp(R);R=l==l[int(A[-1].mean()),x0];yy,xx=np.nonzero(R)
    if not len(yy):return ai,None
    if 'T' in opt:t=np.array(opt['T'],float)-(X0,Y0)
    else:
        s=xx+.55*yy;i=s.argmax();t=np.array((xx[i],yy[i]),float)
    ta=np.array((1,pt[0]));ta/=np.hypot(*ta);tb=np.array((1,pb[0]));tb/=np.hypot(*tb)
    def side(p,tg,turn):
        v=t-p;n=np.hypot(*v);q=np.arctan2(v[1],v[0])+turn;return bez([p,p+tg*n*.42,t-np.array((np.cos(q),np.sin(q)))*n*.34,t])
    up=side(a,ta,opt.get('ua',.32));lo=side(b,tb,opt.get('la',.16));S=poly(np.vstack([up,lo[::-1]])+(X0,Y0))
    o=ai.copy();o[dil(R,3)&(np.arange(W_)[None]>x0)]=0;return np.maximum(o,S),t
def stroke(a,b,c,w):
    """세 점을 지나는 끝이 가는 줄"""
    a,b,c=[np.array(v,float) for v in(a,b,c)];q=2*b-(a+c)/2;t=np.linspace(0,1,80)[:,None];p=(1-t)**2*a+2*(1-t)*t*q+t*t*c;d=np.gradient(p,axis=0);n=np.stack([-d[:,1],d[:,0]],1);n/=np.hypot(*n.T)[:,None];h=w/2*np.sin(np.pi*t)**.6;return poly(np.vstack([p+n*h,(p-n*h)[::-1]]))
def contour(ai,s=6.5):
    """굵은 곳의 윤곽을 고른다(가는 끝은 그대로)"""
    b=ai>.5;c=cv2.morphologyEx(u8(b),cv2.MORPH_CLOSE,el(6));k=dil(cv2.morphologyEx(c,cv2.MORPH_OPEN,el(8)),5);n,l,st,_=comp(b&~(cv2.morphologyEx(u8(b),cv2.MORPH_OPEN,el(8))>0));z=np.isin(l,[q for q in range(1,n) if st[q,4]>30]);k&=~dil(z,13);s1=smooth(c,s);s2=np.maximum(smooth(b,1.6),0);w=g1(k,4);return s2*(1-w)+s1*w
def whit(y,w,lam,o=3):
    """벌점 평활(o차 차분). w=0인 곳은 양옆에서 이어지고, 튀는 곳은 덜 따른다"""
    from scipy.sparse import eye,csc_matrix,diags;from scipy.sparse.linalg import spsolve
    n=len(y);D2=eye(n,format='csc')
    for _ in range(o):D2=D2[1:]-D2[:-1]
    W=w.astype(float).copy()
    for _ in range(6):z=spsolve(csc_matrix(diags(W+1e-7)+lam*D2.T@D2),(W+1e-7)*y);d=np.abs(y-z);W=w*np.where(d>1.2,(1.2/np.maximum(d,1e-6))**1.5,1)
    return z
def pfit(y,w,g):
    x=np.linspace(-1,1,len(y));w=w.copy();w[:14]=np.maximum(w[:14],1)*4;w[-14:]*=4
    for _ in range(4):c=np.polyfit(x,y,g,w=np.sqrt(w)+1e-6);d=np.abs(np.polyval(c,x)-y);w=w*np.where(d>6,.5,1)
    return np.polyval(c,x)
def ease(z,y,a,b):
    """양 끝 a·b칸은 제 줄로 부드럽게 돌아간다"""
    i=np.arange(len(y));u=np.clip(i/max(a,1),0,1)*np.clip((len(y)-1-i)/max(b,1),0,1);u=u*u*(3-2*u);return z*u+y*(1-u)
def edges(ai,e,opt,T):
    """윗속눈썹의 아랫선·윗선을 끊김 없는 한 곡선으로. 눈동자에 가려 있던 턱·이 빠진 자국이 시선이 움직이면 드러난다"""
    M=ai>.5;cx=int((e[0]+e[2])/2-X0);r=np.nonzero(M[:int((e[1]+e[3])/2-Y0)+10,cx])[0]
    if not len(r):return ai,None
    n,l,st,_=comp(M);m=l==l[r[0],cx];xe=int(T[0]) if T is not None else int(np.nonzero(m.any(0))[0].max())
    def run(x):
        y=np.nonzero(m[:,x])[0]
        if not len(y):return None
        j=np.nonzero(np.diff(y)>1)[0];b=y[j[0]] if len(j) else y[-1];a=y[0]
        f=lambda p,q:(ai[p,x]-.5)/max(ai[p,x]-ai[q,x],1e-3);return a-f(a,max(a-1,0)),b+f(b,min(b+1,H_-1))
    A={cx:run(cx)};x=cx;bad=set()
    while x>0:
        q=run(x-1);c_=1
        if q is None or abs(q[1]-A[x][1])>7 or q[1]-q[0]>150:
            if not opt.get('jp'):break
            for c_ in range(6,26):      # 이 빠진 자국이면 건너뛴다
                q=run(x-c_)
                if q is not None and abs(q[1]-A[x][1])<max(8,c_*.75) and q[1]-q[0]<150:break
            else:break
            for i in range(1,c_):f=i/c_;A[x-i]=(run(x-i)[0],A[x][1]*(1-f)+q[1]*f);bad.add(x-i)
        x-=c_;A[x]=q
    xl=x;x=cx
    while x<xe-1:
        q=run(x+1)
        if q is None or abs(q[1]-A[x][1])>9:break
        x+=1;A[x]=q
    xr=x;xs=np.arange(xl,xr+1);B=np.array([A[i] for i in xs],float);o=ai.copy();L=opt.get('lam',3e9)
    # 아랫선
    w=np.ones(len(xs));E0,E1=e[0]-X0,e[2]-X0
    for c_,a_,b_ in((E0,opt.get('gl',66 if opt.get('st') else 46),opt.get('gr',60 if opt.get('st') else 40)),(E1,22,12)):w[(xs>c_-a_)&(xs<c_+b_)]=0
    for a_,b_ in opt.get('skip',()):w[(xs>a_-X0)&(xs<b_-X0)]=0
    k0=int(np.argmax(np.abs(np.gradient(B[:,1]))<.75)) if (np.abs(np.gradient(B[:,1]))<.75).any() else 0;w[[i for i,x in enumerate(xs) if x in bad]]=0;w[k0:k0+12]=np.maximum(w[k0:k0+12],.3)
    yl=B[:,1].copy();yl[k0:]=ease(pfit(B[k0:,1],w[k0:],opt['st']),B[k0:,1],16,20) if opt.get('st') else ease(whit(B[k0:,1],w[k0:],L),B[k0:,1],24,44);g=np.sqrt(1+np.gradient(yl)**2);mid=np.minimum((B[:,0]+B[:,1])/2,yl-3);Y=np.arange(H_)[:,None]
    nxt=np.array([(lambda z:B[i,1]+z[0] if len(z) else 1e4)(np.nonzero(ai[int(B[i,1])+3:,x]>.3)[0]) for i,x in enumerate(xs)]);z=(Y>mid[None])&(Y<np.minimum(np.maximum(B[:,1],yl)+26,nxt+2)[None]);z[:,:k0]=False;o[:,xs]=np.where(z,aa((yl[None]-Y)/g[None],1.3),o[:,xs])
    # 윗선: 갈래 속눈썹이 끝난 자리부터 앞꼬리 앞까지
    op=cv2.morphologyEx(u8(m),cv2.MORPH_OPEN,el(12))>0;t0=np.array([np.nonzero(op[:,x])[0][0] if op[:,x].any() else -99 for x in xs]);sp=(t0-B[:,0]>5)&(xs<cx+30);a=(int(np.nonzero(sp)[0].max())+14 if sp.any() else 0);a=max(a,opt['ux']-X0-xl if 'ux' in opt else 0);sl=np.gradient(cv2.GaussianBlur(B[:,0][None].astype(np.float32),(0,0),4)[0]);far=np.nonzero((sl>1.1)&(xs>cx))[0];b=(int(far[0]) if len(far) else len(xs)-16)-4
    if b-a>80:
        yy=B[a:b,0];w=np.ones(b-a);yt=ease(whit(yy,w,opt.get('lamt',2e8)),yy,30,30);g=np.sqrt(1+np.gradient(yt)**2);X_=xs[a:b];md=np.maximum((B[a:b,0]+yl[a:b])/2,yt+2);z=(Y<md[None])&(Y>np.minimum(yy,yt)[None]-14);o[:,X_]=np.where(z,np.where(Y<yt[None]-3,0,aa((Y-yt[None])/g[None],1.3)),o[:,X_])
    n,l,st,_=comp(o>.35)
    for q in range(1,n):
        if st[q,4]<opt.get('mn',380):o[dil(l==q,4)]=0
    return o,(xs,yl)
def tail(ai,e,opt):
    """바깥 꼬리(귀 쪽 아래로 내려온 속눈썹)의 두 옆선을 고르게, 끝은 한 번에 빠지게"""
    M=ai>.5;n,l,st,_=comp(M);m=l==1+np.argmax(st[1:,4]);x1=int(e[0]-X0)+30;q=m.copy();q[:,x1:]=0;r=np.nonzero(q.any(1))[0]
    if not len(r) or opt.get('tl')==0:return ai
    ty=r.max()
    if m[ty-3:,x1-6:x1].any() or np.nonzero(m[max(0,ty-6):ty+8].any(0))[0].max()>x1-4:return ai      # 아랫선으로 이어지는 눈
    A=[];last=None
    for y in range(ty-3,ty-190,-1):
        x=np.nonzero(m[y])[0]
        if not len(x):break
        g=np.nonzero(np.diff(x)>1)[0];a=x[0];b=x[g[0]] if len(g) else x[-1]
        if last and (abs(b-last[1])>6 or b>x1-3):break
        A.append((y,a,b));last=(a,b)
    if len(A)<36:return ai
    A=np.array(A,float)[::-1];Y,a,b=A.T;k=len(Y)-1        # 위 → 아래
    while k>0 and abs(a[k-1]-a[k])<opt.get('tj',3.2):k-=1               # 갈래 속눈썹을 만나면 멈춘다
    k=max(k+4 if k else 0,int(a.argmin())+9 if a.argmin()>6 else 0)      # 뾰족한 바깥 끝은 그대로
    if len(Y)-k<30:return ai
    o=ai.copy();Y_=Y[k:].astype(int);w=np.ones(len(Y_));w[-16:]=.15;L=opt.get('tlam',6e6)
    za=ease(whit(a[k:],w,L),a[k:]-0.,22,0);w=np.ones(len(Y));w[-16:]=.15;zb=ease(whit(b,w,L)[k:],b[k:],22,0)
    u=np.clip((ty-Y_)/30,0,1)**.75;c_=(za+zb)/2;h_=(zb-za)/2*u;za,zb=c_-h_,c_+h_
    ga=np.sqrt(1+np.gradient(za)**2);gb=np.sqrt(1+np.gradient(zb)**2);X=np.arange(W_)[None];v=np.clip(zb-za,0,1)[:,None]*np.minimum(aa((X-za[:,None]+.5)/ga[:,None],1.3),aa((zb[:,None]+.5-X)/gb[:,None],1.3));z=(X<b[k:][:,None]+14)&(X>np.minimum(a[k:],za)[:,None]-14);o[Y_]=np.where(z,v,o[Y_])
    o[ty-2:ty+16]=np.where(X<x1,0,o[ty-2:ty+16]);return o
def ribbon(P,wd):
    """점을 지나는 굵기 있는 줄"""
    P=np.array(P,float);n=len(P);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);q=[];h=[]
    for v in np.linspace(0,n-1,40*n):i=min(int(v),n-2);r=v-i;a,b,c,d=Q[i:i+4];q.append(.5*(2*b+(c-a)*r+(2*a-5*b+4*c-d)*r*r+(3*b-a-3*c+d)*r**3));h.append(v)
    q=np.array(q);w=cv2.GaussianBlur(np.interp(h,np.arange(n),wd)[None].astype(np.float32),(0,0),12,borderType=cv2.BORDER_REPLICATE)[0]/2;d=np.gradient(q,axis=0);N=np.stack([-d[:,1],d[:,0]],1);N/=np.hypot(*N.T)[:,None];return poly(np.vstack([q+N*w[:,None],(q-N*w[:,None])[::-1]]))
def lowline(ai,cy):
    """따로 떨어진 아랫선: 가운데 줄과 굵기를 고르게"""
    n,l,st,ce=comp(ai>.3)
    for q in range(1,n):
        x,y,w,h,a=st[q]
        if ce[q][1]+Y0<cy or w<110 or h>w*.4 or a>w*22:continue
        m=(l==q)*ai;t=m[:,x:x+w].sum(0);xs=np.arange(w);yc=(m[:,x:x+w]*np.arange(H_)[:,None]).sum(0)/np.maximum(t,1e-3);g=t>1.2
        if g.sum()<80:continue
        c=np.polyfit(xs[g],yc[g],4,w=np.sqrt(t[g]));sl=np.polyval(np.polyder(c),xs);tt=cv2.GaussianBlur(np.pad(t/np.sqrt(1+sl**2),20)[None].astype(np.float32),(0,0),9)[0][20:-20];yy=np.polyval(c,xs);d=np.abs(np.arange(H_)[:,None]-yy[None])/np.sqrt(1+sl[None]**2);o=np.zeros_like(ai);o[:,x:x+w]=aa(tt[None]/2-d,1.4)*(tt[None]>.8);ai=np.where(dil(l==q,3),0,ai);ai=np.maximum(ai,o)
    return ai
def sclera(D,ink,full,opt,T,e):
    H=D['hs']>.5;xi=e[2]-X0+(e[2]-e[0])*.02
    if T is not None:H=H&(np.arange(W_)[None]<max(T[0]+opt.get('tx',6),xi));p=cv2.findNonZero(u8(H)).reshape(-1,1,2);p=np.vstack([p,np.int32([T[0]-6,T[1]+6]).reshape(1,1,2)]);H=u8(np.zeros_like(H));cv2.fillConvexPoly(H,cv2.convexHull(p),1);H=H>0
    if opt.get('ell'):a_,b_=(e[2]-e[0])/2,(e[3]-e[1])/2;H&=(YY<(e[1]+e[3])/2)|((((XX-(e[0]+e[2])/2)/(a_*1.55))**2+((YY-(e[1]+e[3])/2)/(b_+9))**2)<1)
    H0=H.copy();c,_=cv2.findContours(u8(H),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(c,key=cv2.contourArea)[:,0].astype(np.float32);n=len(c);s=opt.get('ss',46);w=np.tile(c,(3,1));q=cv2.GaussianBlur(w,(1,0) if 0 else (1,2*int(3*s)+1),s,borderType=cv2.BORDER_REPLICATE)[n:2*n]
    m=np.zeros((H_,W_),np.uint8);cv2.fillPoly(m,[np.round(q*16).astype(np.int32)],1,8,4);m=dil(m>0,3);near=dil(ink>.5,20)&(np.arange(W_)[None]<xi);m|=H0&near;m|=dil(full,2)&(YY>0)&H0;m=cv2.morphologyEx(cv2.morphologyEx(u8(m),cv2.MORPH_CLOSE,el(12)),cv2.MORPH_OPEN,el(26))>0
    g=cv2.morphologyEx(u8(m|(ink>.5)),cv2.MORPH_CLOSE,el(12))>0;m|=g&dil(H0,14)&dil(ink>.5,14)&(np.arange(W_)[None]<xi)&~(ink>.5)&cv2.dilate(u8(m),el(16)).astype(bool);m=cv2.morphologyEx(u8(m|(ink>.5)),cv2.MORPH_OPEN,el(9))>0
    if T is not None:      # 코 쪽 흰자는 속눈썹 밑까지 한 곡선으로
        z=np.arange(W_)>e[2]-X0-14;rw=np.where((m&z).any(1),W_-1-(m&z)[:,::-1].argmax(1),-1);yl=int((e[1]+e[3])/2+(e[3]-e[1])*.25-Y0);ym=int(rw[:yl].argmax());y=np.arange(H_);rr=np.minimum(rw[ym]-(ym-y)**2*.0022,T[0]-5);m|=(y[:,None]<=ym)&(y[:,None]>T[1]-150)&z[None]&(np.arange(W_)[None]<=rr[:,None])&(cv2.dilate(u8(ink>.5),np.ones((151,1)),anchor=(0,150))>0)
    n,l,st,_=comp(~(m|(ink>.5)))
    for q in range(1,n):
        if st[q,4]<6000:m|=l==q
    n,l,st,_=comp(ink>.5);mn_=l==1+np.argmax(st[1:,4]);top=np.where(mn_.any(0),mn_.argmax(0),0);m&=(YY-Y0)>=top[None]
    m&=dil(H0,16)|dil(ink>.5,3)
    for w in opt.get('white',()):m|=poly(curve(w))>.5
    if D.get('EL') is not None:      # 흰자 둘레의 오목한 턱을 메운다(속눈썹 꼬리 끝·코 쪽)
        xs,yl=D['EL'];W=m&~(ink>.5);p=cv2.findNonZero(u8(cv2.morphologyEx(u8(W),cv2.MORPH_OPEN,el(4))));hu=np.zeros((H_,W_),np.uint8);cv2.fillConvexPoly(hu,cv2.convexHull(p),1);n,l,st,_=comp(ink>.5);a=l==(l[int(max(0,yl[len(xs)//2]-4)),xs[len(xs)//2]] or 1+np.argmax(st[1:,4]));q=np.nonzero(a[:,:int(e[0]-X0)+40].any(1))[0];ty=q.max() if len(q) else 0;top=np.full(W_,1e5,np.float32);top[xs]=yl;top[:xs[0]]=ty;y_=np.arange(H_)[:,None];rt=W&(np.arange(W_)[None]>=xs[-1]-3)
        if rt.any():top[xs[-1]:]=np.nonzero(rt.any(1))[0].min()
        left=(np.arange(W_)[None]<(e[0]+e[2])/2-X0)&(y_<ty-3)&(np.arange(W_)[None]<xs[0]);m|=(hu>0)&(y_>=top[None]-1)&~left
    out=smooth(m,5);w=np.clip((cv2.distanceTransform(u8(ink<.5),cv2.DIST_L2,5)-10)/24,0,1);out=out*(1-w)+np.clip((g1(m,15)-.5)*15*1.9+.5,0,1)*w;return np.where(ink>.97,np.minimum(out,1),out)
WHITE=np.array((253,250,247),np.float32);SHADE=np.array((214,204,206),np.float32)
def under(ink,cy,s=32):
    """속눈썹 밑 그늘"""
    a=(ink>.5)&(YY<cy+30);a=g1(a,3);M=np.float32([[1,0,2],[0,1,s]]);v=np.maximum(a,0)
    for q in(.33,.66,1):v=np.maximum(v,cv2.warpAffine(a,np.float32([[1,0,2*q],[0,1,s*q]]),(W_,H_)))
    return g1(v,5)
def refine(D,k,opt={}):
    if D.get('s')=='R':     # 오른눈을 본으로 쓰는 눈(F21): 뒤집어 다듬고 되돌린다
        o=X0+X1-1;F={a:(v[:,::-1].copy() if isinstance(v,np.ndarray) and v.ndim>1 else v) for a,v in D.items()};F['s']='L';e=D['e'];F['e']=[o-e[2],e[1],o-e[0],e[3]];r=tuple(q[:,::-1].copy() for q in refine(F,k,opt));D['S']=F.get('S',[]);D['F']=F;return r
    return _refine(D,k,opt)
def curve(P,n=24):
    """닫힌 매끈한 곡선(Catmull-Rom)"""
    P=np.asarray(P,float);o=[];t=np.linspace(0,1,n,endpoint=False)[:,None]
    for i in range(len(P)):a,b,c,d=P[i-1],P[i],P[(i+1)%len(P)],P[(i+2)%len(P)];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o)
def heart27(e):
    z=np.load('p_F27.npz')['eL'].astype(np.float32);q=z[Y0:Y1,X0:X1];r,g=q[...,0],q[...,1];m=cv2.morphologyEx(u8((r-g>45)&(q[...,3]>200)&(r>110)),cv2.MORPH_OPEN,el(4));n,l,st,_=comp(m);j=1+np.argmax(st[1:,4]);m=l==j;c,_=cv2.findContours(u8(m),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);m=np.zeros(m.shape,np.uint8);cv2.drawContours(m,c,-1,1,-1);x,y,w,h=cv2.boundingRect(m);m=smooth(cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,el(14)),cv2.MORPH_CLOSE,el(24)),15);s=(e[2]-e[0])*.98/w;cx,cy=(e[0]+e[2])/2-X0,(e[1]+e[3])/2-Y0+6
    A=np.float32([[s,0,cx-s*(x+w/2)],[0,s,cy-s*(y+h/2)]]);dd=cv2.distanceTransform(u8(m>.5),cv2.DIST_L2,5);z=dd>13;f=fill(q[...,:3],z,4);g_=smooth(z,2)[...,None];f=q[...,:3]*g_+f*(1-g_);t=aa(8.5-dd,2.2)[...,None];f=f*(1-t)+np.array((160,30,46),np.float32)*t;return cv2.warpAffine(f.astype(np.float32),A,(W_,H_),flags=cv2.INTER_CUBIC).clip(0,255),cv2.warpAffine(m,A,(W_,H_))
BUMP=()
def other(D,k,opt={}):
    """뒤집어 다른 쪽 눈으로 쓸 그림: 무늬는 뒤집히고 빛점만 같은 방향에 남도록, 미리 반대쪽에 얹어 그린다"""
    G=D.get('F',D);e=G['e'];cx=(e[0]+e[2])/2;ld=G['lid'];at=lambda x:float(ld[0][int(np.clip(x-X0,0,W_-1))]);S=[(2*cx-x,y+(at(2*cx-x)-at(x) if (ld>0).any() else 0),a,b,-t) for x,y,a,b,t in G['S']]
    return refine(D,k,{**opt,'S':S})
def u01(z):
    """U01: 옆을 보던 눈을 가운데 보는 눈으로. 속눈썹·쌍꺼풀은 제 모양, 가려진 안쪽은 이어서"""
    p=z['eL'][Y0:Y1,X0:X1].astype(np.float32);e=[414,566,646,772];O=np.zeros((H_,W_),np.float32);t=np.linspace(0,1,40)[:,None]
    def way(P):
        P=np.array(P,float);u=np.arange(len(P));v=np.linspace(0,len(P)-1,160);q=[];Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
        for s in v:i=min(int(s),len(P)-2);r=s-i;a,b,c,d=Q[i:i+4];q.append(.5*(2*b+(c-a)*r+(2*a-5*b+4*c-d)*r*r+(3*b-a-3*c+d)*r**3))
        return np.array(q)
    top=way([(253,694),(300,648),(392,605),(520,583),(640,598),(735,654),(800,732)]);low=way([(800,732),(752,692),(660,650),(520,627),(395,640),(322,676),(290,706)]);ai=poly(np.vstack([top,low,way([(290,706),(292,728),(308,756)]),way([(308,756),(278,730),(253,694)])]))
    hs=smooth(poly(np.vstack([low,way([(290,706),(306,742),(350,764),(520,774),(680,764),(762,740),(786,716)])]))>.5,3);lid=np.broadcast_to((627+((np.arange(W_)+X0-520)/140.)**2*18).astype(np.float32),(H_,W_)).copy()
    v=np.clip((YY-600)/170,0,1)[...,None];f=np.array((58,42,40),np.float32)*(1-v)+np.array((150,112,100),np.float32)*v;L=p[...,:3]@LU;cr=(p[...,3]/255)*((YY<600)&(XX>630)&(XX<800)&(L<190));cc=np.ones_like(f)*np.array((84,62,58.))
    full=((XX-530)/116)**2+((YY-669)/103)**2<1
    return dict(cov=np.zeros((H_,W_),bool),ext=None,k='U01',iris=full&(YY>lid),f=f,ai=ai,ci=cc.astype(np.float32),cr=cr.astype(np.float32),cc=cc.astype(np.float32),hs=hs,sc=None,e=e,lid=lid)
def disc(p,k):
    """흰 동그라미 눈(U06·U09): 테두리를 고르고 눈동자를 떼어 낸다 → (바탕, 눈동자)"""
    q=p[Y0:Y1,X0:X1].astype(np.float32);L=q[...,:3]@LU;m=cv2.morphologyEx(u8(q[...,3]>128),cv2.MORPH_OPEN,el(9));n,l,st,ce=comp(m);j=1+np.argmax(st[1:,4]);m=l==j;x,y,w,h=st[j,:4];cx,cy=x+w/2+X0,y+h/2+Y0
    E_=[cx-w/2,cy-h/2,cx+w/2,cy+h/2];d=shape(m,E_);n,l,st,ce=comp((L<130)&(d>50));j=1+np.argmax(st[1:,4]);b=l==j;x,y,w,h=st[j,:4];e=[x+X0,y+Y0,x+w+X0,y+h+Y0];g=shape(b,e);ink=aa(26-d,2)*aa(d,1.6)
    sh=np.clip(1-(d-20)/70,0,1)*np.clip((cy-YY)/120,0,1)*(.75 if k=='U06' else .45);sh=g1(sh,8)[...,None];c=WHITE*(1-sh)+SHADE*sh;t=np.clip(np.minimum(d,26-d)/9,0,1)[...,None];c=c*(1-ink[...,None])+np.array((84,62,58),np.float32)*(.72+.3*t)*ink[...,None]
    r=np.clip(1-g/14,0,1)[...,None];i=np.array((104,72,62),np.float32)*(1-r*.5);o=[]
    for col,a in((c,aa(d,1.6)),(i,aa(g,1.6))):w=np.zeros_like(p);w[Y0:Y1,X0:X1]=np.concatenate([col,a[...,None]*255],2).clip(0,255).astype(np.uint8);o.append(w)
    return o
def bag(D,k):
    x=D['ext'];a=x[...,3]/255.
    if k=='U17':        # 눈 밑 그늘: 아랫선을 따라 가운데가 도톰한 초승달
        t=np.linspace(0,1,60);A,B,C=[np.array(v,float) for v in((400,735),(592,818),(768,712))];q=2*B-(A+C)/2;p=(1-t)[:,None]**2*A+2*((1-t)*t)[:,None]*q+t[:,None]**2*C;w=np.sin(np.pi*t)**.8*50
        return np.array((150,122,118),np.float32)*np.ones((H_,W_,3),np.float32),g1(poly(np.vstack([p,(p+np.stack([0*w,w],1))[::-1]])),9)*.5
    if k=='F18':        # 눈화장: 속눈썹 위에서 위로 옅어지는 분홍
        L=D['ai']>.5;n,l,st,_=comp(L);m=l==1+np.argmax(st[1:,4]);x=np.arange(W_)+X0;top=np.where(m.any(0),m.argmax(0),0).astype(np.float32);z=(x>345)&(x<745);p=np.polyfit(x[z],top[z],4);y=np.polyval(p,np.clip(x,345,745));h=(YY-Y0)-y[None];u=np.clip((x-330)/430,0,1);w=np.sin(np.pi*u)**.6
        H=8+64*w;return np.array((214,150,164),np.float32)*np.ones((H_,W_,3),np.float32),g1(np.clip(1+h/np.maximum(H[None],1),0,1)**.8*(h<14)*(w[None]>0)*np.clip(w*1.6,0,1)[None],4)*.85
    m=cv2.morphologyEx(u8(a>.5),cv2.MORPH_OPEN,el(16))>0;C=x[...,:3];md=np.median(C[m],0);v=np.clip((YY-YY[m].min())/max(1,np.ptp(YY[m])),0,1)[...,None];return (md*(1.04-.1*v)).astype(np.float32),smooth(m,8)*.92
def _refine(D,k,opt):
    """→ (눈동자 없는 바탕, 눈동자 통째) 자른 자리. 눈동자는 그릴 때 바탕의 흰자 안에서만 보이게 자른다(시선이 움직인다)"""
    D['e']=opt.get('e',D['e']);e=D['e'];cy=(e[1]+e[3])/2;ai=D['ai'].copy();ai,T=tip(ai,e,k,opt)
    for m in opt.get('cut',()):ai=ai*(1-poly(m))
    for m in opt.get('add',()):ai=np.maximum(ai,poly(m))
    if 'fat' in opt:a=(ai>.5)&(YY<cy);ai=np.maximum(ai,smooth(cv2.morphologyEx(u8(dil(a,opt['fat'])),cv2.MORPH_OPEN,el(3))>0,1.5)*(YY<cy))
    for (x0,y0,x1,y1,x2,y2,w) in opt.get('low',()):ai=np.maximum(ai,stroke((x0,y0),(x1,y1),(x2,y2),w))
    for P,wd in opt.get('rib',()):ai=np.maximum(ai,ribbon(P,wd))
    n,l,st,ce=comp(ai>.35)
    for q in range(1,n):
        if st[q,4]<opt.get('mn',380):ai[dil(l==q,4)]=0
    c,d,full=iris(D,k,e,opt)
    # 새 테두리가 대신하는 옛 테두리 조각
    ld=D['lid'];low=(YY>cy)if (ld<=0).all() else (YY>ld+4);n,l,st,ce=comp((ai>.35)&(YY>cy))
    for q in range(1,n):
        m=l==q
        if (m&(d>-22)).sum()>.62*st[q,4] and st[q,4]<9000:ai[dil(m,4)]=0
    n,l,st,ce=comp(ai>.35)
    for q in range(1,n):
        m=l==q
        if st[q,4]<9000 and (m&(d>-24)).sum()>.62*st[q,4]:ai[dil(m,4)]=0
    if k in BUMP:      # 눈동자 왼쪽 위에 남은 옛 테두리 턱
        def run(i):
            r=np.nonzero(ai[:,i]>.5)[0];j=np.nonzero(np.diff(r)>1)[0];return (r[0],r[j[0]] if len(j) else r[-1]) if len(r) else (0,0)
        x=int(e[0]-X0-60);h=np.median([run(i)[1]-run(i)[0] for i in range(x-8,x+3)]);X_=np.arange(x,x+100);b=[run(i)[0]+h for i in X_]
        p=np.polyfit(X_,b,1);yl=np.polyval(p,np.arange(W_))+2;z=(np.arange(W_)>e[0]-X0-54)&(np.arange(W_)<e[0]-X0+30);ai=np.where(z[None]&(YY-Y0>yl[None])&(YY-Y0<yl[None]+60)&(YY>ld-2),0,ai)
    if (ld>0).any():ai=np.where((d>-11)&(YY>ld+4)&(YY<cy+10),0,ai)
    for (x0,y0,x1,y1) in opt.get('nub',()):o=cv2.morphologyEx(u8(ai>.5),cv2.MORPH_OPEN,el(15))>0;z=(XX>x0)&(XX<x1)&(YY>y0)&(YY<y1);ai=np.where(z&~dil(o,1),0,ai)
    ai=contour(ai);ai=lowline(ai,cy) if k!='F42' else ai;z=(YY>cy)&(XX<e[0]+30);t=cv2.morphologyEx(u8(ai>.5),cv2.MORPH_OPEN,el(3))>0;n,l,st,_=comp(dil(t,3)&(ai>.4)&z);ai=np.where(z&~dil(t&z,4)&(opt.get('tail',1)>0),0,ai)
    ai=tail(ai,e,opt);old=ai>.5;ai,EL=edges(ai,e,opt,T);D['hs']=np.maximum(D['hs'],(old&(ai<=.5)&(YY>e[1]-60)).astype(np.float32)) if EL is not None else D['hs'];D['EL']=EL
    hs=sclera(D,ai,full,opt,T,e);sh=under(ai,cy)[...,None]*.8;sc=WHITE*(1-sh)+SHADE*sh
    ia=aa(d,1.6)
    ii=ia*np.where((ld>0)&(YY<ld-8),0,1)
    O=np.zeros((H_,W_,4),np.float32)
    def lay(col,a):
        nonlocal O
        a=np.clip(a,0,1)[...,None];B=O[...,3:];o=a+B*(1-a);O[...,:3]=np.where(o>1e-4,(col*a+O[...,:3]*B*(1-a))/np.maximum(o,1e-4),col);O[...,3:]=o
    if D['ext'] is not None:lay(*bag(D,k))
    if opt.get('heart'):ii=ii*0
    hs=np.maximum(hs,ii);lay(sc,hs);good=(D['ai']>.9)&(D['ci']@LU<100)&~dil(D['cov'],7)&(d<-6 if (ld>0).any() else True);core=np.median(D['ci'][good],0) if good.sum()>200 else np.array((84,62,58.));q=cv2.distanceTransform(u8(ai>.5),cv2.DIST_L2,5);q=np.clip(g1(q,2)/15,0,1);q=q*q*(3-2*q);ci=(core*(.7+.34*q[...,None])).astype(np.float32);ink=g1(ai,.8);lay(ci,ink);cc=crease(D,k,opt);lay(D['cc'],cc*.9)
    if opt.get('heart'):lay(*heart27(e))
    P=O.copy();P[...,3]*=255;q=np.concatenate([c,(ia*(0 if opt.get('heart') else 1))[...,None]*255],2);return P.clip(0,255).astype(np.uint8),q.clip(0,255).astype(np.uint8)
OPT={'M12':dict(fat=5,cut=[[(480,810),(600,810),(600,850),(480,850)]],low=[(362,738,452,811,575,834,9)]),'M36':dict(dn='M45'),
'F25':dict(rg=30,cut=[[(640,478),(700,488),(738,540),(742,665),(722,665),(715,560),(680,510)],[(430,810),(560,835),(560,870),(430,860)]]),'M25':dict(rg=30),'M44':dict(rg=30,sa=0),'M45':dict(sa=0,cut=[[(462,548),(500,512),(535,545),(505,595),(470,595)]],nub=[(460,490,560,600)]),'M46':dict(sa=0,nub=[(460,500,560,600)],cut=[[(462,562),(498,522),(532,548),(505,605),(470,605)],[(470,815),(610,815),(610,860),(470,860)]]),'M43':dict(rd=1,cut=[[(466,580),(482,583),(516,594),(516,630),(466,630)]]),'M48':dict(sa=0),'M26':dict(sa=0),'F06':dict(sa=0,cut=[[(290,835),(430,835),(430,900),(290,900)]]),'F21':dict(sa=0),
'M01':dict(wipe=[(470,440,690,545)],x0=688),'M13':dict(dn='M44',rd=1,e=[434,575,748,850],cut=[[(322,760),(374,755),(374,816),(330,816)],[(440,800),(512,800),(512,870),(440,870)],[(352,714),(400,674),(466,634),(474,694),(430,706),(390,718)]],add=[[(321,750),(342,728),(364,806)],[(368,690),(374,655),(500,600),(505,616),(462,628),(425,650)]]),'M19':dict(cut=[[(415,745),(720,765),(740,830),(400,830)]],low=[(352,672,525,798,712,772,11)],wipe=[(645,620,695,705)]),'M23':dict(sa=.03),'F33':dict(dn='M44'),'F13':dict(nh=1,dn='F25'),'F14':dict(sym='L'),'F20':dict(dn='F25'),
'F22':dict(nh=1,sym='R'),'M28':dict(nh=1,sa=.02),'M39':dict(sa=.02,spots=[(585,664,15,11,0)]),'M40':dict(wipe=[(600,630,645,685)],spots=[(590,622,14,11,0)]),'F12':dict(hL=236,sa=0),'F41':dict(cut=[[(440,790),(620,770),(620,850),(440,850)]],nh=1),'F37':dict(cut=[[(410,775),(600,775),(600,840),(410,840)]]),
'U07':dict(hL=228,nh=1,sym='L',cut=[[(395,788),(600,770),(600,850),(395,850)]]),'U17':dict(cut=[[(400,725),(455,752),(560,778),(655,740),(800,600),(820,760),(655,850),(400,850)]],low=[(335,650,590,809,782,668,23)],add=[[(470,638),(560,634),(705,622),(705,641),(560,650),(476,652)],[(362,690),(405,712),(500,780),(522,808),(455,779),(396,739)]],tx=60,spots=[(540,682,17,10,0)]),'F18':dict(dn='M44',cut=[[(400,440),(810,440),(810,610),(770,610),(700,545),(560,512),(400,520)],[(345,782),(385,782),(395,795),(430,798),(530,812),(540,850),(340,850)],[(370,748),(402,756),(430,802),(392,802),(364,776)]],add=[[(338,700),(368,738),(376,768),(352,752)]],low=[(462,494,640,502,768,590,8),(343,716,420,810,556,838,12)]),'F34':dict(star=.12,dn='M45'),'F39':dict(star=.12,dn='F25',cut=[[(360,795),(430,795),(430,860),(360,860)]]),
'F23':dict(cut=[[(655,470),(690,470),(745,560),(745,640),(722,640)]]),
}
for _k in ('F17','F19','F31','F35','F40','U14'):OPT[_k]=dict(ell=1,dn='F25',cut=[[(200,800),(900,800),(900,1100),(200,1100)]])
OPT['F17']['cut']=OPT['F40']['cut']=[[(420,800),(900,800),(900,1100),(420,1100)]];OPT['U14']['cut']=OPT['U14']['cut']+[[(430,585),(470,525),(520,486),(575,458),(660,458),(728,490),(775,570),(752,625),(700,575),(600,525),(520,550),(460,600)],[(340,738),(400,738),(400,790),(340,790)]]
OPT['M09']=dict(nub=[(430,530,500,590)]);OPT['F31']['white']=[[(362,690),(440,690),(440,744),(405,740),(368,738)]];OPT['F40']['white']=[[(355,735),(430,740),(430,790),(400,787),(378,776)]];OPT['U14']['white']=[[(540,452),(640,450),(640,472),(540,478)]];OPT['F43']=dict(dn='M45');OPT['F42']=dict(cut=[[(374,734),(412,734),(412,770),(380,770)]]);OPT['F27']=dict(heart=1);OPT['U01']=dict(dn='M45',spots=[(492,668,27,17,0)],tip=0,rd=1)

OPT['M13']['white']=[[(470,850),(530,857),(600,858),(650,848),(600,800),(500,800)]];OPT['F22']['white']=[[(760,612),(784,616),(787,660),(776,715),(747,765),(702,797),(640,816),(600,780),(700,640)]];OPT['F24']={'white':[[(760,660),(803,668),(806,707),(791,750),(755,787),(700,807),(640,813),(600,760)]]}
for _k in 'M01 M13 M42 M45 M46 F14 F16 F20 F22 F33 F40 M24'.split():OPT.setdefault(_k,{})['st']=4
OPT['F18']['add']=[];OPT['F18']['low']=OPT['F18']['low'][:1];OPT['F18']['cut']+=[[(260,696),(350,696),(382,745),(388,775),(430,810),(560,832),(570,870),(260,870)]];OPT['F18']['rib']=[([(314,682),(322,698),(340,727),(364,762),(397,799),(442,825),(500,836),(558,838)],[34,32,28,21,15,13,10,2])]
OPT['F22'].setdefault('cut',[]).append([(276,656),(290,651),(304,637),(318,618),(340,592),(372,560),(340,555),(285,600),(268,640)]);OPT['F37']['cut'].append([(335,497),(370,498),(410,500),(450,505),(495,512),(495,470),(345,470)])
OPT['M12']['low']=[];OPT['M12']['cut'].append([(300,702),(368,702),(385,735),(430,782),(500,812),(580,822),(580,860),(300,860)]);OPT['M12']['rib']=[([(322,672),(334,692),(350,714),(375,745),(415,785),(470,815),(530,832),(578,836)],[26,27,19,14,12,11,8,2])]
OPT['M19']['cut'].append([(330,674),(384,674),(400,708),(430,742),(480,775),(530,788),(600,788),(720,760),(745,830),(330,830)]);OPT['F24']['add']=[[(262,502),(300,492),(330,485),(362,488),(350,512),(300,512)]]
OPT['F23']['add']=[[(402,424),(398,395),(388,370),(376,350),(405,364),(428,380),(458,391),(440,424)]];OPT['F21']['add']=[[(424,458),(418,430),(408,405),(396,383),(424,398),(450,413),(480,424),(465,455)]]
OPT['M01']['jp']=OPT['F24']['jp']=1;OPT['M01'].update(gl=0,gr=0,skip=[(455,560)]);OPT['M45'].update(gl=0,gr=0,skip=[(405,570)]);OPT['M19']['low']=[];OPT['M19']['rib']=[([(355,652),(365,678),(382,708),(412,746),(460,782),(525,801),(590,801),(650,790),(716,770)],[29,24,18,14,12,12,11,9,2])];OPT['F42']['cut'].append([(500,802),(556,818),(566,795),(505,788)]);OPT.setdefault('M47',{})['tj']=9;OPT.setdefault('F07',{})['tj']=9
def donors():
    import pickle;o={}
    for k in('F25','M44','M45'):
        D=pickle.load(open(f'/tmp/lay/{k}.pkl','rb'));c,_,_=iris(D,k,D['e'],{**OPT[k],'raw':1});e=D['e'];n=440;g=np.linspace(-.55,.55,n);X=((e[0]+e[2])/2-X0+g*(e[2]-e[0])).astype(np.float32);Y=((e[1]+e[3])/2-Y0+g*(e[3]-e[1])).astype(np.float32);o[k]=cv2.remap(c.astype(np.float32),np.tile(X[None],(n,1)),np.tile(Y[:,None],(1,n)),1)
    np.savez_compressed('donor.npz',**{k:v.clip(0,255).astype(np.uint8) for k,v in o.items()})
if __name__=='__main__':donors()
