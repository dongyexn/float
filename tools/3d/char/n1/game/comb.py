"""뒷머리 가닥 고르기(2026-12-24 사용자: 뒷머리 눌린 자국·구김): 가닥마다 세로줄(같은 u)을 따라 면 방향과 두피에서 뜬 높이를 매끈하게 다시 잇는다. 앞·윗머리는 그대로"""
import numpy as np
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def loess(x,Y,s):
    """가까운 점에 무게를 둔 직선 맞춤(끝에서도 기울기가 산다)"""
    O=np.empty_like(Y)
    for i,x0 in enumerate(x):
        w=np.exp(-.5*((x-x0)/s)**2);d=x-x0;a=w.sum();b=(w*d).sum();c=(w*d*d).sum();D=a*c-b*b;y0=(w[:,None]*Y).sum(0);y1=((w*d)[:,None]*Y).sum(0);O[i]=(c*y0-b*y1)/D if D>1e-9 else y0/a
    return O
def comb(P,N,uv,k,sn=.20,sp=.13,edge=.006,log=True):
    P=P.copy();N=N.copy();C=np.array([0,.95,.06]);cnt=0;mv=0
    for s in np.unique(k):
        if s<2:continue
        I=np.where(k==s)[0];U=np.round(uv[I,0],3)
        if len(np.unique(np.round(uv[I],3),axis=0))<len(I)*.97:continue          # 겉면만(옆·아랫면은 같은 자리 점이 겹친다)
        for u in np.unique(U):
            J=I[U==u];J=J[np.argsort(uv[J,1])]
            if len(J)<6:continue
            v=uv[J,1];d=P[J]-C;r=np.linalg.norm(d,axis=1);dn=d/r[:,None];w=ss(.16,.0,P[J,2])*ss(.25,.45,v)*ss(1.34,1.18,P[J,1])
            if w.max()<=0:continue
            n2=loess(v,N[J],sn);n2/=np.linalg.norm(n2,axis=1)[:,None];n=N[J]*(1-w[:,None])+n2*w[:,None];N[J]=n/np.linalg.norm(n,axis=1)[:,None]
            r2=loess(v,r[:,None],sp)[:,0];dr=np.clip(r2-r,-.006,.006)*w-edge*ss(.88,.99,np.abs(2*u-1))*w;P[J]=C+dn*(r+dr)[:,None];cnt+=len(J);mv=max(mv,np.abs(dr).max())
    if log:print('뒷머리 고름',cnt,'점, 최대 이동',round(float(mv),4))
    return P,N
def low(P,N,uv,s=.055,y0=.90,y1=.80,vmax=None,log=True):
    """밑머리(가닥이 아닌 바탕) 아래쪽 면 방향의 얼룩을 편다: 가까운 점끼리 무게 평균. 끝에서 안으로 말리는 테두리는 뺀다"""
    N=N.copy();C=np.array([0,.95,.06]);d=P-C;d/=np.linalg.norm(d,axis=1)[:,None];out=(N*d).sum(1)
    J=np.where((P[:,2]<.20)&(P[:,1]<y0+.12)&(out>.35)&((uv[:,1]<vmax) if vmax else True))[0]
    w=ss(y0,y1,P[J,1])*ss(.17,.06,P[J,2]);X=P[J];M=np.empty((len(J),3))
    for i in range(len(J)):q=np.exp(-.5*((X-X[i])**2).sum(1)/s**2);M[i]=(q[:,None]*N[J]).sum(0)
    M/=np.linalg.norm(M,axis=1)[:,None];n=N[J]*(1-w[:,None])+M*w[:,None];N[J]=n/np.linalg.norm(n,axis=1)[:,None]
    if log:print('밑머리 고름',int((w>0).sum()),'점, 최대 각',round(float(np.degrees(np.arccos(np.clip((n/np.linalg.norm(n,axis=1)[:,None]*N[J]).sum(1),-1,1)).max())),1))
    return N
