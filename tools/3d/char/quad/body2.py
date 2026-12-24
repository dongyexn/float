"""주민 몸·윗옷 새 설계 (v469). 몸통·목·어깨·팔은 치수로 직접 빚은 겉면, 다리·발은 옛 몸 부피.
팔 고리는 겨드랑이 아래 한 점(O)을 축으로 부채처럼 펼쳐진다 → 팔을 들면 부채가 펴지며 곧아진다. 윗옷은 같은 칸·같은 가중치."""
import json,sys,numpy as np
from scipy import ndimage as nd
from scipy.special import erfinv
from scipy.interpolate import PchipInterpolator as PC
sys.path.insert(0,'/home/claude/work')
D=json.load(open('/home/claude/work/b2.json'));OP=np.array(D['P']).reshape(-1,3);OT=np.array(D['SI']).reshape(-1,3);OJ=np.array(D['J']).reshape(-1,4);OW=np.array(D['W']).reshape(-1,4)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
s5=lambda a,b,x:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip((x-a)/(b-a),0,1))
# ================= 치수
ZC=.0905
yk=      [.200,.222,.25 ,.28 ,.31 ,.34 ,.37 ,.40 ,.43 ,.455,.475,.490,.505,.53 ,.58]
A_=PC(yk,[.146,.153,.159,.1625,.1610,.1545,.1465,.1385,.130,.119,.103,.081,.0625,.0535,.053])   # 반폭
ZF=PC(yk,[.166,.181,.194,.2015,.2045,.2050,.2045,.2020,.1965,.187,.175,.161,.1465,.1360,.1345])   # 앞: 원본(base15) 옆선에서 배 2cm·가슴 1.2cm를 뺀 값
ZB=PC(yk,[.016,.006,-.006,-.0130,-.0165,-.0180,-.0175,-.0160,-.0130,-.0070,.0020,.0120,.0235,.0325,.0330])  # 뒤: 원본 옆선에서 1.8~1.2cm를 뺀 값. 몸통 축이 다리 축(z .094)과 같아 똑바로 선다
NN=PC(yk,[2.5,2.5,2.55,2.6,2.6,2.55,2.5,2.45,2.35,2.25,2.15,2.05,2.,2.,2.])
def Rf(y,th):   # 몸통 단면 반지름(중심 ZC)
    a=A_(y);s,c=np.abs(np.sin(th)),np.cos(th);d=np.where(c>=0,ZF(y)-ZC,ZC-ZB(y));n=NN(y);return ((s/a)**n+(np.abs(c)/d)**n)**(-1/n)
def torso(p):
    y=p[...,1];th=np.arctan2(p[...,0],p[...,2]-ZC);r=np.hypot(p[...,0],p[...,2]-ZC);yy=np.clip(y,.2,.58);R=Rf(yy,th);g=(Rf(np.clip(yy+.004,.2,.58),th)-Rf(np.clip(yy-.004,.2,.58),th))/.008
    return np.maximum((r-R)/np.sqrt(1+g*g),.213-y)
def rcone(p,a,b,ra,rb):
    a,b=np.array(a),np.array(b);ab=b-a;t=np.clip(((p-a)@ab)/(ab@ab),0,1);return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
AX0=np.array([.1475,.4315,ZC-.0005]);AD=np.array([.625,-.7806,-.004]);AD/=np.linalg.norm(AD);TH=.240;HC=AX0+AD*TH;HR=.0705;TW=TH-np.sqrt(HR**2-.0395**2)
def body_f(p):
    q=p*np.array([1,1,1.]);q=q.copy();q[...,0]=np.abs(q[...,0]);t=torso(q)
    yoke=rcone(q,[.030,.458,.086],[.136,.4335,.0898],.036,.0432)
    arm=rcone(q,AX0,AX0+AD*.10,.0428,.0420);arm=np.minimum(arm,rcone(q,AX0+AD*.10,HC,.0420,.0395))
    # 다리: 원본처럼 엉덩이에서 뒤꿈치까지 곧은 기둥(옛 발·다리 부피와 합친다). 바지 통 안쪽 3mm 여유
    dx=np.abs(q[...,0]-.0880)/.0675;dz=np.abs(q[...,2]-.0770)/.0665;leg=((dx**2.4+dz**2.4)**(1/2.4)-1)*.067;leg=np.maximum(leg,np.maximum(q[...,1]-.225,.045-q[...,1]))
    return np.minimum(smin(smin(t,yoke,.034),arm,.024),leg)
