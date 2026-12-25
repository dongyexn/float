"""긴 생머리(2판: 이마를 열고, 뒷머리 끝은 조금씩 갈라져 안으로 말린다): 보브컷의 부피·두피 바탕을 같이 쓰고, 뒷머리는 귀 뒤에서 허리 밑까지 곧게 내려오는 커튼. 모든 끝은 일자(뾰족하게 모으지 않는다)"""
import sys;sys.path.insert(0,'/home/claude/new/bob')
src=open('/home/claude/new/bob/bob.py').read();exec(src[:src.index("# ---- 뒷머리 한 덩어리")])
i=src.index("ed=np.array([[");j=src.index("BL=[-158");exec(src[i:j]);i=src.index("def elof");j=src.index("AH=[0]");exec(src[i:j])
C0=CR(0);GN=[]                                                          # GN: 꼭짓점마다 매끈한 바탕 면 방향
YE=.150                                                                  # 뒷머리 끝 높이(허리 아래)
_Xl=PC([.10,.22,.3,.4,.5,.6,.7,.8,.92,1.0],[.446,.442,.436,.430,.430,.436,.436,.453,.462,.458])
_Zl=PC([.10,.22,.3,.4,.5,.6,.7,.8,.92,1.0],[.440,.434,.422,.412,.414,.428,.448,.477,.492,.492])
def rho(az,y,n=2.15):
    a=np.radians(az);return ((np.abs(np.sin(a))/_Xl(y))**n+(np.abs(np.cos(a))/_Zl(y))**n)**(-1/n)
_ph=PC([.10,.40,.52,.64,.78,.90,1.0],[126,121,114,106,98.5,92,89])      # 앞 가장자리 방위: 귀 뒤 → 어깨 뒤로 물러난다(팔이 지나는 자리를 비운다)
LV=[('e',e) for e in(89.6,84,78,71,64,56,48,40,32,24,16,8)]+[('y',y) for y in(.955,.92,.88,.82,.755,.69,.625,.56,.49,.42,.378,.340,.304,.272,.243,.217,.195,.177,.162,YE)]
_lv=np.array([v if k=='e' else -(.99-v)*110 for k,v in LV]);_p0=np.array([max(float(A0(v)),88.) if k=='e' else float(_ph(v)) for k,v in LV])
_q=np.linspace(_lv.min(),_lv.max(),400);_f=g1(np.interp(_q,_lv[::-1],_p0[::-1]),20,mode='nearest');P0=lambda i:float(np.interp(_lv[i],_q,_f))      # 앞 가장자리 방위를 정수리~끝까지 한 곡선으로
def sheet(us,ye=YE):
    """us: 가로 자리 0(왼 앞 가장자리)~1(오른 앞 가장자리) → 점(줄×칸)"""
    G=[];E=[]
    for i_,(k,v) in enumerate(LV):
        a0=P0(i_)
        if k=='e':
            az=a0+us*(360-2*a0);d=dirv(np.where(az>180,az-360,az),np.full(len(us),v));G.append(HO+d*H(d)[:,None]);E.append(v)
        else:
            y=v;w=float(ss(1.04,.74,y));az=a0+us*(360-2*a0);z_=np.where(az>180,az-360,az);r=rho(az,y)
            if w<1:
                e=elof(z_,y);d=dirv(z_,e);p=HO+d*H(d)[:,None];r=r*w+np.hypot(p[:,0],p[:,2])*(1-w)
            a=np.radians(az);G.append(np.stack([r*np.sin(a),np.full(len(us),y),r*np.cos(a)],1));E.append(-10-(1-y)*60)
    return np.array(G),np.array(E)
_u=np.linspace(-.02,1.02,209);SG,SE=sheet(_u)
def nrmg(G):
    a=np.gradient(G,axis=0);b=np.gradient(G,axis=1);n=un(np.cross(a,b));o=G-HO;n*=np.sign((n*o).sum(-1))[...,None];return n
