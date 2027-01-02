"""머리와 목을 한 면으로 잇는다(2027-01-02). 머리 밑 22×22칸을 도려내고, 그 테두리 88점에서 몸 목 끝 88점까지 사각 줄로 잇는다.
   python3 weld.py <옛 nface.json> <옛 n1game.json> <새 nface.json> <새 n1game.json>   — 옛 것은 v776(목 조각이 따로 있는 판)이어야 한다"""
import sys;from geo import *
from scipy.spatial import cKDTree;import scipy.sparse as sp,scipy.sparse.linalg as sl
A_=sys.argv[1:5];q,P,N,I,J,W=load(A_[0]);G=json.load(open(A_[1]));b=G['n2']['body'];MR=np.array([-1,1,1.]);NKL=.007;un=lambda n:n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-15)
p=f(b['p'],'<i2').reshape(-1,3)/16384;bi=f(b['i'],'<u2').reshape(-1,3).astype(int);bn=f(b['n'],'i1').reshape(-1,3)/127;ga=f(b['g'],'u1')/255;zb=np.zeros(len(p))
nin=lambda n,p,*a:un(np.einsum('nji,nj->ni',jac(p,*a),n));nout=lambda n,p,*a:un(np.einsum('nji,nj->ni',np.linalg.inv(jac(p,*a)),n))
c=comps(len(P),I);assert (c[:6146]==0).all();hd=np.ones(len(P));H=chain(P,np.zeros(len(P)),hd);H[:,1]-=NKL;HN=nout(N,P,np.zeros(len(P)),hd)   # 서 있는 자세(머리뼈가 7mm 내려온 자리)에서 짓는다
B=chain(p,ga,zb);BN_=nout(bn,p,ga,zb)
# 1) 도려낼 자리
K=11;gid=lambda a,z:1597+33*a+z;sq=np.array([[gid(a,z) for z in range(-K,K+1)] for a in range(-K,K+1)])
e=np.r_[np.linalg.norm(np.diff(H[sq],axis=0),axis=2).ravel(),np.linalg.norm(np.diff(H[sq],axis=1),axis=2).ravel()];assert e.max()<.04,e.max()
inn=set(sq[1:-1,1:-1].ravel());Lp=[sq[a,2*K] for a in range(K,2*K)]+[sq[2*K,z] for z in range(2*K,0,-1)]+[sq[a,0] for a in range(2*K,0,-1)]+[sq[0,z] for z in range(0,2*K)]+[sq[a,2*K] for a in range(0,K)]
Lp=np.array(Lp);assert len(Lp)==88==len(set(Lp.tolist()))
if H[Lp[5],0]<0:Lp=np.r_[Lp[:1],Lp[:0:-1]]
HT=I[c[I[:,0]]==0];ins=np.array([t[0] in inn or t[1] in inn or t[2] in inn for t in HT]);sqs=set(sq.ravel());cor=np.array([set(t)<=sqs for t in HT]);cut=ins|cor;print('도려낸 면',cut.sum(),'(',2*(2*K)**2,')')
# 2) 몸 목 끝 네 줄(88점씩): 세로 기둥으로 맞추고 아래로 조금 민다
adj=defaultdict(set)
for t in bi:
    for a in t:adj[a]|=set(t)
l0=loops(bi)[0];th=lambda X:np.arctan2(X[...,0],X[...,2]-.096)
o=int(np.argmin(abs(th(B[l0]))));l0=np.r_[l0[o:],l0[:o]]
if B[l0[5],0]<0:l0=np.r_[l0[:1],l0[:0:-1]]
rows=[np.array(l0)];seen=set(l0);NR=7
for k in range(NR):
    cur=rows[-1];nb=[[x for x in adj[a] if x not in seen] for a in cur];S_=np.array(sorted(set(sum(nb,[]))));assert len(S_)==88
    s=S_[np.argsort(th(B[S_]))];z=int(np.argmin(abs(th(B[s]))));s=np.r_[s[z:],s[:z]];d=[np.linalg.norm(B[np.roll(s,-j)]-B[cur],axis=1).sum() for j in range(-3,4)];s=np.roll(s,-(int(np.argmin(d))-3));rows.append(s);seen|=set(s)