def short(P,N,uv,k,ids,s,v0=.50):
    """가닥 길이 줄이기: 원래 가닥 겉면 위에서 끝을 새로 자른다. 자리(방향)는 원래 면의 (u',g(v)), 두피에서 뜬 높이는 원래 (u,v) — v0 위쪽은 한 점도 안 움직이고, 울거나 뜨지 않는다. ids: 겉면 번호(다음 번호가 옆·아랫면)"""
    from scipy.interpolate import RBFInterpolator as RB,RegularGridInterpolator as RG
    P0=P.copy();P=P.copy();N=N.copy();C=np.array([0,.95,.06]);b=(k<2)&(P0[:,2]<.15)&(uv[:,1]<.965);d=P0[b]-C;r=np.linalg.norm(d,axis=1);d/=r[:,None]
    _,ix=np.unique(np.round(d*25).astype(int),axis=0,return_index=True);S=RB(d[ix],r[ix],smoothing=1e-4)
    un=lambda X:X/np.linalg.norm(X,axis=-1,keepdims=True);sr=lambda X:S(un(X-C))
    for a in ids:
        J=np.where(k==a)[0];U=np.unique(np.round(uv[J,0],3));V=np.unique(np.round(uv[J,1],3));g3=np.full((len(V),len(U)),-1)
        for j in J:g3[np.abs(V-uv[j,1]).argmin(),np.abs(U-uv[j,0]).argmin()]=j
        assert (g3>=0).all(),(a,(g3<0).sum())
        X=P0[g3];M=N[g3];pos=RG((V,U),X);nor=RG((V,U),M);W=np.linalg.norm(X[:,0]-X[:,-1],axis=1)
        t=ss(v0,1,V);g=np.where(V>v0,v0+(V-v0)*(1-(1-s)*t),V);w=np.clip(W/np.maximum(np.interp(g,V,W),1e-6),0,1);w=np.where(V>v0,w,1)
        vv=np.repeat(g[:,None],len(U),1);uu=.5+(U[None]-.5)*w[:,None];uu=np.clip(uu,U[0],U[-1]);q=np.stack([vv,uu],-1).reshape(-1,2)
        D=pos(q);h=np.linalg.norm(X-C,axis=-1).ravel()-sr(X.reshape(-1,3));Y=(C+un(D-C)*(sr(D)+h)[:,None]).reshape(X.shape);Y[V<=v0]=X[V<=v0]
        P[g3]=Y;m=un(nor(np.stack([vv,np.repeat(U[None],len(V),0)],-1).reshape(-1,2))).reshape(X.shape);m[V<=v0]=M[V<=v0];N[g3]=m
        for j in np.where(k==a+1)[0]:
            i=np.abs(V-uv[j,1]).argmin();c=((X[i]-P0[j])**2).sum(1).argmin();P[j]=P0[j]+Y[i,c]-X[i,c]
        print('가닥',a,'끝',X[-1].mean(0).round(3),'→',Y[-1].mean(0).round(3))
    return P,N
def fuse(P,N,uv,k,ao,v0=.12,v1=.60,ids=range(26,46),s=.07,dv=.21):
    """정수리에서 가닥이 서서히 갈라지게: 위쪽(v0까지)은 이웃 가닥이 같은 면 방향(자리만의 함수)·같은 밝기를 써서 만나는 선이 안 보이고, v1까지 내려가며 제 결이 나타난다. 돌려주는 값: 면 방향·무늬 자리·그늘"""
    N=N.copy();uv=uv.copy();ao=ao.astype(float).copy();C=np.array([0,.95,.06]);J=np.where(np.isin(k,list(ids)))[0];v=uv[J,1];w=ss(v1,v0,v)*ss(.20,.02,P[J,2])
    L=np.where((k>=2)&(k%2==0)&(P[:,1]>1.05)&(P[:,2]<.25)&((N*(P-C)).sum(1)>.2))[0];I=J[w>0];M=np.empty((len(I),3))
    for a,j in enumerate(I):
        d2=((P[L]-P[j])**2).sum(1);q=np.exp(-.5*d2/s**2);M[a]=(q[:,None]*N[L]).sum(0)
    M/=np.linalg.norm(M,axis=1)[:,None];W=w[w>0][:,None];n=N[I]*(1-W)+M*W;N[I]=n/np.linalg.norm(n,axis=1)[:,None]
    wz=ss(.20,.02,P[I,2]);uv[I,1]-=dv*np.interp(uv[I,1],[0,.38,.80,1],[0,1,0,0])*wz;uv[I,0]=.5+(uv[I,0]-.5)*(1-.22*W[:,0]);ao[I]=ao[I]*(1-W[:,0])+255*.97*W[:,0];return N,uv,np.clip(np.round(ao),0,255).astype('u1')