SN=nrmg(SG);_w=ss(80,50,SE)[:,None,None];SN=un(SN*_w+un(SG-HO)*(1-_w));_l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];_K=np.exp(-((_l[:,None]-_l[None])/.055)**2)*np.gradient(_l)[None];SN=un(np.einsum('ij,jkc->ikc',_K/_K.sum(1)[:,None],SN))      # 줄 간격이 달라도 음영에 띠가 안 생기게
SG=SG-SN*(.007*(ss(.045,-.01,_u)+ss(.955,1.01,_u)))[None,:,None]*ss(-20,20,SE)[:,None,None]      # 옆머리 밑으로 들어가는 자리
def at(us):      # 결이 같은 바탕에서 뽑아 이웃 가닥의 경계가 딱 맞는다
    f=np.interp(us,_u,np.arange(len(_u)));i=np.clip(f.astype(int),0,len(_u)-2);w=(f-i)[None,:,None];return SG[:,i]*(1-w)+SG[:,i+1]*w,un(SN[:,i]*(1-w)+SN[:,i+1]*w)
LC=.19
def rib(name,G,N,t,ek,off=0.,bulge=.016,edge=.012,wrap=.026,layer=1,rnd=.003,tuck=.011,sw=1.,z0=0.,hem=0.,tp=None):
    """끝이 일자인 다발. G·N: 바탕 점·면 방향(줄×칸), t: 줄마다 뿌리→끝 0~1, ek: 줄마다 입체감(위쪽은 0 = 모두 같은 면)"""
    if tp:      # (시작 t, 끝 폭, 모이는 쪽 0~1, 둥근 끝, 말림, 길이 차)
        t0,we,cx_,rd,cu,dy=tp;k=np.clip((t-t0)/(1-t0),0,1);s_=np.linspace(0,1,G.shape[1]) if not hasattr(rib,'s') else rib.s
        G=G.copy();G[...,1]+=dy*ss(.45,1,t)[:,None];w0=1-(1-we)*k**1.7;c0=(G[:,:1]*(1-cx_)+G[:,-1:]*cx_);G=c0+(G-c0)*w0[:,None,None]
        G[...,1]+=rd*(np.abs(2*(s_-cx_)/max(cx_*2,2-cx_*2))**2.2)[None]*(k**2.2)[:,None]                    # 둥근 혀 모양 끝
        # 끝 구간을 진짜 원호로 안쪽에 만다(그냥 안으로 밀면 말린 게 아니라 오므라든 것처럼 보인다)
        mc=G.shape[1]//2;l_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,mc],axis=0),axis=1))];Lc=min(LC,l_[-1]*.5);th=cu*10.;Rc=Lc/th;b0=l_[-1]-Lc;i0=int(np.searchsorted(l_,b0));T0=un(G[i0]-G[max(i0-2,0)]);N0=N[i0];x_=np.clip(l_-b0,0,None)
        G=G+(T0[None]*(Rc*np.sin(x_/Rc)-x_)[:,None,None]-N0[None]*(Rc*(1-np.cos(x_/Rc)))[:,None,None])
        d_=np.gradient(G,axis=0);d_=un(d_);N=un(N-d_*(N*d_).sum(-1,keepdims=True)*1.)
    nr,nc=G.shape[:2];s=np.linspace(0,1,nc) if not hasattr(rib,'s') else rib.s
    c=1-np.abs(2*s-1)**2.4;w=np.linalg.norm(G[:,0]-G[:,-1],axis=1);wf=np.clip(w/.13,0,1)[:,None];ek=ek[:,None]
    e=np.abs(2*s-1)**6
    hf=1-hem*ss(.90,1,t)[:,None];P=G+N*(z0*(1-ek)+off*ek*hf+(bulge*c[None]*wf-edge*e[None]*wf)*ek*hf)[...,None]
    P=P-N*(tuck*ss(.93,1,t)[:,None]**2)[...,None]                       # 끝만 살짝 안으로
    dn=un(P[-1]-P[-3]);P[-1]-=dn*(rnd*e)[:,None]                          # 모서리만 아주 조금 둥글게
    U=np.stack(np.broadcast_arrays(s[None],t[:,None]),-1);sway=sw*ss(.30,1,t)[:,None]**1.4*np.ones((1,nc))
    M.grid(P,U,np.ones((nr,nc)),name,sway,layer);GN.append(N.reshape(-1,3))
    k0=max(0,int(np.argmax(ek[:,0]>.03))-1);P,N,t,ek,U,wf,sway=[a[k0:] for a in(P,N,t,ek,U,wf,sway)];nr=len(P);G_=P
    ring=np.concatenate([P[:,0],P[-1,1:],P[::-1,-1][1:]]);rn=np.concatenate([N[:,0],N[-1,1:],N[::-1,-1][1:]])
    # 뒷면까지 막은 도톰한 판: 겉 → 둥근 옆면 → 속면(어둡게)
    wr=wrap*np.maximum(ek,.12)*np.maximum(wf,.5);Q=P-N*wr[...,None];cx=Q[:,nc//2:nc//2+1];Q=cx+(Q-cx)*(1-.05*ek)[...,None];Q[-1]-=dn*(-.004)
    rk=np.concatenate([Q[:,0],Q[-1,1:],Q[::-1,-1][1:]]);wv=np.concatenate([wr[:,0],np.full(nc-1,wr[-1,0]),wr[::-1,0][1:]])[:,None]
    o_=ring-np.concatenate([P[:,1],P[-2,1:-1],P[-2:-1,-2],P[::-1,-2][1:]]);o_-=rn*(o_*rn).sum(1)[:,None];o_=un(o_);tt=np.concatenate([t,np.ones(nc-1),t[::-1][1:]])
    bt=np.zeros(len(ring));bt[nr-1:nr+nc-1]=1;ow=(wv*(.10+.16*bt[:,None]));S=np.stack([ring,ring-rn*wv*.30+o_*ow,ring*.35+rk*.65+o_*ow,rk],1);us=np.concatenate([np.full(nr,.04),s[1:-1],np.full(nr,.96)]);uv=np.stack([np.repeat(us[:,None],4,1),np.repeat(tt[:,None],4,1)],-1)
    ao=np.stack([np.ones(len(tt)),np.full(len(tt),.9),np.full(len(tt),.8),np.full(len(tt),.74)],1);sr=np.concatenate([sway[:,0],sway[-1,1:],sway[::-1,-1][1:]])
    M.grid(S,uv,ao,name+'_턱',np.stack([sr]*4,1),layer);GN.append(np.repeat(rn[:,None],4,1).reshape(-1,3))
    kc=np.unique(np.r_[0,2,nc//2,nc-3,nc-1]);M.grid(Q[:,kc],U[:,kc]*[.0,1]+[.5,0],np.full((nr,len(kc)),.74),name+'속',sway[:,kc],layer);GN.append(N[:,kc].reshape(-1,3));return P
def at2(a0,a1,b0,b1,s):      # 가닥 경계가 아래로 가며 흐른다: a0→a1, b0→b1
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SG[:,104],axis=0),axis=1))];f=ss(.18,.92,l/l[-1])[:,None];ua=a0+(a1-a0)*f;ub=b0+(b1-b0)*f;us=ua+(ub-ua)*s[None];x=np.interp(us,_u,np.arange(len(_u)));i=np.clip(x.astype(int),0,len(_u)-2);w=(x-i)[...,None];R_=np.arange(len(SG))[:,None];return SG[R_,i]*(1-w)+SG[R_,i+1]*w,un(SN[R_,i]*(1-w)+SN[R_,i+1]*w)
arc=lambda G:(lambda l:l/l[-1])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,G.shape[1]//2],axis=0),axis=1))])
cosp=lambda n:.5*np.linspace(0,1,n)+.5*(1-np.cos(np.linspace(0,np.pi,n)))/2
n0=M.n;GN.append(np.full((n0,3),np.nan))
# ---- 속 한 장: 갈라지기 시작하는 높이까지만 받친다
u=np.linspace(.012,.988,33);G,N=at(u);nb=len(LV)-9;G,N=G[:nb],N[:nb];t=arc(G);ek=ss(50,4,SE[:nb]);P=G-N*(.004+.018*ek)[:,None,None]
M.grid(P,np.stack(np.broadcast_arrays(np.full((1,len(u)),.5),t[:,None]*.84),-1),np.ones(P.shape[:2]),'뒷머리',ss(.30,1,t)[:,None]**1.4*np.ones((1,len(u))),1);GN.append(N.reshape(-1,3))
# ---- 갈래 사이로 비치는 속가닥
for n_,a,b,c,cu,dy in(('a',.06,.23,.5,.045,.020),('b',.22,.39,.5,.050,.010),('c',.34,.52,.5,.050,.022),('d',.53,.70,.5,.050,.012),('e',.64,.81,.5,.050,.020),('f',.78,.95,.5,.045,.014)):
    rib.s=cosp(8);G,N=at(a+(b-a)*rib.s);k=8;G,N=G[k:],N[k:];rib('뒤사'+n_,G,N,.45+.55*arc(G),np.ones(len(G)),off=-.034,bulge=.012,edge=.004,wrap=.020,tp=(.80,.62,c,.028,cu*1.7,dy+.030),sw=1.)
