import json,base64,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,pickle,sys
from scipy.spatial import cKDTree
D=json.load(open('/home/claude/new/data.json'));G=json.load(open('/tmp/gd.json'));PK=json.load(open('/home/claude/float/tools/3d/char/pack.json'))
d=lambda m,k,t:np.frombuffer(base64.b64decode(m[k]),t)
LEGD=.018
def old(g,leg=True):
    P=np.array(g['p']).reshape(-1,3);J=np.array(g['j']).reshape(-1,4);W=np.array(g['w']).reshape(-1,4);l=np.where((J>=13)&(J<=22),W,0).sum(1);P=P.copy();P[:,2]+=LEGD*l-.094
    D_=np.zeros((len(P),27));
    for k in range(4):np.add.at(D_,(np.arange(len(P)),J[:,k]),W[:,k])
    return P,np.array(g['i']).reshape(-1,3),D_/D_.sum(1)[:,None]
NM=D['new']['m'];b=NM['body'];X=d(b,'p','<i2').reshape(-1,3)/20000;XF=d(b,'i','<u2').reshape(-1,3).astype(int);XJ=d(b,'j','u1').reshape(-1,4);XW=d(b,'w','u1').reshape(-1,4)/255
XA=np.zeros((len(X),23))
for k in range(4):np.add.at(XA,(np.arange(len(X)),XJ[:,k]),XW[:,k])
def nrm(P,F):
    n=np.zeros_like(P);t=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for k in range(3):np.add.at(n,F[:,k],t)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
