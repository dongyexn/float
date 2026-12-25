"""팔을 든 자세의 겉면이 매끈해지도록 무게(팔·겨드랑이 뼈 23·어깨 위 뼈 25)와 두 보조 뼈의 움직임을 함께 최적화한다(필요: pip install torch).
   목표: 여러 각도에서 (1) 겉면이 매끈할 것(라플라시안) (2) 변 길이가 제자리와 비슷할 것 (3) 무게가 이웃끼리 부드러울 것 (4) 처음 무게에서 너무 멀지 않을 것.
   점마다 목표 위치에 맞추는 방식은 천이 갈라졌고, 식으로만 준 무게는 뼈가 만나는 자리에 살이 뭉쳤다(2026-12-25)."""
import numpy as np,torch
from body import *
import pose
torch.set_default_dtype(torch.float64)
DEG=(-12,20,40,55,70,82,92);DW=(.3,.5,.8,1.,1.2,1.4,1.4)
def run(X,Q,w0,on,C0=None,C=None,it=600,mu=.5,pr=.02,ke=.3,kl=3.,top=2.,off=0.):
    """X 반쪽 점, w0[점,3] 처음 무게(팔·23·25), on 바꿀 점, C를 주면 뼈는 고정(옷). → w, C"""
    E=np.array(sorted(edges(Q)));lk=np.unique(np.r_[np.nonzero(on)[0],E[on[E].any(1)].ravel()]);ix=-np.ones(len(X),int);ix[lk]=np.arange(len(lk))
    e2=E[(ix[E]>=0).all(1)];e=torch.tensor(ix[e2]);n=len(lk);x=torch.tensor(X[lk]);mv=torch.tensor(on[lk]);deg=torch.zeros(n).index_add_(0,e.ravel(),torch.ones(e.numel()))
    full=np.bincount(E.ravel(),minlength=len(X))[lk];inn=torch.tensor(full)==deg;l0=(x[e[:,0]]-x[e[:,1]]).norm(dim=1)
    lap=lambda v:torch.zeros_like(v).index_add_(0,e[:,0],v[e[:,1]]).index_add_(0,e[:,1],v[e[:,0]])/deg[:,None]-v
    w0=torch.tensor(np.clip(w0[lk],0,1));z0=torch.cat([(1-w0.sum(1,keepdim=True)).clip(0),w0],1);z0=(z0+2e-3).log();z=z0.clone().requires_grad_()
    SCL=torch.tensor(np.tile(np.r_[[1.]*3,[.03]*6],2));c=torch.tensor(np.array(C if C is not None else C0,float).ravel())/SCL;c0=c.clone();ps=[z]
    if C is None:c.requires_grad_();ps.append(c)
    fr=torch.zeros(n,4);fr[:,1:]=w0;fr[:,0]=1-w0.sum(1);op=torch.optim.Adam([{'params':[z],'lr':.03}]+([{'params':[c],'lr':.01}] if C is None else []));OB=[(o.real,o.imag) for o in pose.OB];sx,sy=pose.SC.real,pose.SC.imag
    def W():p=torch.softmax(z,1);return torch.where(mv[:,None],p,fr)
    def sk(p,d):
        u=np.radians(d);q=(c*SCL).view(2,3,3)@torch.tensor([u,u*u,u**3]);A=[p[:,0].clone(),torch.zeros(n)];B=[torch.zeros(n),torch.zeros(n)]
        for j,(th,ox,oy,mx,my) in enumerate([(torch.tensor(u),sx,sy,torch.tensor(0.),torch.tensor(0.))]+[(q[b,0],OB[b][0],OB[b][1],q[b,1],q[b,2]) for b in(0,1)]):
            ct,st=torch.cos(th),torch.sin(th);dx=mx+ox-(ct*ox-st*oy);dy=my+oy-(st*ox+ct*oy);h,s=torch.cos(th/2),torch.sin(th/2);w=p[:,j+1];A[0]=A[0]+w*h;A[1]=A[1]+w*s;B[0]=B[0]+w*.5*(dx*h+dy*s);B[1]=B[1]+w*.5*(dy*h-dx*s)
        l=(A[0]**2+A[1]**2).sqrt();a,b=A[0]/l,A[1]/l;P,R=B[0]/l,B[1]/l;co,si=a*a-b*b,2*a*b;return torch.stack([co*x[:,0]-si*x[:,1]+2*(P*a-R*b),si*x[:,0]+co*x[:,1]+2*(P*b+R*a),x[:,2]],1)
    # 멀수록 처음 무게를 지킨다(몸통 옆구리가 팔에 끌려가지 않게)
    far=1+80*torch.tensor(sm(.530,.400,X[lk][:,1])**1.5+sm(.060,.045,X[lk][:,0])+.6*sm(.090,.066,X[lk][:,0])*sm(.580,.602,X[lk][:,1]))[:,None]
    # 어깨 위: 팔을 들수록 목 밑과 팔 사이가 이 높이 아래로 꺼지지 않게
    tq,rq=AX.q(X[lk]);ts=torch.tensor(sm(.35,.85,AX.side(X[lk])/np.maximum(rq,.01))*sm(.062,.080,X[lk][:,0])*sm(.075,.045,tq))
    for k in range(it):
        op.zero_grad();p=W();loss=mu*1e-3*((lap(p)*inn[:,None])**2).sum()+pr*1e-3*(far*(p-fr)**2).sum()
        if C is None:loss=loss+1e-4*((c-c0)**2).sum()
        for d,dw in zip(DEG,DW):
            y=sk(p,d);L1=lap(y)*inn[:,None];L2=lap(L1)*inn[:,None];r=(y[e[:,0]]-y[e[:,1]]).norm(dim=1)/l0;loss=loss+dw*(kl*(300*(L2**2).sum()+40*(L1**2).sum())+ke*2e-3*((r-1)**2).sum()+ke*4e-3*(torch.relu(.5-r)**2).sum()+top*3*sm(20,75,d)*(ts*torch.relu(.607+off-y[:,1])**2).sum())
        loss.backward();op.step()
        if k in(0,it-1):print('   ',k,'비용 %.4f'%loss.item())
    o=w0.new_tensor(np.zeros((len(X),3))).numpy();return W().detach().numpy()[:,1:],lk,(c*SCL).detach().numpy().reshape(2,3,3)

def cached(name,X,Q,w,on,C0=None,C=None,**kw):
    """몇 분씩 걸려서 입력이 같으면 저장해 둔 값을 쓴다(smooth_cache.npz)"""
    import os,hashlib;F=os.path.dirname(os.path.abspath(__file__))+'/smooth_cache.npz';D=dict(np.load(F)) if os.path.exists(F) else {}
    h=hashlib.md5(b''.join(np.round(np.asarray(a,float),5).tobytes() for a in(X,w,on,C if C is not None else C0))+open(__file__,'rb').read().split(b'def cached')[0]).hexdigest()
    if name+'_h' in D and str(D[name+'_h'])==h:i,v,c=D[name+'_i'],D[name+'_w'].astype(float)/4095,D[name+'_c']
    else:
        print('  무게 다듬기',name);v,i,c=run(X,Q,w,on,C0=C0,C=C,**kw);v=np.clip(np.round(v*4095),0,4095).astype(np.uint16);D.update({name+'_h':h,name+'_i':i.astype(np.uint16),name+'_w':v,name+'_c':c});np.savez_compressed(F,**D);v=v.astype(float)/4095
    u=w.copy();u[i]=v;return u,c