# ---- 겉 가닥 일곱: 위에선 경계를 맞대고, 아래로 가며 비껴 흘러 서로 겹친다(평행한 골 = 통판). 폭·길이·갈라지는 높이도 저마다
B0=[0,.120,.275,.430,.640,.790,.905,1.];B1=[(0,.165),(.125,.325),(.290,.450),(.405,.635),(.590,.745),(.705,.890),(.850,1.)]
for i_,(n_,o,nc,tp) in enumerate(zip(('뒤1L','뒤2L','뒤3L','뒤0','뒤3R','뒤2R','뒤1R'),(.000,.011,-.004,.013,-.003,.010,.000),(8,11,8,13,8,11,8),
        ((.85,.62,.58,.024,.110,.030),(.88,.62,.40,.024,.135,.000),(.765,.54,.60,.026,.118,.048),(.86,.64,.56,.024,.140,-.012),(.785,.54,.40,.026,.122,.036),(.88,.62,.60,.024,.130,.004),(.83,.60,.44,.024,.108,.038)))):
    rib.s=cosp(nc);G,N=at2(B0[i_],B1[i_][0],B0[i_+1],B1[i_][1],rib.s);rib(n_,G,N,arc(G),ss(46,2,SE),off=o,wrap=.024,tuck=0.,tp=tp)
