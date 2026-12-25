"""무게(뼈 스물일곱): 몸과 옷이 같은 식을 쓴다. 팔↔몸통은 구멍 둘레에서 잰 겉면 거리로 넘긴다."""
import numpy as np,heapq
from body import *
from collections import defaultdict
from scipy.interpolate import PchipInterpolator
_K=np.array([[0,0],[.111,.114],[.184,.218],[.235,.285],[.31,.366],[.41,.474],[.48,.550],[.564,.643],[.63,.712]]);_g=np.linspace(0,.63,4000);_gy=PchipInterpolator(_K[:,0],_K[:,1])(_g)
def Yinv(y):return np.interp(y,_gy,_g)
def crease(f0):
    """겨드랑이 꼭짓점(팔 밑면과 옆구리 사이 틈의 맨 위)에서 잰 거리. + 팔 쪽, − 몸통 쪽"""
    x=np.linspace(.10,.20,300);P0=None
    for y in np.arange(.53,.42,-.0005):
        v=f0(np.stack([x,0*x+y,0*x+HC[2]],1));k=np.nonzero(v>0)[0]
        if len(k) and k[0]>0 and (v[k[0]:]<0).any():P0=np.array([x[k[0]],y]);break
    def f(p):
        d=p[:,:2]-P0;sg=np.where(d[:,0]-np.maximum(-d[:,1],0)*.30>0,1,-1);return sg*np.hypot(np.hypot(d[:,0],d[:,1]),np.maximum(np.abs(p[:,2]-HC[2])-.025,0))
    f.pt=AX.q(np.array([[P0[0]+.012,P0[1],HC[2]]]))[0][0];f.P0=P0;return f
def weights(X,Q,crf,hole=(),arm=(),legs=False,hand=False,pit=.042,al=.030,tend=9,name=None):
    """X 오른쪽(+x) 반쪽. hole 구멍 둘레 점, arm 팔 쪽 점(구멍 제외) 집합"""
    n=len(X);p=X.copy();t=(p-S0)@U;s=(p-S0)@EUP;W=np.zeros((n,27));nb=defaultdict(list)
    for a,b in edges(Q):d=np.linalg.norm(X[a]-X[b]);nb[a].append((b,d));nb[b].append((a,d))
    # cr: 팔통과 몸통이 만나는 골에서 잰 거리(+ 팔 쪽). 고리 번호가 아니라 자리로 재야 간격 고르기로 줄이 밀려도 무게가 안 흔들린다
    # M: 팔을 따라 움직이는 몫. 겨드랑이(up 0)에서는 팔 뼈 대신 겨드랑이 뼈(23)가 맡는다 — 팔을 들면 그 점이 밖으로 끌려가지 않고 옆구리를 타고 오른다(char.js n1Rig)
    ct=t
    if crf is not None:
        D=np.full(n,9.);h=[(0.,v) for v in hole];D[hole]=0;heapq.heapify(h);armv=np.zeros(n,bool);armv[list(arm)]=1
        while h:
            d,v=heapq.heappop(h)
            if d>D[v]:continue
            for u,l in nb[v]:
                if d+l<D[u]-1e-9:D[u]=d+l;heapq.heappush(h,(d+l,u))
        cr=crf(p);ct=AX.q(p)[0];cr=np.where(armv&(ct>crf.pt+.024),np.maximum(cr,ct-crf.pt),cr);sa=(p-[.128,.548,0])@np.array([.35,.94,0]);up=np.clip((sa+.040)/.074,0,1);up=.6*up+.4*up*up*(3-2*up);M0=.5+.5*(1-up);cr=cr*(1-up)+np.where(armv,D,-D)*up;ar_=cr>0;R_=pit+(.062-pit)*up
        M=np.where(ar_,M0+(1-M0)*sm(0,al+(.040-al)*up,cr),M0*(1-sm(0,1,-cr/R_)));M=np.where(armv&(ct>tend),1,M);ps=(1-up)*np.where(ar_,1-sm(0,al,cr),1.);pw=M*ps;aw=M-pw
        A_=np.array(sorted(edges(Q)))
        for _ in range(6):
            for w in(pw,aw):S=np.zeros(n);C=np.zeros(n);np.add.at(S,A_[:,0],w[A_[:,1]]);np.add.at(S,A_[:,1],w[A_[:,0]]);np.add.at(C,A_[:,0],1);np.add.at(C,A_[:,1],1);w+=.5*(S/np.maximum(C,1)-w)*~(armv&(ct>tend))
        # 어깨 위 보조 뼈(25): 팔을 들면 목과 팔 사이가 깊게 패이지 않게 그 자리를 밀어 올린다
        tq,rq=AX.q(p);w5=TOPW*sm(-.35,.75,AX.side(p)/np.maximum(rq,.012))*np.exp(-((tq-.002)/np.where(tq<.002,.036,.055))**2)*sm(.032,.052,p[:,0])*sm(.640,.605,p[:,1]);aw*=1-w5;pw*=1-w5
        M_=GA[name or '']=armpart(X,Q,np.where(armv,t,-1))
        if name:   # 든 자세가 매끈해지게 다듬는다(smooth.py). 몸에서 보조 뼈 움직임 ARMC를 구하고 옷은 그 움직임을 그대로 쓴다
            import smooth,pose;on=(p[:,0]>.045)&(p[:,1]>.360)&(tq<min(.105,tend-.012))&(p[:,1]<.622);u,C_=smooth.cached(name,X,Q,np.stack([aw,pw,w5],1),on,C0=pose.PITC,C=ARMC.get('C'),ga=M_);ARMC['C']=C_;aw,pw,w5=u[:,0],u[:,1],u[:,2]
        W[:,23]=pw;W[:,25]=w5;a=aw;M=pw+aw+w5
    else:M=a=np.zeros(n)
    y=p[:,1];body=1-M;f=sm(.072,.158,t);hd=sm(.152,.178,t) if hand else 0*t
    W[:,6]+=a*(1-f);W[:,7]+=a*f*(1-hd);W[:,8]+=a*f*hd
    ch=sm(.455,.530,y);sp_=sm(.400,.455,y);nk=sm(.606,.650,y);sh=.75*sm(.035,.105,p[:,0])*sm(.505,.565,y)*(1-sm(0,.15,W[:,25]+W[:,23]))
    W[:,3]+=body*nk;r=body*(1-nk);W[:,5]+=r*sh;r=r*(1-sh);W[:,2]+=r*ch;W[:,1]+=r*(sp_-ch).clip(0);W[:,0]+=r*(1-np.maximum(sp_,ch))
    if legs:
        l=y<.345;k=np.zeros(n);ft=1-sm(.064,.106,y);ft=np.maximum(ft,(1-sm(.08,.115,y))*sm(.135,.155,p[:,2]));y1=Yinv(y);c=1-sm(-.02,.085,np.abs(p[:,0]));h=sm(.312-.055*c,.200-.006*c,y1);k=np.minimum(1-sm(.165,.235,y1),h);m=(y1<.345)&(np.abs(p[:,0])<.165);W[m]=0;W[m,0]=(1-h)[m];W[m,13]=(h-k)[m];W[m,14]=(k*(1-ft))[m];W[m,15]=(k*ft)[m]
    return W,a
