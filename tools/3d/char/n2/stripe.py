"""세로 줄무늬 천(환자복, 2026-12-31): 줄을 '축 둘레 각도'로 나누면 어깨로 갈수록 굵어진다. 실제 천처럼 겉면을 따라 잰 거리로 나눈다.
   겉면 위에서 기울기가 (축에 직각, 크기 1)인 값 s를 최소제곱(포아송)으로 풀고, 셰이더가 텍스처 없이 셈하도록 짧은 식에 맞춘다. 소매는 어깨선(바깥)에서, 몸판은 앞뒤 가운데에서, 바지는 다리 바깥 옆선에서 잰다. 이음은 소매 밑·옆구리·가랑이 안쪽.
   입력 dump.json = 보기 페이지에서 꺼낸 게임 메시(pq = 몸 좌표, arms = 진동선에서 잰 거리+2). 출력: GLSL"""
import numpy as np,json,sys
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr
XS=.1260   # 어깨선(진동 솔기) 자리
D=json.load(open(sys.argv[1]));ZC=.096;AX=np.array([.51133,-.85938,0]);A0=np.array([.16435,.52748,.0945])
def solve(X,F,ax,w=None):
    """면마다 ∇s = 축 × 법선"""
    A,B,C=(X[F[:,k]] for k in range(3));n=np.cross(B-A,C-A);a2=np.linalg.norm(n,axis=1);ok=a2>1e-10;A,B,C,n,a2,F=A[ok],B[ok],C[ok],n[ok],a2[ok],F[ok];n=n/a2[:,None];g=np.cross(np.broadcast_to(ax,n.shape),n);l=np.linalg.norm(g,axis=1);g/=l[:,None]+1e-9;W=np.sqrt(a2)*np.clip(l,0,1)*(1 if w is None else w[ok])
    G=[np.cross(n,C-B)/a2[:,None],np.cross(n,A-C)/a2[:,None],np.cross(n,B-A)/a2[:,None]];m=len(F);r=np.arange(m);I=[];J=[];V=[];b=[]
    for c in range(3):
        for k in range(3):I.append(r+c*m);J.append(F[:,k]);V.append(G[k][:,c]*W)
        b.append(g[:,c]*W)
    return coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(3*m,len(X))).tocsr(),np.concatenate(b),(A,B,C,n,F,G,a2)
def weld(P,I):
    k,ix,inv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True);F=inv.reshape(-1)[I].reshape(-1,3);return k,F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])],ix
def piece(X,F,ax,anchor):
    M,b,E=solve(X,F,ax);u=np.unique(F);c=anchor[u];K=coo_matrix((np.full(c.sum(),.5),(np.arange(c.sum()),np.nonzero(c)[0])),shape=(c.sum(),len(u))).tocsr();from scipy.sparse import vstack
    s=lsqr(vstack([M[:,u],K*.02]).tocsr(),np.r_[b,np.zeros(c.sum())],atol=1e-12,btol=1e-12,iter_lim=20000)[0];S=np.zeros(len(X));S[u]=s;return S,u,E
def check(nm,S,E,f):
    A,B,C,n,F,G,a2=E;q=f;gr=sum(G[k]*q[F[:,k]][:,None] for k in range(3));l=np.linalg.norm(gr,axis=1);o=np.argsort(l);c=np.cumsum(a2[o])/a2.sum();print(nm,'간격 배율(넓이 5·50·95%%): %.3f %.3f %.3f'%tuple(l[o][np.searchsorted(c,v)] for v in(.05,.5,.95)),'식 오차 최대 %.4f'%np.abs(q-S)[np.unique(F)].max())
def fitp(T,S,w=None):
    m=np.abs(T).max(0);c=np.linalg.lstsq(np.vstack([T/m,np.eye(T.shape[1])*1e-3]),np.r_[S,np.zeros(T.shape[1])],rcond=None)[0]/m;return c