class Field:
    def __init__(s,fn,lo,hi,h,sig,old=None):
        s.o=np.array(lo);s.h=h;n=tuple(int(np.ceil((b-a)/h)) for a,b in zip(lo,hi));G=np.stack(np.meshgrid(*[s.o[i]+h*(np.arange(n[i])+.5) for i in range(3)],indexing='ij'),-1)
        O=np.clip(.5-fn(G)/h,0,1) if fn else np.zeros(n)
        if old is not None:O=np.maximum(O,old(s.o,h,n))
        b=nd.gaussian_filter(O.astype(np.float32),sig/h);near=erfinv(np.clip(2*b-1,-.98,.98))*np.sqrt(2)*sig;m=b>.5;far=nd.distance_transform_edt(m)*h-nd.distance_transform_edt(~m)*h
        w=np.clip((np.abs(b-.5)-.42)/.06,0,1);s.f=near*(1-w)+far*w;s.g=np.gradient(nd.gaussian_filter(s.f,.8),h)
    def __call__(s,p):return nd.map_coordinates(s.f,((p-s.o)/s.h-.5).T,order=1,mode='nearest')
    def grad(s,p):c=((p-s.o)/s.h-.5).T;return np.stack([nd.map_coordinates(g,c,order=1,mode='nearest') for g in s.g],1)
    def proj(s,p,it=4,mx=.006):
        p=p.copy()
        for _ in range(it):
            g=s.grad(p);l=(g*g).sum(1)+.05;d=-(s(p)/l)[:,None]*g;m=np.linalg.norm(d,axis=1);p+=d*np.minimum(1,mx/np.maximum(m,1e-9))[:,None]
        return p
    def cast(s,o,d,r0,r1,first=False):
        r=np.linspace(r0,r1,400);d=np.asarray(d);o=np.broadcast_to(o,d.shape);v=s((o[:,None]+d[:,None]*r[None,:,None]).reshape(-1,3)).reshape(len(d),-1);out=[]
        for i in range(len(d)):
            q=np.nonzero((v[i,:-1]>0)&(v[i,1:]<=0))[0]
            if len(q):k=q[0] if first else q[-1];out.append(r[k]+(r[1]-r[0])*v[i,k]/(v[i,k]-v[i,k+1]))
            else:out.append(r1*.92 if v[i,2]>0 else r0)
        return o+d*np.array(out)[:,None]
def loadF():
    d=np.load('/home/claude/work/F.npz');F=Field.__new__(Field);F.o=d['o'];F.h=float(d['h']);F.f=d['f'];F.g=np.gradient(nd.gaussian_filter(F.f,.8),F.h);return F
def oldocc(o,h,n):
    """옛 다리·발 부피(y<.215)"""
    src=open('/home/claude/float/tools/3d/char/quad/quadbody.py').read();a=src.index('def occ(');b=src.index('class Field');ns=dict(np=np,P=OP);exec(src[a:b],ns);O=ns['occ'](OT,o,h,n)
    k=lambda y:int((y-o[1])/h);O[:,k(.185):]=O[:,k(.185)][:,None];O[:,min(n[1],k(.224)):]=0;return O
CACHE={}
def fields():
    lo,hi=(-.06,-.03,-.09),(.38,.60,.29)
    F=Field(body_f,lo,hi,.0025,.0050,oldocc);FF=Field(body_f,(-.03,-.03,-.09),(.24,.26,.29),.0025,.0085,oldocc);return F,FF
