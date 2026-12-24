"""다발들을 점토처럼 하나로 녹여 붙인다: 다발마다 부호 거리장 → 부드러운 합집합 → 사각형 면(surface nets)"""
import os,numpy as np,igl
from scipy.ndimage import gaussian_filter as G3,map_coordinates as mc
from flow import *
import flow
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def clay(out,hl,bl,h=None,field=None,groups=None,kb=.009,kc=.004):
    h=h or float(os.environ.get('VOX','.0055'));lo=np.array([-.62,.52,-.58]);hi=np.array([.62,1.46,.58]);n=np.ceil((hi-lo)/h).astype(int);ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]
    # 바탕: 두피에서 떠 있는 얇은 껍질
    P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3).astype(np.float64)-hd.HO;r=np.linalg.norm(P,axis=1);I=np.nonzero((r>.30)&(r<.62))[0];p=P[I];d=p/r[I][:,None];az=np.degrees(np.arctan2(d[:,0],d[:,2]));el=np.degrees(np.arcsin(np.clip(d[:,1],-1,1)));e0=hl(az) if hl else el*0;RR=R(d);up=np.maximum(el-e0,0)
    if field is None:
        lf=np.zeros(len(I));q=100000
        for i in range(0,len(I),q):lf[i:i+q]=bl(az[i:i+q],up[i:i+q])
        f=np.maximum(np.maximum(r[I]-(RR+lf),RR-.030-r[I]),np.radians(e0-el)*r[I]*.8)
    else:f=field(p,r[I],d)
    F=np.full(len(P),.2);F[I]=f;F=F.reshape(n);K=np.zeros(n,np.int16);best=F.copy();ls=[l for l in LK if 'nt' in l]
    Fb=F.copy();Fc=np.full(n,.2);Bk=best.copy()
    for i,l in enumerate(ls):
        orient(l);V=l['V'];Q=l['Q'];T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);a=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1);T=T[a>1e-11]
        i0=np.maximum(np.floor((V.min(0)-lo)/h).astype(int)-4,0);i1=np.minimum(np.ceil((V.max(0)-lo)/h).astype(int)+5,n);g=np.stack(np.meshgrid(*[ax[j][i0[j]:i1[j]] for j in range(3)],indexing='ij'),-1).reshape(-1,3)
        S=np.asarray(igl.signed_distance(g,V.astype(float),T.astype(np.int64),igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]).reshape(*(i1-i0));sl=tuple(slice(a,b) for a,b in zip(i0,i1))
        k=LK.index(l) if False else i+1;top=l['grp']==6
        if top:Fc[sl]=smin(Fc[sl],S,kc)
        else:Fb[sl]=smin(Fb[sl],S,kb)
        w=S<Bk[sl];Bk[sl]=np.where(w,S,Bk[sl]);K[sl]=np.where(w,k,K[sl])
    F=smin(Fb,Fc,kc)
    from scipy.ndimage import label,binary_dilation
    hr=np.linalg.norm(np.stack(np.meshgrid(*ax,indexing='ij'),-1)-hd.HO,axis=-1);sk=np.ones(F.size,bool);rr=hr.ravel();J=np.nonzero((rr>.28)&(rr<.56))[0];sk[J]=rr[J]<R(P[J]/rr[J][:,None])-.004;sk[rr>=.56]=False
    lb,_=label((F>0)&~sk.reshape(n));cav=(F>0)&~sk.reshape(n)&(lb!=lb[0,0,0]);F=np.where(cav,-.002,F);print('메운 빈칸',cav.sum())      # 밖에서 닿지 않는 빈틈은 채운다
    F=G3(F,.55 if h>.0075 else 1.0)
    # surface nets: 칸마다 점 하나, 표면을 지나는 모서리마다 사각형 하나
    s=F<0;c=np.zeros(np.array(n)-1,int);acc=np.zeros((*(n-1),3));cnt=np.zeros(n-1)
    off=[(a,b,cc) for a in(0,1) for b in(0,1) for cc in(0,1)]
    v=lambda o:F[o[0]:n[0]-1+o[0],o[1]:n[1]-1+o[1],o[2]:n[2]-1+o[2]]
    for o in off:
        for j in range(3):
            if o[j]:continue
            o2=list(o);o2[j]=1;a,b=v(o),v(o2);x=(a<0)!=(b<0);t=np.where(x,a/np.where(x,a-b,1),0)
            for m in range(3):acc[...,m]+=np.where(x,(t if m==j else o[m]),0)
            cnt+=x
    act=cnt>0;idx=-np.ones(act.shape,int);idx[act]=np.arange(act.sum());ce=np.argwhere(act);V=lo+h*(ce+acc[act]/cnt[act][:,None])
    Qs=[]
    for j in range(3):
        a=F[tuple(slice(0,-1) if m==j else slice(1,-1) for m in range(3))]<0;b=F[tuple(slice(1,None) if m==j else slice(1,-1) for m in range(3))]<0;E=np.argwhere(a!=b);sg=a[a!=b]
        u,w=[(1,2),(2,0),(0,1)][j];E=E.copy();E[:,u]+=1;E[:,w]+=1;D=np.eye(3,dtype=int)
        q=np.stack([idx[tuple((E-D[u]-D[w]).T)],idx[tuple((E-D[w]).T)],idx[tuple(E.T)],idx[tuple((E-D[u]).T)]],1);q[~sg]=q[~sg][:,::-1];Qs.append(q)
    Q=np.concatenate(Qs);assert (Q>=0).all()
    gr=np.stack(np.gradient(F),-1);sm=lambda A,X:np.stack([mc(A[...,m],((X-lo)/h).T,order=1) for m in range(3)],1) if A.ndim==4 else mc(A,((X-lo)/h).T,order=1)
    for _ in range(3):   # 표면으로 다시 붙이며 고르게
        nb=np.zeros_like(V);k=np.zeros(len(V))
        for a,b in((0,1),(1,2),(2,3),(3,0)):np.add.at(nb,Q[:,a],V[Q[:,b]]);np.add.at(nb,Q[:,b],V[Q[:,a]]);np.add.at(k,Q[:,a],1);np.add.at(k,Q[:,b],1)
        V=.5*V+.5*nb/k[:,None];g=sm(gr,V);g_=np.linalg.norm(g,axis=1)[:,None]+1e-9;V-=g/g_*np.clip(sm(F,V)[:,None]*h/ g_ ,-h*.5,h*.5)*(1/h)*1.0 if False else (g/g_)*np.clip(sm(F,V)/ (g_[:,0]/h),-h*.6,h*.6)[:,None]
    # 두피 속·보이지 않는 안쪽 면은 버린다
    p=V-hd.HO;rr=np.linalg.norm(p,axis=1);ins=rr<R(p/rr[:,None])+.0012;Q=Q[~ins[Q].all(1)]
    N=nrm(sm(np.stack(np.gradient(G3(F,.5)),-1),V));lap=sm(G3(F,1.2,order=(2,0,0))+G3(F,1.2,order=(0,2,0))+G3(F,1.2,order=(0,0,2)),V)/h     # +: 볼록, -: 골
    kk=K[tuple(np.clip(np.round((V-lo)/h).astype(int),0,np.array(n)-1).T)];use=np.zeros(len(V),bool);use[Q.ravel()]=1;mp=np.cumsum(use)-1;V,N,lap,kk=V[use],N[use],lap[use],kk[use];Q=mp[Q]
    H,hq,_=hd.head(12);T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);Va=np.concatenate([V,H]);Fa=np.concatenate([T,hq[:,[0,1,2]]+len(V),hq[:,[0,2,3]]+len(V)]);AO=np.asarray(igl.ambient_occlusion(Va,Fa.astype(np.int64),V+N*.004,N,256)).ravel()
    E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]);dg=np.bincount(E.ravel(),minlength=len(V))
    def sth(x,m):
        for _ in range(m):y=np.zeros(len(V));np.add.at(y,E[:,0],x[E[:,1]]);np.add.at(y,E[:,1],x[E[:,0]]);x=.5*x+.5*y/np.maximum(dg,1)
        return x
    hid=AO>.992;Q=Q[~hid[Q].all(1)];T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);AO=sth(np.where(hid,.8,AO),4);cv=sth(np.clip(lap,-1,1),1);names=np.array(['바탕(짧게 친 옆·뒤)']+[l['name'] for l in ls]);layer=np.array([-1]+[l['grp'] for l in ls])
    np.savez(out,names=names,layer=layer,V=V,F=T,Q=Q,N=N,T=np.full(len(V),.5),U=np.zeros(len(V)),G=layer[kk],K=kk,AO=AO,cv=cv);print('점',len(V),'삼각형',len(T),'골/볼록',np.percentile(cv,[2,20,50,80,98]).round(3))
