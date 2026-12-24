# 결 따라 흐르는 사각형 격자: 반쪽 = 직사각형 한 장(윗변=가르마, 왼변=이마 아치~첫 다발 끝, 아랫변=머리끝 선, 오른변=뒤 가운데 선)
import igl
from skimage.measure import find_contours
from scipy.interpolate import PchipInterpolator as PCh
def ae(d):return np.stack([np.degrees(np.arctan2(d[...,0],d[...,2])),np.degrees(np.arcsin(np.clip(d[...,1],-1,1)))],-1)
def un(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
M_ok=(okT&(arch<.5))|(base_ok&(az>88));sM=sg(M_ok);ia=np.nonzero(AZ>=-1e-6)[0];sub=np.c_[sM[:,ia],sM[:,0]]      # az 0~180
cs=[c for c in find_contours(sub,0.) if len(c)>300];cs.sort(key=len);C=cs[-1];C=np.stack([C[:,1]*(AZ[1]-AZ[0]),EL[0]+C[:,0]*(EL[1]-EL[0])],1)
if C[0,0]>C[-1,0]:C=C[::-1]
print('머리끝 선',len(C),C[0].round(1),C[-1].round(1),[len(c) for c in cs])
CD=dirv(C[:,0],C[:,1]);CD=np.stack([g1(CD[:,i],5,mode='nearest') for i in range(3)],1);CD[0,0]=0;CD[-1,0]=0;CD=un(CD);CS_=un(np.stack([g1(CD[:,i],38,mode='nearest') for i in range(3)],1));CS_[-1,0]=0;w_=ss(92,112,ae(CD)[:,0])[:,None];CD=un(CD*(1-w_)+CS_*w_);C=ae(CD);C[-1,0]=180;cl_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CD,axis=0),axis=1))]
near=lambda q,lo=0,hi=None:lo+int(np.linalg.norm(CD[lo:hi]-dirv(np.array([q[0]]),np.array([q[1]])),axis=1).argmin())
t1=near(TD_['L1']);t2=near(TD_['L2'],t1+5);t3=near(TD_['L3'],t2+5);t4=near((80,-7),t3+3)
def low_(a,b,q):   # 끝은 가장 낮은 자리로 다시 잡는다
    I=np.arange(max(a,0),min(b,len(C)));return I[np.argmin(C[I,1]-.15*C[I,0])]
t1=low_(t1-12,t1+12,0);t2=low_(t2-12,t2+12,0);n1=t1+int(np.argmax(C[t1:t2,1]));n2=t2+int(np.argmax(C[t2:t3,1]-.3*np.abs(C[t2:t3,0]-C[t2,0]-6)))
for ta,nb,kk in((t1,n1,.30),(t2,n2,.55)):      # 다발 사이 홈을 얕고 비스듬하게
    j=nb+int(np.argmax(C[nb:,1]<C[ta,1]+.8));I=np.arange(ta,j+1);f_=(I-ta)/(j-ta);ln=C[ta]*(1-f_)[:,None]+C[j]*f_[:,None];C[I]=C[I]*(1-kk)+ln*kk
C=np.stack([g1(C[:,i],3,mode='nearest') for i in range(2)],1);CD=dirv(C[:,0],C[:,1]);CD[0,0]=0;CD[-1,0]=0;CD=un(CD);C=ae(CD);C[-1,0]=180;cl_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CD,axis=0),axis=1))]
print('끝·홈',{k:C[i].round(1).tolist() for k,i in dict(L1=t1,N1=n1,L2=t2,N2=n2,L3=t3,E=t4).items()})
mid=lambda f:np.array([0.,np.sin(np.radians(f)),np.cos(np.radians(f))])      # 가운데 선 위의 점(앞 0도 → 정수리 90도 → 뒤 180도)
fV=C[0,1]
def slp(a,b,t):w=np.arccos(np.clip(a@b,-1,1));return (np.sin((1-t)*w)[:,None]*a+np.sin(t*w)[:,None]*b)/np.sin(w)
def curve(P,n=41):   # 방향 점들 → 호길이로 고른 곡선
    P=un(np.array(P));l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return un(PCh(l,P,axis=0)(np.linspace(0,l[-1],n)))
