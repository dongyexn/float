"""긴 생머리(3판: 사용자 시안 — 넓은 일자 앞머리에 V자 틈, 어깨로 뾰족하게 모이는 옆머리, 좁아지지 않고 떨어지는 뒷머리): 보브컷의 부피·두피 바탕을 같이 쓰고, 뒷머리는 귀 뒤에서 허리 밑까지 곧게 내려오는 커튼. 모든 끝은 일자(뾰족하게 모으지 않는다)"""
import sys;sys.path.insert(0,'/home/claude/new/bob')
src=open('/home/claude/new/bob/bob.py').read();exec(src[:src.index("# ---- 뒷머리 한 덩어리")])
i=src.index("ed=np.array([[");j=src.index("BL=[-158");exec(src[i:j]);i=src.index("def elof");j=src.index("AH=[0]");exec(src[i:j])
C0=CR(0);GN=[]                                                          # GN: 꼭짓점마다 매끈한 바탕 면 방향
YE=.205                                                                  # 뒷머리 끝 높이(허리 아래)
# 뒤 시안: 귀 밑에서 한 번 좁아진 뒤(머리 폭의 .86) 곧게 떨어진다
_Xl=PC([.10,.27,.35,.45,.55,.63,.70,.77,.83,.88,.93,1.0],[.416,.425,.433,.434,.428,.420,.413,.412,.420,.437,.452,.457])
_Zl=PC([.10,.20,.30,.40,.50,.58,.65,.72,.79,.86,.93,1.0],[.366,.354,.345,.345,.355,.376,.402,.430,.455,.475,.488,.492])      # 옆에서: 뒤통수 밑에서 목덜미로 들어와 등을 따라 떨어진다(1.8등신)
def rho(az,y,n=2.15):
    a=np.radians(az);return ((np.abs(np.sin(a))/_Xl(y))**n+(np.abs(np.cos(a))/_Zl(y))**n)**(-1/n)
_ph=PC([.10,.40,.55,.68,.80,.88,.95,1.0],[90,87.5,89.5,93,92,90,88.5,86.5])      # 앞 가장자리 방위: 귀 바로 뒤에서 곧게 떨어진다
LV=[('e',e) for e in(89.6,84,78,71,64,56,48,40,33,27,21,14.5,8)]+[('y',y) for y in(.985,.95,.92,.88,.82,.755,.69,.625,.56,.49,.43,.37,.335,.310,.288,.267,.248,.228,YE)]
_lv=np.array([v if k=='e' else -(.99-v)*110 for k,v in LV]);_p0=np.array([82. if k=='e' else float(_ph(v)) for k,v in LV])
_q=np.linspace(_lv.min(),_lv.max(),400);_f=g1(np.interp(_q,_lv[::-1],_p0[::-1]),20,mode='nearest');P0=lambda i:float(np.interp(_lv[i],_q,_f))      # 앞 가장자리 방위를 정수리~끝까지 한 곡선으로
def sheet(us,ye=YE):
    """us: 가로 자리 0(왼 앞 가장자리)~1(오른 앞 가장자리) → 점(줄×칸)"""
    G=[];E=[]
    for i_,(k,v) in enumerate(LV):
        a0=P0(i_)
        if k=='e':
            az=a0+us*(360-2*a0);d=dirv(np.where(az>180,az-360,az),np.full(len(us),v));G.append(HO+d*H(d)[:,None]);E.append(v)
        else:
            y=v;w=float(ss(1.02,.86,y));az=a0+us*(360-2*a0);z_=np.where(az>180,az-360,az);r=rho(az,y)
            if w<1:
                e=elof(z_,y);d=dirv(z_,e);p=HO+d*H(d)[:,None];r=r*w+np.hypot(p[:,0],p[:,2])*(1-w)
            a=np.radians(az);G.append(np.stack([r*np.sin(a),np.full(len(us),y),r*np.cos(a)],1));E.append(float(np.degrees(np.arctan2(y-.958,.46))))
    return np.array(G),np.array(E)