R={}
def fnor(X,F):return np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]])
def run():
    # 소매: 반팔·긴팔을 한 식으로
    q=D['긴']['티'];P=np.array(q['pq']).reshape(-1,3);a=np.array(q['arms']);X,F,ix=weld(P*[1,1,1],np.array(q['i']));a=a[ix]
    keep=(X[F][:,:,0].min(1)>-1e-4)
    d=X-A0;t=d@AX;pr=d-t[:,None]*AX;up=np.array([.85938,.51133,0]);th=np.arctan2(pr[:,2],pr@up)   # 0 = 소매 바깥(위), + 앞
    fs=F[keep&(a[F].max(1)>2.0)&(X[F][:,:,0].min(1)>XS)];fs=fs[np.ptp(th[fs],axis=1)<3.];fn=fnor(X,fs);fs=fs[(fn*pr[fs].mean(1)).sum(1)>0]   # 접힌 안쪽 단은 뺀다
    S,u,E=piece(X,fs,-AX,np.abs(th)<.12);S*=np.sign((S[u]*th[u]).sum())
    T=lambda t,th:np.stack([v*(t*10)**i for i in range(4) for v in(th,np.sin(th),np.sin(2*th),np.sin(3*th),1+0*th,np.cos(th),np.cos(2*th),np.cos(3*th))],1)
    c=fitp(T(t[u],th[u]),S[u]);f=np.zeros(len(X));f[u]=T(t[u],th[u])@c;check('소매',S,E,f);R['sl']=c;print('  둘레',np.ptp(S[u]).round(4),'t',t[u].min().round(3),t[u].max().round(3))
    ff=F[keep&((a[F].min(1)<2.0)|(X[F][:,:,0].min(1)<XS))&(X[F][:,:,1].max(1)<.63)];r2=X[:,2]-ZC;fn=fnor(X,ff);m=X[ff].mean(1);ff=ff[fn[:,0]*m[:,0]+fn[:,2]*(m[:,2]-ZC)+fn[:,1]*.02>0]
    for nm,sg in(('bf',1),('bb',-1)):
        fz=ff[(r2[ff].mean(1)*sg>0)];S,u,E=piece(X,fz,np.array([0,1.,0]),X[:,0]<1e-4);S*=np.sign((S[u]*X[u,0]).sum());ta=np.arctan2(X[:,0],np.abs(r2));T=lambda y,h:np.stack([h**k*((y-.45)*10)**i for i in range(4) for k in(1,3,5,7)],1);c=fitp(T(X[u,1],ta[u]),S[u]);f=np.zeros(len(X));f[u]=T(X[u,1],ta[u])@c;check('몸판'+nm,S,E,f);R[nm]=c
    q=D['긴']['바지'] if '바지' in D['긴'] else D['긴'][[k for k in D['긴'] if k!='티'][0]];P=np.array(q['pq']).reshape(-1,3);X,F,ix=weld(P,np.array(q['i']));keep=(X[F][:,:,0].min(1)>-1e-4);cx=.0705;ta=np.arctan2(X[:,2]-ZC,X[:,0]-cx);A,B,C=(X[F[:,k]] for k in range(3));n=np.cross(B-A,C-A);m=(A+B+C)/3-[cx,0,ZC];out=(n[:,0]*m[:,0]+n[:,2]*m[:,2])>0
    fz=F[keep&out];fz=fz[(np.ptp(ta[fz],axis=1)<3.)];print('  바지',len(fz),X.min(0).round(3),X.max(0).round(3));S,u,E=piece(X,fz,np.array([0,1.,0]),np.abs(ta)<.12);S*=np.sign((S[u]*ta[u]).sum());T=lambda y,th:np.stack([v*((y-.22)*8)**i for i in range(4) for v in(th,np.sin(th),np.sin(2*th),np.sin(3*th),1+0*th,np.cos(th),np.cos(2*th),np.cos(3*th))],1);c=fitp(T(X[u,1],ta[u]),S[u]);f=np.zeros(len(X));f[u]=T(X[u,1],ta[u])@c;check('바지',S,E,f);R['pt']=c
run()
V4=lambda c:'vec4('+','.join('%.6f'%v for v in c)+')'
def row(c,k):return [V4(c[i:i+4]) for i in range(0,len(c),4)]
g=[]
a=row(R['sl'],8);p=row(R['pt'],8);bf=row(R['bf'],4);bb=row(R['bb'],4)
H=lambda A,v0,v1,t:'dot(%s,%s)+dot(%s,%s)+%s*(dot(%s,%s)+dot(%s,%s)+%s*(dot(%s,%s)+dot(%s,%s)+%s*(dot(%s,%s)+dot(%s,%s))))'%(A[0],v0,A[1],v1,t,A[2],v0,A[3],v1,t,A[4],v0,A[5],v1,t,A[6],v0,A[7],v1)
h=lambda A,v,t:'dot(%s,%s)+%s*(dot(%s,%s)+%s*(dot(%s,%s)+%s*dot(%s,%s)))'%(A[0],v,t,A[1],v,t,A[2],v,t,A[3],v)
json.dump(dict(sl=H(a,'va','vb','vt'),pt=H(p,'va','vb','vt'),bf=h(bf,'va','vt'),bb=h(bb,'va','vt')),open('/tmp/stripe.json','w'));print({k:len(v) for k,v in json.load(open('/tmp/stripe.json')).items()})