def vnorm(X,Q):
    N=np.zeros_like(X);c=np.cross(X[np.array(Q)[:,2]]-X[np.array(Q)[:,0]],X[np.array(Q)[:,3]]-X[np.array(Q)[:,1]])
    for k in range(4):np.add.at(N,np.array(Q)[:,k],c)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def gaAt(p,n,k=8):
    """몸에서 구한 팔 몫을 가까운(그리고 같은 쪽을 보는) 살에서 받는다. 왼쪽은 거울로"""
    from scipy.spatial import cKDTree
    s=np.where(p[:,0]<0,-1.,1.)[:,None];m=np.concatenate([s,np.ones((len(p),2))],1);d,j=cKDTree(np.c_[GB['X'],GB['N']*.03]).query(np.c_[p*m,n*m*.03],k);w=1/(d+.003)**2;return (GB['g'][j]*w).sum(1)/w.sum(1)
def armpart(X,Q,t):
    """팔 몫(여자 체형으로 옮길 때만 쓴다): 몸통 0, 팔 1로 못박고 그 사이를 가장 매끈하게(이중 라플라시안) 채운다. 옷은 몸의 값을 받아 살과 똑같이 움직인다"""
    N=vnorm(X,Q)
    if GB:return gaAt(X,N)
    from scipy.sparse import coo_matrix,diags;from scipy.sparse.linalg import spsolve
    E=np.array(sorted(edges(Q)));w=1/(np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)+.002);n=len(X);A=coo_matrix((np.r_[w,w],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();L=(diags(1/np.asarray(A.sum(1)).ravel())@A-diags(np.ones(n))).tocsr()
    one=t>.050;zero=~one&((X[:,0]<.040)|(X[:,1]<.400)|(X[:,1]>.628));f=~(one|zero);g=one*1.;K=(L.T@L-.02*(L+L.T)/2).tocsr();g[f]=spsolve(K[f][:,f].tocsc(),-K[f][:,~f]@g[~f]);g=np.clip(g,0,1);GB.update(X=X.copy(),N=N,g=g);return g
TOPW=.85;GB={};ARMC={};GA={}
FL=[0,1,2,3,4,9,10,11,12,5,6,7,8,16,17,18,13,14,15,20,19,22,21,24,23,26,25]
def pack4(W,o,sg):
    A=W[o].copy();m=sg<0;A[m]=A[m][:,FL];A[(np.abs(sg)>0)]=A;i=np.argsort(-A,1)[:,:4];v=np.take_along_axis(A,i,1);print('  네 뼈로 줄일 때 버린 몫 95%·최대',np.percentile(1-v.sum(1)/A.sum(1),[95,100]).round(3));v/=v.sum(1)[:,None];return i,v
def midsym(X,W):   # 가운데 점은 좌우 같게
    m=X[:,0]<1e-5;W[m]=(W[m]+W[m][:,FL])/2;return W