RW=np.array(rows);C=B[RW];CN=BN_[RW]                       # (줄, 88, 3)
fr=(1+np.cos(th(C[0])))/2                                  # 앞 1 뒤 0
ya=np.where(True,.6455-.0055*fr,0)
al=np.concatenate([np.zeros((1,88)),np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=2),0)])
C2=C.copy();CN2=CN.copy()
for k in range(88):
    s0=np.interp(-ya[k],-C[:,k,1],al[:,k]);L_=al[-1,k];t=al[:,k]/L_;sn=s0+(L_-s0)*(t*(1-s0/L_*0)) ;sn=s0*(1-t)**1+al[:,k]
    for a in range(3):C2[:,k,a]=np.interp(sn,al[:,k],C[:,k,a]);CN2[:,k,a]=np.interp(sn,al[:,k],CN[:,k,a])
CN2=un(CN2);B2=B.copy();B2[RW[:-1]]=C2[:-1];BN2=BN_.copy();BN2[RW[:-1]]=CN2[:-1]
# 3) 기둥마다 목 → 둥근 모서리 → 머리 밑면
mt=HT[cut];Hp=H[mt]
def hy(x,z):   # 머리 밑면 높이(가장 낮은 것)와 그 자리 보정 방향
    Q=np.array([x,z]);a,b_,c_=Hp[:,0][:,[0,2]],Hp[:,1][:,[0,2]],Hp[:,2][:,[0,2]];v0,v1,v2=b_-a,c_-a,Q-a;d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1];u=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d;v=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d
    m=(u>-1e-6)&(v>-1e-6)&(u+v<1+1e-6);i=np.where(m)[0];w=np.stack([1-u[i]-v[i],u[i],v[i]],1);y=(Hp[i,:,1]*w).sum(1);j=int(np.argmin(y));return y[j],un((HN[mt[i[j]]]*w[j][:,None]).sum(0))
LF,LS,LB=.094,.132,.155                                     # 모서리가 머리 밑면에 닿는 반지름: 앞·옆·뒤
NF_,NO=12,6;O=np.array([0,.096]);col=[]
for k in range(88):
    p0=C2[0,k];t0=un(C2[0,k]-C2[2,k]);f_=th(p0);r0=np.hypot(p0[0],p0[2]-.096);cs=np.cos(f_);rl=LS+(LF-LS)*max(cs,0)**1.5+(LB-LS)*max(-cs,0)**1.5;d=np.array([np.sin(f_),np.cos(f_)])
    at=lambda r:np.array([O[0]+d[0]*r,hy(O[0]+d[0]*r,O[1]+d[1]*r)[0],O[1]+d[1]*r]);p3=at(rl);t3=un(at(rl-.004+.008)-at(rl-.004));dh=rl-r0;dv=p3[1]-p0[1]
    yc=(p3-t3*dh)[1]-p0[1];h1=max(yc,.004)*.80;h3=dh*.62;t=np.linspace(0,1,201)[:,None];bz=(1-t)**3*p0+3*(1-t)**2*t*(p0+t0*h1)+3*(1-t)*t*t*(p3-t3*h3)+t**3*p3
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(bz,axis=0),axis=1))];g=np.linspace(0,1,NF_+1);ss=s[-1]*g;F_=np.stack([np.interp(ss,s,bz[:,a]) for a in range(3)],1)
    e_=H[Lp[k]];g=np.linspace(0,1,NO+1)[1:-1];M_=[]
    for u in g:x=p3[0]+(e_[0]-p3[0])*u;z=p3[2]+(e_[2]-p3[2])*u;M_.append([x,hy(x,z)[0],z])
    col.append(np.concatenate([F_,M_,[e_]]))