# ================= 격자
nh=28;I0,I1,J0=11,17,8;NR=24
O_=np.array([.1695,.333,ZC]);PH0=np.array([.968,.25,0]);PH0/=np.linalg.norm(PH0);PH1=AD
NFAN=10;RO=(lambda w:abs(w[0]*AD[1]-w[1]*AD[0]))(O_-AX0);TS=[.012,.026,.040,.054,.067,.079]   # 부채 뒤 곧은 팔 고리(부채 끝에서 거리)
def build():
    F,FF=fields();V=[];Q=[];QT=[]
    add=lambda p:(V.append(np.array(p,float)),len(V)-1)[1]
    def ringplane(c,n,ang,r1=.12):
        e1=np.array([0,0,1.]);e1-=n*(e1@n);e1/=np.linalg.norm(e1);e2=np.cross(n,e1);return F.cast(c,np.cos(ang)[:,None]*e1+np.sin(ang)[:,None]*e2,.004,r1,first=True)
    # --- 팔 고리
    a0=np.arctan2(PH0[1],PH0[0]);a1=np.arctan2(PH1[1],PH1[0]);cz=np.array([0,0,1.])
    ang=None;AR=[];U=[];cs=[]
    k0=np.deg2rad(45)
    # 둘레 24점 각도: 0번 = 앞·아래 모서리(구멍 [j0,i0]). e2(=n×z)는 아래쪽
    ang=k0-np.arange(NR)*2*np.pi/NR*(-1)
    for k in range(NFAN+1):
        f=k/NFAN;a=a0+(a1-a0)*f;n=np.array([np.cos(a),np.sin(a),0]);up=np.array([-np.sin(a),np.cos(a),0]);c=O_+up*(.076*(1-f)**1.2+RO*(1-(1-f)**1.2));cs.append(c);AR.append(ringplane(c,n,ang))
    c1=cs[-1];tE=(c1-AX0)@AD
    for t in TS:c=AX0+AD*(tE+t);cs.append(c);AR.append(ringplane(c,AD,ang,.07))
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cs,axis=0),axis=1))];print('arm: fan end t',tE,'wrist',TW,'ring lengths',L.round(3))
    # --- 몸통 고리
    ys=np.r_[np.linspace(.222,.350,J0,endpoint=False),np.linspace(.350,.472,7)]
    def ring(y):
        t=np.linspace(0,np.pi,241);d=np.stack([np.sin(t),0*t,np.cos(t)],1);p=np.array([0,y,ZC])+d*(Rf(y,t)[:,None]);p=np.where((p[:,:1]<.165),p,p);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,s[-1],nh+1);return np.stack([np.interp(u,s,p[:,k]) for k in range(3)],1)
    G=[[add(q) for q in ring(y)] for y in ys];th=np.linspace(0,np.pi,nh+1)
    # 목선(기운 평면) → 목
    pn=np.array([0,1,.20]);pn/=np.linalg.norm(pn);NC=np.array([0,.4915,.083]);e1=np.array([0,-pn[2],pn[1]]);NLd=np.sin(th)[:,None]*np.array([1,0,0])+np.cos(th)[:,None]*e1
    NL=F.cast(NC,NLd,.02,.14,first=True)
    def neckring(y,f=1):d=np.stack([np.sin(th),0*th,np.cos(th)],1);return F.cast(np.array([0,y,.083]),d,.01,.12,first=True)
    top=np.array([V[i] for i in G[-1]])
    for f in(.36,.70):
        m=top*(1-f)+NL*f;C=np.array([0,.40,ZC]);d=m-C;d/=np.linalg.norm(d,axis=1)[:,None];G.append([add(q) for q in F.cast(C,d,.03,.24,first=True)])
    JN=len(G);G.append([add(q) for q in NL])
    for y in(.508,.521,.538,.556):G.append([add(q) for q in neckring(y)])
    I=np.array(G);hole={(j,i) for j in range(J0,J0+6) for i in range(I0,I1)}
    def quad(q,t):Q.append(q);QT.append(t)
    for j in range(len(G)-1):
        for i in range(nh):
            if (j,i) not in hole:quad([I[j,i],I[j,i+1],I[j+1,i+1],I[j+1,i]],('t',j,i))
    for j in range(J0+1,J0+6):
        for i in range(I0+1,I1):V[I[j,i]]=None
    per=[I[J0,i] for i in range(I0,I1)]+[I[j,I1] for j in range(J0,J0+6)]+[I[J0+6,i] for i in range(I1,I0,-1)]+[I[j,I0] for j in range(J0+6,J0,-1)]
    for m,i in enumerate(per):V[i]=AR[0][m]
    rows=[per]+[[add(p) for p in r] for r in AR[1:]]
    # 손목 → 손 공
    e1=np.array([0,0,1.])-AD*AD[2];e1/=np.linalg.norm(e1);e2=np.cross(AD,e1);dr=np.cos(ang)[:,None]*e1+np.sin(ang)[:,None]*e2
    rw=np.linalg.norm(AR[-1]-cs[-1],axis=1).mean();ph0=np.arcsin(rw/HR);HND=[]
    phs=[ph0+.07]+list(np.linspace(ph0+.24,np.pi*.80,7))
    for k,ph in enumerate(phs):
        rr=HR*(1.012 if k==0 else 1);r=[add(HC+rr*(-AD*np.cos(ph)+dr[m]*np.sin(ph))) for m in range(NR)];HND+=r;rows.append(r)
    for a,(A,B) in enumerate(zip(rows,rows[1:])):
        for m in range(NR):quad([A[m],A[(m+1)%NR],B[(m+1)%NR],B[m]],('a',a,m))
    cap=np.zeros((7,7),int);last=rows[-1]
    for i in range(6):cap[0,i]=last[i];cap[i,6]=last[6+i];cap[6,6-i]=last[12+i];cap[6-i,0]=last[18+i]
    cv=lambda i,j:V[cap[i,j]]
    for i in range(1,6):
        for j in range(1,6):
            s,t=j/6,i/6;q=(1-s)*cv(i,0)+s*cv(i,6)+(1-t)*cv(0,j)+t*cv(6,j)-((1-s)*(1-t)*cv(0,0)+s*(1-t)*cv(0,6)+(1-s)*t*cv(6,0)+s*t*cv(6,6));u=q-HC;cap[i,j]=add(HC+u/np.linalg.norm(u)*HR);HND.append(cap[i,j])
    for a in range(6):
        for b in range(6):quad([cap[a,b],cap[a,b+1],cap[a+1,b+1],cap[a+1,b]],('h',a,b))
    # 다리·발 (옛 방식)
    b=I[0];fz,bz=V[b[0]],V[b[-1]];cr=[]
    for k in range(1,8):f=k/8;q=bz*(1-f)+fz*f;cr.append(add([0,.222-.012*np.sin(np.pi*f),q[2]]))
    lr=list(b)+cr;LX=.086;LZ=.0785;LL=np.array([V[i] for i in lr]);la=np.unwrap(np.arctan2(LL[:,0]-LX,LL[:,2]-LZ));sg=np.sign(la[-1]-la[0]);u0=(la-sg*np.arange(36)*2*np.pi/36).mean();la=u0+sg*np.arange(36)*2*np.pi/36;ld=np.stack([np.sin(la),0*la,np.cos(la)],1);prev=lr;LG=0
    for y in np.r_[np.linspace(.205,.112,8),.101,.091,.081,.072,.063,.054,.046,.038,.030,.0225,.0155,.0095,.0045]:
        f=np.clip((.1-y)/.05,0,1);f=f*f*(3-2*f);p=FF.cast(np.array([LX,y,LZ+.032*f]),ld,.005,.17,first=True);p[:,0]=np.maximum(p[:,0],.003);r=[add(q) for q in p]
        for A in range(36):quad([r[A],r[(A+1)%36],prev[(A+1)%36],prev[A]],('l',LG,A))
        prev=r;LG+=1
    n1,n2=8,10;cap=np.zeros((9,11),int);off=int(np.argmax([V[i][2] for i in prev]))-4;Lp=[prev[(i+off)%36] for i in range(36)]
    for i in range(n1):cap[i,0]=Lp[i];cap[n1-i,n2]=Lp[n1+n2+i]
    for j in range(n2):cap[n1,j]=Lp[n1+j];cap[0,n2-j]=Lp[2*n1+n2+j]
    for i in range(1,n1):
        for j in range(1,n2):
            s,t=j/n2,i/n1;q=(1-s)*V[cap[i,0]]+s*V[cap[i,n2]]+(1-t)*V[cap[0,j]]+t*V[cap[n1,j]]-((1-s)*(1-t)*V[cap[0,0]]+s*(1-t)*V[cap[0,n2]]+(1-s)*t*V[cap[n1,0]]+s*t*V[cap[n1,n2]]);q[1]=-.002;cap[i,j]=add(q)
    e=[V[cap[4,5]],V[cap[4,6]],V[cap[5,6]]];fl=np.cross(e[1]-e[0],e[2]-e[1])[1]>0
    for a in range(n1):
        for b_ in range(n2):
            q=[cap[a,b_],cap[a,b_+1],cap[a+1,b_+1],cap[a+1,b_]];quad(q[::-1] if fl else q,('s',a,b_))
    # --- 펴기
    keep=[i for i,v in enumerate(V) if v is not None];mp={k:n for n,k in enumerate(keep)};X=np.array([V[i] for i in keep]);q=np.array([[mp[i] for i in f] for f in Q]);I=np.array([[mp.get(i,-1) for i in r] for r in I]);rows=[[mp[i] for i in r] for r in rows];HND=[mp[i] for i in HND]
    n=len(X);cnt={}
    for f in q:
        for k in range(4):e=(min(f[k],f[(k+1)%4]),max(f[k],f[(k+1)%4]));cnt[e]=cnt.get(e,0)+1
    E=np.array(sorted(cnt));bd={i for e,c in cnt.items() if c==1 for i in e};S_=np.zeros(n,bool);S_[list(bd)]=True;topn=set(I[-1]);S_&=np.abs(X[:,0])<.02
    fix=np.zeros(n,bool);fix[I[-1]]=1;fix[I[JN]]=1;fix[HND]=1
    for r in rows:fix[r]=1
    leg=X[:,1]<.2
    wa=np.where(S_[E[:,0]]&~S_[E[:,1]],2.,1.);wb=np.where(S_[E[:,1]]&~S_[E[:,0]],2.,1.);yt=X[:,1].copy();row=np.full(n,-1)
    for j in range(J0):row[I[j]]=j
    for it in range(300):
        S=np.zeros_like(X);C=np.zeros(n);np.add.at(S,E[:,0],X[E[:,1]]*wa[:,None]);np.add.at(C,E[:,0],wa);np.add.at(S,E[:,1],X[E[:,0]]*wb[:,None]);np.add.at(C,E[:,1],wb)
        d=S/C[:,None]-X;d[S_,0]=0;d[fix]=0;g=np.where(leg[:,None],FF.grad(X),F.grad(X));g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;d-=(d*g).sum(1)[:,None]*g;X=X+.5*d;Y=np.where(leg[:,None],FF.proj(X,2),F.proj(X,2));Y[fix]=X[fix];X=Y;X[S_,0]=0;X[:,0]=np.maximum(X[:,0],0)
        for j in range(J0-1):X[I[j],1]=.7*X[I[j],1]+.3*ys[j]   # 겨드랑이 아래는 가로줄을 수평으로
    Y=np.where(leg[:,None],FF.proj(X,3),F.proj(X,3));Y[fix]=X[fix];X=Y;X[S_,0]=0
    return dict(X=X,Q=q,QT=QT,S=S_,I=I,rows=rows,L=L,cs=np.array(cs),JN=JN,HND=np.array(HND),E=E,F=F,FF=FF,tE=tE)
