"""주민 몸 사각형 메시 만들기 (2026-12-22).
옛 몸(삼각형, 게임에서 뽑은 /tmp/b2.json)을 부피로 바꿔 살짝 흐려 울퉁불퉁을 없앤 겉면을 만들고,
그 위에 줄이 이어진 사각형 격자(몸통·팔·손·다리·발·머리·귀)를 얹어 고르게 편다. 결과: quad.json
  python3 quadbody.py /tmp/b2.json quad.json"""
import json,sys,numpy as np
from scipy import ndimage as nd
from scipy.optimize import lsq_linear
D=json.load(open(sys.argv[1]));P=np.array(D['P']).reshape(-1,3);T=np.array(D['SI']).reshape(-1,3);J=np.array(D['J']).reshape(-1,4);W=np.array(D['W']).reshape(-1,4)
wt=lambda *j:(np.isin(J,j)*W).sum(1)
def occ(T,o,h,n,ss=2):
    """광선 홀짝(x·z 두 방향 평균)으로 안팎 — 칸마다 ss² 광선"""
    out=np.zeros(n,np.float32)
    for ax in(0,2):
        a,b=[i for i in range(3) if i!=ax]
        hs=h/ss;na,nb=n[a]*ss,n[b]*ss;tri=P[T];hit=[]
        A2=(tri[:,:,a]-o[a])/hs-.5+1.7e-4;B2=(tri[:,:,b]-o[b])/hs-.5+2.3e-4;C2=(tri[:,:,ax]-o[ax])/h-.5
        for t in range(len(tri)):
            x,y,z=A2[t],B2[t],C2[t];x0,x1=int(np.ceil(x.min())),int(np.floor(x.max()));y0,y1=int(np.ceil(y.min())),int(np.floor(y.max()))
            x0=max(x0,0);y0=max(y0,0);x1=min(x1,na-1);y1=min(y1,nb-1)
            if x1<x0 or y1<y0:continue
            d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(d)<1e-14:continue
            X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1),indexing='ij')
            u=((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/d;v=((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/d;w=1-u-v
            m=(u>=0)&(v>=0)&(w>=0)
            if m.any():hit.append(np.stack([X[m],Y[m],(u*z[0]+v*z[1]+w*z[2])[m]],1))
        H=np.concatenate(hit);k=(H[:,0]*nb+H[:,1]).astype(int);q=np.lexsort((H[:,2],k));k=k[q];z=H[q,2]
        col=np.zeros((n[a],n[b],n[ax]),np.float32);st=np.r_[0,np.nonzero(np.diff(k))[0]+1,len(k)]
        for s,e in zip(st[:-1],st[1:]):
            zz=z[s:e];ia,ib=divmod(k[s],nb)
            for c in range(0,len(zz)-1,2):
                lo,hi=max(0,int(np.ceil(zz[c]))),min(n[ax]-1,int(np.floor(zz[c+1])))
                if hi>=lo:col[ia//ss,ib//ss,lo:hi+1]+=1/ss**2
        out+=np.transpose(col,[ [a,b,ax].index(i) for i in range(3)])/2
    return out
class Field:
    def __init__(s,T,lo,hi,h,sig):
        s.o=np.array(lo);s.h=h;n=tuple(int(np.ceil((b-a)/h)) for a,b in zip(lo,hi));O=occ(T,s.o,h,n)
        # 옛 몸엔 골반이 없다(옷 밑) — 허리 단면을 내리고 허벅지 단면을 올려 메운다
        k=lambda y:int((y-s.o[1])/h);
        if hi[1]>.3:
            t=O[:,k(.272)].copy()
            for q in range(k(.216),k(.272)):O[:,q]=t
        l=O[:,k(.185)].copy()
        for q in range(k(.185),min(k(.222),n[1])):O[:,q]=np.maximum(l,O[:,q] if q>=k(.216) else 0)
        b=nd.gaussian_filter(O,sig/h);from scipy.special import erfinv
        near=erfinv(np.clip(2*b-1,-.98,.98))*np.sqrt(2)*sig;m=b>.5;far=nd.distance_transform_edt(m)*h-nd.distance_transform_edt(~m)*h
        w=np.clip((np.abs(b-.5)-.42)/.06,0,1);s.f=near*(1-w)+far*w;s.g=np.gradient(nd.gaussian_filter(s.f,.8),h)
    def __call__(s,p):return nd.map_coordinates(s.f,((p-s.o)/s.h-.5).T,order=1,mode='nearest')
    def grad(s,p):
        c=((p-s.o)/s.h-.5).T;return np.stack([nd.map_coordinates(g,c,order=1,mode='nearest') for g in s.g],1)
    def proj(s,p,it=4,mx=.006):
        p=p.copy()
        for _ in range(it):
            g=s.grad(p);l=(g*g).sum(1)+.05;d=-(s(p)/l)[:,None]*g;m=np.linalg.norm(d,axis=1);p+=d*np.minimum(1,mx/np.maximum(m,1e-9))[:,None]
        return p
    def cast(s,o,d,r0,r1,first=False):
        """중심에서 바깥으로: 마지막(기본)/첫 번째로 겉면을 지나는 거리"""
        r=np.linspace(r0,r1,240);o=np.broadcast_to(o,d.shape);v=s((o[:,None]+d[:,None]*r[None,:,None]).reshape(-1,3)).reshape(len(d),-1);ins=v>0
        out=[]
        for i in range(len(d)):
            q=np.nonzero(ins[i,:-1]&~ins[i,1:])[0]
            out.append(r[(q[0] if first else q[-1])] if len(q) else (r1*.92 if ins[i,2] else r0))
        return o+d*np.array(out)[:,None]
# ---- 메시
V=[];Q=[]
def add(p):V.append(np.array(p,float));return len(V)-1
def grid(I,flip=False):
    for a in range(len(I)-1):
        for b in range(len(I[0])-1):
            q=[I[a][b],I[a][b+1],I[a+1][b+1],I[a+1][b]];Q.append(q[::-1] if flip else q)
def build():
    # 팔 축·손 (오른쪽 +x)
    R=P[:,0]>0;fa=P[R&(wt(7)>.9)];h=P[R&(wt(8)>.95)].mean(0);c0=fa.mean(0);a=h-c0;a/=np.linalg.norm(a);
    ctr=lambda t:c0+a*t
    HR=np.linalg.norm(P[R&(wt(8)>.95)]-h,axis=1).mean();tH=(h-c0)@a;RA=np.median(np.linalg.norm((fa-c0)-((fa-c0)@a)[:,None]*a,axis=1));print('arm r',RA,'hand r',HR,'tH',tH,'axis',a,'c0',c0)
    bodyT=T;F=Field(bodyT,(-.03,-.03,-.09),(.36,.56,.29),.0025,.0065);FF=Field(bodyT,(-.03,-.03,-.09),(.24,.24,.29),.002,.0065);print('field')
    nh=28;i0,i1,j0=11,17,9      # 몸통 반바퀴 칸, 진동 구멍(칸 i0..i1, 줄 j0..j0+6)
    ys=np.r_[np.linspace(.222,.352,j0,endpoint=False),np.linspace(.352,.47,7)];ZC=.0888
    th=np.linspace(0,np.pi,nh+1);dirs=np.stack([np.sin(th),0*th,np.cos(th)],1)
    # 옆(팔) 방향으로 몰리지 않게 단면 둘레 길이로 고르게
    def ring(y,o_=None):
        t=np.linspace(0,np.pi,181);d=np.stack([np.sin(t),0*t,np.cos(t)],1);p=F.cast(np.array([0,y,ZC]),d,.02,.165);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);return np.stack([np.interp(u,s,p[:,k]) for k in range(3)],1)
    G=[]
    for y in ys:G.append([add(q) for q in ring(y)])
    # 어깨 위 → 목
    C=np.array([0,.40,ZC]);top=np.array([V[i] for i in G[-1]]);nr=np.array([[.062*np.sin(t),.545,.083+.055*np.cos(t)] for t in th])
    for k in range(1,8):
        f=k/7;m=top*(1-f)+nr*f;d=m-C;d/=np.linalg.norm(d,axis=1)[:,None];p=F.cast(C,d,.03,.2) if k<6 else m;G.append([add(q) for q in p])
    I=np.array(G);hole=[(j,i) for j in range(j0,j0+6) for i in range(i0,i1)]
    for j in range(len(G)-1):
        for i in range(nh):
            if (j,i) in hole:continue
            Q.append([I[j,i],I[j,i+1],I[j+1,i+1],I[j+1,i]])
    for j in range(j0+1,j0+6):
        for i in range(i0+1,i1):V[I[j,i]]=None
    # 팔: 구멍 둘레 24 → 손목 → 손 공
    per=[I[j0,i] for i in range(i0,i1)]+[I[j,i1] for j in range(j0,j0+6)]+[I[j0+6,i] for i in range(i1,i0,-1)]+[I[j,i0] for j in range(j0+6,j0,-1)]
    e1=np.array([0,0,1.]);e1-=a*(e1@a);e1/=np.linalg.norm(e1);e2=np.cross(a,e1)
    pp=np.array([V[i] for i in per])-c0;an=np.unwrap(np.arctan2(pp@e2,pp@e1));sg=np.sign(an[-1]-an[0]);a0=(an-sg*np.arange(24)*2*np.pi/24).mean();ang=a0+sg*np.arange(24)*2*np.pi/24
    dr=np.cos(ang)[:,None]*e1+np.sin(ang)[:,None]*e2;tw=tH-np.sqrt(max(HR**2-RA**2,1e-6));TS=np.linspace(-.062,tw,14);prev=per;ARM={};rows=[per]
    for k,t in enumerate(TS):
        r=[]
        for m in range(24):
            q=ctr(t)+dr[m]*(RA if t>0 else RA+.008*(-t/.06));i=add(q);r.append(i);ARM[i]=(t,m)
        rows.append(r)
    ph0=np.arcsin(RA/HR);HND={};nph=9
    for k in range(1,nph):
        ph=ph0+(np.pi*.80-ph0)*k/(nph-1);r=[]
        for m in range(24):
            u=-a*np.cos(ph)+dr[m]*np.sin(ph);i=add(h+HR*u);r.append(i);HND[i]=1
        rows.append(r)
    for A,B in zip(rows,rows[1:]):
        for m in range(24):Q.append([A[m],A[(m+1)%24],B[(m+1)%24],B[m]])
    cap=np.zeros((7,7),int);last=rows[-1]
    for i in range(6):cap[0,i]=last[i];cap[i,6]=last[6+i];cap[6,6-i]=last[12+i];cap[6-i,0]=last[18+i]
    cv=lambda i,j:V[cap[i,j]]
    for i in range(1,6):
        for j in range(1,6):
            s,t=j/6,i/6;q=(1-s)*cv(i,0)+s*cv(i,6)+(1-t)*cv(0,j)+t*cv(6,j)-((1-s)*(1-t)*cv(0,0)+s*(1-t)*cv(0,6)+(1-s)*t*cv(6,0)+s*t*cv(6,6));u=q-h;cap[i,j]=add(h+u/np.linalg.norm(u)*HR);HND[cap[i,j]]=1
    grid(cap.tolist())
    # 다리: 몸통 아래 고리 반 28 + 가랑이 띠 8 = 36
    b=I[0];fz,bz=V[b[0]],V[b[-1]];cr=[]
    for k in range(1,8):
        f=k/8;q=bz*(1-f)+fz*f;q=np.array([0,.222-.012*np.sin(np.pi*f),q[2]]);cr.append(add(q))
    lr=list(b)+cr;NL=len(lr);assert NL==36
    LX=.0945*.91;LZ=.0885;LL=np.array([V[i] for i in lr]);la=np.unwrap(np.arctan2(LL[:,0]-LX,LL[:,2]-LZ));u0=(la-np.sign(la[-1]-la[0])*np.arange(36)*2*np.pi/36).mean();la=u0+np.sign(la[-1]-la[0])*np.arange(36)*2*np.pi/36
    ld=np.stack([np.sin(la),0*la,np.cos(la)],1);LEG={};prev=lr;yy=np.r_[np.linspace(.205,.112,8),.1,.088,.077,.066,.056,.046,.036,.026,.016,.007]
    for y in yy:
        f=np.clip((.1-y)/.05,0,1);f=f*f*(3-2*f);cz=LZ+.022*f;d=ld
        p=FF.cast(np.array([LX,y,cz]),d,.005,.17,first=True);p[:,0]=np.maximum(p[:,0],.003);r=[add(q) for q in p]
        for A in range(36):Q.append([r[A],r[(A+1)%36],prev[(A+1)%36],prev[A]])
        prev=r
    # 발바닥 10×8
    n1,n2=8,10;cap=np.zeros((n1+1,n2+1),int);off=int(np.argmax([V[i][2] for i in prev]))-4;L=[prev[(i+off)%36] for i in range(36)]  # 앞 가운데가 짧은 변 가운데
    for i in range(n1):cap[i,0]=L[i]
    for j in range(n2):cap[n1,j]=L[n1+j]
    for i in range(n1):cap[n1-i,n2]=L[n1+n2+i]
    for j in range(n2):cap[0,n2-j]=L[2*n1+n2+j]
    for i in range(1,n1):
        for j in range(1,n2):
            s,t=j/n2,i/n1;q=(1-s)*V[cap[i,0]]+s*V[cap[i,n2]]+(1-t)*V[cap[0,j]]+t*V[cap[n1,j]]-((1-s)*(1-t)*V[cap[0,0]]+s*(1-t)*V[cap[0,n2]]+(1-s)*t*V[cap[n1,0]]+s*t*V[cap[n1,n2]]);q[1]=-.002;cap[i,j]=add(q)
    e=[V[cap[4,5]],V[cap[4,6]],V[cap[5,6]]];grid(cap.tolist(),bool(np.cross(e[1]-e[0],e[2]-e[1])[1]>0))
    # ---- 고르게 펴기(접선 방향 이웃 평균) + 겉면에 붙이기
    keep=[i for i,v in enumerate(V) if v is not None];mp={k:n for n,k in enumerate(keep)};X=np.array([V[i] for i in keep]);q=np.array([[mp[i] for i in f] for f in Q]);ARMi={mp[k]:v for k,v in ARM.items()};HNDi={mp[k] for k in HND}
    n=len(X);E=set()
    for f in q:
        for k in range(4):E.add((min(f[k],f[(k+1)%4]),max(f[k],f[(k+1)%4])))
    E=np.array(sorted(E));seam=np.zeros(n,bool);cnt={}
    for f in q:
        for k in range(4):e=(min(f[k],f[(k+1)%4]),max(f[k],f[(k+1)%4]));cnt[e]=cnt.get(e,0)+1
    bd=[e for e,c in cnt.items() if c==1]
    for e in bd:
        for i in e:seam[i]=True
    topn=np.zeros(n,bool);topn[[mp[i] for i in G[-1]]]=True
    deg=np.zeros(n);np.add.at(deg,E[:,0],1);np.add.at(deg,E[:,1],1);isS=seam&(np.abs(X[:,0])<.02)&~topn
    # 이음선(x=0) 점은 거울 이웃을 더한다: 이음선 밖 이웃을 두 번 세고 x=0
    isleg=X[:,1]<.2;fix=topn.copy()
    for i in ARMi:
        if ARMi[i][0]>.034:fix[i]=True
    for i in HNDi:fix[i]=True
    ta=np.array([(p-c0)@a for p in X])
    for it in range(260):
        S=np.zeros_like(X);C=np.zeros(n)
        wA=np.where(isS[E[:,0]]&~isS[E[:,1]],2.,1.);wB=np.where(isS[E[:,1]]&~isS[E[:,0]],2.,1.)
        np.add.at(S,E[:,0],X[E[:,1]]*wA[:,None]);np.add.at(C,E[:,0],wA);np.add.at(S,E[:,1],X[E[:,0]]*wB[:,None]);np.add.at(C,E[:,1],wB)
        d=S/C[:,None]-X;d[isS,0]=0;d[fix]=0
        g=np.where(isleg[:,None],FF.grad(X),F.grad(X));g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;d-=(d*g).sum(1)[:,None]*g;X=X+.5*d
        Y=np.where(isleg[:,None],FF.proj(X,2),F.proj(X,2));Y[fix]=X[fix];X=Y;X[isS,0]=0
        for i,(t,m) in ARMi.items():   # 팔: 어깨 쪽은 겉면, 아래로 갈수록 곧은 원기둥
            if t<=.034:
                tt=(X[i]-c0)@a;k=np.clip((tt+.075)/.105,0,1);k=k*k*k*(k*(6*k-15)+10);p=ctr(tt);r=X[i]-p;l=np.linalg.norm(r);X[i]=p+r/l*(l*(1-k)+RA*k)
        X[:,0]=np.maximum(X[:,0],0)
    # 어깨→팔 이음: 겉면에 남은 꺾임을 이웃 평균으로 마저 편다(좁은 띠)
    tt=(X-c0)@a;rr=np.linalg.norm(X-c0-tt[:,None]*a,axis=1);side=np.zeros(n,bool);side[[mp[i] for i in per]]=True;side[list(ARMi)]=True
    w=np.where(side,np.clip((tt+.115)/.04,0,1)*np.clip((.05-tt)/.03,0,1),0);w[isS]=0
    for i in HNDi:w[i]=0
    for q_ in range(40):   # Taubin: 가늘어지지 않게 +/− 번갈아
        S=np.zeros_like(X);C=np.zeros(n);np.add.at(S,E[:,0],X[E[:,1]]);np.add.at(C,E[:,0],1);np.add.at(S,E[:,1],X[E[:,0]]);np.add.at(C,E[:,1],1);X=X+((-.53 if q_%2 else .5)*w)[:,None]*(S/C[:,None]-X)
    # 허리: 바지·속옷 허리단을 뚫지 않게 y .285 밑 몸통 살을 3.5mm 안으로
    g=F.grad(X);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;k=np.clip((.287-X[:,1])/.016,0,1)*np.clip((X[:,1]-.2)/.02,0,1)*(~side);X=X+g*(.0035*k)[:,None];X[isS,0]=0
    g=F.grad(X)
    print('half',n,len(q),'residual',np.abs(F(X)[~fix]).max())
    return X,q,isS,dict(RA=RA,HR=HR,h=h.tolist(),c0=c0.tolist(),a=a.tolist())
X,q,S,info=build()
# 거울
m=np.arange(len(X));mir=[];nx=len(X)
for i in range(len(X)):
    if S[i]:mir.append(i)
    else:mir.append(nx);nx+=1
MX=[X*[-1,1,1]];full=np.concatenate([X,(X*[-1,1,1])[~S]]);mir=np.array(mir);qf=np.concatenate([q,mir[q][:,::-1]])

# ---- 머리: 옛 머리 점을 중심에서 본 거리로 바꿔 구면조화로 매끈하게(귀·코 빼고) + 코는 둥근 언덕 하나. 격자 = 구로 부풀린 정육면체(가운데가 촘촘)
from scipy.special import sph_harm_y
hw=wt(4)>.5;H=P[hw];used=np.unique(T);hu=np.array([i for i in used if hw[i]]);H=P[hu];HC=np.array([0,.93,.06])
near=lambda x,y,z,r:np.linalg.norm(H*[1,1,1]-[x,y,z],axis=1)<r
def ylm(d,L):
    t=np.arccos(np.clip(d[:,1],-1,1));p=np.arctan2(d[:,0],d[:,2]);B=[]   # 극 = y, p=0 앞
    for l in range(L+1):
        for m in range(l+1):B.append(np.sqrt(2 if m else 1)*sph_harm_y(l,m,t,p).real)   # cos(mφ)만 = 좌우 대칭
    return np.stack(B,1)
ax=np.hypot(H[:,0],H[:,2]-.083);under=H[(H[:,1]<.6)&(ax>.09)];rim=H[(ax>.085)&(ax<.11)&(H[:,1]<.62)][:,1];yb=np.percentile(rim,15) if len(rim) else .56;print('chin',yb,len(under))
gx,gz=np.meshgrid(np.linspace(-.09,.09,13),np.linspace(-.09,.09,13));m_=np.hypot(gx,gz)<.092;disc=np.stack([gx[m_],0*gx[m_]+yb,gz[m_]+.083],1)
nH=len(H);keepH=(H[:,1]>.585)|(ax>.09);H=np.concatenate([H,disc]);keepH=np.r_[keepH,np.ones(len(disc),bool)]
d=H-HC;r=np.linalg.norm(d,axis=1);d/=r[:,None]
earR=(np.abs(H[:,0])>.325)&(H[:,1]>.68)&(H[:,1]<.885)&(H[:,2]>.055)&(H[:,2]<.245);keepH&=~earR
LH=12;B=ylm(d,LH);ok=keepH.copy();w=np.ones(len(H))
# 점이 몰린 곳(귀·코)이 끌지 않게 방향 칸마다 무게를 나눈다
kk=np.floor((np.arctan2(d[:,0],d[:,2])+np.pi)/.12)*1000+np.floor((d[:,1]+1)/.06);_,iv,ct=np.unique(kk,return_inverse=True,return_counts=True);w=1/ct[iv]
NZ=H[(np.abs(H[:,0])<.004)&(H[:,1]>.66)&(H[:,1]<.86)];
reg=np.array([1e-5*(l*(l+1))**2 for l in range(LH+1) for m in range(l+1)]);
for it in range(14):   # 튀어나온 점(귀·코)은 빼 가며 맞춘다
    A=B*w[:,None]*ok[:,None];c=np.linalg.solve(B.T@A+np.diag(reg),A.T@r);e=r-B@c
    ok=keepH&(e<max(.004,.03-.004*it))&(e>-.03)
print('head fit',len(H),ok.sum(),'rms',np.sqrt((e[ok]**2).mean()),'max',np.abs(e[ok]).max())
nose=(e>.006)&(H[:,1]>.66)&(np.abs(H[:,0])<.09)&(H[:,2]>.3);print('nose',nose.sum(),H[nose].min(0),H[nose].max(0),e[nose].max());nt=H[nose][np.argmax(e[nose])];print('tip',nt)
ear=(e>.005)&earR&(H[:,0]>0);ep=H[ear];print('ear',ear.sum(),ep.min(0),ep.max(0))
nd_=(nt*[0,1,1]-HC);nd_/=np.linalg.norm(nd_);NH_=e[nose].max()*.72
def Rh(u,nose_=True):
    q=ylm(u,LH)@c
    if nose_:
        x=u[:,0]*q;y=(u[:,1]-nd_[1])*q;f=np.exp(-(x/.032)**2-(np.where(y>0,y/.038,y/.027))**2);q=q+NH_*f*(u[:,2]>0)
    return q
n=26;sv=np.linspace(-1,1,n+1);y0=nd_[1]/nd_[2]
wx=np.tan(np.pi/4*(sv*(.55+.45*sv**2)));wy=y0+0*sv;fy=lambda s:np.where(s>0,y0+(1-y0)*np.tan(np.pi/4*np.abs(s)*(.6+.4*s**2)),y0-(1+y0)*np.tan(np.pi/4*np.abs(s)*(.6+.4*s**2)));wy=fy(sv);wz=np.tan(np.pi/4*sv)
HV={};HL=[];HQ=[]
def hv(p):
    k=tuple(np.round(p,6));
    if k not in HV:HV[k]=len(HL);HL.append(p)
    return HV[k]
for ax,sg in[(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]:
    g=[wx,wy,wz];a_,b_=[(1,2),(2,0),(0,1)][ax]
    I=[[hv(np.array([sg if k==ax else (g[a_][i] if k==a_ else g[b_][j]) for k in range(3)],float)) for j in range(n+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(n):
            q=[I[i][j],I[i+1][j],I[i+1][j+1],I[i][j+1]];HQ.append(q if sg>0 else q[::-1])
U=np.array(HL);HQ=np.array(HQ);U/=np.linalg.norm(U,axis=1)[:,None]
# 방향 위에서 고르게(앞 가운데는 촘촘하게 남기려고 조금만)
nb=[set() for _ in U]
for f in HQ:
    for k in range(4):nb[f[k]].add(f[(k+1)%4]);nb[f[(k+1)%4]].add(f[k])
for _ in range(6):
    M=np.array([U[list(s)].mean(0) for s in nb]);U=U+.5*(M-U);U/=np.linalg.norm(U,axis=1)[:,None]
HX=HC+U*Rh(U)[:,None]
# 귀: 납작한 타원체 — 옛 귀 점의 중심·축
ec=np.array([(ep[:,0].min()+ep[:,0].max())/2,(ep[:,1].min()+ep[:,1].max())/2,(ep[:,2].min()+ep[:,2].max())/2]);cc=np.cov((ep-ep.mean(0)).T);ew,ev=np.linalg.eigh(cc);print('ear c',ec,'axes',np.sqrt(ew),ev.round(2).tolist())
json.dump(dict(ep=ep.round(4).tolist()),open('/tmp/ear.json','w'))
m=8;sv=np.tan(np.pi/4*np.linspace(-1,1,m+1));EV={};EL=[];EQ=[]
def evx(p):
    k=tuple(np.round(p,6));
    if k not in EV:EV[k]=len(EL);EL.append(p)
    return EV[k]
for ax,sg in[(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]:
    a_,b_=[(1,2),(2,0),(0,1)][ax]
    I=[[evx(np.array([sg if k==ax else (sv[i] if k==a_ else sv[j]) for k in range(3)],float)) for j in range(m+1)] for i in range(m+1)]
    for i in range(m):
        for j in range(m):q=[I[i][j],I[i+1][j],I[i+1][j+1],I[i][j+1]];EQ.append(q if sg>0 else q[::-1])
EU=np.array(EL);EU/=np.linalg.norm(EU,axis=1)[:,None];EQ=np.array(EQ)
# 귀 겉면: 방향마다 옛 귀 점까지의 거리(부드럽게)
q=ep-ep.mean(0);lo,hi=np.percentile(q@ev,[1,99],axis=0);hz=(hi-lo)/2*1.05;mc=ep.mean(0)+ev@((hi+lo)/2);print('ear half',hz)
if np.linalg.det(ev)<0:ev[:,0]*=-1
EX=mc+(EU*hz)@ev.T
b0=len(full);HX0=np.concatenate([full,HX,EX,EX*[-1,1,1]]);ne=len(EX);nh_=len(HX)
QA=np.concatenate([qf,HQ+b0,EQ+b0+nh_,EQ[:,::-1]+b0+nh_+ne])
# 얼굴 판: 옛 자리의 방향 그대로 새 머리 겉면에서 1.6mm 띄운다
FP=np.array(D['FP']).reshape(-1,3);fu=FP-HC;fu/=np.linalg.norm(fu,axis=1)[:,None];FX=HC+fu*(Rh(fu)+.0016)[:,None]
fi=np.array(D['FI']).reshape(-1,3);fn=np.zeros_like(FX);tn=np.cross(FX[fi[:,1]]-FX[fi[:,0]],FX[fi[:,2]]-FX[fi[:,0]])
for k in range(3):np.add.at(fn,fi[:,k],tn)
def hnorm(u):   # 겉면 법선(수치)
    e=1e-3;o=[]
    t1=np.cross(u,[0,1,.01]);t1/=np.linalg.norm(t1,axis=1)[:,None];t2=np.cross(u,t1)
    p=lambda s:HC+(lambda w:w*Rh(w)[:,None])(s/np.linalg.norm(s,axis=1)[:,None])
    n=np.cross(p(u+e*t1)-p(u-e*t1),p(u+e*t2)-p(u-e*t2));n/=np.linalg.norm(n,axis=1)[:,None];return n*np.sign((n*u).sum(1))[:,None]
FN=hnorm(fu);print('face plate move',np.abs(np.linalg.norm(FX-FP,axis=1)).max(),np.linalg.norm(FX-FP,axis=1).mean())
json.dump(dict(V=HX0.round(5).tolist(),Q=QA.tolist(),nb=b0,nh=nh_,ne=ne,F=FX.round(5).tolist(),FN=FN.round(4).tolist(),info=info),open(sys.argv[2],'w'));print('all',len(HX0),len(QA))
# ---- pack.json에 넣기(python3 quadbody.py b2.json quad.json pack.json)
if len(sys.argv)>3:
    import base64;pk=json.load(open(sys.argv[3]));b=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
    pk['quad']=dict(v=b(np.round(HX0*16384),'<i2'),q=b(QA,'<u2'),nb=b0,fv=b(np.round(FX*16384),'<i2'),fn=b(np.round(FN*127),'i1'))
    json.dump(pk,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
