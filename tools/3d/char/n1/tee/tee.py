"""반팔·긴팔·민소매를 새 몸(N1) 치수로 새로 짠다. 격자(사각형)와 무늬 자리는 그대로, 점의 자리·법선·뼈 가중치는 새로.
목: 좁은 라운드 + 도톰한 목 밴드 / 소매: 팔 둘레의 곧은 통, 끝은 팔과 직각 / 몸통: 곧게 떨어지는 통 / 어깨·겨드랑이: 그 사이를 매끈하게 잇는다"""
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,json,sys,igl
from scipy.spatial import cKDTree
from topo import load,d
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
B=d['반팔티/8875|position'].reshape(-1,3).astype(float);BN=d['반팔티/8875|normal'].reshape(-1,3).astype(float);BJ=d['반팔티/8875|skinIndex'].reshape(-1,4).astype(int);BW=d['반팔티/8875|skinWeight'].reshape(-1,4).astype(float)
hd=(BW*(BJ==4)).sum(1)>.5;sys.path.insert(0,'/home/claude/new/game');import shape;B=shape.body(B);WB=np.zeros((len(B),27));np.add.at(WB,(np.arange(len(B))[:,None],BJ),BW)
import base64;G=json.load(open('/home/claude/float/tools/3d/char/n1game.json'));BF=np.frombuffer(base64.b64decode(G['body']['i']),'<u2').reshape(-1,3).astype(int);BF=BF[~hd[BF].any(1)]
_b,_w=shape.pit(B,BF,WB);B=np.where(hd[:,None],B,_b);WB=np.where(hd[:,None],WB,_w)
BN=np.zeros_like(B)
for _j in range(3):np.add.at(BN,BF[:,_j],np.cross(B[BF[:,1]]-B[BF[:,0]],B[BF[:,2]]-B[BF[:,0]]))
BN=un(BN)
A0=np.array([.1189,.4806,.094]);AD=un(np.array([.0648,-.0772,0.]));AU=np.array([-AD[1],AD[0],0.])     # 팔 축, 위쪽
def top(x,z):      # 몸 윗면 높이(목 둘레)
    V=B[BF];o=np.stack([x,0*x+.9,z],1);r=[];a,b,c=V[:,0],V[:,1],V[:,2]
    for p in o:
        den=(b[:,0]-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(b[:,2]-a[:,2]);u=((p[0]-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(p[2]-a[:,2]))/(den+1e-15);v=((b[:,0]-a[:,0])*(p[2]-a[:,2])-(p[0]-a[:,0])*(b[:,2]-a[:,2]))/(den+1e-15);m=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);r.append((a[:,1]+u*(b[:,1]-a[:,1])+v*(c[:,1]-a[:,1]))[m].max() if m.any() else np.nan)
    r=np.array(r)
    if np.isnan(r).any():print('윗면 빔',np.isnan(r).sum(),x[np.isnan(r)][:3],z[np.isnan(r)][:3]);r=np.where(np.isnan(r),np.nanmean(r),r)
    return r
PM=np.load('/home/claude/new/tee/pose.npz')['M'] if __import__('os').path.exists('/home/claude/new/tee/pose.npz') else None
def vn(X,Q):
    f=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]]);N=np.zeros_like(X)
    for j in range(4):np.add.at(N,Q[:,j],f)
    return un(N)