# ================= 가중치
GJ=np.array([.157,.404,ZC]);EL=AX0+AD*.112;BONES={'upper_arm':GJ,'forearm':EL,'hand':AX0+AD*TW}
def weights(B):
    from scipy.spatial import cKDTree
    X=B['X'];n=len(X);NB=27;A=np.zeros((n,NB));tr=cKDTree(OP);m=np.zeros((len(OP),NB))
    for k in range(4):np.add.at(m,(np.arange(len(OP)),OJ[:,k]),OW[:,k])
    # 몸통·다리: 옛 가중치(팔 뼈는 빼고)
    na=(m[:,5:13].sum(1)<.02);tr=cKDTree(OP[na]);d,ix=tr.query(X,12);sd=(OP[na][ix][:,:,0]>=-1e-4);w=1/(d**2+2e-5)*(sd|(X[:,1]>.2)[:,None]);w/=w.sum(1)[:,None];A=(m[na][ix]*w[:,:,None]).sum(1);A[:,5:13]=0;A/=A.sum(1)[:,None]
    E=B['E'];leg=X[:,1]<.30
    for _ in range(4):
        S=A.copy();C=np.ones(n);np.add.at(S,E[:,0],.5*A[E[:,1]]);np.add.at(S,E[:,1],.5*A[E[:,0]]);np.add.at(C,E[:,0],.5);np.add.at(C,E[:,1],.5);A=S/C[:,None]
    st=X[:,1]>.30   # 위쪽: 척추·가슴·목을 높이로 매끈하게
    y=X[:,1];sp=1-ss(.33,.42,y);nk=ss(.485,.515,y);T_=np.zeros((n,NB));T_[:,1]=sp;T_[:,2]=(1-sp)*(1-nk);T_[:,3]=(1-sp)*nk;k=ss(.28,.33,y)[:,None];A=A*(1-k)+T_*k
    # 쇄골(어깨 뼈)
    sh=.75*ss(.06,.13,X[:,0])*ss(.39,.44,y)*(1-ss(.485,.505,y));A*=(1-sh)[:,None];A[:,5]+=sh
    # 팔: 고리마다 한 값(둘레로 같다 → 호스처럼 휜다)
    L=B['L'];wA=np.zeros(n);wF=np.zeros(n);wH=np.zeros(n);LE=L[NFAN];lt=lambda t:LE+(t-B['tE'])   # 축 위 거리 t → 고리 길이
    for k,r in enumerate(B['rows']):
        if k<len(L):
            l=L[k];u=l/L[NFAN];wA[r]=ARMW(u);wF[r]=ss(lt(.112)-.044,lt(.112)+.040,l);wH[r]=ss(lt(TW)-.012,lt(TW)+.010,l)
        else:wA[r]=1;wF[r]=1;wH[r]=1
    wA[B['HND']]=1;wF[B['HND']]=1;wH[B['HND']]=1
    # 고리 밖 몸통으로 조금 번지게
    s=np.zeros(n);p=B['rows'][0];s[p]=ARMW(0)
    for _ in range(6):
        S=s.copy();C=np.ones(n);np.add.at(S,E[:,0],s[E[:,1]]);np.add.at(S,E[:,1],s[E[:,0]]);np.add.at(C,E[:,0],1);np.add.at(C,E[:,1],1);t=S/C;t[p]=ARMW(0);armset=np.zeros(n,bool)
        for r in B['rows'][1:]:armset[r]=1
        armset[B['HND']]=1;t[armset]=0;s=t
    wA=np.maximum(wA,s);A*=(1-wA)[:,None];A[:,6]+=wA*(1-wF);A[:,7]+=wA*wF*(1-wH);A[:,8]+=wA*wF*wH
    # 보조 뼈: 어깨 위(25 del)·겨드랑이(23 pit). 팔을 .5·.9·1.3 라디안 들었을 때 어깨선·팔 밑선이 매끈한 곡선이 되려면 고리마다 얼마를 옮겨야 하는지 재서(corr2.need) 그만큼만 싣는다
    B['A']=A;from corr2 import need
    TP=[];BT=[]
    for a,k in((.5,.367),(.9,.674),(1.3,.926)):
        _,o,_=need(B,A,a);TP.append(o[0][1]@DELD/k/DELA);BT.append(o[1][1]@PITD/k/PITA)
    TP=np.clip(np.mean(TP,0),0,1);BT=np.clip(np.mean(BT,0),0,1);sm3=lambda v:np.convolve(np.pad(v,1),[.25,.5,.25],'valid');TP=sm3(TP);BT=sm3(BT);TP[0]=0;BT[:5]=np.maximum(BT[:5],PK0);print('del',TP.round(3),'pit',BT.round(3))
    up=np.array([.7806,.625,0])
    for k,r in enumerate(B['rows'][:len(TP)]):
        r=np.array(r);q=X[r];c=q.mean(0);v=(q-c);v/=np.linalg.norm(v,axis=1)[:,None];cs_=v@up;wd=TP[k]*((1+cs_)/2)**1.5;wp=BT[k]*((1-cs_)/2)**1.5;w=wd+wp
        keep=A[r].copy();non=1-keep[:,6]-keep[:,7]-keep[:,8];tk=np.minimum(w,non*.9);rest=w-tk;f=np.ones_like(keep);f*=((non-tk)/np.maximum(non,1e-9))[:,None];f[:,6:9]=(1-rest/np.maximum(1-non,1e-9))[:,None];A[r]=keep*f;A[r,23]+=wp;A[r,25]+=wd
    # 겨드랑이 밑 옆구리도 조금 끌려 올라가 모서리 대신 둥근 겨드랑이가 된다
    c=X[B['rows'][0]][np.argmin(X[B['rows'][0]]@up)];d=np.linalg.norm((X-c)/[.030,.030,.034],axis=1);w=PK0*np.exp(-d**2);w[np.unique(np.concatenate(B['rows']))]=0;w[X[:,1]>.40]=0;f=np.minimum(w,A[:,1]+A[:,2]);t_=A[:,1]+A[:,2]+1e-9;A[:,1]-=f*A[:,1]/t_;A[:,2]-=f*A[:,2]/t_;A[:,23]+=f
    # 네 뼈 안에 들게: 이 언저리의 척추·목은 가슴으로
    for r in B['rows'][:len(TP)]:A[r,2]+=A[r,1]+A[r,3];A[r,1]=A[r,3]=0
    return A