OB=np.array([x['o'] for x in PK['bones']])-[0,0,.094];NB=np.array([x['o'] for x in D['new']['bones']])
O,OF,OA=old(G['B:없음/없음'])
for i in range(13,19):OB[i,2]+=LEGD
if __name__=='__main__':
    # 용접, 머리 뺌
    q=np.round(O*2e4).astype(int);_,ix,iv=np.unique(q,axis=0,return_index=True,return_inverse=True);iv=iv.ravel();P=O[ix];A=OA[ix];F=iv[OF];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    nk=lambda P,A:(A[:,4]<.5)&(P[:,1]<.535)
    keep=nk(P,A);F=F[keep[F].all(1)];us=np.unique(F);mp=-np.ones(len(P),int);mp[us]=np.arange(len(us));P=P[us];A=A[us];F=mp[F]
    n=len(P);print('verts',n)
    # 첫 자리
    hand=lambda s:np.array([.2592*s,.2893,0])
    I0=np.zeros_like(P);W0=np.zeros(n)
    def put(w,Y):
        global I0,W0;I0+=w[:,None]*Y;W0+=w
    # 몸통: 높이 대응 + 단면 배율
    yo=[.13,.165,.238,.318,.42,.462,.495,.535];yn=[.13,.178,.268,.352,.43,.500,.545,.590]
    from numpy import interp as ip
    sx=ip(P[:,1],[.2,.32,.42,.48,.535],[.74,.80,.95,.95,.92]);sz=ip(P[:,1],[.2,.32,.42,.48,.535],[.78,.84,.86,.95,.95])
    T=np.stack([P[:,0]*sx,ip(P[:,1],yo,yn),P[:,2]*sz+.003],1);put(A[:,[0,1,2,3,4,5,9]].sum(1),T)
    for s,ar,lg,pt,dl in((1,(6,7,8),(13,14,15),23,25),(-1,(10,11,12),(16,17,18),24,26)):
        o0,n0=OB[ar[0]],NB[6 if s>0 else 10];oh=np.array([.261*s,.28974,-.0047]);nh=hand(s);do=oh-o0;dn=nh-n0;lo,ln=np.linalg.norm(do),np.linalg.norm(dn);do/=lo;dn/=ln
        v=P-o0;t=v@do;r=v-t[:,None]*do;put(A[:,ar].sum(1)+A[:,pt]+A[:,dl],n0+(t*ln/lo)[:,None]*dn+r*.86)
        cx=ip(P[:,1],[0,.12,.24],[.0962,.0953,.095])*s;ncx=ip(P[:,1],[0,.12,.24],[.0725,.062,.0600])*s
        L=np.stack([ncx+(P[:,0]-cx)*.78,ip(P[:,1],[-.009,.058,.148,.238,.3],[-.0019,.066,.170,.268,.335]),(P[:,2]+.017)*.80+.004],1);put(A[:,lg].sum(1),L)
    I0/=W0[:,None]
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);E=np.unique(np.sort(E,1),axis=0);m=len(E)
    B=sp.csr_matrix((np.r_[np.ones(m),-np.ones(m)],(np.r_[np.arange(m)]*1 if 0 else np.r_[np.arange(m),np.arange(m)],np.r_[E[:,0],E[:,1]])),(m,n))
    # 목표 겉면 표본
    XN=nrm(X,XF);rg=np.random.default_rng(1);ar=np.linalg.norm(np.cross(X[XF[:,1]]-X[XF[:,0]],X[XF[:,2]]-X[XF[:,0]]),axis=1);f=rg.choice(len(XF),160000,p=ar/ar.sum());u=rg.random((160000,2));u=np.where(u.sum(1)[:,None]>1,1-u,u);w=np.c_[1-u.sum(1),u]
    S=(X[XF[f]]*w[:,:,None]).sum(1);SN=(XN[XF[f]]*w[:,:,None]).sum(1);SA=(XA[XF[f]]*w[:,:,None]).sum(1);tr=cKDTree(S)
    gl=lambda A:np.stack([A[:,[6,7,8]].sum(1),A[:,[10,11,12]].sum(1),A[:,[13,14,15]].sum(1),A[:,[16,17,18]].sum(1)],1)
    V=I0.copy();SG=gl(SA)
    # 좌우 대칭 짝
    td=cKDTree(P);mir=td.query(P*[-1,1,1])[1]
    for it,lam in enumerate([40,40,20,20,10,10,6,6,4,4,3,3,2,2,1.5,1.5,1,1,1,1]):
        N=nrm(V,F);dd,ii=tr.query(V,k=24);dt=(SN[ii]*N[:,None]).sum(2);af=np.abs(gl(A)[:,None]-SG[ii]).sum(2)
        c=dd**2+(1-dt)*.0012+af*.0010;j=c.argmin(1);C=S[ii[np.arange(n),j]];ok=dt[np.arange(n),j]>.3
        # 접선 미끄러짐 허용: 점-면 위주
        K=SN[ii[np.arange(n),j]];wd=ok*1.
        R=B@V if it>10 else B@I0
        if it>10:R=.5*(B@I0)+.5*R
        # 풀기: 점-점(.15) + 점-면(1)
        rows=[];M=sp.kron(B.T@B*lam,sp.identity(3)).tocsr();rh=(B.T@R*lam).ravel()
        Q=(wd[:,None,None]*(K[:,:,None]*K[:,None,:]+.12*np.eye(3)))
        r=np.repeat(np.arange(n)*3,9).reshape(n,3,3)+np.arange(3)[None,:,None];cc=np.repeat(np.arange(n)*3,9).reshape(n,3,3)+np.arange(3)[None,None,:]
        M=M+sp.csr_matrix((Q.ravel(),(r.ravel(),cc.ravel())),(3*n,3*n))+sp.identity(3*n)*1e-6
        rh=rh+np.einsum('nij,nj->ni',Q,C).ravel()+1e-6*V.ravel()
        V=sl.spsolve(M.tocsc(),rh).reshape(-1,3);V=(V+V[mir]*[-1,1,1])/2
        if it%4==3:print(it,lam,'면거리 평균 %.4f 95%% %.4f 최대 %.4f'%(np.abs(((V-C)*K).sum(1)[ok]).mean(),np.quantile(np.abs(((V-C)*K).sum(1)[ok]),.95),np.abs(((V-C)*K).sum(1)[ok]).max()),'짝없음',(~ok).sum())
    l0=np.linalg.norm(B@I0,axis=1);l1=np.linalg.norm(B@V,axis=1);print('모서리 늘어남',np.quantile(l1/(l0+1e-9),[.01,.05,.5,.95,.99]).round(2))
    dd,ii=tr.query(V,k=6);NA=SA[ii].mean(1)
    pickle.dump(dict(P=P,A=A,F=F,V=V,NA=NA,I0=I0),open('/tmp/reg.pkl','wb'))