def raise_fix(X,NN,J,w,Q,W,kind,mi,keep):
    """팔을 든 자세에서 겨드랑이 천을 매끈하게 편 뒤 쉬는 자세로 되돌린다. 면 방향은 여러 자세의 평균"""
    if PM is None or kind=='sleeveless':return X,NN
    n=len(X);S=lambda M:np.einsum('vk,vkab->vab',w,M[J]);ap=lambda B_,P:np.einsum('vab,vb->va',B_[:,:3,:3],P)+B_[:,:3,3]
    L=sp.diags(1/np.asarray(W.sum(1)).ravel())@W-sp.eye(n);Mb=(L.T@L+.06*(-(L+L.T)/2)).tocsr()
    z=np.hypot((np.abs(X[:,0])-.140)/.036,(X[:,1]-.402)/np.where(X[:,1]<.402,.040,.034))<1;z[keep]=False;lim=.009;X0=X.copy();a_=np.where(z)[0];b_=np.where(~z)[0]
    for it in range(6):
        D=np.zeros((n,3));tw=0
        for k_,wt in((0,.30),(1,.15),(2,.20),(3,.20),(4,.15)):
            B_=S(PM[k_]);Y=ap(B_,X);Y2=Y.copy();Y2[a_]=sl.spsolve(Mb[a_][:,a_].tocsc(),-(Mb[a_][:,b_]@Y[b_]));back=np.linalg.solve(B_[:,:3,:3],(Y2-B_[:,:3,3])[:,:,None])[:,:,0];D+=wt*(back-X);tw+=wt
        X=X+D/tw*z[:,None]*.6;d=X-X0;l=np.linalg.norm(d,axis=1)[:,None]+1e-12;X=X0+d*np.minimum(1,lim/l)
        D2,fi_,cp=igl.point_mesh_squared_distance(X[a_],B,BF);nf=un(np.cross(B[BF[fi_,1]]-B[BF[fi_,0]],B[BF[fi_,2]]-B[BF[fi_,0]]));sd=np.sqrt(D2)*np.sign(((X[a_]-cp)*nf).sum(1));bad=sd<.0065;X[a_[bad]]=cp[bad]+nf[bad]*.0068      # 살에서 6.5mm는 띄운다
        X=(X+X[mi]*[-1,1,1])/2
    N=np.zeros((n,3))
    for k_,wt in((0,.38),(1,.17),(2,.15),(3,.15),(4,.15)):
        B_=S(PM[k_]);n_=vn(ap(B_,X),Q);n_*=np.sign((n_*np.einsum('vab,vb->va',B_[:,:3,:3],NN)).sum());N+=wt*un(np.einsum('vba,vb->va',B_[:,:3,:3],n_))
    for _ in range(3):N=np.where(z[:,None],un(un(N)+(sp.diags(1/np.asarray(W.sum(1)).ravel())@W)@un(N)),N)
    print('겨드랑이 옮긴 거리',np.abs(X-X0).max().round(4),z.sum());return X,un(N)