DELD=np.array([.15,.9887,0]);DELA=.05;PITD=np.array([-.60,.80,0]);PITA=.12;PK0=.14
ARMW=lambda u:.05+.95*ss(-.05,1.24,u)   # u = 팔 뿌리에서 잰 길이/부채 길이. 부채를 지나 팔 중간까지 천천히 굽는다(짧게 굽으면 깔때기+파이프로 꺾여 보인다)
def pack4(A):
    ix=np.argsort(-A,1)[:,:4];w=np.take_along_axis(A,ix,1);return ix,w/w.sum(1)[:,None]
def mirror(X,Q,A,S):
    n=len(X);mir=np.arange(n);nx=n
    for i in range(n):
        if not S[i]:mir[i]=nx;nx+=1
    f=~S;XF=np.concatenate([X,X[f]*[-1,1,1]]);B=A[f].copy();sw=list(range(27))
    for a,b in[(5,9),(6,10),(7,11),(8,12),(13,16),(14,17),(15,18),(19,20),(21,22),(23,24),(25,26)]:sw[a],sw[b]=b,a
    AF=np.concatenate([A,B[:,sw]]);AF[:n][S]=(A[S]+A[S][:,sw])/2;return XF,np.concatenate([Q,mir[Q][:,::-1]]),AF,mir
_sy=PC([-1,.165,.178,.19,.20,.21,.22,.235,.25,.285,2],[1,1,.955,.83,.62,.44,.285,.135,.05,0,0])
SY=lambda y:_sy(np.clip(y,-1,2))   # 다리를 앞으로 옮기는 양의 높이 분포: 바지 앞선이 배에서 발등까지 한 줄로 떨어지게 윤곽에서 역산
SYB=lambda y:0*y   # 원본처럼 몸통·다리 축을 맞춰 뒤를 따로 끌지 않는다
SYZ=lambda y,z:SY(y)+(np.maximum(SYB(y),SY(y))-SY(y))*ss(ZC+.015,ZC-.050,z)
if __name__=='__main__':
    import pickle,time;t=time.time();B=build();B['A']=weights(B);print('half',len(B['X']),len(B['Q']),time.time()-t);pickle.dump({k:v for k,v in B.items() if k not in('F','FF')},open('B.pkl','wb'));F=B['F'];np.savez('F.npz',o=F.o,h=F.h,f=F.f.astype(np.float32))