CR=np.array([0,1.468,.070])          # 가마(정수리에서 가닥이 모이는 한 점)
def crown(P,uv,k,ids=range(24,56),base=.016,dip=.007):
    """가닥 시작점을 가마 한 점으로 모으고, 그 밑 바탕은 안으로 내려 틈으로 비치지 않게. 가마는 아주 얕게 팬다"""
    P=P.copy();C=np.array([0,.95,.06]);v=uv[:,1]
    for s in ids:
        J=np.where(k==s)[0]
        if len(J)==0:continue
        o=CR-P[J][v[J]<v[J].min()+.002].mean(0);o[1]-=.0015*(s%2);P[J]+=o*ss(.16,0,v[J])[:,None]
    rho=np.hypot(P[:,0]-CR[0],P[:,2]-CR[2]);top=P[:,1]>1.30;d=P-C;r=np.linalg.norm(d,axis=1)[:,None]
    P-=d/r*(np.where(k<2,base*ss(.24,.10,rho),dip*np.exp(-(rho/.045)**2)*(k>=24))*top)[:,None];return P
def fuse2(P,N,uv,k,ao,v0=.12,v1=.60,s=.07,dv=.21,A=.0095,ga=.12,rf=(.24,.09),gw=.08,sp=(.02,.075)):
    """정수리에서 가닥이 서서히 갈라지게(fuse를 고쳐 씀): 가마 둘레는 모든 가닥이 자리만의 함수인 면 방향·그늘을 쓴다. 그 함수에 가닥 가운데 줄 사이마다 얕은 골을 넣어 이음 없이 결이 보인다"""
    N=N.copy();uv=uv.copy();ao=ao.astype(float).copy();C=np.array([0,.95,.06]);v=uv[:,1].copy();rho=np.hypot(P[:,0]-CR[0],P[:,2]-CR[2]);lid=(k>=24)&(k%2==0);bk=(k>=26)&(k<46)
    wb=ss(v1,v0,v)*ss(.20,.02,P[:,2])*bk;w=np.maximum(wb,ss(rf[0],rf[1],rho)*(k>=24)*(P[:,1]>1.36));I=np.where(w>0)[0]
    cl=[]
    for a in range(24,56,2):
        J=np.where(k==a)[0];V=np.unique(v[J].round(3));c=np.array([P[J][np.abs(v[J]-x)<.002].mean(0) for x in V]);t=np.linspace(0,1,120);cl.append(np.stack([np.interp(t,V,c[:,i]) for i in range(3)],1))
    def groove(X):
        D=np.stack([np.sqrt(((X[:,None]-c[None])**2).sum(2).min(1)) for c in cl],1);D.sort(1);q=np.hypot(X[:,0]-CR[0],X[:,2]-CR[2]);return ss(gw,.50,D[:,0]/(D[:,0]+D[:,1]+1e-9))*ss(.03,.14,q)*ss(sp[0],sp[1],D[:,0]+D[:,1])
    L=np.where(lid&(P[:,1]>1.05)&(((N*(P-C)).sum(1))>.2))[0];M=np.empty((len(I),3))
    for a,j in enumerate(I):
        q=np.exp(-.5*((P[L]-P[j])**2).sum(1)/s**2);M[a]=(q[:,None]*N[L]).sum(0)
    M/=np.linalg.norm(M,axis=1)[:,None];e=.012;t1=np.cross(M,[0,0,1.]);t1/=np.linalg.norm(t1,axis=1)[:,None]+1e-9;t2=np.cross(M,t1);X=P[I]
    for t in(t1,t2):M=M+t*((groove(X+t*e)-groove(X-t*e))/(2*e)*A)[:,None]
    M/=np.linalg.norm(M,axis=1)[:,None];W=w[I][:,None];n=N[I]*(1-W)+M*W;N[I]=n/np.linalg.norm(n,axis=1)[:,None]
    J=I[bk[I]];uv[J,1]-=dv*np.interp(v[J],[0,.38,.80,1],[0,1,0,0])*ss(.20,.02,P[J,2])
    J=I[~bk[I]];uv[J,1]=v[J]*(1-.7*w[J]*ss(.5,.2,v[J]))
    uv[I,0]=.5+(uv[I,0]-.5)*(1-.22*W[:,0]);ao[I]=ao[I]*(1-W[:,0])+255*(.98-ga*groove(X))*W[:,0];return N,uv,np.clip(np.round(ao),0,255).astype('u1')