_u=np.linspace(-.02,1.02,209);SG,SE=sheet(_u)
_l0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];_k0=np.exp(-((_l0[:,None]-_l0[None])/.075)**2)*np.gradient(_l0)[None];_k0/=_k0.sum(1)[:,None]      # 뒤통수에서 아래로 넘어가는 자리를 둥글게(가로 음영 띠 방지). 높이는 그대로, 가로 반지름만 고른다
_h0=SG[...,[0,2]];_wk=ss(1.30,1.05,SG[...,1])[...,None]*ss(.30,.40,SG[...,1])[...,None];SG[...,[0,2]]=_h0*(1-_wk)+np.einsum('ij,jkc->ikc',_k0,_h0)*_wk
def nrmg(G):
    a=np.gradient(G,axis=0);b=np.gradient(G,axis=1);n=un(np.cross(a,b));o=G-HO;n*=np.sign((n*o).sum(-1))[...,None];return n
SN=nrmg(SG);_w=ss(80,50,SE)[:,None,None];SN=un(SN*_w+un(SG-HO)*(1-_w));_l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];_K=np.exp(-((_l[:,None]-_l[None])/.105)**2)*np.gradient(_l)[None];SN=un(np.einsum('ij,jkc->ikc',_K/_K.sum(1)[:,None],SN))      # 줄 간격이 달라도 음영에 띠가 안 생기게
SG=SG-SN*(.007*(ss(.045,-.01,_u)+ss(.955,1.01,_u)))[None,:,None]*ss(-20,20,SE)[:,None,None]      # 옆머리 밑으로 들어가는 자리
def at(us):      # 결이 같은 바탕에서 뽑아 이웃 가닥의 경계가 딱 맞는다
    f=np.interp(us,_u,np.arange(len(_u)));i=np.clip(f.astype(int),0,len(_u)-2);w=(f-i)[None,:,None];return SG[:,i]*(1-w)+SG[:,i+1]*w,un(SN[:,i]*(1-w)+SN[:,i+1]*w)
LC=.19
def gl(N,P,name):      # 목 아래 면은 곧게 서서 빛을 못 받는다: 음영용 면 방향만 살짝 위로 눕혀 시안의 둘째 광을 만든다
    return un(N+np.array([0,1.,0])*(.34*np.exp(-((P[...,1:2]-.56)/.13)**2))) if name.startswith('뒤') else N