# ---- 방향 곡선 두 개로 만드는 다발(앞머리·옆머리). ext: 끝에서 아래로 더 늘일 길이
def strip(HH,L,Rr,nr,s,ext=0.,ne=0,inw=0.):
    a=curve(L,nr);b=curve(Rr,nr);d=un(a[:,None]*(1-s)[None,:,None]+b[:,None]*s[None,:,None]);G=HO+d*HH(d)[...,None]
    e=1e-3
    q=.03;a_=un(np.cross(d,[0,1.,.013]));b_=np.cross(d,a_);f=lambda x:un(x)*HH(un(x))[...,None];N=un(np.cross(f(d+a_*q)-f(d-a_*q),f(d+b_*q)-f(d-b_*q)));N*=np.sign((N*d).sum(-1))[...,None];E=azel(d)[1].mean(1)
    if ext:
        T=un(G[-1]-G[-2]);dn=np.array([0,-1.,0]);h=ext/ne;p=G[-1];n=N[-1];g=[];m=[]
        for k in range(ne):
            v=un(T*(1-ss(0,.8,(k+.5)/ne))+(dn+np.array([-np.sign(p[:,0].mean())*inw,0,0]))*ss(0,.8,(k+.5)/ne));p=p+v*(h/np.maximum(-v[:,1:2],.3));n=un(n-v*(n*v).sum(1)[:,None]);g.append(p);m.append(n)
        p=g[-1];p[:,1]=p[:,1].mean();G=np.concatenate([G,g]);N=np.concatenate([N,m]);E=np.r_[E,np.full(ne,E[-1])]
    return G,N,E
