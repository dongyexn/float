from c3 import *
import b5
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def orient2(m,skip=()):# 한 덩어리는 통째로 한 방향
    F=seen(m,420);I=m['I'];n=len(m['P']);a=np.r_[I[:,0],I[:,1]];b=np.r_[I[:,1],I[:,2]];_,lb=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)),directed=False);t=lb[I[:,0]]
    # 덩어리 안의 감긴 방향부터 맞춘다
    from collections import defaultdict,deque
    E=defaultdict(list)
    for q,(x,y,z) in enumerate(I):
        for u_,v_ in((x,y),(y,z),(z,x)):E[(min(u_,v_),max(u_,v_))].append((q,u_<v_))
    sg=np.zeros(len(I),int);nb=[[] for _ in I]
    for l in E.values():
        if len(l)==2:(p,s),(q,r)=l;nb[p].append((q,s==r));nb[q].append((p,s==r))
    part=np.zeros(len(I),int);c=0
    for q0 in range(len(I)):
        if sg[q0]:continue
        sg[q0]=1;c+=1;part[q0]=c;Q=deque([q0])
        while Q:
            q=Q.popleft()
            for r,opp in nb[q]:
                if not sg[r]:sg[r]=-sg[q] if opp else sg[q];part[r]=c;Q.append(r)
    v=(F[:,0]-F[:,1])*sg;S=np.bincount(part,v);k=np.where(S[part]>=0,1,-1)*sg;I2=I.copy();fl=k<0;I2[fl]=I2[fl][:,::-1]
    f3=fn(m['P'],I2);vN=np.zeros_like(m['P'])
    for j in range(3):np.add.at(vN,I2[:,j],f3)
    vN=un(vN);z=(vN*m['N']).sum(1)<.35;N=m['N'].copy();N[z]=un(vN[z]+.35*un(m['P'][z]-C));print('뒤집은 면',fl.sum(),'방향 고친 점',z.sum());return dict(m,I=I2,N=N)
def lift(m,order,mx=.007,top=.0018,reach=5.):# 위 가닥 테두리가 아래 가닥보다 낮으면 그 위로 살짝 올린다
    m=dict(m,P=m['P'].copy())
    for i in range(len(order)-2,-1,-1):
        U=order[i];b=rim(m,U[:1])
        if not len(b):continue
        P=m['P'][b]-C;r=np.linalg.norm(P,axis=1);d=un(P);x=rad(m,[L[0] for L in order[i+1:]],d,0.);hi=rad(m,[L[0] for L in order[:i]],d,0.) if i else np.full(len(b),-1.)
        g=np.where((x>0)&(x-r<mx)&(hi<0),np.maximum(0,x+top-r),0.)      # 더 위 가닥에 가린 테두리는 둔다
        if g.max()<=0:continue
        k=cKDTree(d);J=k.query_ball_point(d,np.radians(4.));g=np.array([g[j].max() for j in J]);J=k.query_ball_point(d,np.radians(5.));g=np.array([g[j].mean() for j in J])*np.where(hi<0,1.,0.)
        v=np.nonzero(np.isin(m['K'],U))[0];Q=m['P'][v]-C;rq=np.linalg.norm(Q,axis=1);dq=un(Q);ds,ix=k.query(dq,k=3);w=1/(ds+1e-4);G_=(g[ix]*w).sum(1)/w.sum(1)*ss(reach,.3,np.degrees(ds[:,0]));m['P'][v]=C+dq*(rq+G_)[:,None];print('올림',U[0],'최대 %.4f'%G_.max(),'점',(G_>2e-4).sum())
    return m
def own(m,order):# 옆벽이 제 윗면을 뚫지 않게
    m=dict(m,P=m['P'].copy())
    for U in order:
        if len(U)<2:continue
        b=rim(m,U[:1]);v=np.nonzero(np.isin(m['K'],U[1:]))[0]
        if not len(b) or not len(v):continue
        far=cKDTree(m['P'][b]).query(m['P'][v])[0]>2e-4;v=v[far];Q=m['P'][v]-C;r=np.linalg.norm(Q,axis=1);d=un(Q);x=rad(m,U[:1],d,0.);h=(x>0)&(r>x-.002);r[h]=x[h]-.002;m['P'][v]=C+d*r[:,None]
    return m
def fair(m,order,it=8,only=None):# 윗면 높이의 급한 꺾임을 편다(가닥의 큰 결은 남긴다). 옆벽은 테두리를 따라간다
    from scipy.sparse import coo_matrix,diags
    m=dict(m,P=m['P'].copy())
    for U in order:
        if only and U[0] not in only:continue
        T=m['I'][m['K'][m['I'][:,0]]==U[0]];v=np.unique(T)
        if len(v)<20:continue
        mp=np.full(len(m['P']),-1);mp[v]=np.arange(len(v));t=mp[T];e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);b=np.zeros(len(v),bool);bb=mp[rim(m,U[:1])];b[bb]=True
        ec=np.sort(e,1);q,c=np.unique(ec,axis=0,return_counts=True);bd=q[c==1];inn=q[~b[q].any(1)|True];inn=inn
        A=coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,0]])),shape=(len(v),)*2).tolil();A[b]=0;A=A.tocsr()+coo_matrix((np.ones(len(bd)*2),(np.r_[bd[:,0],bd[:,1]],np.r_[bd[:,1],bd[:,0]])),shape=(len(v),)*2).tocsr()
        P=m['P'][v]-C;r=np.linalg.norm(P,axis=1);d=un(P);s=skin(d);h=r-s;D=1/np.maximum(np.asarray(A.sum(1)).ravel(),1);x=h.copy()
        for _ in range(it):x=x+.5*(D*(A@x)-x);x=x-.52*(D*(A@x)-x)
        for _ in range(2):x=x+.5*(D*(A@x)-x)
        g=np.clip(x-h,-.005,.005);m['P'][v]=C+d*(s+np.maximum(h+g,.0006))[:,None]
        w=np.nonzero(np.isin(m['K'],U[1:]))[0]
        if len(w) and b.any():
            k=cKDTree(d[b]);Q=m['P'][w]-C;rq=np.linalg.norm(Q,axis=1);dq=un(Q);ds,ix=k.query(dq,k=2);ww=1/(ds+1e-5);G_=(g[b][ix]*ww).sum(1)/ww.sum(1)*ss(8.,1.5,np.degrees(ds[:,0]));m['P'][w]=C+dq*(rq+G_)[:,None]
    return m