def rib(name,G,N,t,ek,off=0.,bulge=.016,edge=.012,wrap=.026,layer=1,rnd=.003,tuck=.011,sw=1.,z0=0.,hem=0.,tp=None,sm=None,ue=(0.,1.),dive=0.,pull=0.):
    """끝이 일자인 다발. G·N: 바탕 점·면 방향(줄×칸), t: 줄마다 뿌리→끝 0~1, ek: 줄마다 입체감(위쪽은 0 = 모두 같은 면)"""
    if pull:G=G.copy();G[...,2]-=pull*ss(1.36,.98,G[...,1])*ss(.27,.48,G[...,2])      # 앞머리가 챙처럼 튀어나오지 않게 앞뒤 깊이만 줄인다(정면 모양은 그대로)
    if tp:      # (시작 t, 끝 폭, 모이는 쪽 0~1, 둥근 끝, 말림, 길이 차)
        t0,we,cx_,rd,cu,dy=tp[:6];k=np.clip((t-t0)/(1-t0),0,1);s_=np.linspace(0,1,G.shape[1]) if not hasattr(rib,'s') else rib.s
        G=G.copy();G[...,1]+=dy*ss(.45,1,t)[:,None];w0=1-(1-we)*k**1.7;c0=(G[:,:1]*(1-cx_)+G[:,-1:]*cx_);G=c0+(G-c0)*w0[:,None,None]
        G[...,1]+=rd*(np.abs(2*(s_-cx_)/max(cx_*2,2-cx_*2))**2.2)[None]*(k**2.2)[:,None]                    # 둥근 혀 모양 끝
        # 끝 구간을 진짜 원호로 안쪽에 만다(그냥 안으로 밀면 말린 게 아니라 오므라든 것처럼 보인다)
        mc=G.shape[1]//2;l_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,mc],axis=0),axis=1))];Lc=min(LC,l_[-1]*.5);th=cu*10.;Rc=Lc/th;b0=l_[-1]-Lc;i0=int(np.searchsorted(l_,b0));T0=un(G[i0]-G[max(i0-2,0)]);N0=N[i0];x_=np.clip(l_-b0,0,None)
        G=G+(T0[None]*(Rc*np.sin(x_/Rc)-x_)[:,None,None]-N0[None]*(Rc*(1-np.cos(x_/Rc)))[:,None,None])
        if len(tp)>6:G[...,1]+=(YE+tp[6]-G[-1,:,1])[None]*np.clip((t-t0+.10)/(1-t0+.10),0,1)[:,None]**1.5      # 끝은 한 높이로 반듯하게
        d_=np.gradient(G,axis=0);d_=un(d_);N=un(N-d_*(N*d_).sum(-1,keepdims=True)*1.)
    nr,nc=G.shape[:2];s=np.linspace(0,1,nc) if not hasattr(rib,'s') else rib.s
    m_=np.ones(nc) if sm is None else sm[0]+(sm[1]-sm[0])*ss(.35,.65,s)      # 가장자리마다 골의 세기
    c=1-np.abs(2*s-1)**2.4*m_;w=np.linalg.norm(G[:,0]-G[:,-1],axis=1);wf=np.clip(w/.13,0,1)[:,None];ek=ek[:,None]
    e=np.abs(2*s-1)**6*m_
    hf=1-hem*ss(.90,1,t)[:,None];P=G+N*((z0-dive*(np.abs(2*s-1)**5)[None])*(1-ek)+off*ek*hf+(bulge*c[None]*wf-edge*e[None]*wf)*ek*hf)[...,None]
    P=P-N*(tuck*ss(.93,1,t)[:,None]**2)[...,None]                       # 끝만 살짝 안으로
    dn=un(P[-1]-P[-3]);P[-1]-=dn*(rnd*e)[:,None]                          # 모서리만 아주 조금 둥글게
    U=np.stack(np.broadcast_arrays((ue[0]+(ue[1]-ue[0])*s)[None],t[:,None]),-1);sway=sw*ss(.30,1,t)[:,None]**1.4*np.ones((1,nc))
    M.grid(P,U,np.ones((nr,nc)),name,sway,layer);GN.append(gl(N,P,name).reshape(-1,3))
    k0=max(0,int(np.argmax(ek[:,0]>.03))-1);P,N,t,ek,U,wf,sway=[a[k0:] for a in(P,N,t,ek,U,wf,sway)];nr=len(P);G_=P
    ring=np.concatenate([P[:,0],P[-1,1:],P[::-1,-1][1:]]);rn=np.concatenate([N[:,0],N[-1,1:],N[::-1,-1][1:]])
    # 뒷면까지 막은 도톰한 판: 겉 → 둥근 옆면 → 속면(어둡게)
    wr=wrap*np.maximum(ek,.12)*np.maximum(wf,.5);Q=P-N*wr[...,None];cx=Q[:,nc//2:nc//2+1];Q=cx+(Q-cx)*(1-.05*ek)[...,None];Q[-1]-=dn*(-.004)
    rk=np.concatenate([Q[:,0],Q[-1,1:],Q[::-1,-1][1:]]);wv=np.concatenate([wr[:,0],np.full(nc-1,wr[-1,0]),wr[::-1,0][1:]])[:,None]
    o_=ring-np.concatenate([P[:,1],P[-2,1:-1],P[-2:-1,-2],P[::-1,-2][1:]]);o_-=rn*(o_*rn).sum(1)[:,None];o_=un(o_);tt=np.concatenate([t,np.ones(nc-1),t[::-1][1:]])
    bt=np.zeros(len(ring));bt[nr-1:nr+nc-1]=1;ow=(wv*(.10+(.02 if tp and len(tp)>6 else .16)*bt[:,None]));S=np.stack([ring,ring-rn*wv*.30+o_*ow,ring*.35+rk*.65+o_*ow,rk],1);us=np.concatenate([np.full(nr,max(ue[0],.04)),(ue[0]+(ue[1]-ue[0])*s)[1:-1],np.full(nr,min(ue[1],.96))]);uv=np.stack([np.repeat(us[:,None],4,1),np.repeat(tt[:,None],4,1)],-1)
    ao=np.stack([np.ones(len(tt)),np.full(len(tt),.9),np.full(len(tt),.8),np.full(len(tt),.74)],1);sr=np.concatenate([sway[:,0],sway[-1,1:],sway[::-1,-1][1:]])
    M.grid(S,uv,ao,name+'_턱',np.stack([sr]*4,1),layer);GN.append(np.repeat(gl(rn,ring,name)[:,None],4,1).reshape(-1,3))
    kc=np.unique(np.r_[0,2,nc//2,nc-3,nc-1]);M.grid(Q[:,kc],U[:,kc]*[.0,1]+[.5,0],np.full((nr,len(kc)),.74),name+'속',sway[:,kc],layer);GN.append(N[:,kc].reshape(-1,3));return P
def at2(a0,a1,b0,b1,s):      # 가닥 경계가 아래로 가며 흐른다: a0→a1, b0→b1
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];f=ss(.18,.92,l/l[-1])[:,None];ua=a0+(a1-a0)*f;ub=b0+(b1-b0)*f;us=ua+(ub-ua)*s[None];x=np.interp(us,_u,np.arange(len(_u)));i=np.clip(x.astype(int),0,len(_u)-2);w=(x-i)[...,None];R_=np.arange(len(SG))[:,None];return SG[R_,i]*(1-w)+SG[R_,i+1]*w,un(SN[R_,i]*(1-w)+SN[R_,i+1]*w)
arc=lambda G:(lambda l:l/l[-1])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,G.shape[1]//2],axis=0),axis=1))])
cosp=lambda n:.5*np.linspace(0,1,n)+.5*(1-np.cos(np.linspace(0,np.pi,n)))/2
n0=M.n;GN.append(np.full((n0,3),np.nan))
# ---- 속 한 장: 갈라지기 시작하는 높이까지만 받친다
u=np.linspace(.012,.988,33);G,N=at(u);nb=len(LV)-7;G,N=G[:nb],N[:nb];t=arc(G);ek=ss(50,4,SE[:nb]);P=G-N*(.004+.018*ek)[:,None,None]
M.grid(P,np.stack(np.broadcast_arrays(np.full((1,len(u)),.5),t[:,None]*.84),-1),np.ones(P.shape[:2]),'뒷머리',ss(.30,1,t)[:,None]**1.4*np.ones((1,len(u))),1);GN.append(N.reshape(-1,3))
# ---- 겉 가닥 아홉(뒤 시안): 가운데 넓은 것, 양옆으로 넓은 것과 좁은 것. 골은 거의 곧고 얕다. 끝은 한 높이로 자르고 사이만 짧고 가는 V로 벌어진다
_fx=[]                                                                   # 줄마다: 뒤 가운데(0)~옆 끝(1) 가로 비율 → 가로 자리
for k_ in range(len(SG)):
    x=SG[k_,:,0]*-1;c_=len(_u)//2;L_=x[:c_+1][::-1];m_=int(np.abs(L_).argmax());R0=np.maximum.accumulate(np.abs(L_[:m_+1]))+np.arange(m_+1)*1e-9;_fx.append((R0/R0[-1],np.abs(_u[c_::-1][:m_+1]-.5)))
def uf(k,f):return .5-np.sign(f)*np.interp(abs(f),*_fx[k]) if abs(f)<1 else (0. if f>0 else 1.)
_ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];_KS=np.exp(-((_ls[:,None]-_ls[None])/.13)**2)*np.gradient(_ls)[None];_KS/=_KS.sum(1)[:,None]      # 가장자리 선을 길이 방향으로 고르게
def at3(a0,a1,b0,b1,s):      # a·b: 가장자리의 가로 비율(위→아래), +는 왼쪽
    f=ss(40,-40,SE);us=np.array([(lambda a,b:a+(b-a)*s)(uf(k,a0+(a1-a0)*f[k]),uf(k,b0+(b1-b0)*f[k])) for k in range(len(SG))]);us=np.einsum('ij,jk->ik',_KS,us);x=np.interp(us,_u,np.arange(len(_u)));i=np.clip(x.astype(int),0,len(_u)-2);w=(x-i)[...,None];R_=np.arange(len(SG))[:,None];return SG[R_,i]*(1-w)+SG[R_,i+1]*w,un(SN[R_,i]*(1-w)+SN[R_,i+1]*w)
E0=[1.01,.935,.755,.52,.318,-.318,-.52,-.755,-.935,-1.01];E1=[1.01,.915,.735,.545,.255,-.245,-.535,-.735,-.915,-1.01]
F_a=.16                                                                 # 희미한 골의 세기(또렷한 골은 1)
S_m=[1.,F_a,1.,F_a,1.,1.,F_a,1.,F_a,1.];S_u=lambda m,lo:(.03 if m>.5 else .17) if lo else (.97 if m>.5 else .83)
TP=[(0.913, 0.55, 0.62, 0.0, 0.034, 0.0, 0.009), (0.908, 0.67, 0.45, 0.0, 0.036, 0.0, 0.006), (0.908, 0.51, 0.6, 0.0, 0.036, 0.0, 0.002), (0.903, 0.68, 0.52, 0.0, 0.037, 0.0, 0.0), (0.898, 0.69, 0.5, 0.0, 0.038, 0.0, 0.0), (0.903, 0.68, 0.48, 0.0, 0.037, 0.0, 0.0), (0.908, 0.51, 0.4, 0.0, 0.036, 0.0, 0.002), (0.908, 0.67, 0.55, 0.0, 0.036, 0.0, 0.006), (0.913, 0.55, 0.38, 0.0, 0.034, 0.0, 0.009)]
for i_,(n_,nc) in enumerate(zip(('뒤1L','뒤2L','뒤3L','뒤4L','뒤0','뒤4R','뒤3R','뒤2R','뒤1R'),(8,8,7,8,13,8,7,8,8))):
    rib.s=cosp(nc);G,N=at3(E0[i_]+.005,E1[i_]+.005,E0[i_+1]-.005,E1[i_+1]-.005,rib.s);a_,b_=S_m[i_],S_m[i_+1];rib(n_,G,N,arc(G),ss(46,2,SE),off=.002 if n_=='뒤0' else 0.,bulge=.011,edge=.006,wrap=.018,rnd=.0008,tuck=0.,tp=TP[i_],sm=(a_,b_),ue=(S_u(a_,1),S_u(b_,0)))
# ---- 방향 곡선 두 개로 만드는 다발(앞머리·옆머리). ext: 끝에서 아래로 더 늘일 길이
def strip(HH,L,Rr,nr,s,ext=0.,ne=0,inw=0.,fz=0.):
    a=curve(L,nr);b=curve(Rr,nr);d=un(a[:,None]*(1-s)[None,:,None]+b[:,None]*s[None,:,None]);G=HO+d*HH(d)[...,None]
    e=1e-3
    q=.03;a_=un(np.cross(d,[0,1.,.013]));b_=np.cross(d,a_);f=lambda x:un(x)*HH(un(x))[...,None];N=un(np.cross(f(d+a_*q)-f(d-a_*q),f(d+b_*q)-f(d-b_*q)));N*=np.sign((N*d).sum(-1))[...,None];E=azel(d)[1].mean(1)
    if ext:
        T=un(G[-1]-G[-2]);dn=np.array([0,-1.,0]);h=ext/ne;p=G[-1];n=N[-1];g=[];m=[]
        for k in range(ne):
            v=un(T*(1-ss(0,.8,(k+.5)/ne))+(dn+np.array([-np.sign(p[:,0].mean())*inw,0,fz*((k+.5)/ne-.35)]))*ss(0,.8,(k+.5)/ne));p=p+v*(h/np.maximum(-v[:,1:2],.3));n=un(n-v*(n*v).sum(1)[:,None]);g.append(p);m.append(n)
        p=g[-1];p[:,1]=p[:,1].mean();G=np.concatenate([G,g]);N=np.concatenate([N,m]);E=np.r_[E,np.full(ne,E[-1])]
    return G,N,E
HA[0]=H2;PB=CR(0)
def mid(u,v):return [un(np.array([0,yS(v),.41-(u-65)*.001478])-HO)]
X=lambda x:[(350+(x-350)*.52,100),(350+(x-350)*.76,150),(350+(x-350)*.93,205)]
# ---- 앞머리: 가운데 넓은 다발 + 양옆 넓은 다발, 끝은 일자. 사이 두 곳만 V자로 벌어져 이마가 보인다
def bang(name,xl,el,xr,er,off,nc=8,L=None,Rr=None,**k):
    rib.s=cosp(nc);G,N,E=strip(H2,PB+(L or F_(*X(xl),*el)),PB+(Rr or F_(*X(xr),*er)),22,rib.s);return rib(name,G,N,np.linspace(0,1,22),ss(52,28,E),**{**dict(off=off,bulge=.022,edge=.010,wrap=.015,layer=2,rnd=.0025,tuck=.006,z0=.0006,pull=.078),**k})
so=[(256,100),(264,200),(262,300),(256,350),(250,396)]
mf=lambda P:[(700-u,v) for u,v in P]
fr=[('앞1라',None,[(150,300),(137,373)],-.009,8,'so'),('앞1나',(156,[(156,285),(164,362)]),(243,[(238,290),(227,347)]),.000,9,0),('앞3',(245,[(250,285),(264,337)]),(290,[(287,275),(287,339)]),-.004,7,0)]
for m_ in(0,1):
    for n_,l,q_,off,nc,o in fr:
        n2=n_ if not m_ else {'앞1라':'앞7라','앞1나':'앞7나','앞3':'앞5'}[n_]
        if o:
            if m_:bang(n2,539,[(544,285),(563,373)],0,0,off,nc,Rr=S_(*so),bulge=.008)
            else:bang(n2,0,0,161,[(156,285),(137,373)],off,nc,L=mx(S_(*so)),bulge=.008)
        elif m_:bang(n2,700-q_[0],mf(q_[1]),700-l[0],mf(l[1]),off,nc)
        else:bang(n2,l[0],l[1],q_[0],q_[1],off,nc)
bang('앞4',291,[(289,275),(300,345)],409,[(411,275),(400,345)],.004,12,bulge=.026)
# ---- 옆머리: 앞머리 옆을 덮고 볼을 따라 어깨까지 곧게, 끝은 일자
PF=mid(306,57)
def SZ(*P):      # 옆에서 본 (높이, 앞뒤) 점들 → 방향(옆면 H2 위)
    o=[]
    for y,z in P:
        x=.4
        for _ in range(12):
            d=un(np.array([x,y,z])-HO);x=.5*x+.5*float((HO+d*H2(d[None])[0])[0])
        o.append(un(np.array([x,y,z])-HO))
    return o
for sg,q in((1,'L'),(-1,'R')):
    m=(lambda L:L) if sg>0 else mx
    # 귀 위까지는 뒷머리와 맞닿아 덮고, 귀 앞에서 부드럽게 물러나 볼을 따라 곧게 떨어진다(세모 칼날 금지)
    for n_,L,Rr,off,nc,ex,tp in(('옆뒤',C0+SZ((1.36,.10),(1.22,.10),(1.08,.10),(.97,.095),(.89,.105),(.82,.125),(.75,.145)),C0+SZ((1.38,.045),(1.22,.030),(1.08,.010),(.97,.0),(.89,.014),(.82,.042),(.75,.066)),-.004,8,.21,(.60,.34,.20,.016,.018,.0)),
        ('옆겉',PF+S_((206,110),(196,200),(187,310),(184,430),(188,540)),C0+SZ((1.38,.075),(1.22,.065),(1.08,.050),(.97,.045),(.89,.058),(.81,.088),(.73,.108)),.010,11,.29,(.58,.24,.50,.016,.020,.0))):
        rib.s=cosp(nc);G,N,E=strip(H2,m(L),m(Rr),25,rib.s,ext=ex,ne=8,inw=.40,fz=-.34);t=arc(G)
        if sg<0 and ex:tp=(tp[0],tp[1],tp[2],tp[3],tp[4],tp[5]+.014)                                 # 좌우 길이를 조금 다르게
        rib(n_+q,G,N,t,ss(60,25,E),off=off,bulge=.030 if ex else .010,edge=.014 if ex else .004,wrap=.026,layer=3,rnd=0.,tuck=0.,sw=.8,dive=.0065,z0=(.0012+.0026*ss(62,38,E)[:,None]) if ex else (.0012-.0072*ss(62,38,E)[:,None]),tp=tp)
import os
z=finish(M,H,H2=H2,crown=(CR(0)[0],.50,.16),gn=np.concatenate(GN));
_V=z['V'];_m=~np.array([str(n).startswith('밑머리') for n in z['names']])[z['K']]      # 관자놀이와 뒤통수 아래 부푼 곳을 조금 눌러 옆선이 어깨까지 순하게
_y=_V[:,1];_V[:,0]*=1-(.046*np.exp(-((_y-1.02)/.15)**2)+.030*np.exp(-((_y-1.21)/.085)**2))*_m;_V[:,2]*=np.where(_V[:,2]<0,1-.055*np.exp(-((_y-.97)/.15)**2),1.)      # 앞뒤는 두피 바탕까지 같이 줄인다(안 그러면 골 사이로 바탕이 비친다)
np.savez('/tmp/long0.npz',**z)
import opt;z=opt.cull(z,keep=('뒷머리',.55));np.savez('/tmp/long.npz',**z);print('점',len(z['V']),'사각형',len(z['Q']),np.isnan(z['V']).sum(),z['V'].min(0),z['V'].max(0))