HA[0]=H2;PB=CR(0)
def mid(u,v):return [un(np.array([0,yS(v),.41-(u-65)*.001478])-HO)]
X=lambda x:[(350+(x-350)*.42,115),(350+(x-350)*.68,165),(x,235)]
# ---- 앞머리: 가르마(약 6:4)에서 양옆으로 쓸어 이마를 연다. 큰 다발 둘 + 밑에서 살짝 나오는 잔다발
kw=dict(layer=2,low=.0,off=-.003,bulge=.022,edge=.020,nr=24,nc=9,wrap=.022,root=.003,grow=.012,el=(50,26),zs=.0002,sk=0.,wr=.35,curl=.022,tk=1.,cv=.10)
def bang(name,L,Rr,tip,**k):
    n0=M.n;petal(M,H2,name,PB+L,PB+Rr,tip,**{**kw,**k});GN.append(np.full((M.n-n0,3),np.nan))
so=[(256,100),(264,200),(262,300),(256,370)]
bang('앞2',F_((346,115),(342,195),(306,285),(280,330)),F_((374,115),(380,200),(352,285),(318,330)),F_((288,368))[0],off=-.012,bulge=.014,nc=7,curl=.012)
bang('앞6',F_((374,115),(382,205),(400,285),(424,330)),F_((398,115),(416,195),(446,285),(464,326)),F_((452,362))[0],off=-.012,bulge=.014,nc=7,curl=.012)
bang('앞1라',mx(S_(*so)),F_((330,115),(276,190),(212,290),(176,362)),F_((108,440))[0],off=-.010,bulge=.016)
bang('앞7라',F_((404,115),(452,190),(514,290),(542,362)),S_(*so),F_((602,440))[0],off=-.010,bulge=.016)
bang('앞1나',F_((250,115),(190,190),(134,300),(120,350)),F_((330,115),(272,190),(202,290),(176,345)),F_((150,402))[0],off=-.001,nc=8)
bang('앞7나',F_((406,115),(456,190),(520,290),(544,345)),F_((484,115),(540,190),(580,300),(590,350)),F_((566,400))[0],off=-.001,nc=8)
bang('앞3',F_((318,115),(258,190),(186,290),(184,334)),F_((374,115),(370,195),(312,285),(240,352)),F_((216,374))[0],off=.006,nc=10,z0=.0018)
bang('앞5',F_((376,115),(390,195),(440,285),(488,346)),F_((420,115),(476,190),(538,290),(540,336)),F_((506,372))[0],off=.006,nc=10)
# ---- 옆머리: 앞머리 옆을 덮고 볼을 따라 어깨까지 곧게, 끝은 일자
PF=mid(306,57)
for sg,q in((1,'L'),(-1,'R')):
    m=(lambda L:L) if sg>0 else mx
    # 뒤쪽은 귀 위에서 끝나는 메움 가닥, 앞은 넓은 가닥 하나가 볼을 따라 휘며 좁아진다
    for n_,L,Rr,off,nc,ex,tp in(('옆뒤',C0+S_((290,110),(312,210),(318,280),(326,322)),C0+S_((372,110),(390,210),(396,290),(394,335)),-.014,7,.0,(.80,.45,.62,.020,.010,.0)),('옆겉',PF+S_((214,110),(204,200),(206,310),(218,430),(232,540)),C0+S_((322,110),(350,210),(356,330),(346,440),(334,540)),.005,11,.19,(.60,.62,.45,.024,.075,.0))):
        rib.s=cosp(nc);G,N,E=strip(H2,m(L),m(Rr),25,rib.s,ext=ex,ne=7,inw=.25);t=arc(G)
        if sg<0 and ex:tp=(tp[0],tp[1],tp[2],tp[3],tp[4],tp[5]+.014)                                 # 좌우 길이를 조금 다르게
        rib(n_+q,G,N,t,ss(60,25,E),off=off,bulge=.030,edge=.014,wrap=.026,layer=3,rnd=0.,tuck=0.,sw=.8,z0=.0012,tp=tp)
import os
z=finish(M,H,H2=H2,crown=(CR(0)[0],.50,.16),gn=np.concatenate(GN));np.savez('/tmp/long0.npz',**z)
import opt;z=opt.cull(z,keep=('뒷머리',.55));np.savez('/tmp/long.npz',**z);print('점',len(z['V']),'사각형',len(z['Q']),np.isnan(z['V']).sum(),z['V'].min(0),z['V'].max(0))