gd_=lambda n,a,b:[dirv(np.array([x]),np.array([y]))[0] for x,y in BG[n][a:b:9]]
iaz=lambda a,lo:lo+int(np.abs(C[lo:,0]-a).argmin())
GU=[];cnt=lambda k:int(round(k*float(os.environ.get('DN','1'))))
GU.append((0,curve(CD[:t1+1][::max(1,t1//24)].tolist()+([CD[t1]] if t1%max(1,t1//24) else [])),t1))
g=[mid(BG['g1'][0][1]+.3)]+gd_('g1',8,52)+[CD[n1]];GU.append((cnt(7),curve(g),n1))
g=[mid(BG['g1'][0][1]+5.5),dirv(np.array([11.]),np.array([BG['g1'][:,1].max()+3.5]))[0]]+gd_('g2',10,52)+[CD[n2]];GU.append((cnt(8),curve(g),n2))
g=[mid(BG['g3'][0][1])]+gd_('g3',5,56)+[CD[t3]];GU.append((cnt(8),curve(g),t3))
g=[mid(BG['g4'][0][1])]+gd_('g4',5,54)+[dirv(np.array([75.]),np.array([6.]))[0],CD[t4]];GU.append((cnt(6),curve(g),t4))
T41=np.linspace(0,1,41)
for f,a,k in((78,97,5),(94,116,6),(108,137,6),(120,158,6)):i=iaz(a,t4+2);GU.append((cnt(k),un(slp(mid(f),CD[i],T41)),i))
GU.append((cnt(6),un(slp(mid(132),CD[-1],T41)),len(C)-1))
u=np.cumsum([k for k,_,_ in GU]);nc=u[-1]+1;GG=np.array([c for _,c,_ in GU]);nr=int(os.environ.get('NR','28'))
w=np.linspace(0,1,nr);tt=np.interp(w,[0,.10,.9,1],[0,.055,.93,1]);tt=np.clip(g1(tt,1,mode='nearest'),0,1);tt[0]=0;tt[-1]=1
W0=un(PCh(u,GG,axis=0)(np.arange(nc)));W0=un(PCh(T41,W0.transpose(1,0,2),axis=0)(tt)).transpose(1,0,2)      # (열, 행, 3)
# 아랫변: 홈·끝 사이를 머리끝 선 위에 고르게
en=np.zeros(nc);
for (ua,ia_),(ub,ib_) in zip([(u[k],GU[k][2]) for k in range(len(GU)-1)],[(u[k],GU[k][2]) for k in range(1,len(GU))]):
    ks=[(ua,ia_),(ub,ib_)]
    if (ia_,ib_)==(n1,n2):ks=[(ua,ia_),((ua+ub)//2,t2),(ub,ib_)]
    for (a_,x_),(b_,y_) in zip(ks[:-1],ks[1:]):en[a_:b_+1]=np.linspace(cl_[x_],cl_[y_],b_-a_+1)
E_=un(np.stack([np.interp(en,cl_,CD[:,i]) for i in range(3)],1));
for kt,ti,pa,pe in((1,t1,.7,-.8),(None,t2,1.1,-.8)):      # 다발 끝을 한 점으로 뽑는다
    kt=0 if kt==1 else (u[1]+u[2])//2 if kt is None else kt;e0=ae(E_[kt:kt+1])[0];tg_=dirv(np.array([e0[0]+pa]),np.array([e0[1]+pe]))[0];E_[kt]=tg_
    for j,wj in((1,.60),(-1,.55),(2,.28),(-2,.25),(3,.08),(-3,.08)):
        if 0<=kt+j<nc:E_[kt+j]=un(E_[kt+j]*(1-wj)+tg_*wj)
if True:L_e=un(CD[t1]);W0[0]=un(W0[0]+(E_[0]-L_e)[None]*(tt**6)[:,None])
d_=E_-W0[:,-1];W0=un(W0+d_[:,None]*(tt**2.2)[None,:,None]);W0[:,0,0]=0;W0[-1,:,0]=0
fix=np.zeros(W0.shape[:2],bool);fix[0]=fix[-1]=True;fix[:,0]=fix[:,-1]=True
for _ in range(14):   # 안쪽만 고르게 편다(결 선은 약하게 유지)
    nb=(W0[:-2,1:-1]+W0[2:,1:-1])*.5;X_=W0.copy();X_[1:-1,1:-1]=un(.7*W0[1:-1,1:-1]+.3*nb);W0=np.where(fix[...,None],W0,X_)
hd_=lambda d:rl(h,*ae(d.reshape(-1,3)).T).reshape(d.shape[:-1]);RD=lambda d:R(d.reshape(-1,3)).reshape(d.shape[:-1])
Hr=hd_(W0);Rr=RD(W0);azc=np.abs(ae(W0[:,-1])[:,0]);thn=ss(68,88,azc)      # 옆·뒤 밑단은 얇게
Hr[:,-1]-=.010*(1-thn)+.004*thn;Hr[:,-2]-=.0025*(1-thn);wl_=np.ones(nr);wl_[-2:]=[.7,.45];Hr=np.maximum(Hr,Rr+.006+.010*wl_[None]*ss(95,110,ae(W0)[...,0]))
if True:      # 이마 아치 변도 둥글게
    Hr[0]-=.009*ss(0,.15,tt);Hr[1]-=.002*ss(0,.15,tt)
kr_=float(os.environ.get('ROOT','.74'))*np.exp(-(np.arange(nc)/4.2)**1.8)[:,None]*ss(.40,.05,tt)[None];Hr=Rr+(Hr-Rr)*(1-kr_)      # 가르마가 갈라지는 뿌리는 이마에 눌러 붙인다
lay=[(W0,Hr)]
# 안쪽 면: 끝선을 돌아 들어가 숨는 자리까지 네 줄(아랫변), 왼변은 세 줄
def inner(edge,inn,k):
    o=[]
    for f_,dp in k:d=un(edge*(1-f_)+inn*f_);H_=hd_(d)-dp;o.append((d,np.maximum(H_,RD(d)+.002)))
    return o
V_=[];Q_=[]
def add(d,r_):b_=sum(len(x) for x in V_);V_.append(HOx+d.reshape(-1,3)*r_.reshape(-1,1));return b_+np.arange(r_.size).reshape(r_.shape)
I0=add(W0,Hr);q4=lambda I:np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);Q_.append(q4(I0))
# 둘레 고리(왼변 위→아래, 아랫변 왼→오른)를 한 줄로 이어 안으로 말아 넣는다
ring=np.concatenate([I0[0,:],I0[1:,-1]]);rd=np.concatenate([W0[0],W0[1:,-1]]);k3=min(4,nc-1)
ri=np.concatenate([W0[k3,:],np.stack([W0[c,-1-4] for c in range(1,nc)])]);ri=np.stack([g1(ri[:,i],1.2,mode='nearest') for i in range(3)],1);ri[0,0]=0;ri[-1,0]=0;ri=un(ri)
rt=np.concatenate([np.zeros(nr),thn[1:]]);pv=ring
cc_=np.arange(nc);tw=np.maximum(np.exp(-(cc_/2.2)**2),np.exp(-((cc_-(u[1]+u[2])//2)/2.4)**2));tw=np.concatenate([ss(.72,1,tt)*tw[0],tw[1:]])      # 끝일수록 얇게
root=np.concatenate([ss(.42,.16,tt),np.zeros(nc-1)])      # 가르마 앞 뿌리: 안쪽 면이 이마 헤어라인까지 내려가 붙는다
for f_,dp in((.06,.020),(.35,.032),(1.,.046)):
    d=un(rd*(1-f_)+ri*f_);ke_=np.concatenate([kr_[0],kr_[1:,-1]]);r_=np.maximum(RD(d)+(hd_(d)-RD(d))*(1-ke_)-dp*(1-.4*rt)*(1-.6*tw),RD(d)+.0015-.006*rt);kr=root*{.06:.30,.35:.72,1.:1.}[f_];r_=r_*(1-kr)+(RD(d)-.002)*kr;J=add(d,r_);Q_.append(np.stack([pv[:-1],pv[1:],J[1:],J[:-1]],-1));pv=J
def mirror(V,Q,seam):
    n=len(V);on=np.abs(V[:,0])<1e-7;on&=seam;mp=np.arange(n)+n;mp[on]=np.nonzero(on)[0];V2=np.concatenate([V,V*[-1,1,1]]);Q2=np.concatenate([Q,mp[Q][:,::-1]]);us=np.zeros(2*n,bool);us[Q2.ravel()]=1;m_=np.cumsum(us)-1;return V2[us],m_[Q2]
V1,Q1=np.concatenate(V_),np.concatenate(Q_)
def orient_(V,Q):   # 바깥을 보게
    n=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);return Q if (n[:len(Q)//2]*(V[Q].mean(1)-HOx)[:len(Q)//2]).sum()>0 else Q[:,::-1]
Q1=orient_(V1,Q1);V1,Q1=mirror(V1,Q1,np.ones(len(V1),bool))
# 밑띠: 이마 헤어라인~구레나룻(윗머리 밑으로 숨는다)
bc=find_contours(np.where(np.arange(ne)[:,None]*0+1>0,SD['base'],0)[:,ia],0.);bc=max(bc,key=len);bc=np.stack([bc[:,1]*.25,EL[0]+bc[:,0]*(EL[1]-EL[0])],1)
if bc[0,0]>bc[-1,0]:bc=bc[::-1]
bd=dirv(bc[:,0],bc[:,1]);bd=np.stack([g1(bd[:,i],2,mode='nearest') for i in range(3)],1);stop=int(np.nonzero(bc[:,0]>=97)[0][0]);bd=un(bd[:stop+1]);bd[0,0]=0;bd=un(bd);bl_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(bd,axis=0),axis=1))];nb_=int(os.environ.get('NB','38'))
be=un(np.stack([np.interp(np.linspace(0,bl_[-1],nb_),bl_,bd[:,i]) for i in range(3)],1));ba=ae(be);sb_=ss(55,64,ba[:,0])
tp=np.stack([ba[:,0],np.where(ba[:,0]<62,ba[:,1]+26,np.maximum(ba[:,1]+15,4+6*ss(62,75,ba[:,0])))],1);tp=np.stack([g1(tp[:,i],1.5,mode='nearest') for i in range(2)],1);tp[0,0]=0
P0=dirv(tp[:,0],tp[:,1]);rows=[];
for f_,up in((0,-.006),(0,.003),(.06,.013),(.18,.016),(.4,.014),(.7,.012),(1,.012)):
    d=un(be*(1-f_)+P0*f_);d[0,0]=0;d=un(d);a_=ae(d);hm=rl(h,a_[:,0],a_[:,1]);r_=R(d)+up*(1+.0*sb_);r_=np.where((f_>=.55),np.minimum(r_,hm-.012),r_);rows.append(HOx+d*np.maximum(r_,R(d)+min(up,.002))[:,None])
B_V=np.stack(rows,1);I=np.arange(B_V.shape[0]*B_V.shape[1]).reshape(B_V.shape[:2]);Bv=B_V.reshape(-1,3);Bq=orient_(Bv,q4(I));Bv,Bq=mirror(Bv,Bq,np.ones(len(Bv),bool))
import trimesh
TR=np.concatenate([Q1[:,[0,1,2]],Q1[:,[0,2,3]]]);RY=trimesh.Trimesh(V1,TR,process=False).ray
def hm_(d):   # 성긴 격자 겉면의 실제 높이
    loc,ir,_=RY.intersects_location(np.repeat(HOx[None],len(d),0),d,multiple_hits=True);o=np.zeros(len(d));np.maximum.at(o,ir,np.linalg.norm(loc-HOx,axis=1));return np.where(o>0,o,hd_(d))
for l in LK:
    if 'nt' in l:dl=un(l['V']-HOx);l['V']=l['V']+dl*(hm_(dl)-hd_(dl))[:,None]
dl=un(Bv-HOx);rb=np.linalg.norm(Bv-HOx,axis=1);hm2=np.full(len(dl),9.)      # 밑머리는 윗머리 겉면보다 늘 2.4cm 안쪽
for ja in(-1.5,0,1.5):
    for je in(-1.5,0,1.5):q_=ae(dl);e_=dirv(q_[:,0]+ja,q_[:,1]+je);loc,ir,_=RY.intersects_location(np.repeat(HOx[None],len(e_),0),e_,multiple_hits=True);o=np.zeros(len(e_));np.maximum.at(o,ir,np.linalg.norm(loc-HOx,axis=1));hm2=np.where(o>0,np.minimum(hm2,o),hm2)
Bv=HOx+dl*np.where(np.abs(ae(dl)[:,0])<66,np.maximum(np.minimum(rb,hm2-.024),R(dl)-.01),rb)[:,None]
Vs=[Bv,V1];Qs=[Bq,Q1];Ks=[np.zeros(len(Bv),int),np.ones(len(V1),int)];names_=['밑머리·구레나룻','윗머리'];lay_=[-1,5]
for l in LK:
    if 'nt' not in l:continue
    flow.orient(l) if hasattr(flow,'orient') else None
    Vs.append(l['V']);Qs.append(l['Q']);Ks.append(np.full(len(l['V']),len(names_)));names_.append(l['name']);lay_.append(6)
of=np.cumsum([0]+[len(v) for v in Vs]);V=np.concatenate(Vs);Q=np.concatenate([q+o for q,o in zip(Qs,of)]);K=np.concatenate(Ks)
fn=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]);N=np.zeros_like(V)
for j in range(4):np.add.at(N,Q[:,j],fn)
N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
# 사각형을 가를 대각선은 더 편평한 쪽으로
def cq(a,b,c,d):n1_=np.cross(V[b]-V[a],V[c]-V[a]);n2_=np.cross(V[c]-V[a],V[d]-V[a]);return (n1_*n2_).sum(1)/(np.linalg.norm(n1_,axis=1)*np.linalg.norm(n2_,axis=1)+1e-15)
f1=cq(*Q.T);f2=cq(Q[:,1],Q[:,2],Q[:,3],Q[:,0]);Qr=np.where((f2>f1+.002)[:,None],np.roll(Q,-1,1),Q);F_=np.concatenate([Qr[:,[0,1,2]],Qr[:,[0,2,3]]])
Hh_,hq,_=hd.head(12)
def ao_(v,f,p,n):return np.asarray(igl.ambient_occlusion(np.ascontiguousarray(v),np.ascontiguousarray(f.astype(np.int64)),np.ascontiguousarray(p+n*.004),np.ascontiguousarray(n),256)).ravel()
Hf=np.concatenate([hq[:,[0,1,2]],hq[:,[0,2,3]]]);nm_=(K<2);n0=nm_.sum();Fm=F_[F_.max(1)<n0]      # 삐친 끝은 빼고 잰다(덮인 자리가 톱니로 비치지 않게)
AO=np.ones(len(V));AO[:n0]=ao_(np.concatenate([V[:n0],Hh_]),np.concatenate([Fm,Hf+n0]),V[:n0],N[:n0]);AO[n0:]=ao_(np.concatenate([V,Hh_]),np.concatenate([F_,Hf+len(V)]),V[n0:],N[n0:])
ED=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)])
def smo(x,m):
    for _ in range(m):y=np.zeros(len(V));k=np.zeros(len(V));np.add.at(y,ED[:,0],x[ED[:,1]]);np.add.at(y,ED[:,1],x[ED[:,0]]);np.add.at(k,ED[:,0],1);np.add.at(k,ED[:,1],1);x=.5*x+.5*y/np.maximum(k,1)
    return x
AO=smo(AO,2);kin=(K==1)&((N*un(V-HOx)).sum(1)<-.1);AO[kin]=np.maximum(AO[kin],.95);out_=np.arange(len(V));I1=np.nonzero((K==1)&((N*un(V-HOx)).sum(1)>.35))[0];kd_=KT_(V[I1])
for i_ in range(2,len(names_)):
    I=np.nonzero(K==i_)[0];nn_=HN[1]*2-2;row=np.arange(len(I))//nn_;up_=(np.arange(len(I))%nn_)<HN[1];dd_,jj_=kd_.query(V[I],k=4);w_=1/(dd_+1e-4);w_/=w_.sum(1)[:,None];ne_=(AO[I1][jj_]*w_).sum(1);f_=np.where(up_,ss(.75,1,row/(HN[0]-1))*.5,ss(.6,.95,row/(HN[0]-1))*.6);AO[I]=ne_*(1-f_)+AO[I]*f_
q1_=np.einsum('ij,ij->i',np.cross(V[Q[:,1]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,0]]),fn);q2_=np.einsum('ij,ij->i',np.cross(V[Q[:,3]]-V[Q[:,2]],V[Q[:,1]]-V[Q[:,2]]),fn)
_b=(q1_<0)|(q2_<0);_a=ae(un(V[Q[_b]].mean(1)-HOx));print('가르마 시작',[round(float(x),1) for x in ae(np.array([c[0] for c in GG]))[:,1]],BG['g1'][::12].round(0).tolist(),BG['g2'][::12].round(0).tolist());print('뒤집힘 자리',[(int(a),int(b),int(k)) for (a,b),k in zip(_a,K[Q[_b][:,0]]) if a>=0][:40]);print('사각형',len(Q),'점',len(V),'삼각형 면',int((Q[:,2]==Q[:,3]).sum()),'뒤집힌 면',int(((q1_<0)|(q2_<0)).sum()),'윗머리',len(Q1),'밑머리',len(Bq))
np.savez(OUT,names=np.array(names_),layer=np.array(lay_),V=V,F=F_,Q=Q,N=N,T=np.full(len(V),.5),U=np.zeros(len(V)),G=np.array(lay_)[K],K=K,AO=AO,cv=np.zeros(len(V)))