X=np.array(col).transpose(1,0,2);nr=len(X);X=(X+X[:,(-np.arange(88))%88]*MR)/2;print('목 줄',X.shape,'좌우 어긋남',abs(X-X[:,(-np.arange(88))%88]*MR).max())
# 4) 고르게 편다: 겉면 굴곡의 변화가 가장 작아지게(양 끝 두 줄과 머리는 그대로)
idx=lambda r,k:r*88+k%88;n=nr*88;ext=np.concatenate([C2[1:3][::-1],X]);m_=(nr+2)*88;r,k=np.mgrid[0:nr+2,0:88];I_=[];J_=[]
for dr,dk in((1,0),(0,1)):
    a=r*88+k;b_=(r+dr)*88+(k+dk)%88;ok=(r+dr)<nr+2;I_+=[a[ok],b_[ok]];J_+=[b_[ok],a[ok]]
I_=np.concatenate(I_);J_=np.concatenate(J_);E0=ext.reshape(-1,3);wt=1/np.maximum(np.linalg.norm(E0[I_]-E0[J_],axis=1),1e-4);Wm=sp.coo_matrix((wt,(I_,J_)),shape=(m_,m_)).tocsr();Dg=sp.diags(1/np.asarray(Wm.sum(1)).ravel());Lm=sp.eye(m_)-Dg@Wm
fix=np.zeros(m_,bool);fix[:3*88]=1;fix[-88:]=1;base=Lm@E0;use=np.ones(m_,bool);use[:2*88]=0;use[-88:]=0
ro=np.repeat(np.arange(nr+2),88);an=np.where(ro>=NF_+2,.6,.10)
M=(Lm.T@sp.diags(use*1.)@Lm+sp.diags(np.where(fix,1e6,an**2)));Y=np.stack([sl.spsolve(M.tocsc(),np.where(fix,1e6,an**2)*E0[:,a]) for a in range(3)],1).reshape(nr+2,88,3);print('편 만큼 최대 %.4f'%np.linalg.norm(Y[2:]-X,axis=2).max());X=Y[2:]
# 5) 한 덩어리로: 머리(안쪽 점 뺌) + 목 줄 + 귀
keepH=np.array([v for v in range(6146) if v not in inn]);mp=-np.ones(len(P),int);mp[keepH]=np.arange(len(keepH));nH=len(keepH)
nX=(nr-1)*88;vid=lambda r,k:np.where(r==nr-1,mp[Lp[k%88]],nH+r*88+k%88)
r,k=np.mgrid[0:nr-1,0:88];a,b_,c_,d_=vid(r,k).ravel(),vid(r,k+1).ravel(),vid(r+1,k+1).ravel(),vid(r+1,k).ravel();right=(k.ravel()<44);Tq=np.where(right[:,None],np.stack([a,b_,c_,a,c_,d_],1),np.stack([a,b_,d_,b_,c_,d_],1)).reshape(-1,3)
Pn=np.concatenate([H[keepH],X[:-1].reshape(-1,3)])
def vn(P,F):
    n=np.zeros_like(P)
    for i in range(3):
        u,v=P[F[:,(i+1)%3]]-P[F[:,i]],P[F[:,(i+2)%3]]-P[F[:,i]];cr=np.cross(u,v);s=np.linalg.norm(cr,axis=1);np.add.at(n,F[:,i],cr/(s[:,None]+1e-15)*np.arctan2(s,(u*v).sum(1))[:,None])
    return un(n)
