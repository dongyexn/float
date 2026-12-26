"""가는 선: 골짜기 중심선 → 굵기·색이 변하는 획 하나"""
from tr import *
import tr
LM=np.array([.3,.59,.11],np.float32)
def samp(a,p):return cv2.remap(a,p[...,0].astype(np.float32),p[...,1].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def sig1(v,s):return nd.gaussian_filter1d(v,s,axis=0,mode='nearest') if len(v)>3 else v
HL=[7,3]
def center(U,s=1.4):
    """골짜기 화소와 화소 아래 자리"""
    hi,lo=HL;Y=(U@LM).astype(np.float32);G=cv2.GaussianBlur(Y,(0,0),s);S=lambda a,b:cv2.Sobel(G,cv2.CV_32F,a,b,ksize=3,scale=.125 if a+b==1 else .25)
    gx,gy=S(1,0),S(0,1);xx=cv2.filter2D(G,cv2.CV_32F,np.float32([[1,-2,1]]));yy=cv2.filter2D(G,cv2.CV_32F,np.float32([[1],[-2],[1]]));xy=cv2.filter2D(G,cv2.CV_32F,np.float32([[1,0,-1],[0,0,0],[-1,0,1]])/4)
    t=np.sqrt((xx-yy)**2/4+xy**2);l=(xx+yy)/2+t;an=.5*np.arctan2(2*xy,xx-yy);nx,ny=np.cos(an),np.sin(an);o=-(gx*nx+gy*ny)/np.maximum(l,1e-3);dx,dy=o*nx,o*ny;R=l*s*s;ok=(np.abs(dx)<=.75)&(np.abs(dy)<=.75);m=ok&(R>lo);lb,n=nd.label(m,np.ones((3,3)))
    if n:mx=nd.maximum(R,lb,np.arange(n+1));m&=mx[lb]>hi
    return m,dx,dy,R
def walk(m):
    from skimage.morphology import skeletonize
    S=skeletonize(m);pts={(int(y),int(x)) for y,x in zip(*np.nonzero(S))};nb=lambda p:[(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if(a or b) and (p[0]+a,p[1]+b) in pts];deg={p:len(nb(p)) for p in pts};left=set(pts);out=[]
    def go(p):
        path=[p];left.discard(p)
        while True:
            c=[q for q in nb(path[-1]) if q in left]
            if not c:break
            if len(path)>3:
                d=np.subtract(path[-1],path[max(0,len(path)-6)]);d=d/(np.linalg.norm(d)+1e-9);c=sorted(c,key=lambda q:-np.dot(np.subtract(q,path[-1])/np.linalg.norm(np.subtract(q,path[-1])),d));v=np.subtract(c[0],path[-1]);
                if np.dot(v/np.linalg.norm(v),d)<.1:break
            path.append(c[0]);left.discard(c[0])
        return path
    for p in sorted(pts,key=lambda p:(deg[p]!=1,p)):
        if p in left:
            a=go(p);
            if deg[p]!=1:b=go(p) if any(q in left for q in nb(p)) else [];a=b[::-1][:-1]+a if b else a
            out.append(a)
    return out
def link(L,gap=26):
    """방향이 맞는 토막을 잇는다"""
    L=[np.asarray(p,float) for p in L if len(p)>=5];ch=True
    while ch:
        ch=False;best=None
        E=[(i,e,(p[0] if e==0 else p[-1]),(lambda v:v/(np.linalg.norm(v)+1e-9))((p[0]-p[min(len(p)-1,9)]) if e==0 else (p[-1]-p[max(0,len(p)-10)]))) for i,p in enumerate(L) for e in(0,1)]
        for a in range(len(E)):
            for b in range(a+1,len(E)):
                if E[a][0]==E[b][0]:continue
                v=E[b][2]-E[a][2];d=np.linalg.norm(v)
                if d>gap:continue
                u=v/max(d,1e-6);c=min(E[a][3]@u,-(E[b][3]@u)) if d>2 else 1
                if c>.8 and -(E[a][3]@E[b][3])>.75 and (best is None or d<best[0]):best=(d,E[a][0],E[a][1],E[b][0],E[b][1])
        if best:
            d,i,ei,j,ej=best;p=L[i] if ei==1 else L[i][::-1];q=L[j] if ej==0 else L[j][::-1];n=max(0,int(d)-1);mid=[p[-1]+(q[0]-p[-1])*(k+1)/(n+1) for k in range(n)];L=[z for k,z in enumerate(L) if k not in(i,j)]+[np.vstack([p]+([np.array(mid)] if mid else [])+[q])];ch=True
    return L
def even(p,st=1.):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=max(2,int(d[-1]/st)+1);t=np.linspace(0,d[-1],n);return np.stack([np.interp(t,d,p[:,k]) for k in range(p.shape[1])],1)
def find(U,ok,minlen=20,maxw=3.7,wide=5,rim=False):
    m,dx,dy,R=center(U);m&=ok;P=[]
    for p in walk(m):P.append([(x+np.clip(dx[y,x],-.7,.7),y+np.clip(dy[y,x],-.7,.7)) for y,x in p])
    o=[];Uf=U.astype(np.float32);ofs=np.arange(-7,7.01,.25);z0=len(ofs)//2
    for p in link(P):
        p=even(p)
        if len(p)<minlen:continue
        for it in range(2):
            q=sig1(p,3.);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;nr=np.stack([-t[:,1],t[:,0]],1);g=samp(Uf,q[:,None]+nr[:,None]*ofs[None,:,None]);Y=g@LM;Y=sig1(Y,1.2);g=sig1(g,1.2)
            c0=z0-4+Y[:,z0-4:z0+5].argmin(1);w=np.zeros((len(p),2));pk=np.zeros((len(p),2));bg=np.zeros((len(p),2,3));mn=Y[np.arange(len(p)),c0]
            for i in range(len(p)):
                for sd,dr in((0,-1),(1,1)):
                    j=c0[i];hi=Y[i,j];hj=j
                    while 0<=j+dr<len(ofs):
                        j+=dr
                        if Y[i,j]>hi:hi=Y[i,j];hj=j
                        elif Y[i,j]<hi-6:break
                    pk[i,sd]=hi;bg[i,sd]=g[i,hj];h=(hi+mn[i])/2;j=c0[i]
                    while j!=hj and Y[i,j]<h:j+=dr
                    w[i,sd]=abs(ofs[j]-ofs[c0[i]])-.12
            dep=pk.min(1)-mn;off=ofs[c0]+(w[:,1]-w[:,0])/2
            off=np.clip(sig1(np.where(dep>8,off,0),3),-1.5,1.5);p=q+nr*off[:,None]
        W=w.sum(1);good=(dep>8)&(W<wide)&(((pk.min(1)>112)&(dep>.33*(pk.max(1)-mn)))|(rim&(dep>18)&(pk.min(1)>58)))
        # 앞뒤 끝의 약한 부분을 자르고, 가운데 굵은 토막에서 가른다
        l,n=nd.label(nd.binary_closing(np.pad(good,8),iterations=6)[8:-8])
        for k in range(1,n+1):
            ix=np.nonzero(l==k)[0];ix=np.arange(ix[0],ix[-1]+1)
            if len(ix)<minlen or np.median(W[ix][good[ix]])>maxw or np.percentile(dep[ix],70)<13:continue
            Wi=W[ix].copy();b=~good[ix]
            if b.any():Wi[b]=np.interp(np.nonzero(b)[0],np.nonzero(~b)[0],Wi[~b])
            Wi=sig1(Wi,4);from_=np.vectorize(math.erf)(Wi/(2*1.4142*.95));kf=1/np.clip(from_,.35,1);c=g[ix,c0[ix]];bm=np.where((pk[ix,0]<pk[ix,1])[:,None],bg[ix,0],bg[ix,1]);col=np.clip(bm+(c-bm)*np.minimum(kf,1.8)[:,None],0,255);col=sig1(col,5);w2=np.maximum(.7,np.sqrt(np.maximum(.25,Wi**2-1.6**2*.55)))
            pp=sig1(p[ix],1.5);nn_=nr[ix];Yl=(Uf@LM);yy=lambda v:float(samp(Yl,v[None,None])[0,0])
            jn=[0,0]
            for e in(0,1):# 끝이 짙은 면으로 이어지면 가늘게 빼지 않고 그 안까지 늘인다
                if e:pp,nn_,w2,col=pp[::-1],-nn_[::-1],w2[::-1],col[::-1]
                d=pp[0]-pp[min(5,len(pp)-1)];d/=np.linalg.norm(d)+1e-9
                if min(yy(pp[0]+d*3),yy(pp[0]+d*3+nn_[0]*1.5),yy(pp[0]+d*3-nn_[0]*1.5))<float(col[0]@LM)+max(30,.55*(np.median(pk[ix].min(1))-float(col[0]@LM))):
                    k_=8;jn[e]=1;pp=np.vstack([pp[0]+d*np.arange(k_,0,-1)[:,None],pp]);nn_=np.vstack([np.repeat(nn_[:1],k_,0),nn_]);w2=np.r_[np.full(k_,w2[:4].mean()),w2];col=np.vstack([np.repeat(col[:1],k_,0),col])
                else:w2=np.minimum(w2,.7+(np.arange(len(w2))+.6)*.6)
            o.append(dict(r=bool(np.median(pk[ix].min(1))<=112),j=jn[::-1] if 0 else jn,p=pp,n=nn_,w=w2,c=col))
    return o
import math
def outline(s):
    """획 → 닫힌 베지어"""
    p,n,w=s['p'],s['n'],s['w'][:,None]/2;t0=p[0]-(p[1]-p[0])*2.6;t1=p[-1]+(p[-1]-p[-2])*2.6
    def side(q):
        q=np.vstack([t0[None],q,t1[None]]);v=lambda a,b:(lambda d:d/(np.linalg.norm(d)+1e-9))(b-a);o=[];tr._fit(q,v(q[0],q[min(6,len(q)-1)]),v(q[-1],q[max(0,len(q)-7)]),.3,o);return o
    a=side(p+n*w);b=side(p-n*w);return [a+[(z[3],z[2],z[1],z[0]) for z in b[::-1]]]
def hide(C,A,S):
    """획 자리를 양옆 색(밖이면 투명)으로 메운다"""
    if not S:return C,A,np.zeros(A.shape,bool)
    H,W=A.shape;ms=[]
    for r in(0,1):
        m=np.zeros((H*4,W*4),np.uint8)
        for s in S:
            if int(s['r'])!=r:continue
            i0=11 if s['j'][1] else 0;i1=len(s['p'])-(11 if s['j'][0] else 0)
            for a,b,w in zip(s['p'][i0:i1-1],s['p'][i0+1:i1],s['w'][i0:]):cv2.line(m,tuple(int(v) for v in np.round((a+.5)*4)),tuple(int(v) for v in np.round((b+.5)*4)),255,max(1,int(round((w+2.9)*4))))
        ms.append(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)>100)
    A2=A.copy();C2=C.copy();m,q=ms;q&=~m
    if m.any():_,(iy,ix)=nd.distance_transform_edt(m,return_indices=True);A2[m]=np.where(A[iy[m],ix[m]]>.5,1,0);C2[m]=C[iy[m],ix[m]]
    if q.any():# 짙은 면의 테: 바깥 모양은 그대로 두고 색만 안쪽 색으로
        b=q|m|(A<.9);_,(iy,ix)=nd.distance_transform_edt(b,return_indices=True);z=nd.binary_dilation(q,iterations=3)&(b);C2[z]=C[iy[z],ix[z]]
    return C2,A2,m|q
if __name__=='__main__':
    import sys;from tr2 import clean,acov,SK
    k=sys.argv[1];x0,y0,x1,y1=map(int,sys.argv[2].split(','));a=np.asarray(Image.open(O+k+'.png').convert('RGBA')).astype(np.float32)[y0:y1,x0:x1];A=a[...,3]/255;C0=a[...,:3];C=clean(C0,A);A=acov(C0,C,A);U=C*A[...,None]+SK*(1-A[...,None])
    S=find(U,A>.02);print(len(S),[(len(s['w']),round(float(np.median(s['w'])),1)) for s in S]);C2,A2,m=hide(C,A,S);V=C2*A2[...,None]+SK*(1-A2[...,None]);z=2;im=cv2.resize(U.clip(0,255).astype(np.uint8),None,fx=z,fy=z);im2=cv2.resize(V.clip(0,255).astype(np.uint8),None,fx=z,fy=z);im3=im2.copy()
    for s in S:
        for q in outline(s):
            pl=np.concatenate([tr._bz(b,np.linspace(0,1,9)) for b in q]);cv2.fillPoly(im3,[np.round((pl+.5)*z*16-8).astype(np.int32)],tuple(float(v) for v in s['c'].mean(0)),cv2.LINE_AA,4)
    Image.fromarray(np.vstack([np.hstack([im,im2]),np.hstack([im3,np.abs(im.astype(int)-im3).clip(0,85).astype(np.uint8)*3])])).save('/tmp/st.png')