def whorl(m,az=180.,el=80.5,r0=6.2,r1=11.5,na=96,nr=26):# 정수리: 가닥 뿌리가 모이는 작은 구멍만 매끈한 한 장으로 덮는다
    c=dirv(az,el);u_=un(np.cross([1.,0,0],c));v_=np.cross(c,u_);th=np.linspace(0,2*np.pi,na+1)[:-1];rho=np.r_[0,np.linspace(.7,r1,nr)];R_,T_=np.meshgrid(np.radians(rho),th,indexing='ij');d=c*np.cos(R_)[...,None]+(u_*np.cos(T_)[...,None]+v_*np.sin(T_)[...,None])*np.sin(R_)[...,None]
    Ks=[k for k in sorted(set(m['K'].tolist())) if k!=14];o=rad(m,Ks,d.reshape(-1,3),.4).reshape(R_.shape);t=rho[:,None]
    # 바깥 고리들의 낮은 차수만 받아 안으로 채운다
    J=np.nonzero(rho>=r0)[0];B=np.concatenate([np.ones((na*len(J),1))]+[((np.repeat(rho[J],na)/r1)**k)[:,None]*np.c_[np.cos(k*np.tile(th,len(J))),np.sin(k*np.tile(th,len(J)))] for k in range(1,7)]+[((np.repeat(rho[J],na)/r1)**2)[:,None]],1);q=np.linalg.lstsq(B.T@B+np.eye(B.shape[1])*.05,B.T@o[J].ravel(),rcond=None)[0]
    Rr=np.repeat(rho,na);Bq=np.concatenate([np.ones((len(Rr),1))]+[((Rr/r1)**k)[:,None]*np.c_[np.cos(k*np.tile(th,nr+1)),np.sin(k*np.tile(th,nr+1))] for k in range(1,7)]+[((Rr/r1)**2)[:,None]],1);y=(Bq@q).reshape(R_.shape)
    up=np.maximum((o-y)[rho<r0+.6].max(),0)+.0012;print('덮개 올림 %.4f'%up);y=y+up*(1-np.clip(t/(r0+2.2),0,1)**2)
    os=gaussian_filter(np.where(t<5.5,y,o),(1.5,2.),mode=('nearest','wrap'));tg=np.minimum(y,os-.0055);r=y+(tg-y)*ss(r0,r1-.8,t)
    P=C+d*r[...,None];I=[];X=lambda a,b_:a*na+b_%na
    for a in range(nr):
        for b_ in range(na):
            q=[X(a,b_),X(a+1,b_),X(a+1,b_+1),X(a,b_+1)]
            if a:I.append([q[0],q[1],q[2]]);I.append([q[0],q[2],q[3]])
            else:I.append([0,q[1],q[2]])
    P=P.reshape(-1,3);T=np.array(I);f=fn(P,T);T=T[:,::-1] if (f*(P[T].mean(1)-C)).sum()<0 else T;f=fn(P,T);N=np.zeros_like(P)
    for k_ in range(3):np.add.at(N,T[:,k_],f)
    N[1:na]=N[0];N=un(N);near=cKDTree(m['P'][m['P'][:,1]>1.3]);sel=np.nonzero(m['P'][:,1]>1.3)[0]
    # 가장자리는 이웃 가닥의 면 방향·밝기·결에 맞춘다
    ok=np.array([k_ in(0,1,2,3,4,5,6,9,11) for k_ in m['K'][sel]]);near=cKDTree(m['P'][sel[ok]]);ds,ix=near.query(P,k=6);w=1/(ds+2e-3)**2;w/=w.sum(1)[:,None];src=sel[ok][ix];tt=np.repeat(rho/r1,na);s_=ss(.35,.8,tt)[:,None];N=un(N*(1-s_)+un((m['N'][src]*w[...,None]).sum(1))*s_);A=(m['A'][src]*w).sum(1);A=np.where(tt<.05,A.mean(),A);A=gaussian_filter(A.reshape(nr+1,na),(1.5,3),mode=('nearest','wrap')).ravel();U=(m['U'][src]*w[...,None]).sum(1);U=np.c_[gaussian_filter(U[:,0].reshape(nr+1,na),(1,2),mode=('nearest','wrap')).ravel(),gaussian_filter(U[:,1].reshape(nr+1,na),(1,2),mode=('nearest','wrap')).ravel()]
    return dict(P=P,N=N,I=T,U=U,S=np.zeros(len(P)),A=np.maximum(A,200))