def solve(k,kind):
    P,O,Q,E,A,R=load(k);n=len(P);X=P.copy();fix=np.zeros(n,bool);C=np.array([0,.097])
    # 좌우 짝
    t=cKDTree(O*[-1,1,1]);md,mi=t.query(O);
    # 몸통: 위에서 아래로 곧은 통
    H=R['hem'];ys=[.322,.3125,.3105,.3125]+list(np.linspace(.324,.388,6))
    for i,r in enumerate(H):
        y=ys[i];th=np.arctan2(P[r][:,0]/.138,(P[r][:,2]-C[1])/.104);hx=np.interp(y,[.31,.35,.39],[.1405,.1375,.1335]);zf=np.interp(y,[.31,.35,.39],[.107,.1055,.1045]);zb=np.interp(y,[.31,.35,.39],[.106,.103,.0995]);q=2/2.55
        s,c=np.sin(th),np.cos(th);g=-.0045 if i==0 else -.0022 if i==1 else 0
        X[r]=np.stack([np.sign(s)*abs(s)**q*(hx+g),np.full(len(r),y),C[1]+np.sign(c)*abs(c)**q*(np.where(c>0,zf,zb)+g)],1);fix[r]=True
    # 목: 라운드 + 밴드
    N=R['neck'];r0=N[2];th=np.arctan2(P[r0][:,0]/.085,(P[r0][:,2]-.1035)/.0685);es=np.linspace(0,.045,46);G_=[]
    for e in es:hx,zf,zb=.0525+e,.0620+e,.0465+e;x=np.sin(th)*hx;c=np.cos(th);z=C[1]+c*np.where(c>0,zf,zb);G_.append(np.stack([x,top(x,z),z],1))
    G_=np.array(G_);al=np.concatenate([np.zeros((1,len(th))),np.cumsum(np.linalg.norm(np.diff(G_,axis=0),axis=2),0)]);tn=un(np.gradient(G_,axis=0));hz=un(np.roll(G_,-1,1)-np.roll(G_,1,1));nv=np.cross(tn,hz);nv*=np.sign(nv[...,1:2]+nv[...,2:3]*.2);nv=un(nv)      # 살 겉면을 따라간 거리로 잰다(앞이 가팔라도 밴드 폭이 같게)
    for i,(e,off,dn) in enumerate([(.001,.0015,.006),(.0010,.0050,0),(.0030,.0078,0),(.0150,.0088,0),(.0175,.0062,0),(.0300,.0070,0)]):
        X[N[i]]=np.stack([[np.interp(e,al[:,a],G_[:,a,q])+np.interp(e,al[:,a],nv[:,a,q])*off for q in range(3)] for a in range(len(th))])-[0,dn,0]
        F_=np.stack([np.ones(len(th)),np.cos(th),np.cos(2*th),np.cos(3*th)],1);y=X[N[i]][:,1];yf=F_@np.linalg.lstsq(F_,y,rcond=None)[0];X[N[i],1]=yf+max(0,(y-yf).max()-.0035)      # 목선 높이는 한 번의 고른 곡선으로
        if i<5:fix[N[i]]=True
    # 소매
    for nm,sg in(('slL',1),('slR',-1)):
        S=R[nm]
        if kind=='sleeveless':
            for r in S[:4]:fix[r]=True
            continue
        nf=11 if kind=='short' else 13
        for i,r in enumerate(S[:nf]):
            p=P[S[3]]*[sg,1,1]-A0;fi=np.arctan2(p[:,2],p@AU);u=(1-np.cos(fi))/2          # 0 위, 1 밑
            if kind=='short':
                te=.0800+.0055*u;j=max(0,i-3);tt=te-j*(.0100*(1-u)+.0016*u);rr=np.interp(tt,[.0,.03,.09],[.0545,.0525,.0500])
            else:
                te=.1330+0*u;j=max(0,i-3);lo=.0745;tb=np.maximum(te-j*.0085,lo-.0012*max(0,j-7));tt=(te-j*.0098)*(1-u)+tb*u;rr=np.interp(tt,[.0,.03,.075,.105,.125,.133],[.0510,.0500,.0490,.0478,.0462,.0455])
            up_=np.interp(tt,[.0,.07,.12],[.0065,.0062,.0025]);tt=tt+(-.010 if i==0 else .0015 if i==1 else .0022 if i==2 else 0);rr=rr-(.0052 if i==0 else .0045 if i==1 else .0015 if i==2 else 0)
            q=A0+tt[:,None]*AD+(np.cos(fi)*rr+up_)[:,None]*AU+np.stack([0*fi,0*fi,np.sin(fi)*rr],1);X[r]=q*[sg,1,1];fix[r]=True
    # 나머지: 매끈하게 잇고, 살에서 띄운다
    e=np.concatenate([E,E[:,::-1]]);W=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n));L=sp.diags(1/np.asarray(W.sum(1)).ravel())@W-sp.eye(n);fr=np.where(~fix)[0];fx=np.where(fix)[0]
    M=(L.T@L+.10*(-(L+L.T)/2)).tocsr();tgt=X.copy();lam=np.zeros(n);cl=.0085
    for it in range(40):
        K=M+sp.diags(lam);b=lam[:,None]*tgt;s=sl.splu(K[fr][:,fr].tocsc());rhs=(b-M[:,fx]@X[fx])[fr];X[fr]=s.solve(rhs)
        S_,I_,C_,_=igl.signed_distance(X,B,BF)[:4] if False else (None,)*4
        D2,fi_,cp=igl.point_mesh_squared_distance(X,B,BF);nn=un(np.cross(B[BF[fi_,1]]-B[BF[fi_,0]],B[BF[fi_,2]]-B[BF[fi_,0]]));dv=X-cp;sg_=np.sign((dv*nn).sum(1));dist=np.sqrt(D2)*sg_;bad=(dist<cl)&~fix
        tgt=np.where(bad[:,None],cp+np.where((sg_>0)[:,None],un(dv)*.4+nn*.6,nn)*cl*1.08,tgt);lam=np.where(bad,np.maximum(lam*1.4,.15),lam*.93);lam=np.minimum(lam,4)
    X=(X+X[mi]*[-1,1,1])/2 if md.max()<.004 else X
    print(k,'짝 오차',md.max().round(4),'살과 거리 최소',np.min(dist[~fix]).round(4),np.quantile(dist[~fix],[.1,.5,.9]).round(4),'고정 최소',dist[fix].min().round(4))
    fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]]);NN=np.zeros((n,3))
    for j in range(4):np.add.at(NN,Q[:,j],fn)
    NN=un(NN);NN*=np.sign((NN[fr]*un(X[fr]-[0,.43,.097])).sum())
    # 가중치: 가까운 살에서 가져와 옷 위에서 고르게 편다
    ok=~hd;kt=cKDTree(B[ok]);D_,I_=kt.query(X,24);w=np.exp(-(D_-D_[:,:1])**2/(2*.012**2))*np.maximum((BN[ok][I_]*NN[:,None]).sum(2)*np.where(fix,1,1)[:,None],.05);WT=(w[:,:,None]*WB[ok][I_]).sum(1);WT/=WT.sum(1)[:,None]
    SMo=sp.diags(1/np.asarray((W+sp.eye(n)).sum(1)).ravel())@(W+sp.eye(n))
    for _ in range(8):WT=SMo@WT
    if kind!='sleeveless':      # 소매 통은 고리마다 한 값(통째로 돈다), 겨드랑이는 그 고리와 몸통 사이를 고르게 푼다 → 팔을 들어도 천이 구겨지지 않는다
        lk=np.zeros(n,bool)
        for nm in('slL','slR'):
            for r in R[nm][:(5 if kind=='short' else 9)]:WT[r]=WT[r].mean(0);lk[r]=True
        z=(np.hypot((np.abs(X[:,0])-.137)/.040,(X[:,1]-.408)/np.where(X[:,1]<.408,.030,.050))<1)&~lk
        LL=sp.csr_matrix(sp.diags(np.asarray(W.sum(1)).ravel())-W);a_=np.where(z)[0];b_=np.where(~z)[0];WT[a_]=sl.spsolve(LL[a_][:,a_].tocsc(),-(LL[a_][:,b_]@WT[b_]));WT=np.maximum(WT,0);WT/=WT.sum(1)[:,None]
    J=np.argsort(-WT,1)[:,:4];w4=np.take_along_axis(WT,J,1);w4/=w4.sum(1)[:,None]
    X,NN=raise_fix(X,NN,J,w4,Q,W,kind,mi,np.concatenate([R[q][i] for q in('slL','slR') for i in range(min(5,len(R[q])))]))
    # 옷에 확실히 덮인 살은 그리지 않는다(팔 들 때 비치지 않게). 목선·소매 끝에서 14mm 안쪽부터
    T_=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);a,b,c=X[T_[:,0]],X[T_[:,1]],X[T_[:,2]];e1,e2=b-a,c-a;hide=np.zeros(len(B),bool);cand=np.where((~hd)&(B[:,1]>.322))[0]
    for v in cand:      # 살에서 바깥으로 쏘아 25mm 안에 옷이 있어야 덮인 것
        p=B[v]-BN[v]*.012;dr=BN[v];h_=np.cross(dr,e2);dt=(e1*h_).sum(1);dt=np.where(abs(dt)<1e-14,1e-14,dt);s_=p-a;u_=(s_*h_).sum(1)/dt;q_=np.cross(s_,e1);v__=(q_@dr)/dt;t_=(e2*q_).sum(1)/dt;hide[v]=((u_>=0)&(v__>=0)&(u_+v__<=1)&(t_>.012)&(t_<.037)).any()
    kb=cKDTree(B[cand]);bare=cand[~hide[cand]];db=cKDTree(B[bare]).query(B)[0];hide&=db>.011      # 드러난 살에서 11mm 안쪽부터
    op=np.concatenate([R[q][1] for q in('neck','slL','slR')]);hide&=cKDTree(X[op]).query(B)[0]>.022
    print('가린 살',hide.sum());return dict(X=X,N=NN,J=J,W=w4,Q=Q,O=O,hide=hide,top={'short':'반팔티','long':'긴팔티','sleeveless':'민소매'}[kind])
if __name__=='__main__':
    out={}
    for k,kd,key in(('반팔티/1806','short','티|1698:151170353'),('긴팔티/2094','long','티|1914:-2111428506'),('민소매/1326','sleeveless','티|1698:-1773381564')):out[key]=solve(k,kd)
    np.save('/tmp/tee.npy',out,allow_pickle=True)
