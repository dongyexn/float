"""무게(뼈 스물일곱): 몸과 옷이 같은 식을 쓴다. 팔↔몸통은 구멍 둘레에서 잰 겉면 거리로 넘긴다."""
import numpy as np,heapq
from body import *
from collections import defaultdict
from scipy.interpolate import PchipInterpolator
_K=np.array([[0,0],[.111,.114],[.184,.218],[.235,.285],[.31,.366],[.41,.474],[.48,.550],[.564,.643],[.63,.712]]);_g=np.linspace(0,.63,4000);_gy=PchipInterpolator(_K[:,0],_K[:,1])(_g)
def Yinv(y):return np.interp(y,_gy,_g)
def crease(torso,ra):return lambda p:(torso.d(p)-(np.linalg.norm((p-S0)-((p-S0)@U).clip(0)[:,None]*U,axis=1)-ra((p-S0)@U)))/.62
def weights(X,Q,crf,hole=(),arm=(),legs=False,hand=False,pit=.065,al=.034,tend=9):
    """X 오른쪽(+x) 반쪽. hole 구멍 둘레 점, arm 팔 쪽 점(구멍 제외) 집합"""
    n=len(X);p=X.copy();t=(p-S0)@U;s=(p-S0)@EUP;W=np.zeros((n,27));nb=defaultdict(list)
    for a,b in edges(Q):d=np.linalg.norm(X[a]-X[b]);nb[a].append((b,d));nb[b].append((a,d))
    # cr: 팔통과 몸통이 만나는 골에서 잰 거리(+ 팔 쪽). 고리 번호가 아니라 자리로 재야 간격 고르기로 줄이 밀려도 무게가 안 흔들린다
    # M: 팔을 따라 움직이는 몫. 겨드랑이(up 0)에서는 팔 뼈 대신 겨드랑이 뼈(23)가 맡는다 — 팔을 들면 그 점이 밖으로 끌려가지 않고 옆구리를 타고 오른다(char.js n1Rig)
    if crf is not None:
        D=np.full(n,9.);h=[(0.,v) for v in hole];D[hole]=0;heapq.heapify(h);armv=np.zeros(n,bool);armv[list(arm)]=1
        while h:
            d,v=heapq.heappop(h)
            if d>D[v]:continue
            for u,l in nb[v]:
                if d+l<D[u]-1e-9:D[u]=d+l;heapq.heappush(h,(d+l,u))
        cr=crf(p);cr=np.where(armv&(t>.10),np.maximum(cr,t-.066),cr);up=np.clip((s+.040)/.076,0,1);up=.6*up+.4*up*up*(3-2*up);M0=.5+.5*(1-up);cr=cr*(1-up)+np.where(armv,D,-D)*up;ar_=cr>0;R_=pit+(.062-pit)*up
        M=np.where(ar_,M0+(1-M0)*sm(0,al+(.040-al)*up,cr),M0*(1-sm(0,1,-cr/R_)));M=np.where(armv&(t>tend),1,M);ps=(1-up)*np.where(ar_,1-sm(0,al,cr),1.);pw=M*ps;aw=M-pw
        A_=np.array(sorted(edges(Q)))
        for _ in range(6):
            for w in(pw,aw):S=np.zeros(n);C=np.zeros(n);np.add.at(S,A_[:,0],w[A_[:,1]]);np.add.at(S,A_[:,1],w[A_[:,0]]);np.add.at(C,A_[:,0],1);np.add.at(C,A_[:,1],1);w+=.5*(S/np.maximum(C,1)-w)*~(armv&(t>tend))
        W[:,23]=pw;a=aw;M=pw+aw
    else:M=a=np.zeros(n)
    y=p[:,1];body=1-M;f=sm(.072,.158,t);hd=sm(.152,.178,t) if hand else 0*t
    W[:,6]+=a*(1-f);W[:,7]+=a*f*(1-hd);W[:,8]+=a*f*hd
    ch=sm(.455,.530,y);sp_=sm(.400,.455,y);nk=sm(.606,.650,y);sh=.75*sm(.035,.105,p[:,0])*sm(.505,.565,y)
    W[:,3]+=body*nk;r=body*(1-nk);W[:,5]+=r*sh;r=r*(1-sh);W[:,2]+=r*ch;W[:,1]+=r*(sp_-ch).clip(0);W[:,0]+=r*(1-np.maximum(sp_,ch))
    if legs:
        l=y<.345;k=np.zeros(n);ft=1-sm(.064,.106,y);ft=np.maximum(ft,(1-sm(.08,.115,y))*sm(.135,.155,p[:,2]));y1=Yinv(y);c=1-sm(-.02,.085,np.abs(p[:,0]));h=sm(.312-.055*c,.200-.006*c,y1);k=np.minimum(1-sm(.165,.235,y1),h);m=(y1<.345)&(np.abs(p[:,0])<.165);W[m]=0;W[m,0]=(1-h)[m];W[m,13]=(h-k)[m];W[m,14]=(k*(1-ft))[m];W[m,15]=(k*ft)[m]
    return W,a
FL=[0,1,2,3,4,9,10,11,12,5,6,7,8,16,17,18,13,14,15,20,19,22,21,24,23,26,25]
def pack4(W,o,sg):
    A=W[o].copy();m=sg<0;A[m]=A[m][:,FL];A[(np.abs(sg)>0)]=A;i=np.argsort(-A,1)[:,:4];v=np.take_along_axis(A,i,1);v/=v.sum(1)[:,None];return i,v
def midsym(X,W):   # 가운데 점은 좌우 같게
    m=X[:,0]<1e-5;W[m]=(W[m]+W[m][:,FL])/2;return W