g=np.cross(Pn[Tq[:,1]]-Pn[Tq[:,0]],Pn[Tq[:,2]]-Pn[Tq[:,0]]);md=Pn[Tq].mean(1)
if (g[:88*4]*(md[:88*4]-[0,0,.096])*[1,0,1]).sum()<0:Tq=Tq[:,[0,2,1]]
TH=np.concatenate([mp[HT[~cut]],Tq]);assert TH.min()>=0
# 면 방향: 몸 목 줄까지 붙여서 재고, 머리 쪽 끝에서는 머리의 보정값으로 이어진다
BJ=np.concatenate([Pn,C2[1]]);r0=nH+np.arange(88);r1=len(Pn)+np.arange(88);k2=np.roll(np.arange(88),-1);Ts=np.concatenate([np.stack([r1,r1[k2],r0[k2]],1),np.stack([r1,r0[k2],r0],1)]);gs=np.cross(BJ[Ts[:,1]]-BJ[Ts[:,0]],BJ[Ts[:,2]]-BJ[Ts[:,0]])
if (gs*(BJ[Ts].mean(1)-[0,0,.096])*[1,0,1]).sum()<0:Ts=Ts[:,[0,2,1]]
nv=vn(BJ,np.concatenate([TH,Ts]))[:len(Pn)];NX=nv[nH:].reshape(nr-1,88,3);cn=un(np.array([[hy(x,z)[1] if rr>=NF_-4 else [0,-1,0] for x,_,z in row] for rr,row in enumerate(X[:-1])]))
t=s_(NF_-3,nr-2,np.arange(nr-1))[:,None,None];NX=un(NX*(1-t)+cn*t)
for _ in range(3):   # 줄 사이로 살짝 번지게
    Z=np.concatenate([CN2[1][None],NX,HN[Lp][None]]);NX=un(.5*Z[1:-1]+.125*(Z[:-2]+Z[2:]+np.roll(Z[1:-1],1,1)+np.roll(Z[1:-1],-1,1)))
NX=un(NX+NX[:,(-np.arange(88))%88]*MR)
ep=np.where(c>=2)[0];ep=ep[(c[ep]!=c[6146])];ei=I[~np.isin(c[I[:,0]],[0,c[6146]])];me=-np.ones(len(P),int);me[ep]=np.arange(len(ep))+len(Pn)
# 무게: 목 끝 0 → 머리 밑면에 닿는 줄 1
wh=np.r_[s_(-1,NF_+3,np.arange(nr-1))*(np.arange(nr-1)>0)];wq=np.round(wh*255)/255
# 6) 거꾸로 풀어 담기
hj=np.concatenate([np.tile(np.array([[4,0,2,1]],'u1'),(nH,1)),np.tile(np.array([[4,3,2,1]],'u1'),(nX,1)),J[ep]]).astype('u1');wr=np.repeat(np.round(wh*255),88);hw=np.concatenate([np.tile(np.array([[255,0,0,0]],'u1'),(nH,1)),np.stack([wr,255-wr,wr*0,wr*0],1),W[ep]]).astype('u1')
tgt=X[:-1].reshape(-1,3).copy();tgt[:,1]+=NKL*wr/255;px,er=inv(tgt,tgt,np.zeros(nX),wr/255);nx_=nin(NX.reshape(-1,3),px,np.zeros(nX),wr/255);print('역산 오차',er.max())
mv=RW[:-1].ravel();pb=p.copy();r_,er=inv(B2[mv],p[mv],ga[mv],zb[mv]);print('몸 역산',er.max(),'몸 점 움직임 최대 %.4f'%np.linalg.norm(B2-B,axis=1).max());pb[mv]=r_
bb=bn.copy();bb[mv]=nin(BN2[mv],r_,ga[mv],zb[mv]);px[:88]=np.round(pb[RW[0]]*16384)/16384
B2n=un(NX[0]);bb[RW[0]]=nin(B2n,pb[RW[0]],ga[RW[0]],zb[:88]);nx_[:88]=un(np.round(bb[RW[0]]*127)/127)
i16=lambda a:b64(np.round(a*16384).clip(-32767,32767).astype('<i2'))
HH=q['head'];HH['p']=i16(np.concatenate([P[keepH],px,P[ep]]));HH['n']=i16(np.concatenate([N[keepH],nx_,N[ep]]));HH['j']=b64(hj);HH['w']=b64(hw);HH['i']=b64(np.concatenate([TH,me[ei]]).astype('<u2'))
b['p']=i16(pb);b['n']=b64(np.round(bb*127).clip(-127,127).astype('i1'))
json.dump(q,open(A_[2],'w'),separators=(',',':'));json.dump(G,open(A_[3],'w'),separators=(',',':'),ensure_ascii=False);print('머리 점',len(hj),'면',len(TH)+len(ei),'(전',len(P),len(I),')')
