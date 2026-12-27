"""겉옷 무게를 게임의 실제 동작 자세에 맞춰 다듬는다(필요: torch). smooth.py는 팔을 옆으로 드는 자세만 보므로, 팔을 앞으로 모으거나(꾸벅) 턱에 대면(생각) 소매 밑이 뒤집혔다.
   poses.npz: 보기 페이지의 44가지 동작에서 뽑은 서로 먼 자세 240개(뼈 27개의 회전·이동, 왼팔은 거울로 오른쪽에 겹침).
   줄이는 것: 겉면 요철, 변 길이 변화, 뒤집힌 면, 띠 고리의 꺾임, 안에 입은 옷이 뚫고 나옴."""
import numpy as np,torch,os
from body import edges
H=os.path.dirname(os.path.abspath(__file__));BN=[0,1,2,3,5,6,7,23,25]
def fit(X,Q,W0,on,loops,inner,it=900,seed=0):
    """X 반쪽 바깥 점, W0[점,27], on 바꿀 점, loops 닫힌 고리들(점 번호), inner=(안 옷 점, 법선, 무게)"""
    torch.set_default_dtype(torch.float32);D=np.load(H+'/poses.npz');T=lambda a:torch.tensor(np.asarray(a,np.float32));q=T(D['q'])[:,BN];tr=T(D['t'])[:,BN];K=len(q)
    d=torch.cat([.5*(tr*q[...,3:]+torch.cross(tr,q[...,:3],dim=-1)),-.5*(tr*q[...,:3]).sum(-1,keepdim=True)],-1)
    Qi=Q[on[Q].any(1)];lk=np.unique(np.r_[Qi.ravel(),np.concatenate(loops)]);ix=-np.ones(len(X),int);ix[lk]=np.arange(len(lk));n=len(lk)
    E=np.array(sorted(edges(Q)));e=torch.tensor(ix[E[(ix[E]>=0).all(1)]]);full=np.bincount(E.ravel(),minlength=len(X))[lk];deg=torch.zeros(n).index_add_(0,e.ravel(),torch.ones(e.numel()));inn=(torch.tensor(full)==deg).float()[:,None]
    x=T(X[lk]);mv=torch.tensor(on[lk]);w0=T(W0[lk][:,BN]);rest=T(1-W0[lk][:,BN].sum(1));assert rest[mv].abs().max()<2e-3,rest[mv].abs().max()
    F=torch.tensor(ix[Qi]);L=[torch.tensor(ix[np.asarray(l)]) for l in loops];w0=w0/w0.sum(1,keepdim=True)
    ref=w0.argmax(1);sg=torch.where(torch.einsum('kbi,kni->knb',q,q[:,ref])<0,-1.,1.)
    def blend(w,ks,s):
        a=torch.einsum('nb,knb,kbi->kni',w,s,q[ks]);b=torch.einsum('nb,knb,kbi->kni',w,s,d[ks]);l=a.norm(dim=-1,keepdim=True);return a/l,b/l
    rot=lambda a,v:v+2*torch.cross(a[...,:3],torch.cross(a[...,:3],v,dim=-1)+a[...,3:]*v,dim=-1)
    pos=lambda a,b,v:rot(a,v)+2*(a[...,3:]*b[...,:3]-b[...,3:]*a[...,:3]+torch.cross(a[...,:3],b[...,:3],dim=-1))
    lap=lambda v:torch.zeros_like(v).index_add_(-2,e[:,0],v[...,e[:,1],:]).index_add_(-2,e[:,1],v[...,e[:,0],:])/deg[:,None]-v
    fn=lambda y:torch.cross(y[...,F[:,2],:]-y[...,F[:,0],:],y[...,F[:,3],:]-y[...,F[:,1],:],dim=-1)
    n0=fn(x);l0=(x[e[:,0]]-x[e[:,1]]).norm(dim=1);nl=n0.norm(dim=1)
    # 안 옷: 가까운 점보다 안으로 들어가지 않게(쉬는 자세 틈의 일부는 남긴다)
    from scipy.spatial import cKDTree
    TX,TN,TW=inner;j=cKDTree(TX).query(X[lk])[1];tw=T(TW[j][:,BN]);tw=tw/tw.sum(1,keepdim=True).clamp(min=1e-6);tx,tn=T(TX[j]),T(TN[j]);gap=((x-tx)*tn).sum(1).clamp(0,.02);use=((gap>.002)&(T(TW[j][:,BN].sum(1))>.99)).float()
    r2=tw.argmax(1);s2=torch.where(torch.einsum('kbi,kni->knb',q,q[:,r2])<0,-1.,1.);al=torch.arange(K);a,b=blend(tw,al,s2);ty=pos(a,b,tx.expand(K,-1,-1));tn_=rot(a,tn.expand(K,-1,-1))
    z0=(w0+1e-3).log();mask=torch.ones_like(w0)
    def stage(z,mask,it,lr):
        z=z.clone().requires_grad_();op=torch.optim.Adam([z],lr=lr);g=torch.Generator().manual_seed(seed);B=36
        for k in range(it):
            for p_ in op.param_groups:p_['lr']=lr*(1-.9*k/it)
            op.zero_grad();w=torch.softmax(z.masked_fill(mask==0,-30.),1);w=torch.where(mv[:,None],w,w0);ks=torch.randperm(K,generator=g)[:B];a,b=blend(w,ks,sg[ks]);y=pos(a,b,x.expand(B,-1,-1))
            L1=lap(y)*inn;L2=lap(L1)*inn;r=(y[:,e[:,0]]-y[:,e[:,1]]).norm(dim=-1)/l0;N=fn(y);rn=rot(a[:,F[:,0]],n0.expand(B,-1,-1));co=(N*rn).sum(-1)/(nl*nl)
            ls=1200*(L2**2).sum()+60*(L1**2).sum()+.010*((r-1)**2).sum()+.05*(torch.relu(.45-r)**2).sum()+.10*(torch.relu(.25-co)**2).sum()
            for l in L:
                v=y[:,l];c=v.roll(1,1)-2*v+v.roll(-1,1);dd=c.roll(1,1)-2*c+c.roll(-1,1);ls=ls+3000*(dd**2).sum()+200*(c**2).sum()
            h=((y-ty[ks])*tn_[ks]).sum(-1);ls=ls+60*(use*torch.relu(gap*.35-h)**2).sum()
            lw=lap(w)*inn;ls=ls/B+.03*(lw**2).sum()+.0006*((w-w0)**2).sum();ls.backward();op.step()
            if k%100==0 or k==it-1:print('   ',k,'비용 %.4f'%ls.item(),flush=True)
        return z.detach(),torch.where(mv[:,None],torch.softmax(z.detach().masked_fill(mask==0,-30.),1),w0)
    z,w=stage(z0,mask,it,.05)
    top=w.topk(4,1).indices;m4=torch.zeros_like(w).scatter_(1,top,1.);z,w=stage(z,m4,it//2,.03)   # 뼈 넷으로 줄인 뒤 한 번 더
    o=W0.copy();a=on[lk];o[lk[a]]=0;o[np.ix_(lk[a],BN)]=w.numpy()[a];return o
